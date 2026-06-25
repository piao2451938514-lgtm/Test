"""Main code review orchestrator."""

from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime

from .analyzers import StyleAnalyzer, ComplexityAnalyzer, SecurityAnalyzer, BugAnalyzer
from .config import ReviewConfig


class CodeReviewAgent:
    """Main code review agent that orchestrates all analyzers."""
    
    def __init__(self, config: Optional[ReviewConfig] = None):
        self.config = config or ReviewConfig()
        self.style_analyzer = StyleAnalyzer(max_line_length=self.config.max_line_length)
        self.complexity_analyzer = ComplexityAnalyzer(max_complexity=self.config.max_complexity)
        self.security_analyzer = SecurityAnalyzer()
        self.bug_analyzer = BugAnalyzer()
    
    def review_file(self, file_path: str) -> Dict[str, Any]:
        """Perform a complete code review on a single file.
        
        Args:
            file_path: Path to the Python file
            
        Returns:
            Complete review report
        """
        file_path = Path(file_path)
        if not file_path.exists():
            return {
                "error": f"File not found: {file_path}",
                "file": str(file_path)
            }
        
        if file_path.suffix != ".py":
            return {
                "error": f"Not a Python file: {file_path}",
                "file": str(file_path)
            }
        
        results = {
            "file": str(file_path),
            "review_timestamp": datetime.now().isoformat(),
            "checks": {}
        }
        
        if self.config.style_check:
            results["checks"]["style"] = self.style_analyzer.analyze_file(str(file_path))
        
        if self.config.complexity_check:
            results["checks"]["complexity"] = self.complexity_analyzer.analyze_file(str(file_path))
        
        if self.config.security_check:
            results["checks"]["security"] = self.security_analyzer.analyze_file(str(file_path))
        
        if self.config.bug_check:
            results["checks"]["bugs"] = self.bug_analyzer.analyze_file(str(file_path))
        
        results["summary"] = self._generate_file_summary(results)
        
        return results
    
    def review_directory(self, dir_path: str) -> Dict[str, Any]:
        """Perform a complete code review on all Python files in a directory.
        
        Args:
            dir_path: Path to the directory
            
        Returns:
            Complete review report for the directory
        """
        dir_path = Path(dir_path)
        if not dir_path.exists() or not dir_path.is_dir():
            return {
                "error": f"Directory not found: {dir_path}",
                "directory": str(dir_path)
            }
        
        python_files = list(self._get_python_files(dir_path))
        
        if not python_files:
            return {
                "error": "No Python files found in directory",
                "directory": str(dir_path)
            }
        
        results = {
            "directory": str(dir_path),
            "review_timestamp": datetime.now().isoformat(),
            "total_files": len(python_files),
            "files": []
        }
        
        for py_file in python_files:
            file_result = self.review_file(str(py_file))
            results["files"].append(file_result)
        
        results["summary"] = self._generate_directory_summary(results)
        
        return results
    
    def review_code(self, code: str, filename: str = "review.py") -> Dict[str, Any]:
        """Review code from a string.
        
        Args:
            code: Python code as string
            filename: Virtual filename for the code
            
        Returns:
            Complete review report
        """
        import tempfile
        import os
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
            f.write(code)
            temp_path = f.name
        
        try:
            result = self.review_file(temp_path)
            result["file"] = filename
            return result
        finally:
            os.unlink(temp_path)
    
    def _get_python_files(self, dir_path: Path) -> list:
        """Get all Python files in directory, excluding patterns."""
        for py_file in dir_path.rglob("*.py"):
            if not self._should_skip(py_file):
                yield py_file
    
    def _should_skip(self, file_path: Path) -> bool:
        """Check if a file should be skipped based on exclude patterns."""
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
    
    def _generate_file_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate summary for a single file review."""
        summary = {
            "total_issues": 0,
            "critical_issues": 0,
            "high_issues": 0,
            "medium_issues": 0,
            "low_issues": 0,
            "overall_score": 0,
            "grade": "F",
            "risk_level": "unknown"
        }
        
        checks = results.get("checks", {})
        
        if "style" in checks and "by_severity" in checks["style"]:
            style_sev = checks["style"]["by_severity"]
            summary["critical_issues"] += style_sev.get("critical", 0)
            summary["high_issues"] += style_sev.get("high", 0)
            summary["medium_issues"] += style_sev.get("medium", 0)
            summary["low_issues"] += style_sev.get("low", 0)
            summary["total_issues"] += checks["style"].get("total_issues", 0)
            summary["style_score"] = checks["style"].get("score", 0)
        
        if "security" in checks and "by_severity" in checks["security"]:
            sec_sev = checks["security"]["by_severity"]
            summary["critical_issues"] += sec_sev.get("critical", 0)
            summary["high_issues"] += sec_sev.get("high", 0)
            summary["medium_issues"] += sec_sev.get("medium", 0)
            summary["low_issues"] += sec_sev.get("low", 0)
            summary["total_issues"] += checks["security"].get("total_issues", 0)
        
        if "bugs" in checks and "by_severity" in checks["bugs"]:
            bug_sev = checks["bugs"]["by_severity"]
            summary["critical_issues"] += bug_sev.get("critical", 0)
            summary["high_issues"] += bug_sev.get("high", 0)
            summary["medium_issues"] += bug_sev.get("medium", 0)
            summary["low_issues"] += bug_sev.get("low", 0)
            summary["total_issues"] += checks["bugs"].get("total_issues", 0)
        
        if "complexity" in checks:
            summary["maintainability_index"] = checks["complexity"].get("maintainability_index", 0)
            summary["avg_complexity"] = checks["complexity"].get("average_complexity", 0)
            summary["high_complexity_count"] = checks["complexity"].get("high_complexity_count", 0)
        
        style_score = summary.get("style_score", 0)
        mi_score = summary.get("maintainability_index", 0)
        
        overall_score = (style_score * 0.3 + mi_score * 0.3)
        penalty = (summary["critical_issues"] * 10 + summary["high_issues"] * 5 + 
                   summary["medium_issues"] * 2 + summary["low_issues"] * 0.5)
        overall_score = max(0, overall_score - penalty)
        summary["overall_score"] = round(overall_score, 2)
        
        if overall_score >= 80:
            summary["grade"] = "A"
            summary["risk_level"] = "low"
        elif overall_score >= 65:
            summary["grade"] = "B"
            summary["risk_level"] = "low"
        elif overall_score >= 50:
            summary["grade"] = "C"
            summary["risk_level"] = "medium"
        elif overall_score >= 35:
            summary["grade"] = "D"
            summary["risk_level"] = "high"
        else:
            summary["grade"] = "F"
            summary["risk_level"] = "critical"
        
        return summary
    
    def _generate_directory_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate summary for a directory review."""
        summary = {
            "total_files": results["total_files"],
            "total_issues": 0,
            "critical_issues": 0,
            "high_issues": 0,
            "medium_issues": 0,
            "low_issues": 0,
            "average_score": 0,
            "overall_grade": "F",
            "overall_risk": "unknown",
            "files_by_grade": {"A": 0, "B": 0, "C": 0, "D": 0, "F": 0},
            "files_with_critical_issues": 0
        }
        
        total_score = 0
        scored_files = 0
        
        for file_result in results.get("files", []):
            file_summary = file_result.get("summary", {})
            summary["total_issues"] += file_summary.get("total_issues", 0)
            summary["critical_issues"] += file_summary.get("critical_issues", 0)
            summary["high_issues"] += file_summary.get("high_issues", 0)
            summary["medium_issues"] += file_summary.get("medium_issues", 0)
            summary["low_issues"] += file_summary.get("low_issues", 0)
            
            grade = file_summary.get("grade", "F")
            if grade in summary["files_by_grade"]:
                summary["files_by_grade"][grade] += 1
            
            if file_summary.get("critical_issues", 0) > 0:
                summary["files_with_critical_issues"] += 1
            
            if "overall_score" in file_summary:
                total_score += file_summary["overall_score"]
                scored_files += 1
        
        if scored_files > 0:
            summary["average_score"] = round(total_score / scored_files, 2)
            
            avg_score = summary["average_score"]
            if avg_score >= 80:
                summary["overall_grade"] = "A"
                summary["overall_risk"] = "low"
            elif avg_score >= 65:
                summary["overall_grade"] = "B"
                summary["overall_risk"] = "low"
            elif avg_score >= 50:
                summary["overall_grade"] = "C"
                summary["overall_risk"] = "medium"
            elif avg_score >= 35:
                summary["overall_grade"] = "D"
                summary["overall_risk"] = "high"
            else:
                summary["overall_grade"] = "F"
                summary["overall_risk"] = "critical"
        
        return summary
