#!/bin/bash

# Job Scraper Service Deployment Script
# This script deploys the scraper service to Google Cloud Run

set -e

# Configuration Variables
PROJECT_ID="${GCP_PROJECT_ID}"
REGION="${GCP_REGION:-us-central1}"
SERVICE_NAME="job-scraper"
IMAGE_NAME="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}Starting deployment of Job Scraper Service...${NC}"

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "Error: gcloud CLI is not installed"
    exit 1
fi

# Check if required environment variables are set
if [ -z "$PROJECT_ID" ]; then
    echo "Error: GCP_PROJECT_ID environment variable is not set"
    exit 1
fi

if [ -z "$DATABASE_URL" ]; then
    echo "Error: DATABASE_URL environment variable is not set"
    exit 1
fi

# Set the project
echo -e "${BLUE}Setting GCP project to ${PROJECT_ID}...${NC}"
gcloud config set project $PROJECT_ID

# Enable required APIs
echo -e "${BLUE}Enabling required GCP APIs...${NC}"
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable cloudscheduler.googleapis.com

# Build the Docker image using Cloud Build
echo -e "${BLUE}Building Docker image...${NC}"
gcloud builds submit --tag $IMAGE_NAME

# Deploy to Cloud Run
echo -e "${BLUE}Deploying to Cloud Run...${NC}"
gcloud run deploy $SERVICE_NAME \
    --image $IMAGE_NAME \
    --platform managed \
    --region $REGION \
    --no-allow-unauthenticated \
    --set-env-vars DATABASE_URL="$DATABASE_URL" \
    --memory 2Gi \
    --cpu 2 \
    --timeout 900 \
    --max-instances 3 \
    --min-instances 0

# Get the service URL
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME \
    --platform managed \
    --region $REGION \
    --format 'value(status.url)')

echo -e "${GREEN}Service deployed successfully!${NC}"
echo -e "Service URL: ${SERVICE_URL}"

# Create service account for Cloud Scheduler (if not exists)
echo -e "${BLUE}Setting up Cloud Scheduler service account...${NC}"
SERVICE_ACCOUNT="cloud-scheduler-scraper@${PROJECT_ID}.iam.gserviceaccount.com"

# Check if service account exists
if ! gcloud iam service-accounts describe $SERVICE_ACCOUNT &> /dev/null; then
    gcloud iam service-accounts create cloud-scheduler-scraper \
        --display-name "Cloud Scheduler for Job Scraper"
fi

# Grant the service account permission to invoke the Cloud Run service
gcloud run services add-iam-policy-binding $SERVICE_NAME \
    --region=$REGION \
    --member="serviceAccount:${SERVICE_ACCOUNT}" \
    --role="roles/run.invoker"

# Create or update Cloud Scheduler job
echo -e "${BLUE}Setting up Cloud Scheduler job...${NC}"
SCHEDULER_JOB_NAME="job-scraper-trigger"

# Check if scheduler job exists
if gcloud scheduler jobs describe $SCHEDULER_JOB_NAME --location=$REGION &> /dev/null; then
    echo "Updating existing scheduler job..."
    gcloud scheduler jobs update http $SCHEDULER_JOB_NAME \
        --location=$REGION \
        --schedule="0 */6 * * *" \
        --uri="${SERVICE_URL}/scrape" \
        --http-method=POST \
        --oidc-service-account-email=$SERVICE_ACCOUNT \
        --oidc-token-audience=$SERVICE_URL
else
    echo "Creating new scheduler job..."
    gcloud scheduler jobs create http $SCHEDULER_JOB_NAME \
        --location=$REGION \
        --schedule="0 */6 * * *" \
        --uri="${SERVICE_URL}/scrape" \
        --http-method=POST \
        --oidc-service-account-email=$SERVICE_ACCOUNT \
        --oidc-token-audience=$SERVICE_URL \
        --time-zone="Europe/Istanbul"
fi

echo -e "${GREEN}Deployment complete!${NC}"
echo -e ""
echo -e "Service URL: ${SERVICE_URL}"
echo -e "Scheduler: Every 6 hours (0 */6 * * *)"
echo -e ""
echo -e "To manually trigger the scraper:"
echo -e "gcloud scheduler jobs run ${SCHEDULER_JOB_NAME} --location=${REGION}"
echo -e ""
echo -e "To view logs:"
echo -e "gcloud logging read \"resource.type=cloud_run_revision AND resource.labels.service_name=${SERVICE_NAME}\" --limit 50 --format json"
