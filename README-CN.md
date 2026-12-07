# AgentCodingStandard (ACS)

[EN](README.md)

ACS 是供 Agent 使用的通用工作规范与编码规范。可按项目需求调整条款，并同步更新文件索引。

## 目录结构

- [项目工作规范（中文）](standards/AGENTS-CN.md) 说明根目录 [AGENTS.md](AGENTS.md) 中的任务索引与工作要求。
- [ACS 项目标记文件](standards/ACS_PROJECT.json)记录采用的 ACS 版本和项目磁盘配额。
- [standards/](standards/) 存放 ACS 的所有规范子文档。
  - [编码规范（中文）](standards/CODE_STANDARDS-CN.md) 是开发任务共用的编码和验收规范。[English](standards/CODE_STANDARDS.md)
  - [前端任务规范（中文）](standards/FRONTEND_STANDARDS-CN.md) 是前端任务的条件必读规范。[English](standards/FRONTEND_STANDARDS.md)
- [代码结构审查工具](standards/tools/README.md) 对可程序审查的编码条款提供行级结果。

## 接入项目

按 [ACS 部署说明](standards/DEPLOYMENT-CN.md)安装规范、填写项目标记文件或升级已有部署。[English](standards/DEPLOYMENT.md)

## 初始化流程

1. 拉取除 `README.md` 和 `README-CN.md` 外的所有发布文件和目录至项目根目录。
2. 根据实际项目，修改[项目工作规范](AGENTS.md)和 [standards/](standards/) 中的规范子文档，以适配实际的开发项目。
3. 即使用户未单独说明，LLM 也必须自行判断并写入 [ACS 项目标记文件](standards/ACS_PROJECT.json)。[标记填写规则](standards/AGENTS-CN.md#acs-初始化)
