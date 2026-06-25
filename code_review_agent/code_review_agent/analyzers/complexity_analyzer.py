"""Complexity analyzer using radon."""

from typing import Dict, List, Any
from pathlib import Path
from radon.complexity import cc_visit
from radon.raw import analyze
from radon.metrics import mi_visit


class ComplexityAnalyzer:
    """Analyze Python code complexity using radon."""
    
    def __init__(self, max_complexity: int = 10):
        self.max_complexity = max_complexity
    
    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """Analyze a single Python file for complexity.
        
        Args:
            file_path: Path to the Python file
            
        Returns:
            Dictionary containing complexity analysis results
        """
        file_path = Path(file_path)
        if not file_path.exists() or file_path.suffix != ".py":
            return {
                "file": str(file_path),
                "error": "File not found or not a Python file"
            }
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                code = f.read()
        except Exception as e:
            return {
                "file": str(file_path),
                "error": str(e)
            }
        
        try:
            cc_results = cc_visit(code)
            raw_metrics = analyze(code)
            mi_score = mi_visit(code, True)
        except Exception as e:
            return {
                "file": str(file_path),
                "error": f"Analysis failed: {str(e)}"
            }
        
        functions = []
        total_complexity = 0
        high_complexity_count = 0
        
        for result in cc_results:
            if hasattr(result, 'methods'):
                for method in result.methods:
                    complexity_info = self._extract_complexity_info(method)
                    if complexity_info["complexity"] > self.max_complexity:
                        high_complexity_count += 1
                    total_complexity += complexity_info["complexity"]
                    functions.append(complexity_info)
            else:
                complexity_info = self._extract_complexity_info(result)
                if complexity_info["complexity"] > self.max_complexity:
                    high_complexity_count += 1
                total_complexity += complexity_info["complexity"]
                functions.append(complexity_info)
        
        avg_complexity = total_complexity / len(functions) if functions else 0
        
        return {
            "file": str(file_path),
            "maintainability_index": mi_score,
            "maintainability_grade": self._get_mi_grade(mi_score),
            "total_complexity": total_complexity,
            "average_complexity": round(avg_complexity, 2),
            "high_complexity_count": high_complexity_count,
            "functions_count": len(functions),
            "functions": functions,
            "raw_metrics": {
                "loc": raw_metrics.loc,
                "lloc": raw_metrics.lloc,
                "sloc": raw_metrics.sloc,
                "comments": raw_metrics.comments,
                "multi": raw_metrics.multi,
                "single_comments": raw_metrics.single_comments,
                "blank": raw_metrics.blank,
            },
            "complexity_grade": self._get_complexity_grade(avg_complexity)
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
    
    def _extract_complexity_info(self, result) -> Dict[str, Any]:
        """Extract complexity information from a radon result."""
        return {
            "name": result.name,
            "lineno": result.lineno,
            "col_offset": result.col_offset if hasattr(result, 'col_offset') else 0,
            "endline": result.endline if hasattr(result, 'endline') else result.lineno,
            "complexity": result.complexity,
            "classname": result.classname if hasattr(result, 'classname') else None,
            "is_method": hasattr(result, 'classname') and result.classname is not None,
            "risk_level": self._get_risk_level(result.complexity)
        }
    
    def _get_risk_level(self, complexity: int) -> str:
        """Get risk level based on cyclomatic complexity."""
        if complexity <= 5:
            return "low"
        elif complexity <= 10:
            return "medium"
        elif complexity <= 20:
            return "high"
        else:
            return "critical"
    
    def _get_mi_grade(self, mi_score: float) -> str:
        """Get maintainability index grade."""
        if mi_score >= 80:
            return "A"
        elif mi_score >= 60:
            return "B"
        elif mi_score >= 40:
            return "C"
        elif mi_score >= 20:
            return "D"
        else:
            return "F"
    
    def _get_complexity_grade(self, avg_complexity: float) -> str:
        """Get complexity grade based on average complexity."""
        if avg_complexity <= 3:
            return "A"
        elif avg_complexity <= 5:
            return "B"
        elif avg_complexity <= 7:
            return "C"
        elif avg_complexity <= 10:
            return "D"
        else:
            return "F"
    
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
