"""Provider-agnostic LLM adapter supporting Mock, OpenAI, Azure OpenAI, and AWS Bedrock."""

from __future__ import annotations

import json
import logging
from typing import Any

import httpx

from ..config import settings

logger = logging.getLogger(__name__)


def get_provider_status() -> dict[str, Any]:
    return {
        "configured_provider": settings.llm_provider,
        "active_label": settings.active_provider_label,
        "is_live_cloud_llm": settings.active_provider_label != "mock (offline demo)",
        "supported_providers": [
            {"id": "mock", "label": "Offline Deterministic Demo (Zero Cost)"},
            {"id": "openai", "label": "OpenAI API"},
            {"id": "azure_openai", "label": "Azure OpenAI Service"},
            {"id": "aws_bedrock", "label": "AWS Bedrock (IAM Role / Converse API)"},
        ],
    }


def complete_text(system_prompt: str, user_prompt: str, max_tokens: int = 900) -> tuple[str | None, str]:
    """Call configured cloud LLM if available; return (text_or_none, provider_label).

    Returning None signals the caller to use its structured deterministic fallback.
    """
    provider = settings.llm_provider

    try:
        if provider == "azure_openai" and settings.azure_openai_endpoint and settings.azure_openai_api_key and settings.azure_openai_deployment:
            endpoint = settings.azure_openai_endpoint.rstrip("/")
            url = (
                f"{endpoint}/openai/deployments/{settings.azure_openai_deployment}"
                f"/chat/completions?api-version={settings.azure_openai_api_version}"
            )
            payload = {
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": 0.3,
                "max_tokens": max_tokens,
            }
            with httpx.Client(timeout=25.0) as client:
                resp = client.post(
                    url,
                    headers={
                        "api-key": settings.azure_openai_api_key,
                        "Content-Type": "application/json",
                    },
                    json=payload,
                )
                resp.raise_for_status()
                data = resp.json()
                return data["choices"][0]["message"]["content"], f"azure_openai ({settings.azure_openai_deployment})"

        if provider == "openai" and settings.openai_api_key:
            payload = {
                "model": settings.openai_model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": 0.3,
                "max_tokens": max_tokens,
            }
            with httpx.Client(timeout=25.0) as client:
                resp = client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {settings.openai_api_key}",
                        "Content-Type": "application/json",
                    },
                    json=payload,
                )
                resp.raise_for_status()
                data = resp.json()
                return data["choices"][0]["message"]["content"], f"openai ({settings.openai_model})"

        if provider == "aws_bedrock":
            import boto3  # Lazy import so local & Azure images stay tiny

            bedrock = boto3.client("bedrock-runtime", region_name=settings.aws_region)
            response = bedrock.converse(
                modelId=settings.aws_bedrock_model_id,
                system=[{"text": system_prompt}],
                messages=[{"role": "user", "content": [{"text": user_prompt}]}],
                inferenceConfig={"maxTokens": max_tokens, "temperature": 0.3},
            )
            blocks = response["output"]["message"]["content"]
            text = "\n".join(b.get("text", "") for b in blocks if "text" in b)
            return text, f"aws_bedrock ({settings.aws_bedrock_model_id})"

    except Exception as exc:
        logger.warning("Cloud LLM call failed (%s); falling back to deterministic mock mode.", exc)
        return None, f"mock_fallback ({provider}_unavailable)"

    return None, "mock (offline demo)"


def try_parse_json(raw: str | None) -> dict[str, Any] | None:
    if not raw:
        return None
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[-1]
        if cleaned.endswith("```"):
            cleaned = cleaned.rsplit("```", 1)[0]
    try:
        parsed = json.loads(cleaned.strip())
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        return None
