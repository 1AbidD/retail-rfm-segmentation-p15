# Kamus Data — Segmentasi Pelanggan Ritel (RFM)

Dokumentasi struktur data mentah dan seluruh data olahan yang dihasilkan oleh pipeline analisis Kelompok 3 (`notebook/Tugas_Besar_DataScience.ipynb`).

---

## 1. Dataset Mentah: `data/retail_sales_dataset.csv`

- **Ukuran awal:** `4.310` baris × `21` kolom
- **Rentang tanggal transaksi valid:** `2020-01-01` s/d `2024-12-30`
- **Domain & satuan mata uang:** Ritel India — berdasarkan nama kota (`Mumbai`, `Delhi`, `Bangalore`, `Kochi`, `Surat`), produk (`Kurta`, `Saree`, `Dal`), dan metode pembayaran (`UPI`). Seluruh nilai moneter menggunakan satuan **INR (₹)**.
- **Sumber dataset:** [Retail Sales Dataset (satyakidas07, Kaggle)](https://www.kaggle.com/datasets/satyakidas07/retail-sales-dataset). Data sintetis untuk latihan, bukan transaksi ritel nyata.
- **Ringkasan hasil pembersihan:**
  - Data mentah (`df_raw`): `4.310` baris | `4.200` `order_id` unik | `4.112` `customer_id` unik
  - Setelah hapus `30` baris kosong total dan `80` transaksi duplikat `order_id` (`109` baris duplikat persis sebelum penghapusan baris kosong) (`df_clean`): `4.200` baris
  - Setelah filter transaksi valid RFM (`df_valid`, mengeluarkan `346` `Cancelled` dan `26` `quantity` invalid `-1/0/999`): `3.831` transaksi dari `3.759` pelanggan unik
  - Status `Returned` (`607` transaksi / `15,8%`) dan `Pending` (`183` transaksi / `4,8%`) dipertahankan untuk mengukur *gross purchase engagement* agar sinyal *repeat buyer* tidak menyusut drastis (`71` → `52` pelanggan).

### Daftar Kolom (`retail_sales_dataset.csv`)

| No | Nama Kolom | Tipe Data | Deskripsi | Catatan Kualitas Data & Aturan Pembersihan |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `order_id` | string | ID unik pesanan | `30` baris kosong total & `80` `order_id` duplikat (`109` baris duplikat persis) dihapus → `4.200` unik |
| 2 | `order_date` | date (string) | Tanggal transaksi pesanan | `3` format campuran (`%Y-%m-%d`, `%d/%m/%Y`, `%B %d, %Y`); diparsing eksplisit ke `datetime` (`0` gagal) |
| 3 | `customer_id` | string | ID unik pelanggan | Kunci agregasi RFM (`3.759` pelanggan unik pada `df_valid`) |
| 4 | `customer_name` | string | Nama pelanggan | Hanya identitas deskriptif, tidak dipakai dalam pemodelan |
| 5 | `age` | float | Usia pelanggan (tahun) | `160` missing (termasuk `30` baris kosong); `217` nilai invalid (`< 15` atau `> 100`) diubah ke `NaN` lalu diimputasi median untuk EDA |
| 6 | `gender` | string | Jenis kelamin pelanggan | `11` variasi penulisan (`male`, `MALE`, `m`, `f`, dll.) diseragamkan ke `Male`, `Female`, `Other` |
| 7 | `region` | string | Wilayah geografis | `5` wilayah (`West`, `South`, `North`, `East`, `Central`) |
| 8 | `city` | string | Kota transaksi | `20` kota di India |
| 9 | `product_category` | string | Kategori produk | `7` kategori (`Sports`, `Clothing`, `Electronics`, `Groceries`, `Furniture`, `Beauty`, `Books`) |
| 10 | `product_name` | string | Nama produk | `42` jenis produk |
| 11 | `quantity` | float | Jumlah unit dibeli | `26` nilai korup (`-1`, `0`, `999`) dikeluarkan dari `df_valid`; `99` missing pada `df_valid` diimputasi median (khusus EDA) |
| 12 | `unit_price` | float | Harga per unit (INR) | `30` baris kosong total ikut terhapus |
| 13 | `discount_pct` | float | Persentase diskon (`0.00–0.40`) | Missing (`167` pada `df_raw`) diimputasi median untuk EDA |
| 14 | `sales_amount` | float | Nilai penjualan pesanan (INR) | Dasar perhitungan **Monetary** pada RFM (nilai asli dipertahankan) |
| 15 | `profit` | float | Estimasi laba transaksi (INR) | Digunakan pada statistik deskriptif EDA |
| 16 | `shipping_cost` | float | Biaya pengiriman (INR) | `2` nilai negatif diubah ke `NaN` lalu diimputasi median |
| 17 | `payment_method` | string | Metode pembayaran | `6` metode (`Debit Card`, `Credit Card`, `UPI`, `EMI`, `Net Banking`, `Cash on Delivery`) |
| 18 | `customer_satisfaction` | float | Skor kepuasan (`1–5`) | Missing (`378` pada `df_raw`) diimputasi median untuk EDA |
| 19 | `return_flag` | boolean | Penanda apakah pesanan diretur | Selaras dengan `order_status == Returned` (`607` baris pada `df_valid`) |
| 20 | `order_status` | string | Status akhir pesanan | Inkonsistensi kapitalisasi diseragamkan ke `Cancelled`, `Delivered`, `Pending`, `Returned`, `Shipped` |
| 21 | `days_to_ship` | float | Lama pengiriman (hari) | `11` nilai invalid (`< 0` atau `> 30`) diubah ke `NaN` lalu diimputasi median |

---

## 2. Data Olahan: `data/processed/`

### 2.1 `rfm_segmented.csv` (`3.759` baris × `11` kolom)
Tabel hasil segmentasi tingkat pelanggan (tanggal referensi RFM: `2024-12-31`).

| Kolom | Tipe Data | Deskripsi |
| :--- | :--- | :--- |
| `customer_id` | string | ID unik pelanggan |
| `Recency` | int | Jumlah hari sejak transaksi terakhir hingga `2024-12-31` |
| `Frequency` | int | Jumlah transaksi unik (`order_id`) yang valid |
| `Monetary` | float | Total nilai belanja (`sales_amount`) dalam **INR (₹)** |
| `Cluster` | int | Label klaster numerik hasil K-Means (`0–3`) |
| `PCA1` | float | Koordinat komponen utama pertama PCA (`37,75%` varians) |
| `PCA2` | float | Koordinat komponen utama kedua PCA (`32,19%` varians) |
| `Silhouette` | float | Nilai *Silhouette Coefficient* per pelanggan |
| `Nearest_Other_Cluster` | int | ID klaster tetangga terdekat selain klaster sendiri |
| `Nama Segmen` | string | Label segmen bisnis (`High-Value At Risk`, `Recent / Promising`, `Loyal Repeaters (VIP)`, `Hibernating / Low Value`) |
| `Nearest_Other_Segmen` | string | Nama segmen bisnis dari klaster tetangga terdekat |

### 2.2 `segment_profile.csv` (`4` baris × `11` kolom)
Ringkasan profil statistik dan strategi pemasaran per segmen (diurutkan dari kontribusi omzet terbesar).

| Kolom | Tipe Data | Deskripsi |
| :--- | :--- | :--- |
| `Cluster` | int | ID klaster K-Means |
| `Jumlah_Pelanggan` | int | Banyaknya pelanggan dalam segmen |
| `Recency_Mean` | float | Rata-rata *Recency* (hari) |
| `Frequency_Mean` | float | Rata-rata *Frequency* (transaksi) |
| `Monetary_Mean` | float | Rata-rata *Monetary* per pelanggan (INR) |
| `Total_Omzet` | float | Total akumulasi belanja segmen (INR) |
| `Proporsi_Pelanggan_%` | float | Persentase jumlah pelanggan terhadap total `3.759` pelanggan |
| `Proporsi_Omzet_%` | float | Persentase kontribusi omzet terhadap total pendapatan |
| `Nama Segmen` | string | Nama segmen bisnis |
| `Prioritas Iklan` | string | Urutan prioritas alokasi anggaran pemasaran |
| `Strategi Promo` | string | Rekomendasi kampanye dan penawaran utama |

### 2.3 `model_comparison.csv` (`3` baris × `5` kolom)
Perbandingan metrik evaluasi internal 3 algoritma clustering pada `K=4`.

| Kolom | Tipe Data | Deskripsi |
| :--- | :--- | :--- |
| `Model` | string | Nama algoritma (`K-Means (K=4)`, `Agglomerative Ward (K=4)`, `Gaussian Mixture (K=4)`) |
| `Silhouette (↑)` | float | Rata-rata *Silhouette Score* (lebih tinggi lebih baik) |
| `Davies-Bouldin (↓)` | float | *Davies-Bouldin Index* (lebih rendah lebih baik) |
| `Calinski-Harabasz (↑)` | float | *Calinski-Harabasz Index* (lebih tinggi lebih baik) |
| `Ukuran Klaster` | string | Distribusi jumlah anggota per klaster (`dict`) |

### 2.4 `top5_error_analysis.csv` (`5` baris × `9` kolom)
Daftar 5 pelanggan dengan nilai *Silhouette* paling negatif (kasus *overlap* / batas klaster paling kabur) untuk audit mendalam dan evaluasi model.

| Kolom | Tipe Data | Deskripsi |
| :--- | :--- | :--- |
| `customer_id` | string | ID pelanggan kasus *borderline/overlap* |
| `Recency`, `Frequency`, `Monetary` | numeric | Profil RFM asli pelanggan (Monetary dalam INR) |
| `Cluster`, `Nama Segmen` | int / string | Klaster dan segmen saat ini |
| `Nearest_Other_Cluster`, `Nearest_Other_Segmen` | int / string | Klaster dan segmen tetangga terdekat |
| `Silhouette` | float | Skor *Silhouette* negatif (semakin rendah semakin tumpang tindih) |
