import pandas as pd

SID = "2026201232"
cust = pd.read_json(f"customers_{SID}.jsonl", lines=True)
orders = pd.read_csv(f"orders_{SID}.csv", keep_default_na=False)

print("=== CUSTOMERS SHAPE ===", cust.shape)
print(cust.info())
print("\nCUSTOMERS ISNA:\n", cust.isna().sum())
print("\nCUSTOMERS CITY VALUE_COUNTS:\n", cust["city"].value_counts(dropna=False))
print("\nCUSTOMERS SAMPLE (15):\n", cust.sample(15, random_state=1))

print("\n=== ORDERS SHAPE ===", orders.shape)
print(orders.info())
print("\nORDERS ISNA:\n", orders.isna().sum())
print("\nORDERS STATUS VALUE_COUNTS:\n", orders["status"].value_counts(dropna=False))
print("\nORDERS SAMPLE (15):\n", orders.sample(15, random_state=1))
