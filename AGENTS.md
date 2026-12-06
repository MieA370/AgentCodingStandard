# GUIShell Project Work Specifications

## Mandatory Coding Standards

**Any development task must first fully read [CODE_STANDARDS.md](CODE_STANDARDS.md) in the root directory of this repository before editing source code.** This index always points to `./CODE_STANDARDS.md` in the current repository. Re-read it for each task, and the current file prevails. The rules for code organization, development phases, testing, and acceptance are subject to that file. See also [Project Directory Specifications](docs/project-structure/PROJECT_LAYOUT.md).

## Git and Local Writes

- Project work uses only the Git and local write scopes described in this document. The assistant must not add approval thresholds on its own, narrow the deployment scope authorized by the user, or disable official features without authorization. Treating self-added restrictions as project requirements constitutes overreach and delivery acceptance failure.
- Each branch directory has an independent Git repository. Task changes are committed to the corresponding repository, and only files involved in this task are staged by explicit path. Before committing, use `git diff --cached --name-status` to verify the staged list.
- Multi-feature development is executed according to Article 15 of [CODE_STANDARDS.md](CODE_STANDARDS.md). After completing each functional module, stage and commit only the changes involved in that module; start writing the next module only after a successful commit. After all functional code is written, conduct testing and acceptance uniformly.
- Git includes only source code and dependency description or lock files, such as source files under `src/`, runtime configurations accompanying the source code, project compilation manifests and dependency locks, and `VERSION_LOCK.json` and `global.json` in the root directory. README, this document, coding standards, other documentation, non-project referenced resources, build artifacts, caches, and temporary test data must all remain local. If these files appear in the staged list, unstage them before committing.
- Project files, temporary scripts, build artifacts, caches, and test instances may only be written to directories authorized for this task in the workspace; writing to external directories is prohibited. Shared tools may be read and run from existing system locations; caches and temporary data controllable by this project are centralized in `.dev/` in the current repository.

## Testing Operations

1. When verifying button actions and frontend logic, preferentially call the reserved test interfaces directly. When verifying behavior that depends on actual mouse or keyboard input, such as whether keyboard input gets stuck, use ComputerUse operations for acceptance.
2. Project-level test scripts and tool scripts uniformly use Python/sh, including temporary acceptance scripts written for this task. When writing them, include complete comments according to [CODE_STANDARDS.md](CODE_STANDARDS.md).

## Disk Quota

The GUIShell workspace is allowed to occupy **64 GiB (17,179,869,184 bytes)**. The quota is based on the entire `D:/program/GUIShell`, including the main repository, branch repositories, Git objects, source code, resources, dependency caches, build artifacts, and test instances. Newly added branches share this 64 GiB.

Before each task starts and before task execution is completed, actually check and record the available space of the working directory, the space already occupied by the project, and the allocatable space for the project. Allocatable space is the smaller of the available bytes of the working directory and the remaining bytes of the project quota, with a minimum of zero.

When working on Windows, choose command-line tools in this order: WSL.exe > git bash > powershell

When the quota is exceeded, the Agent must clean up redundant files that are confirmed to be regenerable for this task or project, expired builds, temporary scripts, caches, and test files, and then re-test. Before cleaning, verify the absolute paths of targets and file purposes, and retain source code, project documentation, Git history, and user data. If the limit is still exceeded after cleaning generated artifacts, record the remaining occupancy and cleanable items.
