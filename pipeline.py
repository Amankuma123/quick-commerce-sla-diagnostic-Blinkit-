"""Reusable end-to-end cleaning and summary pipeline."""
import pandas as pd
from clean import clean_orders, reconciliation

RAW_FILE = "orders_raw.csv"  # Change the raw input path here, if required.

def clean(raw, stores):
    return clean_orders(raw, stores)

def check(raw, cleaned):
    print("PIPELINE RECONCILIATION")
    print(reconciliation(raw, cleaned).to_string(index=False))

def summarize(cleaned):
    delivered = cleaned[cleaned.status.eq("delivered")].copy()
    delivered["on_time"] = delivered.delivery_minutes.le(10)
    print("\nPIPELINE OVERALL")
    print(f"Delivered: {len(delivered):,}")
    print(f"On-time: {int(delivered.on_time.sum()):,}")
    print(f"Compliance: {delivered.on_time.mean()*100:.2f}%")
    print("\nPIPELINE BY CITY")
    print(delivered.groupby("city").on_time.agg(orders="count", on_time="sum").assign(
        compliance_pct=lambda x: x.on_time / x.orders * 100).round(2).to_string())
    c = delivered.groupby(["city", "cluster"]).delivery_minutes.agg(
        orders="count", late=lambda s: int(s.gt(10).sum()))
    c["late_rate"] = c.late / c.orders
    print("\nWORST CLUSTER")
    print(c.sort_values("late_rate", ascending=False).head(1).to_string())

if __name__ == "__main__":
    raw = pd.read_csv(RAW_FILE)
    stores = pd.read_csv("dark_stores.csv")
    cleaned = clean(raw, stores)
    cleaned.to_csv("orders_clean.csv", index=False)
    check(raw, cleaned)
    summarize(cleaned)
