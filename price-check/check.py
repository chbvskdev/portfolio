"""Compare two UTF-8 CSV files without modifying either input."""

import argparse
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path


def read(path):
    data = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f)
        if rows.fieldnames != ["sku", "price", "stock"]:
            raise ValueError(f"{path}: expected sku,price,stock")
        for line, row in enumerate(rows, 2):
            sku = (row["sku"] or "").strip()
            if not sku or sku[0] in "=+-@" or None in row or sku in data:
                raise ValueError(
                    f"{path}:{line}: unsafe, missing or duplicate SKU or extra column"
                )
            try:
                price = Decimal(row["price"])
                stock = int(row["stock"])
                if not price.is_finite() or price < 0 or stock < 0:
                    raise ValueError()
            except (ValueError, TypeError, InvalidOperation):
                raise ValueError(f"{path}:{line}: invalid price or stock") from None
            data[sku] = price, stock
    return data


def compare(old, new):
    for sku in sorted(old.keys() | new.keys()):
        if sku not in old:
            status = "added"
        elif sku not in new:
            status = "missing"
        elif old[sku] != new[sku]:
            status = "changed"
        else:
            continue
        yield [sku, status, *old.get(sku, ("", "")), *new.get(sku, ("", ""))]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("before", "after", "output"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    try:
        old, new = read(args.before), read(args.after)
        with args.output.open("x", encoding="utf-8-sig", newline="") as dest:
            writer = csv.writer(dest)
            writer.writerow(
                ["sku", "status", "old_price", "old_stock", "new_price", "new_stock"]
            )
            writer.writerows(compare(old, new))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
