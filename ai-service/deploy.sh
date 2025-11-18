#!/bin/bash

# AI Service Deployment Script
# This script deploys the AI microservice to Google Cloud Run

set -e

# Configuration Variables
PROJECT_ID="${GCP_PROJECT_ID}"
REGION="${GCP_REGION:-us-central1}"
SERVICE_NAME="tinder-jobs-ai-service"
IMAGE_NAME="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}Starting deployment of AI Service...${NC}"

# Check if required environment variables are set
if [ -z "$PROJECT_ID" ]; then
    echo "Error: GCP_PROJECT_ID environment variable is not set"
    exit 1
fi

if [ -z "$OPENAI_API_KEY" ]; then
    echo "Error: OPENAI_API_KEY environment variable is not set"
    exit 1
fi

# Set the project
echo -e "${BLUE}Setting GCP project to ${PROJECT_ID}...${NC}"
gcloud config set project $PROJECT_ID

# Enable required APIs
echo -e "${BLUE}Enabling required GCP APIs...${NC}"
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com

# Build the Docker image
echo -e "${BLUE}Building Docker image...${NC}"
gcloud builds submit --tag $IMAGE_NAME

# Deploy to Cloud Run
echo -e "${BLUE}Deploying to Cloud Run...${NC}"
gcloud run deploy $SERVICE_NAME \
    --image $IMAGE_NAME \
    --platform managed \
    --region $REGION \
    --no-allow-unauthenticated \
    --set-env-vars OPENAI_API_KEY="$OPENAI_API_KEY" \
    --set-env-vars OPENAI_MODEL="gpt-5.1" \
    --set-env-vars REASONING_EFFORT="none" \
    --set-env-vars VERBOSITY="medium" \
    --set-env-vars ENVIRONMENT="production" \
    --memory 2Gi \
    --cpu 2 \
    --timeout 300 \
    --max-instances 5 \
    --min-instances 0

# Get the service URL
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME \
    --platform managed \
    --region $REGION \
    --format 'value(status.url)')

echo -e "${GREEN}Deployment complete!${NC}"
echo -e ""
echo -e "Service URL: ${SERVICE_URL}"
echo -e "API Documentation: ${SERVICE_URL}/docs"
echo -e ""
echo -e "${BLUE}IMPORTANT:${NC} Update your backend service with this AI_SERVICE_URL:"
echo -e "export AI_SERVICE_URL=\"${SERVICE_URL}\""
echo -e ""
echo -e "To view logs:"
echo -e "gcloud logging read \"resource.type=cloud_run_revision AND resource.labels.service_name=${SERVICE_NAME}\" --limit 50"
