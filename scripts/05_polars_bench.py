import time
import polars as pl

cust_lf = pl.scan_parquet("customers_clean.parquet").unique(subset=["customer_id"], keep="first")
orders_lf = (
    pl.scan_parquet("orders_clean.parquet")
    .unique(subset=["order_id"], keep="first")
    .with_columns(
        pl.col("status").str.strip_chars().str.to_lowercase(),
        pl.col("order_date").str.to_date(format="%Y-%m-%d").alias("order_dt"),
    )
    .filter(
        (pl.col("order_dt") >= pl.date(2026, 1, 1))
        & (pl.col("order_dt") <= pl.date(2026, 12, 31))
        & (pl.col("status") == "completed")
    )
    .with_columns(pl.col("order_dt").dt.strftime("%Y-%m").alias("year_month"))
)

query_lf = (
    orders_lf.join(cust_lf, on="customer_id", how="inner")
    .group_by(["city", "year_month"])
    .agg(pl.col("amount").sum().alias("total_revenue"))
    .sort(["city", "year_month"])
)

durations = []
result = None
for _ in range(3):
    t0 = time.perf_counter()
    result = query_lf.collect()
    durations.append(time.perf_counter() - t0)

avg_ms = (sum(durations) / len(durations)) * 1000
print(f"3 olcme (saniye): {[round(d, 5) for d in durations]} | Orta vaxt: {avg_ms:.2f} ms")
print("\n=== POLARS RESULT (FIRST 15 ROWS) ===")
print(result.head(15))

print("\n=== POLARS EXPLAIN() ===")
print(query_lf.explain())
