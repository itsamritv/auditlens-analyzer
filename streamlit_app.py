import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="AuditLens | Schedule III & SA 520 Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- SIDEBAR: THEME & FINANCIAL INPUTS ---
with st.sidebar:
    ui_mode = st.radio(
        "Appearance Mode",
        ["Auto (Follow Browser)", "Executive Light", "Midnight Dark"],
        horizontal=False,
    )
    st.divider()
    st.markdown("### Financial Statement Inputs")
    st.caption("All figures in **₹ Lakhs**. Modify values below to test live audit flags.")

    client_name = st.text_input("Entity / Client Name", value="Apex Precision Components Pvt. Ltd.")
    fy_label = st.selectbox("Financial Year", ["FY 2025-26 vs FY 2024-25", "FY 2024-25 vs FY 2023-24"])

    with st.expander("Statement of Profit & Loss", expanded=True):
        rev_cy = st.number_input("Revenue from Operations (CY)", value=1250.0, min_value=0.0, step=10.0)
        rev_py = st.number_input("Revenue from Operations (PY)", value=1000.0, min_value=0.0, step=10.0)
        cogs_cy = st.number_input("COGS / Material Consumed (CY)", value=780.0, min_value=0.0, step=10.0)
        cogs_py = st.number_input("COGS / Material Consumed (PY)", value=600.0, min_value=0.0, step=10.0)
        ebit_cy = st.number_input("EBIT / Operating Profit (CY)", value=210.0, step=5.0)
        ebit_py = st.number_input("EBIT / Operating Profit (PY)", value=185.0, step=5.0)
        int_cy = st.number_input("Finance Costs / Interest (CY)", value=65.0, min_value=0.0, step=5.0)
        int_py = st.number_input("Finance Costs / Interest (PY)", value=45.0, min_value=0.0, step=5.0)
        pat_cy = st.number_input("Net Profit After Tax - PAT (CY)", value=115.0, step=5.0)
        pat_py = st.number_input("Net Profit After Tax - PAT (PY)", value=105.0, step=5.0)
        cfo_cy = st.number_input("Operating Cash Flow - CFO (CY)", value=28.0, step=5.0)

    with st.expander("Balance Sheet — Assets", expanded=False):
        ca_cy = st.number_input("Current Assets (CY)", value=680.0, min_value=0.0, step=10.0)
        ca_py = st.number_input("Current Assets (PY)", value=490.0, min_value=0.0, step=10.0)
        inv_cy = st.number_input("Inventory (CY)", value=240.0, min_value=0.0, step=10.0)
        inv_py = st.number_input("Inventory (PY)", value=170.0, min_value=0.0, step=10.0)
        ar_cy = st.number_input("Trade Receivables (CY)", value=340.0, min_value=0.0, step=10.0)
        ar_py = st.number_input("Trade Receivables (PY)", value=190.0, min_value=0.0, step=10.0)
        cash_cy = st.number_input("Cash & Bank Balances (CY)", value=45.0, min_value=0.0, step=5.0)

    with st.expander("Balance Sheet — Equity & Liabilities", expanded=False):
        eq_cy = st.number_input("Shareholder's Equity (CY)", value=450.0, step=10.0)
        eq_py = st.number_input("Shareholder's Equity (PY)", value=380.0, step=10.0)
        debt_cy = st.number_input("Total Borrowings / Debt (CY)", value=520.0, min_value=0.0, step=10.0)
        debt_py = st.number_input("Total Borrowings / Debt (PY)", value=310.0, min_value=0.0, step=10.0)
        cl_cy = st.number_input("Current Liabilities (CY)", value=460.0, min_value=0.0, step=10.0)
        cl_py = st.number_input("Current Liabilities (PY)", value=290.0, min_value=0.0, step=10.0)
        ap_cy = st.number_input("Trade Payables (CY)", value=230.0, min_value=0.0, step=10.0)
        ap_py = st.number_input("Trade Payables (PY)", value=160.0, min_value=0.0, step=10.0)

# --- THEME VARIABLES ---
if ui_mode == "Executive Light":
    app_bg, card_bg, border_col, text_main, text_muted, plot_bg = (
        "#F8FAFC", "#FFFFFF", "#E2E8F0", "#0F172A", "#475569", "white"
    )
    high_bg, med_bg, info_bg = "#FEF2F2", "#FFFBEB", "#EFF6FF"
    plotly_template = "plotly_white"
elif ui_mode == "Midnight Dark":
    app_bg, card_bg, border_col, text_main, text_muted, plot_bg = (
        "#0B1120", "#1E293B", "#334155", "#F8FAFC", "#CBD5E1", "#1E293B"
    )
    high_bg, med_bg, info_bg = "rgba(220, 38, 38, 0.16)", "rgba(217, 119, 6, 0.16)", "rgba(37, 99, 235, 0.16)"
    plotly_template = "plotly_dark"
else:
    # Adaptive to Streamlit's active theme
    app_bg, card_bg, border_col, text_main, text_muted, plot_bg = (
        "var(--background-color)",
        "var(--secondary-background-color)",
        "rgba(128, 128, 128, 0.25)",
        "var(--text-color)",
        "var(--text-color)",
        "rgba(0,0,0,0)",
    )
    high_bg, med_bg, info_bg = "rgba(220, 38, 38, 0.12)", "rgba(217, 119, 6, 0.12)", "rgba(37, 99, 235, 0.12)"
    plotly_template = "plotly"

# --- CUSTOM STYLING (CSS) ---
st.markdown(f"""
<style>
    .stApp {{
        background-color: {app_bg};
        color: {text_main};
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}
    .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp label, .stApp span {{
        color: {text_main};
    }}
    [data-testid="stSidebar"] {{
        background-color: {card_bg};
        border-right: 1px solid {border_col};
    }}
    [data-testid="stHeader"] {{
        background-color: transparent;
    }}
    .hero-banner {{
        background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 100%);
        padding: 1.75rem 2rem;
        border-radius: 14px;
        color: #FFFFFF !important;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.2);
    }}
    .hero-title {{
        font-size: 1.75rem;
        font-weight: 700;
        margin: 0;
        color: #FFFFFF !important;
    }}
    .hero-subtitle {{
        font-size: 0.95rem;
        color: #CBD5E1 !important;
        margin-top: 0.35rem;
    }}
    .badge-pill {{
        display: inline-block;
        background: rgba(255, 255, 255, 0.14);
        border: 1px solid rgba(255, 255, 255, 0.25);
        padding: 0.2rem 0.7rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 500;
        margin-right: 0.4rem;
        margin-top: 0.75rem;
        color: #F8FAFC !important;
    }}
    .kpi-card {{
        background: {card_bg};
        padding: 1.2rem 1.3rem;
        border-radius: 12px;
        border: 1px solid {border_col};
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.06);
    }}
    .kpi-label {{
        font-size: 0.8rem;
        font-weight: 600;
        color: {text_muted};
        opacity: 0.8;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }}
    .kpi-value {{
        font-size: 1.65rem;
        font-weight: 700;
        color: {text_main};
        margin: 0.25rem 0;
    }}
    .kpi-delta-pos {{ font-size: 0.82rem; font-weight: 600; color: #10B981 !important; }}
    .kpi-delta-neg {{ font-size: 0.82rem; font-weight: 600; color: #EF4444 !important; }}
    .risk-card-high {{
        background: {high_bg};
        border-left: 5px solid #DC2626;
        border: 1px solid rgba(220, 38, 38, 0.35);
        border-left-width: 5px;
        padding: 1rem 1.25rem;
        border-radius: 10px;
        margin-bottom: 0.85rem;
    }}
    .risk-card-med {{
        background: {med_bg};
        border-left: 5px solid #D97706;
        border: 1px solid rgba(217, 119, 6, 0.35);
        border-left-width: 5px;
        padding: 1rem 1.25rem;
        border-radius: 10px;
        margin-bottom: 0.85rem;
    }}
    .risk-card-info {{
        background: {info_bg};
        border-left: 5px solid #2563EB;
        border: 1px solid rgba(37, 99, 235, 0.35);
        border-left-width: 5px;
        padding: 1rem 1.25rem;
        border-radius: 10px;
        margin-bottom: 0.85rem;
    }}
    .risk-title {{
        font-weight: 700;
        font-size: 0.95rem;
        color: {text_main};
        margin-bottom: 0.3rem;
    }}
    .risk-body {{
        font-size: 0.88rem;
        color: {text_main};
        opacity: 0.92;
        line-height: 1.45;
    }}
</style>
""", unsafe_allow_html=True)

# --- HERO HEADER ---
st.markdown("""
<div class="hero-banner">
    <div class="hero-title">AuditLens — Financial Ratio & Audit Red-Flag Analyzer</div>
    <div class="hero-subtitle">Automated Analytical Procedures, Schedule III Variance Engine & Working Capital Risk Diagnostics</div>
    <div>
        <span class="badge-pill">Companies Act Schedule III</span>
        <span class="badge-pill">SA 520 Analytical Procedures</span>
        <span class="badge-pill">SA 315 Risk Assessment</span>
        <span class="badge-pill">CARO 2020 Checks</span>
    </div>
</div>
""", unsafe_allow_html=True)

# --- CALCULATIONS ---
def safe_div(n, d):
    return round(n / d, 2) if d not in (0, None) else 0.0

avg_eq = (eq_cy + eq_py) / 2
avg_inv = (inv_cy + inv_py) / 2
avg_ar = (ar_cy + ar_py) / 2
avg_ap = (ap_cy + ap_py) / 2
wc_cy = ca_cy - cl_cy
wc_py = ca_py - cl_py
cap_emp_cy = eq_cy + debt_cy
cap_emp_py = eq_py + debt_py

ratios_data = [
    ("Current Ratio", "times", safe_div(ca_cy, cl_cy), safe_div(ca_py, cl_py), "Current Assets / Current Liabilities"),
    ("Debt-Equity Ratio", "times", safe_div(debt_cy, eq_cy), safe_div(debt_py, eq_py), "Total Debt / Shareholder's Equity"),
    ("Debt Service Coverage", "times", safe_div(ebit_cy, int_cy), safe_div(ebit_py, int_py), "EBIT / Finance Costs"),
    ("Return on Equity (ROE)", "%", safe_div(pat_cy * 100, avg_eq), safe_div(pat_py * 100, eq_py), "PAT / Average Equity"),
    ("Inventory Turnover", "times", safe_div(cogs_cy, avg_inv), safe_div(cogs_py, inv_py), "COGS / Average Inventory"),
    ("Trade Receivables Turnover", "times", safe_div(rev_cy, avg_ar), safe_div(rev_py, ar_py), "Revenue / Average Receivables"),
    ("Trade Payables Turnover", "times", safe_div(cogs_cy, avg_ap), safe_div(cogs_py, ap_py), "Purchases / Average Payables"),
    ("Net Capital Turnover", "times", safe_div(rev_cy, wc_cy), safe_div(rev_py, wc_py), "Revenue / Working Capital"),
    ("Net Profit Ratio", "%", safe_div(pat_cy * 100, rev_cy), safe_div(pat_py * 100, rev_py), "PAT / Revenue from Operations"),
    ("Return on Capital Employed", "%", safe_div(ebit_cy * 100, cap_emp_cy), safe_div(ebit_py * 100, cap_emp_py), "EBIT / Capital Employed"),
    ("Cash Coverage Ratio", "times", safe_div(cash_cy, cl_cy), 0.0, "Cash & Bank / Current Liabilities"),
]

df = pd.DataFrame(ratios_data, columns=["Ratio Name", "Unit", "Current Year", "Previous Year", "Formula Basis"])
df["YoY Variance (%)"] = df.apply(
    lambda r: round(((r["Current Year"] - r["Previous Year"]) / abs(r["Previous Year"])) * 100, 1)
    if r["Previous Year"] != 0 else 0.0,
    axis=1,
)
df["Schedule III Status"] = df["YoY Variance (%)"].apply(
    lambda v: "⚠️ Mandatory Disclosure (>25%)" if abs(v) > 25 else "✅ Within Threshold"
)

# --- TOP KPI SUMMARY CARDS ---
st.markdown(f"**Entity Under Review:** `{client_name}` &nbsp;|&nbsp; **Period:** `{fy_label}`")
k1, k2, k3, k4 = st.columns(4)

cr_val, cr_var = df.loc[0, "Current Year"], df.loc[0, "YoY Variance (%)"]
de_val, de_var = df.loc[1, "Current Year"], df.loc[1, "YoY Variance (%)"]
npm_val, npm_var = df.loc[8, "Current Year"], df.loc[8, "YoY Variance (%)"]
cfo_pat = safe_div(cfo_cy, pat_cy)

with k1:
    cls = "kpi-delta-pos" if cr_val >= 1.33 else "kpi-delta-neg"
    st.markdown(f"""<div class="kpi-card">
        <div class="kpi-label">Current Ratio</div>
        <div class="kpi-value">{cr_val}x</div>
        <div class="{cls}">{cr_var:+.1f}% YoY (Benchmark: 1.33x)</div>
    </div>""", unsafe_allow_html=True)

with k2:
    cls = "kpi-delta-pos" if de_val <= 1.5 else "kpi-delta-neg"
    st.markdown(f"""<div class="kpi-card">
        <div class="kpi-label">Debt-Equity Ratio</div>
        <div class="kpi-value">{de_val}x</div>
        <div class="{cls}">{de_var:+.1f}% YoY (Comfort: ≤ 1.50x)</div>
    </div>""", unsafe_allow_html=True)

with k3:
    cls = "kpi-delta-pos" if npm_var >= 0 else "kpi-delta-neg"
    st.markdown(f"""<div class="kpi-card">
        <div class="kpi-label">Net Profit Margin</div>
        <div class="kpi-value">{npm_val}%</div>
        <div class="{cls}">{npm_var:+.1f}% YoY Margin Shift</div>
    </div>""", unsafe_allow_html=True)

with k4:
    cls = "kpi-delta-pos" if cfo_pat >= 0.8 else "kpi-delta-neg"
    st.markdown(f"""<div class="kpi-card">
        <div class="kpi-label">Cash Conversion (CFO / PAT)</div>
        <div class="kpi-value">{cfo_pat}x</div>
        <div class="{cls}">₹{cfo_cy}L Cash vs ₹{pat_cy}L Profit</div>
    </div>""", unsafe_allow_html=True)

st.write("")

# --- NAVIGATION TABS ---
tab1, tab2, tab3 = st.tabs([
    "🚨 Audit Red-Flag Engine",
    "📈 Visual Analytics & Trends",
    "📋 Schedule III Workpaper Table"
])

# === TAB 1: AUDIT RED FLAGS ===
with tab1:
    st.subheader("SA 315 & SA 520 Automated Risk Observations")
    red_flags = []

    rev_growth = ((rev_cy - rev_py) / rev_py * 100) if rev_py else 0
    ar_growth = ((ar_cy - ar_py) / ar_py * 100) if ar_py else 0

    if ar_growth > (rev_growth + 15):
        red_flags.append((
            "high",
            "HIGH RISK — Revenue Cut-Off & Receivables Ballooning (SA 240 / SA 500)",
            f"Trade Receivables surged by <b>{ar_growth:.1f}%</b> while Revenue grew by only <b>{rev_growth:.1f}%</b>. "
            "Audit Action: Perform year-end cut-off testing on March invoices, inspect post-year-end bank realizations, "
            "and verify Expected Credit Loss (ECL) provisioning on debtors overdue >180 days."
        ))

    if pat_cy > 0 and cfo_cy < (0.5 * pat_cy):
        red_flags.append((
            "high",
            "HIGH RISK — Earnings Quality & Cash Divergence (SA 520)",
            f"Reported Net Profit is <b>₹{pat_cy}L</b>, whereas Operating Cash Flow is only <b>₹{cfo_cy}L</b> "
            f"(<b>{safe_div(cfo_cy*100, pat_cy)}%</b> cash conversion). Audit Action: Check for aggressive capitalization "
            "of revenue expenses, fictitious inventory build-up, or unrecorded liabilities."
        ))

    if de_val > 1.5 or safe_div(ebit_cy, int_cy) < 2.0:
        red_flags.append((
            "med",
            "MEDIUM-HIGH RISK — Solvency & CARO 2020 Borrowing Checks",
            f"Debt-Equity is elevated at <b>{de_val}x</b> and Interest Coverage stands at <b>{safe_div(ebit_cy, int_cy)}x</b>. "
            "Audit Action: Verify compliance with bank debt covenants, check whether short-term funds were diverted for "
            "long-term assets (CARO Clause ix), and test borrowing cost capitalization under AS 16 / Ind AS 23."
        ))

    if cr_val < 1.33:
        red_flags.append((
            "med",
            "MEDIUM RISK — Working Capital & Liquidity Strain (SA 570)",
            f"Current Ratio is <b>{cr_val}x</b>, trailing the standard 1.33x working capital benchmark. "
            "Audit Action: Review Drawing Power (DP) statements submitted to banks, statutory dues aging (PF/ESI/GST/TDS), "
            "and short-term loan renewal status."
        ))

    mand_count = (df["YoY Variance (%)"].abs() > 25).sum()
    if mand_count > 0:
        red_flags.append((
            "info",
            f"STATUTORY DISCLOSURE — {mand_count} Ratios Exceed 25% YoY Variance (Schedule III)",
            f"Under Companies Act Schedule III, <b>{mand_count} analytical ratios</b> changed by more than 25% compared to the "
            "previous year. Ensure management includes clear, quantified reasons in the Notes to Financial Statements."
        ))

    if red_flags:
        for level, title, detail in red_flags:
            css_class = f"risk-card-{level}"
            st.markdown(f"""
            <div class="{css_class}">
                <div class="risk-title">{title}</div>
                <div class="risk-body">{detail}</div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.success("✅ No major analytical red flags triggered based on current financial thresholds.")

# === TAB 2: VISUAL CHARTS ===
with tab2:
    c_left, c_right = st.columns(2)

    with c_left:
        st.markdown("#### YoY Turnover & Solvency Comparison")
        chart_df = df[df["Unit"] == "times"].head(6)
        fig1 = go.Figure()
        fig1.add_trace(go.Bar(
            name="Previous Year",
            x=chart_df["Ratio Name"],
            y=chart_df["Previous Year"],
            marker_color="#94A3B8"
        ))
        fig1.add_trace(go.Bar(
            name="Current Year",
            x=chart_df["Ratio Name"],
            y=chart_df["Current Year"],
            marker_color="#2563EB"
        ))
        fig1.update_layout(
            template=plotly_template,
            barmode="group",
            height=380,
            margin=dict(l=10, r=10, t=20, b=10),
            paper_bgcolor=plot_bg,
            plot_bgcolor=plot_bg,
            legend=dict(orientation="h", y=1.12),
            yaxis=dict(title="Multiple (x)")
        )
        st.plotly_chart(fig1, use_container_width=True)

    with c_right:
        st.markdown("#### Earnings vs. Cash Flow & Working Capital (₹ Lakhs)")
        metrics_labels = ["Revenue", "EBITDA/EBIT", "Net Profit (PAT)", "Operating Cash Flow", "Trade Receivables"]
        cy_vals = [rev_cy, ebit_cy, pat_cy, cfo_cy, ar_cy]
        colors = [
            "#1E3A8A",
            "#2563EB",
            "#10B981",
            "#D97706" if cfo_cy < pat_cy * 0.5 else "#10B981",
            "#DC2626" if ar_growth > rev_growth + 15 else "#64748B",
        ]

        fig2 = go.Figure(go.Bar(
            x=metrics_labels,
            y=cy_vals,
            marker_color=colors,
            text=[f"₹{v:,.0f}L" for v in cy_vals],
            textposition="outside"
        ))
        fig2.update_layout(
            template=plotly_template,
            height=380,
            margin=dict(l=10, r=10, t=20, b=10),
            paper_bgcolor=plot_bg,
            plot_bgcolor=plot_bg,
            yaxis=dict(title="₹ in Lakhs")
        )
        st.plotly_chart(fig2, use_container_width=True)

# === TAB 3: WORKPAPER TABLE & EXPORT ===
with tab3:
    st.subheader("Schedule III Statutory Ratio Schedule")
    st.dataframe(df, use_container_width=True, hide_index=True)

    col_dl1, col_dl2 = st.columns([1, 3])
    with col_dl1:
        csv_export = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Export Audit Workpaper (CSV)",
            data=csv_export,
            file_name=f"{client_name.replace(' ', '_')}_Schedule_III_Workpaper.csv",
            mime="text/csv",
            use_container_width=True
        )
