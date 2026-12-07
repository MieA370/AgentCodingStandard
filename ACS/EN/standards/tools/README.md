# ACS Code Structure Review

The tool scans a project tree and reports structural findings for Articles 2, 3, 7, and 8 of the ACS coding standards. It supports JavaScript, TypeScript, Java, Go, Rust, C, C++, and C#, including JSX and TSX.

## Run a scan

Use Python 3.11 or later. After installing the tool and its dependencies, run the following command from the project root. You can also use the absolute path to the script from another directory. By default, the tool uses the reported logical CPU count, up to 8 threads.

```sh
python standards/tools/scan_structure.py path/to/project
```

The tool saves JSON to `standards/tools/report/<directory-ID>/<directory-ID>-<scan-process-PID>.json`. The report directory sits next to the script, independent of the working directory and scan target. The directory ID is a UTC timestamp with microsecond precision in the format `YYYYMMDDTHHMMSS.ffffffZ`. The command prints it to standard output after saving the report.

The report sorts results by relative path, line, column, and article. Lines start at 1, and columns are UTF-8 byte positions starting at 1.

The tool selects a parser by file extension, including source files, headers, JSX, TSX, and C# files (`.cs`). For `.h` files, it reads `.acs-structure.json` in the scan root or the file specified with `--config`. The example sets C as the default and parses matching headers as C++.

```json
{
  "header_language": "c",
  "header_languages": {
    "engine/*": "cpp"
  }
}
```

Patterns use forward slashes and are case-sensitive, relative to the scan root. The `*` wildcard can span subdirectories. The first matching pattern takes precedence. A header with neither a matching pattern nor a default language is tagged `header_language_undetermined`.

## Read the results

- **Article 2** checks `if` statements per function, method, or closure. An `else if` counts as another `if`. C++23 `if consteval` and `if !consteval` each count as one `if`. C# top-level statements share an implicit entry point. Local functions and anonymous delegates are counted separately. The evidence identifies the relevant lines and their relationship. C/C++ and C# preprocessor directives are excluded. The scan counts only statements along a syntactically compatible conditional compilation path in parseable source.
- **Article 3** counts the opening brace of a function body as depth 1. Syntactic braces for object and compound literals and initializer lists also count. Text in strings and comments is excluded. Nested functions and closures have their own depth.
- **Article 7** reports comment locations. **Article 8** reports possible placeholders and `TODO` evidence. Both support manual review.
- The `summary` groups scanned, partially parsed, skipped, and failed files. Partial parses include error locations. File- or directory-level results that cannot be located on a line use `null` for line and column. The tool reads UTF-8 input with or without a BOM.

## Confirm and fix findings

After scanning, review the report, fix confirmed issues, and verify the corrections according to Article 5. [Coding standards](../CODE_STANDARDS.md)

## Maintain the rules

`syntax.py` extracts syntax and `rules.py` applies the shared checks. Update the checks and relevant acceptance cases in the same change whenever the [coding standards](../CODE_STANDARDS.md) add or modify a rule the tool can check.
