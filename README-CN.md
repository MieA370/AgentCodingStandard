# AgentCodingStandard (ACS)

[English](README.md)

ACS 提供可追加到项目 Agent 指令中的工作规范和编码规范。本仓库在 `ACS/` 下提供中英文两套发布模板。

## 安装部署流程

### 首次接入

1. 选择一种语言，从准备采用的 Git 标签或提交获取模板。规范和工具使用同一个版本。[中文模板与阅读索引](ACS/CN/AGENTS.md)
2. 读取目标项目已有的规则和设置。将所选模板 `standards/` 下的 `CODE_STANDARDS.md`、`FRONTEND_STANDARDS.md` 和 `PROJECT_SETTINGS.md` 复制到目标项目的相同路径。已有同名文档时，合入 ACS 规范并保留项目自有内容。目标项目缺少标记文件时，将所选模板的 `ACS_PROJECT.json` 复制到该目录。
3. 目标项目根目录已有 `AGENTS.md` 时，完整保留原内容，在文件末尾空一行后追加所选模板。连同 `BEGIN ACS` 和 `END ACS` 注释一起追加，方便后续定位和更新。仅当目标项目根目录没有 `AGENTS.md` 时，才使用所选模板新建该文件。
4. 将 [scan_disk_space.py](ACS/tools/scan_disk_space.py) 复制到目标项目的 `standards/tools/`。这是必备脚本，使用 Python 3.11 或以上版本，无需安装第三方依赖。
5. 按下文初始化目标项目的标记文件并核对接入结果。

### 初始化项目标记

1. 即使用户没有单独交代，LLM 也必须主动获取各字段的数据并写入目标项目的 `standards/ACS_PROJECT.json`。确认实际采用的 ACS 仓库和版本，查阅目标项目现有设置，沿用仍适用的值。[字段数据来源](ACS/CN/standards/PROJECT_SETTINGS.md#标记字段的数据来源)
2. 在目标项目根目录运行磁盘空间扫描，获取工作卷可用字节数和工作区已占用字节数。默认范围的命令如下。项目自定义统计范围时，按配置传入工作区根目录和计入、排除的路径。[磁盘空间扫描](ACS/CN/standards/PROJECT_SETTINGS.md#磁盘空间扫描)

   ```sh
   python standards/tools/scan_disk_space.py
   ```

3. 有项目配额时采用项目配额。项目未给出时，主动查询工作区或文件系统配额，并用实测读数计算。所需读数无法获得时，以整数字节写入项目预计总占用，来源填 `estimate`，记录估算依据后完成初始化。[配额获取流程](ACS/CN/standards/PROJECT_SETTINGS.md#主动获取磁盘配额)
4. 重新读取并解析保存的 JSON，核对规范来源与版本、数字配额及其来源、计量范围和记录位置。单值字段必须有值，JSON 中禁止 `null`。发布模板使用空字符串和空数组占位，实际值填写到目标项目的副本中。[发布用标记模板](ACS/CN/standards/ACS_PROJECT.json)
5. 核对追加的 ACS 规范段落能否链接到已接入的标记文件和所选语言的规范，并检查必备脚本是否已安装及运行。

### 升级已有部署

对照已采用的版本和准备接入的版本，更新已安装的规范和磁盘空间扫描脚本，并同步 `BEGIN ACS` 和 `END ACS` 注释之间的内容。保留项目专用规则、文档和设置。旧版没有这两个注释时，先确认已有 ACS 规范的范围再更新。项目尚未包含 ACS 规范时，按首次接入步骤追加或新建。按标记初始化步骤重新扫描、更新采用的版本并核对接入结果。

### 安装可选的代码结构审查工具

1. 将 `scan_structure.py`、`facts.py`、`rules.py`、`syntax.py` 和 `requirements.txt` 从 [`ACS/tools/`](ACS/tools/) 复制到目标项目的 `standards/tools/`，再复制同语言的工具说明。[中文工具说明](ACS/CN/standards/tools/README.md)
2. 使用 Python 3.11 或以上版本，在目标项目根目录安装依赖，然后按已复制的工具说明运行。

   ```sh
   python -m pip install -r standards/tools/requirements.txt
   ```
