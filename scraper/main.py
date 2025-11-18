from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import asyncio
from scrape import run_scraper
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Job Scraper Service", version="1.0.0")


class ScrapeResponse(BaseModel):
    """Response model for scrape endpoint"""
    status: str
    jobs_saved: int
    duplicates: int
    message: str


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "Job Scraper",
        "status": "running",
        "message": "Use POST /scrape to trigger job scraping"
    }


@app.get("/health")
async def health_check():
    """Health check for Cloud Run"""
    return {"status": "healthy"}


@app.post("/scrape", response_model=ScrapeResponse)
async def trigger_scrape():
    """
    Trigger job scraping process
    This endpoint is called by Cloud Scheduler
    """
    try:
        logger.info("Scrape endpoint triggered")

        # Run the scraper
        result = await run_scraper()

        return ScrapeResponse(
            status="success",
            jobs_saved=result["saved"],
            duplicates=result["duplicates"],
            message=f"Successfully scraped and saved {result['saved']} jobs ({result['duplicates']} duplicates skipped)"
        )

    except Exception as e:
        logger.error(f"Error during scraping: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Scraping failed: {str(e)}"
        )


@app.post("/scrape-sync")
def trigger_scrape_sync():
    """
    Synchronous version for Cloud Scheduler (if async causes issues)
    """
    try:
        logger.info("Sync scrape endpoint triggered")
        result = asyncio.run(run_scraper())

        return {
            "status": "success",
            "jobs_saved": result["saved"],
            "duplicates": result["duplicates"],
            "message": f"Successfully scraped and saved {result['saved']} jobs"
        }

    except Exception as e:
        logger.error(f"Error during scraping: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Scraping failed: {str(e)}"
        )
