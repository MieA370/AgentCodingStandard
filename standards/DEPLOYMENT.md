# Deploy ACS in a Project

[中文](DEPLOYMENT-CN.md)

## First deployment

1. Obtain the ACS files from a selected Git tag or commit. Use that revision for all the standards copied into the project.
2. At the target project root, merge the ACS reading index, deployment and marker links, and applicable work rules into the project's `AGENTS.md`. For a new project, use the [ACS root instructions](../AGENTS.md) as the starting point. Preserve any project-specific instructions when merging.
3. Copy the standards into the target project's `standards/` directory using the source filenames. The standard pairs are `AGENTS-CN.md` (with the root `AGENTS.md`), `CODE_STANDARDS.md` and `CODE_STANDARDS-CN.md`, `FRONTEND_STANDARDS.md` and `FRONTEND_STANDARDS-CN.md`, and `DEPLOYMENT.md` and `DEPLOYMENT-CN.md`. Use the task index to decide when each standard must be read.
4. Copy the [ACS project marker](ACS_PROJECT.json) to the project's `standards/` directory. The LLM must determine and write the values even without a separate user request, following the [marker requirements](../AGENTS.md#acs-initialization). Set the source of the ACS files and the tag or commit actually deployed. For a project with a disk quota, set the limit in bytes, measurement tree, counted and excluded paths, and record location from its existing settings or documentation. A relative measurement root starts at the project root, and the counted and excluded paths start at the measurement root. An empty included list covers the whole tree and an empty excluded list keeps all included paths. For a project without a quota, leave `DiskQuotaLimitBytes.val` as `null`.
5. To deploy the optional structure review tool, place its Python files, `requirements.txt`, `README.md`, and `.gitignore` in `standards/tools/`. Install the dependencies as described in `standards/tools/README.md`. Local acceptance scripts, reports and caches belong in the source development workspace.

## Update an existing deployment

1. Compare the revision in the project's marker with the revision being deployed. Merge the changes to the reading index and referenced standards, retaining the project's rules and documents.
2. Update the source revision in `standards/ACS_PROJECT.json`. Carry forward the project's quota and measurement settings. If the project records these settings in an older marker or its work instructions, transfer those values to the corresponding JSON fields.

## Verify the deployment

- Check the links from the project root `AGENTS.md` to the marker, deployment guide and required standards. Check links back to the root instructions and update their heading anchors if the project uses different headings.
- Read the marker saved in the target project and confirm that it is valid JSON and records the deployed revision and the project's quota state.
