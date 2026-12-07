# 在项目中部署 ACS

[English](DEPLOYMENT.md)

## 首次部署

1. 从选定的 Git 标签或提交获取 ACS 文件。复制到项目的各份规范使用同一版本。
2. 将 ACS 的阅读索引、部署和标记文件链接及适用的工作规则合并到目标项目根目录的 `AGENTS.md`。新项目可从 [ACS 根目录工作规范](../AGENTS.md)开始。已有项目在合并时保留原有的项目规则。
3. 将规范按原文件名复制到目标项目的 `standards/` 目录。包括与根目录 `AGENTS.md` 配套的 `AGENTS-CN.md`、编码规范 `CODE_STANDARDS.md` 和 `CODE_STANDARDS-CN.md`、前端规范 `FRONTEND_STANDARDS.md` 和 `FRONTEND_STANDARDS-CN.md`，以及部署说明 `DEPLOYMENT.md` 和 `DEPLOYMENT-CN.md`。按任务索引决定何时阅读各规范。
4. 使用 [ACS 项目标记文件](ACS_PROJECT.json)作为目标项目 `standards/ACS_PROJECT.json` 的模板。LLM 必须按[强制初始化流程](AGENTS-CN.md#acs-初始化)查找目标值、写入标记并重新读取核验。
5. 如需部署代码结构审查工具，将其 Python 文件、`requirements.txt`、`README.md` 和 `.gitignore` 放入 `standards/tools/`，按 `standards/tools/README.md` 安装依赖。开发用验收脚本、报告和缓存保留在来源工作区。

## 升级已有部署

1. 对照目标项目标记中的原版本和准备部署的新版本，合并阅读索引及所引用规范的改动，保留项目自己的规则和文档。
2. 按[强制初始化流程](AGENTS-CN.md#acs-初始化)将采用的新版本写入 `standards/ACS_PROJECT.json`。从项目已有的标记和工作规范中沿用配额与测量设置。

## 标记字段的数据来源

LLM 必须主动查找下列来源。采用本次任务明确给定的项目设置，其余值按实际部署的规范来源、目标项目现有配置和工作规范核实。已有标记记录的值在核实仍适用后沿用。

| 字段 | 从哪里获取 |
| --- | --- |
| `ACSSource` | 在 ACS 源检出中运行 `git -C "<ACS 源目录>" remote get-url origin` 读取仓库地址。使用发布归档时，从下载链接或项目部署记录取得来源仓库。 |
| `AdoptedRevision` | 在 ACS 源检出中运行 `git -C "<ACS 源目录>" rev-parse HEAD` 获取实际复制的提交。使用发布归档时填写实际下载的标签或提交。已有部署可从项目部署记录查找当时固定的版本。 |
| `DiskQuotaLimitBytes` 与 `DiskQuotaSource` | 按[主动获取磁盘配额](#主动获取磁盘配额)取得数字额度和来源。 |
| `DiskQuotaRoot` | 从项目配额设置中查找统计目录树。相对路径以目标项目根目录为基准，配额覆盖多个检出目录时使用项目指定的工作区根目录。无指定范围时填写 `.`。 |
| `DiskQuotaIncludedPaths` 与 `DiskQuotaExcludedPaths` | 按项目配额规则读取计入、排除的路径，填写相对于统计根目录的路径。计入列表为空时统计整个目录树，排除列表为空时保留所有已计入路径。 |
| `DiskQuotaMeasurementRecord` | 在目标项目说明中查找指定的任务或验收记录位置。无指定位置时填写 `task-result`，将读数或估算依据记入本次任务结果。 |

查阅上述来源后仍无法核实的规范来源或版本填写 `unverified`，并在任务记录中说明。适用范围已查明时，计入或排除列表可按上表使用空数组。单值字段必须有值，JSON 中禁止 `null`。

## 主动获取磁盘配额

1. **查找项目配额。** 读取目标项目的 `AGENTS.md` 及其中指向的工作说明和配置。如果没有直接链接，在项目文档和配置目录中用 `rg -n -i 'DiskQuota|disk quota|磁盘配额'` 查找。找到明确配额时，将上限换算成整数字节数写入 `DiskQuotaLimitBytes.val`，并将 `DiskQuotaSource.val` 写为 `project`。
2. **查询系统配额。** 没有项目配额时，确定实际工作卷和统计范围。默认统计目标项目根目录中位于该卷的文件。主动读取工作区或文件系统的配额。Windows 原生工具可用 `fsutil quota query D:` 查询对应 NTFS 卷，盘符以任务实际所在卷为准。Linux 可用 `quota -u` 查询当前账号配额，支持目录树配额的文件系统应查询对应的项目额度。适用于整个统计目录树的系统硬上限可直接采用，来源填 `filesystem`。账号或共享工作区配额则取实际剩余可写字节，供下一步计算。[Windows 配额查询](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/fsutil-quota) · [XFS 配额查询](https://man.archlinux.org/man/xfs_quota.8.en)
3. **实测并计算。** 对没有独立硬上限的目录树，读取工作卷可用字节 `F` 和项目当前占用字节 `U`。WSL 或 Linux 可运行 `df -P -B1 -- "<工作目录>"` 和 `du -sx -B1 -- "<统计根目录>"`。Windows 原生可用 `fsutil volume diskfree D:` 查询工作卷剩余空间，并按同一统计范围测量项目占用。若有已查明的账号或共享工作区配额，将 `F` 与其剩余额度取较小值。写入 `U + F`，并将来源标记为 `filesystem`（已计入系统配额）或 `volume`（使用工作卷实测值）。[Windows 卷可用空间查询](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/fsutil-volume)
4. **读取失败时估算并继续。** 实测数据取不到时，从仍能读取的项目文件、依赖清单、构建产物和数据目录预估项目总占用。把当前占用及预计新增的依赖、缓存、构建产物和任务数据计入，向上取整为字节数。例如当前 512 MiB、预计再增加 1.5 GiB 时填写 2147483648。依据有限时，仍须根据可判断的项目和任务规模选取一个可能值。把该数字写入 `DiskQuotaLimitBytes.val`，来源填 `estimate`，记录估算依据并继续完成初始化。

每次初始化时使用最新证据核对配额和来源。估算值用于安排空间，取得更可靠的数据后更新。

## 核对部署结果

- 从项目根目录的 `AGENTS.md` 检查标记文件、部署说明和必读规范的链接。核对返回根目录规范的链接，项目使用其他标题时同步修正锚点。
- 读取已写入目标项目的标记文件，确认它是有效 JSON，并记录了实际部署的版本和配额状态。
