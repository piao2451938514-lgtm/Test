"""使用示例 - 代码审查Agent的各种调用方式"""

from code_review_agent.reviewer import CodeReviewAgent
from code_review_agent.report.generator import ReportGenerator
from code_review_agent.config import ReviewConfig


def example_1_basic_usage():
    """基本用法：审查单个文件"""
    print("=" * 60)
    print("示例 1: 基本用法 - 审查单个文件")
    print("=" * 60)
    
    agent = CodeReviewAgent()
    
    result = agent.review_file("examples/sample_bad_code.py")
    
    if "error" in result:
        print(f"错误: {result['error']}")
        return
    
    summary = result["summary"]
    print(f"文件: {result['file']}")
    print(f"综合评分: {summary['overall_score']}/100")
    print(f"等级: {summary['grade']}")
    print(f"风险等级: {summary['risk_level']}")
    print(f"问题总数: {summary['total_issues']}")
    print()


def example_2_custom_config():
    """自定义配置：只启用部分检查"""
    print("=" * 60)
    print("示例 2: 自定义配置 - 只检查安全和Bug")
    print("=" * 60)
    
    config = ReviewConfig(
        style_check=False,
        complexity_check=False,
        security_check=True,
        bug_check=True,
    )
    
    agent = CodeReviewAgent(config)
    result = agent.review_file("examples/sample_bad_code.py")
    
    if "error" in result:
        print(f"错误: {result['error']}")
        return
    
    checks = result["checks"]
    
    if "security" in checks:
        print(f"安全问题数: {checks['security']['total_issues']}")
        for issue in checks["security"]["issues"][:3]:
            print(f"  - 第{issue['line']}行 [{issue['severity']}] {issue['title']}")
    
    if "bugs" in checks:
        print(f"\n潜在Bug数: {checks['bugs']['total_issues']}")
        for issue in checks["bugs"]["issues"][:3]:
            print(f"  - 第{issue['line']}行 [{issue['severity']}] {issue['message']}")
    
    print()


def example_3_review_code_string():
    """审查代码字符串"""
    print("=" * 60)
    print("示例 3: 审查代码字符串")
    print("=" * 60)
    
    code = '''
def calculate(x, y):
    import os
    result = x + y
    password = "secret123"
    eval(result)
    return result
'''
    
    agent = CodeReviewAgent()
    result = agent.review_code(code, filename="calculate.py")
    
    if "error" in result:
        print(f"错误: {result['error']}")
        return
    
    summary = result["summary"]
    print(f"评分: {summary['overall_score']}/100")
    print(f"问题数: {summary['total_issues']}")
    print()


def example_4_generate_markdown_report():
    """生成Markdown报告"""
    print("=" * 60)
    print("示例 4: 生成Markdown格式报告")
    print("=" * 60)
    
    agent = CodeReviewAgent()
    result = agent.review_file("examples/sample_bad_code.py")
    
    if "error" in result:
        print(f"错误: {result['error']}")
        return
    
    markdown = ReportGenerator.to_markdown(result)
    print(markdown[:500] + "...")
    print("\n(完整报告已截断显示)")
    print()


def example_5_save_report():
    """保存报告到文件"""
    print("=" * 60)
    print("示例 5: 保存报告到文件")
    print("=" * 60)
    
    agent = CodeReviewAgent()
    result = agent.review_file("examples/sample_bad_code.py")
    
    if "error" in result:
        print(f"错误: {result['error']}")
        return
    
    output_path = ReportGenerator.save_report(result, "examples/report.md")
    print(f"Markdown报告已保存到: {output_path}")
    
    output_path = ReportGenerator.save_report(result, "examples/report.json", "json")
    print(f"JSON报告已保存到: {output_path}")
    print()


def example_6_directory_review():
    """审查整个目录"""
    print("=" * 60)
    print("示例 6: 审查目录")
    print("=" * 60)
    
    agent = CodeReviewAgent()
    result = agent.review_directory("examples")
    
    if "error" in result:
        print(f"错误: {result['error']}")
        return
    
    summary = result["summary"]
    print(f"审查文件数: {summary['total_files']}")
    print(f"平均评分: {summary['average_score']}")
    print(f"总体等级: {summary['overall_grade']}")
    print(f"总体风险: {summary['overall_risk']}")
    print(f"总问题数: {summary['total_issues']}")
    print()


if __name__ == "__main__":
    example_1_basic_usage()
    example_2_custom_config()
    example_3_review_code_string()
    example_4_generate_markdown_report()
    example_5_save_report()
    example_6_directory_review()
    
    print("=" * 60)
    print("所有示例运行完成！")
    print("=" * 60)
