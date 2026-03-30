import os
import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go

# ─────────────────────────────────────────────
# FORCE LIGHT THEME — no config.toml needed
# Writes .streamlit/config.toml next to this
# script at runtime, then triggers a rerun so
# the theme is picked up immediately.
# ─────────────────────────────────────────────
_script_dir   = os.path.dirname(os.path.abspath(__file__))
_config_dir   = os.path.join(_script_dir, ".streamlit")
_config_file  = os.path.join(_config_dir, "config.toml")
_config_text  = "[theme]\nbase=\"light\"\nprimaryColor=\"#1D4ED8\"\nbackgroundColor=\"#F7F5F2\"\nsecondaryBackgroundColor=\"#FFFFFF\"\ntextColor=\"#1A1A1A\"\n"

if not os.path.exists(_config_file):
    os.makedirs(_config_dir, exist_ok=True)
    with open(_config_file, "w") as _f:
        _f.write(_config_text)
    st.rerun()   # pick up the new theme

# ── Must be first Streamlit call ─────────────
st.set_page_config(
    page_title="ChurnLens · Banking",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# STYLES
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=DM+Sans:wght@300;400;500;600&display=swap');

/* ── Force light backgrounds everywhere ─── */
html, body,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMain"] > div,
.main, .main > div, .block-container {
    background-color: #F7F5F2 !important;
    color: #1A1A1A !important;
}
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div {
    background-color: #FFFFFF !important;
    border-right: 1px solid #E8E4DE !important;
}
[data-testid="stTabs"],
[data-testid="stTabsContent"],
.stTabs [data-baseweb="tab-panel"] {
    background-color: #F7F5F2 !important;
}

/* ── Typography ──────────────────────────── */
html, body, * { font-family: 'DM Sans', sans-serif !important; }

/* ── Widget labels → blue ────────────────── */
label, label p,
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] span {
    color: #1D4ED8 !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
}

/* ── Tabs ────────────────────────────────── */
button[data-baseweb="tab"] {
    color: #6B7280 !important;
    font-weight: 500 !important;
    background: transparent !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: #1D4ED8 !important;
    border-bottom-color: #1D4ED8 !important;
}

/* ── Inputs ──────────────────────────────── */
[data-testid="stNumberInput"] input {
    color: #1A1A1A !important;
    background: #FFFFFF !important;
    border-color: #E8E4DE !important;
}
[data-testid="stSelectbox"] div[data-baseweb="select"] {
    background: #FFFFFF !important;
}

/* ── Divider ─────────────────────────────── */
hr { border-color: #E8E4DE !important; opacity: 1 !important; }

/* ── Risk pill ───────────────────────────── */
.risk-pill {
    display: inline-block;
    padding: 0.25rem 0.85rem;
    border-radius: 100px;
    font-size: 0.75rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}
.risk-low    { background: #ECFDF5 !important; color: #065F46 !important; }
.risk-medium { background: #FFFBEB !important; color: #92400E !important; }
.risk-high   { background: #FEF2F2 !important; color: #991B1B !important; }

/* ── Metric tiles ────────────────────────── */
.metric-row  { display: flex; gap: 1rem; margin-bottom: 1.5rem; }
.metric-tile {
    flex: 1;
    background: #FFFFFF !important;
    border: 1px solid #E8E4DE;
    border-radius: 12px;
    padding: 1.25rem 1.5rem;
    position: relative;
    overflow: hidden;
}
.metric-tile::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
}
.tile-red::before    { background: #DC2626; }
.tile-green::before  { background: #059669; }
.tile-blue::before   { background: #1D4ED8; }
.tile-amber::before  { background: #D97706; }
.metric-label {
    font-size: 0.68rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: #6B6B6B !important;
    margin-bottom: 0.4rem;
}
.metric-value {
    font-family: 'DM Serif Display', serif !important;
    font-size: 2rem !important;
    color: #1A1A1A !important;
    line-height: 1;
}
.metric-sub { font-size: 0.74rem !important; color: #9B9B9B !important; margin-top: 0.3rem; }

/* ── Cards ───────────────────────────────── */
.card {
    background: #FFFFFF !important;
    border: 1px solid #E8E4DE;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    color: #1A1A1A !important;
}

/* ── Section headings ────────────────────── */
.section-title {
    font-family: 'DM Serif Display', serif !important;
    font-size: 1.2rem !important;
    color: #1A1A1A !important;
    margin-bottom: 0.25rem;
    font-weight: 400 !important;
}
.section-sub {
    font-size: 0.8rem !important;
    color: #9B9B9B !important;
    margin-bottom: 1.25rem;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def delta_badge(d: float) -> str:
    if d > 0.01:
        return f"<span style='color:#059669;font-weight:600;'>▼ {d:.1%} reduction</span>"
    if d < -0.01:
        return f"<span style='color:#DC2626;font-weight:600;'>▲ {abs(d):.1%} increase</span>"
    return "<span style='color:#6B7280;'>≈ No change</span>"


# ─────────────────────────────────────────────
# MODEL STUB — REPLACE WITH YOUR OWN
# ─────────────────────────────────────────────
def predict_churn(features: dict) -> float:
    """
    ── PLUG YOUR MODEL IN HERE ──────────────────────────────────────────
    `features` keys:
        age, tenure_months, credit_score, balance,
        num_products, monthly_txn, has_credit_card, is_active_member
    Return a float in [0.0, 1.0] (churn probability).

    Example (scikit-learn):
        import joblib
        model = joblib.load("your_model.pkl")
        return float(model.predict_proba(pd.DataFrame([features]))[0][1])
    ─────────────────────────────────────────────────────────────────────
    """
    score = 0.0
    score += (features["age"] < 30) * 0.10
    score += (features["tenure_months"] < 12) * 0.20
    score += (features["balance"] < 5_000) * 0.10
    score += (features["num_products"] == 1) * 0.15
    score += (not features["has_credit_card"]) * 0.05
    score += (not features["is_active_member"]) * 0.20
    score += (features["credit_score"] < 550) * 0.12
    score += (features["monthly_txn"] < 3) * 0.08
    return float(min(max(score, 0.0), 1.0))


# ─────────────────────────────────────────────
# FEATURE IMPORTANCE — REPLACE WITH YOUR MODEL'S
# ─────────────────────────────────────────────
FEATURE_IMPORTANCE = {
    "Is Active Member":  0.22,
    "Tenure (months)":   0.18,
    "Num Products":      0.15,
    "Credit Score":      0.12,
    "Balance":           0.11,
    "Age":               0.10,
    "Monthly Txn Count": 0.08,
    "Has Credit Card":   0.04,
}

# Shared Plotly layout base
PLOT_LAYOUT = dict(
    plot_bgcolor="#FFFFFF",
    paper_bgcolor="#FFFFFF",
    font=dict(family="DM Sans", color="#1A1A1A"),
)


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        "<h3 style='font-family:DM Serif Display,serif;color:#1A1A1A;"
        "margin-bottom:0;'>◈ ChurnLens</h3>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='font-size:0.78rem;color:#9B9B9B;margin-top:0.1rem;"
        "margin-bottom:1.2rem;'>Banking · Churn Intelligence</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    st.markdown(
        "<p style='font-size:0.85rem;font-weight:600;color:#1A1A1A;"
        "margin-bottom:0.5rem;'>Customer Profile</p>",
        unsafe_allow_html=True,
    )
    age           = st.slider("Age", 18, 80, 42)
    tenure_months = st.slider("Tenure (months)", 0, 120, 36)
    credit_score  = st.slider("Credit Score", 300, 900, 680)
    balance       = st.number_input(
        "Account Balance (₹)",
        min_value=0, max_value=5_000_000, value=250_000, step=10_000,
    )
    st.divider()

    st.markdown(
        "<p style='font-size:0.85rem;font-weight:600;color:#1A1A1A;"
        "margin-bottom:0.5rem;'>Engagement & Products</p>",
        unsafe_allow_html=True,
    )
    num_products     = st.selectbox("Number of Products", [1, 2, 3, 4], index=1)
    monthly_txn      = st.slider("Monthly Transaction Count", 0, 60, 12)
    has_credit_card  = st.toggle("Has Credit Card", value=True)
    is_active_member = st.toggle("Active Member", value=True)
    st.divider()
    st.caption("Adjust values above to simulate scenarios.")


# ─────────────────────────────────────────────
# COMPUTE
# ─────────────────────────────────────────────
features = dict(
    age=age, tenure_months=tenure_months, credit_score=credit_score,
    balance=balance, num_products=num_products, monthly_txn=monthly_txn,
    has_credit_card=has_credit_card, is_active_member=is_active_member,
)
churn_prob  = predict_churn(features)
retain_prob = 1.0 - churn_prob

if churn_prob < 0.35:
    risk_label, risk_class = "Low Risk",    "risk-low"
elif churn_prob < 0.65:
    risk_label, risk_class = "Medium Risk", "risk-medium"
else:
    risk_label, risk_class = "High Risk",   "risk-high"

credit_band = (
    "Excellent" if credit_score >= 750 else
    "Good"      if credit_score >= 650 else
    "Fair"      if credit_score >= 550 else "Poor"
)


# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
col_h1, col_h2 = st.columns([3, 1])
with col_h1:
    st.markdown(
        "<h1 style='font-family:DM Serif Display,serif;font-size:2rem;"
        "color:#1A1A1A;margin-bottom:0;'>Customer Churn Intelligence</h1>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='font-size:0.88rem;color:#6B7280;margin-top:0.2rem;'>"
        "Real-time churn risk assessment for banking customers</p>",
        unsafe_allow_html=True,
    )
with col_h2:
    st.markdown(
        f"<div style='text-align:right;padding-top:1.1rem;'>"
        f"<span class='risk-pill {risk_class}'>{risk_label}</span></div>",
        unsafe_allow_html=True,
    )
st.divider()


# ─────────────────────────────────────────────
# METRIC TILES
# ─────────────────────────────────────────────
st.markdown(f"""
<div class="metric-row">
  <div class="metric-tile tile-red">
    <div class="metric-label">Churn Probability</div>
    <div class="metric-value">{churn_prob:.1%}</div>
    <div class="metric-sub">Likelihood of leaving</div>
  </div>
  <div class="metric-tile tile-green">
    <div class="metric-label">Retention Score</div>
    <div class="metric-value">{retain_prob:.1%}</div>
    <div class="metric-sub">Likelihood of staying</div>
  </div>
  <div class="metric-tile tile-blue">
    <div class="metric-label">Credit Score</div>
    <div class="metric-value">{credit_score}</div>
    <div class="metric-sub">{credit_band}</div>
  </div>
  <div class="metric-tile tile-amber">
    <div class="metric-label">Tenure</div>
    <div class="metric-value">{tenure_months}</div>
    <div class="metric-sub">Months as customer</div>
  </div>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs([
    "  Probability Distribution  ",
    "  Feature Importance  ",
    "  What-If Simulator  ",
])


# ── TAB 1 · PROBABILITY DISTRIBUTION ─────────
with tab1:
    st.markdown("<p class='section-title'>Churn Probability Distribution</p>", unsafe_allow_html=True)
    st.markdown("<p class='section-sub'>Where this customer sits relative to the simulated portfolio</p>", unsafe_allow_html=True)

    np.random.seed(42)
    portfolio = np.concatenate([
        np.random.beta(2, 6, 600),
        np.random.beta(5, 5, 250),
        np.random.beta(7, 2, 150),
    ])
    vline_color = "#DC2626" if churn_prob >= 0.65 else "#D97706" if churn_prob >= 0.35 else "#059669"

    fig1 = go.Figure()
    fig1.add_trace(go.Histogram(
        x=portfolio, nbinsx=50,
        marker_color="#BFDBFE", marker_line_color="#93C5FD", marker_line_width=0.5,
        hovertemplate="Range: %{x:.2f}<br>Customers: %{y}<extra></extra>",
    ))
    fig1.add_vline(
        x=churn_prob, line_width=2, line_color=vline_color,
        annotation_text=f"  This customer: {churn_prob:.1%}",
        annotation_position="top right",
        annotation_font=dict(size=12, color="#1A1A1A"),
    )
    fig1.update_layout(
        **PLOT_LAYOUT,
        xaxis=dict(title="Churn Probability", tickformat=".0%", gridcolor="#F3F4F6",
                   tickfont=dict(color="#1A1A1A"), title_font=dict(color="#1A1A1A")),
        yaxis=dict(title="Number of Customers", gridcolor="#F3F4F6",
                   tickfont=dict(color="#1A1A1A"), title_font=dict(color="#1A1A1A")),
        showlegend=False, margin=dict(l=10, r=10, t=20, b=10), height=380,
    )
    st.plotly_chart(fig1, use_container_width=True)

    pct = float((portfolio < churn_prob).mean() * 100)
    st.markdown(
        f"<div class='card' style='background:#F0F9FF;border-color:#BAE6FD;'>"
        f"<span style='font-size:0.85rem;color:#374151;'>This customer's churn risk is higher than "
        f"<strong style='color:#1D4ED8;'>{pct:.0f}%</strong> of the simulated portfolio.</span></div>",
        unsafe_allow_html=True,
    )


# ── TAB 2 · FEATURE IMPORTANCE ────────────────
with tab2:
    st.markdown("<p class='section-title'>Feature Importance</p>", unsafe_allow_html=True)
    st.markdown("<p class='section-sub'>Which factors drive churn predictions the most</p>", unsafe_allow_html=True)

    fi_df = (
        pd.DataFrame(list(FEATURE_IMPORTANCE.items()), columns=["Feature", "Importance"])
        .sort_values("Importance", ascending=True).reset_index(drop=True)
    )
    n = len(fi_df)
    bar_colors = ["#BFDBFE" if i < n - 3 else "#1D4ED8" for i in range(n)]

    fig2 = go.Figure(go.Bar(
        x=fi_df["Importance"], y=fi_df["Feature"], orientation="h",
        marker_color=bar_colors, marker_line_width=0,
        text=[f"{v:.0%}" for v in fi_df["Importance"]],
        textposition="outside", textfont=dict(size=11, color="#1A1A1A"),
        hovertemplate="%{y}: %{x:.1%}<extra></extra>",
    ))
    fig2.update_layout(
        **PLOT_LAYOUT,
        xaxis=dict(title="Importance Score", tickformat=".0%", gridcolor="#F3F4F6", range=[0, 0.32],
                   tickfont=dict(color="#1A1A1A"), title_font=dict(color="#1A1A1A")),
        yaxis=dict(gridcolor="rgba(0,0,0,0)", tickfont=dict(color="#1A1A1A")),
        margin=dict(l=10, r=70, t=10, b=10), height=380,
    )
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown("""
    <div class='card'>
      <p style='font-size:0.82rem;color:#374151;line-height:1.7;margin:0;'>
        <strong style='color:#1A1A1A;'>Reading this chart:</strong>
        Membership activity and tenure carry the highest predictive weight.
        Single-product customers with low monthly transactions are especially at risk.
        Replace <code style='background:#F3F4F6;padding:1px 4px;border-radius:3px;'>FEATURE_IMPORTANCE</code>
        with your model's <code style='background:#F3F4F6;padding:1px 4px;border-radius:3px;'>feature_importances_</code> for production use.
      </p>
    </div>""", unsafe_allow_html=True)


# ── TAB 3 · WHAT-IF SIMULATOR ─────────────────
with tab3:
    st.markdown("<p class='section-title'>What-If Scenario Simulator</p>", unsafe_allow_html=True)
    st.markdown("<p class='section-sub'>Compare current risk against hypothetical retention interventions</p>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("<p style='font-size:0.88rem;font-weight:600;color:#1A1A1A;'>Scenario A — Engagement Push</p>", unsafe_allow_html=True)
        sc_active   = st.toggle("Activate Membership", value=is_active_member, key="sc_active")
        sc_txn      = st.slider("Monthly Transactions", 0, 60, monthly_txn, key="sc_txn")
        sc_products = st.selectbox("Number of Products", [1, 2, 3, 4], index=min(num_products - 1, 3), key="sc_prod")
    with c2:
        st.markdown("<p style='font-size:0.88rem;font-weight:600;color:#1A1A1A;'>Scenario B — Financial Improvement</p>", unsafe_allow_html=True)
        sc_credit  = st.slider("Credit Score", 300, 900, credit_score, key="sc_credit")
        sc_balance = st.number_input("Balance (₹)", 0, 5_000_000, balance, step=10_000, key="sc_bal")
        sc_tenure  = st.slider("Tenure (months)", 0, 120, tenure_months, key="sc_tenure")

    prob_a = predict_churn({**features, "is_active_member": sc_active, "monthly_txn": sc_txn, "num_products": sc_products})
    prob_b = predict_churn({**features, "credit_score": sc_credit, "balance": sc_balance, "tenure_months": sc_tenure})
    delta_a, delta_b = churn_prob - prob_a, churn_prob - prob_b

    fig3 = go.Figure()
    fig3.add_trace(go.Bar(
        x=["Current", "Scenario A", "Scenario B"],
        y=[churn_prob, prob_a, prob_b],
        marker_color=["#9CA3AF", "#1D4ED8", "#059669"],
        marker_line_width=0,
        text=[f"{p:.1%}" for p in [churn_prob, prob_a, prob_b]],
        textposition="outside", textfont=dict(size=13, color="#1A1A1A"),
        width=0.4,
        hovertemplate="%{x}: %{y:.1%}<extra></extra>",
    ))
    fig3.add_hline(y=0.35, line_dash="dot", line_color="#D97706",
                   annotation_text="Medium risk threshold", annotation_font=dict(size=10, color="#D97706"))
    fig3.add_hline(y=0.65, line_dash="dot", line_color="#DC2626",
                   annotation_text="High risk threshold", annotation_font=dict(size=10, color="#DC2626"))
    fig3.update_layout(
        **PLOT_LAYOUT,
        yaxis=dict(title="Churn Probability", tickformat=".0%", gridcolor="#F3F4F6", range=[0, 1.15],
                   tickfont=dict(color="#1A1A1A"), title_font=dict(color="#1A1A1A")),
        xaxis=dict(gridcolor="rgba(0,0,0,0)", tickfont=dict(color="#1A1A1A", size=13)),
        margin=dict(l=10, r=10, t=20, b=10), height=340, showlegend=False,
    )
    st.plotly_chart(fig3, use_container_width=True)

    st.markdown(f"""
    <div style='display:flex;gap:1rem;'>
      <div class='card' style='flex:1;'>
        <div class='metric-label'>Scenario A impact</div>
        <div style='font-size:1rem;margin-top:0.4rem;'>{delta_badge(delta_a)}</div>
        <div style='font-size:0.75rem;color:#9B9B9B;margin-top:0.3rem;'>vs current {churn_prob:.1%}</div>
      </div>
      <div class='card' style='flex:1;'>
        <div class='metric-label'>Scenario B impact</div>
        <div style='font-size:1rem;margin-top:0.4rem;'>{delta_badge(delta_b)}</div>
        <div style='font-size:0.75rem;color:#9B9B9B;margin-top:0.3rem;'>vs current {churn_prob:.1%}</div>
      </div>
    </div>""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.divider()
st.markdown(
    "<p style='font-size:0.72rem;color:#C4C4C4;text-align:center;'>"
    "ChurnLens · Banking Intelligence · Replace <code>predict_churn()</code> to go live</p>",
    unsafe_allow_html=True,
)
