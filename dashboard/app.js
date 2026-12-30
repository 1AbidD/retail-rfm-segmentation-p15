/**
 * Dashboard Statis Segmentasi Pelanggan Ritel (RFM + K-Means + PCA), Kelompok 3.
 * Nol backend Python, data riil berasal dari data/processed/*.csv via ./data.js.
 */

const ANIME_CDN = "https://cdn.jsdelivr.net/npm/animejs@4/+esm";
const PAGE_SIZE = 50;

const prefersReducedMotion = () =>
  Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);

let animePromise = null;
const loadAnime = () => {
  if (!animePromise) animePromise = import(ANIME_CDN);
  return animePromise;
};

const fmtId = (val, decimals = 0) => {
  const num = Number(val);
  if (!Number.isFinite(num)) return "0";
  const parts = num.toFixed(decimals).split(".");
  parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  return decimals > 0 ? parts.join(",") : parts[0];
};

const formatRevShort = (val) =>
  val >= 1_000_000 ? `₹${fmtId(val / 1e6, 2)}M` : `₹${fmtId(val, 0)}`;

const PLOTLY_CONFIG_INTERACTIVE = {
  responsive: true,
  displayModeBar: "hover",
  displaylogo: false,
  modeBarButtonsToRemove: ["lasso2d", "select2d", "autoScale2d"],
};

const PLOTLY_CONFIG_CLEAN = {
  responsive: true,
  displayModeBar: false,
};

const LABEL_OFFSETS = {
  "High-Value At Risk": [-54, -46],
  "Recent / Promising": [52, 34],
  "Loyal Repeaters (VIP)": [20, -34],
  "Hibernating / Low Value": [-54, 26],
};

function init() {
  const DATA = window.RFM_DASHBOARD_DATA;
  if (!DATA || !Array.isArray(DATA.rows) || !Array.isArray(DATA.segments)) {
    const err = document.getElementById("error-state");
    err.hidden = false;
    document.getElementById("main-content").hidden = true;
    return;
  }

  const { stats, segments, sweep, comp, top5, rows } = DATA;

  const state = {
    view: "overview",
    selectedSegs: new Set(segments.map((s) => s.idx)),
    maxRecency: stats.rec_max,
    minMonetary: 0,
    searchId: "",
    mapMode: "2d",
    playbookSegIdx: 0,
    sortKey: "m",
    sortAsc: false,
    page: 1,
    compMetric: "sil",
    selectedTop5Id: top5[0]?.id || "",
    prevKpi: { n: 0, rev: 0, sil: 0 },
    kpiAnim: null,
    matrixAnimated: false,
  };

  // DOM refs
  const els = {
    subtitle: document.getElementById("masthead-subtitle"),
    navTabs: Array.from(document.querySelectorAll(".nav-tab")),
    views: {
      overview: document.getElementById("view-overview"),
      playbook: document.getElementById("view-playbook"),
      validation: document.getElementById("view-validation"),
    },
    chipList: document.getElementById("segment-chips"),
    activeFilterNote: document.getElementById("active-filter-note"),
    btnExport: document.getElementById("btn-export-csv"),
    btnFilterToggle: document.getElementById("btn-filter-toggle"),
    btnPopoverClose: document.getElementById("btn-popover-close"),
    popover: document.getElementById("filter-popover"),
    inputRecency: document.getElementById("input-recency"),
    readoutRecency: document.getElementById("readout-recency"),
    inputMonetary: document.getElementById("input-monetary"),
    readoutMonetary: document.getElementById("readout-monetary"),
    inputSearch: document.getElementById("input-search-id"),
    explorerSearch: document.getElementById("explorer-search"),
    btnResetPopover: document.getElementById("btn-reset-popover"),
    btnResetEmpty: document.getElementById("btn-reset-empty"),
    emptyState: document.getElementById("empty-state"),
    mainContent: document.getElementById("main-content"),
    calloutCard: document.getElementById("callout-card"),
    calloutTitle: document.getElementById("callout-title"),
    calloutBody: document.getElementById("callout-body"),
    calloutMeta: document.getElementById("callout-meta"),
    mapSubtitle: document.getElementById("map-subtitle"),
    btnMode2d: document.getElementById("btn-mode-2d"),
    btnMode3d: document.getElementById("btn-mode-3d"),
    chartCluster: document.getElementById("chart-cluster"),
    chartPareto: document.getElementById("chart-pareto"),
    kpiN: document.getElementById("kpi-n"),
    kpiSubOrder: document.getElementById("kpi-sub-order"),
    kpiRev: document.getElementById("kpi-rev"),
    kpiSubRev: document.getElementById("kpi-sub-rev"),
    kpiSil: document.getElementById("kpi-sil"),
    kpiSubPca: document.getElementById("kpi-sub-pca"),
    matrixBodyOverview: document.getElementById("matrix-body-overview"),
    pbSegTabs: document.getElementById("playbook-seg-tabs"),
    pbPriority: document.getElementById("pb-priority"),
    pbName: document.getElementById("pb-name"),
    pbStrategy: document.getElementById("pb-strategy"),
    pbMetrics: document.getElementById("pb-metrics"),
    explorerTitle: document.getElementById("explorer-count-title"),
    singleHitBanner: document.getElementById("single-hit-banner"),
    explorerTbody: document.getElementById("explorer-tbody"),
    sortBtns: Array.from(document.querySelectorAll(".sort-btn")),
    paginationInfo: document.getElementById("pagination-info"),
    btnPrevPage: document.getElementById("btn-prev-page"),
    btnNextPage: document.getElementById("btn-next-page"),
    elbowRationale: document.getElementById("elbow-rationale"),
    chartElbow: document.getElementById("chart-elbow"),
    chartComp: document.getElementById("chart-comp"),
    metricToggle: document.getElementById("metric-toggle"),
    compTbody: document.getElementById("comp-tbody"),
    errorSummarySub: document.getElementById("error-summary-sub"),
    top5Tbody: document.getElementById("top5-tbody"),
    m2Id: document.getElementById("m2-id"),
    m2Explanation: document.getElementById("m2-explanation"),
    m2Dists: document.getElementById("m2-dists"),
    footer: document.getElementById("diagnostics-footer"),
  };

  // Setup slider bounds from real data
  els.subtitle.textContent = `RFM + K-Means Clustering (K=4) | ${fmtId(stats.n_valid)} transaksi valid, ${stats.date_min.slice(0, 4)}-${stats.date_max.slice(0, 4)}`;
  els.inputRecency.min = String(stats.rec_min);
  els.inputRecency.max = String(stats.rec_max);
  els.inputRecency.value = String(stats.rec_max);
  els.readoutRecency.textContent = `${fmtId(stats.rec_max)} hr`;

  els.inputMonetary.min = "0";
  els.inputMonetary.max = String(stats.mon_max);
  els.inputMonetary.value = "0";
  els.readoutMonetary.textContent = "₹0";

  // Helper: filtered customer rows
  function getFilteredRows() {
    const q = state.searchId.trim().toUpperCase();
    return rows.filter((row) => {
      if (!state.selectedSegs.has(row[4])) return false;
      if (row[1] > state.maxRecency) return false;
      if (row[3] < state.minMonetary) return false;
      if (q && !row[0].toUpperCase().includes(q)) return false;
      return true;
    });
  }

  // Build segment filter chips
  function renderFilterChips() {
    els.chipList.replaceChildren();
    const allSelected = state.selectedSegs.size === segments.length;

    const allBtn = document.createElement("button");
    allBtn.type = "button";
    allBtn.className = `seg-chip${allSelected ? " is-active" : ""}`;
    allBtn.setAttribute("aria-pressed", String(allSelected));
    allBtn.textContent = `Semua Pelanggan (${fmtId(stats.n_customers)})`;
    allBtn.addEventListener("click", () => {
      state.selectedSegs = new Set(segments.map((s) => s.idx));
      state.page = 1;
      updateAll();
    });
    els.chipList.appendChild(allBtn);

    segments.forEach((seg) => {
      const active = state.selectedSegs.has(seg.idx);
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `seg-chip${active ? " is-active" : ""}`;
      btn.style.setProperty("--chip-tint", seg.tint);
      btn.style.setProperty("--chip-border", seg.color);
      btn.setAttribute("aria-pressed", String(active));

      const dot = document.createElement("span");
      dot.className = "seg-chip-dot";
      dot.style.background = seg.color;
      btn.appendChild(dot);
      btn.appendChild(document.createTextNode(`${seg.short} (${fmtId(seg.count)})`));

      btn.addEventListener("click", () => {
        if (state.selectedSegs.has(seg.idx)) {
          state.selectedSegs.delete(seg.idx);
        } else {
          state.selectedSegs.add(seg.idx);
        }
        state.page = 1;
        updateAll();
      });
      els.chipList.appendChild(btn);
    });

    const notes = [];
    if (state.selectedSegs.size !== segments.length) {
      notes.push(`${state.selectedSegs.size}/${segments.length} segmen`);
    }
    if (state.maxRecency < stats.rec_max) notes.push(`Recency <= ${fmtId(state.maxRecency)} hr`);
    if (state.minMonetary > 0) notes.push(`Monetary >= ₹${fmtId(state.minMonetary)}`);
    if (state.searchId.trim()) notes.push(`ID: "${state.searchId.trim().toUpperCase()}"`);

    if (notes.length > 0) {
      els.activeFilterNote.textContent = `Filter aktif: ${notes.join(" | ")}`;
      els.activeFilterNote.hidden = false;
    } else {
      els.activeFilterNote.hidden = true;
    }
  }

  // Animated KPI Count-up (Anime.js v4 + offline fallback + reduced motion)
  function renderKpi(filtered) {
    const nSel = filtered.length;
    const revSel = filtered.reduce((acc, r) => acc + r[3], 0);
    const revPct = (revSel / stats.total_revenue) * 100;
    const custPct = (nSel / stats.n_customers) * 100;

    els.kpiSubOrder.textContent =
      nSel === stats.n_customers
        ? `dari ${fmtId(stats.n_valid)} transaksi valid`
        : `${fmtId(custPct, 1)}% dari ${fmtId(stats.n_customers)} pelanggan`;
    els.kpiSubRev.textContent = `₹${fmtId(revSel, 0)} INR (${fmtId(revPct, 1)}%)`;
    els.kpiSubPca.textContent = `PCA 2D: ${fmtId(stats.evr_total, 1)}% varians`;

    // Safe immediate text before async Anime.js
    const targetN = nSel;
    const targetRev = revSel;
    const targetSil = stats.sil_final;

    const same =
      state.prevKpi.n === targetN &&
      Math.abs(state.prevKpi.rev - targetRev) < 0.01 &&
      Math.abs(state.prevKpi.sil - targetSil) < 0.0001;

    els.kpiN.textContent = fmtId(targetN);
    els.kpiRev.textContent = formatRevShort(targetRev);
    els.kpiSil.textContent = fmtId(targetSil, 4);

    if (same || prefersReducedMotion()) {
      state.prevKpi = { n: targetN, rev: targetRev, sil: targetSil };
      return;
    }

    const start = { ...state.prevKpi };
    state.prevKpi = { n: targetN, rev: targetRev, sil: targetSil };
    state.kpiAnim?.pause?.();

    (async () => {
      try {
        const { animate } = await loadAnime();
        const tracker = { n: start.n, rev: start.rev, sil: start.sil };
        state.kpiAnim = animate(tracker, {
          n: targetN,
          rev: targetRev,
          sil: targetSil,
          duration: 540,
          ease: "outExpo",
          onUpdate: () => {
            els.kpiN.textContent = fmtId(Math.round(tracker.n));
            els.kpiRev.textContent = formatRevShort(tracker.rev);
            els.kpiSil.textContent = fmtId(tracker.sil, 4);
          },
          onComplete: () => {
            els.kpiN.textContent = fmtId(targetN);
            els.kpiRev.textContent = formatRevShort(targetRev);
            els.kpiSil.textContent = fmtId(targetSil, 4);
          },
        });
      } catch (_err) {
        els.kpiN.textContent = fmtId(targetN);
        els.kpiRev.textContent = formatRevShort(targetRev);
        els.kpiSil.textContent = fmtId(targetSil, 4);
      }
    })();
  }

  // Editorial Callout Card
  function renderCallout(filtered) {
    const nSel = filtered.length;
    const revSel = filtered.reduce((acc, r) => acc + r[3], 0);
    const topSeg = segments[0];

    if (nSel === stats.n_customers) {
      els.calloutTitle.textContent = `${fmtId(topSeg.rev_pct, 1)}% total omzet berasal dari satu segmen pasif: ${fmtId(topSeg.count)} pelanggan ${topSeg.name}.`;
      els.calloutBody.textContent = `${fmtId((stats.n_single / stats.n_customers) * 100, 1)}% seluruh pelanggan hanya bertransaksi satu kali, sehingga kampanye win-back dan konversi pembelian kedua menjadi prioritas utama.`;
    } else {
      const avgRec = filtered.reduce((a, r) => a + r[1], 0) / nSel;
      const avgMon = revSel / nSel;
      els.calloutTitle.textContent = `${fmtId(nSel)} pelanggan terpilih (${fmtId((nSel / stats.n_customers) * 100, 1)}%) menyumbang ${fmtId((revSel / stats.total_revenue) * 100, 1)}% omzet.`;
      els.calloutBody.textContent = `Rata-rata Recency subset ini adalah ${fmtId(avgRec)} hari dengan rata-rata nilai belanja ₹${fmtId(avgMon)}.`;
    }

    els.calloutMeta.replaceChildren();
    const strong = document.createElement("strong");
    strong.textContent = "CUST83939";
    els.calloutMeta.appendChild(document.createTextNode("Kasus borderline utama: "));
    els.calloutMeta.appendChild(strong);
    els.calloutMeta.appendChild(document.createTextNode(" (Silhouette -0,09, zona transisi Recent vs High-Value)."));
  }

  // Interactive Cluster Map (PCA 2D with Covariance Ellipses or RFM 3D)
  function renderClusterChart(filtered) {
    if (typeof window.Plotly === "undefined") return;
    const traces = [];
    const annotations = [];

    if (state.mapMode === "3d") {
      els.mapSubtitle.textContent = "Proyeksi 3D ruang log1p(Recency, Frequency, Monetary); geser untuk memutar sudut pandang";
      segments.forEach((seg) => {
        const sub = filtered.filter((r) => r[4] === seg.idx);
        if (sub.length === 0) return;
        traces.push({
          type: "scatter3d",
          mode: "markers",
          name: seg.short,
          x: sub.map((r) => Math.log1p(r[1])),
          y: sub.map((r) => Math.log1p(r[2])),
          z: sub.map((r) => Math.log1p(r[3])),
          customdata: sub.map((r) => [r[0], r[1], r[2], r[3], r[7]]),
          marker: {
            color: seg.color,
            symbol: seg.symbol,
            size: 3.6,
            opacity: 0.68,
          },
          hovertemplate:
            "<b>%{customdata[0]}</b><br>Recency: %{customdata[1]:,.0f} hr<br>" +
            "Frequency: %{customdata[2]:.0f}x<br>Monetary: ₹%{customdata[3]:,.0f}<br>" +
            "Silhouette: %{customdata[4]:.3f}<extra>%{fullData.name}</extra>",
        });
      });

      window.Plotly.react(
        els.chartCluster,
        traces,
        {
          margin: { l: 4, r: 4, t: 28, b: 4 },
          paper_bgcolor: "rgba(0,0,0,0)",
          plot_bgcolor: "rgba(0,0,0,0)",
          font: { family: "DM Sans, sans-serif", color: "#1A1A18", size: 11 },
          legend: { orientation: "h", yanchor: "bottom", y: 1.01, x: 0 },
          scene: {
            xaxis: { title: "log1p(Recency)", gridcolor: "#E5E0D6" },
            yaxis: { title: "log1p(Frequency)", gridcolor: "#E5E0D6" },
            zaxis: { title: "log1p(Monetary)", gridcolor: "#E5E0D6" },
          },
        },
        PLOTLY_CONFIG_INTERACTIVE
      );
      return;
    }

    els.mapSubtitle.textContent = `Proyeksi PCA 2D (${fmtId(stats.evr_total, 1)}% varians) dengan elips kovarians klaster dan centroid`;
    const activeSegIds = new Set();

    segments.forEach((seg) => {
      const sub = filtered.filter((r) => r[4] === seg.idx);
      if (sub.length === 0) return;
      activeSegIds.add(seg.idx);

      // Dashed confidence ellipse
      traces.push({
        type: "scatter",
        mode: "lines",
        x: seg.ellipse[0],
        y: seg.ellipse[1],
        line: { color: seg.color, width: 1.15, dash: "dash" },
        opacity: 0.55,
        hoverinfo: "skip",
        showlegend: false,
      });

      traces.push({
        type: "scattergl",
        mode: "markers",
        name: seg.short,
        x: sub.map((r) => r[5]),
        y: sub.map((r) => r[6]),
        customdata: sub.map((r) => [r[0], r[1], r[2], r[3], r[7]]),
        marker: {
          color: seg.color,
          symbol: seg.symbol,
          size: 5.8,
          opacity: 0.78,
          line: { width: 0.4, color: "#FFFFFF" },
        },
        hovertemplate:
          "<b>%{customdata[0]}</b><br>Recency: %{customdata[1]:,.0f} hr<br>" +
          "Frequency: %{customdata[2]:.0f}x<br>Monetary: ₹%{customdata[3]:,.0f}<br>" +
          "Silhouette: %{customdata[4]:.3f}<extra>%{fullData.name}</extra>",
        showlegend: false,
      });
    });

    // Centroids & callout annotations (scattergl so markers render above the WebGL point cloud)
    const activeSegObjs = segments.filter((s) => activeSegIds.has(s.idx));
    traces.push({
      type: "scattergl",
      mode: "markers",
      name: "Centroid",
      x: activeSegObjs.map((s) => s.centroid[0]),
      y: activeSegObjs.map((s) => s.centroid[1]),
      text: activeSegObjs.map((s) => s.name),
      marker: {
        symbol: "x",
        size: 10,
        color: "#1A1A18",
        line: { color: "#FFFFFF", width: 1.5 },
      },
      hovertemplate: "<b>Centroid: %{text}</b><br>PCA1: %{x:.2f}<br>PCA2: %{y:.2f}<extra></extra>",
      showlegend: false,
    });

    activeSegObjs.forEach((seg) => {
      const [ax, ay] = LABEL_OFFSETS[seg.name] || [0, -34];
      annotations.push({
        x: seg.centroid[0],
        y: seg.centroid[1],
        text: `<b>${seg.short}</b><br>(n=${fmtId(seg.count)} | Centroid)`,
        showarrow: true,
        arrowhead: 0,
        arrowwidth: 1,
        arrowcolor: seg.color,
        ax,
        ay,
        align: "left",
        font: { size: 9.5, color: "#1A1A18", family: "DM Sans, sans-serif" },
        bgcolor: "rgba(248, 247, 243, 0.94)",
        bordercolor: seg.color,
        borderwidth: 1,
        borderpad: 3,
      });
    });

    // Borderline spotlight pin: CUST83939
    const pin = filtered.find((r) => r[0] === "CUST83939");
    if (pin) {
      traces.push({
        type: "scattergl",
        mode: "markers",
        x: [pin[5]],
        y: [pin[6]],
        marker: { size: 10, color: "#FFFFFF", line: { color: "#1A1A18", width: 2 } },
        hovertemplate:
          `<b>Kasus Borderline: CUST83939</b><br>R=${pin[1]} hr | F=${pin[2]}x | M=₹${fmtId(pin[3])}<br>` +
          `Silhouette=${fmtId(pin[7], 3)}<extra></extra>`,
        showlegend: false,
      });
      annotations.push({
        x: pin[5],
        y: pin[6],
        text: "<b>Pelanggan: CUST83939</b>",
        showarrow: true,
        arrowhead: 0,
        arrowwidth: 1,
        arrowcolor: "#1A1A18",
        ax: 58,
        ay: -12,
        font: { size: 9.5, color: "#1A1A18", family: "IBM Plex Mono, monospace" },
        bgcolor: "#FFFFFF",
        bordercolor: "#DDD7CC",
        borderwidth: 1,
        borderpad: 3,
      });
    }

    window.Plotly.react(
      els.chartCluster,
      traces,
      {
        margin: { l: 48, r: 16, t: 10, b: 42 },
        paper_bgcolor: "rgba(0,0,0,0)",
        plot_bgcolor: "rgba(0,0,0,0)",
        hovermode: "closest",
        font: { family: "DM Sans, sans-serif", color: "#1A1A18", size: 11.5 },
        annotations,
        xaxis: {
          title: `PCA1 (${fmtId(stats.evr_pc1, 1)}% varians)`,
          gridcolor: "#E6E1D7",
          zerolinecolor: "#CBC3B4",
        },
        yaxis: {
          title: `PCA2 (${fmtId(stats.evr_pc2, 1)}% varians)`,
          gridcolor: "#E6E1D7",
          zerolinecolor: "#CBC3B4",
        },
        hoverlabel: { bgcolor: "#1A1A18", font: { color: "#FFFFFF" }, bordercolor: "#1A1A18" },
      },
      PLOTLY_CONFIG_INTERACTIVE
    );
  }

  // 100% Horizontal Stacked Pareto Bar (4 real segments)
  function renderParetoChart() {
    if (typeof window.Plotly === "undefined") return;
    const traces = segments.map((seg) => ({
      type: "bar",
      orientation: "h",
      name: seg.short,
      y: ["Proporsi Pelanggan", "Proporsi Omzet"],
      x: [seg.cust_pct, seg.rev_pct],
      marker: {
        color: seg.color,
        opacity: state.selectedSegs.has(seg.idx) ? 1 : 0.25,
        line: { color: "#F8F7F3", width: 1.2 },
      },
      text: [
        seg.cust_pct >= 13 ? `${fmtId(seg.cust_pct, 1)}%` : "",
        seg.rev_pct >= 13 ? `${fmtId(seg.rev_pct, 1)}%` : "",
      ],
      textposition: "inside",
      insidetextanchor: "middle",
      insidetextorientation: "horizontal",
      textfont: { color: "#FFFFFF", size: 11, family: "IBM Plex Mono, monospace" },
      hovertemplate: `<b>${seg.name}</b><br>%{y}: %{x:.2f}%<extra></extra>`,
    }));

    window.Plotly.react(
      els.chartPareto,
      traces,
      {
        barmode: "stack",
        showlegend: false,
        margin: { l: 120, r: 10, t: 6, b: 26 },
        paper_bgcolor: "rgba(0,0,0,0)",
        plot_bgcolor: "rgba(0,0,0,0)",
        font: { family: "DM Sans, sans-serif", color: "#1A1A18", size: 11 },
        xaxis: {
          range: [0, 100],
          ticksuffix: "%",
          tickvals: [0, 25, 50, 75, 100],
          gridcolor: "#E6E1D7",
          tickfont: { size: 10 },
        },
        yaxis: { tickfont: { size: 11, color: "#1A1A18" } },
        hoverlabel: { bgcolor: "#1A1A18", font: { color: "#FFFFFF" }, bordercolor: "#1A1A18" },
      },
      PLOTLY_CONFIG_CLEAN
    );
  }

  // Pastel RFM Matrix Table (click row to toggle focus)
  function renderMatrixTable() {
    const recMin = Math.min(...segments.map((s) => s.rec_mean));
    const recMax = Math.max(...segments.map((s) => s.rec_mean));
    const monMax = Math.max(...segments.map((s) => s.mon_mean));

    els.matrixBodyOverview.replaceChildren();
    const trs = segments.map((seg) => {
      const tr = document.createElement("tr");
      tr.title = `Klik untuk memfilter segmen ${seg.name}`;
      if (!state.selectedSegs.has(seg.idx)) tr.style.opacity = "0.45";

      const tdSeg = document.createElement("td");
      const wrap = document.createElement("span");
      wrap.className = "seg-cell-name";
      const dot = document.createElement("span");
      dot.className = "seg-dot";
      dot.style.background = seg.color;
      wrap.appendChild(dot);
      wrap.appendChild(document.createTextNode(seg.short));
      tdSeg.appendChild(wrap);
      tr.appendChild(tdSeg);

      const recBg = seg.rec_mean <= recMin * 1.5 ? "#D9E3EF" : seg.rec_mean >= recMax * 0.9 ? "#EED4CA" : "#F8F7F3";
      const freqBg = seg.freq_mean > 1.5 ? "#DEEBE1" : "#F8F7F3";
      const monBg = seg.mon_mean >= monMax * 0.7 ? "#F8EDE1" : seg.mon_mean < 10000 ? "#E6E5E1" : "#F8F7F3";
      const revBg = seg.rev_pct >= 50 ? "#EED4CA" : "#F8F7F3";

      [
        [`${fmtId(seg.rec_mean)} hr`, recBg, false],
        [`${fmtId(seg.freq_mean, 2)}x`, freqBg, false],
        [`₹${fmtId(seg.mon_mean)}`, monBg, false],
        [`${fmtId(seg.rev_pct, 1)}%`, revBg, true],
      ].forEach(([txt, bg, bold]) => {
        const td = document.createElement("td");
        td.className = "num";
        td.style.background = bg;
        if (bold) td.style.fontWeight = "600";
        td.textContent = txt;
        tr.appendChild(td);
      });

      tr.addEventListener("click", () => {
        const onlyThis = state.selectedSegs.size === 1 && state.selectedSegs.has(seg.idx);
        state.selectedSegs = onlyThis ? new Set(segments.map((s) => s.idx)) : new Set([seg.idx]);
        state.page = 1;
        updateAll();
      });

      els.matrixBodyOverview.appendChild(tr);
      return tr;
    });

    if (!state.matrixAnimated && !prefersReducedMotion()) {
      state.matrixAnimated = true;
      (async () => {
        try {
          const { animate, stagger } = await loadAnime();
          animate(trs, {
            opacity: [0, 1],
            translateX: [-8, 0],
            delay: stagger(55),
            duration: 360,
            ease: "outCubic",
          });
        } catch (_err) {
          trs.forEach((tr) => {
            tr.style.opacity = "1";
            tr.style.transform = "none";
          });
        }
      })();
    }
  }

  // VIEW 2: Promo Playbook + Paginated Customer Table
  function renderPlaybook(filtered) {
    els.pbSegTabs.replaceChildren();
    segments.forEach((seg) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `pb-tab-btn${state.playbookSegIdx === seg.idx ? " is-active" : ""}`;
      btn.textContent = seg.short;
      btn.addEventListener("click", () => {
        state.playbookSegIdx = seg.idx;
        renderPlaybook(filtered);
      });
      els.pbSegTabs.appendChild(btn);
    });

    const seg = segments[state.playbookSegIdx];
    els.pbPriority.textContent = seg.priority;
    els.pbName.textContent = seg.name;
    els.pbStrategy.textContent = seg.strategy;

    els.pbMetrics.replaceChildren();
    [
      ["Pelanggan", fmtId(seg.count)],
      ["Rata-rata Recency", `${fmtId(seg.rec_mean)} hr`],
      ["Frequency", `${fmtId(seg.freq_mean, 2)}x`],
      ["Rata-rata Monetary", `₹${fmtId(seg.mon_mean)}`],
      ["Pangsa omzet", `${fmtId(seg.rev_pct, 1)}%`],
    ].forEach(([lbl, val]) => {
      const box = document.createElement("div");
      box.className = "pb-stat";
      const l = document.createElement("div");
      l.className = "pb-stat-label";
      l.textContent = lbl;
      const v = document.createElement("div");
      v.className = "pb-stat-value";
      v.textContent = val;
      box.appendChild(l);
      box.appendChild(v);
      els.pbMetrics.appendChild(box);
    });

    // Sort filtered rows
    const sortIdxMap = { id: 0, r: 1, f: 2, m: 3, seg: 4, sil: 7 };
    const colIdx = sortIdxMap[state.sortKey] ?? 3;
    const sorted = [...filtered].sort((a, b) => {
      const av = a[colIdx];
      const bv = b[colIdx];
      if (typeof av === "string") return state.sortAsc ? av.localeCompare(bv) : bv.localeCompare(av);
      return state.sortAsc ? av - bv : bv - av;
    });

    els.explorerTitle.textContent = `Daftar pelanggan terfilter (${fmtId(sorted.length)} baris)`;

    // Highlight banner if searching single customer
    if (state.searchId.trim() && sorted.length === 1) {
      const r = sorted[0];
      const segObj = segments[r[4]];
      const nbObj = segments[r[8]];
      els.singleHitBanner.textContent =
        `Ditemukan ${r[0]}: segmen ${segObj.name} | Recency ${fmtId(r[1])} hr | Frequency ${r[2]}x | ` +
        `Monetary ₹${fmtId(r[3], 2)} | Silhouette ${fmtId(r[7], 3)} (tetangga terdekat: ${nbObj.name}).`;
      els.singleHitBanner.hidden = false;
    } else {
      els.singleHitBanner.hidden = true;
    }

    const totalPages = Math.max(1, Math.ceil(sorted.length / PAGE_SIZE));
    if (state.page > totalPages) state.page = totalPages;
    const start = (state.page - 1) * PAGE_SIZE;
    const slice = sorted.slice(start, start + PAGE_SIZE);

    els.explorerTbody.replaceChildren();
    slice.forEach((r) => {
      const tr = document.createElement("tr");
      const segObj = segments[r[4]];
      const nbObj = segments[r[8]];

      const tdId = document.createElement("td");
      tdId.className = "mono";
      tdId.textContent = r[0];
      tr.appendChild(tdId);

      const tdR = document.createElement("td");
      tdR.className = "num";
      tdR.textContent = fmtId(r[1]);
      tr.appendChild(tdR);

      const tdF = document.createElement("td");
      tdF.className = "num";
      tdF.textContent = `${r[2]}x`;
      tr.appendChild(tdF);

      const tdM = document.createElement("td");
      tdM.className = "num";
      tdM.textContent = `₹${fmtId(r[3], 2)}`;
      tr.appendChild(tdM);

      const tdSeg = document.createElement("td");
      const span = document.createElement("span");
      span.className = "seg-cell-name";
      const dot = document.createElement("span");
      dot.className = "seg-dot";
      dot.style.background = segObj.color;
      span.appendChild(dot);
      span.appendChild(document.createTextNode(segObj.name));
      tdSeg.appendChild(span);
      tr.appendChild(tdSeg);

      const tdNb = document.createElement("td");
      tdNb.textContent = nbObj.name;
      tr.appendChild(tdNb);

      const tdSil = document.createElement("td");
      tdSil.className = "num";
      tdSil.textContent = fmtId(r[7], 3);
      if (r[7] < 0) tdSil.style.color = "#CA521B";
      tr.appendChild(tdSil);

      els.explorerTbody.appendChild(tr);
    });

    els.paginationInfo.textContent = `Halaman ${state.page} dari ${totalPages} (baris ${fmtId(start + 1)}-${fmtId(start + slice.length)} dari ${fmtId(sorted.length)})`;
    els.btnPrevPage.disabled = state.page <= 1;
    els.btnNextPage.disabled = state.page >= totalPages;

    els.sortBtns.forEach((b) => {
      const key = b.dataset.sort;
      const baseText = b.textContent.replace(/ [↑↓]$/, "");
      if (key === state.sortKey) {
        b.classList.add("is-active");
        b.textContent = `${baseText} ${state.sortAsc ? "↑" : "↓"}`;
      } else {
        b.classList.remove("is-active");
        b.textContent = baseText;
      }
    });
  }

  // VIEW 3: Validation Charts + Top-5 M2 Error Audit
  function renderValidation() {
    const k2Sil = sweep.find((s) => s.k === 2)?.sil ?? 0.776;
    els.elbowRationale.textContent =
      `K=2 mencatat Silhouette tertinggi (${fmtId(k2Sil, 3)}), namun hanya memisahkan ${fmtId(stats.n_repeat)} repeat buyer dari ${fmtId(stats.n_single)} pembeli tunggal. K=4 dipilih sebagai titik siku terbaik secara bisnis.`;

    if (typeof window.Plotly !== "undefined") {
      window.Plotly.react(
        els.chartElbow,
        [
          {
            type: "scatter",
            mode: "lines+markers",
            name: "Inertia (Elbow)",
            x: sweep.map((s) => s.k),
            y: sweep.map((s) => s.inertia),
            line: { color: "#2A67A5", width: 2.4 },
            marker: { size: 7 },
            yaxis: "y1",
            hovertemplate: "K=%{x}<br>Inertia: %{y:,.1f}<extra></extra>",
          },
          {
            type: "scatter",
            mode: "lines+markers",
            name: "Silhouette Score",
            x: sweep.map((s) => s.k),
            y: sweep.map((s) => s.sil),
            line: { color: "#CA521B", width: 2.4, dash: "dash" },
            marker: { size: 7, symbol: "square" },
            yaxis: "y2",
            hovertemplate: "K=%{x}<br>Silhouette: %{y:.4f}<extra></extra>",
          },
        ],
        {
          margin: { l: 54, r: 54, t: 42, b: 42 },
          paper_bgcolor: "rgba(0,0,0,0)",
          plot_bgcolor: "rgba(0,0,0,0)",
          font: { family: "DM Sans, sans-serif", color: "#1A1A18", size: 11.5 },
          legend: { orientation: "h", yanchor: "bottom", y: 1.03, x: 0 },
          xaxis: { title: "Jumlah klaster (K)", dtick: 1, gridcolor: "#E6E1D7" },
          yaxis: { title: "Inertia", gridcolor: "#E6E1D7" },
          yaxis2: { title: "Silhouette Score", overlaying: "y", side: "right", showgrid: false },
          shapes: [
            {
              type: "line",
              x0: 4,
              x1: 4,
              y0: 0,
              y1: 1,
              yref: "paper",
              line: { color: "#2E7D5B", width: 2, dash: "dot" },
            },
          ],
          annotations: [
            {
              x: 4,
              y: 0.08,
              yref: "paper",
              xshift: 42,
              text: "<b>K=4 terpilih</b>",
              showarrow: false,
              font: { size: 11, color: "#2E7D5B" },
              bgcolor: "#F8F7F3",
              bordercolor: "#DDD7CC",
              borderwidth: 1,
              borderpad: 3,
            },
          ],
        },
        PLOTLY_CONFIG_INTERACTIVE
      );

      renderCompChart();
    }

    // Comparison table
    els.compTbody.replaceChildren();
    comp.forEach((c) => {
      const tr = document.createElement("tr");
      if (c.model.includes("K-Means")) tr.className = "is-highlight";
      [
        [c.model, ""],
        [fmtId(c.sil, 4), "num"],
        [fmtId(c.db, 3), "num"],
        [fmtId(c.ch, 1), "num"],
        [c.sizes, "mono"],
      ].forEach(([txt, cls]) => {
        const td = document.createElement("td");
        if (cls) td.className = cls;
        td.textContent = txt;
        tr.appendChild(td);
      });
      els.compTbody.appendChild(tr);
    });

    // Top-5 borderline audit
    els.errorSummarySub.textContent =
      `Terdapat ${stats.n_sil_neg} pelanggan (${fmtId((stats.n_sil_neg / stats.n_customers) * 100, 2)}%) dengan Silhouette < 0 dan ` +
      `${stats.n_sil_border} pelanggan (${fmtId((stats.n_sil_border / stats.n_customers) * 100, 2)}%) borderline (< 0,1). Klik salah satu baris untuk inspeksi teknis.`;

    els.top5Tbody.replaceChildren();
    top5.forEach((item) => {
      const tr = document.createElement("tr");
      if (item.id === state.selectedTop5Id) tr.className = "is-selected";
      [
        [item.id, "mono"],
        [`${fmtId(item.r)} hr`, "num"],
        [`${item.f}x`, "num"],
        [`₹${fmtId(item.m, 2)}`, "num"],
        [item.seg, ""],
        [item.neighbor, ""],
        [fmtId(item.sil, 3), "num"],
      ].forEach(([txt, cls]) => {
        const td = document.createElement("td");
        if (cls) td.className = cls;
        td.textContent = txt;
        tr.appendChild(td);
      });
      tr.addEventListener("click", () => {
        state.selectedTop5Id = item.id;
        renderValidation();
      });
      els.top5Tbody.appendChild(tr);
    });

    const cur = top5.find((t) => t.id === state.selectedTop5Id) || top5[0];
    if (cur) {
      els.m2Id.textContent = `${cur.id} (Silhouette ${fmtId(cur.sil, 3)})`;
      els.m2Explanation.textContent =
        `Pelanggan ini ditempatkan di segmen ${cur.seg} (R=${fmtId(cur.r)} hari, F=${cur.f}x, M=₹${fmtId(cur.m, 2)}), ` +
        `namun letaknya di ruang log1p terstandarisasi sangat dekat dengan segmen ${cur.neighbor}. Karena 98,1% pelanggan hanya bertransaksi satu kali ` +
        `dan batas klaster K-Means bersifat sferis kaku, kasus pada zona transisi mudah mengalami tumpang tindih antar klaster.`;

      els.m2Dists.replaceChildren();
      [
        ["Jarak ke centroid sendiri", fmtId(cur.d_own, 3)],
        ["Jarak ke tetangga terdekat", fmtId(cur.d_near, 3)],
      ].forEach(([lbl, val]) => {
        const box = document.createElement("div");
        box.className = "dist-box";
        const l = document.createElement("div");
        l.className = "dist-label";
        l.textContent = lbl;
        const v = document.createElement("div");
        v.className = "dist-val";
        v.textContent = val;
        box.appendChild(l);
        box.appendChild(v);
        els.m2Dists.appendChild(box);
      });
    }
  }

  function renderCompChart() {
    if (typeof window.Plotly === "undefined") return;
    const labels = {
      sil: "Silhouette Score (makin tinggi makin baik)",
      db: "Davies-Bouldin Index (makin rendah makin baik)",
      ch: "Calinski-Harabasz Score (makin tinggi makin baik)",
    };
    const vals = comp.map((c) => c[state.compMetric]);
    const maxVal = Math.max(...vals);
    const fmtText = (v) => (state.compMetric === "ch" ? fmtId(v, 0) : fmtId(v, 3));

    window.Plotly.react(
      els.chartComp,
      [
        {
          type: "bar",
          orientation: "h",
          y: comp.map((c) => c.model),
          x: vals,
          marker: { color: comp.map((c) => (c.model.includes("K-Means") ? "#CA521B" : "#A8A298")) },
          text: vals.map(fmtText),
          textposition: "outside",
          cliponaxis: false,
          hovertemplate: "<b>%{y}</b><br>Nilai: %{x:.4f}<extra></extra>",
        },
      ],
      {
        margin: { l: 170, r: 58, t: 10, b: 38 },
        paper_bgcolor: "rgba(0,0,0,0)",
        plot_bgcolor: "rgba(0,0,0,0)",
        font: { family: "DM Sans, sans-serif", color: "#1A1A18", size: 11.5 },
        yaxis: { autorange: "reversed", showgrid: false },
        xaxis: { title: labels[state.compMetric], range: [0, maxVal * 1.24], gridcolor: "#E6E1D7" },
      },
      PLOTLY_CONFIG_CLEAN
    );
  }

  // Diagnostics Footer
  function renderFooter() {
    const top3Text = top5
      .slice(0, 3)
      .map((t) => `${t.id} (Sil ${fmtId(t.sil, 2)})`)
      .join(", ");
    const topSeg = segments[0];

    els.footer.replaceChildren();
    const line1 = document.createElement("div");
    const addBold = (parent, txt) => {
      const s = document.createElement("strong");
      s.textContent = txt;
      parent.appendChild(s);
    };
    addBold(line1, "Diagnostik Model (K=4 Optimal): ");
    line1.appendChild(
      document.createTextNode(
        `Silhouette: ${fmtId(stats.sil_final, 4)} | Davies-Bouldin: ${fmtId(stats.db_final, 3)} | ` +
          `Calinski-Harabasz: ${fmtId(stats.ch_final, 1)} | Elbow Inertia: ${fmtId(stats.inertia_final, 0)} | `
      )
    );
    addBold(line1, "Audit Borderline: ");
    line1.appendChild(
      document.createTextNode(`${stats.n_sil_neg} pelanggan Silhouette < 0, ${stats.n_sil_border} Silhouette < 0,1 (${top3Text}) | `)
    );
    addBold(line1, "Prioritas Promo: ");
    line1.appendChild(document.createTextNode(`${fmtId(topSeg.count)} ${topSeg.name} untuk kampanye win-back.`));

    const line2 = document.createElement("div");
    line2.textContent =
      `Sumber: retail_sales_dataset.csv | ${fmtId(stats.n_valid)} transaksi valid dari ${fmtId(stats.n_customers)} pelanggan unik ` +
      `(${stats.date_min} s/d ${stats.date_max}) | Satuan: INR (₹) | Returned (${fmtId(stats.returned_pct, 1)}%) & ` +
      `Pending (${fmtId(stats.pending_pct, 1)}%) dipertahankan sebagai gross RFM.`;

    els.footer.appendChild(line1);
    els.footer.appendChild(line2);
  }

  function resizeVisibleCharts() {
    if (typeof window.Plotly === "undefined") return;
    const targets = state.view === "overview"
      ? [els.chartCluster, els.chartPareto]
      : state.view === "validation"
        ? [els.chartElbow, els.chartComp]
        : [];
    targets.forEach((el) => {
      if (el && el.offsetWidth > 0) {
        try {
          window.Plotly.Plots.resize(el);
        } catch (_err) {
          // Ignore chart containers not yet initialized
        }
      }
    });
  }

  // Master Update
  function updateAll() {
    renderFilterChips();
    const filtered = getFilteredRows();
    const isEmpty = filtered.length === 0;

    els.emptyState.hidden = !isEmpty;
    els.mainContent.hidden = isEmpty;
    els.btnExport.disabled = isEmpty;

    if (isEmpty) return;

    Object.entries(els.views).forEach(([key, panel]) => {
      panel.hidden = key !== state.view;
    });

    if (state.view === "overview") {
      renderCallout(filtered);
      renderKpi(filtered);
      renderClusterChart(filtered);
      renderParetoChart();
      renderMatrixTable();
    } else if (state.view === "playbook") {
      renderPlaybook(filtered);
    } else {
      renderValidation();
    }

    requestAnimationFrame(resizeVisibleCharts);
  }

  function resetAllFilters() {
    state.selectedSegs = new Set(segments.map((s) => s.idx));
    state.maxRecency = stats.rec_max;
    state.minMonetary = 0;
    state.searchId = "";
    state.page = 1;
    els.inputRecency.value = String(stats.rec_max);
    els.readoutRecency.textContent = `${fmtId(stats.rec_max)} hr`;
    els.inputMonetary.value = "0";
    els.readoutMonetary.textContent = "₹0";
    els.inputSearch.value = "";
    els.explorerSearch.value = "";
    updateAll();
  }

  // CSV Export (real client-side Blob download)
  function exportFilteredCsv() {
    const filtered = getFilteredRows();
    if (filtered.length === 0) return;
    const header = "customer_id,Recency,Frequency,Monetary,Nama Segmen,Nearest_Other_Segmen,Silhouette";
    const lines = filtered
      .slice()
      .sort((a, b) => b[3] - a[3])
      .map((r) => {
        const seg = segments[r[4]].name;
        const nb = segments[r[8]].name;
        return `${r[0]},${r[1]},${r[2]},${r[3].toFixed(2)},"${seg}","${nb}",${r[7].toFixed(4)}`;
      });
    const blob = new Blob([header + "\n" + lines.join("\n")], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "rfm_segmented_kelompok3.csv";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }

  // Event Wiring
  els.navTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const nextView = tab.dataset.view;
      if (state.view === nextView) return;
      state.view = nextView;
      els.navTabs.forEach((t) => {
        const active = t.dataset.view === nextView;
        t.classList.toggle("is-active", active);
        t.setAttribute("aria-selected", String(active));
      });
      updateAll();
      const activePanel = els.views[nextView];
      if (!prefersReducedMotion() && activePanel) {
        (async () => {
          try {
            const { animate } = await loadAnime();
            animate(activePanel, { opacity: [0.4, 1], translateY: [6, 0], duration: 280, ease: "outExpo" });
          } catch (_err) {
            activePanel.style.opacity = "1";
          }
        })();
      }
    });
  });

  // Popover controls + Escape + outside click
  function setPopoverOpen(open) {
    els.popover.hidden = !open;
    els.btnFilterToggle.setAttribute("aria-expanded", String(open));
    if (!open) els.btnFilterToggle.focus();
  }

  els.btnFilterToggle.addEventListener("click", (e) => {
    e.stopPropagation();
    setPopoverOpen(els.popover.hidden);
  });
  els.btnPopoverClose.addEventListener("click", () => setPopoverOpen(false));
  document.addEventListener("click", (e) => {
    if (!els.popover.hidden && !els.popover.contains(e.target) && e.target !== els.btnFilterToggle) {
      els.popover.hidden = true;
      els.btnFilterToggle.setAttribute("aria-expanded", "false");
    }
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !els.popover.hidden) setPopoverOpen(false);
  });

  let filterDebounceTimer = null;
  const scheduleUpdate = () => {
    clearTimeout(filterDebounceTimer);
    filterDebounceTimer = setTimeout(updateAll, 70);
  };

  els.inputRecency.addEventListener("input", (e) => {
    state.maxRecency = Number(e.target.value);
    els.readoutRecency.textContent = `${fmtId(state.maxRecency)} hr`;
    state.page = 1;
    scheduleUpdate();
  });

  els.inputMonetary.addEventListener("input", (e) => {
    state.minMonetary = Number(e.target.value);
    els.readoutMonetary.textContent = `₹${fmtId(state.minMonetary)}`;
    state.page = 1;
    scheduleUpdate();
  });

  const handleSearchSync = (val) => {
    state.searchId = val;
    els.inputSearch.value = val;
    els.explorerSearch.value = val;
    state.page = 1;
    scheduleUpdate();
  };
  els.inputSearch.addEventListener("input", (e) => handleSearchSync(e.target.value));
  els.explorerSearch.addEventListener("input", (e) => handleSearchSync(e.target.value));

  els.btnResetPopover.addEventListener("click", () => {
    resetAllFilters();
    setPopoverOpen(false);
  });
  els.btnResetEmpty.addEventListener("click", resetAllFilters);
  els.btnExport.addEventListener("click", exportFilteredCsv);

  // PCA 2D / RFM 3D toggle
  [els.btnMode2d, els.btnMode3d].forEach((btn) => {
    btn.addEventListener("click", () => {
      state.mapMode = btn.dataset.mode;
      els.btnMode2d.classList.toggle("is-active", state.mapMode === "2d");
      els.btnMode2d.setAttribute("aria-pressed", String(state.mapMode === "2d"));
      els.btnMode3d.classList.toggle("is-active", state.mapMode === "3d");
      els.btnMode3d.setAttribute("aria-pressed", String(state.mapMode === "3d"));
      renderClusterChart(getFilteredRows());
    });
  });

  // Table sort & pagination
  els.sortBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const k = btn.dataset.sort;
      if (state.sortKey === k) {
        state.sortAsc = !state.sortAsc;
      } else {
        state.sortKey = k;
        state.sortAsc = k === "id" || k === "seg";
      }
      state.page = 1;
      renderPlaybook(getFilteredRows());
    });
  });

  els.btnPrevPage.addEventListener("click", () => {
    if (state.page > 1) {
      state.page -= 1;
      renderPlaybook(getFilteredRows());
    }
  });
  els.btnNextPage.addEventListener("click", () => {
    state.page += 1;
    renderPlaybook(getFilteredRows());
  });

  // Model comparison metric switcher
  els.metricToggle.querySelectorAll("button").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.compMetric = btn.dataset.metric;
      els.metricToggle.querySelectorAll("button").forEach((b) => {
        const active = b.dataset.metric === state.compMetric;
        b.classList.toggle("is-active", active);
        b.setAttribute("aria-pressed", String(active));
      });
      renderCompChart();
    });
  });

  // Wait for deferred Plotly script if not yet ready, then render initial screen
  renderFooter();
  const boot = () => {
    if (typeof window.Plotly === "undefined") {
      setTimeout(boot, 40);
      return;
    }
    updateAll();
  };
  boot();
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", init);
} else {
  init();
}
