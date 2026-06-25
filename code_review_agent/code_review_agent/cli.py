"""CLI interface for code review agent."""

import sys
import click
from pathlib import Path

from .reviewer import CodeReviewAgent
from .report.generator import ReportGenerator
from .config import ReviewConfig


@click.group()
@click.version_option(version="1.0.0", prog_name="code-review")
def main():
    """自动化代码审查工具 - Code Review Agent
    
    支持对Python代码进行全面的质量审查，包括：
    - 代码风格检查 (Pylint)
    - 复杂度分析 (Radon)
    - 安全漏洞检测 (Bandit)
    - 潜在Bug检测 (Pyflakes + AST)
    """
    pass


@main.command()
@click.argument("path", type=click.Path(exists=True))
@click.option("--format", "-f", "output_format", 
              type=click.Choice(["markdown", "json", "console"]),
              default="console",
              help="输出格式 (markdown, json, console)")
@click.option("--output", "-o", "output_file",
              type=click.Path(),
              help="输出文件路径")
@click.option("--no-style", is_flag=True, help="跳过代码风格检查")
@click.option("--no-complexity", is_flag=True, help="跳过复杂度分析")
@click.option("--no-security", is_flag=True, help="跳过安全检查")
@click.option("--no-bugs", is_flag=True, help="跳过Bug检测")
@click.option("--max-complexity", type=int, default=10, help="最大圈复杂度阈值")
@click.option("--max-line-length", type=int, default=120, help="最大行长度")
def review(path, output_format, output_file, no_style, no_complexity, 
           no_security, no_bugs, max_complexity, max_line_length):
    """对指定的文件或目录进行代码审查
    
    PATH: 要审查的Python文件或目录路径
    """
    config = ReviewConfig(
        style_check=not no_style,
        complexity_check=not no_complexity,
        security_check=not no_security,
        bug_check=not no_bugs,
        max_complexity=max_complexity,
        max_line_length=max_line_length,
    )
    
    agent = CodeReviewAgent(config)
    
    path_obj = Path(path)
    
    click.echo(f"🔍 正在审查: {path}")
    click.echo("")
    
    if path_obj.is_file():
        results = agent.review_file(str(path_obj))
    else:
        results = agent.review_directory(str(path_obj))
    
    if "error" in results:
        click.echo(f"❌ 错误: {results['error']}", err=True)
        sys.exit(1)
    
    summary = results.get("summary", {})
    
    if output_format == "console":
        _print_console_report(results)
    elif output_format == "json":
        content = ReportGenerator.to_json(results)
        if output_file:
            ReportGenerator.save_report(results, output_file, "json")
            click.echo(f"✅ JSON报告已保存到: {output_file}")
        else:
            click.echo(content)
    elif output_format == "markdown":
        content = ReportGenerator.to_markdown(results)
        if output_file:
            ReportGenerator.save_report(results, output_file, "markdown")
            click.echo(f"✅ Markdown报告已保存到: {output_file}")
        else:
            click.echo(content)
    
    if summary.get("critical_issues", 0) > 0:
        sys.exit(1)
    elif summary.get("risk_level") in ("high", "critical"):
        sys.exit(2)


@main.command()
@click.argument("path", type=click.Path(exists=True))
@click.option("--output", "-o", "output_file",
              type=click.Path(),
              default="code_review_report.md",
              help="输出文件路径")
def report(path, output_file):
    """生成完整的Markdown格式审查报告
    
    PATH: 要审查的Python文件或目录路径
    """
    agent = CodeReviewAgent()
    
    path_obj = Path(path)
    
    click.echo(f"📝 正在生成报告: {path}")
    
    if path_obj.is_file():
        results = agent.review_file(str(path_obj))
    else:
        results = agent.review_directory(str(path_obj))
    
    if "error" in results:
        click.echo(f"❌ 错误: {results['error']}", err=True)
        sys.exit(1)
    
    saved_path = ReportGenerator.save_report(results, output_file, "markdown")
    click.echo(f"✅ 报告已保存到: {saved_path}")


@main.command()
@click.option("--host", "-h", default="0.0.0.0", help="监听地址")
@click.option("--port", "-p", default=8000, type=int, help="监听端口")
def serve(host, port):
    """启动HTTP API服务
    
    启动一个FastAPI服务，提供代码审查的REST API接口。
    """
    try:
        import uvicorn
        from .api import app
    except ImportError as e:
        click.echo(f"❌ 缺少依赖: {e}", err=True)
        click.echo("请运行: pip install fastapi uvicorn python-multipart", err=True)
        sys.exit(1)
    
    click.echo(f"🚀 启动代码审查API服务...")
    click.echo(f"   地址: http://{host}:{port}")
    click.echo(f"   文档: http://{host}:{port}/docs")
    click.echo("")
    click.echo("按 Ctrl+C 停止服务")
    
    uvicorn.run(app, host=host, port=port)


def _print_console_report(results):
    """在控制台打印简洁的审查报告。"""
    summary = results.get("summary", {})
    
    if "files" in results:
        _print_directory_console(results)
    else:
        _print_file_console(results)


def _print_file_console(results):
    """打印单文件审查报告到控制台。"""
    file_path = results.get("file", "Unknown")
    summary = results.get("summary", {})
    checks = results.get("checks", {})
    
    click.echo(f"📄 文件: {file_path}")
    click.echo("")
    
    score = summary.get("overall_score", 0)
    grade = summary.get("grade", "F")
    risk = summary.get("risk_level", "unknown")
    
    grade_colors = {
        "A": "green",
        "B": "cyan",
        "C": "yellow",
        "D": "magenta",
        "F": "red",
    }
    
    click.echo(f"综合评分: {click.style(f'{score}/100', bold=True)} "
               f"等级: {click.style(grade, fg=grade_colors.get(grade, 'white'), bold=True)} "
               f"风险: {click.style(risk.upper(), fg='red' if risk in ('high', 'critical') else 'yellow')}")
    click.echo("")
    
    click.echo("问题统计:")
    click.echo(f"  🔴 严重 (Critical): {summary.get('critical_issues', 0)}")
    click.echo(f"  🟠 高 (High): {summary.get('high_issues', 0)}")
    click.echo(f"  🟡 中 (Medium): {summary.get('medium_issues', 0)}")
    click.echo(f"  🟢 低 (Low): {summary.get('low_issues', 0)}")
    click.echo(f"  总计: {summary.get('total_issues', 0)}")
    click.echo("")
    
    if "style" in checks:
        style = checks["style"]
        click.echo(f"🎨 风格评分: {style.get('score', 0)}/10  "
                   f"问题数: {style.get('total_issues', 0)}")
    
    if "complexity" in checks:
        complexity = checks["complexity"]
        click.echo(f"📊 可维护性: {complexity.get('maintainability_index', 0)} "
                   f"({complexity.get('maintainability_grade', 'F')})  "
                   f"平均复杂度: {complexity.get('average_complexity', 0)}")
    
    if "security" in checks:
        security = checks["security"]
        click.echo(f"🔒 安全问题: {security.get('total_issues', 0)}")
    
    if "bugs" in checks:
        bugs = checks["bugs"]
        click.echo(f"🐛 潜在Bug: {bugs.get('total_issues', 0)}")
    
    click.echo("")
    
    all_issues = []
    for check_name, check_data in checks.items():
        for issue in check_data.get("issues", []):
            issue["check"] = check_name
            all_issues.append(issue)
    
    critical_high = [i for i in all_issues if i.get("severity") in ("critical", "high")]
    
    if critical_high:
        click.echo("⚠️  需要重点关注的问题:")
        click.echo("")
        for issue in critical_high[:10]:
            line = issue.get("line", "-")
            severity = issue.get("severity", "-")
            message = issue.get("message", issue.get("title", "-"))
            code = issue.get("code", "")
            
            severity_color = "red" if severity == "critical" else "yellow"
            click.echo(f"  [{line}] {click.style(severity.upper(), fg=severity_color)} "
                       f"{code} - {message}")
        
        if len(critical_high) > 10:
            click.echo(f"  ... 还有 {len(critical_high) - 10} 个高优先级问题")
        
        click.echo("")
    
    click.echo("使用 --format markdown 或 report 命令查看完整详细报告")


def _print_directory_console(results):
    """打印目录审查报告到控制台。"""
    dir_path = results.get("directory", "Unknown")
    summary = results.get("summary", {})
    
    click.echo(f"📁 目录: {dir_path}")
    click.echo(f"📊 审查文件数: {summary.get('total_files', 0)}")
    click.echo("")
    
    avg_score = summary.get("average_score", 0)
    overall_grade = summary.get("overall_grade", "F")
    overall_risk = summary.get("overall_risk", "unknown")
    
    grade_colors = {
        "A": "green",
        "B": "cyan",
        "C": "yellow",
        "D": "magenta",
        "F": "red",
    }
    
    click.echo(f"平均评分: {click.style(f'{avg_score}/100', bold=True)} "
               f"总体等级: {click.style(overall_grade, fg=grade_colors.get(overall_grade, 'white'), bold=True)} "
               f"总体风险: {click.style(overall_risk.upper(), fg='red' if overall_risk in ('high', 'critical') else 'yellow')}")
    click.echo("")
    
    click.echo("问题统计:")
    click.echo(f"  🔴 严重 (Critical): {summary.get('critical_issues', 0)}")
    click.echo(f"  🟠 高 (High): {summary.get('high_issues', 0)}")
    click.echo(f"  🟡 中 (Medium): {summary.get('medium_issues', 0)}")
    click.echo(f"  🟢 低 (Low): {summary.get('low_issues', 0)}")
    click.echo(f"  总计: {summary.get('total_issues', 0)}")
    click.echo("")
    
    click.echo("各等级文件分布:")
    grades = summary.get("files_by_grade", {})
    for grade in ["A", "B", "C", "D", "F"]:
        count = grades.get(grade, 0)
        bar = "█" * count
        color = grade_colors.get(grade, "white")
        click.echo(f"  {grade}: {click.style(bar, fg=color)} {count}")
    click.echo("")
    
    critical_files = summary.get("files_with_critical_issues", 0)
    if critical_files > 0:
        click.echo(f"⚠️  有 {critical_files} 个文件包含严重问题")
        click.echo("")
    
    click.echo("使用 --format markdown 或 report 命令查看完整详细报告")


if __name__ == "__main__":
    main()
