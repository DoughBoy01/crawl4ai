"""
Crawl4AI Dashboard Backend
FastAPI server providing REST API for web crawling operations
"""

import asyncio
import json
import logging
import uuid
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Any
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field

# Import Crawl4AI components
try:
    from crawl4ai import AsyncWebCrawler
    from crawl4ai.async_configs import BrowserConfig, CrawlerRunConfig
    from crawl4ai.extraction_strategy import (
        LLMExtractionStrategy,
        JsonCssExtractionStrategy,
    )
    from crawl4ai.content_filter_strategy import PruningContentFilter, BM25ContentFilter
except ImportError as e:
    print(f"Warning: Could not import crawl4ai: {e}")
    print("Make sure crawl4ai is installed: pip install crawl4ai")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Job storage (in production, use a database)
jobs_db: Dict[str, Dict] = {}
results_db: Dict[str, Any] = {}

# Job status enum
class JobStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


# Request/Response models
class CrawlJobRequest(BaseModel):
    url: str = Field(..., description="URL to crawl")

    # Basic options
    word_count_threshold: int = Field(50, description="Minimum word count for content blocks")
    css_selector: Optional[str] = Field(None, description="CSS selector to extract specific content")

    # Markdown options
    generate_markdown: bool = Field(True, description="Generate markdown output")

    # Content filtering
    use_pruning_filter: bool = Field(False, description="Remove boilerplate content")
    pruning_threshold: float = Field(0.5, description="Pruning filter threshold (0-1)")

    # Extraction
    extraction_type: str = Field("none", description="Type: none, llm, css_json, xpath_json")
    extraction_schema: Optional[Dict] = Field(None, description="Schema for extraction")
    css_extraction_schema: Optional[Dict] = Field(None, description="CSS-based extraction schema")

    # LLM options (if extraction_type == 'llm')
    llm_provider: Optional[str] = Field(None, description="LLM provider: openai, ollama, anthropic")
    llm_api_token: Optional[str] = Field(None, description="API token for LLM provider")
    llm_model: Optional[str] = Field(None, description="Model name")
    llm_instruction: Optional[str] = Field(None, description="Instruction for LLM extraction")

    # Browser options
    headless: bool = Field(True, description="Run browser in headless mode")
    enable_stealth: bool = Field(False, description="Enable stealth mode to bypass bot detection")
    user_agent: Optional[str] = Field(None, description="Custom user agent")

    # Wait options
    wait_for: Optional[str] = Field(None, description="CSS selector to wait for before extraction")
    delay_before_return: float = Field(0.0, description="Delay in seconds before extracting content")

    # JavaScript execution
    js_code: Optional[str] = Field(None, description="JavaScript code to execute on page")

    # Screenshots and media
    take_screenshot: bool = Field(False, description="Capture screenshot")
    exclude_external_images: bool = Field(False, description="Exclude external images from extraction")

    # Caching
    bypass_cache: bool = Field(False, description="Bypass cache for this request")

    # Advanced
    scan_full_page: bool = Field(False, description="Scroll through entire page before extraction")
    exclude_external_links: bool = Field(False, description="Remove external links from content")


class CrawlJobResponse(BaseModel):
    job_id: str
    status: JobStatus
    url: str
    created_at: str
    message: str = "Job created successfully"


class JobStatusResponse(BaseModel):
    job_id: str
    status: JobStatus
    url: str
    created_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    progress: int = 0
    error: Optional[str] = None


class CrawlResultResponse(BaseModel):
    job_id: str
    status: JobStatus
    url: str
    html: Optional[str] = None
    markdown: Optional[str] = None
    extracted_data: Optional[Any] = None
    links: Optional[List[Dict]] = None
    media: Optional[Dict] = None
    metadata: Optional[Dict] = None
    screenshot: Optional[str] = None
    success: bool
    error: Optional[str] = None


# Global crawler instance
crawler = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for FastAPI app"""
    global crawler

    # Startup
    logger.info("Starting Crawl4AI Dashboard...")
    try:
        # Initialize crawler with default config
        browser_config = BrowserConfig(
            headless=True,
            verbose=False
        )
        crawler = AsyncWebCrawler(config=browser_config)
        await crawler.__aenter__()
        logger.info("Crawler initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize crawler: {e}")

    yield

    # Shutdown
    logger.info("Shutting down Crawl4AI Dashboard...")
    if crawler:
        try:
            await crawler.__aexit__(None, None, None)
            logger.info("Crawler closed successfully")
        except Exception as e:
            logger.error(f"Error closing crawler: {e}")


# Create FastAPI app
app = FastAPI(
    title="Crawl4AI Dashboard",
    description="Web-based interface for Crawl4AI web crawler",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def execute_crawl_job(job_id: str, request: CrawlJobRequest):
    """Background task to execute crawl job"""
    global crawler, jobs_db, results_db

    try:
        # Update job status
        jobs_db[job_id]["status"] = JobStatus.RUNNING
        jobs_db[job_id]["started_at"] = datetime.now().isoformat()
        jobs_db[job_id]["progress"] = 10

        logger.info(f"Starting crawl job {job_id} for URL: {request.url}")

        # Build extraction strategy
        extraction_strategy = None
        if request.extraction_type == "llm" and request.llm_provider:
            extraction_strategy = LLMExtractionStrategy(
                provider=request.llm_provider,
                api_token=request.llm_api_token,
                instruction=request.llm_instruction or "Extract all important information",
                schema=request.extraction_schema,
            )
        elif request.extraction_type == "css_json" and request.css_extraction_schema:
            extraction_strategy = JsonCssExtractionStrategy(
                schema=request.css_extraction_schema
            )

        # Build content filter
        content_filter = None
        if request.use_pruning_filter:
            content_filter = PruningContentFilter(
                threshold=request.pruning_threshold,
                threshold_type="fixed"
            )

        jobs_db[job_id]["progress"] = 30

        # Build crawler config
        run_config = CrawlerRunConfig(
            word_count_threshold=request.word_count_threshold,
            css_selector=request.css_selector,
            extraction_strategy=extraction_strategy,
            content_filter=content_filter,
            wait_for=request.wait_for,
            delay_before_return_html=request.delay_before_return,
            js_code=request.js_code,
            screenshot=request.take_screenshot,
            exclude_external_images=request.exclude_external_images,
            exclude_external_links=request.exclude_external_links,
            scan_full_page=request.scan_full_page,
            cache_mode="BYPASS" if request.bypass_cache else "ENABLED",
        )

        # Update browser config if needed
        if request.user_agent or request.enable_stealth or not request.headless:
            browser_config = BrowserConfig(
                headless=request.headless,
                user_agent=request.user_agent,
                enable_stealth=request.enable_stealth,
                verbose=False
            )
            # Reinitialize crawler with new config
            await crawler.__aexit__(None, None, None)
            new_crawler = AsyncWebCrawler(config=browser_config)
            await new_crawler.__aenter__()
            globals()['crawler'] = new_crawler

        jobs_db[job_id]["progress"] = 50

        # Execute crawl
        result = await crawler.arun(
            url=request.url,
            config=run_config
        )

        jobs_db[job_id]["progress"] = 90

        # Store results
        results_db[job_id] = {
            "html": result.html if len(result.html) < 100000 else result.html[:100000] + "... (truncated)",
            "markdown": result.markdown.raw_markdown if result.markdown else None,
            "fit_markdown": result.markdown.fit_markdown if result.markdown else None,
            "extracted_data": result.extracted_content if hasattr(result, 'extracted_content') else None,
            "links": {
                "internal": [{"url": link["href"], "text": link.get("text", "")} for link in result.links.get("internal", [])[:50]],
                "external": [{"url": link["href"], "text": link.get("text", "")} for link in result.links.get("external", [])[:50]],
            } if result.links else None,
            "media": {
                "images": [{"src": img["src"], "alt": img.get("alt", "")} for img in result.media.get("images", [])[:20]],
            } if result.media else None,
            "metadata": result.metadata if hasattr(result, 'metadata') else None,
            "screenshot": result.screenshot if request.take_screenshot else None,
            "success": result.success,
            "error": result.error_message if hasattr(result, 'error_message') else None,
        }

        # Update job status
        jobs_db[job_id]["status"] = JobStatus.COMPLETED if result.success else JobStatus.FAILED
        jobs_db[job_id]["completed_at"] = datetime.now().isoformat()
        jobs_db[job_id]["progress"] = 100
        jobs_db[job_id]["error"] = result.error_message if hasattr(result, 'error_message') and result.error_message else None

        logger.info(f"Crawl job {job_id} completed successfully")

    except Exception as e:
        logger.error(f"Error executing crawl job {job_id}: {e}", exc_info=True)
        jobs_db[job_id]["status"] = JobStatus.FAILED
        jobs_db[job_id]["completed_at"] = datetime.now().isoformat()
        jobs_db[job_id]["error"] = str(e)
        jobs_db[job_id]["progress"] = 0
        results_db[job_id] = {
            "success": False,
            "error": str(e)
        }


# API Endpoints

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the dashboard HTML"""
    html_file = Path(__file__).parent.parent / "frontend" / "index.html"
    if html_file.exists():
        return html_file.read_text()
    return """
    <html>
        <body>
            <h1>Crawl4AI Dashboard</h1>
            <p>Frontend not found. Please ensure the frontend files are in the correct location.</p>
            <p>API is available at <a href="/docs">/docs</a></p>
        </body>
    </html>
    """


@app.post("/api/jobs", response_model=CrawlJobResponse)
async def create_crawl_job(request: CrawlJobRequest, background_tasks: BackgroundTasks):
    """Create a new crawl job"""

    # Generate job ID
    job_id = str(uuid.uuid4())

    # Store job info
    jobs_db[job_id] = {
        "job_id": job_id,
        "status": JobStatus.QUEUED,
        "url": request.url,
        "created_at": datetime.now().isoformat(),
        "started_at": None,
        "completed_at": None,
        "progress": 0,
        "error": None,
        "config": request.dict()
    }

    # Start background task
    background_tasks.add_task(execute_crawl_job, job_id, request)

    return CrawlJobResponse(
        job_id=job_id,
        status=JobStatus.QUEUED,
        url=request.url,
        created_at=jobs_db[job_id]["created_at"]
    )


@app.get("/api/jobs/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str):
    """Get status of a specific job"""

    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")

    job = jobs_db[job_id]

    return JobStatusResponse(
        job_id=job["job_id"],
        status=job["status"],
        url=job["url"],
        created_at=job["created_at"],
        started_at=job.get("started_at"),
        completed_at=job.get("completed_at"),
        progress=job.get("progress", 0),
        error=job.get("error")
    )


@app.get("/api/jobs", response_model=List[JobStatusResponse])
async def list_jobs(limit: int = 50, status: Optional[JobStatus] = None):
    """List all jobs with optional status filter"""

    jobs = list(jobs_db.values())

    # Filter by status if provided
    if status:
        jobs = [j for j in jobs if j["status"] == status]

    # Sort by created_at descending
    jobs.sort(key=lambda x: x["created_at"], reverse=True)

    # Limit results
    jobs = jobs[:limit]

    return [
        JobStatusResponse(
            job_id=job["job_id"],
            status=job["status"],
            url=job["url"],
            created_at=job["created_at"],
            started_at=job.get("started_at"),
            completed_at=job.get("completed_at"),
            progress=job.get("progress", 0),
            error=job.get("error")
        )
        for job in jobs
    ]


@app.get("/api/jobs/{job_id}/result", response_model=CrawlResultResponse)
async def get_job_result(job_id: str):
    """Get the result of a completed job"""

    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")

    job = jobs_db[job_id]

    if job["status"] not in [JobStatus.COMPLETED, JobStatus.FAILED]:
        raise HTTPException(status_code=400, detail="Job not yet completed")

    result = results_db.get(job_id, {})

    return CrawlResultResponse(
        job_id=job_id,
        status=job["status"],
        url=job["url"],
        html=result.get("html"),
        markdown=result.get("markdown"),
        extracted_data=result.get("extracted_data"),
        links=result.get("links"),
        media=result.get("media"),
        metadata=result.get("metadata"),
        screenshot=result.get("screenshot"),
        success=result.get("success", False),
        error=result.get("error")
    )


@app.delete("/api/jobs/{job_id}")
async def delete_job(job_id: str):
    """Delete a job and its results"""

    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")

    # Remove from databases
    del jobs_db[job_id]
    if job_id in results_db:
        del results_db[job_id]

    return {"message": "Job deleted successfully"}


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "crawler_initialized": crawler is not None,
        "total_jobs": len(jobs_db),
        "active_jobs": len([j for j in jobs_db.values() if j["status"] == JobStatus.RUNNING])
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
