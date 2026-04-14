"""PyTorch Credit Risk Classification Model."""
from __future__ import annotations

import torch
import torch.nn as nn

from backend.ml.data.preprocessing import NUM_FEATURES


class CreditRiskNet(nn.Module):
    """
    4-layer binary classifier for credit default prediction.

    Input:  8 normalized features
    Output: probability of default (0 = safe, 1 = will default)
    """

    def __init__(self, input_dim: int = NUM_FEATURES):
        super().__init__()
        self.network = nn.Sequential(
            nn.Linear(input_dim, 64),
            nn.BatchNorm1d(64),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(64, 32),
            nn.BatchNorm1d(32),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(32, 16),
            nn.ReLU(),
            nn.Linear(16, 1),
            nn.Sigmoid(),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.network(x)
