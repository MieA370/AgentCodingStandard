"""Apply the auditable ACS clauses uniformly to language-independent facts."""

from collections import defaultdict
from dataclasses import dataclass, field
import re

from facts import BodyPattern, Comment, Function, IfSite, SourceFacts


MAX_IFS = 1
MAX_BRACE_DEPTH = 3

_CLOSING_TOKENS = frozenset({"}", "]", ")", ",", ";"})
_UNIMPLEMENTED = re.compile(
    r"\b(?:TODO|unimplemented|not\s+implemented|NotImplementedException|UnsupportedOperationException)\b", re.I,
)
_PANIC = re.compile(r"^(?:[\w.]+\.)?panic\s*\(")
_PLACEHOLDER_MACRO = re.compile(r"^(?:(?:::)?(?:std|core)::)?(?P<name>todo|unimplemented)!\s*\(")
_TODO = re.compile(r"\bTODO\b[ \t]*(.*)", re.I)


@dataclass(frozen=True)
class Result:
    """Describe one result using a rule, label, location, and observed facts."""

    line: int | None
    column: int | None
    rule: int | None
    status: str
    label: str
    observed: dict = field(default_factory=dict)


def _largest_if_group(sites: list[IfSite], level: int = 0) -> list[IfSite]:
    """Find the most ifs in one source path through conditional compilation."""

    selected = []
    alternatives = defaultdict(lambda: defaultdict(list))
    for site in sites:
        match site.branches[level:level + 1]:
            case ((group, branch),):
                alternatives[group][branch].append(site)
            case ():
                selected.append(site)
    # Different groups may coexist. Only one branch of a given group can coexist.
    for branches in alternatives.values():
        selected.extend(max(
            (_largest_if_group(branch, level + 1) for branch in branches.values()),
            key=len,
        ))
    return selected


def _if_results(function: Function) -> list[Result]:
    """Locate an over-limit if and report the participating source positions."""

    sites = sorted(_largest_if_group(function.ifs), key=lambda site: (site.line, site.column))
    if len(sites) <= MAX_IFS:
        return []
    excess = sites[MAX_IFS]
    return [Result(excess.line, excess.column, 2, "violation", "if_count_exceeded", {
        "function_line": function.line,
        "count": len(sites),
        "limit": MAX_IFS,
        "ifs": [
            {"line": site.line, "column": site.column, "relation": site.relation}
            for site in sites
        ],
    })]


def _brace_results(function: Function) -> list[Result]:
    """Locate the opening brace that crosses the depth limit in each region."""

    return [
        Result(site.line, site.column, 3, "violation", "brace_depth_exceeded", {
            "function_line": function.line, "depth": site.depth, "limit": MAX_BRACE_DEPTH,
        })
        for site in function.braces if site.depth == MAX_BRACE_DEPTH + 1
    ]


def _code_before(comment: Comment, facts: SourceFacts) -> bool:
    """Check whether a source token begins before the comment on its line."""

    row = facts.code_lines.get(comment.line)
    return row is not None and row.first_column < comment.column


def _code_after(comment: Comment, facts: SourceFacts) -> bool:
    """Check whether a source token follows the end of the comment on its line."""

    row = facts.code_lines.get(comment.end_line)
    return row is not None and row.last_column >= comment.end_column


def _comment_label(comment: Comment, facts: SourceFacts) -> str:
    """Classify comment placement without imposing a proportion threshold."""

    ahead = facts.code_lines.get(comment.end_line + 1)
    match (_code_before(comment, facts), _code_after(comment, facts)):
        case (True, False):
            return "trailing_comment"
        case (False, False) if ahead is not None and ahead.first_token not in _CLOSING_TOKENS:
            return "preceding_line_comment"
        case _:
            return "other_comment"


def _comment_results(facts: SourceFacts) -> list[Result]:
    """Return line-level placement observations for all source comments."""

    return [
        Result(comment.line, comment.column, 7, "observation", _comment_label(comment, facts), {
            "end_line": comment.end_line,
        })
        for comment in facts.comments
    ]


def _placeholder_kind(pattern: BodyPattern | None) -> str | None:
    """Recognize structural candidates without assuming intent."""

    match pattern:
        case BodyPattern(kind="empty_body"):
            return "empty_body"
        case BodyPattern(kind="macro_invocation", text=text) if _PLACEHOLDER_MACRO.match(text):
            return "unimplemented_macro"
        case BodyPattern(kind=("throw_statement" | "throw_expression"), text=text) if _UNIMPLEMENTED.search(text):
            return "unimplemented_throw"
        case BodyPattern(kind="call_expression", text=text) if _PANIC.match(text) and _UNIMPLEMENTED.search(text):
            return "unimplemented_panic"
        case _:
            return None


def _within_function(comment: Comment, function: Function) -> bool:
    """Keep same-line comments attached only to their containing function."""

    return (
        (function.line, function.column) <= (comment.line, comment.column)
        and (comment.end_line, comment.end_column) <= (function.end_line, function.end_column)
    )


def _nearby_notes(
    function: Function, facts: SourceFacts, comments_by_line: dict[int, list[Comment]],
) -> list[tuple[int, str]]:
    """Read comments in the function and unbroken comment lines above it."""

    notes = [
        (comment.line, comment.text)
        for line in range(function.line, function.end_line + 1)
        for comment in comments_by_line.get(line, ())
        if _within_function(comment, function)
    ]
    line = function.line - 1
    while line >= 1:
        comments = comments_by_line.get(line, ())
        adjacent = [comment for comment in comments if not _code_before(comment, facts) and not _code_after(comment, facts)]
        if not adjacent:
            break
        notes.extend((comment.line, comment.text) for comment in adjacent)
        line = min(comment.line for comment in adjacent) - 1
    return notes


def _todo_description(text: str) -> bool:
    """Check for words or digits following a TODO marker."""

    return bool(re.search(r"\w", text.strip().lstrip(":*-–—")))


def _todo_details(
    pattern: BodyPattern, nearby: list[tuple[int, str]],
) -> tuple[bool, bool]:
    """Record marker and description presence in comments and placeholder text."""

    markers = [match[1] for _, note in nearby for match in _TODO.finditer(note)]
    markers.extend(match[1] for match in _TODO.finditer(pattern.text))
    macro = _PLACEHOLDER_MACRO.match(pattern.text)
    match macro:
        case _ if macro and macro["name"] == "todo":
            arguments = pattern.text[macro.end():].split(")", 1)[0]
            return True, any(_todo_description(text) for text in [*markers, arguments])
        case _:
            return bool(markers), any(_todo_description(text) for text in markers)


def _placeholder_results(
    function: Function, facts: SourceFacts, comments_by_line: dict[int, list[Comment]],
) -> list[Result]:
    """Report the type of suspected placeholder and its TODO evidence."""

    pattern = function.body_pattern
    kind = _placeholder_kind(pattern)
    if pattern is None or kind is None:
        return []
    nearby = _nearby_notes(function, facts, comments_by_line)
    marker, description = _todo_details(pattern, nearby)
    return [Result(pattern.line, pattern.column, 8, "review", "placeholder_candidate", {
        "function_line": function.line,
        "kind": kind,
        "todo_marker": marker,
        "todo_description": description,
    })]


def _function_results(facts: SourceFacts) -> list[Result]:
    """Apply the code rules to each function whose syntax was recovered fully."""

    comments_by_line = defaultdict(list)
    for comment in facts.comments:
        comments_by_line[comment.end_line].append(comment)
    return [
        result
        for function in facts.functions if function.complete
        for result in [
            *_if_results(function),
            *_brace_results(function),
            *_placeholder_results(function, facts, comments_by_line),
        ]
    ]


def review_source(facts: SourceFacts) -> list[Result]:
    """Combine structural findings, observations, and incomplete-source locations."""

    return [
        *_function_results(facts),
        *_comment_results(facts),
        *(Result(line, column, None, "incomplete", "parse_incomplete")
          for line, column in sorted(facts.parse_errors)),
    ]
