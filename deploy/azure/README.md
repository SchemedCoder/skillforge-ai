# Minimal Azure Deployment (Scale-to-Zero Container Apps)

Deploys the single `246.6 MB` multi-stage Docker container (React UI + FastAPI + Gold SQLite + BFSI Model Lab) on **Azure Container Apps** in **mock (zero-LLM-cost)** mode, scaled to **0 replicas when idle**.

| Service | Purpose | Idle Cost Strategy |
|---|---|---|
| **Azure Container Apps** | Hosts API + SPA + medallion pipeline on port `8000` with HTTPS | `min-replicas=0`, `max-replicas=2`, `0.5 vCPU`, `1.0 GiB` |
| **Azure OpenAI** *(optional later)* | Switch `LLM_PROVIDER=azure_openai` when ready | Skip for now — runs free in `mock` mode |

---

## Fastest Way: Azure Cloud Shell (60 Seconds, No Local Install)

1. Open [Azure Cloud Shell](https://shell.azure.com) (Bash) — you are already logged in.
2. Paste and run:

```bash
git clone https://github.com/SchemedCoder/skillforge-ai.git
cd skillforge-ai
chmod +x deploy/azure/deploy.sh
./deploy/azure/deploy.sh
```

At the end it prints your live HTTPS URL (for example `https://skillforge-ai.<env>.centralindia.azurecontainerapps.io`).

---

## Optional: Upgrade to Azure OpenAI Later

```bash
LLM_PROVIDER=azure_openai \
AZURE_OPENAI_ENDPOINT="https://YOUR-RESOURCE.openai.azure.com" \
AZURE_OPENAI_API_KEY="YOUR_KEY" \
AZURE_OPENAI_DEPLOYMENT="gpt-4o-mini" \
./deploy/azure/deploy.sh
```

---

## Optional: Automated Deploy via GitHub Actions

A manual workflow is included at `.github/workflows/deploy-azure.yml`:
1. Create a Service Principal scoped to your resource group:
   ```bash
   az ad sp create-for-rbac --name "skillforge-gh-deploy" --role contributor \
     --scopes /subscriptions/<SUBSCRIPTION_ID> --sdk-auth
   ```
2. Save the JSON output as GitHub repository secret **`AZURE_CREDENTIALS`**.
3. Go to **Actions → Deploy to Azure Container Apps → Run workflow**.

---

## Stop Billing / Clean Up

```bash
az group delete --name rg-skillforge-ai --yes --no-wait
```
