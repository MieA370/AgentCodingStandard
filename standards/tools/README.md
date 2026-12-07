# ACS 代码结构审查

工具扫描项目目录，输出 ACS 编码规范第 2、3、7、8 条的结构审查结果。支持 JavaScript、TypeScript、Java、Go、Rust、C、C++ 和 C#，包括 JSX 和 TSX。

## 运行

使用 Python 3.11 或以上版本。在仓库根目录运行以下命令。也可以使用工具脚本的绝对路径，从其他目录发起审查。

```sh
python -m pip install -r standards/tools/requirements.txt
python standards/tools/scan_structure.py path/to/project --threads 8
```

工具将 JSON 保存到 `standards/tools/report/<目录ID>/<目录ID>-<扫描进程PID>.json`。目录位于扫描脚本旁，与当前工作目录和扫描目标无关。目录 ID 是 UTC 时间戳，精确到微秒，格式为 `YYYYMMDDTHHMMSS.ffffffZ`。保存成功后，命令在标准输出打印目录 ID。

`--threads 1` 以单线程扫描，未指定线程数时最多使用 8 个线程。报告按相对路径、行号、列号和条号排序，可以直接比较不同线程数保存的 JSON 文件。行号从 1 开始，列号为从 1 开始的 UTF-8 字节位置。

普通源码、头文件、JSX 和 TSX 按后缀选择解析器，`.cs` 文件使用 C# 解析器。`.h` 的归属读取扫描根目录的 `.acs-structure.json`，也可以用 `--config` 指定。以下示例以 C 为默认值，并将匹配路径中的 `.h` 识别为 C++。

```json
{
  "header_language": "c",
  "header_languages": {
    "engine/*": "cpp"
  }
}
```

路径以扫描根目录为基准，使用正斜杠并区分大小写。`*` 可跨子目录。多个模式匹配时采用配置中第一个模式。没有匹配且没有默认语言时，标记 `header_language_undetermined`。

## 结果含义

- **第 2 条**按函数、方法和闭包检查 `if`，`else if` 计作另一个 `if`。C++23 的 `if consteval` 和 `if !consteval` 各计作一个 `if`。C# 顶级语句按同一个隐式入口统计，局部函数和匿名委托各自统计。证据列出相关行及其关系。C/C++ 和 C# 的预处理指令不计入，结果只采用一条语法上相容的条件编译路径中的 `if`，判定范围为可解析的源码。
- **第 3 条**将函数体左花括号记为第 1 层。对象和复合字面量、初始化列表的语法花括号也计入深度。字符串中的文本和注释排除。内部函数与闭包各自统计深度。
- **第 7 条**报告注释位置。**第 8 条**列出占位候选和 `TODO` 证据。两项用于辅助人工审查。
- `summary` 汇总已扫描、解析不完整、跳过和失败的源码。解析不完整时，结果包含错误位置。无法定位到某一行的文件或目录级结果，其行列为 `null`。输入文件采用 UTF-8，可带 BOM。

## 维护

语法提取由 `syntax.py` 负责，统一判定由 [rules.py](rules.py) 负责。[编码规范](../CODE_STANDARDS-CN.md) 有可程序审查的新增或修改时，须在同一变更中同步判定规则，并复验相关样例。
