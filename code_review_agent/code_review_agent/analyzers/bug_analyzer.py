"""Bug analyzer using pyflakes and AST analysis."""

import ast
from typing import Dict, List, Any, Tuple
from pathlib import Path
import pyflakes.api
import pyflakes.reporter
import io


class BugAnalyzer:
    """Analyze Python code for potential bugs using pyflakes and AST analysis."""
    
    def __init__(self):
        pass
    
    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """Analyze a single Python file for bugs.
        
        Args:
            file_path: Path to the Python file
            
        Returns:
            Dictionary containing bug analysis results
        """
        file_path = Path(file_path)
        if not file_path.exists() or file_path.suffix != ".py":
            return {
                "file": str(file_path),
                "issues": [],
                "error": "File not found or not a Python file"
            }
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                code = f.read()
        except Exception as e:
            return {
                "file": str(file_path),
                "issues": [],
                "error": str(e)
            }
        
        issues = []
        
        syntax_issues = self._check_syntax(code, str(file_path))
        issues.extend(syntax_issues)
        
        if not any(i["severity"] == "critical" for i in syntax_issues):
            pyflakes_issues = self._run_pyflakes(code, str(file_path))
            issues.extend(pyflakes_issues)
            
            ast_issues = self._ast_analysis(code, str(file_path))
            issues.extend(ast_issues)
        
        return {
            "file": str(file_path),
            "issues": issues,
            "total_issues": len(issues),
            "by_severity": self._count_by_severity(issues),
            "by_type": self._count_by_type(issues)
        }
    
    def analyze_directory(self, dir_path: str) -> List[Dict[str, Any]]:
        """Analyze all Python files in a directory.
        
        Args:
            dir_path: Path to the directory
            
        Returns:
            List of analysis results for each file
        """
        dir_path = Path(dir_path)
        results = []
        
        for py_file in dir_path.rglob("*.py"):
            if self._should_skip(py_file):
                continue
            results.append(self.analyze_file(str(py_file)))
        
        return results
    
    def _check_syntax(self, code: str, file_path: str) -> List[Dict[str, Any]]:
        """Check for syntax errors."""
        issues = []
        
        try:
            ast.parse(code)
        except SyntaxError as e:
            issues.append({
                "line": e.lineno or 0,
                "col": e.offset or 0,
                "severity": "critical",
                "type": "syntax_error",
                "code": "SYNTAX_ERROR",
                "message": f"Syntax error: {e.msg}",
                "snippet": e.text.strip() if e.text else ""
            })
        
        return issues
    
    def _run_pyflakes(self, code: str, file_path: str) -> List[Dict[str, Any]]:
        """Run pyflakes analysis."""
        issues = []
        
        stderr_capture = io.StringIO()
        reporter = pyflakes.reporter.Reporter(io.StringIO(), stderr_capture)
        
        try:
            pyflakes.api.check(code, file_path, reporter=reporter)
            
            stderr_output = stderr_capture.getvalue()
            for line in stderr_output.strip().split("\n"):
                if not line or ":" not in line:
                    continue
                
                parts = line.split(":", 2)
                if len(parts) >= 3:
                    try:
                        line_num = int(parts[1])
                        message = parts[2].strip()
                        
                        severity = "medium"
                        issue_type = "warning"
                        
                        if "undefined" in message.lower() or "not defined" in message.lower():
                            severity = "high"
                            issue_type = "undefined_name"
                        elif "imported but unused" in message.lower():
                            severity = "low"
                            issue_type = "unused_import"
                        elif "redefinition" in message.lower() or "redefined" in message.lower():
                            severity = "medium"
                            issue_type = "redefinition"
                        elif "unused variable" in message.lower():
                            severity = "low"
                            issue_type = "unused_variable"
                        
                        issues.append({
                            "line": line_num,
                            "col": 0,
                            "severity": severity,
                            "type": issue_type,
                            "code": "PYFLAKES",
                            "message": message,
                            "snippet": ""
                        })
                    except ValueError:
                        continue
        except Exception:
            pass
        
        return issues
    
    def _ast_analysis(self, code: str, file_path: str) -> List[Dict[str, Any]]:
        """Perform custom AST analysis for common bugs."""
        issues = []
        
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return issues
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Try):
                for handler in node.handlers:
                    if isinstance(handler.type, ast.Name) and handler.type.id == "Exception":
                        if not handler.name:
                            issues.append({
                                "line": node.lineno,
                                "col": node.col_offset,
                                "severity": "medium",
                                "type": "broad_exception",
                                "code": "W0703",
                                "message": "Broad exception catching (bare except: or except Exception:)",
                                "snippet": f"except {handler.type.id}:"
                            })
            
            if isinstance(node, ast.ExceptHandler):
                if node.type is None:
                    issues.append({
                        "line": node.lineno,
                        "col": node.col_offset,
                        "severity": "high",
                        "type": "bare_except",
                        "code": "W0702",
                        "message": "Bare except clause catches all exceptions including KeyboardInterrupt",
                        "snippet": "except:"
                    })
            
            if isinstance(node, ast.While):
                if isinstance(node.test, ast.Constant) and node.test.value is True:
                    has_break = False
                    for child in ast.walk(node):
                        if isinstance(child, ast.Break):
                            has_break = True
                            break
                    if not has_break:
                        issues.append({
                            "line": node.lineno,
                            "col": node.col_offset,
                            "severity": "high",
                            "type": "infinite_loop",
                            "code": "B001",
                            "message": "Possible infinite while True loop without break statement",
                            "snippet": "while True:"
                        })
            
            if isinstance(node, ast.If):
                if isinstance(node.test, ast.Compare):
                    left = node.test.left
                    if isinstance(left, ast.Constant) and left.value is None:
                        issues.append({
                            "line": node.lineno,
                            "col": node.col_offset,
                            "severity": "low",
                            "type": "none_comparison",
                            "code": "E711",
                            "message": "Comparison to None should be 'if cond is None:'",
                            "snippet": ""
                        })
            
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Attribute):
                    if node.func.attr == "append":
                        pass
            
            if isinstance(node, ast.FunctionDef):
                if not node.body:
                    issues.append({
                        "line": node.lineno,
                        "col": node.col_offset,
                        "severity": "low",
                        "type": "empty_function",
                        "code": "E301",
                        "message": f"Empty function: {node.name}",
                        "snippet": f"def {node.name}:"
                    })
                
                args = [arg.arg for arg in node.args.args]
                if len(set(args)) != len(args):
                    issues.append({
                        "line": node.lineno,
                        "col": node.col_offset,
                        "severity": "high",
                        "type": "duplicate_arg",
                        "code": "E988",
                        "message": f"Duplicate argument names in function: {node.name}",
                        "snippet": f"def {node.name}:"
                    })
        
        return issues
    
    def _count_by_severity(self, issues: List[Dict[str, Any]]) -> Dict[str, int]:
        """Count issues by severity level."""
        counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        for issue in issues:
            severity = issue.get("severity", "low")
            if severity in counts:
                counts[severity] += 1
        return counts
    
    def _count_by_type(self, issues: List[Dict[str, Any]]) -> Dict[str, int]:
        """Count issues by type."""
        counts = {}
        for issue in issues:
            issue_type = issue.get("type", "unknown")
            counts[issue_type] = counts.get(issue_type, 0) + 1
        return counts
    
    def _should_skip(self, file_path: Path) -> bool:
        """Check if a file should be skipped."""
        skip_patterns = [
            "__pycache__",
            ".git",
            "venv",
            "env",
            "node_modules",
            "dist",
            "build",
            ".egg-info",
            "migrations",
        ]
        for pattern in skip_patterns:
            if pattern in file_path.parts:
                return True
        return False
