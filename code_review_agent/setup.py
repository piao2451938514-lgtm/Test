from setuptools import setup, find_packages

with open("requirements.txt") as f:
    requirements = f.read().splitlines()

setup(
    name="code-review-agent",
    version="1.0.0",
    description="Automated code review agent for Python projects",
    packages=find_packages(),
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "code-review=code_review_agent.cli:main",
        ],
    },
    python_requires=">=3.9",
)
