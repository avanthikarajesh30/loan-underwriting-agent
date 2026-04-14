"""Training script for the Fraud Detection Autoencoder."""
from __future__ import annotations

import argparse
import json
import os

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
import yaml

from backend.ml.models.fraud_detection_model import FraudAutoencoder
from backend.ml.data.preprocessing import (
    extract_features,
    compute_normalization_params,
    normalize_features,
)
from backend.ml.data.dataset import AutoencoderDataset


def train_epoch(model, dataloader, criterion, optimizer, device):
    model.train()
    total_loss = 0.0
    for features in dataloader:
        features = features.to(device)
        optimizer.zero_grad()
        reconstructed, _ = model(features)
        loss = criterion(reconstructed, features)
        loss.backward()
        optimizer.step()
        total_loss += loss.item() * features.size(0)
    return total_loss / len(dataloader.dataset)


def evaluate(model, dataloader, criterion, device):
    model.eval()
    total_loss = 0.0
    with torch.no_grad():
        for features in dataloader:
            features = features.to(device)
            reconstructed, _ = model(features)
            loss = criterion(reconstructed, features)
            total_loss += loss.item() * features.size(0)
    return total_loss / len(dataloader.dataset)


def main():
    parser = argparse.ArgumentParser(description="Train Fraud Detection Autoencoder")
    parser.add_argument("--config", type=str, required=True, help="Path to config YAML")
    args = parser.parse_args()

    with open(args.config) as f:
        config = yaml.safe_load(f)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    # Load data — train only on NON-FRAUD samples
    train_df = pd.read_csv(config["data"]["train_path"])
    val_df = pd.read_csv(config["data"]["val_path"])

    train_legit = train_df[train_df["is_fraud"] == 0]
    val_legit = val_df[val_df["is_fraud"] == 0]
    print(f"Training on {len(train_legit)} legitimate samples (excluded {len(train_df) - len(train_legit)} fraud)")

    # Extract and normalize features
    train_features = extract_features(train_legit)
    val_features = extract_features(val_legit)

    norm_params = compute_normalization_params(train_features)
    train_X = normalize_features(train_features, norm_params)
    val_X = normalize_features(val_features, norm_params)

    # Create datasets and loaders
    train_dataset = AutoencoderDataset(train_X)
    val_dataset = AutoencoderDataset(val_X)

    batch_size = config["training"]["batch_size"]
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)

    # Initialize model
    model = FraudAutoencoder(
        input_dim=config["model"]["input_dim"],
        bottleneck_dim=config["model"]["bottleneck_dim"],
    ).to(device)
    criterion = nn.MSELoss()
    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=config["training"]["learning_rate"],
        weight_decay=config["training"]["weight_decay"],
    )

    # Training loop with early stopping
    best_val_loss = float("inf")
    patience = config["training"]["patience"]
    patience_counter = 0
    history = {"train_loss": [], "val_loss": []}

    print(f"\nTraining for up to {config['training']['epochs']} epochs...")
    for epoch in range(config["training"]["epochs"]):
        train_loss = train_epoch(model, train_loader, criterion, optimizer, device)
        val_loss = evaluate(model, val_loader, criterion, device)

        history["train_loss"].append(train_loss)
        history["val_loss"].append(val_loss)

        print(
            f"  Epoch {epoch+1:3d} | "
            f"Train Loss: {train_loss:.6f} | "
            f"Val Loss: {val_loss:.6f}"
        )

        if val_loss < best_val_loss:
            best_val_loss = val_loss
            patience_counter = 0
            os.makedirs(os.path.dirname(config["output"]["checkpoint_path"]), exist_ok=True)
            torch.save(model.state_dict(), config["output"]["checkpoint_path"])
            print(f"    -> New best val loss: {best_val_loss:.6f}, model saved.")
        else:
            patience_counter += 1
            if patience_counter >= patience:
                print(f"\n  Early stopping at epoch {epoch+1}")
                break

    # Compute fraud detection threshold (95th percentile of reconstruction error on validation set)
    model.load_state_dict(torch.load(config["output"]["checkpoint_path"], map_location=device))
    model.eval()

    all_val_features = torch.tensor(val_X, dtype=torch.float32).to(device)
    scores = model.anomaly_score(all_val_features).cpu().numpy()
    threshold = float(np.percentile(scores, 95))

    threshold_data = {
        "threshold": threshold,
        "mean_score": float(np.mean(scores)),
        "std_score": float(np.std(scores)),
        "p95_score": threshold,
        "p99_score": float(np.percentile(scores, 99)),
    }
    with open(config["output"]["threshold_path"], "w") as f:
        json.dump(threshold_data, f, indent=2)

    # Save metrics and normalization params
    metrics = {
        "best_val_loss": best_val_loss,
        "final_epoch": epoch + 1,
        "threshold": threshold,
        "history": history,
    }
    with open(config["output"]["metrics_path"], "w") as f:
        json.dump(metrics, f, indent=2)

    with open(config["output"]["normalization_path"], "w") as f:
        json.dump(norm_params, f, indent=2)

    print(f"\nTraining complete! Best Val Loss: {best_val_loss:.6f}")
    print(f"Fraud threshold (p95): {threshold:.6f}")
    print(f"Checkpoint: {config['output']['checkpoint_path']}")


if __name__ == "__main__":
    main()
