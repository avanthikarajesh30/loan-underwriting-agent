"""Tests for synthetic data generation."""
from __future__ import annotations

import numpy as np
from backend.ml.data.synthetic_generator import generate_loan_data, split_data


def test_generate_loan_data_shape():
    df = generate_loan_data(n_samples=100, seed=42)
    assert len(df) == 100
    assert "credit_score" in df.columns
    assert "defaulted" in df.columns
    assert "is_fraud" in df.columns


def test_generate_loan_data_ranges():
    df = generate_loan_data(n_samples=1000, seed=42)
    assert df["credit_score"].between(300, 850).all()
    assert df["debt_to_income"].between(0, 1).all()
    assert (df["annual_income"] > 0).all()
    assert df["defaulted"].isin([0, 1]).all()
    assert df["is_fraud"].isin([0, 1]).all()


def test_generate_loan_data_fraud_rate():
    df = generate_loan_data(n_samples=10000, seed=42)
    fraud_rate = df["is_fraud"].mean()
    assert 0.02 < fraud_rate < 0.06  # 3-5% expected


def test_split_data_ratios():
    df = generate_loan_data(n_samples=1000, seed=42)
    train, val, test = split_data(df)
    assert len(train) == 700
    assert len(val) == 150
    assert len(test) == 150


def test_generate_deterministic():
    df1 = generate_loan_data(n_samples=100, seed=42)
    df2 = generate_loan_data(n_samples=100, seed=42)
    assert df1.equals(df2)
