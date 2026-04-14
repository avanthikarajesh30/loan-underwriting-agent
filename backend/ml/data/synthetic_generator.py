"""
Synthetic Loan Application Data Generator

Generates realistic, correlated loan application data for training
credit risk and fraud detection models.
"""
from __future__ import annotations

import argparse
import os

import numpy as np
import pandas as pd


def generate_loan_data(n_samples: int = 10000, seed: int = 42) -> pd.DataFrame:
    """Generate synthetic loan application data with realistic correlations."""
    rng = np.random.default_rng(seed)

    # 1. Credit scores: truncated normal (mean 680, std 80)
    credit_scores = rng.normal(680, 80, n_samples).clip(300, 850).astype(int)

    # 2. Annual income: log-normal, positively correlated with credit score
    base_income = rng.lognormal(mean=10.9, sigma=0.6, size=n_samples)
    credit_income_factor = 1 + 0.3 * ((credit_scores - 300) / 550)
    annual_income = (base_income * credit_income_factor).clip(15000, 500000).round(2)

    # 3. Employment years: exponential, correlated with income
    employment_years = (
        rng.exponential(scale=5, size=n_samples)
        + 0.00002 * annual_income
        + rng.normal(0, 1, n_samples)
    ).clip(0, 40).round(1)

    # 4. DTI ratio: inversely correlated with credit score
    base_dti = rng.beta(2, 5, n_samples)
    credit_dti_factor = 1.5 - 0.8 * ((credit_scores - 300) / 550)
    debt_to_income = (base_dti * credit_dti_factor).clip(0.01, 0.95).round(4)

    # 5. Existing debts derived from DTI and income
    existing_debts = (debt_to_income * annual_income).round(2)

    # 6. Loan amount: correlated with income
    loan_income_ratio = rng.uniform(0.5, 5.0, n_samples)
    loan_amount = (annual_income * loan_income_ratio).clip(5000, 500000).round(2)

    # 7. Loan purpose
    purposes = rng.choice(
        ["purchase", "refinance", "personal"],
        size=n_samples,
        p=[0.45, 0.30, 0.25],
    )

    # 8. Property value (None for personal loans)
    ltv_ratios = rng.uniform(0.60, 0.95, n_samples)
    property_value = np.where(
        purposes != "personal",
        (loan_amount / ltv_ratios).round(2),
        np.nan,
    )

    # 9. Payment history delinquencies: Poisson, inversely correlated with credit
    delinquency_rate = np.maximum(0.05, 3.0 - 3.5 * ((credit_scores - 300) / 550))
    delinquencies = rng.poisson(lam=delinquency_rate).clip(0, 20)

    # 10. Generate default labels using logistic function
    z = (
        -3.0
        + 2.5 * ((700 - credit_scores) / 550)
        + 1.5 * (debt_to_income - 0.3)
        + 1.0 * (delinquencies / 5.0)
        - 0.8 * (np.log(annual_income + 1) - 11) / 2
        - 0.5 * (employment_years / 10.0)
        + rng.normal(0, 0.5, n_samples)
    )
    default_probability = 1 / (1 + np.exp(-z))
    defaulted = (rng.random(n_samples) < default_probability).astype(int)

    # 11. Inject fraud cases (3-5% of records)
    n_fraud = int(n_samples * rng.uniform(0.03, 0.05))
    fraud_indices = rng.choice(n_samples, size=n_fraud, replace=False)
    is_fraud = np.zeros(n_samples, dtype=int)
    is_fraud[fraud_indices] = 1

    # Perturb fraud records: high income with low employment, inconsistent patterns
    annual_income[fraud_indices] *= rng.uniform(2.0, 4.0, n_fraud)
    employment_years[fraud_indices] = rng.uniform(0, 1.5, n_fraud).round(1)
    credit_scores[fraud_indices] = rng.integers(720, 850, n_fraud)
    delinquencies[fraud_indices] = 0

    # 12. Generate fake names and SSN last4
    applicant_names = [f"Applicant_{i:05d}" for i in range(n_samples)]
    ssn_last4 = [f"{rng.integers(1000, 9999):04d}" for _ in range(n_samples)]

    df = pd.DataFrame({
        "applicant_name": applicant_names,
        "ssn_last4": ssn_last4,
        "annual_income": annual_income.round(2),
        "employment_years": employment_years,
        "credit_score": credit_scores,
        "debt_to_income": debt_to_income,
        "loan_amount": loan_amount,
        "loan_purpose": purposes,
        "property_value": property_value,
        "existing_debts": existing_debts.round(2),
        "payment_history_delinquencies": delinquencies,
        "defaulted": defaulted,
        "is_fraud": is_fraud,
    })

    return df


def split_data(
    df: pd.DataFrame,
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    seed: int = 42,
) -> tuple:
    """Split data into train/val/test sets."""
    rng = np.random.default_rng(seed)
    indices = rng.permutation(len(df))

    n_train = int(len(df) * train_ratio)
    n_val = int(len(df) * val_ratio)

    train_df = df.iloc[indices[:n_train]].reset_index(drop=True)
    val_df = df.iloc[indices[n_train : n_train + n_val]].reset_index(drop=True)
    test_df = df.iloc[indices[n_train + n_val :]].reset_index(drop=True)

    return train_df, val_df, test_df


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic loan data")
    parser.add_argument("--output", type=str, default="data/", help="Output directory")
    parser.add_argument("--n-samples", type=int, default=10000, help="Number of samples")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    args = parser.parse_args()

    os.makedirs(args.output, exist_ok=True)

    print(f"Generating {args.n_samples} synthetic loan applications...")
    df = generate_loan_data(n_samples=args.n_samples, seed=args.seed)

    full_path = os.path.join(args.output, "loan_applications.csv")
    df.to_csv(full_path, index=False)
    print(f"  Full dataset saved to {full_path}")
    print(f"  Default rate: {df['defaulted'].mean():.2%}")
    print(f"  Fraud rate:   {df['is_fraud'].mean():.2%}")

    train_df, val_df, test_df = split_data(df, seed=args.seed)
    for name, split_df in [("train", train_df), ("val", val_df), ("test", test_df)]:
        path = os.path.join(args.output, f"{name}.csv")
        split_df.to_csv(path, index=False)
        print(f"  {name}: {len(split_df)} rows -> {path}")

    print("Done!")


if __name__ == "__main__":
    main()
