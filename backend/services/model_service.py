"""Singleton service for loading and managing PyTorch models at runtime."""
from __future__ import annotations

import json
import os
from typing import Dict, Optional, Tuple

import numpy as np
import torch

from backend.config import settings
from backend.ml.models.credit_risk_model import CreditRiskNet
from backend.ml.models.fraud_detection_model import FraudAutoencoder
from backend.ml.data.preprocessing import (
    NUM_FEATURES,
    extract_features,
    normalize_features,
    application_to_features,
)


class ModelService:
    """Manages PyTorch model loading and inference."""

    _instance: Optional[ModelService] = None

    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.credit_risk_model: Optional[CreditRiskNet] = None
        self.fraud_model: Optional[FraudAutoencoder] = None
        self.credit_risk_norm_params: Optional[Dict] = None
        self.fraud_norm_params: Optional[Dict] = None
        self.fraud_threshold: float = 0.0
        self.models_loaded: bool = False

    @classmethod
    def get_instance(cls) -> ModelService:
        if cls._instance is None:
            cls._instance = ModelService()
        return cls._instance

    def load_models(self):
        """Load all model checkpoints and normalization params."""
        print("Loading ML models...")

        # Credit Risk Model
        if os.path.exists(settings.credit_risk_checkpoint):
            self.credit_risk_model = CreditRiskNet(input_dim=NUM_FEATURES).to(self.device)
            self.credit_risk_model.load_state_dict(
                torch.load(settings.credit_risk_checkpoint, map_location=self.device)
            )
            self.credit_risk_model.eval()

            norm_path = settings.credit_risk_checkpoint.replace("_best.pt", "_norm_params.json")
            if os.path.exists(norm_path):
                with open(norm_path) as f:
                    self.credit_risk_norm_params = json.load(f)
            print(f"  Credit risk model loaded from {settings.credit_risk_checkpoint}")
        else:
            print(f"  WARNING: Credit risk checkpoint not found at {settings.credit_risk_checkpoint}")

        # Fraud Detection Model
        if os.path.exists(settings.fraud_checkpoint):
            self.fraud_model = FraudAutoencoder(input_dim=NUM_FEATURES).to(self.device)
            self.fraud_model.load_state_dict(
                torch.load(settings.fraud_checkpoint, map_location=self.device)
            )
            self.fraud_model.eval()

            norm_path = settings.fraud_checkpoint.replace("_best.pt", "_norm_params.json").replace(
                "fraud_autoencoder", "fraud"
            )
            if os.path.exists(norm_path):
                with open(norm_path) as f:
                    self.fraud_norm_params = json.load(f)

            if os.path.exists(settings.fraud_threshold_file):
                with open(settings.fraud_threshold_file) as f:
                    self.fraud_threshold = json.load(f)["threshold"]
            print(f"  Fraud model loaded from {settings.fraud_checkpoint}")
        else:
            print(f"  WARNING: Fraud checkpoint not found at {settings.fraud_checkpoint}")

        self.models_loaded = True
        print("Models loaded successfully!")

    def predict_credit_risk(self, application: dict) -> Tuple[float, str]:
        """
        Run credit risk inference on a single application.
        Returns (probability_of_default, risk_category).
        """
        if self.credit_risk_model is None:
            raise RuntimeError("Credit risk model not loaded")

        features_df = application_to_features(application)
        X = normalize_features(features_df, self.credit_risk_norm_params)
        X_tensor = torch.tensor(X, dtype=torch.float32).to(self.device)

        with torch.no_grad():
            prob = self.credit_risk_model(X_tensor).cpu().item()

        if prob < 0.3:
            category = "low"
        elif prob < 0.6:
            category = "medium"
        else:
            category = "high"

        return prob, category

    def predict_fraud(self, application: dict) -> Tuple[float, bool]:
        """
        Run fraud detection on a single application.
        Returns (anomaly_score, is_suspicious).
        """
        if self.fraud_model is None:
            raise RuntimeError("Fraud model not loaded")

        features_df = application_to_features(application)
        X = normalize_features(features_df, self.fraud_norm_params)
        X_tensor = torch.tensor(X, dtype=torch.float32).to(self.device)

        score = self.fraud_model.anomaly_score(X_tensor).cpu().item()
        is_suspicious = score > self.fraud_threshold

        return score, is_suspicious

    def get_model_status(self) -> dict:
        """Return status of all loaded models."""
        return {
            "models_loaded": self.models_loaded,
            "credit_risk": {
                "loaded": self.credit_risk_model is not None,
                "checkpoint": settings.credit_risk_checkpoint,
            },
            "fraud_detection": {
                "loaded": self.fraud_model is not None,
                "checkpoint": settings.fraud_checkpoint,
                "threshold": self.fraud_threshold,
            },
            "device": str(self.device),
        }
