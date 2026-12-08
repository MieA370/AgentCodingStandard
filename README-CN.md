# AgentCodingStandard (ACS)

[English](README.md)

ACS 为项目提供英文工作规范和编码规范，并提供可选的中文对照文档。

## 安装部署流程

首次部署必须按顺序完成第 1 至第 3 阶段。升级已有部署时执行第 4 阶段。

### 1. 安装文件并建立 Git 基线

- **1-1** 使用 `git clone` 获取 ACS，检出目标项目准备采用的版本。规范和工具使用同一版本。
- **1-2** 将英文 [ACS 规范区块](ACS/standards/AGENTS.md)追加到目标项目根目录的 `AGENTS.md`。完整保留原文及 ACS 的起止标签，默认追加到末尾，用户指定时可放到开头。只有目标项目没有该文件时，才用模板新建。
- **1-3** 将 [英文规范](ACS/standards/standards/)目录里的 `CODE_STANDARDS.md`、`FRONTEND_STANDARDS.md` 和 `PROJECT_SETTINGS.md` 复制到目标项目的 `standards/`。如有同名文档，合入 ACS 规范并保留项目自有内容。询问用户是否需要中文对照。用户需要时，将 [CN 译文目录](ACS/standards/standards/CN/)复制为目标项目的 `standards/CN/`，实际执行仍以英文规范为准。
- **1-4** 从公共工具目录将 `ACS_Init.py`、`disk_project.py`、`scan_disk_space.py` 和 `watch_disk_quota.py` 复制到目标项目的 `standards/tools/`。代码结构审查工具也必须安装，将 `scan_structure.py`、`facts.py`、`rules.py`、`syntax.py`、`requirements.txt` 和工具的 `README.md` 复制到同一目录。[公共工具](ACS/standards/tools/) · [中文工具对照](ACS/standards/standards/CN/STRUCTURE_REVIEW.md)
- **1-5** 使用 Python 3.11 或更高版本，从目标项目根目录执行 `python -m pip install -r standards/tools/requirements.txt`，安装代码结构审查工具的依赖。
- **1-6** 检查目标项目的 Git 状态。已有仓库时沿用原有历史。没有仓库时执行 `git init`，依据项目收录规则检查暂存范围，将项目现有内容和部署的 ACS 文件提交为基线。

### 2. 初始化并启动监听

- **2-1** 从目标项目根目录运行初始化脚本，`--source` 填写刚才检出的 ACS 源目录。

  ```sh
  python standards/tools/ACS_Init.py --source "<ACS 检出目录>" --lang cn
  ```

  脚本先输出系统及磁盘可用空间，然后等待输入。首次默认配额为 16 GiB，回车接受或输入如 `24 GiB`。即使磁盘读取失败，仍填写并保存配额。脚本生成目标项目本机的 `standards/ACS_PROJECT.json`，记录采用版本、配额、计入和排除范围及警戒线。

- **2-2** 初始化成功后，从目标项目根目录执行下列命令，确保磁盘监听正在运行。命令先检查当前项目的监听状态，已运行就复用，只有未运行时才启动。后续每次任务开始前也按英文 `AGENTS.md` 使用同一命令。[磁盘配额与监听设置](ACS/standards/standards/CN/PROJECT_SETTINGS.md)

  ```sh
  python standards/tools/watch_disk_quota.py ensure-running
  ```

### 3. 定制项目规范并验收

- **3-1** 读取项目现有目录与约定，逐次询问用户是否需要项目结构规范、哪些编码条款要定制，并确认具体细节。需要结构规范时，按确认结果编写英文 `standards/PROJECT_LAYOUT.md`，并在 ACS 区块内登记。
- **3-2** 移动目录或文件前，单独询问用户是否授权首次结构对齐。没有调整项或未获授权时，跳过目录操作。
- **3-3** 完成对齐或跳过后，再确认要改的编码条款，并按确认结果修改。可由程序判定的条款变化时，同步结构扫描的判定规则。
- **3-4** 核对 `AGENTS.md`、规范链接、项目标记和监听状态，确认代码结构审查工具及依赖已安装，然后实际运行项目的构建、测试或启动流程。找不到可用命令时向用户询问，成功运行并核对结果后完成验收。

### 4. 升级已有部署

- **4-1** 对照已采用的版本和新版本。旧版无 ACS 标签时，先确认已有 ACS 内容范围。
- **4-2** 如果已安装磁盘监听器，从目标项目根目录执行 `python standards/tools/watch_disk_quota.py stop`。
- **4-3** 更新英文规范、已选的中文对照和公共工具，同步 ACS 标签之间的区块并保留项目自己的内容。若旧版标记已被 Git 跟踪，用 `git rm --cached -- standards/ACS_PROJECT.json` 将其退出跟踪并保留本机文件。
- **4-4** 按步骤 1-5 安装代码结构审查工具的依赖。
- **4-5** 按步骤 2-1、2-2 重新初始化并启动监听。初始化沿用已有配额和统计范围。
- **4-6** 按步骤 3-4 重新验收。
