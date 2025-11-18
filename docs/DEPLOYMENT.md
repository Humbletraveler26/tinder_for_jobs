# Deployment Guide

Complete step-by-step guide to deploy Tinder for Jobs to Google Cloud Platform.

## Prerequisites

### Required Tools
- gcloud CLI installed and authenticated
- Docker installed (optional, Cloud Build will build)
- Active GCP project with billing enabled

### Enable Required APIs

```bash
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable sqladmin.googleapis.com
gcloud services enable storage.googleapis.com
gcloud services enable aiplatform.googleapis.com
gcloud services enable cloudscheduler.googleapis.com
```

## Step 1: Set Up Environment Variables

```bash
export GCP_PROJECT_ID="your-project-id"
export GCP_REGION="us-central1"
export DB_PASSWORD="$(openssl rand -hex 16)"
export JWT_SECRET="$(openssl rand -hex 32)"
```

## Step 2: Create PostgreSQL Database

### Create Cloud SQL Instance

```bash
gcloud sql instances create tinder-jobs-db \
  --database-version=POSTGRES_14 \
  --tier=db-f1-micro \
  --region=$GCP_REGION \
  --storage-type=SSD \
  --storage-size=10GB \
  --network=default
```

### Create Database and User

```bash
# Create database
gcloud sql databases create tinder_jobs --instance=tinder-jobs-db

# Create user
gcloud sql users create appuser \
  --instance=tinder-jobs-db \
  --password=$DB_PASSWORD
```

### Get Connection String

```bash
gcloud sql instances describe tinder-jobs-db --format='value(connectionName)'
# Output format: project:region:instance
```

Create connection string:
```bash
export DATABASE_URL="postgresql://appuser:${DB_PASSWORD}@/tinder_jobs?host=/cloudsql/YOUR_CONNECTION_NAME"
```

## Step 3: Create GCS Bucket

```bash
export BUCKET_NAME="tinder-jobs-cvs-${GCP_PROJECT_ID}"

gsutil mb -p $GCP_PROJECT_ID -l $GCP_REGION gs://$BUCKET_NAME

# Set CORS for bucket (if needed for direct uploads)
echo '[{"origin": ["*"],"method": ["GET", "POST"],"responseHeader": ["Content-Type"],"maxAgeSeconds": 3600}]' > cors.json
gsutil cors set cors.json gs://$BUCKET_NAME
```

## Step 4: Deploy AI Service

The AI service must be deployed first since the backend depends on it.

```bash
cd ai-service

# Build and deploy
gcloud builds submit --tag gcr.io/$GCP_PROJECT_ID/tinder-jobs-ai-service

gcloud run deploy tinder-jobs-ai-service \
  --image gcr.io/$GCP_PROJECT_ID/tinder-jobs-ai-service \
  --platform managed \
  --region $GCP_REGION \
  --no-allow-unauthenticated \
  --set-env-vars GCP_PROJECT_ID=$GCP_PROJECT_ID \
  --set-env-vars GCP_REGION=$GCP_REGION \
  --set-env-vars VERTEX_AI_MODEL="gemini-1.5-flash" \
  --memory 2Gi \
  --cpu 2 \
  --timeout 300 \
  --max-instances 5
```

Get the service URL:
```bash
export AI_SERVICE_URL=$(gcloud run services describe tinder-jobs-ai-service \
  --platform managed \
  --region $GCP_REGION \
  --format 'value(status.url)')

echo "AI Service URL: $AI_SERVICE_URL"
```

## Step 5: Deploy Backend API

```bash
cd ../backend

# Build and deploy
gcloud builds submit --tag gcr.io/$GCP_PROJECT_ID/tinder-jobs-backend

gcloud run deploy tinder-jobs-backend \
  --image gcr.io/$GCP_PROJECT_ID/tinder-jobs-backend \
  --platform managed \
  --region $GCP_REGION \
  --allow-unauthenticated \
  --set-env-vars DATABASE_URL="$DATABASE_URL" \
  --set-env-vars SECRET_KEY="$JWT_SECRET" \
  --set-env-vars GCS_BUCKET_NAME="$BUCKET_NAME" \
  --set-env-vars GCP_PROJECT_ID="$GCP_PROJECT_ID" \
  --set-env-vars AI_SERVICE_URL="$AI_SERVICE_URL" \
  --set-env-vars ENVIRONMENT="production" \
  --set-cloudsql-instances=$CONNECTION_NAME \
  --memory 2Gi \
  --cpu 2 \
  --timeout 300 \
  --max-instances 10
```

Get the service URL:
```bash
export BACKEND_URL=$(gcloud run services describe tinder-jobs-backend \
  --platform managed \
  --region $GCP_REGION \
  --format 'value(status.url)')

echo "Backend URL: $BACKEND_URL"
```

## Step 6: Grant AI Service Access to Backend

```bash
# Get the backend service account
BACKEND_SA=$(gcloud run services describe tinder-jobs-backend \
  --platform managed \
  --region $GCP_REGION \
  --format 'value(spec.template.spec.serviceAccountName)')

# Grant invoker role on AI service
gcloud run services add-iam-policy-binding tinder-jobs-ai-service \
  --region=$GCP_REGION \
  --member="serviceAccount:${BACKEND_SA}" \
  --role="roles/run.invoker"
```

## Step 7: Deploy Job Scraper

```bash
cd ../scraper

# Build and deploy
gcloud builds submit --tag gcr.io/$GCP_PROJECT_ID/job-scraper

gcloud run deploy job-scraper \
  --image gcr.io/$GCP_PROJECT_ID/job-scraper \
  --platform managed \
  --region $GCP_REGION \
  --no-allow-unauthenticated \
  --set-env-vars DATABASE_URL="$DATABASE_URL" \
  --set-cloudsql-instances=$CONNECTION_NAME \
  --memory 2Gi \
  --cpu 2 \
  --timeout 900 \
  --max-instances 3
```

## Step 8: Set Up Cloud Scheduler

```bash
# Get scraper service URL
SCRAPER_URL=$(gcloud run services describe job-scraper \
  --platform managed \
  --region $GCP_REGION \
  --format 'value(status.url)')

# Create service account for scheduler
gcloud iam service-accounts create cloud-scheduler-scraper \
  --display-name "Cloud Scheduler for Job Scraper"

SCHEDULER_SA="cloud-scheduler-scraper@${GCP_PROJECT_ID}.iam.gserviceaccount.com"

# Grant invoker permission
gcloud run services add-iam-policy-binding job-scraper \
  --region=$GCP_REGION \
  --member="serviceAccount:${SCHEDULER_SA}" \
  --role="roles/run.invoker"

# Create scheduler job (runs every 6 hours)
gcloud scheduler jobs create http job-scraper-trigger \
  --location=$GCP_REGION \
  --schedule="0 */6 * * *" \
  --uri="${SCRAPER_URL}/scrape" \
  --http-method=POST \
  --oidc-service-account-email=$SCHEDULER_SA \
  --oidc-token-audience=$SCRAPER_URL \
  --time-zone="Europe/Istanbul"
```

## Step 9: Initialize Database

Trigger the scraper once to create tables and populate initial jobs:

```bash
gcloud scheduler jobs run job-scraper-trigger --location=$GCP_REGION
```

Or call the backend to initialize:

```bash
curl -X POST "${BACKEND_URL}/health"
```

## Step 10: Configure Flutter App

Update `frontend/lib/core/constants.dart`:

```dart
static const String apiBaseUrl = 'https://YOUR-BACKEND-URL';
```

Build the app:

```bash
cd ../frontend

# Android
flutter build apk --release

# iOS
flutter build ios --release
```

## Verification

### Test Backend API

```bash
# Health check
curl ${BACKEND_URL}/health

# API docs
open ${BACKEND_URL}/docs
```

### Test AI Service

```bash
# Get token to call AI service
AI_TOKEN=$(gcloud auth print-identity-token)

curl -X POST ${AI_SERVICE_URL}/health \
  -H "Authorization: Bearer ${AI_TOKEN}"
```

### Test Scraper

```bash
# Trigger manually
gcloud scheduler jobs run job-scraper-trigger --location=$GCP_REGION

# Check logs
gcloud logging read "resource.labels.service_name=job-scraper" --limit 10
```

## Post-Deployment Configuration

### Set Up Monitoring

1. Go to GCP Console → Cloud Run
2. Select each service
3. Click "Metrics" tab
4. Set up alerts for:
   - Error rate > 5%
   - Latency > 2000ms
   - Instance count

### Set Up Logging

Create log-based metrics:

```bash
gcloud logging metrics create cv_generation_count \
  --description="Count of CV generations" \
  --log-filter='resource.type="cloud_run_revision"
    resource.labels.service_name="tinder-jobs-backend"
    jsonPayload.message:"CV generation"'
```

### Backup Database

Set up automated backups:

```bash
gcloud sql backups create \
  --instance=tinder-jobs-db \
  --description="Initial backup"

# Enable automated backups
gcloud sql instances patch tinder-jobs-db \
  --backup-start-time=03:00
```

## Updating Services

### Update Backend

```bash
cd backend
gcloud builds submit --tag gcr.io/$GCP_PROJECT_ID/tinder-jobs-backend
gcloud run deploy tinder-jobs-backend --image gcr.io/$GCP_PROJECT_ID/tinder-jobs-backend
```

### Update AI Service

```bash
cd ai-service
gcloud builds submit --tag gcr.io/$GCP_PROJECT_ID/tinder-jobs-ai-service
gcloud run deploy tinder-jobs-ai-service --image gcr.io/$GCP_PROJECT_ID/tinder-jobs-ai-service
```

### Update Scraper

```bash
cd scraper
gcloud builds submit --tag gcr.io/$GCP_PROJECT_ID/job-scraper
gcloud run deploy job-scraper --image gcr.io/$GCP_PROJECT_ID/job-scraper
```

## Cost Optimization

### Reduce Costs

1. **Use smaller instance sizes** for low traffic:
```bash
--memory 512Mi --cpu 1
```

2. **Set min-instances to 0**:
```bash
--min-instances 0
```

3. **Use Cloud SQL f1-micro** tier for dev/test

4. **Set Cloud Storage lifecycle rules**:
```bash
gsutil lifecycle set lifecycle.json gs://$BUCKET_NAME
```

lifecycle.json:
```json
{
  "lifecycle": {
    "rule": [{
      "action": {"type": "Delete"},
      "condition": {"age": 90}
    }]
  }
}
```

## Troubleshooting

### Service won't start
```bash
# Check logs
gcloud logging read "resource.labels.service_name=SERVICE_NAME" --limit 20

# Check environment variables
gcloud run services describe SERVICE_NAME --format yaml
```

### Database connection issues
```bash
# Test from Cloud Shell
gcloud sql connect tinder-jobs-db --user=appuser

# Check SQL instances
gcloud sql instances list
```

### Permission errors
```bash
# Check IAM policies
gcloud projects get-iam-policy $GCP_PROJECT_ID

# Grant necessary roles
gcloud projects add-iam-policy-binding $GCP_PROJECT_ID \
  --member="serviceAccount:SA_EMAIL" \
  --role="roles/ROLE_NAME"
```

## Rollback

If deployment fails:

```bash
# List revisions
gcloud run revisions list --service=SERVICE_NAME

# Route traffic to previous revision
gcloud run services update-traffic SERVICE_NAME \
  --to-revisions REVISION_NAME=100
```

## Security Checklist

- [ ] Database password is strong and secret
- [ ] JWT secret is random and secret
- [ ] AI service is not publicly accessible
- [ ] CORS is properly configured
- [ ] Cloud SQL has authorized networks configured
- [ ] GCS bucket has proper IAM permissions
- [ ] Secrets are in Secret Manager (not environment variables)
- [ ] Services use least-privilege service accounts

## Next Steps

1. Set up custom domain
2. Add SSL certificate
3. Implement Secret Manager for secrets
4. Set up CI/CD pipeline
5. Add monitoring and alerting
6. Implement database migrations
7. Set up staging environment

## Support

For deployment issues:
- Check service logs
- Review Cloud Build logs
- Check IAM permissions
- Verify environment variables

## Reference

- [Cloud Run Documentation](https://cloud.google.com/run/docs)
- [Cloud SQL Documentation](https://cloud.google.com/sql/docs)
- [Vertex AI Documentation](https://cloud.google.com/vertex-ai/docs)
