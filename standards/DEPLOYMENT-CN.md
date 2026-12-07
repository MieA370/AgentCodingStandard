# 在项目中部署 ACS

[English](DEPLOYMENT.md)

## 首次部署

1. 从选定的 Git 标签或提交获取 ACS 文件。复制到项目的各份规范使用同一版本。
2. 将 ACS 的阅读索引、部署和标记文件链接及适用的工作规则合并到目标项目根目录的 `AGENTS.md`。新项目可从 [ACS 根目录工作规范](../AGENTS.md)开始。已有项目在合并时保留原有的项目规则。
3. 将规范按原文件名复制到目标项目的 `standards/` 目录。包括与根目录 `AGENTS.md` 配套的 `AGENTS-CN.md`、编码规范 `CODE_STANDARDS.md` 和 `CODE_STANDARDS-CN.md`、前端规范 `FRONTEND_STANDARDS.md` 和 `FRONTEND_STANDARDS-CN.md`，以及部署说明 `DEPLOYMENT.md` 和 `DEPLOYMENT-CN.md`。按任务索引决定何时阅读各规范。
4. 将 [ACS 项目标记文件](ACS_PROJECT.json)复制到项目的 `standards/` 目录。即使用户未单独说明，LLM 也必须按[标记填写规则](AGENTS-CN.md#acs-初始化)自行判断并写入各字段。填写规范来源和实际部署的标签或提交。项目有磁盘配额时，从已有配置或说明中获取配额上限、统计目录树、计入和排除范围以及测量记录位置。项目未设置配额时，将 `DiskQuotaLimitBytes.val` 保持为 `null`。
5. 如需部署代码结构审查工具，将其 Python 文件、`requirements.txt`、`README.md` 和 `.gitignore` 放入 `standards/tools/`，按 `standards/tools/README.md` 安装依赖。开发用验收脚本、报告和缓存保留在来源工作区。

## 升级已有部署

1. 对照目标项目标记中的原版本和准备部署的新版本，合并阅读索引及所引用规范的改动，保留项目自己的规则和文档。
2. 更新 `standards/ACS_PROJECT.json` 中的规范版本，沿用项目配额和测量设置。已有项目把这些设置写在旧标记或工作规范中时，接入时将原有值填入 JSON 的对应字段。

## 核对部署结果

- 从项目根目录的 `AGENTS.md` 检查标记文件、部署说明和必读规范的链接。核对返回根目录规范的链接，项目使用其他标题时同步修正锚点。
- 读取已写入目标项目的标记文件，确认它是有效 JSON，并记录了实际部署的版本和配额状态。
