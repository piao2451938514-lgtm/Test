"""HTTP API for code review agent using FastAPI."""

from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse, PlainTextResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import tempfile
import os
from pathlib import Path

from .reviewer import CodeReviewAgent
from .report.generator import ReportGenerator
from .config import ReviewConfig

app = FastAPI(
    title="Code Review Agent API",
    description="自动化代码审查工具 API - 支持Python代码的风格、复杂度、安全和Bug检测",
    version="1.0.0",
)


class ReviewRequest(BaseModel):
    """Code review request model."""
    code: str
    filename: Optional[str] = "review.py"
    style_check: Optional[bool] = True
    complexity_check: Optional[bool] = True
    security_check: Optional[bool] = True
    bug_check: Optional[bool] = True
    max_complexity: Optional[int] = 10
    max_line_length: Optional[int] = 120
    output_format: Optional[str] = "json"


class ReviewResponse(BaseModel):
    """Code review response model."""
    success: bool
    file: Optional[str] = None
    summary: Optional[Dict[str, Any]] = None
    checks: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class DirectoryReviewRequest(BaseModel):
    """Directory review request model."""
    path: str
    style_check: Optional[bool] = True
    complexity_check: Optional[bool] = True
    security_check: Optional[bool] = True
    bug_check: Optional[bool] = True
    max_complexity: Optional[int] = 10
    max_line_length: Optional[int] = 120


def _create_agent(request_data) -> CodeReviewAgent:
    """Create a CodeReviewAgent from request data."""
    config = ReviewConfig(
        style_check=request_data.get("style_check", True),
        complexity_check=request_data.get("complexity_check", True),
        security_check=request_data.get("security_check", True),
        bug_check=request_data.get("bug_check", True),
        max_complexity=request_data.get("max_complexity", 10),
        max_line_length=request_data.get("max_line_length", 120),
    )
    return CodeReviewAgent(config)


@app.get("/")
async def root():
    """Root endpoint - API info."""
    return {
        "name": "Code Review Agent API",
        "version": "1.0.0",
        "description": "自动化代码审查工具 API",
        "endpoints": {
            "POST /review/code": "审查代码字符串",
            "POST /review/file": "审查上传的Python文件",
            "POST /review/directory": "审查服务器上的目录",
            "GET /health": "健康检查",
        },
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "code-review-agent"}


@app.post("/review/code", response_model=ReviewResponse)
async def review_code(request: ReviewRequest):
    """审查Python代码字符串
    
    - **code**: 要审查的Python代码
    - **filename**: 文件名（可选）
    - **style_check**: 是否进行风格检查
    - **complexity_check**: 是否进行复杂度分析
    - **security_check**: 是否进行安全检查
    - **bug_check**: 是否进行Bug检测
    - **max_complexity**: 最大圈复杂度阈值
    - **max_line_length**: 最大行长度
    - **output_format**: 输出格式 (json, markdown)
    """
    try:
        agent = _create_agent(request.dict())
        results = agent.review_code(request.code, request.filename)
        
        if "error" in results:
            return ReviewResponse(success=False, error=results["error"])
        
        if request.output_format == "markdown":
            markdown = ReportGenerator.to_markdown(results)
            return PlainTextResponse(content=markdown, media_type="text/markdown")
        
        return ReviewResponse(
            success=True,
            file=results.get("file"),
            summary=results.get("summary"),
            checks=results.get("checks"),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/review/file")
async def review_file(
    file: UploadFile = File(...),
    style_check: bool = Form(True),
    complexity_check: bool = Form(True),
    security_check: bool = Form(True),
    bug_check: bool = Form(True),
    max_complexity: int = Form(10),
    max_line_length: int = Form(120),
    output_format: str = Form("json"),
):
    """审查上传的Python文件
    
    - **file**: 要审查的Python文件
    - **style_check**: 是否进行风格检查
    - **complexity_check**: 是否进行复杂度分析
    - **security_check**: 是否进行安全检查
    - **bug_check**: 是否进行Bug检测
    - **max_complexity**: 最大圈复杂度阈值
    - **max_line_length**: 最大行长度
    - **output_format**: 输出格式 (json, markdown)
    """
    if not file.filename or not file.filename.endswith('.py'):
        raise HTTPException(
            status_code=400, 
            detail="请上传Python文件 (.py)"
        )
    
    try:
        contents = await file.read()
        code = contents.decode('utf-8')
        
        config = ReviewConfig(
            style_check=style_check,
            complexity_check=complexity_check,
            security_check=security_check,
            bug_check=bug_check,
            max_complexity=max_complexity,
            max_line_length=max_line_length,
        )
        
        agent = CodeReviewAgent(config)
        results = agent.review_code(code, file.filename)
        
        if "error" in results:
            raise HTTPException(status_code=400, detail=results["error"])
        
        if output_format == "markdown":
            markdown = ReportGenerator.to_markdown(results)
            return PlainTextResponse(content=markdown, media_type="text/markdown")
        
        return JSONResponse(content={
            "success": True,
            "file": results.get("file"),
            "summary": results.get("summary"),
            "checks": results.get("checks"),
        })
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/review/directory")
async def review_directory(request: DirectoryReviewRequest):
    """审查服务器上指定目录的Python代码
    
    - **path**: 目录路径（服务器本地路径）
    - **style_check**: 是否进行风格检查
    - **complexity_check**: 是否进行复杂度分析
    - **security_check**: 是否进行安全检查
    - **bug_check**: 是否进行Bug检测
    - **max_complexity**: 最大圈复杂度阈值
    - **max_line_length**: 最大行长度
    """
    dir_path = Path(request.path)
    
    if not dir_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"目录不存在: {request.path}"
        )
    
    if not dir_path.is_dir():
        raise HTTPException(
            status_code=400,
            detail=f"路径不是目录: {request.path}"
        )
    
    try:
        agent = _create_agent(request.dict())
        results = agent.review_directory(str(dir_path))
        
        if "error" in results:
            raise HTTPException(status_code=400, detail=results["error"])
        
        return JSONResponse(content={
            "success": True,
            "directory": results.get("directory"),
            "total_files": results.get("total_files"),
            "summary": results.get("summary"),
            "files": results.get("files"),
        })
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/report/markdown")
async def generate_markdown_report(request: ReviewRequest):
    """生成Markdown格式的代码审查报告
    
    返回完整的Markdown格式报告
    """
    try:
        agent = _create_agent(request.dict())
        results = agent.review_code(request.code, request.filename)
        
        if "error" in results:
            raise HTTPException(status_code=400, detail=results["error"])
        
        markdown = ReportGenerator.to_markdown(results)
        return PlainTextResponse(content=markdown, media_type="text/markdown")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/report/json")
async def generate_json_report(request: ReviewRequest):
    """生成JSON格式的代码审查报告
    
    返回完整的JSON格式报告
    """
    try:
        agent = _create_agent(request.dict())
        results = agent.review_code(request.code, request.filename)
        
        if "error" in results:
            raise HTTPException(status_code=400, detail=results["error"])
        
        json_content = ReportGenerator.to_json(results)
        return JSONResponse(content=results)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
