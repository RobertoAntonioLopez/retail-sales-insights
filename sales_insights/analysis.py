"""Calculate sales metrics from validated orders."""

import pandas as pd

METRICS = ["orders", "units", "gross_revenue", "net_revenue"]


def summarize_by(orders: pd.DataFrame, dimension: str) -> pd.DataFrame:
    summary = orders.groupby(dimension, as_index=False).agg(
        orders=("order_id", "nunique"),
        units=("quantity", "sum"),
        gross_revenue=("gross_revenue", "sum"),
        net_revenue=("net_revenue", "sum"),
    )
    summary["net_revenue"] = summary["net_revenue"].round(2)
    summary["gross_revenue"] = summary["gross_revenue"].round(2)
    return summary[[dimension, *METRICS]]


def build_reports(orders: pd.DataFrame) -> dict[str, pd.DataFrame]:
    monthly = orders.assign(month=orders["order_date"].dt.strftime("%Y-%m"))
    return {
        "monthly_sales": summarize_by(monthly, "month").sort_values("month"),
        "category_sales": summarize_by(orders, "category").sort_values(
            ["net_revenue", "category"], ascending=[False, True]
        ),
        "region_sales": summarize_by(orders, "region").sort_values(
            ["net_revenue", "region"], ascending=[False, True]
        ),
    }


def calculate_kpis(orders: pd.DataFrame) -> dict[str, int | float]:
    count = orders["order_id"].nunique()
    revenue = round(float(orders["net_revenue"].sum()), 2)
    gross = round(float(orders["gross_revenue"].sum()), 2)

    return {
        "orders": int(count),
        "units": int(orders["quantity"].sum()),
        "gross_revenue": gross,
        "net_revenue": revenue,
        "discount_total": round(gross - revenue, 2),
        "average_order_value": round(revenue / count, 2) if count else 0.0,
    }
