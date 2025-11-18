# Tinder for Jobs - MVP

A mobile-first job discovery platform targeting Generation Z in Turkey. Combines Tinder-like swiping for job listings with AI-powered CV customization to help users pass ATS filters and increase their chances of getting hired.

## Overview

**Tinder for Jobs** revolutionizes job hunting by:
1. Making job discovery fun and engaging through swipe-based interactions
2. Using AI to automatically customize CVs for each job application
3. Optimizing CVs for Applicant Tracking Systems (ATS)

## Core Features

### 1. Job Discovery
- Tinder-like swiping interface (swipe right to like, left to pass)
- Personalized job feed
- No duplicate job presentations
- Track liked jobs

### 2. AI-Powered CV Customization
- Upload a "base CV" once
- When you like a job, AI generates a customized CV
- CV is optimized with keywords from the job description
- Increases chances of passing ATS filters
- Download customized CVs anytime

## Architecture

The application consists of 4 main microservices:

```
┌─────────────────┐
│  Flutter App    │ (iOS & Android)
│  (Frontend)     │
└────────┬────────┘
         │ HTTPS
         ▼
┌─────────────────┐
│   Backend API   │ (FastAPI)
│  Cloud Run      │ ◄──── Handles auth, jobs, CVs
└────┬────────┬───┘
     │        │
     │        └──────────┐
     │                   │
     ▼                   ▼
┌────────────┐    ┌─────────────┐
│ PostgreSQL │    │ AI Service  │ (FastAPI + Vertex AI)
│ Cloud SQL  │    │ Cloud Run   │ ◄──── Generates custom CVs
└────────────┘    └─────────────┘
     ▲
     │
┌────┴────────┐
│  Scraper    │ (Python + Playwright)
│  Cloud Run  │ ◄──── Scrapes job listings
│+ Scheduler  │      (runs every 6 hours)
└─────────────┘
```

## Tech Stack

### Backend Services
- **Language**: Python 3.11
- **Framework**: FastAPI
- **Database**: PostgreSQL (Cloud SQL)
- **File Storage**: Google Cloud Storage
- **AI**: Google Vertex AI (Gemini)
- **Scraping**: Playwright
- **Deployment**: Google Cloud Run

### Frontend
- **Framework**: Flutter 3.0+
- **State Management**: Riverpod
- **HTTP Client**: Dio
- **Storage**: flutter_secure_storage

### Infrastructure
- **Cloud Provider**: Google Cloud Platform
- **Container Registry**: Google Container Registry
- **Scheduling**: Cloud Scheduler
- **CI/CD**: Cloud Build

## Project Structure

```
tinder_for_jobs/
├── scraper/              # Job scraping service
│   ├── scrape.py         # Scraper logic
│   ├── main.py           # FastAPI app
│   ├── database.py       # Database models
│   ├── Dockerfile
│   ├── deploy.sh
│   └── README.md
│
├── backend/              # Main backend API
│   ├── app/
│   │   ├── api/          # API endpoints
│   │   ├── core/         # Config & security
│   │   ├── crud/         # Database operations
│   │   ├── models/       # SQLAlchemy models
│   │   ├── schemas/      # Pydantic schemas
│   │   ├── services/     # External services (GCS, AI)
│   │   ├── database.py
│   │   └── main.py
│   ├── Dockerfile
│   ├── deploy.sh
│   └── README.md
│
├── ai-service/           # AI microservice
│   ├── app/
│   │   ├── main.py       # FastAPI app
│   │   ├── config.py
│   │   ├── prompts.py    # AI prompts
│   │   ├── cv_generator.py # Vertex AI integration
│   │   └── schemas.py
│   ├── Dockerfile
│   ├── deploy.sh
│   └── README.md
│
├── frontend/             # Flutter mobile app
│   ├── lib/
│   │   ├── core/         # Constants
│   │   ├── features/     # UI screens
│   │   ├── models/       # Data models
│   │   ├── providers/    # Riverpod providers
│   │   ├── services/     # API & storage
│   │   ├── widgets/      # Reusable widgets
│   │   └── main.dart
│   ├── pubspec.yaml
│   └── README.md
│
├── docs/                 # Additional documentation
│   ├── DEPLOYMENT.md     # Deployment guide
│   └── ARCHITECTURE.md   # Architecture details
│
└── README.md             # This file
```

## Quick Start

### Prerequisites

1. **Google Cloud Platform**
   - Active GCP project with billing enabled
   - APIs enabled: Cloud Run, Cloud Build, Cloud SQL, Cloud Storage, Vertex AI
   - Service account with appropriate permissions

2. **Local Development**
   - Python 3.11+
   - Flutter 3.0+
   - Docker
   - gcloud CLI

### Setup Instructions

#### 1. Clone the Repository

```bash
git clone https://github.com/your-org/tinder_for_jobs.git
cd tinder_for_jobs
```

#### 2. Set Up PostgreSQL Database

```bash
# Create Cloud SQL instance
gcloud sql instances create tinder-jobs-db \
  --database-version=POSTGRES_14 \
  --tier=db-f1-micro \
  --region=us-central1

# Create database
gcloud sql databases create tinder_jobs --instance=tinder-jobs-db

# Create user
gcloud sql users create appuser \
  --instance=tinder-jobs-db \
  --password=SECURE_PASSWORD
```

#### 3. Create GCS Bucket for CVs

```bash
gsutil mb -p YOUR_PROJECT_ID -l us-central1 gs://tinder-jobs-cvs
```

#### 4. Deploy Services

**Deploy in this order:**

```bash
# 1. Deploy AI Service first
cd ai-service
export GCP_PROJECT_ID="your-project-id"
./deploy.sh
# Note the service URL - you'll need it for backend

# 2. Deploy Backend API
cd ../backend
export GCP_PROJECT_ID="your-project-id"
export DATABASE_URL="postgresql://appuser:password@/tinder_jobs?host=/cloudsql/PROJECT:REGION:INSTANCE"
export SECRET_KEY="$(openssl rand -hex 32)"
export GCS_BUCKET_NAME="tinder-jobs-cvs"
export AI_SERVICE_URL="https://ai-service-url-from-step-1"
./deploy.sh
# Note the service URL for Flutter app

# 3. Deploy Scraper
cd ../scraper
export GCP_PROJECT_ID="your-project-id"
export DATABASE_URL="postgresql://appuser:password@/tinder_jobs?host=/cloudsql/PROJECT:REGION:INSTANCE"
./deploy.sh
```

#### 5. Set Up Flutter App

```bash
cd frontend

# Install dependencies
flutter pub get

# Update API endpoint in lib/core/constants.dart
# Replace with your backend URL

# Run on device/emulator
flutter run
```

## API Documentation

Once deployed, visit your backend API URL:
- Swagger UI: `https://your-backend-url/docs`
- ReDoc: `https://your-backend-url/redoc`

## Key Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/token` - Login and get JWT

### Jobs
- `GET /jobs/feed` - Get job feed
- `POST /jobs/swipe` - Record swipe
- `GET /jobs/liked` - Get liked jobs

### CV Management
- `POST /cv/upload-base` - Upload base CV
- `POST /cv/customize/{job_id}` - Generate custom CV
- `GET /cv/generated` - List generated CVs

## How It Works

### User Flow

1. **Registration/Login**
   - User creates account with email/password
   - Receives JWT token for authentication

2. **Upload Base CV**
   - User uploads their general CV (PDF/DOCX)
   - Stored securely in Google Cloud Storage

3. **Browse Jobs**
   - Jobs are scraped from company websites every 6 hours
   - User sees jobs they haven't swiped on yet
   - Swipe right to like, left to pass

4. **AI CV Customization** (The Magic!)
   - When user likes a job, they can request a customized CV
   - Backend fetches base CV and job description
   - Calls AI microservice with both inputs
   - AI (Gemini) analyzes job requirements
   - Generates optimized CV with relevant keywords
   - CV converted to PDF and stored in GCS
   - User can download customized CV

5. **Apply for Jobs**
   - User downloads their customized CV
   - Uses it to apply for the job
   - Higher chances of passing ATS filters!

### AI CV Generation Details

The AI prompt instructs the model to:
- Analyze job description for key skills/technologies
- Review user's base CV
- Rewrite summary and experience sections
- Integrate job-specific keywords naturally
- **Never fabricate** experiences or skills
- Output professional markdown format

## Database Schema

### users
- id, email, hashed_password, created_at
- base_cv_gcs_path (path to user's base CV)

### jobs
- id, title, description, company_name, location
- original_url, scraped_at

### user_swipes
- id, user_id, job_id, did_like, swiped_at
- Unique constraint on (user_id, job_id)

### generated_cvs
- id, user_id, job_id, gcs_path_to_pdf, created_at

## Security

- **Authentication**: JWT-based with OAuth2
- **Passwords**: Bcrypt hashing
- **Storage**: Secure token storage on mobile
- **API**: Private AI service (no public access)
- **Files**: Signed URLs with expiration
- **CORS**: Configured for frontend origin

## Cost Estimation (Monthly)

For ~1000 active users:

| Service | Cost |
|---------|------|
| Cloud Run (3 services) | ~$20-50 |
| Cloud SQL (f1-micro) | ~$10 |
| Cloud Storage | ~$5 |
| Vertex AI (Gemini Flash) | ~$10-30 |
| Cloud Scheduler | ~$0.10 |
| **Total** | **~$45-95/month** |

(Costs vary with usage. Monitor in GCP Console)

## Monitoring

### View Logs

```bash
# Backend logs
gcloud logging read "resource.labels.service_name=tinder-jobs-backend" --limit 50

# AI service logs
gcloud logging read "resource.labels.service_name=tinder-jobs-ai-service" --limit 50

# Scraper logs
gcloud logging read "resource.labels.service_name=job-scraper" --limit 50
```

### Metrics

Check Cloud Run metrics in GCP Console:
- Request count
- Latency
- Error rate
- Instance count

## Scaling

Current configuration:
- Backend: 0-10 instances
- AI Service: 0-5 instances
- Scraper: 0-3 instances

To handle more load, adjust in deploy scripts:
```bash
--max-instances 20 \
--min-instances 1  # Keep warm instance
```

## Troubleshooting

### Common Issues

**1. Database connection errors**
- Check Cloud SQL instance is running
- Verify connection string format
- Ensure Cloud SQL Proxy is enabled for local dev

**2. CV generation fails**
- Check AI service logs
- Verify Vertex AI API is enabled
- Check service account permissions

**3. Scraper not finding jobs**
- Website structure may have changed
- Update selectors in scrape.py
- Check if website blocks automation

**4. Flutter app can't connect**
- Verify API URL in constants.dart
- For emulator, use 10.0.2.2:8000 (Android)
- Check CORS configuration in backend

## Development

### Local Development Setup

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**AI Service:**
```bash
cd ai-service
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export GOOGLE_APPLICATION_CREDENTIALS="path/to/service-account.json"
uvicorn app.main:app --reload --port 8081
```

**Frontend:**
```bash
cd frontend
flutter run
```

## Testing

### Backend Tests
```bash
cd backend
pytest tests/
```

### Flutter Tests
```bash
cd frontend
flutter test
```

## Roadmap

### Phase 1 (MVP) ✅
- [x] User authentication
- [x] Job scraping
- [x] Swipe interface
- [x] AI CV generation
- [x] Basic CV management

### Phase 2 (Enhancements)
- [ ] User profiles with preferences
- [ ] Job search and filters
- [ ] Application tracking
- [ ] Multiple CV versions
- [ ] Email notifications
- [ ] Analytics dashboard

### Phase 3 (Advanced)
- [ ] Company profiles
- [ ] Direct job applications
- [ ] Interview scheduling
- [ ] Skill assessments
- [ ] Referral system
- [ ] Premium features

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## License

MIT License - See LICENSE file for details

## Support

- Documentation: See individual service READMEs
- Issues: GitHub Issues
- Email: support@tinderjobs.example.com

## Acknowledgments

- Google Cloud Platform for infrastructure
- Google Vertex AI for AI capabilities
- Flutter team for the excellent mobile framework
- FastAPI for the modern Python web framework

---

Built with ❤️ for Gen Z job seekers in Turkey
