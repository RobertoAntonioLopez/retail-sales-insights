"""Normalize order exports and retain rejected rows for review."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

COLUMNS = (
    "order_id", "order_date", "region", "category", "product",
    "quantity", "unit_price", "discount_pct",
)
TEXT_COLUMNS = ("order_id", "region", "category", "product")


@dataclass(frozen=True)
class CleaningResult:
    orders: pd.DataFrame
    rejected: pd.DataFrame


def read_orders(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype="string", keep_default_na=False)


def clean_orders(raw: pd.DataFrame) -> CleaningResult:
    missing = set(COLUMNS) - set(raw.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")

    original = raw.loc[:, list(COLUMNS)].reset_index(drop=True)
    orders = original.copy()
    reasons = pd.Series("", index=orders.index, dtype="string")

    def flag(mask: pd.Series, reason: str) -> None:
        # Record the first failure so each input row is accounted for once.
        reasons.loc[mask.fillna(False) & reasons.eq("")] = reason

    for column in TEXT_COLUMNS:
        orders[column] = orders[column].astype("string").str.strip()

    orders["order_id"] = orders["order_id"].str.upper()
    orders["region"] = orders["region"].str.title()
    orders["category"] = orders["category"].str.title()

    missing_text = orders[list(TEXT_COLUMNS)].fillna("").eq("").any(axis=1)
    flag(missing_text, "missing_required_text")

    orders["order_date"] = pd.to_datetime(
        orders["order_date"], format="%Y-%m-%d", errors="coerce"
    )
    flag(orders["order_date"].isna(), "invalid_date")

    for column in ("quantity", "unit_price", "discount_pct"):
        orders[column] = pd.to_numeric(orders[column], errors="coerce")

    quantity = orders["quantity"]
    valid_quantity = np.isfinite(quantity) & quantity.gt(0) & quantity.mod(1).eq(0)
    flag(~valid_quantity.fillna(False), "invalid_quantity")

    price = orders["unit_price"]
    flag(~(np.isfinite(price) & price.gt(0)).fillna(False), "invalid_unit_price")

    discount = orders["discount_pct"]
    flag(~discount.between(0, 100).fillna(False), "invalid_discount")

    # Check valid, normalized rows before dropping exact duplicates. A
    # conflicting order ID is ambiguous, so quarantine every version.
    valid = orders.loc[reasons.eq("")]
    distinct = valid.drop_duplicates()
    conflicting_ids = distinct.loc[
        distinct.duplicated("order_id", keep=False), "order_id"
    ]
    flag(orders["order_id"].isin(conflicting_ids), "conflicting_order_id")

    valid = orders.loc[reasons.eq("")]
    duplicates = valid.index[valid.duplicated()]
    reasons.loc[duplicates] = "duplicate_order"

    accepted = orders.loc[reasons.eq("")].copy()
    accepted["quantity"] = accepted["quantity"].astype("int64")
    accepted["unit_price"] = accepted["unit_price"].astype("float64")
    accepted["discount_pct"] = accepted["discount_pct"].astype("float64")
    accepted["gross_revenue"] = (
        accepted["quantity"] * accepted["unit_price"]
    ).round(2)
    accepted["net_revenue"] = (
        accepted["gross_revenue"] * (1 - accepted["discount_pct"] / 100)
    ).round(2)

    rejected = original.loc[reasons.ne("")].copy()
    rejected.insert(0, "csv_row", rejected.index + 2)
    rejected["reason"] = reasons.loc[rejected.index]

    return CleaningResult(
        orders=accepted.sort_values(["order_date", "order_id"]).reset_index(drop=True),
        rejected=rejected.reset_index(drop=True),
    )
