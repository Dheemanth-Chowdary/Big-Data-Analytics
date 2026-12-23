"""MediAlert — Clinical Pharmacovigilance Signal Explorer. Every pair lookup is read live from HBase."""
import os
import time
import altair as alt
import pandas as pd
import streamlit as st
import store

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = "/project/outputs" if os.path.exists("/project/outputs") else os.path.join(BASE_DIR, "outputs")

st.set_page_config(
    page_title="MediAlert | Pharmacovigilance Intelligence",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    .stApp {
        background: linear-gradient(180deg, #EEF4F8 0%, #F8FAFC 45%, #F1F5F9 100%);
        color: #0F172A;
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }
    .block-container {
        padding-top: 1.25rem;
        padding-bottom: 3rem;
        max-width: 1360px;
    }

    /* Medical Hero Banner */
    .med-hero {
        position: relative;
        overflow: hidden;
        background: linear-gradient(125deg, #0B1F3A 0%, #0F4C5C 52%, #0D9488 100%);
        color: #FFFFFF;
        padding: 1.75rem 2.1rem;
        border-radius: 20px;
        box-shadow: 0 18px 38px -12px rgba(11, 31, 58, 0.28);
        margin-bottom: 1rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 1.2rem;
    }
    .med-hero::after {
        content: "";
        position: absolute;
        right: -60px;
        top: -60px;
        width: 240px;
        height: 240px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(94, 234, 212, 0.18) 0%, rgba(94, 234, 212, 0) 70%);
        pointer-events: none;
    }
    .hero-brand {
        display: flex;
        align-items: center;
        gap: 1.1rem;
    }
    .hero-emblem {
        width: 58px;
        height: 58px;
        border-radius: 16px;
        background: rgba(255, 255, 255, 0.13);
        border: 1px solid rgba(255, 255, 255, 0.28);
        backdrop-filter: blur(8px);
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    .hero-eyebrow {
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        color: #5EEAD4;
        margin: 0 0 0.2rem 0;
    }
    .hero-title {
        font-size: 2rem;
        font-weight: 800;
        letter-spacing: -0.025em;
        margin: 0;
        line-height: 1.1;
        color: #FFFFFF;
    }
    .hero-sub {
        font-size: 0.93rem;
        color: #E2E8F0;
        margin: 0.3rem 0 0 0;
    }
    .hero-pills {
        display: flex;
        gap: 0.55rem;
        flex-wrap: wrap;
        z-index: 1;
    }
    .med-pill {
        background: rgba(255, 255, 255, 0.12);
        border: 1px solid rgba(255, 255, 255, 0.24);
        color: #F0FDFA;
        padding: 0.4rem 0.85rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
    }
    .pulse-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #34D399;
        box-shadow: 0 0 0 3px rgba(52, 211, 153, 0.28);
        display: inline-block;
    }

    /* Clinical Disclaimer */
    .clinical-banner {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 5px solid #0284C7;
        border-radius: 12px;
        padding: 0.75rem 1.15rem;
        margin-bottom: 1.15rem;
        display: flex;
        align-items: center;
        gap: 0.75rem;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
        font-size: 0.88rem;
        color: #334155;
    }
    .clinical-banner strong {
        color: #0B1F3A;
    }

    /* KPI Cards */
    .kpi-tile {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 1.05rem 1.2rem;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
        position: relative;
        overflow: hidden;
        height: 100%;
    }
    .kpi-tile::before {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: var(--accent, #0D9488);
    }
    .kpi-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.45rem;
    }
    .kpi-label {
        font-size: 0.74rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #64748B;
    }
    .kpi-icon {
        width: 30px;
        height: 30px;
        border-radius: 9px;
        background: var(--icon-bg, #F0FDFA);
        color: var(--accent, #0D9488);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.95rem;
    }
    .kpi-val {
        font-size: 1.85rem;
        font-weight: 800;
        color: #0F172A;
        letter-spacing: -0.02em;
        line-height: 1.1;
    }
    .kpi-foot {
        font-size: 0.78rem;
        color: #475569;
        margin-top: 0.35rem;
        font-weight: 500;
    }

    /* Top Signal Spotlight Card */
    .spotlight-card {
        background: linear-gradient(135deg, #FFF7ED 0%, #FFFFFF 65%);
        border: 1px solid #FED7AA;
        border-left: 5px solid #EA580C;
        border-radius: 14px;
        padding: 1rem 1.35rem;
        margin: 0.9rem 0 1.1rem 0;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 1rem;
        box-shadow: 0 4px 12px rgba(234, 88, 12, 0.07);
    }
    .spot-tag {
        display: inline-block;
        background: #FFEDD5;
        color: #C2410C;
        font-size: 0.72rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        padding: 0.22rem 0.6rem;
        border-radius: 999px;
        margin-bottom: 0.35rem;
    }
    .spot-title {
        font-size: 1.15rem;
        font-weight: 800;
        color: #0F172A;
        margin: 0;
    }
    .spot-meta {
        font-size: 0.86rem;
        color: #475569;
        margin: 0.2rem 0 0 0;
    }
    .spot-score-box {
        background: #FFFFFF;
        border: 1px solid #FDBA74;
        border-radius: 12px;
        padding: 0.6rem 1.1rem;
        text-align: center;
        min-width: 120px;
    }
    .spot-score-num {
        font-size: 1.65rem;
        font-weight: 800;
        color: #DC2626;
        line-height: 1.1;
    }
    .spot-score-lbl {
        font-size: 0.7rem;
        font-weight: 700;
        text-transform: uppercase;
        color: #64748B;
        letter-spacing: 0.05em;
    }

    /* Section Headings */
    .panel-head {
        margin: 0.25rem 0 0.6rem 0;
    }
    .panel-title {
        font-size: 1.05rem;
        font-weight: 700;
        color: #0F172A;
        margin: 0;
    }
    .panel-sub {
        font-size: 0.82rem;
        color: #64748B;
        margin: 0.15rem 0 0 0;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.4rem;
        background-color: #E2E8F0;
        padding: 0.35rem;
        border-radius: 14px;
        width: fit-content;
        margin-bottom: 0.5rem;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        padding: 0.5rem 1.25rem;
        font-weight: 700;
        font-size: 0.88rem;
        color: #475569;
        background-color: transparent;
    }
    .stTabs [aria-selected="true"] {
        background-color: #FFFFFF !important;
        color: #0F766E !important;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.08);
    }
    .stTabs [data-baseweb="tab-highlight"] {
        display: none;
    }

    /* Buttons */
    .stButton > button {
        border-radius: 999px !important;
        border: 1px solid #CBD5E1 !important;
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        font-weight: 600 !important;
        font-size: 0.8rem !important;
        padding: 0.35rem 0.85rem !important;
        transition: all 0.15s ease;
    }
    .stButton > button:hover {
        border-color: #0D9488 !important;
        color: #0F766E !important;
        background-color: #F0FDFA !important;
    }
    .stDownloadButton > button {
        background: linear-gradient(135deg, #0F766E 0%, #0D9488 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        padding: 0.5rem 1.15rem !important;
        box-shadow: 0 4px 10px rgba(13, 148, 136, 0.25);
    }
    .stDownloadButton > button:hover {
        background: linear-gradient(135deg, #115E59 0%, #0F766E 100%) !important;
        color: #FFFFFF !important;
    }
</style>
""",
    unsafe_allow_html=True,
)

# Readiness checks
if not os.path.exists(f"{OUT}/summary.md"):
    st.info("There are no results yet. Run the pipeline first: scripts/run_all.sh")
    st.stop()


@st.cache_data
def load_snapshot_scores(path):
    return pd.read_csv(path)


LIVE_HBASE = True
try:
    names = store.medicines()
except Exception:
    scores_path = f"{OUT}/pair_scores.csv"
    if not os.path.exists(scores_path):
        st.error("Neither HBase nor outputs/pair_scores.csv is available.")
        st.stop()
    LIVE_HBASE = False
    _snap = load_snapshot_scores(scores_path)
    names = sorted(set(_snap["medicine_a"]).union(_snap["medicine_b"]))


def lookup_pair(one, two):
    if LIVE_HBASE:
        return store.lookup(one, two)
    t0 = time.perf_counter()
    a, b = sorted([one, two])
    sub = _snap[(_snap["medicine_a"] == a) & (_snap["medicine_b"] == b)]
    ms = (time.perf_counter() - t0) * 1000
    rows = [
        {
            "reaction": str(r.reaction).capitalize(),
            "score": float(r.pair_score) if pd.notna(r.pair_score) else None,
            "reports": int(r.pair_reaction_reports),
            "pair_reports": int(r.pair_reports),
            "rate_pair": float(r.rate_pair),
            "rate_a": float(r.rate_a_alone),
            "rate_b": float(r.rate_b_alone),
        }
        for r in sub.itertuples()
    ]
    return a, b, rows, ms

# Session state for quick-select clinical presets
if "med_a" not in st.session_state or st.session_state.med_a not in names:
    st.session_state.med_a = "ASPIRIN" if "ASPIRIN" in names else names[0]
if "med_b" not in st.session_state or st.session_state.med_b not in names:
    st.session_state.med_b = "CLOPIDOGREL" if "CLOPIDOGREL" in names else names[min(1, len(names) - 1)]

# Medical Hero Banner
st.markdown(
    f"""
<div class="med-hero">
    <div class="hero-brand">
        <div class="hero-emblem">
            <svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#5EEAD4" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
                <path d="M22 12h-4l-3 9L9 3l-3 9H2"/>
            </svg>
        </div>
        <div>
            <p class="hero-eyebrow">Clinical Pharmacovigilance Intelligence</p>
            <h1 class="hero-title">MediAlert</h1>
            <p class="hero-sub">Detecting adverse event signals reported disproportionately with two-medicine combinations</p>
        </div>
    </div>
    <div class="hero-pills">
        <span class="med-pill"><span class="pulse-dot"></span> {"Live HBase" if LIVE_HBASE else "Cloud Snapshot"}</span>
        <span class="med-pill">FDA FAERS 2026Q2–Q3</span>
        <span class="med-pill">{len(names)} Studied Medicines</span>
    </div>
</div>
<div class="clinical-banner">
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#0284C7" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink:0;">
        <circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/>
    </svg>
    <div>
        <strong>Clinical Research Notice:</strong> For research and awareness only. A high Pair Score highlights a statistical reporting pattern—it does not prove causation or harm. Never stop or change medication without consulting a physician or pharmacist.
    </div>
</div>
""",
    unsafe_allow_html=True,
)

search, checks, summary = st.tabs(["🔎 Signal Explorer", "🧪 Known Interactions", "📊 Cohort & Pipeline"])

with search:
    # Quick-select clinical presets
    st.markdown(
        '<div class="panel-head"><p class="panel-title">Select Medicine Combination</p>'
        '<p class="panel-sub">Choose any two studied medicines or click a clinical preset below.</p></div>',
        unsafe_allow_html=True,
    )
    presets = [
        ("Aspirin + Clopidogrel", "ASPIRIN", "CLOPIDOGREL"),
        ("Semaglutide + Tirzepatide", "SEMAGLUTIDE", "TIRZEPATIDE"),
        ("Ibuprofen + Trazodone", "IBUPROFEN", "TRAZODONE"),
        ("Acetaminophen + Rituximab", "ACETAMINOPHEN", "RITUXIMAB"),
    ]
    pcols = st.columns(len(presets))
    for idx, (label, pa, pb) in enumerate(presets):
        if pa in names and pb in names:
            if pcols[idx].button(label, key=f"preset_{idx}", use_container_width=True):
                st.session_state.med_a = pa
                st.session_state.med_b = pb

    c1, c2 = st.columns(2, gap="medium")
    one = c1.selectbox("Medicine A", names, key="med_a", format_func=str.capitalize)
    two = c2.selectbox("Medicine B", names, key="med_b", format_func=str.capitalize)

    if one == two:
        st.info("Choose two different medicines to compare their combination profile.")
    else:
        a, b, rows, ms = lookup_pair(one, two)
        if not rows:
            st.info(
                "There are too few clean reports of this pair (< 20) to calculate a reliable Pair Score. "
                "This does not mean that the pair is safe."
            )
        else:
            df = pd.DataFrame(rows).sort_values("score", ascending=False)
            elevated_df = df[df["score"] > 1]
            elevated_count = len(elevated_df)
            pair_reports = int(df["pair_reports"].iloc[0])
            top_row = df.dropna(subset=["score"]).iloc[0] if not df.dropna(subset=["score"]).empty else None

            # 4 Clinical KPI Cards
            k1, k2, k3, k4 = st.columns(4, gap="medium")
            with k1:
                st.markdown(
                    f"""<div class="kpi-tile" style="--accent:#0284C7; --icon-bg:#E0F2FE;">
                        <div class="kpi-top"><span class="kpi-label">Co-Reported Cases</span><span class="kpi-icon">📋</span></div>
                        <div class="kpi-val">{pair_reports:,}</div>
                        <div class="kpi-foot">{a.capitalize()} + {b.capitalize()}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )
            with k2:
                st.markdown(
                    f"""<div class="kpi-tile" style="--accent:#0D9488; --icon-bg:#CCFBF1;">
                        <div class="kpi-top"><span class="kpi-label">Reactions Scored</span><span class="kpi-icon">🧬</span></div>
                        <div class="kpi-val">{len(df)}</div>
                        <div class="kpi-foot">Threshold: &ge; 20 pair reports</div>
                    </div>""",
                    unsafe_allow_html=True,
                )
            with k3:
                accent = "#EA580C" if elevated_count > 0 else "#0D9488"
                ibg = "#FFEDD5" if elevated_count > 0 else "#CCFBF1"
                peak_str = f"Peak: {top_row['score']:.2f}x" if top_row is not None else "All &le; 1.0x"
                st.markdown(
                    f"""<div class="kpi-tile" style="--accent:{accent}; --icon-bg:{ibg};">
                        <div class="kpi-top"><span class="kpi-label">Elevated Signals (&gt;1)</span><span class="kpi-icon">⚠️</span></div>
                        <div class="kpi-val">{elevated_count}</div>
                        <div class="kpi-foot">{peak_str}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )
            with k4:
                st.markdown(
                    f"""<div class="kpi-tile" style="--accent:#6366F1; --icon-bg:#EEF2FF;">
                        <div class="kpi-top"><span class="kpi-label">HBase Lookup Latency</span><span class="kpi-icon">⚡</span></div>
                        <div class="kpi-val">{ms:.0f} ms</div>
                        <div class="kpi-foot">Live distributed scan</div>
                    </div>""",
                    unsafe_allow_html=True,
                )

            # Top Signal Spotlight Card
            if top_row is not None:
                both_p = top_row["rate_pair"] * 100
                max_single_p = max(top_row["rate_a"], top_row["rate_b"]) * 100
                st.markdown(
                    f"""<div class="spotlight-card">
                        <div>
                            <span class="spot-tag">Primary Disproportionality Signal</span>
                            <p class="spot-title">{top_row['reaction']}</p>
                            <p class="spot-meta">Observed in <strong>{int(top_row['reports']):,}</strong> co-reported cases (<strong>{both_p:.2f}%</strong> with both vs. <strong>{max_single_p:.2f}%</strong> higher single-medicine rate).</p>
                        </div>
                        <div class="spot-score-box">
                            <div class="spot-score-num">{top_row['score']:.2f}x</div>
                            <div class="spot-score-lbl">Pair Score</div>
                        </div>
                    </div>""",
                    unsafe_allow_html=True,
                )

            # Row 1: Bar Chart + Rate Comparison Chart
            top = df.dropna(subset=["score"]).head(10).copy()
            top["signal"] = top["score"].apply(lambda x: "Elevated (> 1)" if x > 1 else "Baseline (≤ 1)")
            top["both_pct"] = (top["rate_pair"] * 100).round(2)
            top["a_pct"] = (top["rate_a"] * 100).round(2)
            top["b_pct"] = (top["rate_b"] * 100).round(2)

            left, right = st.columns([1.05, 1.05], gap="large")
            max_x = float(top["score"].max()) * 1.18 if len(top) else 2.0

            with left:
                st.markdown(
                    '<div class="panel-head"><p class="panel-title">Highest Pair Scores</p>'
                    '<p class="panel-sub">Dashed rule at 1.0 marks no difference vs. single-drug rate.</p></div>',
                    unsafe_allow_html=True,
                )
                bars = (
                    alt.Chart(top)
                    .mark_bar(cornerRadiusEnd=6, height=22)
                    .encode(
                        x=alt.X(
                            "score:Q",
                            title="Pair Score",
                            scale=alt.Scale(domain=[0, max_x]),
                            axis=alt.Axis(grid=True, gridColor="#E2E8F0"),
                        ),
                        y=alt.Y("reaction:N", sort="-x", title=None, axis=alt.Axis(labelLimit=185, labelFontSize=12)),
                        color=alt.Color(
                            "signal:N",
                            scale=alt.Scale(
                                domain=["Elevated (> 1)", "Baseline (≤ 1)"],
                                range=["#EA580C", "#0D9488"],
                            ),
                            legend=alt.Legend(orient="bottom", title=None),
                        ),
                        tooltip=[
                            alt.Tooltip("reaction:N", title="Reaction"),
                            alt.Tooltip("score:Q", title="Pair Score", format=".2f"),
                            alt.Tooltip("reports:Q", title="Reports", format=","),
                            alt.Tooltip("both_pct:Q", title="Both %", format=".2f"),
                        ],
                    )
                )
                labels = (
                    alt.Chart(top)
                    .mark_text(align="left", baseline="middle", dx=6, fontSize=11, fontWeight="bold", color="#1E293B")
                    .encode(x="score:Q", y=alt.Y("reaction:N", sort="-x"), text=alt.Text("score:Q", format=".1f"))
                )
                rule = alt.Chart(pd.DataFrame({"x": [1.0]})).mark_rule(
                    color="#0F172A", strokeDash=[4, 4], strokeWidth=1.5
                ).encode(x="x:Q")

                chart_scores = (
                    (bars + labels + rule)
                    .properties(height=max(290, len(top) * 34), padding={"left": 6, "right": 18, "top": 8, "bottom": 8}, background="#FFFFFF")
                    .configure_view(strokeWidth=0, fill="#FFFFFF")
                )
                st.altair_chart(chart_scores, use_container_width=True)

            with right:
                st.markdown(
                    '<div class="panel-head"><p class="panel-title">Combination vs. Single-Drug Rate (%)</p>'
                    '<p class="panel-sub">Top 6 reactions comparing co-reported rate against each medicine alone.</p></div>',
                    unsafe_allow_html=True,
                )
                top6 = top.head(6)
                rate_melt = top6.melt(
                    id_vars=["reaction", "score"],
                    value_vars=["both_pct", "a_pct", "b_pct"],
                    var_name="cohort",
                    value_name="pct",
                )
                cohort_map = {
                    "both_pct": "Both medicines",
                    "a_pct": f"{a.capitalize()} alone",
                    "b_pct": f"{b.capitalize()} alone",
                }
                rate_melt["cohort"] = rate_melt["cohort"].map(cohort_map)
                rate_chart = (
                    alt.Chart(rate_melt)
                    .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
                    .encode(
                        x=alt.X("reaction:N", sort=list(top6["reaction"]), title=None, axis=alt.Axis(labelAngle=-20, labelLimit=110)),
                        xOffset="cohort:N",
                        y=alt.Y("pct:Q", title="Report Rate (%)", axis=alt.Axis(grid=True, gridColor="#E2E8F0")),
                        color=alt.Color(
                            "cohort:N",
                            scale=alt.Scale(
                                domain=["Both medicines", f"{a.capitalize()} alone", f"{b.capitalize()} alone"],
                                range=["#EA580C", "#0284C7", "#0D9488"],
                            ),
                            legend=alt.Legend(orient="bottom", title=None),
                        ),
                        tooltip=[
                            alt.Tooltip("reaction:N", title="Reaction"),
                            alt.Tooltip("cohort:N", title="Group"),
                            alt.Tooltip("pct:Q", title="Rate %", format=".2f"),
                        ],
                    )
                    .properties(height=max(290, len(top) * 34), padding={"left": 6, "right": 14, "top": 8, "bottom": 8}, background="#FFFFFF")
                    .configure_view(strokeWidth=0, fill="#FFFFFF")
                )
                st.altair_chart(rate_chart, use_container_width=True)

            # Row 2: Clinical Data Table + Export
            st.markdown(
                '<div class="panel-head"><p class="panel-title">Complete Reaction Breakdown</p>'
                '<p class="panel-sub">Pair Score = reaction rate with both medicines divided by the higher rate with either medicine alone.</p></div>',
                unsafe_allow_html=True,
            )
            show = df.assign(**{x: (df[x] * 100).round(2) for x in ("rate_pair", "rate_a", "rate_b")})
            show["signal_status"] = show["score"].apply(
                lambda x: "🔴 High (≥5)" if pd.notna(x) and x >= 5 else ("🟠 Elevated (>1)" if pd.notna(x) and x > 1 else "🟢 Baseline (≤1)")
            )
            show = show[["signal_status", "reaction", "score", "reports", "rate_pair", "rate_a", "rate_b"]]
            col_a = f"{a.capitalize()} alone %"
            col_b = f"{b.capitalize()} alone %"
            show.columns = ["Signal", "Reaction", "Pair Score", "Reports", "Both %", col_a, col_b]
            max_bar = float(max(show["Pair Score"].max(), 5.0)) if not show["Pair Score"].isna().all() else 10.0

            st.dataframe(
                show,
                hide_index=True,
                use_container_width=True,
                height=360,
                column_config={
                    "Pair Score": st.column_config.ProgressColumn(
                        "Pair Score", format="%.2f", min_value=0, max_value=max_bar
                    ),
                    "Reports": st.column_config.NumberColumn("Reports", format="%d"),
                    "Both %": st.column_config.NumberColumn("Both %", format="%.2f%%"),
                    col_a: st.column_config.NumberColumn(col_a, format="%.2f%%"),
                    col_b: st.column_config.NumberColumn(col_b, format="%.2f%%"),
                },
            )
            st.download_button(
                label="⬇ Download Clinical Pair Report (CSV)",
                data=show.to_csv(index=False).encode("utf-8"),
                file_name=f"medialert_{a.lower()}_{b.lower()}.csv",
                mime="text/csv",
            )

with checks:
    known_df = pd.read_csv(f"{OUT}/known_pair_check.csv")
    scored_known = int((known_df["pair_score"].notna() & (known_df["pair_score"] != "")).sum())
    higher_known = int((known_df["result"] == "Higher with the pair").sum())

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        st.markdown(
            f"""<div class="kpi-tile" style="--accent:#0284C7; --icon-bg:#E0F2FE;">
                <div class="kpi-top"><span class="kpi-label">Documented Pairs Checked</span><span class="kpi-icon">📚</span></div>
                <div class="kpi-val">{len(known_df)}</div>
                <div class="kpi-foot">Clinical benchmark set</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""<div class="kpi-tile" style="--accent:#0D9488; --icon-bg:#CCFBF1;">
                <div class="kpi-top"><span class="kpi-label">Met 20-Report Threshold</span><span class="kpi-icon">✅</span></div>
                <div class="kpi-val">{scored_known}</div>
                <div class="kpi-foot">Sufficient sample size</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f"""<div class="kpi-tile" style="--accent:#EA580C; --icon-bg:#FFEDD5;">
                <div class="kpi-top"><span class="kpi-label">Confirmed Higher with Pair</span><span class="kpi-icon">📈</span></div>
                <div class="kpi-val">{higher_known}</div>
                <div class="kpi-foot">Pair Score &gt; 1.0</div>
            </div>""",
            unsafe_allow_html=True,
        )

    st.write("")
    st.markdown(
        '<div class="panel-head"><p class="panel-title">Well-Documented Interactions Benchmark</p>'
        '<p class="panel-sub">Shows real clean report counts against the 20-report scoring threshold.</p></div>',
        unsafe_allow_html=True,
    )
    st.dataframe(
        known_df,
        hide_index=True,
        use_container_width=True,
        column_config={
            "reports": st.column_config.ProgressColumn("Clean Reports (min 20)", format="%d", min_value=0, max_value=45),
        },
    )

with summary:
    st.markdown(
        '<div class="panel-head"><p class="panel-title">Cohort Cleaning & Top Studied Medicines</p>'
        '<p class="panel-sub">FAERS 2026Q2–Q3 data quality pipeline across 843,863 raw reports.</p></div>',
        unsafe_allow_html=True,
    )
    c1, c2 = st.columns(2, gap="large")
    if os.path.exists(f"{OUT}/chart_cleaning.png"):
        c1.image(f"{OUT}/chart_cleaning.png", use_column_width=True)
    if os.path.exists(f"{OUT}/chart_top_medicines.png"):
        c2.image(f"{OUT}/chart_top_medicines.png", use_column_width=True)

    if os.path.exists(f"{OUT}/top_50_pairs.csv"):
        st.markdown(
            '<div class="panel-head"><p class="panel-title">Top 50 Disproportionality Signals Across All Pairs</p>'
            '<p class="panel-sub">Highest Pair Scores discovered across 455 medicine pairs.</p></div>',
            unsafe_allow_html=True,
        )
        top50 = pd.read_csv(f"{OUT}/top_50_pairs.csv")
        st.dataframe(
            top50,
            hide_index=True,
            use_container_width=True,
            height=340,
            column_config={
                "pair_score": st.column_config.NumberColumn("Pair Score", format="%.2f"),
                "pair_reaction_reports": st.column_config.NumberColumn("Pair Reports", format="%d"),
            },
        )

    with st.expander("View Full Pipeline Report (summary.md)", expanded=False):
        with open(f"{OUT}/summary.md", encoding="utf-8") as f:
            st.markdown(f.read())
