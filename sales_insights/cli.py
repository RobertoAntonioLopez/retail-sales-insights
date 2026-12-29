"""Command-line entry point for the sales reporting pipeline."""

import argparse
import json
from pathlib import Path

import pandas as pd

from sales_insights.analysis import build_reports, calculate_kpis
from sales_insights.cleaning import clean_orders, read_orders
from sales_insights.reporting import save_chart


def run(input_path: Path, output_dir: Path) -> dict:
    raw = read_orders(input_path)
    cleaned = clean_orders(raw)
    output_dir.mkdir(parents=True, exist_ok=True)
    cleaned.rejected.to_csv(output_dir / "rejected_orders.csv", index=False)

    if cleaned.orders.empty:
        raise ValueError("No valid orders remain. See rejected_orders.csv for details.")

    reports = build_reports(cleaned.orders)
    kpis = calculate_kpis(cleaned.orders)
    summary = {
        "input_rows": len(raw),
        "accepted_rows": len(cleaned.orders),
        "rejected_rows": len(cleaned.rejected),
        **kpis,
    }

    cleaned.orders.to_csv(
        output_dir / "clean_orders.csv", index=False, float_format="%.2f"
    )
    for name, report in reports.items():
        report.to_csv(output_dir / f"{name}.csv", index=False, float_format="%.2f")

    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    save_chart(reports, output_dir / "sales_overview.png")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate retail sales reports.")
    parser.add_argument("--input", type=Path, default=Path("data/orders.csv"))
    parser.add_argument("--output", type=Path, default=Path("output"))
    args = parser.parse_args()

    try:
        summary = run(args.input, args.output)
    except (OSError, ValueError, pd.errors.ParserError) as exc:
        parser.exit(2, f"error: {exc}\n")

    print(
        f"Processed {summary['input_rows']} rows: "
        f"{summary['accepted_rows']} accepted, "
        f"{summary['rejected_rows']} rejected."
    )
    print(f"Net revenue: ${summary['net_revenue']:,.2f}")
    print(f"Reports saved to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
