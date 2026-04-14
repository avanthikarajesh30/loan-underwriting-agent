"""Model management endpoints."""
from __future__ import annotations

import json
import os

from fastapi import APIRouter, HTTPException

from backend.services.model_service import ModelService
from backend.agents.llm_provider import LLMProviderFactory
from backend.config import settings

router = APIRouter(prefix="/api/models", tags=["models"])


@router.get("/")
def list_models():
    model_service = ModelService.get_instance()
    return model_service.get_model_status()


@router.post("/reload")
def reload_models():
    model_service = ModelService.get_instance()
    model_service.load_models()
    return {"message": "Models reloaded", "status": model_service.get_model_status()}


@router.get("/{model_name}/metrics")
def get_model_metrics(model_name: str):
    metrics_paths = {
        "credit_risk": "backend/ml/checkpoints/credit_risk_metrics.json",
        "fraud_detection": "backend/ml/checkpoints/fraud_metrics.json",
    }
    path = metrics_paths.get(model_name)
    if not path:
        raise HTTPException(status_code=404, detail=f"Unknown model: {model_name}")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail=f"No metrics found for {model_name}")

    with open(path) as f:
        return json.load(f)


@router.get("/llm-providers")
def get_llm_providers():
    return {
        "current": settings.llm_provider,
        "providers": LLMProviderFactory.get_available_providers(),
    }


@router.patch("/llm-provider")
def update_llm_provider(provider: str):
    if provider not in ("claude", "openai", "ollama"):
        raise HTTPException(status_code=400, detail=f"Invalid provider: {provider}")
    settings.llm_provider = provider
    return {"message": f"LLM provider switched to {provider}", "current": provider}
