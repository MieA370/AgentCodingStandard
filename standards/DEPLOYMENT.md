# Deploy ACS in a Project

[中文](DEPLOYMENT-CN.md)

## First deployment

1. Obtain the ACS files from a selected Git tag or commit. Use that revision for all the standards copied into the project.
2. At the target project root, merge the ACS reading index, deployment and marker links, and applicable work rules into the project's `AGENTS.md`. For a new project, use the [ACS root instructions](../AGENTS.md) as the starting point. Preserve any project-specific instructions when merging.
3. Copy the standards into the target project's `standards/` directory using the source filenames. The standard pairs are `AGENTS-CN.md` (with the root `AGENTS.md`), `CODE_STANDARDS.md` and `CODE_STANDARDS-CN.md`, `FRONTEND_STANDARDS.md` and `FRONTEND_STANDARDS-CN.md`, and `DEPLOYMENT.md` and `DEPLOYMENT-CN.md`. Use the task index to decide when each standard must be read.
4. Copy the [ACS project marker](../ACS_PROJECT.md) to the project root. Fill in the ACS source and the selected tag or commit. If the project has a disk quota, fill in its limit, the directory tree to measure, the counted and excluded files, and where to record the measurements. Use the actual workspace scope when a quota covers more than one checkout. Projects without a quota can keep the quota fields unset.
5. To deploy the optional structure review tool, place its Python files, `requirements.txt`, `README.md`, and `.gitignore` in `standards/tools/`. Install the dependencies as described in `standards/tools/README.md`. Local acceptance scripts, reports and caches belong in the source development workspace.

## Update an existing deployment

1. Compare the revision in the project's marker with the revision being deployed. Merge the changes to the reading index and referenced standards, retaining the project's rules and documents.
2. Update the source revision in `ACS_PROJECT.md`. Carry forward the project's quota and measurement settings. If the project already records these settings in its previous instructions, transfer those values to the marker during adoption.

## Verify the deployment

- Check the links from the project root `AGENTS.md` to the marker, deployment guide and required standards. Check links back to the root instructions and update their heading anchors if the project uses different headings.
- Confirm that the marker identifies the deployed revision and the project's quota state.
