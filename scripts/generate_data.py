
"""Génère les CSV transactionnels du Data Engineering & Analytics Lab.
Usage : python scripts/generate_data.py            -> historique juin-nov. 2026
        python scripts/generate_data.py --delta    -> mises à jour du 7 déc. (jour 6)
"""
import argparse
import csv
import json
import random
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

OUT = Path("data/csv")
STATUSES = ["delivered"] * 6 + ["shipped"] * 2 + ["pending", "cancelled", "returned"]
METHODS = ["card", "card", "card", "paypal", "bank_transfer", "gift_card"]


def product_prices() -> dict[int, float]:
    url = "https://dummyjson.com/products?limit=0&select=id,price"
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            return {p["id"]: p["price"] for p in json.load(resp)["products"]}
    except Exception as exc:  # API injoignable : on reste autonome
        print(f"API indisponible ({exc}), prix aléatoires")
        return {i: round(random.uniform(5, 500), 2) for i in range(1, 195)}


def write(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def history(n_orders: int) -> None:
    random.seed(42)
    prices = product_prices()
    product_ids = sorted(prices)
    start = datetime(2026, 6, 1, tzinfo=timezone.utc)
    orders, items, payments = [], [], []
    item_id = pay_id = 1
    for order_id in range(1, n_orders + 1):
        ordered_at = start + timedelta(minutes=random.randint(0, 182 * 24 * 60))
        status = random.choice(STATUSES)
        total = 0.0
        for _ in range(random.randint(1, 4)):
            pid, qty = random.choice(product_ids), random.randint(1, 3)
            total += qty * prices[pid]
            items.append({"order_item_id": item_id, "order_id": order_id,
                          "product_id": pid, "quantity": qty, "unit_price": prices[pid]})
            item_id += 1
        noisy = status.upper() + " " if random.random() < 0.02 else status
        orders.append({"order_id": order_id, "customer_id": random.randint(1, 208),
                       "status": noisy, "ordered_at": ordered_at.isoformat(),
                       "updated_at": (ordered_at + timedelta(hours=random.randint(0, 240))).isoformat()})
        if status == "pending":
            continue
        total = round(total, 2)
        first = round(total * 0.6, 2)
        parts = [total] if random.random() > 0.05 else [first, round(total - first, 2)]
        for amount in parts:
            payments.append({"payment_id": pay_id, "order_id": order_id,
                             "method": random.choice(METHODS) if random.random() > 0.01 else "",
                             "amount": amount,
                             "status": "refunded" if status == "returned" else "captured",
                             "paid_at": (ordered_at + timedelta(minutes=random.randint(1, 90))).isoformat()})
            pay_id += 1
    orders += random.sample(orders, k=n_orders // 100)  # doublons volontaires
    by_month: dict[str, list[dict]] = {}
    for o in orders:
        by_month.setdefault(o["ordered_at"][:7], []).append(o)
    for month, rows in sorted(by_month.items()):
        write(OUT / "orders" / f"orders_{month.replace('-', '_')}.csv", rows)
    write(OUT / "order_items.csv", items)
    write(OUT / "payments.csv", payments)
    print(f"{len(orders)} commandes, {len(items)} lignes, {len(payments)} paiements")


def delta() -> None:
    random.seed(7)
    rows: list[dict] = []
    for f in sorted((OUT / "orders").glob("orders_2026_*.csv")):
        with f.open(encoding="utf-8") as fh:
            rows += list(csv.DictReader(fh))
    open_orders = [r for r in rows if r["status"].strip().lower() in ("pending", "shipped")]
    now = datetime(2026, 12, 7, 8, 0, tzinfo=timezone.utc).isoformat()
    updates = []
    for r in random.sample(open_orders, k=min(150, len(open_orders))):
        new = dict(r)
        new["status"] = "delivered" if r["status"].strip().lower() == "shipped" else "shipped"
        new["updated_at"] = now
        updates.append(new)
    write(OUT / "orders" / "orders_updates_2026_12_07.csv", updates)
    print(f"{len(updates)} commandes mises à jour")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--orders", type=int, default=3000)
    parser.add_argument("--delta", action="store_true")
    args = parser.parse_args()
    delta() if args.delta else history(args.orders)