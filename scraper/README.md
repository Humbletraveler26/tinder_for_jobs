# Job Scraper Service

A Python-based web scraper service that collects job listings from company career pages and stores them in PostgreSQL. Built with FastAPI and Playwright.

## Features

- Automated job scraping from multiple sources
- Duplicate detection (avoids re-inserting the same job)
- RESTful API for triggering scrapes
- Designed for Google Cloud Run deployment
- Scheduled execution via Cloud Scheduler (every 6 hours)

## Technology Stack

- **Python 3.11**
- **FastAPI** - Web framework
- **Playwright** - Browser automation
- **SQLAlchemy** - ORM for database operations
- **PostgreSQL** - Database
- **Docker** - Containerization

## Local Development

### Prerequisites

- Python 3.11+
- PostgreSQL database
- Docker (optional)

### Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
playwright install chromium
```

2. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your database credentials
```

3. Run the scraper directly:
```bash
python scrape.py
```

4. Or run the API server:
```bash
uvicorn main:app --reload --port 8080
```

5. Trigger scraping via API:
```bash
curl -X POST http://localhost:8080/scrape
```

## Docker Usage

### Build the image:
```bash
docker build -t job-scraper .
```

### Run the container:
```bash
docker run -e DATABASE_URL="postgresql://user:pass@host:5432/db" -p 8080:8080 job-scraper
```

## Cloud Run Deployment

### Prerequisites
- Google Cloud Project with billing enabled
- `gcloud` CLI installed and authenticated
- Cloud SQL PostgreSQL instance

### Deploy

1. Set environment variables:
```bash
export GCP_PROJECT_ID="your-project-id"
export GCP_REGION="us-central1"
export DATABASE_URL="postgresql://user:pass@/dbname?host=/cloudsql/project:region:instance"
```

2. Run deployment script:
```bash
chmod +x deploy.sh
./deploy.sh
```

The script will:
- Build and push Docker image to GCR
- Deploy service to Cloud Run
- Create Cloud Scheduler job (runs every 6 hours)
- Set up IAM permissions

### Manual Deployment Commands

```bash
# Build and push image
gcloud builds submit --tag gcr.io/$PROJECT_ID/job-scraper

# Deploy to Cloud Run
gcloud run deploy job-scraper \
  --image gcr.io/$PROJECT_ID/job-scraper \
  --platform managed \
  --region us-central1 \
  --no-allow-unauthenticated \
  --set-env-vars DATABASE_URL="$DATABASE_URL" \
  --memory 2Gi \
  --timeout 900

# Create Cloud Scheduler job
gcloud scheduler jobs create http job-scraper-trigger \
  --location=us-central1 \
  --schedule="0 */6 * * *" \
  --uri="https://YOUR-SERVICE-URL/scrape" \
  --http-method=POST \
  --oidc-service-account-email=SERVICE_ACCOUNT@PROJECT.iam.gserviceaccount.com \
  --oidc-token-audience="https://YOUR-SERVICE-URL"
```

## API Endpoints

### `GET /`
Health check and service info

### `GET /health`
Health check endpoint for Cloud Run

### `POST /scrape`
Trigger job scraping process

**Response:**
```json
{
  "status": "success",
  "jobs_saved": 45,
  "duplicates": 5,
  "message": "Successfully scraped and saved 45 jobs (5 duplicates skipped)"
}
```

## Database Schema

### jobs table
```sql
CREATE TABLE jobs (
    id SERIAL PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    description TEXT NOT NULL,
    company_name VARCHAR(255) NOT NULL,
    location VARCHAR(255),
    original_url VARCHAR(1000) UNIQUE NOT NULL,
    scraped_at TIMESTAMP NOT NULL DEFAULT NOW()
);
```

## Extending the Scraper

To add new job sources, extend the `JobScraper` class in `scrape.py`:

```python
async def scrape_company_careers(self, url: str):
    """Add your custom scraper logic here"""
    # Your scraping logic
    return jobs

async def scrape_sample_jobs(self):
    jobs = []
    google_jobs = await self.scrape_google_careers()
    jobs.extend(google_jobs)

    # Add your new scraper
    company_jobs = await self.scrape_company_careers("https://...")
    jobs.extend(company_jobs)

    return jobs
```

## Monitoring

View logs in Google Cloud:
```bash
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=job-scraper" --limit 50
```

Manually trigger scheduler:
```bash
gcloud scheduler jobs run job-scraper-trigger --location=us-central1
```

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `DATABASE_URL` | PostgreSQL connection string | Yes |
| `PORT` | Service port (default: 8080) | No |
| `GCP_PROJECT_ID` | Google Cloud Project ID | Yes (deployment) |
| `GCP_REGION` | GCP region | No (default: us-central1) |

## License

MIT
