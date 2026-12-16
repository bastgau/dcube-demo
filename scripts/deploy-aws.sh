#!/usr/bin/env bash
# Deploys src/providers/amazon to AWS Lambda with SAM (public Function URL). Requires AWS credentials.
set -euo pipefail
cd "$(dirname "$0")/.."

scripts/build.sh --quiet
cd src/providers/amazon
sam build
# First deployment: --guided asks the questions (stack name, region) and saves them in samconfig.toml.
sam deploy --guided --stack-name meetup-co2

echo "Cleanup: (cd src/providers/amazon && sam delete --stack-name meetup-co2)"
