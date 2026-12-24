# Design System Specification: Retail Customer Segmentation (Kelompok 3)

Diekstrak dari screenshot mockup pengguna (`1344x756`, metode sampling piksel `antislop-pixel` Output B) untuk dijadikan acuan implementasi `dashboard/app.py` dalam Bahasa Indonesia dengan 100% data riil dari `notebook/Tugas_Besar_DataScience.ipynb`.

## 1. `:root` Measured Tokens

```css
:root {
  /* Surfaces (sampled from mockup browser frame) */
  --color-canvas: #F5F4F0;
  --color-surface: #F8F7F3;
  --color-callout: #F2EEE5;
  --color-nav-track: #F1EDE4;
  --color-header-tint: #ECE8DF;

  /* Ink & Borders */
  --color-ink: #1A1A18;
  --color-ink-muted: #5C5953;
  --color-border: #DDD7CC;
  --color-border-strong: #C9C1B3;

  /* Primary Accent & 4 Segment Identities */
  --color-accent: #CA521B;           /* High-Value At Risk + active nav pill */
  --color-accent-tint: #F4E1D6;
  --color-recent: #2A67A5;           /* Recent / Promising */
  --color-recent-tint: #DCE6F2;
  --color-vip: #2E7D5B;              /* Loyal Repeaters (VIP) */
  --color-vip-tint: #DCEAE2;
  --color-hibernating: #7A828A;      /* Hibernating / Low Value */
  --color-hibernating-tint: #E6E5E1;

  /* Pastel Matrix Tints (sampled from mockup Table 3) */
  --matrix-blue: #D9E3EF;
  --matrix-green: #DEEBE1;
  --matrix-peach: #EED4CA;
  --matrix-amber: #F8EDE1;

  /* Typography */
  --font-ui: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
  --font-mono: 'IBM Plex Mono', ui-monospace, SFMono-Regular, monospace;

  /* Radii & Spacing */
  --radius-card: 10px;
  --radius-chip: 6px;
  --radius-pill: 999px;
}
```

## 2. Layout & Grid Structure

- **Tanpa sidebar permanen:** seluruh lebar viewport menjadi kanvas analitik kertas perkamen hangat (`#F5F4F0`).
- **Header atas:** Judul & subjudul di kiri, kapsul navigasi 3 tampilan (`#F1EDE4` dengan tab aktif `#CA521B` teks putih) di tengah, serta aksi `Ekspor CSV` + popover `Filter lanjutan` di kanan.
- **Baris filter segmen:** deretan chip horizontal berisi nama segmen + jumlah pelanggan riil (`All`, `High-Value At Risk`, `Recent / Promising`, `Loyal Repeaters VIP`, `Hibernating / Low Value`).
- **Grid utama asimetris 3 kolom (View 1):** `[1.05, 2.75, 2.05]`
  - **Kiri:** kartu callout editorial `#F2EEE5` berisi temuan Pareto utama.
  - **Tengah:** kartu peta sebaran klaster PCA 2D / RFM 3D dengan elips kovarians putus-putus, label centroid berbingkai, dan penanda kasus borderline `CUST83939`.
  - **Kanan (tumpukan 3 kartu):**
    1. Ringkasan KPI 2 panel dengan garis pemisah vertikal tipis.
    2. Stacked bar horizontal 100% (`Proporsi Omzet` vs `Proporsi Pelanggan`).
    3. Matriks profil rata-rata RFM (`K=4`) dengan tint pastel.
- **Footer diagnostik:** 2 baris tipis di bawah memuat metrik validasi model (`Silhouette`, `Davies-Bouldin`, `Calinski-Harabasz`, `Inertia`), audit borderline, dan transparansi dataset.

## 3. Typography & Contrast Pairs

- Teks utama `#1A1A18` di atas `#F5F4F0` / `#F8F7F3` (rasio kontras > 14:1).
- Teks sekunder `#5C5953` di atas `#F5F4F0` (rasio kontras > 6:1).
- Teks putih `#FFFFFF` di atas tombol/tab aktif `#CA521B` (rasio kontras ~4.6:1).
- Angka KPI, mata uang (`₹`), persen, dan `customer_id` selalu menggunakan `IBM Plex Mono` dengan `font-variant-numeric: tabular-nums`.

## 4. Koreksi Data Mockup terhadap Notebook Asli

Gambar mockup yang dibuat AI mengandung 3 angka/kolom halusinasi yang **wajib dikoreksi** ke output riil `notebook/Tugas_Besar_DataScience.ipynb`:

| Elemen pada Mockup | Tertulis di Gambar | Data Riil Notebook (Dipakai di Dashboard) |
| :--- | :--- | :--- |
| Grafik 2 (Stacked Bar) | `82% + 25%` dan `82% + 36%` (melebihi 100%) | 4 segmen riil: Omzet `82,7% / 10,6% / 3,5% / 3,1%` vs Pelanggan `36,9% / 15,4% / 1,9% / 45,8%` |
| Tabel 3 (Matriks RFM) | Kolom `Lower / Medium / Medium / Total` | Kolom riil: `Segmen / Recency / Freq / Monetary / % Omzet` |
| Footer Diagnostik | `Davies-Bouldin: 8.622` & `CUST83999` | `Davies-Bouldin: 0,672` & `CUST83939` |

## 5. Deviations

- Bahasa seluruh label UI diubah ke **Bahasa Indonesia** agar selaras dengan notebook dan laporan Kelompok 3.
- Nomor urut dekoratif `01 / 02 / 03` pada kapsul navigasi dan `1. / 2. / 3.` pada judul kartu dihilangkan agar tampilan lebih ringkas.
- Tombol `Export Report (PDF)` diganti menjadi **`Ekspor CSV`** yang benar-benar mengunduh dataset pelanggan hasil filter (tanpa tombol placebo).
