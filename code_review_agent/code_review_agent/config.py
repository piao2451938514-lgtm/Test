"""Configuration for code review agent."""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class ReviewConfig:
    """Configuration for code review."""
    
    style_check: bool = True
    complexity_check: bool = True
    security_check: bool = True
    bug_check: bool = True
    
    max_complexity: int = 10
    max_line_length: int = 120
    
    exclude_patterns: List[str] = field(default_factory=lambda: [
        "**/__pycache__/**",
        "**/.git/**",
        "**/venv/**",
        "**/env/**",
        "**/node_modules/**",
        "**/dist/**",
        "**/build/**",
        "*.egg-info/**",
    ])
    
    report_format: str = "markdown"
    output_file: Optional[str] = None
