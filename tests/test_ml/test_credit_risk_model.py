"""Tests for the Credit Risk PyTorch model."""
from __future__ import annotations

import torch
from backend.ml.models.credit_risk_model import CreditRiskNet
from backend.ml.data.preprocessing import NUM_FEATURES


def test_model_output_shape():
    model = CreditRiskNet(input_dim=NUM_FEATURES)
    x = torch.randn(32, NUM_FEATURES)
    output = model(x)
    assert output.shape == (32, 1)


def test_model_output_range():
    model = CreditRiskNet(input_dim=NUM_FEATURES)
    model.eval()
    x = torch.randn(100, NUM_FEATURES)
    with torch.no_grad():
        output = model(x)
    assert (output >= 0).all()
    assert (output <= 1).all()


def test_model_single_sample():
    model = CreditRiskNet(input_dim=NUM_FEATURES)
    model.eval()
    x = torch.randn(1, NUM_FEATURES)
    with torch.no_grad():
        output = model(x)
    assert output.shape == (1, 1)
    assert 0 <= output.item() <= 1
