# Project Work Specifications

[中文](standards/AGENTS-CN.md)

**ACS** is the standard abbreviation for **AgentCodingStandard**. Store all ACS standards documents in [standards/](standards/) and use this root file as the reading index.

The English and Chinese versions of each standard satisfy the same reading requirement.

## Mandatory Coding Standards

**Before editing source code for a development task, read the coding standards in full.** Read the current version for each task and follow its rules for code organization, development phases, testing, and acceptance. [English](standards/CODE_STANDARDS.md) · [中文](standards/CODE_STANDARDS-CN.md)

## Task-Specific Standards

Read each matching standard in full before starting the phase it governs. For mixed tasks, apply the standard to the relevant phase. Match entries by the work and its expected outcome as well as the files and directories it affects.

| Applies to | Required file | Directory and project paths |
| --- | --- | --- |
| Design, implementation, maintenance, or acceptance of a Web or desktop frontend, including UI behavior, accessibility, and performance | [Frontend task standard](standards/FRONTEND_STANDARDS.md) · [中文](standards/FRONTEND_STANDARDS-CN.md) | [Standards directory](standards/). Use the frontend file and directory index in the standard to locate project artifacts. |

Register additional task standards in this table with their reading condition, file link, and directory or project path index. Use repository-relative paths so the links resolve in the project using ACS.

## Git and Local Writes

- Project work must stay within the Git and local write scopes authorized for the task. The assistant must not add approval thresholds on its own, narrow the deployment scope authorized by the user, or disable official features without authorization. Treating self-added restrictions as project requirements constitutes overreach and delivery acceptance failure.
- Commit task changes to the repository that owns the affected files. Stage only files involved in the task by explicit path. Before committing, use `git diff --cached --name-status` to verify the staged list.
- Multi-feature development is executed according to Article 15 of [CODE_STANDARDS.md](standards/CODE_STANDARDS.md). After completing each functional module, stage and commit only the changes involved in that module. Start writing the next module only after a successful commit. After all functional code is written, conduct testing and acceptance uniformly.
- Each project defines which files belong in Git. Check the staged list against that policy and unstage any files outside its scope before committing.
- Each project specifies where project files, temporary scripts, build artifacts, caches, and test instances may be written. Keep writes within the locations authorized for the task. Shared tools may be read and run from existing system locations.

## Testing Operations

1. Before testing a new version, verify that the running instances and components exercised by the test are the intended versions. If older instances could receive test requests, share the same runtime directory, or otherwise affect the results, stop or isolate those instances according to the project's procedure. Confirm the interference has been removed before testing.
2. Use available test interfaces for application logic. For behavior that depends on actual pointer or keyboard input, verify it through the running interface with the project's UI testing tools.
3. Follow [CODE_STANDARDS.md](standards/CODE_STANDARDS.md) for the language and commenting requirements of project-level test and tool scripts, including temporary acceptance scripts.

## Disk Quota

When a project sets a disk quota, it defines the quota, the directory tree to measure, and which files count toward it.

Before starting and before completing each task in a project with a quota, measure and record the free space on the volume used for the work, the project's measured usage, and the space available to the project. Available project space is the smaller of the free disk space and the remaining quota, with a minimum of zero.

When the quota is exceeded, clean up redundant files confirmed to be regenerable for the task or project, then measure again. Before cleaning, verify the absolute paths and purpose of the files. Preserve source code, project documentation, Git history, and user data. If the project still exceeds the quota, record the remaining usage and any other items that can be cleaned up.

## Windows Tooling

Prefer WSL for shell operations on Windows files when it supports the task. Use native Windows tools for operations that depend on Windows APIs, services, devices, or shell semantics. If WSL is unavailable or unsuitable, use the narrowest suitable alternative.
