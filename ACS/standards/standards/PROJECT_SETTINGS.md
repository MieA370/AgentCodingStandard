# Project Settings

ACS initializes the target project's local `standards/ACS_PROJECT.json` with the adopted source and revision, quota, measurement scope, and cleanup thresholds. The listener records subsequent measurements in the same file.

## Disk quota configuration

| Field | Meaning |
| --- | --- |
| `ACSSource` and `AdoptedRevision` | Repository and Git revision of the adopted ACS checkout. |
| `DiskQuotaLimitBytes` | Project quota in whole bytes. First deployment defaults to 16 GiB. |
| `DiskQuotaRoot` | Measurement root. Defaults to `.` relative to the target project. An absolute path is also accepted. |
| `DiskQuotaIncludedPaths` and `DiskQuotaExcludedPaths` | Paths relative to the measurement root. An empty include list covers the whole tree. Exclusions take precedence. |
| `DiskQuotaSuggestedCleanupPercent` | Suggest cleanup at or below this remaining percentage. Default 20. |
| `DiskQuotaRequiredCleanupPercent` | Require cleanup at or below this remaining percentage. Default 10. |

The two cleanup percentages are whole numbers between 1 and 100. The required threshold must be lower than the suggested threshold. The listener sums logical file sizes within scope. It skips symbolic links, Windows directory junctions, and other filesystems mounted under the measurement root.

## Disk listener

Before each task, run the following from the project root.

```sh
python standards/tools/watch_disk_quota.py ensure-running
```

`ensure-running` checks the current project's listener, reuses it if active, and starts one only if stopped. It prints `running` in either case. The listener runs an initial check and checks every 10 seconds without overlapping scans. It continues after the task finishes. Use `status` to inspect its current state and `stop` to stop it. Run `ensure-running` again after a host or WSL environment restart. The listener log is in `standards/.acs-runtime/disk-listener.log`.

The listener stores the last check, available readings, errors, and warning level in `DiskQuotaStatus.val`. The level is unavailable until the first complete reading. It compares the smaller of project quota remaining and working volume free space with the configured percentages of the project quota. On a read failure, it records the error and keeps the last confirmed warning. The next successful check updates the warning or clears it if both readings are healthy. A failed warning write is also retried on the next check.

`scan_disk_space.py` prints the operating system type and version and the free bytes available on the filesystem holding its current working directory. Windows output also identifies the drive. The disk tools require Python 3.11 or later and use only the standard library.
