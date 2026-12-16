#!/usr/bin/env bash
# Deploys src/providers/google to a Cloud Run service (built from source, started by its Procfile). Requires `gcloud auth login` and a selected project.
set -euo pipefail
cd "$(dirname "$0")/.."

REGION=${REGION:-europe-west1}
scripts/build.sh --quiet
gcloud run deploy meetup-co2 \
  --source src/providers/google \
  --region "$REGION" \
  --allow-unauthenticated \
  --max-instances 1 \
  --set-env-vars APP_PROVIDER=cloud-run

echo "Cleanup: gcloud run services delete meetup-co2 --region $REGION"
