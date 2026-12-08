"""Parse supported source languages into facts for the shared ACS rules."""

from dataclasses import dataclass
from functools import cache
from importlib import import_module
import re
from threading import local
from typing import Iterator

from tree_sitter import Language, Node, Parser, Tree

from facts import BodyPattern, BraceSite, BranchPath, CodeLine, Comment, Function, IfSite, SourceFacts
from rules import Result, review_source


JS_FUNCTIONS = frozenset({
    "arrow_function", "function_declaration", "function_expression",
    "generator_function", "generator_function_declaration", "method_definition",
})
C_FUNCTIONS = frozenset({"function_definition"})
CSHARP_FUNCTIONS = frozenset({
    "accessor_declaration", "anonymous_method_expression", "constructor_declaration",
    "conversion_operator_declaration", "destructor_declaration", "indexer_declaration",
    "lambda_expression", "local_function_statement", "method_declaration", "operator_declaration",
    "property_declaration",
})
JAVA_FUNCTIONS = frozenset({
    "compact_constructor_declaration", "constructor_declaration", "lambda_expression",
    "method_declaration",
})
BLOCKS = frozenset({"block", "compound_statement", "constructor_body", "statement_block", "try_statement"})
COMMENTS = frozenset({"block_comment", "comment", "line_comment"})
OPEN_BRACES = frozenset({"{", "${"})

_CPP_TRIVIA = rb"(?:\s++|\\\r?\n|/\*.*?\*/|//(?:\\\r?\n|[^\r\n])*+)*+"
_CPP_CONSTEVAL_IF = re.compile(
    rb"\b(?P<if_keyword>if)\b" + _CPP_TRIVIA
    + rb"(?:(?P<negation>!|not\b)" + _CPP_TRIVIA + rb")?"
    + rb"(?P<consteval>consteval)\b" + _CPP_TRIVIA + rb"(?=\{)",
    re.DOTALL,
)


@dataclass(frozen=True)
class Grammar:
    """Map a language's grammar to its executable scopes and conditional nodes."""

    module: str
    scopes: frozenset[str]
    if_node: str = "if_statement"
    entry: str = "language"


GRAMMARS = {
    "javascript": Grammar("tree_sitter_javascript", JS_FUNCTIONS),
    "typescript": Grammar("tree_sitter_typescript", JS_FUNCTIONS, entry="language_typescript"),
    "tsx": Grammar("tree_sitter_typescript", JS_FUNCTIONS, entry="language_tsx"),
    "java": Grammar("tree_sitter_java", JAVA_FUNCTIONS),
    "go": Grammar("tree_sitter_go", frozenset({"func_literal", "function_declaration", "method_declaration"})),
    "rust": Grammar("tree_sitter_rust", frozenset({"closure_expression", "function_item"}), "if_expression"),
    "c": Grammar("tree_sitter_c", C_FUNCTIONS),
    "cpp": Grammar("tree_sitter_cpp", C_FUNCTIONS | {"lambda_expression"}),
    "csharp": Grammar("tree_sitter_c_sharp", CSHARP_FUNCTIONS),
}
_parser_state = local()


@dataclass(frozen=True)
class Visit:
    """Carry scope depth, conditional compilation path and enclosing-if state."""

    node: Node
    depth: int = 0
    branches: BranchPath = ()
    inside_if: bool = False


@cache
def _language(grammar: Grammar) -> Language:
    """Load an installed Tree-sitter grammar on first use."""

    return Language(getattr(import_module(grammar.module), grammar.entry)())


def _parser(grammar: Grammar) -> Parser:
    """Reuse a parser on its owning thread only."""

    parsers = _parser_state.__dict__
    key = grammar.module + "." + grammar.entry
    if key not in parsers:
        parsers[key] = Parser(_language(grammar))
    return parsers[key]


def _cpp_if_token(root: Node, start: int, end: int) -> bool:
    """Match a complete token, including identifiers produced by error recovery."""

    token = root.descendant_for_byte_range(start, end)
    return (
        token is not None and token.start_byte == start and token.end_byte == end
        and token.type in {"if", "identifier", "type_identifier"}
    )


def _replace_cpp_consteval(parser_input: bytearray, match: re.Match[bytes]) -> None:
    """Map a consteval condition to ordinary C++ syntax at the same byte offsets."""

    start, end = match.span("consteval")
    negation = match.group("negation")
    if negation is None:
        parser_input[start:end] = b"(true)".ljust(end - start)
        return
    operator_start, operator_end = match.span("negation")
    # Keep the opening parenthesis at the operator so adjacent comments keep their positions.
    parser_input[operator_start:operator_end] = b"(".ljust(operator_end - operator_start)
    parser_input[start:end] = b"false)".ljust(end - start)


def _reparse_cpp_consteval(parser: Parser, tree: Tree, source: bytes) -> Tree:
    """Retry the pinned C++ grammar only for actual consteval if tokens."""

    matches = [
        match for match in _CPP_CONSTEVAL_IF.finditer(source)
        if _cpp_if_token(tree.root_node, *match.span("if_keyword"))
    ]
    if not matches:
        return tree
    # Tree-sitter reports coordinates against this equally sized buffer; facts use the original bytes.
    parser_input = bytearray(source)
    for match in matches:
        _replace_cpp_consteval(parser_input, match)
    return parser.parse(bytes(parser_input))


def _position(node: Node) -> tuple[int, int]:
    """Convert Tree-sitter's zero-based byte point to a one-based location."""

    return node.start_point.row + 1, node.start_point.column + 1


def _branch_body(node: Node, alternative: Node | None) -> Iterator[Node]:
    """Extract source statements after the directive and its condition."""

    condition = node.child_by_field_name("condition") or node.child_by_field_name("name")
    header_end = (condition or node.children[0]).end_point.row
    return (
        child for child in node.named_children
        if child != alternative and child.start_point.row > header_end
    )


def _conditional_children(node: Node) -> Iterator[tuple[Node, BranchPath]]:
    """Keep mutually exclusive preprocessor branches separate."""

    group = node.start_byte
    branch = 0
    current: Node | None = node
    while current is not None:
        alternative = current.child_by_field_name("alternative")
        yield from ((child, ((group, branch),)) for child in _branch_body(current, alternative))
        current = alternative
        branch += 1


def _source_children(node: Node) -> Iterator[tuple[Node, BranchPath]]:
    """Traverse source within conditional directives and skip other directives."""

    match node.type:
        case "preproc_if" | "preproc_ifdef":
            return _conditional_children(node)
        case kind if kind.startswith("preproc_") or kind in COMMENTS:
            return iter(())
        case _:
            return ((child, ()) for child in node.children)


def _file_nodes(root: Node) -> Iterator[Node]:
    """Walk all source nodes, including executable scopes nested in other scopes."""

    pending = [root]
    while pending:
        node = pending.pop()
        yield node
        pending.extend(child for child, _ in reversed(list(_source_children(node))))


def _brace_token(node: Node) -> str:
    """Distinguish C# interpolation delimiters from literal string text."""

    kind = node.type
    if kind == "interpolation_brace":
        # Raw interpolated strings can use multiple braces in a single delimiter.
        return "{" if node.text.lstrip().startswith(b"{") else "}"
    return kind


def _scope_children(visit: Visit, grammar: Grammar) -> Iterator[Visit]:
    """Propagate only this function's code and the depth of its syntactic braces."""

    depth = visit.depth
    inside_if = visit.inside_if or visit.node.type == grammar.if_node
    for child, branches in _source_children(visit.node):
        token = _brace_token(child)
        depth += int(token in OPEN_BRACES)
        if child.type not in grammar.scopes:
            yield Visit(child, depth, visit.branches + branches, inside_if)
        depth -= int(token == "}")


def _scope_nodes(body: Node, grammar: Grammar, branches: BranchPath = ()) -> Iterator[Visit]:
    """Walk a function body without descending into any internal function."""

    pending = [] if body.type in grammar.scopes else [Visit(body, branches=branches)]
    while pending:
        visit = pending.pop()
        yield visit
        pending.extend(reversed(list(_scope_children(visit, grammar))))


def _if_relationship(visit: Visit) -> str:
    """Recognize both direct and grammar-wrapped else-if links."""

    node = visit.node
    parent = node.parent
    match parent:
        case Node(type="else_clause"):
            return "else_if"
        case Node(type=kind) if kind == node.type and parent.child_by_field_name("alternative") == node:
            return "else_if"
        case _:
            return "nested_if" if visit.inside_if else "independent_if"


def _source_text(node: Node, source: bytes) -> str:
    """Decode an original source span without normalizing byte positions."""

    return source[node.start_byte:node.end_byte].decode("utf-8", errors="replace")


def _statements(body: Node) -> list[Node]:
    """Read the immediate statements of a brace-delimited function body."""

    statements = [child for child in body.named_children if child.type not in COMMENTS]
    match statements:
        case [Node(type="statement_list") as wrapper]:
            return [child for child in wrapper.named_children if child.type not in COMMENTS]
        case _:
            return statements


def _statement_pattern(statement: Node, source: bytes) -> BodyPattern:
    """Record the outer form of a candidate single-statement implementation."""

    children = (
        [child for child in statement.named_children if child.type not in COMMENTS]
        if statement.type in {"expression_statement", "arrow_expression_clause"} else []
    )
    if len(children) == 1:
        return _statement_pattern(children[0], source)
    return BodyPattern(*_position(statement), statement.type, _source_text(statement, source))


def _body_pattern(body: Node, source: bytes) -> BodyPattern | None:
    """Describe empty bodies, single statements, or a single expression."""

    match (body.type in BLOCKS, _statements(body)):
        case (True, []):
            return BodyPattern(*_position(body), "empty_body")
        case (True, [statement]):
            return _statement_pattern(statement, source)
        case (False, _):
            return _statement_pattern(body, source)
        case _:
            return None


def _record_visit(function: Function, visit: Visit, grammar: Grammar, braces: bool) -> None:
    """Add relevant syntax to the facts of the current function."""

    node = visit.node
    match node.type:
        case _ if node.is_error or node.is_missing:
            function.complete = False
        case kind if kind == grammar.if_node:
            function.ifs.append(IfSite(*_position(node), _if_relationship(visit), visit.branches))
        case _ if braces and _brace_token(node) in OPEN_BRACES:
            function.braces.append(BraceSite(*_position(node), visit.depth))


def _function_body(node: Node) -> Node | None:
    """Resolve explicit function bodies and C# expression-bodied accessors."""

    match node.type:
        case "anonymous_method_expression":
            return next((child for child in node.named_children if child.type == "block"), None)
        case "property_declaration" | "indexer_declaration":
            value = node.child_by_field_name("value")
            return value if value is not None and value.type == "arrow_expression_clause" else None
        case _:
            return node.child_by_field_name("body")


def _inspect_function(node: Node, grammar: Grammar, source: bytes) -> Function | None:
    """Extract a function body's facts, skipping declarations without a body."""

    body = _function_body(node)
    if body is None:
        return None
    line, column = _position(node)
    function = Function(line, node.end_point.row + 1, column, node.end_point.column + 1)
    for visit in _scope_nodes(body, grammar):
        _record_visit(function, visit, grammar, body.type in BLOCKS)
    function.body_pattern = _body_pattern(body, source)
    return function


def _csharp_top_level_statements(node: Node, branches: BranchPath = ()) -> Iterator[Visit]:
    """Collect executable compilation-unit statements across preprocessor branches."""

    for child, branch in _source_children(node):
        path = branches + branch
        match child.type:
            case "preproc_if":
                yield from _csharp_top_level_statements(child, path)
            case kind if kind == "block" or kind.endswith("_statement"):
                yield Visit(child, branches=path)


def _record_csharp_entry(facts: SourceFacts, root: Node, grammar: Grammar) -> None:
    """Check the implicit C# entry point as one scope without a source body brace."""

    statements = list(_csharp_top_level_statements(root))
    if not statements:
        return
    first, last = statements[0].node, statements[-1].node
    line, column = _position(first)
    function = Function(line, last.end_point.row + 1, column, last.end_point.column + 1)
    for statement in statements:
        for visit in _scope_nodes(statement.node, grammar, statement.branches):
            _record_visit(function, visit, grammar, braces=False)
    facts.functions.append(function)


def _record_code_line(facts: SourceFacts, node: Node) -> None:
    """Record code boundaries once for comment placement checks."""

    line, column = _position(node)
    end_line, end_column = node.end_point
    end_line += 1
    first_row_end = end_column if line == end_line else column
    code_line = facts.code_lines.setdefault(line, CodeLine(column, first_row_end, node.type))
    code_line.last_column = max(code_line.last_column, first_row_end)
    if line != end_line and end_column:
        facts.code_lines[end_line] = CodeLine(1, end_column, node.type)


def _record_function(facts: SourceFacts, node: Node, grammar: Grammar, source: bytes) -> None:
    """Append executable definitions while leaving interface signatures alone."""

    function = _inspect_function(node, grammar, source)
    if function is not None:
        facts.functions.append(function)


def _record_node(facts: SourceFacts, node: Node, grammar: Grammar, source: bytes) -> None:
    """Collect file-wide facts from one node during the source walk."""

    match node.type:
        case _ if node.is_error or node.is_missing:
            facts.parse_errors.add(_position(node))
        case kind if kind in grammar.scopes:
            _record_function(facts, node, grammar, source)
        case kind if kind in COMMENTS:
            line, column = _position(node)
            end_row, end_column = node.end_point
            facts.comments.append(Comment(line, column, end_row + 1, end_column + 1, _source_text(node, source)))
        case kind if not node.child_count and node.start_byte < node.end_byte and not kind.startswith("preproc_"):
            _record_code_line(facts, node)


def inspect_source(source: bytes, language: str) -> tuple[list[Result], bool]:
    """Parse one file and pass its facts to the shared ACS rules."""

    grammar = GRAMMARS[language]
    parser = _parser(grammar)
    tree = parser.parse(source)
    facts = SourceFacts()
    match language:
        case "cpp" if tree.root_node.has_error and b"consteval" in source:
            tree = _reparse_cpp_consteval(parser, tree, source)
        case "csharp":
            _record_csharp_entry(facts, tree.root_node, grammar)
    for node in _file_nodes(tree.root_node):
        _record_node(facts, node, grammar, source)
    return review_source(facts), bool(facts.parse_errors)
