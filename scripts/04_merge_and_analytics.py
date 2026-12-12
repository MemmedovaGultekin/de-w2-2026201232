import pandas as pd

cust = pd.read_parquet("customers_clean.parquet")
orders = pd.read_parquet("orders_clean.parquet")

merged = orders.merge(
    cust,
    on="customer_id",
    how="left",
    validate="m:1",
    indicator=True,
)

left_only_cnt = int((merged["_merge"] == "left_only").sum())
both_cnt = int((merged["_merge"] == "both").sum())
print(f"Merge neticesi -> both: {both_cnt}, left_only: {left_only_cnt}")
print(
    "left_only sebebi: orders yaradilarken customer_id 1..n_cust+30 araligindan secilib; "
    "musteri cedvelinde qarsiligi olmayan 30 ID-ye aid sifarisler left_only kimi qalir."
)

df = merged[merged["_merge"] == "both"].copy()
df["order_dt"] = pd.to_datetime(df["order_date"])
df["year_month"] = df["order_dt"].dt.to_period("M").astype(str)

completed_df = df[df["status"] == "completed"]
pivot_city_month = completed_df.pivot_table(
    index="city",
    columns="year_month",
    values="amount",
    aggfunc="sum",
    fill_value=0.0,
    margins=True,
    margins_name="CEM",
)
print("\n=== 4(a) SEHER x AY PIVOT CEDVELI (COMPLETED) ===")
print(pivot_city_month.round(2))

df_sorted = df.sort_values(["customer_id", "order_dt", "order_id"])
top2 = df_sorted.groupby("customer_id").head(2).copy()
top2["order_rank"] = top2.groupby("customer_id").cumcount() + 1

first_ord = top2[top2["order_rank"] == 1].set_index("customer_id")["order_dt"]
second_ord = top2[top2["order_rank"] == 2].set_index("customer_id")["order_dt"]
both_two = pd.DataFrame({"first_dt": first_ord, "second_dt": second_ord}).dropna()
both_two["days_diff"] = (both_two["second_dt"] - both_two["first_dt"]).dt.days

median_days = float(both_two["days_diff"].median())
print(
    f"\n=== 4(b) 1-CI VE 2-CI SIFARIS ARASI GUNLER ===\n"
    f"En az 2 sifarisi olan musteri sayi: {len(both_two)} | Median gun ferqi: {median_days:.1f} gun"
)

month_totals = completed_df.groupby("year_month")["amount"].sum()
city_totals = completed_df.groupby("city")["amount"].sum()
best_month = month_totals.idxmax()
best_month_val = float(month_totals.max())
best_city = city_totals.idxmax()
best_city_val = float(city_totals.max())

print(
    f"\n=== 4(c) EN COX GELIR GETIREN AY VE SEHER ===\n"
    f"En yuksek ayliq gelir: {best_month} ({best_month_val:,.2f})\n"
    f"En yuksek seher geliri: {best_city} ({best_city_val:,.2f})"
)
