# AgentCodingStandard (ACS)

[中文](README-CN.md)

ACS provides English project work specifications and coding standards, with optional Chinese translations for reference.

## Installation and Deployment Process

A first installation must complete stages 1 through 3 in order. Follow stage 4 when updating an existing installation.

### 1. Install the files and create a Git baseline

- **1-1** Use `git clone` to obtain ACS and check out the revision the target project will adopt. Use that revision for the standards and tools.
- **1-2** Append the [English ACS section](ACS/standards/AGENTS.md) to the target project's root `AGENTS.md`. Keep the original text and both ACS markers. Append to the end by default, or add it at the beginning if the user requests it. Create the file from the template only if it is missing.
- **1-3** Copy `CODE_STANDARDS.md`, `FRONTEND_STANDARDS.md`, and `PROJECT_SETTINGS.md` from the [English standards directory](ACS/standards/standards/) to the target project's `standards/`. If a destination document already exists, incorporate the ACS rules while preserving project-specific content. Ask whether the user wants the Chinese translations. If selected, copy the [reference directory](ACS/standards/standards/CN/) to the target project's `standards/CN/`. Follow the English standards for project work.
- **1-4** Copy `ACS_Init.py`, `disk_project.py`, `scan_disk_space.py`, and `watch_disk_quota.py` from the shared tools directory to the target project's `standards/tools/`. The structure review tool is also required. Copy `scan_structure.py`, `facts.py`, `rules.py`, `syntax.py`, `requirements.txt`, and the tool's `README.md` to the same directory. [Shared tools](ACS/standards/tools/) · [Tool guide](ACS/standards/tools/README.md)
- **1-5** With Python 3.11 or later, run `python -m pip install -r standards/tools/requirements.txt` from the target project's root to install the structure review tool's dependencies.
- **1-6** Check the target project's Git status. Use its existing history if it has a repository. Otherwise, run `git init`, review the files to stage under the project's tracking rules, and commit the existing project and installed ACS files as a baseline.

### 2. Initialize and start the listener

- **2-1** Run the initializer from the target project's root. Pass the path to the ACS checkout as `--source`.

  ```sh
  python standards/tools/ACS_Init.py --source "<ACS checkout>" --lang en
  ```

  The initializer prints the operating system and available disk space, then waits for input. For a first installation, press Enter to accept 16 GiB or enter a value such as `24 GiB`. Set and save the quota even if the scan cannot read the disk. The initializer creates the target project's local `standards/ACS_PROJECT.json` with its adopted revision, quota, measurement scope, and thresholds.

- **2-2** After initialization succeeds, run the command below from the target project's root. It checks whether this project's listener is already running, reuses it if active, and starts one only when needed. Use the same command before each subsequent task as directed by `AGENTS.md`. [Disk quota and listener settings](ACS/standards/standards/PROJECT_SETTINGS.md)

  ```sh
  python standards/tools/watch_disk_quota.py ensure-running
  ```

### 3. Customize the standards and verify the installation

- **3-1** Review the target project's layout and existing conventions. Ask the user separately whether a project layout standard is needed and which coding rules should change. Confirm the details. When a layout standard is requested, write the agreed rules in English in `standards/PROJECT_LAYOUT.md` and register it in the ACS section.
- **3-2** Get separate user authorization before moving files or directories to align the project structure. Skip the move if there are no layout changes or the user does not authorize it.
- **3-3** After alignment or after skipping it, confirm the coding changes with the user and update the agreed rules. Update the structure scanner's rules whenever a changed rule is checked programmatically.
- **3-4** Verify the instructions, links, marker, and listener. Confirm that the structure review tool and its dependencies are installed, then run the target project's actual build, tests, or startup procedure. If no runnable command can be found, ask the user for one and keep verification pending until it runs successfully and the result is confirmed.

### 4. Update an existing installation

- **4-1** Compare the adopted revision with the new one. Locate the old ACS rules first if the labels are missing.
- **4-2** If the disk listener is installed, run `python standards/tools/watch_disk_quota.py stop` from the target project's root.
- **4-3** Update the English standards, any selected translations, and shared tools. Synchronize the labeled ACS section while preserving project-specific content. If Git tracks a legacy project marker, use `git rm --cached -- standards/ACS_PROJECT.json` to keep the file locally and remove it from tracking.
- **4-4** Follow step 1-5 to install the structure review tool's dependencies.
- **4-5** Follow steps 2-1 and 2-2 to initialize again and start the listener. Initialization carries forward the existing quota and measurement scope.
- **4-6** Repeat the checks in step 3-4.
