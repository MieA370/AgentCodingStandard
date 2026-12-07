<!-- BEGIN ACS -->
# ACS Project Work Specifications

**ACS** stands for **AgentCodingStandard**. The standards referenced in this section are in [standards/](standards/).

## Mandatory Coding Standards

**Before editing source code for a development task, read the coding standards in full.** Read the current version for each task and follow its rules for code organization, development phases, testing, and acceptance. [Coding standards](standards/CODE_STANDARDS.md)

## Task-Specific Standards

Read each matching standard in full before starting the phase it governs. For mixed tasks, apply the standard to the relevant phase. Match entries by the work and its expected outcome as well as the files and directories it affects.

| Applies to | Required file | Directory and project paths |
| --- | --- | --- |
| Design, implementation, maintenance, or acceptance of a Web or desktop frontend, including UI behavior, accessibility, and performance | [Frontend task standard](standards/FRONTEND_STANDARDS.md) | [Standards directory](standards/). Use the frontend file and directory index in the standard to locate project artifacts. |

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

The LLM must maintain the [ACS project marker](standards/ACS_PROJECT.json) even without a separate user request. If the marker is missing, incomplete, or stale, identify the values from the [project settings sources](standards/PROJECT_SETTINGS.md#marker-field-sources), write the marker, and read it back to verify it. Each scalar field must have a value. JSON null values are prohibited. Use the specified record location for quota readings and estimates.

When the project gives no quota, the LLM must query the workspace or filesystem and measure the volume available to the task and the project's usage. Calculate the quota from those readings. If readings are unavailable, write the estimated total project usage as a whole number of bytes, record its basis, and continue. [Quota acquisition](standards/PROJECT_SETTINGS.md#obtain-a-disk-quota)

The LLM must run the disk space scanner when initializing the project marker, before starting each task, and before completing it. Record the free space on the working volume, workspace usage, and the space available to the project. With measured inputs, available project space is the smaller of the free disk space and the remaining quota, with a minimum of zero. If readings are unavailable, record the missing readings and the basis of the estimate and continue. [Disk space scan](standards/PROJECT_SETTINGS.md#disk-space-scan)

When the project exceeds a configured or enforced quota, clean up redundant files confirmed to be regenerable for the task or project, then measure again. Before cleaning, verify the absolute paths and purpose of the files. Preserve source code, project documentation, Git history, and user data. If the project still exceeds the quota, record the remaining usage and any other items that can be cleaned up. Refresh measured or estimated quotas when newer evidence is available.

## Windows Tooling

Prefer WSL for shell operations on Windows files when it supports the task. Use native Windows tools for operations that depend on Windows APIs, services, devices, or shell semantics. If WSL is unavailable or unsuitable, use the narrowest suitable alternative.
<!-- END ACS -->
