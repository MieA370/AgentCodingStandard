# Project Work Specifications

[中文](standards/AGENTS-CN.md)

**ACS** is the standard abbreviation for **AgentCodingStandard**. Use this file as the reading index and store the referenced standards in [standards/](standards/).

The English and Chinese versions of each standard satisfy the same reading requirement.

## ACS Initialization

When first adopting ACS, place the standards in the project's `standards/` directory, adapt the root `AGENTS.md` to the project, and fill in each `val` in the [ACS project marker](standards/ACS_PROJECT.json) according to its `description`. Follow the [first deployment instructions](standards/DEPLOYMENT.md#first-deployment) for the file list and setup order.

**The LLM must check the project marker when starting work in an ACS project.** During initial deployment or an update, or when the marker is missing, incomplete, or out of date, the LLM must determine the values and write them to `standards/ACS_PROJECT.json`, even without a separate user request. Use the actual ACS source and adopted revision, repository settings, and project documentation as evidence. Preserve still-valid project settings. Use the defaults described in the marker for values that cannot be established.

## ACS Deployment and Updates

Follow the [deployment guide](standards/DEPLOYMENT.md) to deploy or update the standards and [verify the result](standards/DEPLOYMENT.md#verify-the-deployment). When updating, preserve project-specific rules and quota settings and update the adopted version in the project marker.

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
- Commit task changes to the repository that owns the affected files. Stage only task files allowed by the project's tracking policy, using explicit paths. Before committing, check `git diff --cached --name-status` and unstage any out-of-scope files.
- Follow Article 15 of the [coding standards](standards/CODE_STANDARDS.md) for per-module commits and acceptance when developing multiple new features.
- Use project-defined locations for project files, temporary scripts and data, build and release outputs, intermediate files, dependency caches, and test instances. Keep writes within task-authorized paths. Shared tools may be read and run from existing system locations.

## Testing Operations

1. Before testing a new version, verify that the running instances and components exercised by the test are the intended versions. If older instances could receive test requests, share the same runtime directory, or otherwise affect the results, stop or isolate those instances according to the project's procedure. Confirm the interference has been removed before testing.
2. Use available test interfaces for application logic. For behavior that depends on actual pointer or keyboard input, verify it through the running interface with the project's UI testing tools.
3. Follow [CODE_STANDARDS.md](standards/CODE_STANDARDS.md) for the language and commenting requirements of project-level test and tool scripts, including temporary acceptance scripts.

## Disk Quota

Record the project-defined quota limit, directory tree to measure, and which files count toward it in the [ACS project marker](standards/ACS_PROJECT.json). Use the measurement record location given there for task readings.

Before starting and before completing each task in a project with a quota, measure and record the free space on the volume used for the work, the project's measured usage, and the space available to the project. Available project space is the smaller of the free disk space and the remaining quota, with a minimum of zero.

When the quota is exceeded, clean up redundant files confirmed to be regenerable for the task or project, then measure again. Before cleaning, verify the absolute paths and purpose of the files. Preserve source code, project documentation, Git history, and user data. If the project still exceeds the quota, record the remaining usage and any other items that can be cleaned up.

## Windows Tooling

Prefer WSL for shell operations on Windows files when it supports the task. Use native Windows tools for operations that depend on Windows APIs, services, devices, or shell semantics. If WSL is unavailable or unsuitable, use the narrowest suitable alternative.
