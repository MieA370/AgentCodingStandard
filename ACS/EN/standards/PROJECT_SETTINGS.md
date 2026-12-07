# Project Settings

Use these rules to obtain and maintain the values in the [ACS project marker](ACS_PROJECT.json).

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

## Disk space scan

Run the required script from the target project's root. By default, it scans the current directory and reads free space on the volume holding that directory.

```sh
python standards/tools/scan_disk_space.py
```

For a custom scope, pass `DiskQuotaRoot.val` as the first argument. Use repeatable `--include` and `--exclude` arguments for the configured paths, relative to the workspace root. An empty include list covers the whole tree. Exclusions take precedence. If the task runs in a different directory from the workspace root, use `--working-directory` to select the volume for the free-space reading.

The script prints JSON. `disk_free_bytes` is the available space on the working directory's volume. `workspace_used_bytes` is the space allocated to files and directories in scope, in bytes. The scan counts each hard-linked file once and skips symbolic links, Windows directory junctions, and mounts on other filesystems. On a read failure, the script returns any available readings, names the missing measurements in `errors`, and exits with status 1. Record the missing readings and continue with the quota process below.

## Obtain a Disk Quota

1. **Look for a project quota.** Read the target project's `AGENTS.md` and the work instructions and configuration it points to. If it gives no direct link, search the project's documentation and configuration directories with `rg -n -i 'DiskQuota|disk quota|磁盘配额'`. When the project specifies a quota, convert it to whole bytes, write it to `DiskQuotaLimitBytes.val`, and write `project` to `DiskQuotaSource.val`.
2. **Query system quotas.** If the project gives no quota, identify the actual working volume and measurement scope. By default, measure the target project on that volume. Check any workspace or filesystem quota. On Windows, use the native `fsutil quota query D:` for the actual NTFS drive. On Linux, `quota -u` can report the current account's quota. For a filesystem with directory-tree quotas, query the applicable project limit. Use an enforced limit directly when it covers the measurement tree and mark it `filesystem`. For an account or shared workspace quota, use its remaining allowance in the next step. [Windows quota query](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/fsutil-quota) · [XFS quota query](https://man.archlinux.org/man/xfs_quota.8.en)
3. **Measure and calculate.** For a tree without its own hard limit, use the [disk space scan](#disk-space-scan) to obtain the working volume's available bytes `F` and the project's current usage in bytes `U` on that volume. If the workspace root and working directory are on different volumes, confirm the applicable quota scope and calculate with readings from the same working volume. When an account or shared-workspace allowance is known, cap `F` by that remaining allowance. Write `U + F` as the quota. Record `filesystem` when the calculation uses a system quota, or `volume` when it uses measured volume space.
4. **Estimate and continue when readings are unavailable.** Estimate total expected project usage from the files, dependency manifests, build outputs, and data directories still available. Include current usage and expected additions such as dependencies, caches, builds, and task data. Round up to whole bytes. For example, 512 MiB already used plus 1.5 GiB expected gives 2147483648 bytes. When the evidence is limited, still choose a plausible value from the available project and task scope. Write that number to `DiskQuotaLimitBytes.val`, mark the source `estimate`, record its basis, and complete initialization.

Check the quota and its source against the latest evidence at initialization. Use estimates for space planning and update them when stronger evidence becomes available.
