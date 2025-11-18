# AI Microservice - CV Customization

Specialized microservice that uses OpenAI GPT-5.1 to generate customized CVs based on job descriptions. This service is called by the main backend API.

## Features

- **OpenAI GPT-5.1 Integration**: Uses the latest GPT-5.1 model for CV generation
- **Configurable Reasoning**: Control reasoning effort (none, low, medium, high)
- **Verbosity Control**: Adjust output length (low, medium, high)
- **Prompt Engineering**: Sophisticated prompts for ATS-optimized CVs
- **Keyword Integration**: Natural integration of job-specific keywords
- **No Fabrication**: Only reframes existing experiences
- **Markdown Output**: Clean, structured markdown for PDF conversion

## Technology Stack

- **Python 3.11**
- **FastAPI** - Web framework
- **OpenAI GPT-5.1** - Latest reasoning model
- **Low-latency mode** - Default reasoning effort set to "none"

## How It Works

1. **Receives Request**: Backend sends base CV text + job description
2. **Prompt Construction**: Combines system prompt + user data
3. **AI Generation**: Calls OpenAI GPT-5.1 with configurable parameters
4. **Response**: Returns customized CV in markdown format

## GPT-5.1 Features

### Reasoning Effort
The `reasoning.effort` parameter controls how much the model "thinks" before responding:
- **none** (default): Fastest response, minimal reasoning overhead
- **low**: Quick reasoning for simple tasks
- **medium**: Balanced reasoning
- **high**: Maximum reasoning for complex tasks

### Verbosity Control
The `text.verbosity` parameter controls output length:
- **low**: Concise responses
- **medium** (default): Balanced output
- **high**: Detailed, thorough responses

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
  "model_used": "gpt-5.1"
}
```

### `GET /health`

Health check endpoint

### `GET /info`

Service information and configuration

**Response:**
```json
{
  "service": "AI CV Generator",
  "version": "1.0.0",
  "model": "gpt-5.1",
  "reasoning_effort": "none",
  "verbosity": "medium",
  "environment": "production"
}
```

## Project Structure

```
ai-service/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI application
│   ├── config.py         # Configuration
│   ├── schemas.py        # Pydantic models
│   ├── prompts.py        # Prompt templates
│   └── cv_generator.py   # OpenAI GPT-5.1 integration
├── Dockerfile
├── requirements.txt
├── deploy.sh
└── README.md
```

## Local Development

### Prerequisites

- Python 3.11+
- OpenAI API key

### Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up OpenAI API key:
```bash
export OPENAI_API_KEY="your-openai-api-key-here"
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your OpenAI API key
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
  -e OPENAI_API_KEY="your-api-key" \
  -e OPENAI_MODEL="gpt-5.1" \
  -e REASONING_EFFORT="none" \
  -e VERBOSITY="medium" \
  ai-service
```

## Cloud Run Deployment

### Prerequisites

- Google Cloud Project with billing enabled
- OpenAI API key

### Deploy

1. Set environment variables:
```bash
export GCP_PROJECT_ID="your-project-id"
export GCP_REGION="us-central1"
export OPENAI_API_KEY="your-openai-api-key"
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
  --set-env-vars OPENAI_API_KEY=$OPENAI_API_KEY \
  --set-env-vars OPENAI_MODEL=gpt-5.1 \
  --set-env-vars REASONING_EFFORT=none \
  --set-env-vars VERBOSITY=medium \
  --memory 2Gi \
  --timeout 300
```

## Security

- **Private Service**: Not publicly accessible (no-allow-unauthenticated)
- **Service-to-Service Auth**: Backend uses service account to call this service
- **No Data Storage**: Service is stateless, doesn't store CVs
- **API Key**: OpenAI API key stored as environment variable

## Model Configuration

### Current Model: GPT-5.1

- Latest OpenAI reasoning model
- Fast response times with `reasoning.effort: none`
- Configurable reasoning and verbosity
- Superior quality compared to GPT-4

### Generation Parameters

- `reasoning.effort`: none (default) - Fast, low-latency
- `text.verbosity`: medium (default) - Balanced output length
- Can be adjusted via environment variables

### Alternative Settings

**For faster responses:**
```bash
REASONING_EFFORT=none
VERBOSITY=low
```

**For better quality:**
```bash
REASONING_EFFORT=medium
VERBOSITY=high
```

## Prompt Customization

The service includes multiple prompt templates in `app/prompts.py`:

1. **SYSTEM_PROMPT** (default): Comprehensive, ATS-focused
2. **CONCISE_SYSTEM_PROMPT**: Shorter, more direct
3. **CREATIVE_SYSTEM_PROMPT**: Emphasizes storytelling

To use a different prompt, modify `cv_generator.py`.

## Performance

- **Average Response Time**: 1-3 seconds (with reasoning: none)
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
- OpenAI API failures (500 Internal Server Error)
- Timeout issues (Cloud Run timeout: 300s)
- Rate limiting (429 Too Many Requests)

## Cost Estimation

GPT-5.1 pricing (check OpenAI pricing page for current rates):
- Generally more expensive than GPT-4 but produces higher quality
- Cost depends on reasoning effort and verbosity settings

Average cost per CV generation: ~$0.002-0.008 (varies with settings)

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
  "model_used": "gpt-5.1"
}
```

## Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `OPENAI_API_KEY` | OpenAI API key | Yes | - |
| `OPENAI_MODEL` | Model to use | No | gpt-5.1 |
| `REASONING_EFFORT` | Reasoning level | No | none |
| `VERBOSITY` | Output verbosity | No | medium |
| `ENVIRONMENT` | Environment (dev/prod) | No | development |

## Troubleshooting

### "Invalid API key" errors

Ensure the OpenAI API key is correctly set:
```bash
echo $OPENAI_API_KEY
```

### Timeout issues

Increase Cloud Run timeout or reduce reasoning effort:
```bash
gcloud run services update tinder-jobs-ai-service --timeout 600
# or
REASONING_EFFORT=none
```

### High costs

Reduce verbosity and reasoning effort:
```bash
REASONING_EFFORT=none
VERBOSITY=low
```

## Migration from Vertex AI

This service was previously using Google Vertex AI (Gemini). Key changes:

1. **API Provider**: Google Vertex AI → OpenAI
2. **Model**: Gemini 1.5 Flash → GPT-5.1
3. **Configuration**: New reasoning and verbosity controls
4. **Authentication**: GCP service account → OpenAI API key

## Future Enhancements

- [ ] Support for GPT-5-mini and GPT-5-nano for cost optimization
- [ ] A/B testing different reasoning levels
- [ ] Caching for similar job descriptions
- [ ] Support for multiple output formats
- [ ] CV quality scoring

## License

MIT
