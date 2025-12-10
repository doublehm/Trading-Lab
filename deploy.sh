#!/bin/bash
set -e

# Configuration
source "./google-cloud-sdk/path.bash.inc"
PROJECT_ID="trading-lab-112023"
REGION="us-central1"
REPO_NAME="trading-lab-repo"
IMAGE_NAME="trading-lab-app"
SERVICE_NAME="trading-lab"
DATASET_ID="trading_lab_analytics"

IMAGE_URI="$REGION-docker.pkg.dev/$PROJECT_ID/$REPO_NAME/$IMAGE_NAME"

echo "Building Docker image..."
# Build the image using Cloud Build (no local Docker required) or local Docker
# Using gcloud builds submit is easier as it pushes directly to AR
gcloud builds submit --tag "$IMAGE_URI" .

echo "Deploying to Cloud Run..."
gcloud run deploy "$SERVICE_NAME" \
    --image "$IMAGE_URI" \
    --region "$REGION" \
    --platform managed \
    --allow-unauthenticated \
    --memory 4Gi \
    --cpu 2 \
    --set-env-vars GOOGLE_CLOUD_PROJECT="$PROJECT_ID",BIGQUERY_DATASET="$DATASET_ID"

echo "Deployment complete!"
