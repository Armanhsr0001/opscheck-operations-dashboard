"""Create a reproducible synthetic order dataset with intentional data issues."""
from pathlib import Path
import random
import pandas as pd

random.seed(17)
rows = []
regions = ["North", "South", "East", "West"]
categories = ["Electronics", "Home", "Fashion", "Books"]
payment_statuses = ["Paid", "Pending", "Failed", "Refunded"]
delivery_statuses = ["Delivered", "In Transit", "Cancelled", "Processing"]

for i in range(1, 121):
    quantity = random.randint(1, 5)
    unit_price = random.choice([199, 299, 499, 799, 999, 1499, 2499])
    discount = random.choice([0, 5, 10, 15, 20])
    total = round(quantity * unit_price * (1 - discount / 100), 2)
    rows.append({
        "order_id": f"ORD-{i:04d}",
        "order_date": (pd.Timestamp("2026-10-01") + pd.Timedelta(days=random.randint(0, 60))).strftime("%Y-%m-%d"),
        "region": random.choice(regions),
        "category": random.choice(categories),
        "quantity": quantity,
        "unit_price": unit_price,
        "discount_pct": discount,
        "total_amount": total,
        "payment_status": random.choice(payment_statuses),
        "delivery_status": random.choice(delivery_statuses),
    })

# Intentionally add a small number of realistic import mistakes for the QA checks.
rows[7]["region"] = ""
rows[14]["quantity"] = -2
rows[21]["discount_pct"] = 125
rows[29]["total_amount"] = rows[29]["total_amount"] + 75
rows[36]["payment_status"] = "Complete"  # not an approved status value
rows[43]["order_date"] = "not-a-date"
rows[58]["unit_price"] = "unknown"
rows[72]["order_id"] = rows[70]["order_id"]  # duplicate order ID
rows[91]["category"] = None
rows[107]["delivery_status"] = "Shipped"  # unrecognised status value

out = Path(__file__).resolve().parent / "data" / "sample_orders.csv"
out.parent.mkdir(parents=True, exist_ok=True)
pd.DataFrame(rows).to_csv(out, index=False)
print(f"Created {len(rows)} sample rows at {out}")
