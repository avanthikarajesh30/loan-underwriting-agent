"""Feature engineering and normalization for loan data."""
from __future__ import annotations

from typing import Dict, Tuple

import numpy as np
import pandas as pd


# Feature columns used by both models
FEATURE_COLUMNS = [
    "credit_score",
    "debt_to_income",
    "annual_income",
    "employment_years",
    "loan_amount",
    "ltv_ratio",
    "payment_history_delinquencies",
    "existing_debts",
]

NUM_FEATURES = len(FEATURE_COLUMNS)


def compute_ltv(df: pd.DataFrame) -> pd.Series:
    """Compute Loan-to-Value ratio. Defaults to 0.8 for personal loans."""
    ltv = df["loan_amount"] / df["property_value"]
    ltv = ltv.fillna(0.8)  # personal loans have no property
    return ltv.clip(0.0, 2.0)


def extract_features(df: pd.DataFrame) -> pd.DataFrame:
    """Extract the 8 model features from raw application data."""
    features = pd.DataFrame()
    features["credit_score"] = df["credit_score"].astype(float)
    features["debt_to_income"] = df["debt_to_income"].astype(float)
    features["annual_income"] = df["annual_income"].astype(float)
    features["employment_years"] = df["employment_years"].astype(float)
    features["loan_amount"] = df["loan_amount"].astype(float)
    features["ltv_ratio"] = compute_ltv(df)
    features["payment_history_delinquencies"] = df["payment_history_delinquencies"].astype(float)
    features["existing_debts"] = df["existing_debts"].astype(float)
    return features


def compute_normalization_params(features: pd.DataFrame) -> Dict[str, Tuple[float, float]]:
    """Compute mean and std for each feature column."""
    params = {}
    for col in FEATURE_COLUMNS:
        mean = features[col].mean()
        std = features[col].std()
        if std < 1e-8:
            std = 1.0
        params[col] = (float(mean), float(std))
    return params


def normalize_features(
    features: pd.DataFrame,
    params: Dict[str, Tuple[float, float]],
) -> np.ndarray:
    """Z-score normalize features using precomputed params."""
    result = np.zeros((len(features), len(FEATURE_COLUMNS)), dtype=np.float32)
    for i, col in enumerate(FEATURE_COLUMNS):
        mean, std = params[col]
        result[:, i] = (features[col].values - mean) / std
    return result


def application_to_features(application: dict) -> pd.DataFrame:
    """Convert a single application dict to a features DataFrame."""
    df = pd.DataFrame([application])
    return extract_features(df)
