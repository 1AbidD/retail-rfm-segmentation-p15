# Kamus Data — `retail_sales_dataset.csv`

- **Jumlah data mentah:** 4.310 baris × 21 kolom
- **Setelah pembersihan (`df_clean`):** 4.200 order unik (4.112 pelanggan unik)
- **Transaksi valid untuk RFM (`df_valid`):** 3.831 order valid (3.759 pelanggan unik, rentang `2020-01-01` s/d `2024-12-30`)
- **Sumber dataset:** `[Isi tautan Kaggle / sumber publik dataset]`

| Kolom | Tipe Data | Deskripsi |
| :--- | :--- | :--- |
| `order_id` | string | ID unik transaksi pesanan |
| `order_date` | date (string) | Tanggal transaksi (data mentah memiliki 3 format: `YYYY-MM-DD`, `DD/MM/YYYY`, dan `%B %d, %Y`) |
| `customer_id` | string | ID unik pelanggan (dipakai sebagai kunci agregasi RFM) |
| `customer_name` | string | Nama pelanggan |
| `age` | float | Usia pelanggan (data mentah mengandung nilai invalid `< 15` atau `> 100`) |
| `gender` | string | Jenis kelamin (dinormalisasi dari 11 variasi ke `Male`, `Female`, `Other`) |
| `region` | string | Wilayah pelanggan (`West`, `South`, `North`, `East`, `Central`) |
| `city` | string | Kota pelanggan (20 kota) |
| `product_category` | string | Kategori produk (7 kategori) |
| `product_name` | string | Nama produk (42 produk) |
| `quantity` | float | Jumlah unit barang dibeli (nilai `-1`, `0`, `999` dianggap invalid) |
| `unit_price` | float | Harga satuan produk |
| `discount_pct` | float | Persentase diskon (`0.00` – `0.40`) |
| `sales_amount` | float | Total nilai penjualan transaksi (dipakai untuk metrik **Monetary**) |
| `profit` | float | Keuntungan bersih transaksi |
| `shipping_cost` | float | Biaya pengiriman (nilai negatif diperbaiki saat cleaning) |
| `payment_method` | string | Metode pembayaran (`UPI`, `Credit Card`, `Cash on Delivery`, `Debit Card`, `EMI`, `Net Banking`) |
| `customer_satisfaction` | float | Skor kepuasan pelanggan (`1` – `5`) |
| `return_flag` | bool | Penanda apakah pesanan diretur (`True` / `False`) |
| `order_status` | string | Status pesanan (dinormalisasi ke `Delivered`, `Returned`, `Cancelled`, `Shipped`, `Pending`) |
| `days_to_ship` | float | Lama hari pengiriman (nilai `< 0` atau `> 30` diperbaiki saat cleaning) |

## Catatan Pembersihan Data
1. Menghapus **30 baris kosong total** dan **80 transaksi duplikat** (`order_id` ganda).
2. Menyeragamkan format tanggal ke `datetime64`, `gender` ke 3 kategori, dan `order_status` ke 5 kategori.
3. Untuk keperluan EDA, nilai numerik invalid (`age` 217 baris, `shipping_cost` 2 baris, `days_to_ship` 11 baris) serta missing value pada `discount_pct` dan `customer_satisfaction` diimputasi dengan median.
4. Untuk perhitungan RFM, **346 order `Cancelled`** dan **26 transaksi dengan `quantity` invalid (`-1`, `0`, `999`)** dikeluarkan agar nilai `Monetary` dan `Frequency` valid.
