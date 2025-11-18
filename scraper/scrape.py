import asyncio
from playwright.async_api import async_playwright
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from database import Job, SessionLocal, init_db
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class JobScraper:
    """Job scraper using Playwright"""

    def __init__(self):
        self.scraped_jobs = []

    async def scrape_google_careers(self, max_jobs: int = 50):
        """
        Scrape Google Careers page

        Args:
            max_jobs: Maximum number of jobs to scrape
        """
        logger.info("Starting Google Careers scraper...")

        async with async_playwright() as p:
            # Launch browser in headless mode
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()

            try:
                # Navigate to Google Careers
                url = "https://www.google.com/about/careers/applications/jobs/results/"
                logger.info(f"Navigating to {url}")
                await page.goto(url, wait_until="domcontentloaded", timeout=30000)

                # Wait for job listings to load
                await page.wait_for_selector('[role="listitem"]', timeout=10000)
                await asyncio.sleep(2)  # Additional wait for dynamic content

                # Get all job listings
                job_elements = await page.query_selector_all('[role="listitem"]')
                logger.info(f"Found {len(job_elements)} job listings")

                for idx, job_element in enumerate(job_elements[:max_jobs]):
                    try:
                        # Extract job title
                        title_element = await job_element.query_selector('h3')
                        title = await title_element.inner_text() if title_element else "Unknown Title"

                        # Extract location
                        location_element = await job_element.query_selector('[class*="location"]')
                        if not location_element:
                            location_element = await job_element.query_selector('span:has-text("Remote")')
                        location = await location_element.inner_text() if location_element else "Remote"

                        # Extract job link
                        link_element = await job_element.query_selector('a')
                        job_link = await link_element.get_attribute('href') if link_element else ""

                        if job_link and not job_link.startswith('http'):
                            job_link = f"https://www.google.com{job_link}"

                        # For description, we'll use a placeholder since Google requires clicking into each job
                        # In production, you'd want to click into each job and scrape the full description
                        description = f"Job listing from Google Careers. Title: {title}. Location: {location}."

                        job_data = {
                            "title": title,
                            "description": description,
                            "company_name": "Google",
                            "location": location,
                            "original_url": job_link or f"{url}#{idx}",
                            "scraped_at": datetime.utcnow()
                        }

                        self.scraped_jobs.append(job_data)
                        logger.info(f"Scraped job {idx + 1}: {title}")

                    except Exception as e:
                        logger.error(f"Error scraping job {idx + 1}: {str(e)}")
                        continue

            except Exception as e:
                logger.error(f"Error during scraping: {str(e)}")
            finally:
                await browser.close()

        logger.info(f"Scraping completed. Total jobs scraped: {len(self.scraped_jobs)}")
        return self.scraped_jobs

    async def scrape_sample_jobs(self):
        """
        Scrape sample jobs from multiple sources
        This is a template method that can be extended to scrape multiple job sites
        """
        jobs = []

        # Scrape Google Careers
        google_jobs = await self.scrape_google_careers(max_jobs=20)
        jobs.extend(google_jobs)

        # Add more scrapers here for other job sites
        # Example:
        # linkedin_jobs = await self.scrape_linkedin()
        # jobs.extend(linkedin_jobs)

        return jobs

    def save_jobs_to_db(self, jobs: list):
        """
        Save scraped jobs to database

        Args:
            jobs: List of job dictionaries
        """
        db = SessionLocal()
        saved_count = 0
        duplicate_count = 0

        try:
            for job_data in jobs:
                try:
                    # Create Job instance
                    job = Job(**job_data)
                    db.add(job)
                    db.commit()
                    saved_count += 1
                    logger.info(f"Saved job: {job_data['title']}")
                except IntegrityError:
                    # Job already exists (duplicate URL)
                    db.rollback()
                    duplicate_count += 1
                    logger.info(f"Duplicate job skipped: {job_data['title']}")
                except Exception as e:
                    db.rollback()
                    logger.error(f"Error saving job {job_data['title']}: {str(e)}")

        finally:
            db.close()

        logger.info(f"Database save completed. Saved: {saved_count}, Duplicates: {duplicate_count}")
        return {"saved": saved_count, "duplicates": duplicate_count}


async def run_scraper():
    """Main function to run the scraper"""
    logger.info("Initializing database...")
    init_db()

    logger.info("Starting job scraper...")
    scraper = JobScraper()

    # Scrape jobs
    jobs = await scraper.scrape_sample_jobs()

    # Save to database
    if jobs:
        result = scraper.save_jobs_to_db(jobs)
        logger.info(f"Scraping complete! Results: {result}")
        return result
    else:
        logger.warning("No jobs were scraped")
        return {"saved": 0, "duplicates": 0}


if __name__ == "__main__":
    # Run the scraper directly
    asyncio.run(run_scraper())
