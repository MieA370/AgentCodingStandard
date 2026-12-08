# 项目设置

本译文供对照阅读，以英文规范为准。ACS 将所采用的来源和版本、配额、统计范围和清理警戒线写入目标项目本机的 `standards/ACS_PROJECT.json`。监听器在同一文件记录后续读数。

## 磁盘配额配置

| 字段 | 含义 |
| --- | --- |
| `ACSSource` 与 `AdoptedRevision` | 所采用的 ACS 仓库及 Git 版本。 |
| `DiskQuotaLimitBytes` | 项目配额的整数字节数。首次部署默认 16 GiB。 |
| `DiskQuotaRoot` | 统计根目录。默认是相对项目根目录的 `.`，也可以使用绝对路径。 |
| `DiskQuotaIncludedPaths` 与 `DiskQuotaExcludedPaths` | 相对于统计根目录的计入和排除路径。空计入列表表示整棵目录树，排除优先。 |
| `DiskQuotaSuggestedCleanupPercent` | 剩余百分比达到或低于该值时建议清理，默认 20。 |
| `DiskQuotaRequiredCleanupPercent` | 剩余百分比达到或低于该值时必须清理，默认 10。 |

警戒线填写 1 到 100 的整数，且必须清理的阈值低于建议清理的阈值。监听器汇总范围内文件的逻辑大小，跳过符号链接、Windows 目录联接和统计根目录下挂载的其他文件系统。

## 磁盘监听

每次任务开始前，从项目根目录运行以下命令。

```sh
python standards/tools/watch_disk_quota.py ensure-running
```

`ensure-running` 先检查当前项目的监听状态，已运行就复用，只有未运行时才启动。两种情况成功后都输出 `running`。监听器启动后立即检查，此后每 10 秒检查一次，扫描之间不重叠。任务结束后继续运行。使用 `status` 查询当前状态，使用 `stop` 停止。主机或 WSL 环境重启后再次运行 `ensure-running`。日志保存在 `standards/.acs-runtime/disk-listener.log`。

监听器将检查时间、可用读数、错误和警戒等级记入 `DiskQuotaStatus.val`。首次取得完整读数前，警戒等级为不可用。取项目配额剩余空间与工作卷可用空间中的较小值，与按项目配额计算的警戒线比较。读取失败时记录错误并保留上次确认的警告。下一次成功读取时更新警告，两项读数均恢复正常时清除警告。警告写入失败时，下一次检查会重试。

`scan_disk_space.py` 输出操作系统类型和版本，以及当前工作目录所在文件系统的可用字节数。Windows 输出还包含盘符。磁盘工具使用 Python 3.11 或更高版本及标准库。
