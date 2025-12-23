#!/bin/bash
set -euo pipefail

# Vars
RG_NAME=$1
WEBAPP_NAME=$2

echo "Creating zip package..."
pushd demoapp
pip install -r requirements.txt -t .python_packages/lib/site-packages
zip -r ../demoapp.zip . -x "*.pyc" "__pycache__/*"
popd

echo "Deploying to Azure Web App: $WEBAPP_NAME in RG: $RG_NAME"
az webapp deployment source config-zip \
  --resource-group $RG_NAME \
  --name $WEBAPP_NAME \
  --src demoapp.zip
