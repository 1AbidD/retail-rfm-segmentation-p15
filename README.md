<div align="center">

<img src="https://img.shields.io/badge/UNIVERSITAS%20MERCU%20BUANA-Sains%20Data%20(W152500014)-1A1A18?style=for-the-badge" alt="Universitas Mercu Buana" />
<img src="https://img.shields.io/badge/KELOMPOK%203-Mini%20Project%20P15-CA521B?style=for-the-badge" alt="Kelompok 3" />

<h1>Retail Customer Segmentation using RFM Analysis, K-Means Clustering &amp; PCA</h1>

<p>
  <strong>End-to-End Customer Analytics Pipeline &amp; Interactive WebGL Dashboard</strong><br />
  Mengelompokkan <strong>3.759 pelanggan unik</strong> dari <strong>3.831 transaksi valid (2020–2024)</strong> untuk mengarahkan anggaran promosi, melindungi <strong>82,7% omzet berisiko</strong>, dan mengoptimalkan kampanye retensi berbasis data.
</p>

<p>
  <a href="https://1abidd.github.io/retail-rfm-segmentation-p15/dashboard/">
    <img src="https://img.shields.io/badge/Live_Dashboard-GitHub_Pages-CA521B?style=for-the-badge&logo=githubpages&logoColor=white" alt="Live Dashboard" />
  </a>
  <a href="https://colab.research.google.com/github/1AbidD/retail-rfm-segmentation-p15/blob/main/notebook/Tugas_Besar_DataScience.ipynb">
    <img src="https://img.shields.io/badge/Open_in_Colab-Notebook-F9AB00?style=for-the-badge&logo=googlecolab&logoColor=white" alt="Open in Colab" />
  </a>
  <a href="report/Laporan_Artikel_Ilmiah_Kelompok3_RFM.pdf">
    <img src="https://img.shields.io/badge/Artikel_Ilmiah-PDF_15_Hlm-2A67A5?style=for-the-badge&logo=adobeacrobatreader&logoColor=white" alt="Scientific Paper PDF" />
  </a>
  <a href="slides/Presentasi_Kelompok3_RFM.pptx">
    <img src="https://img.shields.io/badge/Pitch_Deck-10_Slides-2E7D5B?style=for-the-badge&logo=microsoftpowerpoint&logoColor=white" alt="Pitch Deck" />
  </a>
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/Scikit--Learn-K--Means%20%7C%20Ward%20%7C%20GMM-F7931E?style=flat-square&logo=scikitlearn&logoColor=white" alt="Scikit-Learn" />
  <img src="https://img.shields.io/badge/Plotly-WebGL%202D%2F3D-3F4F75?style=flat-square&logo=plotly&logoColor=white" alt="Plotly" />
  <img src="https://img.shields.io/badge/Streamlit-Companion%20App-FF4B4B?style=flat-square&logo=streamlit&logoColor=white" alt="Streamlit" />
  <img src="https://img.shields.io/badge/Pandas%20%26%20NumPy-Data%20Pipeline-150458?style=flat-square&logo=pandas&logoColor=white" alt="Pandas & NumPy" />
</p>

<p>
  <a href="#1-business-problem">Business Problem</a> &nbsp;&bull;&nbsp;
  <a href="#2-end-to-end-pipeline">Pipeline</a> &nbsp;&bull;&nbsp;
  <a href="#3-key-results">Key Results</a> &nbsp;&bull;&nbsp;
  <a href="#4-visual-analysis-gallery">Visualizations</a> &nbsp;&bull;&nbsp;
  <a href="#5-interactive-dashboard">Dashboard</a> &nbsp;&bull;&nbsp;
  <a href="#6-repository-structure">Structure</a> &nbsp;&bull;&nbsp;
  <a href="#7-how-to-run">How to Run</a> &nbsp;&bull;&nbsp;
  <a href="#8-contributors--roles">Contributors</a>
</p>

<br />

<table>
  <tr>
    <td align="center" width="25%">
      <h3>3.759</h3>
      <strong>Pelanggan Unik</strong><br />
      <sub>dari 3.831 transaksi valid</sub>
    </td>
    <td align="center" width="25%">
      <h3>₹217,31 Juta</h3>
      <strong>Total Omzet Gross</strong><br />
      <sub>Periode 2020–2024 (INR)</sub>
    </td>
    <td align="center" width="25%">
      <h3>0,4347</h3>
      <strong>Silhouette Score</strong><br />
      <sub>K-Means (K=4) &bull; DBI 0,6718</sub>
    </td>
    <td align="center" width="25%">
      <h3>82,7%</h3>
      <strong>Konsentrasi Omzet</strong><br />
      <sub>Efek Pareto &bull; 36,9% pelanggan</sub>
    </td>
  </tr>
</table>

<br />

<a href="https://1abidd.github.io/retail-rfm-segmentation-p15/dashboard/">
  <img src="dashboard/figures/06_dashboard_3_grafik.png" alt="Ringkasan Dashboard Segmentasi RFM Kelompok 3: Peta Klaster PCA 2D, Kesenjangan Pareto, dan Matriks Profil RFM" width="100%" />
</a>
<p><sub><em>Ringkasan 3 visualisasi utama: (1) Peta Klaster PCA 2D (69,94% varians), (2) Efek Pareto Proporsi Omzet vs Pelanggan, dan (3) Matriks Profil Rata-Rata RFM per Segmen.</em></sub></p>

</div>

---

## 1. Business Problem

Perusahaan ritel dan *e-commerce* sering membagikan anggaran iklan dan diskon secara merata ke seluruh basis pelanggan. Pola promosi massal ini menyebabkan pemborosan pada pelanggan pasif bernilai belanja rendah, sementara pelanggan berdaya beli tinggi yang mulai berhenti bertransaksi (*churn risk*) luput dari intervensi dini.

Proyek ini membangun alur kerja sains data *end-to-end* berbasis **RFM (*Recency, Frequency, Monetary*)**, **K-Means Clustering**, dan **Principal Component Analysis (PCA)** pada dataset transaksi ritel 5 tahun (`2020–2024`, mata uang **INR / ₹**) untuk memetakan pelanggan ke dalam segmen perilaku yang terukur dan langsung dapat diterjemahkan menjadi prioritas alokasi anggaran promosi.

> [!IMPORTANT]
> **Temuan Bisnis Utama (Efek Pareto):** Segmen **High-Value At Risk** hanya mencakup **36,92%** basis pelanggan (**1.388 orang**), tetapi menopang **82,69% total omzet (₹179,70 juta)** dengan rata-rata tidak berbelanja selama **1.014 hari**. Melindungi segmen ini melalui kampanye *win-back* terpersonalisasi pada kategori **Electronics (60,1%)** dan **Furniture (23,9%)** adalah prioritas tertinggi tim pemasaran.

<table>
  <thead>
    <tr>
      <th align="left">Dimensi Dataset</th>
      <th align="left">Ringkasan Audit &amp; Pembersihan Data</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Sumber &amp; Skala</strong></td>
      <td><code>data/retail_sales_dataset.csv</code> — <code>4.310</code> baris &times; <code>21</code> kolom (<code>2020-01-01</code> s/d <code>2024-12-30</code>, 20 kota di India, satuan <strong>INR / ₹</strong>)</td>
    </tr>
    <tr>
      <td><strong>Data Hygiene</strong></td>
      <td>Menghapus <code>30</code> baris kosong total, <code>80</code> <code>order_id</code> duplikat (<code>109</code> baris identik), <code>346</code> pesanan <code>Cancelled</code>, dan <code>26</code> transaksi kuantitas korup (<code>-1, 0, 999</code>) &rarr; tersisa <strong><code>3.831</code> transaksi valid</strong> dari <strong><code>3.759</code> pelanggan unik</strong></td>
    </tr>
    <tr>
      <td><strong>Normalisasi Format</strong></td>
      <td>Menyatukan <code>3</code> format tanggal campuran (<code>0</code> NaT), menyeragamkan <code>11</code> variasi <code>gender</code> &rarr; <code>3</code> kelas dan <code>9</code> variasi <code>order_status</code> &rarr; <code>5</code> kelas; imputasi median khusus fitur EDA (<code>age</code>, <code>shipping_cost</code>, <code>days_to_ship</code>)</td>
    </tr>
    <tr>
      <td><strong>Transparansi Gross RFM</strong></td>
      <td>Status <code>Returned</code> (<code>607</code> / <code>15,84%</code>) dan <code>Pending</code> (<code>183</code> / <code>4,78%</code>) dipertahankan untuk menjaga sinyal <em>gross purchase engagement</em> agar jumlah <em>repeat buyer</em> tidak menyusut drastis (<code>71</code> &rarr; <code>52</code>). Dokumentasi lengkap tersedia di <a href="data/kamus_data.md"><code>data/kamus_data.md</code></a>.</td>
    </tr>
  </tbody>
</table>

---

## 2. End-to-End Pipeline

```mermaid
flowchart LR
    A["Raw Dataset<br/>4.310 baris x 21 kolom"] --> B["Data Cleaning<br/>Drop duplikat, Cancelled,<br/>&amp; qty invalid"]
    B --> C["Valid RFM Data<br/>3.831 transaksi<br/>3.759 pelanggan"]
    C --> D["Feature Engineering<br/>RFM + log1p + StandardScaler<br/>Monetary skew: 3,78 → 0,04"]
    D --> E["Model Comparison (K=4)<br/>K-Means vs Ward vs GMM<br/>Best Silhouette: 0,4347"]
    E --> F["PCA 2D &amp; Error Audit<br/>69,94% Variance<br/>48 kasus Silhouette &lt; 0"]
    F --> G["Interactive Dashboard<br/>GitHub Pages (WebGL)<br/>&amp; Streamlit App"]
```

<table>
  <tr>
    <td width="50%" valign="top">
      <strong>Penanganan Outlier &amp; Skewness (IQR + <code>log1p</code>)</strong><br />
      Sebanyak <strong>519 pelanggan (13,81%)</strong> terdeteksi sebagai outlier pada <code>Monetary</code> (di atas <code>₹128.962</code>, maks <code>₹1,18 juta</code>). Outlier ini adalah pembelanja bernilai tinggi (inti analisis Pareto), sehingga <strong>tidak dihapus</strong>, melainkan diredam dengan <code>np.log1p</code> lalu distandarisasi (<code>StandardScaler</code>), menurunkan <em>skewness</em> <code>Monetary</code> dari <strong>3,78 &rarr; 0,04</strong>.
    </td>
    <td width="50%" valign="top">
      <strong>Justifikasi Pemilihan <code>K = 4</code></strong><br />
      Meskipun <code>K = 2</code> mencatat Silhouette tertinggi (<code>0,7758</code>), pembagian tersebut hanya memisahkan <code>71</code> <em>repeat buyer</em> dari <code>3.688</code> pembeli tunggal (<code>98,11%</code>). <strong><code>K = 4</code></strong> dipilih karena berada tepat di titik siku <em>Elbow</em> (<em>inertia</em> <code>4.938,6 &rarr; 2.915,7</code>), puncak lokal Silhouette untuk <code>K &ge; 3</code> (<code>0,4347</code>), dan menghasilkan 4 segmen promo yang tajam.
    </td>
  </tr>
</table>

---

## 3. Key Results

### 3.1 Komparasi Model Clustering (`K = 4`)

K-Means dibandingkan secara langsung dengan dua algoritma berbeda paradigma (hierarkis dan probabilistik) pada ruang fitur RFM terstandarisasi yang identik:

| Algoritma (`K = 4`) | Silhouette Score (&uarr;) | Davies-Bouldin Index (&darr;) | Calinski-Harabasz (&uarr;) | Distribusi Anggota Klaster | Status |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **K-Means (`K = 4`)** | **0,4347** | **0,6718** | **3.589,47** | `71` / `1.721` / `1.388` / `579` | ![Winner](https://img.shields.io/badge/Terpilih-2E7D5B?style=flat-square) |
| Agglomerative Ward (`K = 4`) | 0,3795 | 0,7945 | 2.935,14 | `942` / `1.028` / `1.718` / `71` | Baseline 1 |
| Gaussian Mixture Model (`K = 4`) | 0,3040 | 0,9245 | 1.912,81 | `407` / `2.354` / `927` / `71` | Baseline 2 |

> [!TIP]
> **K-Means unggul konsisten di ketiga metrik validasi internal sekaligus** (+0,0552 Silhouette atas Agglomerative Ward dan +0,1307 atas GMM), sementara ketiga algoritma sepakat memisahkan `71` pelanggan *repeat buyer* ke dalam satu klaster tersendiri.

### 3.2 Profil 4 Segmen Bisnis & Playbook Strategi Promo (`K-Means, K = 4`)

| Prioritas | Segmen Bisnis | Pelanggan (%) | Recency (Mean) | Frequency | Monetary (Mean) | Total Omzet (% Share) | Rekomendasi Aksi Pemasaran |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **P1** | 🟠 **High-Value At Risk** | `1.388` (**36,92%**) | `1.013,9 hr` | `1,00x` | `₹129.466,73` | `₹179,70 Jt` (**82,69%**) | Kampanye *win-back* terpersonalisasi (fokus *Electronics/Furniture*), penawaran eksklusif, & survei alasan *churn* |
| **P2** | 🔵 **Recent / Promising** | `579` (15,40%) | `153,7 hr` | `1,00x` | `₹39.835,08` | `₹23,06 Jt` (10,61%) | Program *onboarding* pasca-pembelian & voucher diskon pembelian ke-2 berbatas waktu (konversi *repeat buyer*) |
| **P3** | 🟢 **Loyal Repeaters (VIP)** | `71` (1,89%) | `650,1 hr` | `2,01x` | `₹108.547,29` | `₹7,71 Jt` (3,55%) | Program keanggotaan VIP, *early access* produk baru, & *upselling bundle* premium untuk menjaga LTV |
| **P4** | ⚪ **Hibernating / Low Value** | `1.721` (45,78%) | `1.073,9 hr` | `1,00x` | `₹3.974,37` | `₹6,84 Jt` (3,15%) | Hindari iklan berbayar mahal; gunakan otomasi email berbiaya rendah & promo *clearance/bundle* hemat |

### 3.3 Error Analysis & Audit Kasus Borderline (Bahan M2)

Audit *Silhouette Coefficient* per pelanggan mengidentifikasi **48 pelanggan (1,28%)** dengan skor `Silhouette < 0` (*overlap* batas klaster) dan **252 pelanggan (6,70%)** di zona *borderline* (`Silhouette < 0,1`). Seluruh 5 kasus terendah berada di segmen **Recent / Promising** karena **98,11%** pelanggan memiliki `Frequency = 1` dan K-Means membentuk batas sferis kaku di sekitar *centroid*.

<details>
<summary><strong>Lihat Tabel Top-5 Kasus Borderline &amp; Bobot PCA Loadings (Klik untuk membuka)</strong></summary>

<br />

#### Top-5 Pelanggan dengan Skor Silhouette Terendah (`data/processed/top5_error_analysis.csv`)

| Customer ID | Recency | Freq | Monetary (INR) | Segmen Terpilih | Tetangga Terdekat | Silhouette | Catatan Audit |
| :--- | :---: | :---: | :---: | :--- | :--- | :---: | :--- |
| **`CUST83939`** | `344 hr` | `1x` | `₹20.228,50` | Recent / Promising | High-Value At Risk | `-0,093` | Titik transisi Recency ~1 tahun (di-pin di Dashboard) |
| **`CUST19728`** | `367 hr` | `1x` | `₹9.153,05` | Recent / Promising | Hibernating / Low Value | `-0,087` | Mulai memasuki zona pasif dengan belanja menengah-rendah |
| **`CUST89097`** | `292 hr` | `1x` | `₹2.055,62` | Recent / Promising | Hibernating / Low Value | `-0,086` | Nilai belanja kecil mendekati profil Hibernating |
| **`CUST86469`** | `366 hr` | `1x` | `₹9.118,63` | Recent / Promising | Hibernating / Low Value | `-0,085` | Profil hampir identik dengan `CUST19728` di batas 1 tahun |
| **`CUST40746`** | `202 hr` | `1x` | `₹188.753,55` | Recent / Promising | High-Value At Risk | `-0,081` | **Perlu pantauan khusus:** belanja sangat besar di zona transisi |

#### Bobot Proyeksi PCA 2D (`69,94%` Total Varians)

| Fitur RFM (`log1p` + `StandardScaler`) | PC1 (`37,75%` Varians — Nilai &amp; Keaktifan) | PC2 (`32,19%` Varians — Lama Pasif &amp; Skala Belanja) |
| :--- | :---: | :---: |
| `Recency (log)` | `-0,48` | `+0,85` |
| `Frequency (log)` | `+0,65` | `+0,16` |
| `Monetary (log)` | `+0,60` | `+0,50` |

</details>

---

## 4. Visual Analysis Gallery

Seluruh 6 grafik analisis beresolusi tinggi (`150 DPI`) diekspor langsung dari `notebook/Tugas_Besar_DataScience.ipynb` ke direktori [`dashboard/figures/`](dashboard/figures/):

<details open>
<summary><strong>Pemilihan K Optimal &amp; Komparasi 3 Algoritma Clustering</strong></summary>
<br />
<table>
  <tr>
    <td width="50%" align="center">
      <img src="dashboard/figures/03_elbow_silhouette.png" alt="Kurva Elbow dan Silhouette Score K=2 hingga K=7" width="100%" /><br />
      <sub><strong>Elbow &amp; Silhouette (K = 2–7):</strong> Titik siku inertia di <code>2.915,65</code> &amp; puncak lokal Silhouette <code>0,4347</code> pada <code>K = 4</code>.</sub>
    </td>
    <td width="50%" align="center">
      <img src="dashboard/figures/04_komparasi_model.png" alt="Komparasi 3 Model Clustering pada K=4" width="100%" /><br />
      <sub><strong>Komparasi 3 Model (K = 4):</strong> K-Means unggul di Silhouette, Davies-Bouldin, &amp; Calinski-Harabasz.</sub>
    </td>
  </tr>
</table>
</details>

<details>
<summary><strong>Exploratory Data Analysis (EDA) &amp; Transformasi RFM <code>log1p</code></strong></summary>
<br />
<p align="center">
  <img src="dashboard/figures/01_eda_ringkasan.png" alt="Ringkasan EDA: Tren Penjualan Tahunan, Omzet Kategori, dan Status Pesanan" width="100%" /><br />
  <sub><strong>Ringkasan EDA:</strong> Omzet tumbuh dari <code>₹35,3 Jt</code> (2020) ke <code>₹48,2 Jt</code> (2024); <em>Electronics</em> (60,1%) &amp; <em>Furniture</em> (23,9%) mendominasi 84,0% omzet.</sub>
</p>
<br />
<p align="center">
  <img src="dashboard/figures/02_rfm_log_transform.png" alt="Distribusi RFM Sebelum dan Sesudah Transformasi log1p" width="100%" /><br />
  <sub><strong>Transformasi <code>log1p</code>:</strong> Kemencengan <code>Monetary</code> turun drastis dari <code>3,78</code> menjadi <code>0,04</code> tanpa menghapus 519 pembelanja VIP.</sub>
</p>
</details>

<details>
<summary><strong>Distribusi Silhouette Plot per Klaster &amp; Audit Batas Klaster</strong></summary>
<br />
<p align="center">
  <img src="dashboard/figures/05_silhouette_plot.png" alt="Silhouette Plot per Klaster K-Means K=4" width="85%" /><br />
  <sub><strong>Silhouette Plot (K = 4):</strong> Rata-rata global <code>0,435</code> dengan area negatif kecil pada Klaster 3 (<em>Recent / Promising</em>) yang diaudit pada bagian Error Analysis.</sub>
</p>
</details>

---

## 5. Interactive Dashboard

Hasil segmentasi dipublikasikan dalam **dua mode antarmuka** dengan sistem desain editorial yang terdokumentasi di [`design.md`](design.md):

<table>
  <thead>
    <tr>
      <th align="left" width="50%">Web Dashboard Statis — GitHub Pages (Rekomendasi)</th>
      <th align="left" width="50%">Companion App — Streamlit (Lokal)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td valign="top">
        <p><strong>Akses langsung tanpa instalasi:</strong><br />
        <a href="https://1abidd.github.io/retail-rfm-segmentation-p15/dashboard/"><code>1abidd.github.io/retail-rfm-segmentation-p15/dashboard/</code></a></p>
        <ul>
          <li><strong>WebGL Acceleration (<code>Plotly scattergl</code>):</strong> Memetakan <code>3.759</code> titik pelanggan tanpa lag.</li>
          <li><strong>3 Tab Analitik:</strong> <em>Ringkasan &amp; Peta Klaster</em> (toggle <strong>PCA 2D / RFM 3D</strong> + elips kovarians &amp; pin <code>CUST83939</code>), <em>Strategi Promo &amp; Customer Explorer</em> (pencarian ID, sorting, paginasi), dan <em>Validasi Model &amp; Inspektor M2</em>.</li>
          <li><strong>Filter Lanjutan &amp; Ekspor CSV:</strong> Filter segmen, slider Recency/Monetary, dan unduh CSV hasil filter secara instan.</li>
        </ul>
      </td>
      <td valign="top">
        <p><strong>Berkas sumber:</strong><br />
        <a href="dashboard/app.py"><code>dashboard/app.py</code></a> + <a href=".streamlit/config.toml"><code>.streamlit/config.toml</code></a></p>
        <ul>
          <li>Prototipe interaktif berbasis Python (<code>Streamlit</code> + <code>Plotly</code>) yang membaca <code>data/retail_sales_dataset.csv</code> lalu menjalankan pipeline RFM dengan <code>@st.cache_data</code>. Versi web statis (<code>index.html</code> + <code>app.js</code>) membaca data terolah lewat <code>dashboard/data.js</code>, hasil ekspor dari <code>data/processed/*.csv</code>.</li>
          <li>Selaras dengan token desain perkamen hangat (<code>#F5F4F0</code>), aksen segmen konsisten, dan tipografi tabular monospaced (<code>IBM Plex Mono</code>).</li>
          <li>Ideal untuk eksperimen lokal, demonstrasi kelas, atau integrasi langsung dengan pipeline Python.</li>
        </ul>
      </td>
    </tr>
  </tbody>
</table>

---

## 6. Repository Structure

```text
retail-rfm-segmentation-p15/
├── .github/workflows/
│   └── pages.yml                                    # Workflow deploy dashboard statis ke GitHub Pages
├── .streamlit/
│   └── config.toml                                  # Konfigurasi tema native Streamlit
├── data/
│   ├── retail_sales_dataset.csv                     # Dataset mentah transaksi ritel (4.310 baris × 21 kolom)
│   ├── kamus_data.md                                # Kamus data lengkap (mentah & hasil olahan)
│   └── processed/                                   # Artefak CSV hasil pipeline RFM & clustering
│       ├── rfm_segmented.csv                        # 3.759 pelanggan + label segmen, PCA1/2, Silhouette
│       ├── segment_profile.csv                      # Profil RFM, pangsa omzet, prioritas, & strategi promo
│       ├── model_comparison.csv                     # Komparasi metrik K-Means vs Ward vs GMM (K=4)
│       └── top5_error_analysis.csv                  # Top-5 kasus borderline (audit M2)
├── notebook/
│   └── Tugas_Besar_DataScience.ipynb                # Notebook end-to-end (22 cells, Restart & Run All tested)
├── dashboard/
│   ├── index.html                                   # Dashboard interaktif web statis (GitHub Pages)
│   ├── app.js / styles.css / data.js                # Logic Plotly WebGL, styling editorial, & bundel data
│   ├── app.py                                       # Companion dashboard interaktif Streamlit
│   └── figures/                                     # 6 grafik visualisasi hasil analisis (150 DPI)
├── report/
│   ├── Laporan_Artikel_Ilmiah_Kelompok3_RFM.pdf     # Laporan artikel ilmiah (15 halaman, format APA 7)
│   └── Laporan_Artikel_Ilmiah_Kelompok3_RFM.docx    # Dokumen sumber artikel ilmiah
├── slides/
│   └── Presentasi_Kelompok3_RFM.pptx                # Pitch deck presentasi kelompok (10 slide)
├── design.md                                        # Spesifikasi sistem desain dashboard & audit data
├── requirements.txt                                 # Daftar dependensi Python
└── README.md
```

<details>
<summary><strong>Keterbatasan Model &amp; Saran Pengembangan Lanjutan</strong></summary>

1. **Dominasi Pembeli Tunggal (`98,11%`):** Sebanyak `3.688` dari `3.759` pelanggan hanya bertransaksi 1 kali selama 5 tahun, sehingga variasi dimensi `Frequency` sangat sempit dan batas klaster bertumpu pada `Recency` dan `Monetary`.
2. **Kebijakan Gross RFM:** Mempertahankan `607` transaksi `Returned` (`15,84%`) dan `183` `Pending` (`4,78%`) membuat nilai omzet merepresentasikan *gross engagement*, bukan pendapatan kas bersih (*net revenue*).
3. **Asumsi Batas Sferis K-Means:** Menimbulkan `48` titik tumpang tindih (`Silhouette < 0`) di zona transisi antar segmen. Pengembangan lanjutan disarankan menambahkan fitur **rasio retur per pelanggan**, **kategori produk favorit**, dan **margin laba bersih**, serta menjalankan kalibrasi ulang klaster tiap kuartal.

</details>

---

## 7. How to Run

### A. Akses Langsung (Tanpa Instalasi)
Buka dashboard interaktif langsung di browser melalui GitHub Pages:
> **[https://1abidd.github.io/retail-rfm-segmentation-p15/dashboard/](https://1abidd.github.io/retail-rfm-segmentation-p15/dashboard/)**

### B. Menjalankan Streamlit Dashboard di Lokal
```bash
# 1. Clone repositori
git clone https://github.com/1AbidD/retail-rfm-segmentation-p15.git
cd retail-rfm-segmentation-p15

# 2. Instal dependensi Python
pip install -r requirements.txt

# 3. Jalankan aplikasi Streamlit
streamlit run dashboard/app.py
```

### C. Menjalankan Dashboard Web Statis di Lokal
```bash
python -m http.server 8000
# Lalu buka http://localhost:8000/dashboard/ di browser
```

### D. Reproduksi Pipeline Analisis (Notebook)
Buka [`notebook/Tugas_Besar_DataScience.ipynb`](notebook/Tugas_Besar_DataScience.ipynb) secara lokal (Jupyter/VS Code) atau melalui **[Google Colab](https://colab.research.google.com/github/1AbidD/retail-rfm-segmentation-p15/blob/main/notebook/Tugas_Besar_DataScience.ipynb)**, lalu jalankan **Restart & Run All**. Resolver path di dalam notebook secara otomatis mendeteksi `data/retail_sales_dataset.csv` maupun `/content/retail_sales_dataset.csv`.

---

## 8. Contributors & Roles

| No | Nama Lengkap | NIM | Peran | Tanggung Jawab Utama |
| :-: | :--- | :---: | :--- | :--- |
| 1 | **Nashrul Arreva Nurhidayat** | `41525010148` | **Project Lead &amp; Business Analyst** | Koordinasi tim, perumusan masalah bisnis, validasi strategi promo 4 segmen &amp; Efek Pareto, serta finalisasi LK kelompok |
| 2 | **Aabid Dzaki Fadhiilah** | `41525010044` | **Dashboard Developer &amp; Scientific Writer** | Pengembangan dashboard interaktif (GitHub Pages WebGL &amp; Streamlit), sistem desain (`design.md`), laporan artikel ilmiah (`report/`), &amp; pitch deck (`slides/`) |
| 3 | **Rizki Fauzi** | `41525010092` | **EDA &amp; RFM Analyst** | Analisis statistik deskriptif, visualisasi EDA, perhitungan fitur RFM, penanganan 519 outlier Monetary (`log1p` + `StandardScaler`), &amp; pemilihan `K` optimal |
| 4 | **Putra Ramadhan Gunarso** | `41525010059` | **Machine Learning Modeler &amp; Evaluator** | Komparasi 3 algoritma clustering (K-Means vs Agglomerative Ward vs GMM), reduksi dimensi PCA 2D, evaluasi metrik internal, &amp; *Error Analysis* kasus *borderline* |
| 5 | **Ichsan Maulana** | `41525010103` | **Data Engineer &amp; Repository Maintainer** | Audit kualitas data &amp; cleaning, ekspor `data/processed/`, grafik `dashboard/figures/`, kamus data (`data/kamus_data.md`), serta pemeliharaan &amp; dokumentasi repositori GitHub |

---

<div align="center">
  <p>
    <strong>Mini Project Pertemuan 15 — Mata Kuliah Sains Data (<code>W152500014</code>)</strong><br />
    Program Studi Teknik Informatika &bull; Fakultas Ilmu Komputer &bull; Universitas Mercu Buana<br />
    <sub>Dosen Pengampu: Sukma Wardhana, S.Kom., M.Kom. &bull; Kurikulum 2025</sub>
  </p>
</div>
