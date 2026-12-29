import unittest

import pandas as pd

from sales_insights.analysis import build_reports, calculate_kpis
from sales_insights.cleaning import clean_orders
from tests.test_cleaning import order


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        raw = pd.DataFrame([
            order(order_id="A", quantity=2),
            order(order_id="B", order_date="2026-02-01", region="South",
                  category="Home", quantity=1, unit_price=20, discount_pct=0),
            order(order_id="C", order_date="2026-02-15", quantity=1),
        ])
        self.orders = clean_orders(raw).orders

    def test_kpis_reconcile_with_order_totals(self):
        metrics = calculate_kpis(self.orders)
        self.assertEqual(metrics["orders"], 3)
        self.assertEqual(metrics["units"], 4)
        self.assertEqual(metrics["gross_revenue"], 155.0)
        self.assertEqual(metrics["net_revenue"], 141.5)
        self.assertEqual(metrics["discount_total"], 13.5)
        self.assertEqual(metrics["average_order_value"], 47.17)

    def test_report_totals_reconcile(self):
        reports = build_reports(self.orders)
        self.assertEqual(reports["monthly_sales"]["month"].tolist(), [
            "2026-01", "2026-02",
        ])
        self.assertEqual(reports["category_sales"].iloc[0]["category"], "Electronics")

        for name, report in reports.items():
            with self.subTest(report=name):
                self.assertAlmostEqual(report["net_revenue"].sum(), 141.5)
                self.assertEqual(report["orders"].sum(), 3)
                self.assertEqual(report["units"].sum(), 4)

    def test_empty_kpis(self):
        metrics = calculate_kpis(self.orders.iloc[:0])
        self.assertEqual(metrics["orders"], 0)
        self.assertEqual(metrics["average_order_value"], 0.0)


if __name__ == "__main__":
    unittest.main()
