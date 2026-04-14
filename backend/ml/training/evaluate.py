"""Evaluate trained models on test data."""
from __future__ import annotations

import argparse
import json

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import (
    roc_auc_score,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
)

from backend.ml.models.credit_risk_model import CreditRiskNet
from backend.ml.models.fraud_detection_model import FraudAutoencoder
from backend.ml.data.preprocessing import extract_features, normalize_features


def evaluate_credit_risk(test_df: pd.DataFrame, device: torch.device):
    """Evaluate the credit risk model."""
    print("=" * 60)
    print("CREDIT RISK MODEL EVALUATION")
    print("=" * 60)

    # Load normalization params and model
    with open("backend/ml/checkpoints/credit_risk_norm_params.json") as f:
        norm_params = json.load(f)

    model = CreditRiskNet()
    model.load_state_dict(
        torch.load("backend/ml/checkpoints/credit_risk_best.pt", map_location=device)
    )
    model.to(device)
    model.eval()

    # Prepare data
    features = extract_features(test_df)
    X = normalize_features(features, norm_params)
    y_true = test_df["defaulted"].values

    # Predict
    with torch.no_grad():
        X_tensor = torch.tensor(X, dtype=torch.float32).to(device)
        y_prob = model(X_tensor).cpu().numpy().flatten()

    y_pred = (y_prob >= 0.5).astype(int)

    # Metrics
    print(f"\nAUC-ROC:    {roc_auc_score(y_true, y_prob):.4f}")
    print(f"Accuracy:   {accuracy_score(y_true, y_pred):.4f}")
    print(f"Precision:  {precision_score(y_true, y_pred):.4f}")
    print(f"Recall:     {recall_score(y_true, y_pred):.4f}")
    print(f"F1 Score:   {f1_score(y_true, y_pred):.4f}")
    print(f"\nConfusion Matrix:\n{confusion_matrix(y_true, y_pred)}")
    print(f"\n{classification_report(y_true, y_pred, target_names=['No Default', 'Default'])}")


def evaluate_fraud_detection(test_df: pd.DataFrame, device: torch.device):
    """Evaluate the fraud detection model."""
    print("=" * 60)
    print("FRAUD DETECTION MODEL EVALUATION")
    print("=" * 60)

    # Load normalization params, model, and threshold
    with open("backend/ml/checkpoints/fraud_norm_params.json") as f:
        norm_params = json.load(f)
    with open("backend/ml/checkpoints/fraud_threshold.json") as f:
        threshold_data = json.load(f)

    threshold = threshold_data["threshold"]

    model = FraudAutoencoder()
    model.load_state_dict(
        torch.load("backend/ml/checkpoints/fraud_autoencoder_best.pt", map_location=device)
    )
    model.to(device)
    model.eval()

    # Prepare data
    features = extract_features(test_df)
    X = normalize_features(features, norm_params)
    y_true = test_df["is_fraud"].values

    # Predict
    X_tensor = torch.tensor(X, dtype=torch.float32).to(device)
    scores = model.anomaly_score(X_tensor).cpu().numpy()
    y_pred = (scores > threshold).astype(int)

    print(f"\nThreshold:  {threshold:.6f}")
    print(f"AUC-ROC:    {roc_auc_score(y_true, scores):.4f}")
    print(f"Accuracy:   {accuracy_score(y_true, y_pred):.4f}")
    print(f"Precision:  {precision_score(y_true, y_pred, zero_division=0):.4f}")
    print(f"Recall:     {recall_score(y_true, y_pred, zero_division=0):.4f}")
    print(f"F1 Score:   {f1_score(y_true, y_pred, zero_division=0):.4f}")
    print(f"\nConfusion Matrix:\n{confusion_matrix(y_true, y_pred)}")
    print(f"\n{classification_report(y_true, y_pred, target_names=['Legitimate', 'Fraud'], zero_division=0)}")

    # Score distribution
    legit_scores = scores[y_true == 0]
    fraud_scores = scores[y_true == 1]
    print(f"\nScore Distribution:")
    print(f"  Legitimate: mean={np.mean(legit_scores):.6f}, std={np.std(legit_scores):.6f}")
    if len(fraud_scores) > 0:
        print(f"  Fraud:      mean={np.mean(fraud_scores):.6f}, std={np.std(fraud_scores):.6f}")


def main():
    parser = argparse.ArgumentParser(description="Evaluate trained models")
    parser.add_argument("--data", type=str, default="data/test.csv", help="Test data path")
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    test_df = pd.read_csv(args.data)
    print(f"Test set: {len(test_df)} samples\n")

    evaluate_credit_risk(test_df, device)
    print()
    evaluate_fraud_detection(test_df, device)


if __name__ == "__main__":
    main()
