#!/usr/bin/env bash
# Deploys src/providers/google to Cloud Run functions. Requires `gcloud auth login` and a selected project.
set -euo pipefail
cd "$(dirname "$0")/.."

REGION=${REGION:-europe-west1}
scripts/build.sh --quiet
gcloud run deploy meetup-co2 \
  --source src/providers/google \
  --function statistics \
  --base-image python313 \
  --region "$REGION" \
  --allow-unauthenticated \
  --max-instances 1 \
  --set-env-vars APP_PROVIDER=cloud-run-functions

echo "Cleanup: gcloud run services delete meetup-co2 --region $REGION"
