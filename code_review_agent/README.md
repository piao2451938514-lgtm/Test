# Code Review Agent

自动化代码审查工具 - 对Python代码进行全面的质量分析，自动生成审查报告。

## 功能特性

- 🎨 **代码风格检查** - 基于 Pylint，检查代码规范和风格问题
- 📊 **复杂度分析** - 基于 Radon，分析圈复杂度、可维护性指数
- 🔒 **安全漏洞检测** - 基于 Bandit，检测常见安全漏洞
- 🐛 **潜在Bug检测** - 基于 Pyflakes + AST 分析，发现潜在问题
- 📝 **多种报告格式** - 支持 JSON、Markdown、控制台输出
- 💻 **CLI 命令行** - 便捷的命令行工具
- 🌐 **HTTP API** - 基于 FastAPI 的 REST 接口

## 项目结构

```
code_review_agent/
├── code_review_agent/
│   ├── __init__.py
│   ├── config.py              # 配置类
│   ├── reviewer.py            # 主审查协调类
│   ├── analyzers/             # 分析器模块
│   │   ├── __init__.py
│   │   ├── style_analyzer.py  # 风格分析 (Pylint)
│   │   ├── complexity_analyzer.py  # 复杂度分析 (Radon)
│   │   ├── security_analyzer.py    # 安全分析 (Bandit)
│   │   └── bug_analyzer.py    # Bug检测 (Pyflakes + AST)
│   ├── report/                # 报告生成模块
│   │   ├── __init__.py
│   │   └── generator.py       # 报告生成器
│   ├── cli.py                 # 命令行接口
│   └── api.py                 # HTTP API 服务
├── examples/                  # 使用示例
│   ├── sample_bad_code.py     # 示例问题代码
│   └── usage_examples.py      # 各种调用示例
├── requirements.txt           # 依赖列表
└── setup.py                   # 安装配置
```

## 安装

```bash
cd code_review_agent
pip install -r requirements.txt
pip install -e .
```

## 使用方法

### 1. CLI 命令行

#### 基本审查
```bash
# 审查单个文件
code-review review path/to/file.py

# 审查整个目录
code-review review path/to/directory/

# 输出到终端（默认）
code-review review myfile.py

# 输出 JSON 格式
code-review review myfile.py -f json

# 输出 Markdown 格式
code-review review myfile.py -f markdown

# 保存报告到文件
code-review review myfile.py -f markdown -o report.md
```

#### 生成报告
```bash
# 生成 Markdown 报告
code-review report myfile.py -o review_report.md

# 审查整个目录并生成报告
code-review report src/ -o project_review.md
```

#### 自定义审查选项
```bash
# 跳过风格检查
code-review review myfile.py --no-style

# 只检查安全问题
code-review review myfile.py --no-style --no-complexity --no-bugs

# 设置最大复杂度阈值
code-review review myfile.py --max-complexity 15

# 设置最大行长度
code-review review myfile.py --max-line-length 100
```

#### 启动 API 服务
```bash
# 启动服务（默认端口 8000）
code-review serve

# 指定主机和端口
code-review serve --host 0.0.0.0 --port 5000
```

### 2. HTTP API

启动服务后，访问 `http://localhost:8000/docs` 查看完整的 API 文档。

#### 可用接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/` | API 信息 |
| GET | `/health` | 健康检查 |
| POST | `/review/code` | 审查代码字符串 |
| POST | `/review/file` | 审查上传的文件 |
| POST | `/review/directory` | 审查服务器目录 |
| POST | `/report/markdown` | 生成 Markdown 报告 |
| POST | `/report/json` | 生成 JSON 报告 |

#### 调用示例

```python
import requests

# 审查代码字符串
response = requests.post(
    "http://localhost:8000/review/code",
    json={
        "code": "print('hello world')",
        "filename": "test.py",
        "style_check": True,
        "security_check": True,
    }
)
result = response.json()
print(result["summary"])

# 上传文件审查
with open("mycode.py", "rb") as f:
    response = requests.post(
        "http://localhost:8000/review/file",
        files={"file": f},
        data={"output_format": "markdown"}
    )
print(response.text)
```

### 3. Python API

```python
from code_review_agent.reviewer import CodeReviewAgent
from code_review_agent.report.generator import ReportGenerator
from code_review_agent.config import ReviewConfig

# 基本用法
agent = CodeReviewAgent()
result = agent.review_file("path/to/file.py")
print(result["summary"])

# 自定义配置
config = ReviewConfig(
    style_check=True,
    complexity_check=True,
    security_check=True,
    bug_check=True,
    max_complexity=10,
    max_line_length=120,
)
agent = CodeReviewAgent(config)

# 审查代码字符串
code = """
def my_function(x, y):
    return x + y
"""
result = agent.review_code(code, filename="test.py")

# 审查目录
result = agent.review_directory("path/to/directory")

# 生成 Markdown 报告
markdown = ReportGenerator.to_markdown(result)

# 生成 JSON 报告
json_str = ReportGenerator.to_json(result)

# 保存报告到文件
ReportGenerator.save_report(result, "report.md")
ReportGenerator.save_report(result, "report.json", "json")
```

## 审查内容

### 代码风格 (Pylint)
- 命名规范
- 代码格式
- 代码规范
- 设计建议
- 严重程度分级 (fatal/error/warning/refactor/convention)

### 复杂度分析 (Radon)
- 圈复杂度 (Cyclomatic Complexity)
- 可维护性指数 (Maintainability Index)
- 原始指标 (LOC, LLOC, SLOC, 注释, 空行)
- 函数/方法复杂度分析
- 风险等级评估

### 安全检测 (Bandit)
- 注入漏洞 (eval, exec, os.system)
- 不安全的加密算法 (MD5, SHA1)
- 硬编码密码/密钥
- 危险的反序列化 (pickle)
- 命令注入风险
- 置信度和严重程度分级

### Bug 检测 (Pyflakes + AST)
- 未定义的变量
- 未使用的导入
- 重复的参数名
- 语法错误
- 空的 except 子句
- 可能的无限循环
- None 比较方式

## 评分系统

- **A 级 (80-100分)**: 优秀，代码质量高，风险低
- **B 级 (65-79分)**: 良好，有少量改进空间，风险低
- **C 级 (50-64分)**: 一般，有较多需要改进的地方，风险中等
- **D 级 (35-49分)**: 较差，问题较多，风险高
- **F 级 (0-34分)**: 很差，严重问题多，需要立即修复，风险极高

## 运行示例

```bash
# 运行使用示例
cd code_review_agent
python examples/usage_examples.py

# 审查示例代码
code-review review examples/sample_bad_code.py

# 生成完整报告
code-review report examples/sample_bad_code.py -o sample_report.md
```

## 许可证

MIT License
