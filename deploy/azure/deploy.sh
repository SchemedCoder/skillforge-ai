#!/usr/bin/env bash
# Minimal Azure deployment: 1 Resource Group + 1 Azure Container Apps app
# Scales to ZERO when idle (0.5 vCPU / 1 GiB RAM) for minimal credit burn.
set -euo pipefail

RESOURCE_GROUP="${RESOURCE_GROUP:-rg-skillforge-ai}"
LOCATION="${LOCATION:-centralindia}"
APP_NAME="${APP_NAME:-skillforge-ai}"
ENV_NAME="${ENV_NAME:-env-skillforge-ai}"
LLM_PROVIDER="${LLM_PROVIDER:-mock}"

echo "==> Ensuring containerapp extension is ready"
az extension add --name containerapp --upgrade --only-show-errors >/dev/null 2>&1 || true
az provider register --namespace Microsoft.App --wait >/dev/null 2>&1 || true
az provider register --namespace Microsoft.OperationalInsights --wait >/dev/null 2>&1 || true
az provider register --namespace Microsoft.ContainerRegistry --wait >/dev/null 2>&1 || true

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

echo "==> Building & deploying single container to Azure Container Apps"
az containerapp up \
  --name "$APP_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --environment "$ENV_NAME" \
  --location "$LOCATION" \
  --source . \
  --ingress external \
  --target-port 8000 \
  --env-vars "${ENV_ARGS[@]}"

echo "==> Applying scale-to-zero & low-cost sizing (min 0, max 2, 0.5 vCPU, 1 GiB)"
az containerapp update \
  --name "$APP_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --min-replicas 0 \
  --max-replicas 2 \
  --cpu 0.5 \
  --memory 1.0Gi \
  --output none

URL="$(az containerapp show --name "$APP_NAME" --resource-group "$RESOURCE_GROUP" --query properties.configuration.ingress.fqdn -o tsv)"
echo ""
echo "==> LIVE URL: https://$URL"
echo "==> Health:   https://$URL/api/health"
echo "==> Cleanup:  az group delete --name $RESOURCE_GROUP --yes --no-wait"
