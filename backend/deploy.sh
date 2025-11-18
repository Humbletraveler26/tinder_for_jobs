#!/bin/bash

# Backend API Deployment Script
# This script deploys the backend API to Google Cloud Run

set -e

# Configuration Variables
PROJECT_ID="${GCP_PROJECT_ID}"
REGION="${GCP_REGION:-us-central1}"
SERVICE_NAME="tinder-jobs-backend"
IMAGE_NAME="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}Starting deployment of Backend API...${NC}"

# Check if required environment variables are set
if [ -z "$PROJECT_ID" ]; then
    echo "Error: GCP_PROJECT_ID environment variable is not set"
    exit 1
fi

if [ -z "$DATABASE_URL" ]; then
    echo "Error: DATABASE_URL environment variable is not set"
    exit 1
fi

if [ -z "$SECRET_KEY" ]; then
    echo "Error: SECRET_KEY environment variable is not set"
    exit 1
fi

if [ -z "$GCS_BUCKET_NAME" ]; then
    echo "Error: GCS_BUCKET_NAME environment variable is not set"
    exit 1
fi

if [ -z "$AI_SERVICE_URL" ]; then
    echo "Error: AI_SERVICE_URL environment variable is not set"
    exit 1
fi

# Set the project
echo -e "${BLUE}Setting GCP project to ${PROJECT_ID}...${NC}"
gcloud config set project $PROJECT_ID

# Enable required APIs
echo -e "${BLUE}Enabling required GCP APIs...${NC}"
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable storage.googleapis.com

# Build the Docker image
echo -e "${BLUE}Building Docker image...${NC}"
gcloud builds submit --tag $IMAGE_NAME

# Deploy to Cloud Run
echo -e "${BLUE}Deploying to Cloud Run...${NC}"
gcloud run deploy $SERVICE_NAME \
    --image $IMAGE_NAME \
    --platform managed \
    --region $REGION \
    --allow-unauthenticated \
    --set-env-vars DATABASE_URL="$DATABASE_URL" \
    --set-env-vars SECRET_KEY="$SECRET_KEY" \
    --set-env-vars GCS_BUCKET_NAME="$GCS_BUCKET_NAME" \
    --set-env-vars GCP_PROJECT_ID="$PROJECT_ID" \
    --set-env-vars AI_SERVICE_URL="$AI_SERVICE_URL" \
    --set-env-vars ALGORITHM="HS256" \
    --set-env-vars ACCESS_TOKEN_EXPIRE_MINUTES="30" \
    --set-env-vars ENVIRONMENT="production" \
    --memory 2Gi \
    --cpu 2 \
    --timeout 300 \
    --max-instances 10 \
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
echo -e "To view logs:"
echo -e "gcloud logging read \"resource.type=cloud_run_revision AND resource.labels.service_name=${SERVICE_NAME}\" --limit 50"
