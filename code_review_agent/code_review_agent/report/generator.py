"""Report generator for code review results."""

import json
from typing import Dict, Any, Optional
from pathlib import Path


class ReportGenerator:
    """Generate code review reports in various formats."""
    
    @staticmethod
    def to_json(review_results: Dict[str, Any], pretty: bool = True) -> str:
        """Convert review results to JSON format.
        
        Args:
            review_results: The review results dictionary
            pretty: Whether to pretty-print the JSON
            
        Returns:
            JSON string
        """
        indent = 2 if pretty else None
        return json.dumps(review_results, indent=indent, default=str, ensure_ascii=False)
    
    @staticmethod
    def to_markdown(review_results: Dict[str, Any]) -> str:
        """Convert review results to Markdown format.
        
        Args:
            review_results: The review results dictionary
            
        Returns:
            Markdown string
        """
        if "files" in review_results:
            return ReportGenerator._directory_to_markdown(review_results)
        else:
            return ReportGenerator._file_to_markdown(review_results)
    
    @staticmethod
    def _file_to_markdown(results: Dict[str, Any]) -> str:
        """Generate markdown report for a single file."""
        lines = []
        
        file_path = results.get("file", "Unknown")
        summary = results.get("summary", {})
        checks = results.get("checks", {})
        
        lines.append(f"# Code Review Report: {Path(file_path).name}")
        lines.append("")
        lines.append(f"**文件路径**: `{file_path}`")
        lines.append("")
        
        grade = summary.get("grade", "F")
        risk_level = summary.get("risk_level", "unknown")
        score = summary.get("overall_score", 0)
        
        lines.append("## 总体评分")
        lines.append("")
        lines.append(f"| 指标 | 值 |")
        lines.append(f"|------|-----|")
        lines.append(f"| 综合评分 | **{score}/100** |")
        lines.append(f"| 等级 | **{grade}** |")
        lines.append(f"| 风险等级 | **{risk_level.upper()}** |")
        lines.append("")
        
        lines.append("## 问题统计")
        lines.append("")
        lines.append(f"| 严重程度 | 数量 |")
        lines.append(f"|----------|------|")
        lines.append(f"| 🔴 Critical (严重) | {summary.get('critical_issues', 0)} |")
        lines.append(f"| 🟠 High (高) | {summary.get('high_issues', 0)} |")
        lines.append(f"| 🟡 Medium (中) | {summary.get('medium_issues', 0)} |")
        lines.append(f"| 🟢 Low (低) | {summary.get('low_issues', 0)} |")
        lines.append(f"| **总计** | **{summary.get('total_issues', 0)}** |")
        lines.append("")
        
        if "style" in checks:
            style = checks["style"]
            lines.append("## 🎨 代码风格检查 (Pylint)")
            lines.append("")
            lines.append(f"- **风格评分**: {style.get('score', 0)}/10")
            lines.append(f"- **问题数量**: {style.get('total_issues', 0)}")
            lines.append("")
            
            issues = style.get("issues", [])
            if issues:
                lines.append("### 风格问题详情")
                lines.append("")
                lines.append("| 行号 | 严重程度 | 代码 | 描述 |")
                lines.append("|------|----------|------|------|")
                for issue in issues[:20]:
                    line_num = issue.get("line", "-")
                    severity = issue.get("severity", "-")
                    code = issue.get("code", "-")
                    message = issue.get("message", "-").replace("|", "\\|")
                    lines.append(f"| {line_num} | {severity} | `{code}` | {message} |")
                if len(issues) > 20:
                    lines.append("")
                    lines.append(f"> 还有 {len(issues) - 20} 个问题未显示...")
                lines.append("")
        
        if "complexity" in checks:
            complexity = checks["complexity"]
            lines.append("## 📊 复杂度分析 (Radon)")
            lines.append("")
            lines.append(f"- **可维护性指数**: {complexity.get('maintainability_index', 0)} ({complexity.get('maintainability_grade', 'F')})")
            lines.append(f"- **平均圈复杂度**: {complexity.get('average_complexity', 0)}")
            lines.append(f"- **高复杂度函数数**: {complexity.get('high_complexity_count', 0)}")
            lines.append(f"- **函数总数**: {complexity.get('functions_count', 0)}")
            lines.append("")
            
            raw = complexity.get("raw_metrics", {})
            lines.append("### 代码统计")
            lines.append("")
            lines.append(f"| 指标 | 值 |")
            lines.append(f"|------|-----|")
            lines.append(f"| 总行数 (LOC) | {raw.get('loc', 0)} |")
            lines.append(f"| 逻辑行 (LLOC) | {raw.get('lloc', 0)} |")
            lines.append(f"| 源代码行 (SLOC) | {raw.get('sloc', 0)} |")
            lines.append(f"| 注释行 | {raw.get('comments', 0)} |")
            lines.append(f"| 空行 | {raw.get('blank', 0)} |")
            lines.append("")
            
            functions = complexity.get("functions", [])
            high_risk = [f for f in functions if f.get("risk_level") in ("high", "critical")]
            if high_risk:
                lines.append("### ⚠️ 高复杂度函数")
                lines.append("")
                lines.append("| 函数名 | 行号 | 复杂度 | 风险等级 |")
                lines.append("|--------|------|--------|----------|")
                for func in high_risk:
                    name = func.get("name", "-")
                    if func.get("classname"):
                        name = f"{func['classname']}.{name}"
                    lines.append(f"| {name} | {func.get('lineno', '-')} | {func.get('complexity', '-')} | {func.get('risk_level', '-')} |")
                lines.append("")
        
        if "security" in checks:
            security = checks["security"]
            lines.append("## 🔒 安全检查 (Bandit)")
            lines.append("")
            lines.append(f"- **安全问题总数**: {security.get('total_issues', 0)}")
            
            sec_sev = security.get("by_severity", {})
            lines.append(f"- 🔴 Critical: {sec_sev.get('critical', 0)}")
            lines.append(f"- 🟠 High: {sec_sev.get('high', 0)}")
            lines.append(f"- 🟡 Medium: {sec_sev.get('medium', 0)}")
            lines.append(f"- 🟢 Low: {sec_sev.get('low', 0)}")
            lines.append("")
            
            issues = security.get("issues", [])
            if issues:
                lines.append("### 安全问题详情")
                lines.append("")
                lines.append("| 行号 | 严重程度 | 置信度 | 代码 | 描述 |")
                lines.append("|------|----------|--------|------|------|")
                for issue in issues[:15]:
                    line_num = issue.get("line", "-")
                    severity = issue.get("severity", "-")
                    confidence = issue.get("confidence", "-")
                    code = issue.get("code", "-")
                    title = issue.get("title", "-").replace("|", "\\|")
                    lines.append(f"| {line_num} | {severity} | {confidence} | `{code}` | {title} |")
                if len(issues) > 15:
                    lines.append("")
                    lines.append(f"> 还有 {len(issues) - 15} 个问题未显示...")
                lines.append("")
        
        if "bugs" in checks:
            bugs = checks["bugs"]
            lines.append("## 🐛 Bug 检测 (Pyflakes + AST)")
            lines.append("")
            lines.append(f"- **潜在Bug总数**: {bugs.get('total_issues', 0)}")
            
            bug_sev = bugs.get("by_severity", {})
            lines.append(f"- 🔴 Critical: {bug_sev.get('critical', 0)}")
            lines.append(f"- 🟠 High: {bug_sev.get('high', 0)}")
            lines.append(f"- 🟡 Medium: {bug_sev.get('medium', 0)}")
            lines.append(f"- 🟢 Low: {bug_sev.get('low', 0)}")
            lines.append("")
            
            issues = bugs.get("issues", [])
            if issues:
                lines.append("### Bug详情")
                lines.append("")
                lines.append("| 行号 | 严重程度 | 类型 | 代码 | 描述 |")
                lines.append("|------|----------|------|------|------|")
                for issue in issues[:20]:
                    line_num = issue.get("line", "-")
                    severity = issue.get("severity", "-")
                    issue_type = issue.get("type", "-")
                    code = issue.get("code", "-")
                    message = issue.get("message", "-").replace("|", "\\|")
                    lines.append(f"| {line_num} | {severity} | {issue_type} | `{code}` | {message} |")
                if len(issues) > 20:
                    lines.append("")
                    lines.append(f"> 还有 {len(issues) - 20} 个问题未显示...")
                lines.append("")
        
        lines.append("---")
        lines.append("")
        lines.append(f"*报告生成时间: {results.get('review_timestamp', 'Unknown')}*")
        
        return "\n".join(lines)
    
    @staticmethod
    def _directory_to_markdown(results: Dict[str, Any]) -> str:
        """Generate markdown report for a directory."""
        lines = []
        
        dir_path = results.get("directory", "Unknown")
        summary = results.get("summary", {})
        
        lines.append(f"# Code Review Report: {Path(dir_path).name}")
        lines.append("")
        lines.append(f"**目录路径**: `{dir_path}`")
        lines.append(f"**审查文件数**: {summary.get('total_files', 0)}")
        lines.append("")
        
        lines.append("## 总体概览")
        lines.append("")
        lines.append(f"| 指标 | 值 |")
        lines.append(f"|------|-----|")
        lines.append(f"| 平均评分 | **{summary.get('average_score', 0)}/100** |")
        lines.append(f"| 总体等级 | **{summary.get('overall_grade', 'F')}** |")
        lines.append(f"| 总体风险 | **{summary.get('overall_risk', 'unknown').upper()}** |")
        lines.append(f"| 有严重问题的文件 | {summary.get('files_with_critical_issues', 0)} |")
        lines.append("")
        
        lines.append("### 各等级文件分布")
        lines.append("")
        grades = summary.get("files_by_grade", {})
        lines.append("| 等级 | 文件数 |")
        lines.append("|------|--------|")
        for grade in ["A", "B", "C", "D", "F"]:
            count = grades.get(grade, 0)
            lines.append(f"| {grade} | {count} |")
        lines.append("")
        
        lines.append("### 问题统计")
        lines.append("")
        lines.append(f"| 严重程度 | 数量 |")
        lines.append(f"|----------|------|")
        lines.append(f"| 🔴 Critical (严重) | {summary.get('critical_issues', 0)} |")
        lines.append(f"| 🟠 High (高) | {summary.get('high_issues', 0)} |")
        lines.append(f"| 🟡 Medium (中) | {summary.get('medium_issues', 0)} |")
        lines.append(f"| 🟢 Low (低) | {summary.get('low_issues', 0)} |")
        lines.append(f"| **总计** | **{summary.get('total_issues', 0)}** |")
        lines.append("")
        
        lines.append("## 各文件详情")
        lines.append("")
        lines.append("| 文件 | 评分 | 等级 | 风险 | 问题数 |")
        lines.append("|------|------|------|------|--------|")
        
        for file_result in results.get("files", []):
            file_path = file_result.get("file", "-")
            file_summary = file_result.get("summary", {})
            file_name = Path(file_path).name
            score = file_summary.get("overall_score", 0)
            grade = file_summary.get("grade", "F")
            risk = file_summary.get("risk_level", "-")
            total_issues = file_summary.get("total_issues", 0)
            lines.append(f"| {file_name} | {score} | {grade} | {risk} | {total_issues} |")
        
        lines.append("")
        
        critical_files = [
            f for f in results.get("files", [])
            if f.get("summary", {}).get("critical_issues", 0) > 0
        ]
        
        if critical_files:
            lines.append("## ⚠️ 需要重点关注的文件")
            lines.append("")
            for file_result in critical_files:
                file_path = file_result.get("file", "-")
                file_summary = file_result.get("summary", {})
                lines.append(f"### {Path(file_path).name}")
                lines.append("")
                lines.append(f"- 路径: `{file_path}`")
                lines.append(f"- 评分: {file_summary.get('overall_score', 0)}")
                lines.append(f"- 严重问题: {file_summary.get('critical_issues', 0)}")
                lines.append(f"- 高风险问题: {file_summary.get('high_issues', 0)}")
                lines.append("")
        
        lines.append("---")
        lines.append("")
        lines.append(f"*报告生成时间: {results.get('review_timestamp', 'Unknown')}*")
        
        return "\n".join(lines)
    
    @staticmethod
    def save_report(review_results: Dict[str, Any], output_path: str, 
                    format: Optional[str] = None) -> str:
        """Save review report to a file.
        
        Args:
            review_results: The review results dictionary
            output_path: Path to save the report
            format: Format to use (json, markdown). If None, infer from extension.
            
        Returns:
            The path where the report was saved
        """
        output_path = Path(output_path)
        
        if format is None:
            suffix = output_path.suffix.lower()
            if suffix in (".json",):
                format = "json"
            elif suffix in (".md", ".markdown"):
                format = "markdown"
            else:
                format = "markdown"
        
        if format == "json":
            content = ReportGenerator.to_json(review_results)
        else:
            content = ReportGenerator.to_markdown(review_results)
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)
        
        return str(output_path)
