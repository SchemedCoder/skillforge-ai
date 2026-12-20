# Minimal Azure Deployment (2 Services Max)

Best choice when optimizing for **lowest credit burn** and **simplest architecture**:

| Service | Purpose | Why Minimal |
|---|---|---|
| **Azure Container Apps** | Runs the single multi-stage Docker container (FastAPI + built React SPA + SQLite Gold layer) | HTTPS included, **scales to zero** when idle, no AKS/VM maintenance |
| **Azure OpenAI Service** *(optional)* | Upgrades `LLM_PROVIDER=azure_openai` from offline demo mode to live GPT-4o / GPT-4o-mini | Pay-per-token only; app runs free in `mock` mode without it |
| **Azure Files Share** *(optional)* | Persistent mount at `/app/data` if you want custom assets/proposals to survive restarts | Only add when moving beyond demo POC |

## Quick Deploy

```bash
az login
chmod +x deploy/azure/deploy.sh

# Mode A: Zero-LLM-cost demo mode
./deploy/azure/deploy.sh

# Mode B: Connected to Azure OpenAI
LLM_PROVIDER=azure_openai \
AZURE_OPENAI_ENDPOINT="https://YOUR-RESOURCE.openai.azure.com" \
AZURE_OPENAI_API_KEY="YOUR_KEY" \
AZURE_OPENAI_DEPLOYMENT="gpt-4o-mini" \
./deploy/azure/deploy.sh
```

## Cleanup (Stop Billing Immediately)
```bash
az group delete --name rg-skillforge-ai --yes --no-wait
```
