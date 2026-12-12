# DECISIONS.md — Həftə 2 Texniki Qərarlar (ID: 2026201232)

1. **Müştəri dublikatlarının emalı (`remove_duplicate_customers`):** `customer_id` üzrə dublikat sətirlər (`2251 -> 2232`, 19 sətir) silindi. Saxlanılmadıqda `inner join` zamanı sifariş məbləğləri təkrar hesablanır (`5,818,660.05` vs `5,781,345.02`).
2. **Şəhər adlarının standartlaşdırılması (`normalize_customer_city`):** `unicodedata.normalize("NFC", ...)` + `strip()` + registr/yazılış xəritəsi (`Bakı`, `Gəncə`, `Sumqayıt`, `Lənkəran`) tətbiq edildi (`1,376` sətir normallaşdırıldı).
3. **Sifariş məbləğlərində `N/A` və mənfi dəyərlər:** `193` `"N/A"` və `309` mənfi məbləğ (`502` sətir) etibarsız sayıldı və `amount` sütununun medianı ilə əvəzləndi ki, aqreqasiyalar pozulmasın.
4. **Ekstremal outlier-lər (`> p99.9`):** `99.9`-cu persentildən (`18,069.23`) yuxarı `62` sətir qeydə alındı (`cleaning_log.csv`-də `deqiqlik` ölçüsü kimi izlənildi).
5. **2026 tarix pəncərəsi:** `2026-01-01` – `2026-12-31` aralığından kənar (`15.03.2027` və s.) `110` sətir `orders_clean.parquet`-dən ayrıldı (`vaxtinda_olma`).
6. **Birləşdirmə strategiyası (`m:1` + `left` + `indicator=True`):** `60,317` `both`, `805` `left_only` sətir aşkarlandı; `orders` generatorunda `customer_id` aralığının `1..n_cust+30` olması səbəbindən müştəri cədvəlində olmayan ID-lər `left_only` qaldı.
