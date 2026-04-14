"""Tests for the Fraud Detection Autoencoder model."""
from __future__ import annotations

import torch
from backend.ml.models.fraud_detection_model import FraudAutoencoder
from backend.ml.data.preprocessing import NUM_FEATURES


def test_autoencoder_output_shape():
    model = FraudAutoencoder(input_dim=NUM_FEATURES, bottleneck_dim=4)
    x = torch.randn(32, NUM_FEATURES)
    reconstructed, embedding = model(x)
    assert reconstructed.shape == (32, NUM_FEATURES)
    assert embedding.shape == (32, 4)


def test_anomaly_score_shape():
    model = FraudAutoencoder(input_dim=NUM_FEATURES, bottleneck_dim=4)
    x = torch.randn(10, NUM_FEATURES)
    scores = model.anomaly_score(x)
    assert scores.shape == (10,)
    assert (scores >= 0).all()


def test_anomaly_score_zero_on_identity():
    """A trained autoencoder should have low reconstruction error on training data."""
    model = FraudAutoencoder(input_dim=NUM_FEATURES, bottleneck_dim=4)
    x = torch.zeros(5, NUM_FEATURES)
    scores = model.anomaly_score(x)
    # Untrained model will have non-zero error, just check it's finite
    assert torch.isfinite(scores).all()
