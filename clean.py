"""A1: Clean raw quick-commerce order records."""
import pandas as pd

RAW_FILE = "orders_raw.csv"
STORES_FILE = "dark_stores.csv"
OUTPUT_FILE = "orders_clean.csv"

def clean_orders(raw, stores):
    """Remove exact duplicates and test rows; standardize city and add cluster."""
    out = raw.drop_duplicates().copy()
    out = out[out["customer_id"].ne("test_01")].copy()
    out = out.drop(columns=["city"]).merge(
        stores[["store_id", "city", "cluster"]], on="store_id", how="left",
        validate="many_to_one"
    )
    if out["cluster"].isna().any() or out["city"].isna().any():
        raise ValueError("Every order must match a dark store.")
    out["order_ts"] = pd.to_datetime(out["order_ts"])
    out["delivery_minutes"] = pd.to_numeric(out["delivery_minutes"], errors="coerce")
    out["order_value_inr"] = pd.to_numeric(out["order_value_inr"], errors="raise")
    out["items"] = pd.to_numeric(out["items"], errors="raise").astype(int)
    out["distance_km"] = pd.to_numeric(out["distance_km"], errors="raise")
    return out

def reconciliation(raw, clean):
    duplicates = len(raw) - len(raw.drop_duplicates())
    after_dedup = raw.drop_duplicates()
    tests = int(after_dedup["customer_id"].eq("test_01").sum())
    return pd.DataFrame([
        ("Raw rows", len(raw)),
        ("Duplicates removed", duplicates),
        ("Test records removed", tests),
        ("Clean rows", len(clean)),
        ("Cancelled", int(clean["status"].eq("cancelled").sum())),
        ("Delivered", int(clean["status"].eq("delivered").sum())),
    ], columns=["Measure", "Count"])

def main():
    raw = pd.read_csv(RAW_FILE)
    stores = pd.read_csv(STORES_FILE)
    clean = clean_orders(raw, stores)
    clean.to_csv(OUTPUT_FILE, index=False)
    print("A1 RECONCILIATION")
    print(reconciliation(raw, clean).to_string(index=False))

if __name__ == "__main__":
    main()
