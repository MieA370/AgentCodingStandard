# Deploy ACS in a Project

[中文](DEPLOYMENT-CN.md)

## First deployment

1. Obtain the ACS files from a selected Git tag or commit. Use that revision for all the standards copied into the project.
2. At the target project root, merge the ACS reading index, deployment and marker links, and applicable work rules into the project's `AGENTS.md`. For a new project, use the [ACS root instructions](../AGENTS.md) as the starting point. Preserve any project-specific instructions when merging.
3. Copy the standards into the target project's `standards/` directory using the source filenames. The standard pairs are `AGENTS-CN.md` (with the root `AGENTS.md`), `CODE_STANDARDS.md` and `CODE_STANDARDS-CN.md`, `FRONTEND_STANDARDS.md` and `FRONTEND_STANDARDS-CN.md`, and `DEPLOYMENT.md` and `DEPLOYMENT-CN.md`. Use the task index to decide when each standard must be read.
4. Use the [ACS project marker](ACS_PROJECT.json) as the template for the target project's `standards/ACS_PROJECT.json`. The LLM must obtain the target values, write the marker, and read it back by following the [mandatory initialization steps](../AGENTS.md#acs-initialization).
5. To deploy the optional structure review tool, place its Python files, `requirements.txt`, `README.md`, and `.gitignore` in `standards/tools/`. Install the dependencies as described in `standards/tools/README.md`. Local acceptance scripts, reports and caches belong in the source development workspace.

## Update an existing deployment

1. Compare the revision in the project's marker with the revision being deployed. Merge the changes to the reading index and referenced standards, retaining the project's rules and documents.
2. Run the [mandatory initialization steps](../AGENTS.md#acs-initialization) to write the new source revision to `standards/ACS_PROJECT.json`. Use the project's existing marker and work instructions to carry forward its quota and measurement settings.

## Marker Field Sources

The LLM must look up the relevant sources below. Use project settings specified for the task, then verify the remaining values against the deployed source and the target project's current configuration or work instructions. Reuse an existing marker's values when they still describe the installation and the project.

| Field | Where to obtain the value |
| --- | --- |
| `ACSSource` | Read the repository URL from the ACS source checkout using `git -C "<ACS checkout>" remote get-url origin`. For an archive, use the repository from its download link or the project's deployment record. |
| `AdoptedRevision` | In the ACS source checkout, use `git -C "<ACS checkout>" rev-parse HEAD` for the revision copied. For an archive, use the tag or commit of the version actually downloaded. For an existing installation, look for the pinned revision in its deployment record. |
| `DiskQuotaLimitBytes` and `DiskQuotaSource` | Obtain the numeric quota and its source by following [Obtain a Disk Quota](#obtain-a-disk-quota). |
| `DiskQuotaRoot` | Find the measurement tree in the project quota settings. Interpret relative paths from the project root. Use the documented workspace root for multiple checkouts, or `.` when the project gives no scope. |
| `DiskQuotaIncludedPaths` and `DiskQuotaExcludedPaths` | Read the paths counted or excluded by the project's quota rules. Store them relative to the measurement root. An empty included list covers the whole tree, and an empty excluded list keeps the counted paths. |
| `DiskQuotaMeasurementRecord` | Look for a designated task or acceptance record. Use `task-result` to record the readings or estimate with the current task result when the project gives no location. |

Use `unverified` for the ACS source or revision when it cannot be established after these checks. Identify the missing information in the task record. An empty path list can represent the scope specified above. Each scalar field must have a value and JSON `null` is prohibited.

## Obtain a Disk Quota

1. **Look for a project quota.** Read the target project's `AGENTS.md` and the work instructions and configuration it points to. If it gives no direct link, search the project's documentation and configuration directories with `rg -n -i 'DiskQuota|disk quota|磁盘配额'`. When the project specifies a quota, convert it to whole bytes, write it to `DiskQuotaLimitBytes.val`, and write `project` to `DiskQuotaSource.val`.
2. **Query system quotas.** If the project gives no quota, identify the actual working volume and measurement scope. By default, measure the target project on that volume. Check any workspace or filesystem quota. On Windows, use the native `fsutil quota query D:` for the actual NTFS drive. On Linux, `quota -u` can report the current account's quota. For a filesystem with directory-tree quotas, query the applicable project limit. Use an enforced limit directly when it covers the measurement tree and mark it `filesystem`. For an account or shared workspace quota, use its remaining allowance in the next step. [Windows quota query](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/fsutil-quota) · [XFS quota query](https://man.archlinux.org/man/xfs_quota.8.en)
3. **Measure and calculate.** For a tree without its own hard limit, measure the working volume's available bytes `F` and the project's current usage in bytes `U`. In WSL or Linux, use `df -P -B1 -- "<working directory>"` and `du -sx -B1 -- "<measurement root>"`. On native Windows, use `fsutil volume diskfree D:` for the actual drive and measure the project within the same scope. When an account or shared-workspace allowance is known, cap `F` by that remaining allowance. Write `U + F` as the quota. Record `filesystem` when the calculation uses a system quota, or `volume` when it uses measured volume space. [Windows volume free space](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/fsutil-volume)
4. **Estimate and continue when readings are unavailable.** Estimate total expected project usage from the files, dependency manifests, build outputs, and data directories still available. Include current usage and expected additions such as dependencies, caches, builds, and task data. Round up to whole bytes. For example, 512 MiB already used plus 1.5 GiB expected gives 2147483648 bytes. When the evidence is limited, still choose a plausible value from the available project and task scope. Write that number to `DiskQuotaLimitBytes.val`, mark the source `estimate`, record its basis, and complete initialization.

Check the quota and its source against the latest evidence at initialization. Use estimates for space planning and update them when stronger evidence becomes available.

## Verify the deployment

- Check the links from the project root `AGENTS.md` to the marker, deployment guide and required standards. Check links back to the root instructions and update their heading anchors if the project uses different headings.
- Read the marker saved in the target project and confirm that it is valid JSON and records the deployed revision and the project's quota state.
