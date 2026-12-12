# REPORT.md — Həftə 2 Yekun Hesabat (Tələbə ID: 2026201232)

## 1. Xülasə
`gen_w2.py 2026201232` ilə yaradılan `customers_2026201232.jsonl` və `orders_2026201232.csv` faylları təmizləndi, `Parquet` formatına salındı, birləşdirildi, analitik metrikalar hesablandı və Polars `LazyFrame` ilə müqayisə edildi.

## 2. Əsas Nəticələr
* **Təmizləmə (`cleaning_log.csv`):** Müştərilər `2251 -> 2232` (`19` dublikat), sifarişlər `61604 -> 61122` (`372` dublikat, `502` `N/A`/mənfi məbləğ təmizlənməsi, `62` `>p99.9` outlier qeydi, `110` kənar tarix).
* **Birləşdirmə:** `both = 60,317`, `left_only = 805` (`1..n_cust+30` aralığındakı əlavə `customer_id`-lərə görə).
* **4(b) 1-ci və 2-ci sifariş arası günlər:** `2,232` müştəri üzrə median fərq `9.0` gün.
* **4(c) Ən yüksək gəlir (`completed`):**
  * Ən çox gəlir gətirən ay: **2026-07** (`373,504.03`)
  * Ən çox gəlir gətirən şəhər: **Bakı** (`903,586.90`)
* **Polars `LazyFrame` (`05_polars_bench.py`):** 3 ölçmə `[11.87126s, 0.12169s, 0.03331s]`, orta `4008.75 ms`.
