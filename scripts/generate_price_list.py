"""Write data/price_list.csv from the hand-set PRICES in reference_data.py.

    python scripts/generate_price_list.py

Also run by generate_data.py. Prices are fixed numbers, so the output never changes
unless reference_data.py does.
"""
import csv
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import config  # noqa: E402
from reference_data import (BREAK_DISCOUNTS, CATALOG, PRICE_EFFECTIVE,  # noqa: E402
                            PRICE_VALID_THROUGH, PRICES)

COLUMNS = ["sku", "description", "unit", "list_price", "break1_qty", "break1_price",
           "break2_qty", "break2_price", "effective", "valid_through"]


def _off(price, discount):
    return (Decimal(price) * (1 - Decimal(str(discount)))).quantize(Decimal("0.01"), ROUND_HALF_UP)


def price_rows():
    rows = []
    for sku, (unit, price, q1, q2) in PRICES.items():
        rows.append({
            "sku": sku, "description": CATALOG[sku]["desc"], "unit": unit, "list_price": price,
            "break1_qty": q1, "break1_price": str(_off(price, BREAK_DISCOUNTS[0])),
            "break2_qty": q2, "break2_price": str(_off(price, BREAK_DISCOUNTS[1])),
            "effective": PRICE_EFFECTIVE.isoformat(),
            "valid_through": PRICE_VALID_THROUGH.isoformat(),
        })
    return rows


def write_price_list():
    rows = price_rows()
    with open(config.PRICE_LIST_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


if __name__ == "__main__":
    print(f"Wrote {write_price_list()} prices to {config.PRICE_LIST_CSV}")
