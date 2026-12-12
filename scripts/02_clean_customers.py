import unicodedata
import pandas as pd

SID = "2026201232"
cust = pd.read_json(f"customers_{SID}.jsonl", lines=True)
orders = pd.read_csv(f"orders_{SID}.csv", keep_default_na=False)

# Müştəri dublikatlarının gəlirə mümkün təsirini yoxlamaq (raw halda)
ord_num = pd.to_numeric(orders["amount"], errors="coerce").fillna(0)
rev_with_dups = orders.merge(cust[["customer_id"]], on="customer_id", how="inner").assign(amt=ord_num)["amt"].sum()
cust_dedup_test = cust.drop_duplicates(subset=["customer_id"], keep="first")
rev_without_dups = orders.merge(cust_dedup_test[["customer_id"]], on="customer_id", how="inner").assign(amt=ord_num)["amt"].sum()
print(f"Dublikat müştəri vaxtı birləşən cəm: {rev_with_dups:.2f}, dublikat silinəndən sonra: {rev_without_dups:.2f}")

# 1) Dublikat müştərilərin silinməsi
before_dup = len(cust)
cust = cust.drop_duplicates(subset=["customer_id"], keep="first").reset_index(drop=True)
after_dup = len(cust)

# 2) Şəhər adlarının normallaşdırılması (NFC + strip + variant xəritələməsi)
city_map = {
    "bakı": "Bakı",
    "baku": "Bakı",
    "baki": "Bakı",
    "gəncə": "Gəncə",
    "gence": "Gəncə",
    "ganja": "Gəncə",
    "sumqayıt": "Sumqayıt",
    "sumgait": "Sumqayıt",
    "lənkəran": "Lənkəran",
    "lankaran": "Lənkəran",
}

def norm_city(val):
    s = unicodedata.normalize("NFC", str(val)).strip().lower()
    return city_map.get(s, unicodedata.normalize("NFC", str(val)).strip())

before_city = len(cust)
raw_cities = cust["city"].copy()
cust["city"] = cust["city"].apply(norm_city)
changed_city = int((raw_cities != cust["city"]).sum())

# 3) Tamlıq yoxlaması (boş email)
null_emails = int(cust["email"].isna().sum())
print(f"Müştəri sayı: {before_dup} -> {after_dup} | Şəhər dəyişən sətir: {changed_city} | Boş email: {null_emails}")

cust.to_parquet("customers_clean.parquet", index=False)

log_rows = [
    "addim,evvel_setir,sonra_setir,tesir_eden_setir,sebeb",
    f"remove_duplicate_customers,{before_dup},{after_dup},{before_dup - after_dup},unikalliq: dublikat customer_id setirleri silindi",
    f"normalize_customer_city,{before_city},{len(cust)},{changed_city},ardicillliq: seher adlarinda boyuk-kicik herf ve bosluqlar standartlasdirildi",
]
with open("cleaning_log.csv", "w", encoding="utf-8") as f:
    f.write("\n".join(log_rows) + "\n")
