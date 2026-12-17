"""Core data validation and reporting logic for OpsCheck.

This module is deliberately independent of Streamlit so the main checks
can be tested and reused in a command-line or scheduled workflow.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import pandas as pd

REQUIRED_COLUMNS = [
    "order_id",
    "order_date",
    "region",
    "category",
    "quantity",
    "unit_price",
    "discount_pct",
    "total_amount",
    "payment_status",
    "delivery_status",
]

VALID_PAYMENT_STATUSES = {"Paid", "Pending", "Failed", "Refunded"}
VALID_DELIVERY_STATUSES = {"Delivered", "In Transit", "Cancelled", "Processing"}


@dataclass
class ValidationResult:
    clean_data: pd.DataFrame
    flagged_data: pd.DataFrame
    issue_summary: pd.DataFrame


def load_csv(file_or_path) -> pd.DataFrame:
    """Load a CSV and confirm that all expected columns are present."""
    data = pd.read_csv(file_or_path)
    missing = [column for column in REQUIRED_COLUMNS if column not in data.columns]
    if missing:
        raise ValueError("Missing required column(s): " + ", ".join(missing))
    return data[REQUIRED_COLUMNS].copy()


def validate_data(data: pd.DataFrame) -> ValidationResult:
    """Validate rows and separate accepted records from records with issues.

    A row can have more than one issue. A record is accepted only when it
    passes every rule. No personal/contact information is used in this demo.
    """
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in data.columns]
    if missing_columns:
        raise ValueError("Missing required column(s): " + ", ".join(missing_columns))

    df = data[REQUIRED_COLUMNS].copy().reset_index(drop=True)
    original_index = df.index
    issues: dict[str, pd.Series] = {}

    # Text and required-field checks.
    for column in ["order_id", "order_date", "region", "category", "payment_status", "delivery_status"]:
        df[column] = df[column].astype("string").str.strip()
        issues[f"Missing {column.replace('_', ' ')}"] = df[column].isna() | df[column].eq("")

    # Duplicate identifiers: flag every row that shares an order ID.
    valid_id = df["order_id"].notna() & df["order_id"].ne("")
    issues["Duplicate order ID"] = valid_id & df["order_id"].duplicated(keep=False)

    # Numeric checks. Coerce invalid numeric strings to NaN so they can be flagged.
    for column in ["quantity", "unit_price", "discount_pct", "total_amount"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    issues["Invalid quantity"] = df["quantity"].isna() | (df["quantity"] <= 0)
    issues["Invalid unit price"] = df["unit_price"].isna() | (df["unit_price"] <= 0)
    issues["Invalid discount"] = df["discount_pct"].isna() | (df["discount_pct"] < 0) | (df["discount_pct"] > 100)
    issues["Invalid total amount"] = df["total_amount"].isna() | (df["total_amount"] < 0)

    # Date and category checks.
    parsed_dates = pd.to_datetime(df["order_date"], errors="coerce")
    issues["Invalid order date"] = parsed_dates.isna()
    issues["Invalid payment status"] = ~df["payment_status"].isin(VALID_PAYMENT_STATUSES)
    issues["Invalid delivery status"] = ~df["delivery_status"].isin(VALID_DELIVERY_STATUSES)

    # Compare entered totals against the expected value, allowing 1 paisa rounding tolerance.
    expected_total = df["quantity"] * df["unit_price"] * (1 - df["discount_pct"] / 100)
    issues["Total amount mismatch"] = (
        expected_total.notna()
        & df["total_amount"].notna()
        & ((expected_total - df["total_amount"]).abs() > 0.01)
    )

    issue_matrix = pd.DataFrame(issues, index=original_index).fillna(False).astype(bool)
    row_issue_count = issue_matrix.sum(axis=1)
    df["issue_count"] = row_issue_count
    df["issues"] = issue_matrix.apply(
        lambda row: "; ".join(row.index[row].tolist()), axis=1
    )

    flagged_mask = row_issue_count > 0
    clean_data = df.loc[~flagged_mask].copy()
    flagged_data = df.loc[flagged_mask].copy()

    summary = pd.DataFrame(
        {
            "issue_type": issue_matrix.columns,
            "records_affected": [int(issue_matrix[column].sum()) for column in issue_matrix.columns],
        }
    ).query("records_affected > 0").sort_values("records_affected", ascending=False)

    # Keep the parsed date available for downstream metrics while preserving the source text.
    clean_data["order_date_parsed"] = pd.to_datetime(clean_data["order_date"], errors="coerce")
    flagged_data["order_date_parsed"] = pd.to_datetime(flagged_data["order_date"], errors="coerce")

    return ValidationResult(clean_data, flagged_data, summary.reset_index(drop=True))


def build_business_summary(clean_data: pd.DataFrame) -> dict:
    """Calculate simple business KPIs from accepted records only."""
    if clean_data.empty:
        return {
            "accepted_orders": 0,
            "paid_revenue": 0.0,
            "paid_orders": 0,
            "pending_orders": 0,
            "failed_orders": 0,
            "average_paid_order_value": 0.0,
        }

    paid = clean_data[clean_data["payment_status"].eq("Paid")]
    return {
        "accepted_orders": int(len(clean_data)),
        "paid_revenue": float(paid["total_amount"].sum()),
        "paid_orders": int(clean_data["payment_status"].eq("Paid").sum()),
        "pending_orders": int(clean_data["payment_status"].eq("Pending").sum()),
        "failed_orders": int(clean_data["payment_status"].eq("Failed").sum()),
        "average_paid_order_value": float(paid["total_amount"].mean()) if not paid.empty else 0.0,
    }


def make_download_csv(data: pd.DataFrame) -> bytes:
    """Return a dataframe as downloadable UTF-8 CSV bytes."""
    export = data.drop(columns=["order_date_parsed"], errors="ignore")
    return export.to_csv(index=False).encode("utf-8")
