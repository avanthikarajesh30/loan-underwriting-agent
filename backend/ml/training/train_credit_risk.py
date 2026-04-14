"""Training script for the Credit Risk model."""
from __future__ import annotations

import argparse
import json
import os

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from sklearn.metrics import roc_auc_score
import yaml

from backend.ml.models.credit_risk_model import CreditRiskNet
from backend.ml.data.preprocessing import (
    extract_features,
    compute_normalization_params,
    normalize_features,
)
from backend.ml.data.dataset import LoanDataset


def train_epoch(model, dataloader, criterion, optimizer, device):
    model.train()
    total_loss = 0.0
    for features, labels in dataloader:
        features, labels = features.to(device), labels.to(device)
        optimizer.zero_grad()
        outputs = model(features)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()
        total_loss += loss.item() * features.size(0)
    return total_loss / len(dataloader.dataset)


def evaluate(model, dataloader, criterion, device):
    model.eval()
    total_loss = 0.0
    all_preds = []
    all_labels = []
    with torch.no_grad():
        for features, labels in dataloader:
            features, labels = features.to(device), labels.to(device)
            outputs = model(features)
            loss = criterion(outputs, labels)
            total_loss += loss.item() * features.size(0)
            all_preds.extend(outputs.cpu().numpy().flatten())
            all_labels.extend(labels.cpu().numpy().flatten())
    avg_loss = total_loss / len(dataloader.dataset)
    auc = roc_auc_score(all_labels, all_preds)
    return avg_loss, auc


def main():
    parser = argparse.ArgumentParser(description="Train Credit Risk Model")
    parser.add_argument("--config", type=str, required=True, help="Path to config YAML")
    args = parser.parse_args()

    with open(args.config) as f:
        config = yaml.safe_load(f)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    # Load data
    train_df = pd.read_csv(config["data"]["train_path"])
    val_df = pd.read_csv(config["data"]["val_path"])

    # Extract and normalize features
    train_features = extract_features(train_df)
    val_features = extract_features(val_df)

    norm_params = compute_normalization_params(train_features)
    train_X = normalize_features(train_features, norm_params)
    val_X = normalize_features(val_features, norm_params)

    train_y = train_df["defaulted"].values.astype(np.float32)
    val_y = val_df["defaulted"].values.astype(np.float32)

    # Create datasets and loaders
    train_dataset = LoanDataset(train_X, train_y)
    val_dataset = LoanDataset(val_X, val_y)

    batch_size = config["training"]["batch_size"]
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)

    # Initialize model
    model = CreditRiskNet(input_dim=config["model"]["input_dim"]).to(device)
    criterion = nn.BCELoss()
    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=config["training"]["learning_rate"],
        weight_decay=config["training"]["weight_decay"],
    )

    # Training loop with early stopping
    best_auc = 0.0
    patience = config["training"]["patience"]
    patience_counter = 0
    history = {"train_loss": [], "val_loss": [], "val_auc": []}

    print(f"\nTraining for up to {config['training']['epochs']} epochs...")
    for epoch in range(config["training"]["epochs"]):
        train_loss = train_epoch(model, train_loader, criterion, optimizer, device)
        val_loss, val_auc = evaluate(model, val_loader, criterion, device)

        history["train_loss"].append(train_loss)
        history["val_loss"].append(val_loss)
        history["val_auc"].append(val_auc)

        print(
            f"  Epoch {epoch+1:3d} | "
            f"Train Loss: {train_loss:.4f} | "
            f"Val Loss: {val_loss:.4f} | "
            f"Val AUC: {val_auc:.4f}"
        )

        if val_auc > best_auc:
            best_auc = val_auc
            patience_counter = 0
            # Save best model
            os.makedirs(os.path.dirname(config["output"]["checkpoint_path"]), exist_ok=True)
            torch.save(model.state_dict(), config["output"]["checkpoint_path"])
            print(f"    -> New best AUC: {best_auc:.4f}, model saved.")
        else:
            patience_counter += 1
            if patience_counter >= patience:
                print(f"\n  Early stopping at epoch {epoch+1} (patience={patience})")
                break

    # Save metrics and normalization params
    metrics = {
        "best_val_auc": best_auc,
        "final_epoch": epoch + 1,
        "history": history,
    }
    with open(config["output"]["metrics_path"], "w") as f:
        json.dump(metrics, f, indent=2)

    with open(config["output"]["normalization_path"], "w") as f:
        json.dump(norm_params, f, indent=2)

    print(f"\nTraining complete! Best Val AUC: {best_auc:.4f}")
    print(f"Checkpoint: {config['output']['checkpoint_path']}")
    print(f"Metrics:    {config['output']['metrics_path']}")


if __name__ == "__main__":
    main()
