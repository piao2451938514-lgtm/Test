# Code Review Report: sample_bad_code.py

**文件路径**: `examples/sample_bad_code.py`

## 总体评分

| 指标 | 值 |
|------|-----|
| 综合评分 | **0/100** |
| 等级 | **F** |
| 风险等级 | **CRITICAL** |

## 问题统计

| 严重程度 | 数量 |
|----------|------|
| 🔴 Critical (严重) | 0 |
| 🟠 High (高) | 7 |
| 🟡 Medium (中) | 8 |
| 🟢 Low (低) | 24 |
| **总计** | **39** |

## 🎨 代码风格检查 (Pylint)

- **风格评分**: 5.32/10
- **问题数量**: 25

### 风格问题详情

| 行号 | 严重程度 | 代码 | 描述 |
|------|----------|------|------|
| 9 | low | `C0303` | Trailing whitespace (trailing-whitespace) |
| 12 | low | `C0303` | Trailing whitespace (trailing-whitespace) |
| 15 | low | `C0303` | Trailing whitespace (trailing-whitespace) |
| 20 | low | `C0303` | Trailing whitespace (trailing-whitespace) |
| 60 | low | `C0303` | Trailing whitespace (trailing-whitespace) |
| 82 | low | `C0303` | Trailing whitespace (trailing-whitespace) |
| 1 | low | `C0114` | Missing module docstring (missing-module-docstring) |
| 7 | low | `C0116` | Missing function or method docstring (missing-function-docstring) |
| 8 | medium | `W0123` | Use of eval (eval-used) |
| 13 | low | `C0121` | Comparison 'user_input == None' should be 'user_input is None' (singleton-comparison) |
| 18 | medium | `W0702` | No exception type(s) specified (bare-except) |
| 17 | medium | `W0122` | Use of exec (exec-used) |
| 10 | medium | `W0612` | Unused variable 'password' (unused-variable) |
| 11 | medium | `W0612` | Unused variable 'secret_key' (unused-variable) |
| 24 | low | `C0116` | Missing function or method docstring (missing-function-docstring) |
| 24 | low | `R0917` | Too many positional arguments (10/5) (too-many-positional-arguments) |
| 26 | low | `R1702` | Too many nested blocks (11/5) (too-many-nested-blocks) |
| 24 | low | `R0912` | Too many branches (23/12) (too-many-branches) |
| 64 | low | `C0116` | Missing function or method docstring (missing-function-docstring) |
| 70 | low | `C0116` | Missing function or method docstring (missing-function-docstring) |

> 还有 5 个问题未显示...

## 📊 复杂度分析 (Radon)

- **可维护性指数**: 39.24228001560443 (D)
- **平均圈复杂度**: 3.0
- **高复杂度函数数**: 1
- **函数总数**: 10

### 代码统计

| 指标 | 值 |
|------|-----|
| 总行数 (LOC) | 88 |
| 逻辑行 (LLOC) | 68 |
| 源代码行 (SLOC) | 68 |
| 注释行 | 0 |
| 空行 | 20 |

### ⚠️ 高复杂度函数

| 函数名 | 行号 | 复杂度 | 风险等级 |
|--------|------|--------|----------|
| complex_function | 24 | 19 | high |

## 🔒 安全检查 (Bandit)

- **安全问题总数**: 11
- 🔴 Critical: 0
- 🟠 High: 3
- 🟡 Medium: 3
- 🟢 Low: 5

### 安全问题详情

| 行号 | 严重程度 | 置信度 | 代码 | 描述 |
|------|----------|--------|------|------|
| 2 | low | high | `B403` | Consider possible security implications associated with pickle module. |
| 3 | low | high | `B404` | Consider possible security implications associated with the subprocess module. |
| 8 | medium | high | `B307` | Use of possibly insecure function - consider using safer ast.literal_eval. |
| 10 | low | medium | `B105` | Possible hardcoded password: 'admin123' |
| 11 | low | medium | `B105` | Possible hardcoded password: 'my-secret-key-12345' |
| 17 | medium | high | `B102` | Use of exec detected. |
| 18 | low | high | `B110` | Try, Except, Pass detected. |
| 66 | medium | high | `B301` | Pickle and modules that wrap it can be unsafe when used to deserialize untrusted data, possible security issue. |
| 71 | high | high | `B605` | Starting a process with a shell, possible injection detected, security issue. |
| 72 | high | high | `B602` | subprocess call with shell=True identified, security issue. |
| 76 | high | high | `B324` | Use of weak MD5 hash for security. Consider usedforsecurity=False |

## 🐛 Bug 检测 (Pyflakes + AST)

- **潜在Bug总数**: 3
- 🔴 Critical: 0
- 🟠 High: 3
- 🟡 Medium: 0
- 🟢 Low: 0

### Bug详情

| 行号 | 严重程度 | 类型 | 代码 | 描述 |
|------|----------|------|------|------|
| 83 | high | duplicate_arg | `E988` | Duplicate argument names in function: method |
| 18 | high | bare_except | `W0702` | Bare except clause catches all exceptions including KeyboardInterrupt |
| 56 | high | infinite_loop | `B001` | Possible infinite while True loop without break statement |

---

*报告生成时间: 2026-06-25T16:36:39.129911*