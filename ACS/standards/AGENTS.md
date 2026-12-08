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

## Subagent Collaboration

- **Proactively start subagents when the conditions are met.** At the start of substantive work and when new independent work emerges, identify subtasks with clear boundaries. Where user authorization and platform rules permit, start a subagent when parallel work can shorten delivery time or independent review can improve confidence in acceptance. Handle small or tightly coupled work directly when delegation offers little benefit. Continue directly if subagents are unavailable.
- Follow Article 23 of the [coding standards](standards/CODE_STANDARDS.md) for task assignment, write isolation, integration, and acceptance. Give each subagent the context, scope, deliverable, and acceptance criteria it needs. Continue other independent work while the subagents run. The primary agent owns integration and verifies the overall result.
- When developing multiple new features, follow Article 15 of the [coding standards](standards/CODE_STANDARDS.md). Commit the current module before any agent begins writing the next one. Subagents may investigate later modules in parallel on a read-only basis. Test and accept all modules together after implementation is complete.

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

Before starting each task, run `python standards/tools/watch_disk_quota.py ensure-running` from the project root. This command checks whether the project already has a running listener. It reuses an active instance and starts one only if the listener is stopped. A `running` result confirms the listener is ready. The listener checks the workspace and updates the local `standards/ACS_PROJECT.json` and the warning in this file. [Disk quota settings](standards/PROJECT_SETTINGS.md)

When the listener suggests cleanup, notify the user and record the warning. When cleanup is required, prioritize confirmed regenerable project or task files. Verify the absolute paths and file purpose before cleaning. Preserve source code, project documents, Git history, and user data. Use the listener's next reading to confirm the result and report any remaining quota issue.

## Windows Tooling

Prefer WSL for shell operations on Windows files when it supports the task. Use native Windows tools for operations that depend on Windows APIs, services, devices, or shell semantics. If WSL is unavailable or unsuitable, use the narrowest suitable alternative.
<!-- END ACS -->
