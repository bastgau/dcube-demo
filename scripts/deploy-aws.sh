#!/usr/bin/env bash
# Deploys src/providers/amazon to AWS Lambda with SAM (public Function URL). Requires AWS credentials.
set -euo pipefail
cd "$(dirname "$0")/.."

REGION=${REGION:-eu-west-3}

scripts/build.sh --quiet
cd src/providers/amazon
sam build
sam deploy --stack-name meetup-co2 --region "$REGION" \
  --resolve-s3 --capabilities CAPABILITY_IAM --no-confirm-changeset --no-fail-on-empty-changeset

echo "Cleanup: (cd src/providers/amazon && sam delete --stack-name meetup-co2 --region $REGION)"
