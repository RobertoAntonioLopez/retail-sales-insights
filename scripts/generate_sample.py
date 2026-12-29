"""Generate a reproducible, fictional retail order export."""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

PRODUCTS = {
    "Electronics": [("Wireless headphones", 79.99), ("Keyboard", 45.00), ("Monitor", 189.00)],
    "Home": [("Desk lamp", 34.50), ("Coffee maker", 65.00), ("Storage box", 18.00)],
    "Accessories": [("Backpack", 49.00), ("Phone case", 15.00), ("USB cable", 9.99)],
}
REGIONS = ["North", "South", "East", "West"]
COLUMNS = [
    "order_id", "order_date", "region", "category", "product",
    "quantity", "unit_price", "discount_pct",
]


def generate_orders() -> list[dict]:
    rng = random.Random(42)
    start = date(2026, 1, 1)
    rows = []

    for number in range(1, 481):
        day = start + timedelta(days=rng.randrange(181))
        category = rng.choices(list(PRODUCTS), weights=[4, 3, 3])[0]
        product, price = rng.choice(PRODUCTS[category])
        rows.append({
            "order_id": f"ORD-{number:04d}",
            "order_date": day.isoformat(),
            "region": rng.choice(REGIONS),
            "category": category,
            "product": product,
            "quantity": rng.choices([1, 2, 3, 4, 5], weights=[42, 31, 16, 8, 3])[0],
            "unit_price": f"{price:.2f}",
            "discount_pct": rng.choices([0, 5, 10, 15, 20], weights=[55, 15, 15, 10, 5])[0],
        })

    # Simulate common issues in manually exported sales data.
    rows[5]["region"] = " north "
    rows[19]["category"] = "electronics"
    rows[40]["product"] = ""
    rows[87]["quantity"] = -2
    rows[121]["unit_price"] = "N/A"
    rows[169]["order_date"] = "2026-02-30"
    rows[220]["discount_pct"] = 110
    rows[300]["region"] = ""
    rows.extend([rows[0].copy(), rows[10].copy(), rows[20].copy()])
    rows.append({**rows[35], "quantity": rows[35]["quantity"] + 1})
    rng.shuffle(rows)
    return rows


def main() -> None:
    destination = Path(__file__).resolve().parents[1] / "data" / "orders.csv"
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(generate_orders())


if __name__ == "__main__":
    main()
