"""Security analyzer using bandit."""

import json
import subprocess
from typing import Dict, List, Any
from pathlib import Path


class SecurityAnalyzer:
    """Analyze Python code for security issues using bandit."""
    
    def __init__(self):
        pass
    
    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """Analyze a single Python file for security issues.
        
        Args:
            file_path: Path to the Python file
            
        Returns:
            Dictionary containing security analysis results
        """
        file_path = Path(file_path)
        if not file_path.exists() or file_path.suffix != ".py":
            return {
                "file": str(file_path),
                "issues": [],
                "error": "File not found or not a Python file"
            }
        
        try:
            result = subprocess.run(
                ["bandit", "-f", "json", "-r", str(file_path)],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode in [0, 1]:
                data = json.loads(result.stdout)
                return self._parse_bandit_output(data, str(file_path))
            else:
                return {
                    "file": str(file_path),
                    "issues": [],
                    "error": f"Bandit failed: {result.stderr}"
                }
        except FileNotFoundError:
            return self._fallback_analysis(file_path)
        except subprocess.TimeoutExpired:
            return {
                "file": str(file_path),
                "issues": [],
                "error": "Analysis timed out"
            }
        except Exception as e:
            return {
                "file": str(file_path),
                "issues": [],
                "error": str(e)
            }
    
    def analyze_directory(self, dir_path: str) -> List[Dict[str, Any]]:
        """Analyze all Python files in a directory.
        
        Args:
            dir_path: Path to the directory
            
        Returns:
            List of analysis results for each file
        """
        dir_path = Path(dir_path)
        
        try:
            result = subprocess.run(
                ["bandit", "-f", "json", "-r", str(dir_path)],
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if result.returncode in [0, 1]:
                data = json.loads(result.stdout)
                return self._parse_bandit_output_by_file(data, dir_path)
            else:
                return [{
                    "file": str(dir_path),
                    "issues": [],
                    "error": f"Bandit failed: {result.stderr}"
                }]
        except FileNotFoundError:
            results = []
            for py_file in dir_path.rglob("*.py"):
                if self._should_skip(py_file):
                    continue
                results.append(self._fallback_analysis(py_file))
            return results
        except Exception as e:
            return [{
                "file": str(dir_path),
                "issues": [],
                "error": str(e)
            }]
    
    def _parse_bandit_output(self, data: Dict[str, Any], file_path: str) -> Dict[str, Any]:
        """Parse bandit JSON output for a single file."""
        issues = []
        
        for issue in data.get("results", []):
            if issue.get("filename") == file_path:
                issues.append(self._format_issue(issue))
        
        if not issues and data.get("results"):
            issues = [self._format_issue(issue) for issue in data.get("results", [])]
        
        return {
            "file": file_path,
            "issues": issues,
            "total_issues": len(issues),
            "by_severity": self._count_by_severity(issues),
            "by_confidence": self._count_by_confidence(issues),
            "metrics": data.get("metrics", {}).get(file_path, {})
        }
    
    def _parse_bandit_output_by_file(self, data: Dict[str, Any], dir_path: Path) -> List[Dict[str, Any]]:
        """Parse bandit JSON output grouped by file."""
        file_issues: Dict[str, List[Dict[str, Any]]] = {}
        
        for issue in data.get("results", []):
            filename = issue.get("filename", "")
            if filename not in file_issues:
                file_issues[filename] = []
            file_issues[filename].append(self._format_issue(issue))
        
        results = []
        metrics = data.get("metrics", {})
        
        for file_path, issues in file_issues.items():
            results.append({
                "file": file_path,
                "issues": issues,
                "total_issues": len(issues),
                "by_severity": self._count_by_severity(issues),
                "by_confidence": self._count_by_confidence(issues),
                "metrics": metrics.get(file_path, {})
            })
        
        return results
    
    def _format_issue(self, issue: Dict[str, Any]) -> Dict[str, Any]:
        """Format a bandit issue into a standard format."""
        return {
            "line": issue.get("line_number", 0),
            "end_line": issue.get("line_range", [0, 0])[-1] if issue.get("line_range") else 0,
            "severity": issue.get("issue_severity", "LOW").lower(),
            "confidence": issue.get("issue_confidence", "MEDIUM").lower(),
            "code": issue.get("test_id", ""),
            "title": issue.get("issue_text", ""),
            "description": issue.get("more_info", ""),
            "code_snippet": issue.get("code", ""),
            "test_name": issue.get("test_name", ""),
        }
    
    def _count_by_severity(self, issues: List[Dict[str, Any]]) -> Dict[str, int]:
        """Count issues by severity level."""
        counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        for issue in issues:
            severity = issue.get("severity", "low")
            if severity in counts:
                counts[severity] += 1
        return counts
    
    def _count_by_confidence(self, issues: List[Dict[str, Any]]) -> Dict[str, int]:
        """Count issues by confidence level."""
        counts = {"high": 0, "medium": 0, "low": 0}
        for issue in issues:
            confidence = issue.get("confidence", "medium")
            if confidence in counts:
                counts[confidence] += 1
        return counts
    
    def _fallback_analysis(self, file_path: Path) -> Dict[str, Any]:
        """Fallback security analysis when bandit is not available."""
        issues = []
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
            
            dangerous_patterns = [
                ("eval(", "medium", "high", "Use of eval() can be dangerous", "B307"),
                ("exec(", "high", "medium", "Use of exec() can be dangerous", "B102"),
                ("os.system(", "high", "medium", "Use of os.system() can be dangerous", "B605"),
                ("subprocess.call(", "medium", "medium", "Use of subprocess.call() may be dangerous", "B603"),
                ("subprocess.Popen(", "medium", "medium", "Use of subprocess.Popen() may be dangerous", "B603"),
                ("pickle.loads(", "high", "high", "Use of pickle.loads() can be dangerous", "B301"),
                ("pickle.load(", "high", "high", "Use of pickle.load() can be dangerous", "B301"),
                ("__import__(", "medium", "medium", "Use of __import__() may be dangerous", "B403"),
                ("md5(", "low", "medium", "Use of MD5 is not recommended for security", "B303"),
                ("sha1(", "low", "medium", "Use of SHA1 is not recommended for security", "B303"),
                ("password = ", "medium", "low", "Potential hardcoded password", "B105"),
                ("secret = ", "medium", "low", "Potential hardcoded secret", "B105"),
                ("api_key = ", "medium", "low", "Potential hardcoded API key", "B105"),
                ("token = ", "low", "low", "Potential hardcoded token", "B105"),
            ]
            
            for line_num, line in enumerate(lines, 1):
                for pattern, severity, confidence, desc, code in dangerous_patterns:
                    if pattern in line and not line.strip().startswith("#"):
                        issues.append({
                            "line": line_num,
                            "end_line": line_num,
                            "severity": severity,
                            "confidence": confidence,
                            "code": code,
                            "title": desc,
                            "description": f"Found pattern: {pattern}",
                            "code_snippet": line.strip(),
                            "test_name": "pattern_match",
                        })
        except Exception:
            pass
        
        return {
            "file": str(file_path),
            "issues": issues,
            "total_issues": len(issues),
            "by_severity": self._count_by_severity(issues),
            "by_confidence": self._count_by_confidence(issues),
            "note": "Fallback analysis - bandit not available"
        }
    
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
            "tests",
            "test_",
        ]
        for pattern in skip_patterns:
            if pattern in file_path.parts or file_path.name.startswith("test_"):
                return True
        return False
