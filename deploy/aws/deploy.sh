#!/usr/bin/env bash
# Minimal AWS deployment: 1 ECR repo + 1 AWS App Runner service (single container, auto HTTPS)
set -euo pipefail

AWS_REGION="${AWS_REGION:-us-east-1}"
REPO_NAME="${REPO_NAME:-skillforge-ai}"
SERVICE_NAME="${SERVICE_NAME:-skillforge-ai}"
ACCOUNT_ID="$(aws sts get-caller-identity --query Account --output text)"
ECR_URI="${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${REPO_NAME}:latest"

echo "==> Ensuring ECR repository exists: $REPO_NAME ($AWS_REGION)"
aws ecr describe-repositories --repository-names "$REPO_NAME" --region "$AWS_REGION" >/dev/null 2>&1 || \
  aws ecr create-repository --repository-name "$REPO_NAME" --region "$AWS_REGION" >/dev/null

echo "==> Authenticating Docker to ECR & building image"
aws ecr get-login-password --region "$AWS_REGION" | \
  docker login --username AWS --password-stdin "${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"

docker build -t "$REPO_NAME:latest" .
docker tag "$REPO_NAME:latest" "$ECR_URI"
docker push "$ECR_URI"

echo "==> Image pushed to: $ECR_URI"
echo "Next: In AWS App Runner console (or CLI), create a service from $ECR_URI on port 8000"
echo "with env LLM_PROVIDER=mock (or LLM_PROVIDER=aws_bedrock + Bedrock InvokeModel IAM role)."
