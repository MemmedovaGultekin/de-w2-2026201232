import pandas as pd
import numpy as np

SID = "2026201232"
orders = pd.read_csv(f"orders_{SID}.csv", keep_default_na=False)

# 1) Unikallıq: tam və ya order_id üzrə dublikat sətirlər
before_dup = len(orders)
orders = orders.drop_duplicates(subset=["order_id"], keep="first").reset_index(drop=True)
after_dup = len(orders)
dup_removed = before_dup - after_dup

# 2) Ardıcıllıq: status registrinin standartlaşdırılması
status_before = orders["status"].copy()
orders["status"] = orders["status"].astype(str).str.strip().str.lower()
status_changed = int((status_before != orders["status"]).sum())

# 3) Düzgünlük və Tamlıq: amount dəyərlərinin təmizlənməsi ("N/A", mənfi məbləğlər)
raw_amt_str = orders["amount"].astype(str).str.strip()
na_amt_count = int((raw_amt_str.str.upper() == "N/A").sum())
orders["amount_num"] = pd.to_numeric(orders["amount"], errors="coerce")
neg_amt_count = int((orders["amount_num"] < 0).sum())

# Etibarsız/mənfi məbləğləri NaN edib median ilə doldururuq (logda qeyd edirik)
orders.loc[orders["amount_num"] < 0, "amount_num"] = np.nan
med_amt = orders["amount_num"].median()
filled_amt_count = int(orders["amount_num"].isna().sum())
orders["amount_clean"] = orders["amount_num"].fillna(med_amt)

# 4) Dəqiqlik: ekstremal outlier-lərin yoxlanışı (IQR / 99.9-cu persentil)
q999 = orders["amount_clean"].quantile(0.999)
outlier_count = int((orders["amount_clean"] > q999).sum())

# 5) Vaxtında olma: tarix formatı və 2026-cı il pəncərəsindən kənar tarixlər
parsed_dt = pd.to_datetime(orders["order_date"], format="%d.%m.%Y", errors="coerce")
out_of_window = int(((parsed_dt < "2026-01-01") | (parsed_dt > "2026-12-31") | parsed_dt.isna()).sum())
orders["order_date_parsed"] = parsed_dt
orders_valid = orders[
    (orders["order_date_parsed"] >= "2026-01-01") &
    (orders["order_date_parsed"] <= "2026-12-31") &
    (orders["order_date_parsed"].notna())
].copy()

orders_valid["amount"] = orders_valid["amount_clean"]
orders_valid["order_date"] = orders_valid["order_date_parsed"].dt.strftime("%Y-%m-%d")
orders_out = orders_valid[["order_id", "customer_id", "order_date", "status", "amount"]]
orders_out.to_parquet("orders_clean.parquet", index=False)

print(
    f"Sifariş: {before_dup} -> {after_dup} (dup: {dup_removed}) | "
    f"status dəyişən: {status_changed} | N/A: {na_amt_count} | mənfi: {neg_amt_count} | "
    f"doldurulan: {filled_amt_count} | outlier(>p99.9): {outlier_count} | "
    f"kənar tarix: {out_of_window} | yekun sətir: {len(orders_out)}"
)

new_rows = [
    f"deduplicate_orders,{before_dup},{after_dup},{dup_removed},unikalliq: dublikat order_id setirleri silindi",
    f"normalize_order_status,{after_dup},{after_dup},{status_changed},ardicillliq: status deyerleri kicik herfe cevrildi",
    f"clean_order_amount_na_and_negative,{after_dup},{after_dup},{filled_amt_count},tamliq_ve_duzgunluk: N/A ({na_amt_count}) ve menfi ({neg_amt_count}) meblegler median ile evezlendi",
    f"flag_order_amount_outliers,{after_dup},{after_dup},{outlier_count},deqiqlik: 99.9-cu persentilden ({q999:.2f}) yuksek meblegler yoxlanildi",
    f"filter_order_dates_2026,{after_dup},{len(orders_out)},{out_of_window},vaxtinda_olma: 2026 ilinden kenar tarixli setirler ayird edildi",
]

with open("cleaning_log.csv", "a", encoding="utf-8") as f:
    f.write("\n".join(new_rows) + "\n")
