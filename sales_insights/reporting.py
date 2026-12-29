"""Export a compact sales chart for sharing."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter


def save_chart(reports: dict[str, pd.DataFrame], destination: Path) -> None:
    monthly = reports["monthly_sales"]
    categories = reports["category_sales"].sort_values("net_revenue")
    fig, (trend, mix) = plt.subplots(
        1, 2, figsize=(10, 3.6), gridspec_kw={"width_ratios": [1.5, 1]},
        layout="constrained",
    )
    fig.suptitle("Retail sales | Net revenue", fontsize=15, fontweight="bold")

    months = pd.to_datetime(monthly["month"], format="%Y-%m").dt.strftime("%b %y")
    trend.bar(months, monthly["net_revenue"], color="#167D91", width=0.65)
    trend.set_title("Monthly performance", loc="left")
    trend.tick_params(axis="x", labelrotation=35)

    bars = mix.barh(categories["category"], categories["net_revenue"], color="#167D91")
    mix.bar_label(bars, fmt=lambda value: f"${value:,.0f}", padding=4, fontsize=9)
    mix.set_title("Revenue by category", loc="left")
    mix.set_xlim(0, max(categories["net_revenue"].max() * 1.27, 1))

    currency = FuncFormatter(lambda amount, _: f"${amount:,.0f}")
    trend.yaxis.set_major_formatter(currency)
    mix.xaxis.set_major_formatter(currency)

    for axis, grid_axis in ((trend, "y"), (mix, "x")):
        axis.set_axisbelow(True)
        axis.grid(axis=grid_axis, alpha=0.22)
        axis.spines[["top", "right"]].set_visible(False)

    try:
        fig.savefig(destination, dpi=135, bbox_inches="tight", facecolor="white")
    finally:
        plt.close(fig)
