"""Describe the language-independent facts consumed by the ACS rules."""

from dataclasses import dataclass, field


# Each pair identifies a conditional compilation group and one of its branches.
BranchPath = tuple[tuple[int, int], ...]


@dataclass(frozen=True)
class IfSite:
    """Locate one if and record its relation to its enclosing if."""

    line: int
    column: int
    relation: str
    branches: BranchPath


@dataclass(frozen=True)
class BraceSite:
    """Locate an opening brace by its depth in the current function."""

    line: int
    column: int
    depth: int


@dataclass(frozen=True)
class Comment:
    """Describe a comment's position relative to neighboring code."""

    line: int
    column: int
    end_line: int
    end_column: int
    text: str


@dataclass
class CodeLine:
    """Track the first and last code tokens beginning or ending on a line."""

    first_column: int
    last_column: int
    first_token: str


@dataclass(frozen=True)
class BodyPattern:
    """Record an empty body or a single statement that might be a placeholder."""

    line: int
    column: int
    kind: str
    text: str = ""


@dataclass
class Function:
    """Collect structural facts from one function, method, or closure body."""

    line: int
    end_line: int
    column: int
    end_column: int
    complete: bool = True
    ifs: list[IfSite] = field(default_factory=list)
    braces: list[BraceSite] = field(default_factory=list)
    body_pattern: BodyPattern | None = None


@dataclass
class SourceFacts:
    """Keep per-file structural facts and locations of incomplete syntax."""

    functions: list[Function] = field(default_factory=list)
    comments: list[Comment] = field(default_factory=list)
    code_lines: dict[int, CodeLine] = field(default_factory=dict)
    parse_errors: set[tuple[int, int]] = field(default_factory=set)
