#!/bin/bash
set -e

# Configuration
PROJECT_ID=$(gcloud config get-value project)
REGION="us-central1"
DATASET_ID="trading_lab_analytics"

echo "Using Project ID: $PROJECT_ID"
echo "Region: $REGION"
echo "Dataset ID: $DATASET_ID"

# Enable necessary APIs
echo "Enabling APIs..."
gcloud services enable bigquery.googleapis.com \
    run.googleapis.com \
    artifactregistry.googleapis.com \
    cloudbuild.googleapis.com

# Create BigQuery Dataset using Python (avoids installing bq CLI)
echo "Creating BigQuery Dataset..."
export GOOGLE_CLOUD_PROJECT="$PROJECT_ID"
export BIGQUERY_DATASET="$DATASET_ID"

# Create BigQuery Dataset using Python (avoids installing bq CLI)
echo "Creating BigQuery Dataset..."
export GOOGLE_CLOUD_PROJECT="$PROJECT_ID"
export BIGQUERY_DATASET="$DATASET_ID"

# Install dependencies to a temporary directory (bypasses venv and system package issues)
LIBS_DIR="/tmp/trading-lab-libs"
rm -rf "$LIBS_DIR"
mkdir -p "$LIBS_DIR"

echo "Installing Python dependencies to $LIBS_DIR..."
# We use --upgrade to ensure we get a working version, and --no-user to avoid user site-packages conflicts if any
pip3 install --target "$LIBS_DIR" --upgrade google-cloud-bigquery pandas-gbq db-dtypes python-dotenv

echo "Running BigQuery initialization..."
export PYTHONPATH="$LIBS_DIR:$PYTHONPATH"
python3 init_bigquery.py

# Create Artifact Registry Repository
REPO_NAME="trading-lab-repo"
echo "Creating Artifact Registry Repository..."
if gcloud artifacts repositories describe "$REPO_NAME" --location="$REGION" &>/dev/null; then
    echo "Repository $REPO_NAME already exists."
else
    gcloud artifacts repositories create "$REPO_NAME" \
        --repository-format=docker \
        --location="$REGION" \
        --description="Docker repository for Trading Lab"
    echo "Repository $REPO_NAME created."
fi

echo "Setup complete!"
