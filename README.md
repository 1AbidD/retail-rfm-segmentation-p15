# Customer Segmentation using RFM Analysis & K-Means Clustering (Kelompok 3)

![Python](https://img.shields.io/badge/Python-3.11+-blue) ![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-ML-orange) ![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)

> Mini Project Pertemuan 15 — Sains Data (`W152500014`) | Teknik Informatika, Fakultas Ilmu Komputer, Universitas Mercu Buana

## 1. Business Problem
Tim pemasaran ritel kesulitan menentukan sasaran promo dan alokasi anggaran iklan karena seluruh pelanggan diperlakukan sama. Proyek ini mengelompokkan **3.759 pelanggan unik** menggunakan metode **RFM (Recency, Frequency, Monetary)**, **K-Means Clustering**, dan **PCA 2D** agar strategi retensi dan kampanye *win-back* lebih tepat sasaran.

- **Sumber Dataset:** `[Isi tautan Kaggle / sumber publik dataset]`
- **Demo Dashboard Interaktif:** `[Isi tautan Streamlit Cloud]`

## 2. Key Results

### Komparasi Model Clustering (`K = 4`)
| Model | Silhouette (↑) | Davies-Bouldin (↓) | Calinski-Harabasz (↑) |
| :--- | :---: | :---: | :---: |
| **K-Means (K=4)** | **0,4347** | **0,67** | **3.589,47** |
| Agglomerative Ward (K=4) | 0,38 | 0,79 | 2.935,14 |
| Gaussian Mixture (K=4) | 0,30 | 0,92 | 1.912,81 |

### Ringkasan Segmen Bisnis (`K-Means K=4`, PCA 2D = 69,94% varians)
| Nama Segmen | Pelanggan | Recency (rata-rata) | Frequency | Monetary (INR) | Proporsi Omzet |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **High-Value At Risk** | 1.388 (36,9%) | 1.014 hr | 1,00x | ₹129.466,73 | **82,7%** |
| **Recent / Promising** | 579 (15,4%) | 154 hr | 1,00x | ₹39.835,08 | 10,6% |
| **Loyal Repeaters (VIP)** | 71 (1,9%) | 650 hr | 2,01x | ₹108.547,29 | 3,5% |
| **Hibernating / Low Value** | 1.721 (45,8%) | 1.074 hr | 1,00x | ₹3.974,37 | 3,1% |

> **Insight Utama (Efek Pareto):** Segmen **High-Value At Risk** mencakup 36,9% pelanggan tetapi menyumbang **82,7% total omzet**, sehingga menjadi prioritas utama kampanye *win-back*.

## 3. Repository Structure
```text
├── data/
│   ├── retail_sales_dataset.csv   # Dataset transaksi ritel (4.310 baris x 21 kolom)
│   └── kamus_data.md              # Deskripsi kolom & catatan pembersihan
├── notebook/
│   └── Tugas_Besar_DataScience.ipynb  # Notebook end-to-end (Restart & Run All tested)
├── .streamlit/
│   └── config.toml                # Konfigurasi tema native light/dark Streamlit
├── dashboard/
│   └── app.py                     # Aplikasi dashboard interaktif Streamlit
├── report/                        # Laporan artikel ilmiah (PDF 10–15 halaman)
├── slides/                        # Slide presentasi / pitch deck (8–12 slide)
├── requirements.txt               # Daftar dependensi Python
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
- Nashrul Arreva Nurhidayat (`41525010148`) — Project Lead
- Aabid Dzaki Fadhiilah (`41525010044`)
- Rizki Fauzi (`41525010092`)
- Putra Ramadhan Gunarso (`41525010059`)
- Ichsan Maulana (`41525010103`)
