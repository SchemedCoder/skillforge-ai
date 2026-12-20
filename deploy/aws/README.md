# Minimal AWS Deployment (2 Services Max)

Best choice when deploying cleanly on **AWS credits** with zero VPC/ECS boilerplate:

| Service | Purpose | Why Minimal |
|---|---|---|
| **Amazon ECR + AWS App Runner** | Builds & hosts the single multi-stage container (FastAPI + React SPA + SQLite Gold layer) | Managed HTTPS, auto healthchecks, zero load-balancer/VPC setup |
| **Amazon Bedrock** *(optional)* | Upgrades `LLM_PROVIDER=aws_bedrock` using IAM role auth (no API key rotation!) | Pay-per-token; attach `bedrock:InvokeModel` to App Runner instance role |
| **Amazon S3** *(optional)* | Sync `data/bronze`, `data/silver`, `data/gold` snapshots if scaling into a shared lakehouse | Only add when persisting across multiple replicas |

> Note: When using `LLM_PROVIDER=aws_bedrock`, uncomment `boto3>=1.35.0` in `backend/requirements.txt` before building the image.

## Quick Deploy

```bash
aws configure
chmod +x deploy/aws/deploy.sh
./deploy/aws/deploy.sh
```

Then create the App Runner service (CLI example):
```bash
aws apprunner create-service \
  --service-name skillforge-ai \
  --region us-east-1 \
  --source-configuration "ImageRepository={ImageIdentifier=$(aws sts get-caller-identity --query Account --output text).dkr.ecr.us-east-1.amazonaws.com/skillforge-ai:latest,ImageRepositoryType=ECR,ImageConfiguration={Port=8000,RuntimeEnvironmentVariables={LLM_PROVIDER=mock}}},AutoDeploymentsEnabled=true"
```

## Cleanup
Delete the App Runner service and ECR repo in AWS Console or via `aws apprunner delete-service` + `aws ecr delete-repository --force`.
