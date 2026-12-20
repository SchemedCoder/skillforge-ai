#!/usr/bin/env bash
# Minimal Azure deployment: 1 Resource Group + 1 Azure Container Apps Environment/App (scale-to-zero)
# Uses Azure Container Apps built-in remote build (`az containerapp up`) — no separate VM or AKS needed!
set -euo pipefail

RESOURCE_GROUP="${RESOURCE_GROUP:-rg-skillforge-ai}"
LOCATION="${LOCATION:-centralindia}"
APP_NAME="${APP_NAME:-skillforge-ai}"
LLM_PROVIDER="${LLM_PROVIDER:-mock}"

echo "==> Creating resource group: $RESOURCE_GROUP ($LOCATION)"
az group create --name "$RESOURCE_GROUP" --location "$LOCATION" --output none

ENV_ARGS=(
  "LLM_PROVIDER=$LLM_PROVIDER"
)

if [[ "$LLM_PROVIDER" == "azure_openai" ]]; then
  : "${AZURE_OPENAI_ENDPOINT:?Set AZURE_OPENAI_ENDPOINT}"
  : "${AZURE_OPENAI_API_KEY:?Set AZURE_OPENAI_API_KEY}"
  : "${AZURE_OPENAI_DEPLOYMENT:?Set AZURE_OPENAI_DEPLOYMENT}"
  ENV_ARGS+=(
    "AZURE_OPENAI_ENDPOINT=$AZURE_OPENAI_ENDPOINT"
    "AZURE_OPENAI_API_KEY=$AZURE_OPENAI_API_KEY"
    "AZURE_OPENAI_DEPLOYMENT=$AZURE_OPENAI_DEPLOYMENT"
  )
fi

echo "==> Deploying single container to Azure Container Apps (scales to 0 when idle)"
az containerapp up \
  --name "$APP_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --location "$LOCATION" \
  --source . \
  --ingress external \
  --target-port 8000 \
  --env-vars "${ENV_ARGS[@]}"

URL="$(az containerapp show --name "$APP_NAME" --resource-group "$RESOURCE_GROUP" --query properties.configuration.ingress.fqdn -o tsv)"
echo "==> Live URL: https://$URL"
