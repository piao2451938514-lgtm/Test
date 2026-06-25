"""Style analyzer using pylint."""

import io
import sys
from typing import Dict, List, Any
from pathlib import Path
import pylint.lint
from pylint.reporters.text import TextReporter


class StyleAnalyzer:
    """Analyze Python code style using pylint."""
    
    def __init__(self, max_line_length: int = 120):
        self.max_line_length = max_line_length
    
    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """Analyze a single Python file for style issues.
        
        Args:
            file_path: Path to the Python file
            
        Returns:
            Dictionary containing style analysis results
        """
        file_path = Path(file_path)
        if not file_path.exists() or file_path.suffix != ".py":
            return {
                "file": str(file_path),
                "score": 0,
                "issues": [],
                "error": "File not found or not a Python file"
            }
        
        pylint_output = io.StringIO()
        reporter = TextReporter(pylint_output)
        
        args = [
            str(file_path),
            "--max-line-length", str(self.max_line_length),
            "--disable=R0903,R0913,R0914,R0915",
        ]
        
        try:
            pylint.lint.Run(args, reporter=reporter, exit=False)
        except Exception as e:
            return {
                "file": str(file_path),
                "score": 0,
                "issues": [],
                "error": str(e)
            }
        
        output = pylint_output.getvalue()
        issues = self._parse_output(output, file_path)
        score = self._extract_score(output)
        
        return {
            "file": str(file_path),
            "score": score,
            "issues": issues,
            "total_issues": len(issues),
            "by_severity": self._count_by_severity(issues)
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
    
    def _parse_output(self, output: str, file_path: Path) -> List[Dict[str, Any]]:
        """Parse pylint output into structured issues."""
        issues = []
        file_path_str = str(file_path)
        
        for line in output.split("\n"):
            line = line.strip()
            if not line or line.startswith("***") or line.startswith("---") or line.startswith("Your code has been rated"):
                continue
            
            if not line.startswith(file_path_str + ":"):
                continue
            
            try:
                rest = line[len(file_path_str) + 1:]
                parts = rest.split(":", 2)
                
                if len(parts) < 3:
                    continue
                
                line_num = int(parts[0])
                rest = parts[2].strip()
                
                code_end = rest.find(":")
                if code_end < 0:
                    continue
                
                code = rest[:code_end].strip()
                message = rest[code_end + 1:].strip()
                
                issue_type = "warning"
                first_char = code[0] if code else ""
                
                if first_char == "C":
                    issue_type = "convention"
                elif first_char == "W":
                    issue_type = "warning"
                elif first_char == "E":
                    issue_type = "error"
                elif first_char == "F":
                    issue_type = "fatal"
                elif first_char == "R":
                    issue_type = "refactor"
                
                issues.append({
                    "line": line_num,
                    "type": issue_type,
                    "code": code,
                    "message": message,
                    "severity": self._get_severity(issue_type)
                })
            except (ValueError, IndexError):
                continue
        
        return issues
    
    def _extract_score(self, output: str) -> float:
        """Extract pylint score from output."""
        for line in output.split("\n"):
            if "rated at" in line:
                try:
                    score_str = line.split("rated at")[1].split("/")[0].strip()
                    return float(score_str)
                except (IndexError, ValueError):
                    pass
        return 0.0
    
    def _get_severity(self, issue_type: str) -> str:
        """Map issue type to severity level."""
        severity_map = {
            "fatal": "critical",
            "error": "high",
            "warning": "medium",
            "refactor": "low",
            "convention": "low"
        }
        return severity_map.get(issue_type, "low")
    
    def _count_by_severity(self, issues: List[Dict[str, Any]]) -> Dict[str, int]:
        """Count issues by severity level."""
        counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        for issue in issues:
            severity = issue.get("severity", "low")
            if severity in counts:
                counts[severity] += 1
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
