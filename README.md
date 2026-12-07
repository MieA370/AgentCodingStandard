[EN](README.md) [中文](README-CN.md)

# AgentCodingStandard (ACS)

ACS provides shared work procedures and coding standards for agents. Adapt the standards to the project's needs and keep the file index up to date.

## Structure

- [AGENTS.md](AGENTS.md) is the project entry point and indexes required reading by task. [中文](standards/AGENTS-CN.md)
- [ACS_PROJECT.json](standards/ACS_PROJECT.json) records the adopted ACS version and project disk quota.
- [standards/](standards/) contains all ACS standards documents.
  - [CODE_STANDARDS.md](standards/CODE_STANDARDS.md) contains the shared coding and acceptance standards for development tasks. [中文](standards/CODE_STANDARDS-CN.md)
  - [FRONTEND_STANDARDS.md](standards/FRONTEND_STANDARDS.md) is required for the frontend tasks listed in the index. [中文](standards/FRONTEND_STANDARDS-CN.md)
- [Structure review tool](standards/tools/README.md) reports line-level findings for machine-checkable coding rules.

## Use in a project

Follow the [ACS deployment guide](standards/DEPLOYMENT.md) to install the standards in a project, fill in its marker file, or update an existing installation. [中文](standards/DEPLOYMENT-CN.md)

## Initialize a project

1. Copy the published files and directories to the project root, excluding `README.md` and `README-CN.md`.
2. Adapt the [project work specifications](AGENTS.md) and the [standards documents](standards/) to the project.
3. The LLM must determine and write the project values to the [ACS project marker](standards/ACS_PROJECT.json), even without a separate user request. [Marker requirements](AGENTS.md#acs-initialization)
