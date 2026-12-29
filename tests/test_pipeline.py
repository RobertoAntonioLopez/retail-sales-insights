import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from sales_insights.cli import run
from tests.test_cleaning import order


class PipelineTests(unittest.TestCase):
    def test_pipeline_writes_reports_and_rejection_audit(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "orders.csv"
            destination = root / "reports"
            pd.DataFrame([order(), order(order_id="B", quantity=0)]).to_csv(
                source, index=False
            )

            result = run(source, destination)
            self.assertEqual(result["accepted_rows"], 1)
            self.assertEqual(result["rejected_rows"], 1)
            self.assertEqual(result["net_revenue"], 81.0)
            self.assertEqual(
                json.loads((destination / "summary.json").read_text()), result
            )
            self.assertEqual(
                set(path.name for path in destination.iterdir()),
                {
                    "clean_orders.csv", "rejected_orders.csv", "monthly_sales.csv",
                    "category_sales.csv", "region_sales.csv", "summary.json",
                    "sales_overview.png",
                },
            )
            self.assertGreater((destination / "sales_overview.png").stat().st_size, 0)

    def test_no_valid_rows_preserves_audit_and_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "orders.csv"
            pd.DataFrame([order(quantity=0)]).to_csv(source, index=False)

            with self.assertRaisesRegex(ValueError, "No valid orders"):
                run(source, root / "reports")

            self.assertTrue((root / "reports" / "rejected_orders.csv").exists())


if __name__ == "__main__":
    unittest.main()
