# Tinder for Jobs - Backend API

FastAPI-based backend API for the Tinder for Jobs application. Handles user authentication, job management, CV uploads, and orchestrates CV customization with the AI microservice.

## Features

- **User Authentication**: JWT-based authentication with OAuth2
- **Job Feed**: Tinder-like job swiping functionality
- **CV Management**: Upload base CVs, generate customized CVs
- **AI Integration**: Calls AI microservice for CV customization
- **Cloud Storage**: Google Cloud Storage for CV files
- **Database**: PostgreSQL with SQLAlchemy ORM

## Technology Stack

- **Python 3.11**
- **FastAPI** - Modern web framework
- **SQLAlchemy** - ORM for database operations
- **PostgreSQL** - Relational database
- **Google Cloud Storage** - File storage
- **JWT** - Authentication tokens
- **Pydantic** - Data validation

## Project Structure

```
backend/
├── app/
│   ├── api/              # API endpoints
│   │   ├── auth.py       # Authentication endpoints
│   │   ├── users.py      # User endpoints
│   │   ├── jobs.py       # Job endpoints
│   │   └── cv.py         # CV management endpoints
│   ├── core/             # Core functionality
│   │   ├── config.py     # Configuration
│   │   └── security.py   # Security utilities
│   ├── crud/             # Database operations
│   │   ├── user.py
│   │   ├── job.py
│   │   ├── swipe.py
│   │   └── generated_cv.py
│   ├── models/           # Database models
│   │   ├── user.py
│   │   ├── job.py
│   │   ├── swipe.py
│   │   └── generated_cv.py
│   ├── schemas/          # Pydantic schemas
│   │   ├── user.py
│   │   ├── job.py
│   │   ├── swipe.py
│   │   ├── token.py
│   │   └── cv.py
│   ├── services/         # External services
│   │   ├── gcs.py        # Google Cloud Storage
│   │   ├── ai_service.py # AI microservice client
│   │   └── pdf_generator.py
│   ├── database.py       # Database configuration
│   └── main.py           # FastAPI application
├── Dockerfile
├── requirements.txt
├── deploy.sh
└── README.md
```

## Database Schema

### users
- `id`: Primary key
- `email`: Unique email
- `hashed_password`: Bcrypt hashed password
- `created_at`: Timestamp
- `base_cv_gcs_path`: Path to base CV in GCS

### jobs
- `id`: Primary key
- `title`: Job title
- `description`: Job description
- `company_name`: Company name
- `location`: Job location
- `original_url`: URL to original listing
- `scraped_at`: Timestamp

### user_swipes
- `id`: Primary key
- `user_id`: Foreign key to users
- `job_id`: Foreign key to jobs
- `did_like`: Boolean (true = swipe right)
- `swiped_at`: Timestamp
- Unique constraint on (user_id, job_id)

### generated_cvs
- `id`: Primary key
- `user_id`: Foreign key to users
- `job_id`: Foreign key to jobs
- `gcs_path_to_pdf`: Path to generated CV in GCS
- `created_at`: Timestamp

## API Endpoints

### Authentication

#### `POST /auth/register`
Register a new user
```json
{
  "email": "user@example.com",
  "password": "securepassword"
}
```

#### `POST /auth/token`
Login and get access token (OAuth2 compatible)
```
Form Data:
- username: email
- password: password
```

#### `GET /auth/me`
Get current user information (requires authentication)

### Users

#### `GET /users/me`
Get current user profile

### Jobs

#### `GET /jobs/feed?limit=10&skip=0`
Get job feed (jobs user hasn't swiped on)

Response:
```json
{
  "jobs": [...],
  "total": 10,
  "has_more": true
}
```

#### `POST /jobs/swipe`
Record a swipe action
```json
{
  "job_id": 123,
  "did_like": true
}
```

#### `GET /jobs/liked`
Get all jobs user liked

#### `GET /jobs/{job_id}`
Get specific job details

### CV Management

#### `POST /cv/upload-base`
Upload base CV (PDF or DOCX)
```
Multipart form data with file
```

#### `POST /cv/customize/{job_id}`
**KEY ENDPOINT** - Generate customized CV for a job

This endpoint:
1. Retrieves user's base CV from GCS
2. Gets job description
3. Calls AI microservice to generate customized CV
4. Converts markdown to PDF
5. Uploads to GCS
6. Returns generated CV information

#### `GET /cv/generated`
Get all generated CVs for current user

#### `GET /cv/generated/{cv_id}`
Get specific generated CV details

#### `GET /cv/download/{cv_id}`
Get signed download URL for generated CV

## Local Development

### Prerequisites
- Python 3.11+
- PostgreSQL database
- Google Cloud credentials (for GCS)

### Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment:
```bash
cp .env.example .env
# Edit .env with your configuration
```

Required environment variables:
- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: JWT secret key (generate with `openssl rand -hex 32`)
- `GCS_BUCKET_NAME`: GCS bucket for CVs
- `GCP_PROJECT_ID`: Google Cloud project ID
- `AI_SERVICE_URL`: URL to AI microservice

3. Initialize database:
```bash
# The database tables will be created automatically on startup
python -c "from app.database import init_db; init_db()"
```

4. Run the server:
```bash
uvicorn app.main:app --reload --port 8000
```

5. Access API documentation:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Docker Usage

### Build:
```bash
docker build -t tinder-jobs-backend .
```

### Run:
```bash
docker run -p 8080:8080 \
  -e DATABASE_URL="postgresql://..." \
  -e SECRET_KEY="your-secret-key" \
  -e GCS_BUCKET_NAME="your-bucket" \
  -e GCP_PROJECT_ID="your-project" \
  -e AI_SERVICE_URL="https://..." \
  tinder-jobs-backend
```

## Cloud Run Deployment

### Prerequisites
- Google Cloud Project with billing enabled
- Cloud SQL PostgreSQL instance
- GCS bucket for CVs
- AI microservice deployed

### Deploy

1. Set environment variables:
```bash
export GCP_PROJECT_ID="your-project-id"
export DATABASE_URL="postgresql://user:pass@/dbname?host=/cloudsql/..."
export SECRET_KEY="$(openssl rand -hex 32)"
export GCS_BUCKET_NAME="tinder-jobs-cvs"
export AI_SERVICE_URL="https://your-ai-service.run.app"
```

2. Run deployment script:
```bash
chmod +x deploy.sh
./deploy.sh
```

## Security

- Passwords are hashed using bcrypt
- JWT tokens for authentication
- CORS configured (update origins for production)
- Environment variables for sensitive data
- Signed URLs for file downloads

## Authentication Flow

1. User registers with email/password
2. Password is hashed and stored
3. User logs in with email/password
4. Server validates credentials and returns JWT token
5. Client includes token in Authorization header for protected endpoints
6. Server validates token and extracts user information

Example:
```bash
# Register
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'

# Login
curl -X POST http://localhost:8000/auth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=password123"

# Use token
curl http://localhost:8000/users/me \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `DATABASE_URL` | PostgreSQL connection string | Yes |
| `SECRET_KEY` | JWT secret key | Yes |
| `GCS_BUCKET_NAME` | GCS bucket name | Yes |
| `GCP_PROJECT_ID` | Google Cloud project ID | Yes |
| `AI_SERVICE_URL` | AI microservice URL | Yes |
| `ALGORITHM` | JWT algorithm (default: HS256) | No |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiration (default: 30) | No |
| `ENVIRONMENT` | Environment (development/production) | No |

## Monitoring

View logs:
```bash
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=tinder-jobs-backend" --limit 50
```

## Testing

Example test requests with curl:
```bash
# Health check
curl http://localhost:8000/health

# Get job feed (requires authentication)
curl http://localhost:8000/jobs/feed \
  -H "Authorization: Bearer YOUR_TOKEN"

# Upload base CV
curl -X POST http://localhost:8000/cv/upload-base \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@/path/to/cv.pdf"

# Generate customized CV
curl -X POST http://localhost:8000/cv/customize/123 \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## License

MIT
