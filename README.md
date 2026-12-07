[EN](README.md) [中文](README-CN.md)

# AgentCodingStandard (ACS)

ACS provides shared work procedures and coding standards for agents. Adapt the standards to the project's needs and keep the file index up to date.

## Structure

- [AGENTS.md](AGENTS.md) is the project entry point and indexes required reading by task. [中文](standards/AGENTS-CN.md)
- [standards/](standards/) contains all ACS standards documents.
  - [CODE_STANDARDS.md](standards/CODE_STANDARDS.md) contains the shared coding and acceptance standards for development tasks. [中文](standards/CODE_STANDARDS-CN.md)
  - [FRONTEND_STANDARDS.md](standards/FRONTEND_STANDARDS.md) is required for the frontend tasks listed in the index. [中文](standards/FRONTEND_STANDARDS-CN.md)
- [Structure review tool](standards/tools/README.md) reports line-level findings for machine-checkable coding rules.

## Use in a project

Merge the relevant `AGENTS.md` entries into the project's root `AGENTS.md`. Copy the `standards/` directory to the project root, preserving its relative paths. Use the task index to select required reading and add links to project-specific files and directories where helpful.
