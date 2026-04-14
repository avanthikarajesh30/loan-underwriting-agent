"""PyTorch Autoencoder for Fraud Detection via Anomaly Detection."""
from __future__ import annotations

from typing import Tuple

import torch
import torch.nn as nn

from backend.ml.data.preprocessing import NUM_FEATURES


class FraudAutoencoder(nn.Module):
    """
    Autoencoder trained on legitimate applications.
    High reconstruction error indicates potential fraud.

    Input:  8 normalized features
    Output: reconstructed features + bottleneck embedding
    """

    def __init__(self, input_dim: int = NUM_FEATURES, bottleneck_dim: int = 4):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 32),
            nn.ReLU(),
            nn.Linear(32, 16),
            nn.ReLU(),
            nn.Linear(16, bottleneck_dim),
        )
        self.decoder = nn.Sequential(
            nn.Linear(bottleneck_dim, 16),
            nn.ReLU(),
            nn.Linear(16, 32),
            nn.ReLU(),
            nn.Linear(32, input_dim),
        )

    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        embedding = self.encoder(x)
        reconstructed = self.decoder(embedding)
        return reconstructed, embedding

    def anomaly_score(self, x: torch.Tensor) -> torch.Tensor:
        """Compute per-sample reconstruction error (MSE)."""
        self.eval()
        with torch.no_grad():
            reconstructed, _ = self.forward(x)
            mse = torch.mean((x - reconstructed) ** 2, dim=1)
        return mse
