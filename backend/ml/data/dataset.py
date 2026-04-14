"""PyTorch Dataset for loan application data."""
from __future__ import annotations

import numpy as np
import torch
from torch.utils.data import Dataset


class LoanDataset(Dataset):
    """Dataset for credit risk model (features + binary label)."""

    def __init__(self, features: np.ndarray, labels: np.ndarray):
        self.features = torch.tensor(features, dtype=torch.float32)
        self.labels = torch.tensor(labels, dtype=torch.float32).unsqueeze(1)

    def __len__(self) -> int:
        return len(self.features)

    def __getitem__(self, idx: int):
        return self.features[idx], self.labels[idx]


class AutoencoderDataset(Dataset):
    """Dataset for fraud autoencoder (features only, no labels)."""

    def __init__(self, features: np.ndarray):
        self.features = torch.tensor(features, dtype=torch.float32)

    def __len__(self) -> int:
        return len(self.features)

    def __getitem__(self, idx: int):
        return self.features[idx]
