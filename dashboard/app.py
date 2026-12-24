"""Dashboard Segmentasi Pelanggan Ritel (RFM + K-Means + PCA), Kelompok 3.

Implementasi mengikuti spesifikasi design.md (ekstraksi antislop-pixel dari
mockup pengguna) dalam Bahasa Indonesia dengan 100% pipeline dan angka riil
dari notebook/Tugas_Besar_DataScience.ipynb.
"""

from html import escape
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import (
    calinski_harabasz_score,
    davies_bouldin_score,
    silhouette_samples,
    silhouette_score,
)
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler

# Token terukur dari design.md (hasil sampling mockup)
TOKEN_CANVAS = "#F5F4F0"
TOKEN_SURFACE = "#F8F7F3"
TOKEN_CALLOUT = "#F2EEE5"
TOKEN_INK = "#1A1A18"
TOKEN_MUTED = "#5C5953"
TOKEN_BORDER = "#DDD7CC"
TOKEN_ACCENT = "#CA521B"
TOKEN_BLUE = "#2A67A5"
TOKEN_VIP = "#2E7D5B"
TOKEN_SLATE = "#7A828A"

SEG_PALETTE = {
    "High-Value At Risk": TOKEN_ACCENT,
    "Recent / Promising": TOKEN_BLUE,
    "Loyal Repeaters (VIP)": TOKEN_VIP,
    "Hibernating / Low Value": TOKEN_SLATE,
}

SEG_SHORT = {
    "High-Value At Risk": "High-Value At Risk",
    "Recent / Promising": "Recent / Promising",
    "Loyal Repeaters (VIP)": "Loyal VIP",
    "Hibernating / Low Value": "Hibernating",
}

SEG_SYMBOLS = {
    "High-Value At Risk": "diamond",
    "Recent / Promising": "circle",
    "Loyal Repeaters (VIP)": "cross",
    "Hibernating / Low Value": "square",
}

SEG_LABEL_OFFSETS = {
    "High-Value At Risk": (-56, -48),
    "Recent / Promising": (58, 34),
    "Loyal Repeaters (VIP)": (26, -34),
    "Hibernating / Low Value": (-58, 28),
}

PLOTLY_CONFIG = {
    "displayModeBar": "hover",
    "displaylogo": False,
    "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"],
}

CANDIDATE_PATHS = [
    Path(__file__).resolve().parent.parent / "data" / "retail_sales_dataset.csv",
    Path("data/retail_sales_dataset.csv"),
    Path("../data/retail_sales_dataset.csv"),
]

OPTIMAL_K = 4

# =========================================================================
# Streamlit Custom Components v2 (CCv2) + Anime.js v4
# Terdaftar satu kali di level modul agar tidak re-register saat rerun.
# =========================================================================

_ANIME_LOADER_JS = """
const loadAnime = () => {
  if (!window.__animeV4Promise) {
    window.__animeV4Promise = import("https://cdn.jsdelivr.net/npm/animejs@4/+esm");
  }
  return window.__animeV4Promise;
};
const prefersReducedMotion = () =>
  Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
const fmtId = (val, decimals = 0) => {
  const parts = Number(val).toFixed(decimals).split(".");
  parts[0] = parts[0].replace(/\\B(?=(\\d{3})+(?!\\d))/g, ".");
  return decimals > 0 ? parts.join(",") : parts[0];
};
"""

_ANIME_CALLOUT = st.components.v2.component(
    "kelompok3_anime_callout",
    html="""
<div class="ed-callout">
  <p class="ed-callout-title" id="co-title"></p>
  <p class="ed-callout-body" id="co-body"></p>
</div>
""",
    css=f"""
.ed-callout {{
  background: {TOKEN_CALLOUT};
  border: 1px solid {TOKEN_BORDER};
  border-radius: 10px;
  padding: 12px 16px;
  color: {TOKEN_INK};
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
  display: flex;
  flex-wrap: wrap;
  gap: 6px 18px;
  align-items: baseline;
  box-sizing: border-box;
}}
.ed-callout-title {{
  font-size: 14.5px;
  font-weight: 700;
  line-height: 1.35;
  margin: 0;
  letter-spacing: -0.01em;
  color: {TOKEN_INK};
}}
.ed-callout-body {{
  font-size: 12.5px;
  line-height: 1.45;
  color: {TOKEN_MUTED};
  margin: 0;
}}
""",
    js=_ANIME_LOADER_JS + """
const prevSig = new WeakMap();
export default function (component) {
  const { data, parentElement } = component;
  const card = parentElement.querySelector(".ed-callout");
  const titleEl = parentElement.querySelector("#co-title");
  const bodyEl = parentElement.querySelector("#co-body");
  if (!card || !titleEl || !bodyEl || !data) return;

  const title = String(data.title ?? "");
  const body = String(data.body ?? "");
  const sig = title + "||" + body;

  titleEl.textContent = title;
  bodyEl.textContent = body;

  if (prevSig.get(parentElement) === sig) return;
  prevSig.set(parentElement, sig);

  if (prefersReducedMotion()) {
    card.style.opacity = "1";
    card.style.transform = "none";
    return;
  }

  let anim = null;
  let cancelled = false;
  (async () => {
    try {
      const { animate } = await loadAnime();
      if (cancelled) return;
      anim = animate(card, {
        opacity: [0.35, 1],
        translateY: [6, 0],
        duration: 380,
        ease: "outExpo",
      });
    } catch (_err) {
      card.style.opacity = "1";
      card.style.transform = "none";
    }
  })();

  return () => {
    cancelled = true;
    anim?.pause?.();
  };
}
""",
    isolate_styles=True,
)

_ANIME_KPI = st.components.v2.component(
    "kelompok3_anime_kpi",
    html="""
<div class="ed-kpi-card">
  <div>
    <div class="ed-kpi-label">Pelanggan dianalisis</div>
    <div class="ed-kpi-value" id="kpi-n">0</div>
    <div class="ed-kpi-sub" id="kpi-sub-order"></div>
    <div class="ed-kpi-label">Total omzet (INR)</div>
    <div class="ed-kpi-value" id="kpi-rev">₹0</div>
    <div class="ed-kpi-sub last" id="kpi-sub-rev"></div>
  </div>
  <div class="ed-kpi-right">
    <div class="ed-kpi-label">Silhouette K-Means (K=4)</div>
    <div class="ed-kpi-value" id="kpi-sil">0,0000</div>
    <div class="ed-kpi-sub last" id="kpi-sub-pca"></div>
  </div>
</div>
""",
    css=f"""
.ed-kpi-card {{
  background: {TOKEN_SURFACE};
  border: 1px solid {TOKEN_BORDER};
  border-radius: 10px;
  padding: 14px 16px;
  display: grid;
  grid-template-columns: 1.15fr 0.85fr;
  gap: 12px;
  align-items: center;
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
  box-sizing: border-box;
}}
.ed-kpi-right {{
  border-left: 1px solid {TOKEN_BORDER};
  padding-left: 12px;
}}
.ed-kpi-label {{
  font-size: 11.5px;
  color: {TOKEN_MUTED};
  margin-bottom: 2px;
}}
.ed-kpi-value {{
  font-family: 'IBM Plex Mono', ui-monospace, monospace;
  font-size: 19px;
  font-weight: 600;
  color: {TOKEN_INK};
  font-variant-numeric: tabular-nums;
  line-height: 1.2;
}}
.ed-kpi-sub {{
  font-size: 10.5px;
  color: {TOKEN_MUTED};
  margin-top: 2px;
  margin-bottom: 8px;
}}
.ed-kpi-sub.last {{
  margin-bottom: 0;
}}
@media (max-width: 440px) {{
  .ed-kpi-card {{
    grid-template-columns: 1fr;
  }}
  .ed-kpi-right {{
    border-left: none;
    border-top: 1px solid {TOKEN_BORDER};
    padding-left: 0;
    padding-top: 10px;
  }}
}}
""",
    js=_ANIME_LOADER_JS + """
const prevVals = new WeakMap();
const formatRev = (val) => (val >= 1000000 ? `₹${fmtId(val / 1e6, 2)}M` : `₹${fmtId(val, 0)}`);

export default function (component) {
  const { data, parentElement } = component;
  if (!data) return;

  const nEl = parentElement.querySelector("#kpi-n");
  const revEl = parentElement.querySelector("#kpi-rev");
  const silEl = parentElement.querySelector("#kpi-sil");
  const subOrderEl = parentElement.querySelector("#kpi-sub-order");
  const subRevEl = parentElement.querySelector("#kpi-sub-rev");
  const subPcaEl = parentElement.querySelector("#kpi-sub-pca");
  if (!nEl || !revEl || !silEl) return;

  const targetN = Number(data.n_sel ?? 0);
  const targetRev = Number(data.rev_sel ?? 0);
  const targetSil = Number(data.sil_final ?? 0);
  subOrderEl.textContent = String(data.sub_order ?? "");
  subRevEl.textContent = String(data.sub_rev ?? "");
  subPcaEl.textContent = String(data.sub_pca ?? "");

  const prev = prevVals.get(parentElement);
  const same = prev && prev.n === targetN && Math.abs(prev.rev - targetRev) < 0.01 && Math.abs(prev.sil - targetSil) < 0.0001;
  if (same) {
    nEl.textContent = fmtId(targetN, 0);
    revEl.textContent = formatRev(targetRev);
    silEl.textContent = fmtId(targetSil, 4);
    return;
  }

  const start = prev || { n: 0, rev: 0, sil: 0 };
  prevVals.set(parentElement, { n: targetN, rev: targetRev, sil: targetSil });

  // Render final values immediately as safe fallback before async Anime.js load
  nEl.textContent = fmtId(targetN, 0);
  revEl.textContent = formatRev(targetRev);
  silEl.textContent = fmtId(targetSil, 4);

  if (prefersReducedMotion()) return;

  let anim = null;
  let cancelled = false;
  (async () => {
    try {
      const { animate } = await loadAnime();
      if (cancelled) return;
      const state = { n: start.n, rev: start.rev, sil: start.sil };
      anim = animate(state, {
        n: targetN,
        rev: targetRev,
        sil: targetSil,
        duration: 600,
        ease: "outExpo",
        onUpdate: () => {
          nEl.textContent = fmtId(Math.round(state.n), 0);
          revEl.textContent = formatRev(state.rev);
          silEl.textContent = fmtId(state.sil, 4);
        },
        onComplete: () => {
          nEl.textContent = fmtId(targetN, 0);
          revEl.textContent = formatRev(targetRev);
          silEl.textContent = fmtId(targetSil, 4);
        },
      });
    } catch (_err) {
      nEl.textContent = fmtId(targetN, 0);
      revEl.textContent = formatRev(targetRev);
      silEl.textContent = fmtId(targetSil, 4);
    }
  })();

  return () => {
    cancelled = true;
    anim?.pause?.();
  };
}
""",
    isolate_styles=True,
)

_ANIME_MATRIX = st.components.v2.component(
    "kelompok3_anime_matrix",
    html="""
<div class="ed-matrix-card">
  <p class="ed-panel-title" id="mx-title"></p>
  <div class="ed-matrix-wrap">
    <table class="ed-matrix">
      <thead>
        <tr>
          <th>Segmen</th>
          <th class="num">Recency</th>
          <th class="num">Freq</th>
          <th class="num">Monetary</th>
          <th class="num">Omzet</th>
        </tr>
      </thead>
      <tbody id="mx-body"></tbody>
    </table>
  </div>
</div>
""",
    css=f"""
.ed-matrix-card {{
  background: {TOKEN_SURFACE};
  border: 1px solid {TOKEN_BORDER};
  border-radius: 10px;
  padding: 12px 14px;
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
  box-sizing: border-box;
}}
.ed-panel-title {{
  font-size: 13.5px;
  font-weight: 700;
  color: {TOKEN_INK};
  margin: 0 0 8px 0;
}}
.ed-matrix-wrap {{
  width: 100%;
  overflow-x: auto;
}}
.ed-matrix {{
  width: 100%;
  border-collapse: collapse;
  font-size: 11.5px;
  color: {TOKEN_INK};
}}
.ed-matrix th {{
  background: #ECE8DF;
  border: 1px solid {TOKEN_BORDER};
  padding: 6px 6px;
  text-align: left;
  font-weight: 600;
  color: {TOKEN_INK};
  white-space: nowrap;
}}
.ed-matrix th.num {{
  text-align: right;
}}
.ed-matrix td {{
  border: 1px solid {TOKEN_BORDER};
  padding: 6px 6px;
  white-space: nowrap;
  transition: filter 150ms ease;
}}
.ed-matrix tbody tr:hover td {{
  filter: brightness(0.96);
}}
.ed-matrix td.num {{
  font-family: 'IBM Plex Mono', ui-monospace, monospace;
  font-variant-numeric: tabular-nums;
  text-align: right;
  font-weight: 500;
}}
.ed-matrix td.seg {{
  font-weight: 500;
}}
.ed-dot {{
  display: inline-block;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  margin-right: 5px;
  vertical-align: middle;
}}
""",
    js=_ANIME_LOADER_JS + """
const prevSig = new WeakMap();

export default function (component) {
  const { data, parentElement } = component;
  if (!data) return;

  const titleEl = parentElement.querySelector("#mx-title");
  const tbody = parentElement.querySelector("#mx-body");
  if (!titleEl || !tbody) return;

  const title = String(data.title ?? "");
  const rows = Array.isArray(data.rows) ? data.rows : [];
  titleEl.textContent = title;
  titleEl.style.display = title ? "block" : "none";

  const sig = JSON.stringify(rows);
  if (prevSig.get(parentElement) === sig && tbody.children.length === rows.length) return;
  prevSig.set(parentElement, sig);

  tbody.replaceChildren();
  const trs = rows.map((r) => {
    const tr = document.createElement("tr");

    const tdSeg = document.createElement("td");
    tdSeg.className = "seg";
    const dot = document.createElement("span");
    dot.className = "ed-dot";
    dot.style.background = r.color;
    tdSeg.appendChild(dot);
    tdSeg.appendChild(document.createTextNode(r.label));
    tr.appendChild(tdSeg);

    [
      [r.recency, r.rec_bg, false],
      [r.freq, r.freq_bg, false],
      [r.monetary, r.mon_bg, false],
      [r.rev_share, r.rev_bg, true],
    ].forEach(([txt, bg, bold]) => {
      const td = document.createElement("td");
      td.className = "num";
      td.style.background = bg;
      if (bold) td.style.fontWeight = "600";
      td.textContent = txt;
      tr.appendChild(td);
    });

    tbody.appendChild(tr);
    return tr;
  });

  if (prefersReducedMotion() || trs.length === 0) return;

  let anim = null;
  let cancelled = false;
  (async () => {
    try {
      const { animate, stagger } = await loadAnime();
      if (cancelled) return;
      anim = animate(trs, {
        opacity: [0, 1],
        translateX: [-8, 0],
        delay: stagger(60),
        duration: 380,
        ease: "outCubic",
      });
    } catch (_err) {
      trs.forEach((tr) => {
        tr.style.opacity = "1";
        tr.style.transform = "none";
      });
    }
  })();

  return () => {
    cancelled = true;
    anim?.pause?.();
  };
}
""",
    isolate_styles=True,
)


def build_matrix_rows(profile: pd.DataFrame) -> list[dict]:
    """Susun data baris Matriks Profil RFM beserta tint pastel design.md."""
    rec_min = float(profile["Recency_Mean"].min())
    rec_max = float(profile["Recency_Mean"].max())
    mon_max = float(profile["Monetary_Mean"].max())

    rows = []
    for _, row in profile.iterrows():
        seg = row["Nama Segmen"]
        rec = float(row["Recency_Mean"])
        freq = float(row["Frequency_Mean"])
        mon = float(row["Monetary_Mean"])
        rev_share = float(row["Proporsi_Omzet_%"])
        rows.append({
            "label": SEG_SHORT.get(seg, seg),
            "color": SEG_PALETTE[seg],
            "recency": f"{fmt_id(rec)} hr",
            "freq": f"{fmt_id(freq, 2)}x",
            "monetary": f"₹{fmt_id(mon)}",
            "rev_share": f"{fmt_id(rev_share, 1)}%",
            "rec_bg": "#D9E3EF" if rec <= rec_min * 1.5 else ("#EED4CA" if rec >= rec_max * 0.9 else "#F8F7F3"),
            "freq_bg": "#DEEBE1" if freq > 1.5 else "#F8F7F3",
            "mon_bg": "#F8EDE1" if mon >= mon_max * 0.7 else ("#E6E5E1" if mon < 10000 else "#F8F7F3"),
            "rev_bg": "#EED4CA" if rev_share >= 50 else "#F8F7F3",
        })
    return rows


def fmt_id(val: float, decimals: int = 0) -> str:
    """Format angka gaya Indonesia (titik ribuan, koma desimal)."""
    s = f"{val:,.{decimals}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def find_dataset_path() -> Path | None:
    return next((p for p in CANDIDATE_PATHS if p.is_file()), None)


def run_pipeline(data_path: Path) -> dict:
    """Pipeline cleaning, RFM, K-Means, komparasi model, PCA, dan profiling (identik notebook)."""
    df_raw = pd.read_csv(data_path)
    df_clean = df_raw.dropna(how="all").drop_duplicates().copy()

    gender_map = {
        "male": "Male", "m": "Male",
        "female": "Female", "f": "Female",
        "other": "Other",
    }
    df_clean["gender"] = (
        df_clean["gender"].astype(str).str.strip().str.lower().map(gender_map).fillna("Other")
    )
    df_clean["order_status"] = df_clean["order_status"].astype(str).str.strip().str.title()

    date_iso = pd.to_datetime(df_clean["order_date"], format="%Y-%m-%d", errors="coerce")
    date_dmy = pd.to_datetime(df_clean["order_date"], format="%d/%m/%Y", errors="coerce")
    date_txt = pd.to_datetime(df_clean["order_date"], format="%B %d, %Y", errors="coerce")
    df_clean["order_date"] = date_iso.fillna(date_dmy).fillna(date_txt)

    df_clean.loc[(df_clean["age"] < 15) | (df_clean["age"] > 100), "age"] = np.nan
    df_clean.loc[df_clean["shipping_cost"] < 0, "shipping_cost"] = np.nan
    df_clean.loc[(df_clean["days_to_ship"] < 0) | (df_clean["days_to_ship"] > 30), "days_to_ship"] = np.nan
    for col in ["age", "shipping_cost", "days_to_ship", "discount_pct", "customer_satisfaction"]:
        df_clean[col] = df_clean[col].fillna(df_clean[col].median())

    invalid_qty_values = [-1, 0, 999]
    n_cancelled = int((df_clean["order_status"] == "Cancelled").sum())
    n_invalid_qty = int(df_clean["quantity"].isin(invalid_qty_values).sum())
    df_valid = df_clean[
        (df_clean["order_status"] != "Cancelled")
        & (~df_clean["quantity"].isin(invalid_qty_values))
    ].copy()
    df_valid["quantity"] = df_valid["quantity"].fillna(df_valid["quantity"].median())

    n_returned_valid = int((df_valid["order_status"] == "Returned").sum())
    n_pending_valid = int((df_valid["order_status"] == "Pending").sum())

    # Agregasi RFM (Monetary dalam INR / ₹)
    reference_date = df_valid["order_date"].max() + pd.Timedelta(days=1)
    rfm = df_valid.groupby("customer_id").agg(
        Recency=("order_date", lambda x: (reference_date - x.max()).days),
        Frequency=("order_id", "nunique"),
        Monetary=("sales_amount", "sum"),
    )

    rfm_log = np.log1p(rfm[["Recency", "Frequency", "Monetary"]])
    scaler = StandardScaler()
    rfm_scaled = scaler.fit_transform(rfm_log)

    # Evaluasi K = 2..7
    sweep_rows = []
    for k in range(2, 8):
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        lbl = km.fit_predict(rfm_scaled)
        sweep_rows.append({
            "K": k,
            "Inertia": float(km.inertia_),
            "Silhouette": float(silhouette_score(rfm_scaled, lbl)),
            "Davies-Bouldin": float(davies_bouldin_score(rfm_scaled, lbl)),
            "Calinski-Harabasz": float(calinski_harabasz_score(rfm_scaled, lbl)),
        })
    sweep_df = pd.DataFrame(sweep_rows)

    # Komparasi 3 model clustering pada K = 4
    models = {
        "K-Means (K=4)": KMeans(n_clusters=OPTIMAL_K, random_state=42, n_init=10),
        "Agglomerative Ward (K=4)": AgglomerativeClustering(n_clusters=OPTIMAL_K, linkage="ward"),
        "Gaussian Mixture (K=4)": GaussianMixture(n_components=OPTIMAL_K, random_state=42, n_init=5),
    }
    comp_rows = []
    model_labels = {}
    for name, model in models.items():
        lbl = model.fit_predict(rfm_scaled)
        model_labels[name] = lbl
        sizes = pd.Series(lbl).value_counts().sort_index().to_dict()
        comp_rows.append({
            "Model": name,
            "Silhouette": float(silhouette_score(rfm_scaled, lbl)),
            "Davies-Bouldin": float(davies_bouldin_score(rfm_scaled, lbl)),
            "Calinski-Harabasz": float(calinski_harabasz_score(rfm_scaled, lbl)),
            "Ukuran Klaster": str(sizes),
        })
    comp_df = pd.DataFrame(comp_rows)

    kmeans_final = models["K-Means (K=4)"]
    rfm["Cluster"] = model_labels["K-Means (K=4)"]
    sil_final = float(silhouette_score(rfm_scaled, rfm["Cluster"]))

    pca = PCA(n_components=2, random_state=42)
    rfm_pca = pca.fit_transform(rfm_scaled)
    rfm["PCA1"] = rfm_pca[:, 0]
    rfm["PCA2"] = rfm_pca[:, 1]
    evr = pca.explained_variance_ratio_
    centroids_pca = pca.transform(kmeans_final.cluster_centers_)

    # Error analysis: Silhouette per sampel & jarak Euclidean ke centroid sendiri vs tetangga
    rfm["Silhouette"] = silhouette_samples(rfm_scaled, rfm["Cluster"])
    centroids = kmeans_final.cluster_centers_
    dists = np.linalg.norm(rfm_scaled[:, None, :] - centroids[None, :, :], axis=2)

    own_dists = []
    nearest_other = []
    nearest_other_dists = []
    for i, own in enumerate(rfm["Cluster"].values):
        own_dists.append(float(dists[i, own]))
        d = dists[i].copy()
        d[own] = np.inf
        neighbor_idx = int(np.argmin(d))
        nearest_other.append(neighbor_idx)
        nearest_other_dists.append(float(d[neighbor_idx]))

    rfm["Dist_Own_Centroid"] = own_dists
    rfm["Nearest_Other_Cluster"] = nearest_other
    rfm["Dist_Nearest_Other"] = nearest_other_dists

    # Profiling & penamaan segmen dinamis (identik notebook)
    profile = rfm.groupby("Cluster").agg(
        Jumlah_Pelanggan=("Monetary", "count"),
        Recency_Mean=("Recency", "mean"),
        Frequency_Mean=("Frequency", "mean"),
        Monetary_Mean=("Monetary", "mean"),
        Total_Omzet=("Monetary", "sum"),
    )
    profile["Proporsi_Pelanggan_%"] = profile["Jumlah_Pelanggan"] / profile["Jumlah_Pelanggan"].sum() * 100
    profile["Proporsi_Omzet_%"] = profile["Total_Omzet"] / profile["Total_Omzet"].sum() * 100

    remaining = list(profile.index)
    segment_names = {}

    freq_top = profile.loc[remaining, "Frequency_Mean"].idxmax()
    if profile.loc[freq_top, "Frequency_Mean"] > 1.5:
        segment_names[freq_top] = "Loyal Repeaters (VIP)"
        remaining.remove(freq_top)

    recent_top = profile.loc[remaining, "Recency_Mean"].idxmin()
    segment_names[recent_top] = "Recent / Promising"
    remaining.remove(recent_top)

    value_top = profile.loc[remaining, "Monetary_Mean"].idxmax()
    segment_names[value_top] = "High-Value At Risk"
    remaining.remove(value_top)

    for idx_rem in remaining:
        segment_names[idx_rem] = "Hibernating / Low Value"

    strategy_map = {
        "Loyal Repeaters (VIP)": "Program VIP, early access produk baru, dan upselling bundle premium.",
        "Recent / Promising": "Onboarding dan voucher diskon pembelian ke-2 (target konversi repeat buyer).",
        "High-Value At Risk": "Kampanye win-back terpersonalisasi, penawaran eksklusif, dan survei alasan churn.",
        "Hibernating / Low Value": "Kampanye email/retargeting biaya rendah dan promo clearance/bundle hemat.",
    }
    priority_map = {
        "High-Value At Risk": "Prioritas 1: Lindungi mayoritas omzet",
        "Recent / Promising": "Prioritas 2: Retensi pelanggan baru",
        "Loyal Repeaters (VIP)": "Prioritas 3: Pertahankan & naikkan LTV",
        "Hibernating / Low Value": "Prioritas 4: Otomasi hemat biaya",
    }

    profile["Nama Segmen"] = profile.index.map(segment_names)
    profile["Prioritas Iklan"] = profile["Nama Segmen"].map(priority_map)
    profile["Strategi Promo"] = profile["Nama Segmen"].map(strategy_map)

    rfm["Nama Segmen"] = rfm["Cluster"].map(segment_names)
    rfm["Nearest_Other_Segmen"] = rfm["Nearest_Other_Cluster"].map(segment_names)

    profile_sorted = profile.sort_values("Proporsi_Omzet_%", ascending=False).reset_index()
    seg_order = profile_sorted["Nama Segmen"].tolist()

    rfm["log_Recency"] = rfm_log["Recency"]
    rfm["log_Frequency"] = rfm_log["Frequency"]
    rfm["log_Monetary"] = rfm_log["Monetary"]

    centroid_df = pd.DataFrame({
        "Cluster": list(range(OPTIMAL_K)),
        "Nama Segmen": [segment_names[c] for c in range(OPTIMAL_K)],
        "Jumlah_Pelanggan": [int(profile.loc[c, "Jumlah_Pelanggan"]) for c in range(OPTIMAL_K)],
        "PCA1": centroids_pca[:, 0],
        "PCA2": centroids_pca[:, 1],
    })

    top5_error = (
        rfm.nsmallest(5, "Silhouette")[
            [
                "Recency",
                "Frequency",
                "Monetary",
                "Cluster",
                "Nama Segmen",
                "Nearest_Other_Segmen",
                "Silhouette",
                "Dist_Own_Centroid",
                "Dist_Nearest_Other",
            ]
        ]
        .reset_index()
    )

    k4_row = sweep_df.loc[sweep_df["K"] == OPTIMAL_K].iloc[0]
    stats = {
        "n_raw": len(df_raw),
        "n_clean": len(df_clean),
        "n_valid": len(df_valid),
        "n_customers": len(rfm),
        "n_cancelled": n_cancelled,
        "n_invalid_qty": n_invalid_qty,
        "n_returned_valid": n_returned_valid,
        "returned_pct": n_returned_valid / len(df_valid) * 100,
        "n_pending_valid": n_pending_valid,
        "pending_pct": n_pending_valid / len(df_valid) * 100,
        "date_min": str(df_valid["order_date"].min().date()),
        "date_max": str(df_valid["order_date"].max().date()),
        "reference_date": str(reference_date.date()),
        "sil_final": sil_final,
        "db_final": float(k4_row["Davies-Bouldin"]),
        "ch_final": float(k4_row["Calinski-Harabasz"]),
        "inertia_final": float(k4_row["Inertia"]),
        "n_sil_neg": int((rfm["Silhouette"] < 0).sum()),
        "n_sil_border": int((rfm["Silhouette"] < 0.1).sum()),
        "n_repeat": int((rfm["Frequency"] > 1).sum()),
        "n_single": int((rfm["Frequency"] == 1).sum()),
        "evr_pc1": float(evr[0] * 100),
        "evr_pc2": float(evr[1] * 100),
        "evr_total": float(evr.sum() * 100),
    }

    return {
        "rfm": rfm.reset_index(),
        "profile": profile_sorted,
        "seg_order": seg_order,
        "centroid_df": centroid_df,
        "sweep_df": sweep_df,
        "comp_df": comp_df,
        "top5_error": top5_error,
        "stats": stats,
    }


@st.cache_data(ttl="1h", max_entries=4, show_spinner="Memproses data RFM dan model K-Means...")
def load_and_model(path_str: str) -> dict:
    return run_pipeline(Path(path_str))


def inject_editorial_styles() -> None:
    """Terapkan token terukur dari design.md untuk mencocokkan mockup perkamen hangat."""
    st.html(
        f"""
        <style>
          .block-container {{
            padding-top: 3.6rem !important;
            padding-bottom: 1.5rem !important;
            padding-left: 1.6rem !important;
            padding-right: 1.6rem !important;
            max-width: 1460px !important;
          }}
          .ed-card-callout {{
            background: {TOKEN_CALLOUT};
            border: 1px solid {TOKEN_BORDER};
            border-radius: 10px;
            padding: 12px 16px;
            color: {TOKEN_INK};
            margin-bottom: 12px;
            display: flex;
            flex-wrap: wrap;
            gap: 6px 18px;
            align-items: baseline;
          }}
          .ed-callout-title {{
            font-size: 14.5px;
            font-weight: 700;
            line-height: 1.35;
            margin: 0;
            letter-spacing: -0.01em;
          }}
          .ed-callout-body {{
            font-size: 12.5px;
            line-height: 1.45;
            color: {TOKEN_MUTED};
            margin: 0;
          }}
          .ed-kpi-card {{
            background: {TOKEN_SURFACE};
            border: 1px solid {TOKEN_BORDER};
            border-radius: 10px;
            padding: 14px 16px;
            display: grid;
            grid-template-columns: 1.15fr 0.85fr;
            gap: 12px;
            align-items: center;
            margin-bottom: 12px;
          }}
          .ed-kpi-right {{
            border-left: 1px solid {TOKEN_BORDER};
            padding-left: 12px;
          }}
          .ed-kpi-label {{
            font-size: 11.5px;
            color: {TOKEN_MUTED};
            margin-bottom: 2px;
          }}
          .ed-kpi-value {{
            font-family: 'IBM Plex Mono', monospace;
            font-size: 19px;
            font-weight: 600;
            color: {TOKEN_INK};
            font-variant-numeric: tabular-nums;
            line-height: 1.2;
          }}
          .ed-kpi-sub {{
            font-size: 10.5px;
            color: {TOKEN_MUTED};
            margin-top: 2px;
            margin-bottom: 8px;
          }}
          .ed-kpi-sub.last {{
            margin-bottom: 0;
          }}
          .ed-panel-title {{
            font-size: 13.5px;
            font-weight: 700;
            color: {TOKEN_INK};
            margin: 0 0 8px 0;
          }}
          .ed-matrix-wrap {{
            width: 100%;
            overflow-x: auto;
          }}
          .ed-matrix {{
            width: 100%;
            border-collapse: collapse;
            font-size: 11.5px;
            color: {TOKEN_INK};
          }}
          .ed-matrix th {{
            background: #ECE8DF;
            border: 1px solid {TOKEN_BORDER};
            padding: 6px 6px;
            text-align: left;
            font-weight: 600;
            color: {TOKEN_INK};
            white-space: nowrap;
          }}
          .ed-matrix th.num {{
            text-align: right;
          }}
          .ed-matrix td {{
            border: 1px solid {TOKEN_BORDER};
            padding: 6px 6px;
            white-space: nowrap;
          }}
          .ed-matrix td.num {{
            font-family: 'IBM Plex Mono', monospace;
            font-variant-numeric: tabular-nums;
            text-align: right;
            font-weight: 500;
          }}
          .ed-matrix td.seg {{
            font-weight: 500;
          }}
          .ed-dot {{
            display: inline-block;
            width: 7px;
            height: 7px;
            border-radius: 50%;
            margin-right: 5px;
            vertical-align: middle;
          }}
          .ed-footer {{
            margin-top: 14px;
            padding-top: 10px;
            border-top: 1px solid {TOKEN_BORDER};
            font-size: 11.5px;
            line-height: 1.55;
            color: {TOKEN_MUTED};
          }}
          .ed-footer strong {{
            color: {TOKEN_INK};
          }}
          /* Styling kapsul navigasi atas mengikuti mockup */
          .st-key-nav_view button {{
            border-radius: 999px !important;
            font-size: 12.5px !important;
            font-weight: 600 !important;
            white-space: nowrap !important;
            padding: 0.35rem 0.9rem !important;
          }}
          .st-key-nav_view button[aria-pressed="true"],
          .st-key-nav_view button[aria-checked="true"],
          .st-key-nav_view button[data-testid="stBaseButton-segmented_controlActive"] {{
            background: {TOKEN_ACCENT} !important;
            border-color: {TOKEN_ACCENT} !important;
            color: #FFFFFF !important;
          }}
          div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: {TOKEN_SURFACE};
            border-color: {TOKEN_BORDER};
            border-radius: 10px;
          }}
          @media (max-width: 960px) {{
            .ed-kpi-card {{
              grid-template-columns: 1fr;
            }}
            .ed-kpi-right {{
              border-left: none;
              border-top: 1px solid {TOKEN_BORDER};
              padding-left: 0;
              padding-top: 10px;
            }}
          }}
        </style>
        """
    )


def style_plotly(fig: go.Figure, height: int, margin: dict) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, sans-serif", color=TOKEN_INK, size=11.5),
        margin=margin,
        hoverlabel=dict(bgcolor=TOKEN_INK, font_color="#FFFFFF", bordercolor=TOKEN_INK),
    )
    return fig


def cluster_ellipse_coords(df_sub: pd.DataFrame, n_std: float = 1.9, n_pts: int = 80) -> tuple[np.ndarray, np.ndarray] | None:
    """Hitung koordinat elips kovarians PCA 2D dari data riil klaster."""
    if len(df_sub) < 5:
        return None
    pts = df_sub[["PCA1", "PCA2"]].to_numpy()
    cov = np.cov(pts.T)
    if np.any(~np.isfinite(cov)):
        return None
    vals, vecs = np.linalg.eigh(cov)
    vals = np.maximum(vals, 1e-6)
    theta = np.linspace(0, 2 * np.pi, n_pts)
    circle = np.vstack([np.cos(theta), np.sin(theta)])
    ellipse = vecs @ (np.diag(np.sqrt(vals) * n_std) @ circle)
    center = pts.mean(axis=0)
    return center[0] + ellipse[0], center[1] + ellipse[1]


def build_cluster_figure(
    filtered: pd.DataFrame,
    centroid_df: pd.DataFrame,
    seg_order: list[str],
    stats: dict,
    mode: str,
) -> go.Figure:
    if mode == "RFM 3D":
        fig = px.scatter_3d(
            filtered,
            x="log_Recency",
            y="log_Frequency",
            z="log_Monetary",
            color="Nama Segmen",
            symbol="Nama Segmen",
            category_orders={"Nama Segmen": seg_order},
            color_discrete_map=SEG_PALETTE,
            symbol_map=SEG_SYMBOLS,
            custom_data=["customer_id", "Recency", "Frequency", "Monetary", "Silhouette"],
            labels={
                "log_Recency": "log1p(Recency)",
                "log_Frequency": "log1p(Frequency)",
                "log_Monetary": "log1p(Monetary)",
                "Nama Segmen": "",
            },
        )
        fig.update_traces(
            marker=dict(size=3.6, opacity=0.68),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Recency: %{customdata[1]:,.0f} hr<br>"
                "Frequency: %{customdata[2]:.0f}x<br>"
                "Monetary: ₹%{customdata[3]:,.0f}<br>"
                "Silhouette: %{customdata[4]:.3f}<extra>%{fullData.name}</extra>"
            ),
        )
        style_plotly(fig, height=430, margin=dict(l=4, r=4, t=30, b=4))
        fig.update_layout(
            legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, font=dict(size=10.5)),
            scene=dict(
                xaxis=dict(title="log1p(Recency)", gridcolor="#E5E0D6"),
                yaxis=dict(title="log1p(Frequency)", gridcolor="#E5E0D6"),
                zaxis=dict(title="log1p(Monetary)", gridcolor="#E5E0D6"),
            ),
        )
        return fig

    fig = go.Figure()

    # Gambar elips kovarians putus-putus + scatter per segmen
    for seg in seg_order:
        sub = filtered[filtered["Nama Segmen"] == seg]
        if sub.empty:
            continue
        color = SEG_PALETTE[seg]
        ell = cluster_ellipse_coords(sub)
        if ell is not None:
            ex, ey = ell
            fig.add_trace(
                go.Scatter(
                    x=ex,
                    y=ey,
                    mode="lines",
                    line=dict(color=color, width=1.1, dash="dash"),
                    opacity=0.55,
                    hoverinfo="skip",
                    showlegend=False,
                )
            )
        fig.add_trace(
            go.Scatter(
                x=sub["PCA1"],
                y=sub["PCA2"],
                mode="markers",
                name=SEG_SHORT.get(seg, seg),
                marker=dict(
                    color=color,
                    symbol=SEG_SYMBOLS[seg],
                    size=5.8,
                    opacity=0.72,
                    line=dict(width=0.35, color="#FFFFFF"),
                ),
                customdata=np.stack(
                    [
                        sub["customer_id"],
                        sub["Recency"],
                        sub["Frequency"],
                        sub["Monetary"],
                        sub["Silhouette"],
                    ],
                    axis=-1,
                ),
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Recency: %{customdata[1]:,.0f} hr<br>"
                    "Frequency: %{customdata[2]:.0f}x<br>"
                    "Monetary: ₹%{customdata[3]:,.0f}<br>"
                    "Silhouette: %{customdata[4]:.3f}<extra>%{fullData.name}</extra>"
                ),
            )
        )

    # Marker centroid + anotasi kotak berbingkai rapi seperti mockup
    active_centroids = centroid_df[centroid_df["Nama Segmen"].isin(filtered["Nama Segmen"].unique())]
    fig.add_trace(
        go.Scatter(
            x=active_centroids["PCA1"],
            y=active_centroids["PCA2"],
            mode="markers",
            name="Centroid",
            marker=dict(
                symbol="x",
                size=10,
                color=TOKEN_INK,
                line=dict(color="#FFFFFF", width=1.5),
            ),
            text=active_centroids["Nama Segmen"],
            hovertemplate="<b>Centroid: %{text}</b><br>PCA1: %{x:.2f}<br>PCA2: %{y:.2f}<extra></extra>",
            showlegend=False,
        )
    )

    annotations = []
    for _, crow in active_centroids.iterrows():
        sname = crow["Nama Segmen"]
        n_seg = int(crow["Jumlah_Pelanggan"])
        ax_off, ay_off = SEG_LABEL_OFFSETS.get(sname, (0, -34))
        annotations.append(
            dict(
                x=float(crow["PCA1"]),
                y=float(crow["PCA2"]),
                text=f"<b>{SEG_SHORT.get(sname, sname)}</b><br>(n={fmt_id(n_seg)} | Centroid)",
                showarrow=True,
                arrowhead=0,
                arrowwidth=1,
                arrowcolor=SEG_PALETTE[sname],
                ax=ax_off,
                ay=ay_off,
                align="left",
                font=dict(size=9.5, color=TOKEN_INK, family="Plus Jakarta Sans, sans-serif"),
                bgcolor="rgba(248, 247, 243, 0.94)",
                bordercolor=SEG_PALETTE[sname],
                borderwidth=1,
                borderpad=3,
            )
        )

    # Penanda kasus borderline utama (CUST83939) bila tampil pada filter aktif
    pin = filtered[filtered["customer_id"] == "CUST83939"]
    if not pin.empty:
        prow = pin.iloc[0]
        fig.add_trace(
            go.Scatter(
                x=[float(prow["PCA1"])],
                y=[float(prow["PCA2"])],
                mode="markers",
                marker=dict(size=10, color="#FFFFFF", line=dict(color=TOKEN_INK, width=2)),
                hovertemplate=(
                    "<b>Kasus Borderline: CUST83939</b><br>"
                    f"R={int(prow['Recency'])} hr | F={int(prow['Frequency'])}x | "
                    f"M=₹{prow['Monetary']:,.0f}<br>Silhouette={prow['Silhouette']:.3f}<extra></extra>"
                ),
                showlegend=False,
            )
        )
        annotations.append(
            dict(
                x=float(prow["PCA1"]),
                y=float(prow["PCA2"]),
                text="<b>Pelanggan: CUST83939</b>",
                showarrow=True,
                arrowhead=0,
                arrowwidth=1,
                arrowcolor=TOKEN_INK,
                ax=58,
                ay=-14,
                font=dict(size=9.5, color=TOKEN_INK, family="IBM Plex Mono, monospace"),
                bgcolor="#FFFFFF",
                bordercolor=TOKEN_BORDER,
                borderwidth=1,
                borderpad=3,
            )
        )

    style_plotly(fig, height=430, margin=dict(l=46, r=16, t=12, b=42))
    fig.update_layout(
        annotations=annotations,
        showlegend=False,
        xaxis=dict(
            title=f"PCA1 ({fmt_id(stats['evr_pc1'], 1)}% varians)",
            gridcolor="#E6E1D7",
            zerolinecolor="#CBC3B4",
        ),
        yaxis=dict(
            title=f"PCA2 ({fmt_id(stats['evr_pc2'], 1)}% varians)",
            gridcolor="#E6E1D7",
            zerolinecolor="#CBC3B4",
        ),
    )
    return fig


def build_pareto_stacked_bar(profile: pd.DataFrame) -> go.Figure:
    """Stacked bar horizontal 100% dengan proporsi riil seluruh 4 segmen."""
    fig = go.Figure()
    for _, row in profile.iterrows():
        seg = row["Nama Segmen"]
        rev_p = float(row["Proporsi_Omzet_%"])
        cust_p = float(row["Proporsi_Pelanggan_%"])
        fig.add_trace(
            go.Bar(
                name=SEG_SHORT.get(seg, seg),
                y=["Proporsi Pelanggan", "Proporsi Omzet"],
                x=[cust_p, rev_p],
                orientation="h",
                marker=dict(color=SEG_PALETTE[seg], line=dict(color="#F8F7F3", width=1.2)),
                text=[
                    f"{fmt_id(cust_p, 1)}%" if cust_p >= 10 else "",
                    f"{fmt_id(rev_p, 1)}%" if rev_p >= 10 else "",
                ],
                textposition="inside",
                insidetextanchor="middle",
                textfont=dict(color="#FFFFFF", size=11, family="IBM Plex Mono, monospace"),
                hovertemplate="<b>" + seg + "</b><br>%{y}: %{x:.2f}%<extra></extra>",
            )
        )

    style_plotly(fig, height=138, margin=dict(l=124, r=12, t=6, b=28))
    fig.update_layout(
        barmode="stack",
        showlegend=False,
        xaxis=dict(
            range=[0, 100],
            ticksuffix="%",
            tickvals=[0, 25, 50, 75, 100],
            tickangle=0,
            gridcolor="#E6E1D7",
            tickfont=dict(size=10),
        ),
        yaxis=dict(tickfont=dict(size=11, color=TOKEN_INK)),
    )
    return fig


def render_rfm_matrix_html(profile: pd.DataFrame) -> str:
    """Render matriks rata-rata RFM (K=4) bergaya editorial dengan tint pastel design.md."""
    rec_min = float(profile["Recency_Mean"].min())
    rec_max = float(profile["Recency_Mean"].max())
    mon_max = float(profile["Monetary_Mean"].max())

    rows_html = []
    for _, row in profile.iterrows():
        seg = row["Nama Segmen"]
        rec = float(row["Recency_Mean"])
        freq = float(row["Frequency_Mean"])
        mon = float(row["Monetary_Mean"])
        rev_share = float(row["Proporsi_Omzet_%"])

        rec_bg = "#D9E3EF" if rec <= rec_min * 1.5 else ("#EED4CA" if rec >= rec_max * 0.9 else "#F8F7F3")
        freq_bg = "#DEEBE1" if freq > 1.5 else "#F8F7F3"
        mon_bg = "#F8EDE1" if mon >= mon_max * 0.7 else ("#E6E5E1" if mon < 10000 else "#F8F7F3")
        rev_bg = "#EED4CA" if rev_share >= 50 else "#F8F7F3"

        rows_html.append(
            f"""
            <tr>
              <td class="seg"><span class="ed-dot" style="background:{SEG_PALETTE[seg]};"></span>{escape(SEG_SHORT.get(seg, seg))}</td>
              <td class="num" style="background:{rec_bg};">{fmt_id(rec)} hr</td>
              <td class="num" style="background:{freq_bg};">{fmt_id(freq, 2)}x</td>
              <td class="num" style="background:{mon_bg};">₹{fmt_id(mon)}</td>
              <td class="num" style="background:{rev_bg}; font-weight:600;">{fmt_id(rev_share, 1)}%</td>
            </tr>
            """
        )

    return f"""
    <div class="ed-matrix-wrap">
      <table class="ed-matrix">
        <thead>
          <tr>
            <th>Segmen</th>
            <th class="num">Recency</th>
            <th class="num">Freq</th>
            <th class="num">Monetary</th>
            <th class="num">Omzet</th>
          </tr>
        </thead>
        <tbody>
          {''.join(rows_html)}
        </tbody>
      </table>
    </div>
    """


def build_elbow_figure(sweep_df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=sweep_df["K"],
            y=sweep_df["Inertia"],
            name="Inertia (Elbow)",
            mode="lines+markers",
            line=dict(color=TOKEN_BLUE, width=2.4),
            marker=dict(size=7),
            yaxis="y1",
            hovertemplate="K=%{x}<br>Inertia: %{y:,.1f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=sweep_df["K"],
            y=sweep_df["Silhouette"],
            name="Silhouette Score",
            mode="lines+markers",
            line=dict(color=TOKEN_ACCENT, width=2.4, dash="dash"),
            marker=dict(size=7, symbol="square"),
            yaxis="y2",
            hovertemplate="K=%{x}<br>Silhouette: %{y:.4f}<extra></extra>",
        )
    )
    fig.add_vline(x=OPTIMAL_K, line_dash="dot", line_color=TOKEN_VIP, line_width=2)
    fig.add_annotation(
        x=OPTIMAL_K,
        y=0.08,
        yref="paper",
        text="K=4 terpilih",
        showarrow=False,
        xshift=44,
        font=dict(size=11, color=TOKEN_VIP, family="Plus Jakarta Sans, sans-serif"),
        bgcolor=TOKEN_SURFACE,
        bordercolor=TOKEN_BORDER,
        borderwidth=1,
        borderpad=3,
    )
    style_plotly(fig, height=340, margin=dict(l=16, r=24, t=48, b=28))
    fig.update_layout(
        xaxis=dict(title="Jumlah klaster (K)", dtick=1, gridcolor="#E6E1D7", automargin=True),
        yaxis=dict(title="Inertia", gridcolor="#E6E1D7", automargin=True),
        yaxis2=dict(title="Silhouette Score", overlaying="y", side="right", showgrid=False, automargin=True),
        legend=dict(orientation="h", yanchor="bottom", y=1.04, x=0),
    )
    return fig


def build_model_comp_figure(comp_df: pd.DataFrame, metric_choice: str) -> go.Figure:
    metric_note = {
        "Silhouette": "Makin tinggi makin baik",
        "Davies-Bouldin": "Makin rendah makin baik",
        "Calinski-Harabasz": "Makin tinggi makin baik",
    }[metric_choice]
    fmt_fn = (lambda v: fmt_id(v, 0)) if metric_choice == "Calinski-Harabasz" else (lambda v: fmt_id(v, 3))
    bar_colors = [TOKEN_ACCENT if m == "K-Means (K=4)" else "#A8A298" for m in comp_df["Model"]]

    fig = go.Figure(
        go.Bar(
            y=comp_df["Model"],
            x=comp_df[metric_choice],
            orientation="h",
            marker=dict(color=bar_colors),
            text=[fmt_fn(v) for v in comp_df[metric_choice]],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="<b>%{y}</b><br>" + metric_choice + ": %{x:.4f}<extra></extra>",
        )
    )
    style_plotly(fig, height=240, margin=dict(l=12, r=58, t=18, b=36))
    fig.update_layout(
        yaxis=dict(autorange="reversed", automargin=True, showgrid=False),
        xaxis=dict(
            title=f"{metric_choice} ({metric_note})",
            range=[0, float(comp_df[metric_choice].max()) * 1.24],
            gridcolor="#E6E1D7",
            automargin=True,
        ),
    )
    return fig


def main() -> None:
    st.set_page_config(
        page_title="Segmentasi Pelanggan Ritel | Kelompok 3",
        page_icon=":material/hub:",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    inject_editorial_styles()

    dataset_path = find_dataset_path()
    if dataset_path is None:
        st.error(
            "File dataset `retail_sales_dataset.csv` tidak ditemukan. "
            "Pastikan file berada di `data/retail_sales_dataset.csv` lalu muat ulang halaman."
        )
        st.stop()

    try:
        data = load_and_model(str(dataset_path))
    except Exception as exc:
        st.error(
            f"Gagal memproses `{dataset_path.name}`: {exc}. "
            "Periksa struktur kolom CSV dan pastikan file tidak rusak."
        )
        st.stop()

    rfm = data["rfm"]
    profile = data["profile"]
    seg_order = data["seg_order"]
    centroid_df = data["centroid_df"]
    sweep_df = data["sweep_df"]
    comp_df = data["comp_df"]
    top5_error = data["top5_error"]
    stats = data["stats"]

    rec_min = int(rfm["Recency"].min())
    rec_max = int(rfm["Recency"].max())
    mon_max = int(np.ceil(rfm["Monetary"].max()))

    counts_map = {r["Nama Segmen"]: int(r["Jumlah_Pelanggan"]) for _, r in profile.iterrows()}
    seg_labels_map = {s: f"{SEG_SHORT.get(s, s)} ({fmt_id(counts_map[s])})" for s in seg_order}

    defaults = {
        "nav_view": "Ringkasan",
        "filter_segments": list(seg_order),
        "filter_recency": rec_max,
        "filter_monetary": 0,
        "filter_cust_id": "",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

    def reset_filters() -> None:
        st.session_state["filter_segments"] = list(seg_order)
        st.session_state["filter_recency"] = rec_max
        st.session_state["filter_monetary"] = 0
        st.session_state["filter_cust_id"] = ""

    # Header utama: Judul | Kapsul Navigasi 3 Tampilan | Ekspor CSV
    h_left, h_mid, h_right = st.columns([1.85, 2.0, 0.9], vertical_alignment="center")
    with h_left:
        st.title("Segmentasi Pelanggan Ritel")
        st.caption(
            f"RFM + K-Means Clustering (K=4) | {fmt_id(stats['n_valid'])} transaksi valid, 2020-2024"
        )
    with h_mid:
        active_view = st.segmented_control(
            "Navigasi tampilan",
            options=["Ringkasan", "Strategi Promo", "Validasi & Error"],
            label_visibility="collapsed",
            key="nav_view",
        ) or "Ringkasan"

    # Siapkan data filter sebelum render tombol ekspor (supaya CSV sesuai filter aktif)
    selected_segs = st.session_state["filter_segments"]
    max_recency = st.session_state["filter_recency"]
    min_monetary = st.session_state["filter_monetary"]
    search_id = st.session_state["filter_cust_id"]

    # Baris filter chip segmen + popover filter lanjutan
    f_label, f_pills, f_pop = st.columns([0.55, 3.3, 0.95], vertical_alignment="center")
    with f_label:
        st.caption("**Filter segmen:**")
    with f_pills:
        selected_segs = st.pills(
            "Filter segmen pelanggan",
            options=seg_order,
            format_func=lambda s: seg_labels_map[s],
            selection_mode="multi",
            label_visibility="collapsed",
            key="filter_segments",
        )
    with f_pop:
        with st.popover("Filter lanjutan", icon=":material/tune:", width="stretch"):
            max_recency = st.slider(
                "Batas maksimum Recency (hari)",
                min_value=rec_min,
                max_value=rec_max,
                step=1,
                key="filter_recency",
            )
            min_monetary = st.slider(
                "Batas minimum Monetary (INR)",
                min_value=0,
                max_value=mon_max,
                step=1,
                key="filter_monetary",
            )
            search_id = st.text_input(
                "Cari Customer ID",
                placeholder="Contoh: CUST83939",
                key="filter_cust_id",
            )
            st.button(
                "Reset semua filter",
                icon=":material/restart_alt:",
                on_click=reset_filters,
                width="stretch",
            )

    filtered = rfm[
        rfm["Nama Segmen"].isin(selected_segs or [])
        & (rfm["Recency"] <= max_recency)
        & (rfm["Monetary"] >= min_monetary)
    ].copy()
    query = search_id.strip().upper()
    if query:
        filtered = filtered[filtered["customer_id"].str.upper().str.contains(query, na=False)]

    export_cols = [
        "customer_id",
        "Recency",
        "Frequency",
        "Monetary",
        "Cluster",
        "Nama Segmen",
        "Nearest_Other_Segmen",
        "Silhouette",
    ]
    sorted_filtered = filtered[export_cols].sort_values("Monetary", ascending=False)
    csv_bytes = sorted_filtered.to_csv(index=False).encode("utf-8")

    with h_right:
        st.download_button(
            "Ekspor CSV",
            data=csv_bytes,
            file_name="rfm_segmented_kelompok3.csv",
            mime="text/csv",
            icon=":material/download:",
            width="stretch",
        )

    # Empty state jika filter menghasilkan 0 baris
    if filtered.empty:
        st.info(
            "Kombinasi filter saat ini tidak mengembalikan data pelanggan. "
            "Pilih minimal satu segmen, longgarkan batas Recency/Monetary, atau reset filter.",
            icon=":material/filter_alt_off:",
        )
        st.button("Reset semua filter", icon=":material/restart_alt:", on_click=reset_filters)
        st.stop()

    total_customers = stats["n_customers"]
    n_sel = len(filtered)
    rev_sel = float(filtered["Monetary"].sum())
    rev_all = float(rfm["Monetary"].sum())
    rev_display = f"₹{fmt_id(rev_sel / 1e6, 2)}M" if rev_sel >= 1_000_000 else f"₹{fmt_id(rev_sel, 0)}"
    rev_sub = f"₹{fmt_id(rev_sel, 0)} INR ({fmt_id(rev_sel / rev_all * 100, 1)}%)"
    top_seg = profile.iloc[0]

    # VIEW 1: Ringkasan & Peta Klaster (Editorial Callout Strip + Grid Asimetris 2 Kolom Lapang)
    if active_view == "Ringkasan":
        if n_sel == total_customers:
            callout_title = (
                f"{fmt_id(top_seg['Proporsi_Omzet_%'], 1)}% total omzet berasal dari satu "
                f"segmen pasif: {fmt_id(top_seg['Jumlah_Pelanggan'])} pelanggan {top_seg['Nama Segmen']}."
            )
            callout_body = (
                f"{fmt_id(stats['n_single'] / total_customers * 100, 1)}% seluruh pelanggan hanya "
                "bertransaksi satu kali, sehingga kampanye win-back dan konversi pembelian kedua "
                "menjadi prioritas utama."
            )
        else:
            callout_title = (
                f"{fmt_id(n_sel)} pelanggan terpilih ({fmt_id(n_sel / total_customers * 100, 1)}%) "
                f"menyumbang {fmt_id(rev_sel / rev_all * 100, 1)}% omzet."
            )
            callout_body = (
                f"Rata-rata Recency subset ini adalah {fmt_id(filtered['Recency'].mean())} hari "
                f"dengan rata-rata belanja ₹{fmt_id(filtered['Monetary'].mean())}."
            )
        _ANIME_CALLOUT(
            data={"title": callout_title, "body": callout_body},
            key="view1_callout",
        )

        col_center, col_right = st.columns([1.28, 1.0], gap="medium")

        with col_center:
            with st.container(border=True):
                mc_l, mc_r = st.columns([1.6, 1.1], vertical_alignment="center")
                with mc_l:
                    st.markdown("**Peta Sebaran Klaster Interaktif**")
                with mc_r:
                    view_mode = st.segmented_control(
                        "Mode peta klaster",
                        options=["PCA 2D", "RFM 3D"],
                        default="PCA 2D",
                        label_visibility="collapsed",
                        key="cluster_view_mode",
                    ) or "PCA 2D"
                fig_cluster = build_cluster_figure(filtered, centroid_df, seg_order, stats, view_mode)
                st.plotly_chart(fig_cluster, width="stretch", config=PLOTLY_CONFIG)

        with col_right:
            # 1. Kartu KPI 2 panel dengan animasi count-up Anime.js v4
            sub_order = (
                f"dari {fmt_id(stats['n_valid'])} transaksi valid"
                if n_sel == total_customers
                else f"{fmt_id(n_sel / total_customers * 100, 1)}% dari {fmt_id(total_customers)}"
            )
            _ANIME_KPI(
                data={
                    "n_sel": int(n_sel),
                    "rev_sel": float(rev_sel),
                    "sil_final": float(stats["sil_final"]),
                    "sub_order": sub_order,
                    "sub_rev": rev_sub,
                    "sub_pca": f"PCA 2D: {fmt_id(stats['evr_total'], 1)}% varians",
                },
                key="view1_kpi",
            )

            # 2. Stacked bar horizontal 100% (4 segmen riil)
            with st.container(border=True):
                st.markdown("**Proporsi Omzet vs Pelanggan (Kesenjangan Pareto)**")
                st.plotly_chart(build_pareto_stacked_bar(profile), width="stretch", config={"displayModeBar": False})

            # 3. Matriks Profil RFM dengan staggered reveal Anime.js v4
            _ANIME_MATRIX(
                data={
                    "title": "Matriks Profil RFM (Rata-Rata K=4)",
                    "rows": build_matrix_rows(profile),
                },
                key="view1_matrix",
            )

    # VIEW 2: Strategi Promo & Pelanggan
    elif active_view == "Strategi Promo":
        st.subheader("Playbook strategi promo per segmen")
        focus_seg = st.segmented_control(
            "Pilih segmen fokus",
            options=seg_order,
            format_func=lambda s: SEG_SHORT.get(s, s),
            default=seg_order[0],
            label_visibility="collapsed",
            key="focus_segment",
        ) or seg_order[0]
        seg_row = profile.loc[profile["Nama Segmen"] == focus_seg].iloc[0]

        with st.container(border=True):
            st.markdown(f"**{focus_seg}**")
            st.caption(seg_row["Prioritas Iklan"])
            st.write(seg_row["Strategi Promo"])
            with st.container(horizontal=True):
                st.metric("Pelanggan", fmt_id(seg_row["Jumlah_Pelanggan"]))
                st.metric("Recency rata-rata", f"{fmt_id(seg_row['Recency_Mean'])} hr")
                st.metric("Frequency", f"{fmt_id(seg_row['Frequency_Mean'], 2)}x")
                st.metric("Monetary rata-rata", f"₹{fmt_id(seg_row['Monetary_Mean'])}")
                st.metric("Pangsa omzet", f"{fmt_id(seg_row['Proporsi_Omzet_%'], 1)}%")

        st.subheader("Ringkasan seluruh segmen")
        _ANIME_MATRIX(
            data={
                "title": "",
                "rows": build_matrix_rows(profile),
            },
            key="view2_matrix",
        )

        st.subheader(f"Daftar pelanggan terfilter ({fmt_id(len(sorted_filtered))} baris)")
        if query and len(sorted_filtered) == 1:
            row = sorted_filtered.iloc[0]
            st.success(
                f"Ditemukan `{row['customer_id']}`: **{row['Nama Segmen']}** | "
                f"Recency **{fmt_id(row['Recency'])} hr** | Frequency **{int(row['Frequency'])}x** | "
                f"Monetary **₹{fmt_id(row['Monetary'], 2)}** | Silhouette **{fmt_id(row['Silhouette'], 3)}** "
                f"(tetangga: {row['Nearest_Other_Segmen']})."
            )
        st.dataframe(
            sorted_filtered,
            hide_index=True,
            height=380,
            column_config={
                "customer_id": st.column_config.TextColumn("Customer ID"),
                "Recency": st.column_config.NumberColumn("Recency (hr)", format="%d"),
                "Frequency": st.column_config.NumberColumn("Frequency", format="%dx"),
                "Monetary": st.column_config.NumberColumn("Monetary (INR)", format="₹%,.2f"),
                "Cluster": st.column_config.NumberColumn("Klaster", format="%d"),
                "Nama Segmen": st.column_config.TextColumn("Segmen"),
                "Nearest_Other_Segmen": st.column_config.TextColumn("Tetangga terdekat"),
                "Silhouette": st.column_config.NumberColumn("Silhouette", format="%.3f"),
            },
        )

    # VIEW 3: Validasi Model & Error
    else:
        col_el, col_cp = st.columns(2, gap="medium")
        with col_el:
            with st.container(border=True):
                st.markdown("**Kurva Elbow & Silhouette (K = 2 s/d 7)**")
                k2_sil = float(sweep_df.loc[sweep_df["K"] == 2, "Silhouette"].iloc[0])
                st.caption(
                    f"K=2 memiliki Silhouette tertinggi ({fmt_id(k2_sil, 3)}) tetapi hanya memisahkan "
                    f"{fmt_id(stats['n_repeat'])} repeat buyer vs {fmt_id(stats['n_single'])} pembeli tunggal. "
                    "K=4 dipilih sebagai titik siku terbaik untuk bisnis."
                )
                st.plotly_chart(build_elbow_figure(sweep_df), width="stretch", config=PLOTLY_CONFIG)

        with col_cp:
            with st.container(border=True):
                ch_l, ch_r = st.columns([1.3, 1.4], vertical_alignment="center")
                with ch_l:
                    st.markdown("**Komparasi 3 Model (K=4)**")
                with ch_r:
                    metric_choice = st.segmented_control(
                        "Metrik evaluasi",
                        options=["Silhouette", "Davies-Bouldin", "Calinski-Harabasz"],
                        default="Silhouette",
                        label_visibility="collapsed",
                        key="metric_comp_choice",
                        width="stretch",
                    ) or "Silhouette"
                st.plotly_chart(build_model_comp_figure(comp_df, metric_choice), width="stretch", config=PLOTLY_CONFIG)
                st.dataframe(
                    comp_df,
                    hide_index=True,
                    column_config={
                        "Silhouette": st.column_config.NumberColumn("Silhouette (↑)", format="%.4f"),
                        "Davies-Bouldin": st.column_config.NumberColumn("Davies-Bouldin (↓)", format="%.3f"),
                        "Calinski-Harabasz": st.column_config.NumberColumn("Calinski-Harabasz (↑)", format="%.1f"),
                    },
                )

        with st.container(border=True):
            st.markdown("**Audit Kasus Borderline (Top-5 Silhouette Terendah untuk M2)**")
            st.caption(
                f"Terdapat {stats['n_sil_neg']} pelanggan ({fmt_id(stats['n_sil_neg']/stats['n_customers']*100, 2)}%) "
                f"dengan Silhouette < 0 dan {stats['n_sil_border']} pelanggan "
                f"({fmt_id(stats['n_sil_border']/stats['n_customers']*100, 2)}%) dengan Silhouette < 0,1."
            )
            st.dataframe(
                top5_error.drop(columns=["Dist_Own_Centroid", "Dist_Nearest_Other"]),
                hide_index=True,
                column_config={
                    "customer_id": st.column_config.TextColumn("Customer ID"),
                    "Recency": st.column_config.NumberColumn("Recency (hr)", format="%d"),
                    "Frequency": st.column_config.NumberColumn("Frequency", format="%dx"),
                    "Monetary": st.column_config.NumberColumn("Monetary (INR)", format="₹%,.2f"),
                    "Cluster": st.column_config.NumberColumn("Klaster", format="%d"),
                    "Nama Segmen": st.column_config.TextColumn("Segmen terpilih"),
                    "Nearest_Other_Segmen": st.column_config.TextColumn("Tetangga terdekat"),
                    "Silhouette": st.column_config.NumberColumn("Silhouette", format="%.3f"),
                },
            )
            selected_err_id = st.selectbox(
                "Inspeksi detail kasus borderline",
                options=top5_error["customer_id"].tolist(),
                key="m2_case_select",
            )
            err_row = top5_error.loc[top5_error["customer_id"] == selected_err_id].iloc[0]
            st.caption(
                f"**{err_row['customer_id']}** berada di perbatasan **{err_row['Nama Segmen']}** dan "
                f"**{err_row['Nearest_Other_Segmen']}** (Silhouette **{fmt_id(err_row['Silhouette'], 3)}**). "
                f"Profil: R={fmt_id(err_row['Recency'])} hr, F={int(err_row['Frequency'])}x, "
                f"M=₹{fmt_id(err_row['Monetary'], 2)}. Jarak ke centroid sendiri "
                f"**{fmt_id(err_row['Dist_Own_Centroid'], 3)}** vs tetangga terdekat "
                f"**{fmt_id(err_row['Dist_Nearest_Other'], 3)}**."
            )

    # Footer diagnostik editorial (100% angka riil notebook)
    top3_str = ", ".join(
        f"{r['customer_id']} (Sil {fmt_id(r['Silhouette'], 2)})"
        for _, r in top5_error.head(3).iterrows()
    )
    st.html(
        f"""
        <div class="ed-footer">
          <div>
            <strong>Diagnostik Model (K=4 Optimal):</strong>
            Silhouette: {fmt_id(stats['sil_final'], 4)} |
            Davies-Bouldin: {fmt_id(stats['db_final'], 3)} |
            Calinski-Harabasz: {fmt_id(stats['ch_final'], 1)} |
            Elbow Inertia: {fmt_id(stats['inertia_final'], 0)} |
            <strong>Audit Borderline:</strong> {stats['n_sil_neg']} pelanggan Silhouette &lt; 0,
            {stats['n_sil_border']} Silhouette &lt; 0,1 ({escape(top3_str)}) |
            <strong>Prioritas Promo:</strong> {fmt_id(top_seg['Jumlah_Pelanggan'])} {escape(top_seg['Nama Segmen'])} untuk kampanye win-back.
          </div>
          <div>
            Sumber: retail_sales_dataset.csv | {fmt_id(stats['n_valid'])} transaksi valid dari {fmt_id(stats['n_customers'])} pelanggan unik
            ({stats['date_min']} s/d {stats['date_max']}) | Satuan: INR (₹) |
            Returned ({fmt_id(stats['returned_pct'], 1)}%) &amp; Pending ({fmt_id(stats['pending_pct'], 1)}%) dipertahankan sebagai gross RFM.
          </div>
        </div>
        """
    )


if __name__ == "__main__":
    main()
