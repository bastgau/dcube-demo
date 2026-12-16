#!/usr/bin/env bash
# Deploys src/providers/azure to Azure Functions, Flex Consumption plan. Requires `az login`.
# Usage: scripts/deploy-azure.sh   (overridable variables: RG, LOC, APP, ST)
set -euo pipefail
cd "$(dirname "$0")/.."

RG=${RG:-rg-meetup-functions}
LOC=${LOC:-francecentral}
SUFFIX=${SUFFIX:-$RANDOM}
ST=${ST:-stmeetup$SUFFIX}
APP=${APP:-func-meetup-$SUFFIX}

az group create -n "$RG" -l "$LOC" -o none
az storage account create -n "$ST" -g "$RG" -l "$LOC" --sku Standard_LRS -o none
# Python 3.13 on Flex Consumption: check first (see README).
az functionapp create -g "$RG" -n "$APP" --storage-account "$ST" \
  --flexconsumption-location "$LOC" --runtime python --runtime-version 3.13 -o none
az functionapp config appsettings set -g "$RG" -n "$APP" --settings APP_PROVIDER=azure-functions -o none

scripts/build.sh --quiet
rm -f /tmp/azure-app.zip
(cd src/providers/azure && zip -qr /tmp/azure-app.zip . -x 'local.settings.json' '.venv/*' '*__pycache__*')
# Remote build: Azure installs requirements.txt for Linux.
az functionapp deployment source config-zip -g "$RG" -n "$APP" --src /tmp/azure-app.zip --build-remote true

echo "URL: https://$APP.azurewebsites.net/stats   (cleanup: az group delete -n $RG)"
