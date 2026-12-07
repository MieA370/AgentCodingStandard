# AgentCodingStandard (ACS)

[中文版](README-CN.md)

ACS provides working and coding standards to add to a project's agent instructions. The source repository contains the English and Chinese release templates under `ACS/`.

## Installation and Deployment Process

### First installation

1. Choose one language and obtain its template from the Git tag or commit you want to adopt. Use the same revision for the standards and tools. [English template and reading index](ACS/EN/AGENTS.md)
2. Read the target project's existing rules and settings. Copy `CODE_STANDARDS.md`, `FRONTEND_STANDARDS.md`, and `PROJECT_SETTINGS.md` from the selected template's `standards/` directory to the same path in the target project. If a destination document already exists, incorporate the ACS rules while preserving the project's additions. Copy the template's `ACS_PROJECT.json` to that directory only if the target project has no marker.
3. If the target project has a root `AGENTS.md`, preserve all of its contents and append the selected template at the end, separated by a blank line. Include the `BEGIN ACS` and `END ACS` comments to identify the appended section for future updates. Create a root `AGENTS.md` from the selected template only if the target project has no such file.
4. Copy [scan_disk_space.py](ACS/tools/scan_disk_space.py) to the target project's `standards/tools/`. This required script uses Python 3.11 or later and needs no third-party packages.
5. Initialize the target project's marker and verify the installation using the steps below.

### Initialize the project marker

1. The LLM must obtain the field values and write them to the target project's `standards/ACS_PROJECT.json` even without a separate user request. Identify the ACS repository and revision actually used, read the target project's existing settings, and carry forward values that still apply. [Field sources and settings](ACS/EN/standards/PROJECT_SETTINGS.md#marker-field-sources)
2. Run the disk space scan from the target project root to measure free bytes on the working volume and allocated workspace bytes. The command below uses the default scope. For a custom scope, pass the configured workspace root and the paths to include or exclude. [Disk space scan](ACS/EN/standards/PROJECT_SETTINGS.md#disk-space-scan)

   ```sh
   python standards/tools/scan_disk_space.py
   ```

3. Use the target project's quota if provided. Otherwise, query the workspace or filesystem quota and calculate the limit using the readings. If the required readings are unavailable, write an estimate of the project's expected total usage as whole bytes, set the source to `estimate`, record the basis, and finish initialization. [Quota acquisition](ACS/EN/standards/PROJECT_SETTINGS.md#obtain-a-disk-quota)
4. Read back the saved marker and parse it as JSON. Confirm the ACS source and revision, a numeric quota with its source, and the measurement settings. Each scalar field must have a value. JSON `null` values are prohibited. The release templates use empty strings and arrays as placeholders. Project values go in the target project's copy. [Release marker template](ACS/EN/standards/ACS_PROJECT.json)
5. Verify the links from the appended ACS section to the installed marker and the selected language's standards. Verify that the required scanner was installed and run.

### Update an existing installation

Compare the currently adopted revision with the selected release. Update the installed standards and disk space scanner, and synchronize the section between the `BEGIN ACS` and `END ACS` comments. Preserve project-specific rules, documents, and settings. For older installations without those comments, identify the existing ACS rules before updating them. If none are present, follow the first installation steps. Follow the marker initialization steps to scan again, update the adopted revision, and verify the installation.

### Install the optional structure review tool

1. Copy `scan_structure.py`, `facts.py`, `rules.py`, `syntax.py`, and `requirements.txt` from [`ACS/tools/`](ACS/tools/) to the target project's `standards/tools/`. Copy the tool README for the same language. [English tool README](ACS/EN/standards/tools/README.md)
2. With Python 3.11 or later, install the dependencies from the target project's root and follow the installed tool README.

   ```sh
   python -m pip install -r standards/tools/requirements.txt
   ```
