# AI Microservice - CV Customization

Specialized microservice that uses Google Vertex AI (Gemini) to generate customized CVs based on job descriptions. This service is called by the main backend API.

## Features

- **Vertex AI Integration**: Uses Google's Gemini model for CV generation
- **Prompt Engineering**: Sophisticated prompts for ATS-optimized CVs
- **Keyword Integration**: Natural integration of job-specific keywords
- **No Fabrication**: Only reframes existing experiences
- **Markdown Output**: Clean, structured markdown for PDF conversion

## Technology Stack

- **Python 3.11**
- **FastAPI** - Web framework
- **Google Vertex AI** - LLM for CV generation
- **Gemini 1.5 Flash** - Fast, efficient model

## How It Works

1. **Receives Request**: Backend sends base CV text + job description
2. **Prompt Construction**: Combines system prompt + user data
3. **AI Generation**: Calls Vertex AI Gemini model
4. **Response**: Returns customized CV in markdown format

## Core Logic

### Prompt Structure

The service uses a two-part prompt:

1. **System Prompt** (`SYSTEM_PROMPT`):
   - Defines the AI's role as a professional resume writer
   - Sets rules for CV customization
   - Emphasizes ATS optimization
   - Prohibits fabrication of experiences

2. **Human Prompt** (dynamic):
   - Contains the job description
   - Contains the base CV
   - Specific task instructions

### Key Rules

1. Analyze job requirements first
2. Understand existing CV content
3. Rewrite to match job requirements
4. Integrate keywords naturally
5. Never fabricate experiences
6. Output in markdown format

## API Endpoints

### `POST /generate/custom-cv`

Generate customized CV

**Request:**
```json
{
  "base_cv_text": "User's base CV content...",
  "job_description_text": "Job description..."
}
```

**Response:**
```json
{
  "customized_cv_markdown": "# John Doe\n\n## Summary\n...",
  "tokens_used": 1234,
  "model_used": "gemini-1.5-flash"
}
```

### `GET /health`

Health check endpoint

### `GET /info`

Service information and configuration

## Project Structure

```
ai-service/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI application
│   ├── config.py         # Configuration
│   ├── schemas.py        # Pydantic models
│   ├── prompts.py        # Prompt templates
│   └── cv_generator.py   # Vertex AI integration
├── Dockerfile
├── requirements.txt
├── deploy.sh
└── README.md
```

## Local Development

### Prerequisites

- Python 3.11+
- Google Cloud account with Vertex AI enabled
- Service account with Vertex AI permissions

### Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up Google Cloud credentials:
```bash
# Option 1: Application Default Credentials
gcloud auth application-default login

# Option 2: Service Account Key
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account-key.json"
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your GCP project ID and region
```

4. Run the service:
```bash
uvicorn app.main:app --reload --port 8080
```

5. Test the API:
```bash
curl -X POST http://localhost:8080/generate/custom-cv \
  -H "Content-Type: application/json" \
  -d '{
    "base_cv_text": "Sample CV content...",
    "job_description_text": "Job requirements..."
  }'
```

## Docker Usage

### Build:
```bash
docker build -t ai-service .
```

### Run:
```bash
docker run -p 8080:8080 \
  -e GCP_PROJECT_ID="your-project-id" \
  -e GCP_REGION="us-central1" \
  -v ~/.config/gcloud:/root/.config/gcloud \
  ai-service
```

## Cloud Run Deployment

### Prerequisites

- Google Cloud Project with billing enabled
- Vertex AI API enabled
- Proper IAM permissions

### Enable Vertex AI

```bash
gcloud services enable aiplatform.googleapis.com
```

### Deploy

1. Set environment variables:
```bash
export GCP_PROJECT_ID="your-project-id"
export GCP_REGION="us-central1"
```

2. Run deployment script:
```bash
chmod +x deploy.sh
./deploy.sh
```

3. The script will output the service URL - use this as `AI_SERVICE_URL` in your backend configuration

### Manual Deployment

```bash
# Build and deploy
gcloud builds submit --tag gcr.io/$PROJECT_ID/tinder-jobs-ai-service

gcloud run deploy tinder-jobs-ai-service \
  --image gcr.io/$PROJECT_ID/tinder-jobs-ai-service \
  --platform managed \
  --region us-central1 \
  --no-allow-unauthenticated \
  --set-env-vars GCP_PROJECT_ID=$PROJECT_ID \
  --set-env-vars GCP_REGION=us-central1 \
  --memory 2Gi \
  --timeout 300
```

## Security

- **Private Service**: Not publicly accessible (no-allow-unauthenticated)
- **Service-to-Service Auth**: Backend uses service account to call this service
- **No Data Storage**: Service is stateless, doesn't store CVs

## Model Configuration

### Current Model: Gemini 1.5 Flash

- Fast response times
- Cost-effective
- Good balance of quality and speed

### Generation Parameters

- `temperature`: 0.7 (balanced creativity)
- `top_p`: 0.9
- `top_k`: 40
- `max_output_tokens`: 2048

### Alternative Models

Can be configured via `VERTEX_AI_MODEL` environment variable:
- `gemini-1.5-flash` (default) - Fast, efficient
- `gemini-1.5-pro` - Higher quality, slower
- `gemini-1.0-pro` - Stable, proven

## Prompt Customization

The service includes multiple prompt templates in `app/prompts.py`:

1. **SYSTEM_PROMPT** (default): Comprehensive, ATS-focused
2. **CONCISE_SYSTEM_PROMPT**: Shorter, more direct
3. **CREATIVE_SYSTEM_PROMPT**: Emphasizes storytelling

To use a different prompt, modify `cv_generator.py`.

## Performance

- **Average Response Time**: 3-8 seconds
- **Token Usage**: 500-1500 tokens per request
- **Max Concurrent Requests**: 5 (configurable via max-instances)

## Monitoring

### View Logs

```bash
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=tinder-jobs-ai-service" --limit 50
```

### Monitor Token Usage

Check Cloud Logging for token usage metrics:
```bash
gcloud logging read "jsonPayload.tokens_used>0" --limit 20
```

## Error Handling

The service handles:
- Empty inputs (400 Bad Request)
- Vertex AI failures (500 Internal Server Error)
- Timeout issues (Cloud Run timeout: 300s)

## Cost Estimation

Gemini 1.5 Flash pricing (as of 2024):
- Input: ~$0.00001875 per 1K characters
- Output: ~$0.000075 per 1K characters

Average cost per CV generation: ~$0.001-0.003

## Testing

### Test Request Example

```bash
curl -X POST http://localhost:8080/generate/custom-cv \
  -H "Content-Type: application/json" \
  -d '{
    "base_cv_text": "John Doe\n\nSoftware Engineer with 5 years experience in Python and web development. Skilled in FastAPI, PostgreSQL, and cloud technologies.",
    "job_description_text": "Looking for a Senior Backend Engineer with Python expertise. Must have experience with FastAPI, microservices, and Google Cloud Platform."
  }'
```

### Expected Response

```json
{
  "customized_cv_markdown": "# John Doe\n\n## Summary\nSenior Software Engineer...",
  "tokens_used": 850,
  "model_used": "gemini-1.5-flash"
}
```

## Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `GCP_PROJECT_ID` | Google Cloud project ID | Yes | - |
| `GCP_REGION` | GCP region for Vertex AI | No | us-central1 |
| `VERTEX_AI_MODEL` | Gemini model to use | No | gemini-1.5-flash |
| `ENVIRONMENT` | Environment (dev/prod) | No | development |

## Troubleshooting

### "Permission denied" errors

Ensure the Cloud Run service account has Vertex AI User role:
```bash
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:PROJECT_NUMBER-compute@developer.gserviceaccount.com" \
  --role="roles/aiplatform.user"
```

### Timeout issues

Increase Cloud Run timeout:
```bash
gcloud run services update tinder-jobs-ai-service --timeout 600
```

### High token usage

Reduce `max_output_tokens` in `cv_generator.py` generation config

## Future Enhancements

- [ ] Support for multiple output formats
- [ ] CV quality scoring
- [ ] A/B testing different prompts
- [ ] Caching for similar job descriptions
- [ ] Support for multiple languages
- [ ] Fine-tuned model for CV generation

## License

MIT
