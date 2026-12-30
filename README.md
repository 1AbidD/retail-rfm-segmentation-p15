# Customer Segmentation using RFM Analysis & K-Means Clustering (Kelompok 3)

![Python](https://img.shields.io/badge/Python-3.11+-blue) ![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-ML-orange) ![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red) ![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Viz-informational)

> Mini Project Pertemuan 15 — Sains Data (`W152500014`) | Teknik Informatika, Fakultas Ilmu Komputer, Universitas Mercu Buana

## 1. Business Problem
Perusahaan ritel/e-commerce membutuhkan pemetaan basis pelanggan berbasis perilaku transaksi agar anggaran iklan dan promosi tidak terbuang pada segmen yang salah sasaran. Tanpa segmentasi yang jelas, tim pemasaran kesulitan membedakan pelanggan bernilai tinggi yang berisiko pergi, pelanggan baru yang potensial dikonversi menjadi *repeat buyer*, dan pelanggan tidak aktif berdaya beli rendah. Proyek ini membangun pipeline segmentasi **RFM (*Recency, Frequency, Monetary*)** menggunakan **K-Means Clustering** dan **PCA 2D** pada **3.759 pelanggan unik** agar strategi retensi dan kampanye *win-back* lebih tepat sasaran.

- **Sumber Dataset:** `[Isi tautan Kaggle / sumber publik dataset]`
- **Demo Dashboard Interaktif:** `[Isi tautan Streamlit Cloud]`

## 2. Key Results
Berdasarkan `4.310` baris transaksi historis (`2020-01-01` s/d `2024-12-30`, satuan moneter **INR / ₹**), diperoleh `3.831` transaksi valid dari **`3.759` pelanggan unik** setelah pembersihan data. Transformasi `log1p` dan `StandardScaler` diterapkan pada fitur RFM sebelum pemodelan.

### Komparasi Model Clustering (`K = 4`)
| Model | Silhouette (↑) | Davies-Bouldin (↓) | Calinski-Harabasz (↑) |
| :--- | :---: | :---: | :---: |
| **K-Means (K=4) — Terpilih** | **0,4347** | **0,6718** | **3.589,47** |
| Agglomerative Ward (K=4) | 0,3795 | 0,7945 | 2.935,14 |
| Gaussian Mixture (K=4) | 0,3040 | 0,9245 | 1.912,81 |

### Ringkasan Profil 4 Segmen Bisnis & Dampak Pareto (`K-Means, K = 4`)
| Nama Segmen | Pelanggan | Recency (rata-rata) | Frequency | Monetary (₹) | % Omzet | Strategi Promo Utama |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **High-Value At Risk** | 1.388 (36,9%) | 1.014 hr | 1,00x | ₹129.466,73 | **82,7%** | Kampanye *win-back* terpersonalisasi, penawaran eksklusif & survei alasan churn |
| **Recent / Promising** | 579 (15,4%) | 154 hr | 1,00x | ₹39.835,08 | 10,6% | *Onboarding* & voucher diskon pembelian ke-2 (target konversi *repeat buyer*) |
| **Loyal Repeaters (VIP)** | 71 (1,9%) | 650 hr | 2,01x | ₹108.547,29 | 3,5% | Program VIP, *early access* produk baru, & *upselling bundle* premium |
| **Hibernating / Low Value** | 1.721 (45,8%) | 1.074 hr | 1,00x | ₹3.974,37 | 3,1% | Kampanye email / *retargeting* biaya rendah & promo *clearance/bundle* hemat |

> **Insight Utama (Efek Pareto & Error Analysis):** Segmen **High-Value At Risk** mencakup **36,9%** pelanggan tetapi menyumbang **82,7% total omzet**, sehingga menjadi prioritas utama kampanye *win-back*. Sementara itu, **48 pelanggan (1,28%)** memiliki nilai *Silhouette < 0* (indikasi batas klaster kabur) karena K-Means mengasumsikan klaster berbentuk sferis dan **98,1%** pelanggan hanya memiliki `Frequency = 1`.

*Catatan metodologis:* Proyeksi PCA 2D menangkap **69,94%** total varians (`PC1: 37,75%`, `PC2: 32,19%`). Seluruh nilai moneter disajikan dalam **INR (₹)** sesuai domain dataset.

## 3. Repository Structure
```text
├── data/
│   ├── retail_sales_dataset.csv       # Dataset transaksi ritel (4.310 baris × 21 kolom)
│   ├── kamus_data.md                  # Kamus data mentah & hasil olahan
│   └── processed/                     # Output pipeline RFM & clustering
│       ├── rfm_segmented.csv
│       ├── segment_profile.csv
│       ├── model_comparison.csv
│       └── top5_error_analysis.csv
├── notebook/
│   └── Tugas_Besar_DataScience.ipynb  # Notebook end-to-end (Restart & Run All tested)
├── .streamlit/
│   └── config.toml                    # Konfigurasi tema native light/dark Streamlit
├── dashboard/
│   ├── app.py                         # Aplikasi dashboard interaktif Streamlit
│   └── figures/                       # 6 grafik visualisasi hasil analisis (150 DPI)
├── report/
│   └── Laporan_Artikel_Ilmiah_Kelompok3_RFM.pdf  # Laporan artikel ilmiah (PDF 10–15 hlm, APA 7)
├── slides/
│   └── Presentasi_Kelompok3_RFM.pptx             # Pitch deck presentasi (10 slide)
├── design.md                          # Spesifikasi sistem desain dashboard
├── requirements.txt                   # Daftar dependensi Python
├── .gitignore
└── README.md
```

## 4. How to Run
```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

Untuk menjalankan notebook di lokal atau Google Colab, buka `notebook/Tugas_Besar_DataScience.ipynb` lalu pilih **Restart & Run All** (resolver path di dalam notebook otomatis membaca `data/retail_sales_dataset.csv` atau `/content/retail_sales_dataset.csv`).

## 5. Contributors & Roles
| No | Nama | NIM | Peran | Tanggung Jawab Utama |
| :-: | :--- | :---: | :--- | :--- |
| 1 | **Nashrul Arreva Nurhidayat** | `41525010148` | **Project Lead & Business Analyst** | Koordinasi tim, perumusan masalah bisnis, validasi strategi promo 4 segmen & Efek Pareto, serta finalisasi LK kelompok |
| 2 | **Aabid Dzaki Fadhiilah** | `41525010044` | **Dashboard Developer & Scientific Writer** | Pengembangan dashboard interaktif Streamlit (`dashboard/app.py`), sistem desain (`design.md`), laporan artikel ilmiah (`report/`), & pitch deck (`slides/`) |
| 3 | **Rizki Fauzi** | `41525010092` | **EDA & RFM Analyst** | Analisis statistik deskriptif, visualisasi EDA, perhitungan fitur RFM, penanganan 519 outlier Monetary (`log1p` + `StandardScaler`), & pemilihan `K` optimal |
| 4 | **Putra Ramadhan Gunarso** | `41525010059` | **Machine Learning Modeler & Evaluator** | Komparasi 3 algoritma clustering (K-Means vs Agglomerative Ward vs GMM), reduksi dimensi PCA 2D, evaluasi metrik internal, & *Error Analysis* kasus *borderline* |
| 5 | **Ichsan Maulana** | `41525010103` | **Data Engineer & Repository Maintainer** | Audit kualitas data & cleaning, ekspor `data/processed/`, grafik `dashboard/figures/`, kamus data (`data/kamus_data.md`), serta pemeliharaan & dokumentasi repositori GitHub |
