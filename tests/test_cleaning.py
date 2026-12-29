import unittest

import pandas as pd

from sales_insights.cleaning import clean_orders


def order(**overrides) -> dict:
    return {
        "order_id": "ORD-001",
        "order_date": "2026-01-05",
        "region": "North",
        "category": "Electronics",
        "product": "Keyboard",
        "quantity": 2,
        "unit_price": "45.00",
        "discount_pct": 10,
        **overrides,
    }


class CleaningTests(unittest.TestCase):
    def test_normalizes_labels_and_calculates_revenue(self):
        raw = pd.DataFrame([order(region=" north ", category="electronics")])
        result = clean_orders(raw)
        accepted = result.orders.iloc[0]

        self.assertEqual(accepted["region"], "North")
        self.assertEqual(accepted["category"], "Electronics")
        self.assertEqual(accepted["gross_revenue"], 90.0)
        self.assertEqual(accepted["net_revenue"], 81.0)
        self.assertTrue(result.rejected.empty)
        self.assertEqual(raw.iloc[0]["region"], " north ")

    def test_requires_all_columns(self):
        with self.assertRaisesRegex(ValueError, "order_date"):
            clean_orders(pd.DataFrame([order()]).drop(columns="order_date"))

    def test_rejects_invalid_orders_with_original_row_numbers(self):
        raw = pd.DataFrame([
            order(order_id="A", quantity=-1),
            order(order_id="B", quantity=1.5),
            order(order_id="C", discount_pct=101),
            order(order_id="D", order_date="2026-02-30"),
            order(order_id="E", unit_price="N/A"),
            order(order_id="F", product="  "),
            order(order_id="G", quantity="inf"),
            order(order_id="H", unit_price="inf"),
        ])
        result = clean_orders(raw)

        self.assertTrue(result.orders.empty)
        self.assertEqual(result.rejected["csv_row"].tolist(), list(range(2, 10)))
        self.assertEqual(result.rejected["reason"].tolist(), [
            "invalid_quantity", "invalid_quantity", "invalid_discount",
            "invalid_date", "invalid_unit_price", "missing_required_text",
            "invalid_quantity", "invalid_unit_price",
        ])

    def test_removes_exact_duplicates_after_normalization(self):
        result = clean_orders(pd.DataFrame([
            order(),
            order(region=" north ", order_id=" ord-001 "),
        ]))
        self.assertEqual(len(result.orders), 1)
        self.assertEqual(result.rejected.iloc[0]["reason"], "duplicate_order")

    def test_quarantines_all_valid_versions_of_conflicting_order(self):
        result = clean_orders(pd.DataFrame([
            order(),
            order(),
            order(quantity=3),
            order(order_id="ORD-002"),
        ]))
        self.assertEqual(result.orders["order_id"].tolist(), ["ORD-002"])
        self.assertEqual(len(result.rejected), 3)
        self.assertTrue(result.rejected["reason"].eq("conflicting_order_id").all())

    def test_accepts_full_discount(self):
        result = clean_orders(pd.DataFrame([order(discount_pct=100)]))
        self.assertEqual(result.orders.iloc[0]["net_revenue"], 0.0)


if __name__ == "__main__":
    unittest.main()
