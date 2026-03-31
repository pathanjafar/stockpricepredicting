import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import datetime
import warnings
warnings.filterwarnings('ignore')

# --- 0. SESSION STATE INITIALIZATION ---
if "initialized" not in st.session_state:
    st.session_state.initialized = True
    if "live_market_refresh" not in st.session_state:
        st.session_state.live_market_refresh = 0

# --- 1. PAGE CONFIG & PREMIUM THEME ---
st.set_page_config(page_title="AlphaForecaster Pro", layout="wide", page_icon="◈")

st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">

<style>
/* ── DESIGN TOKENS ── */
:root {
    --bg-base:        #F8FAFC;
    --bg-surface:     #FFFFFF;
    --bg-elevated:    #F1F5F9;
    --bg-hover:       #E2E8F0;
    --border-subtle:  #F8FAFC;
    --border-medium:  #E2E8F0;
    --border-accent:  #CBD5E1;

    --text-primary:   #0F172A;
    --text-secondary: #334155;
    --text-muted:     #64748B;
    --text-accent:    #0F172A;

    --accent-blue:    #0F172A;
    --accent-cyan:    #334155;
    --accent-green:   #059669;
    --accent-amber:   #D97706;
    --accent-rose:    #DC2626;

    --glow-blue:      rgba(15, 23, 42, 0.04);
    --glow-green:     rgba(5, 150, 105, 0.08);
    --glow-rose:      rgba(220, 38, 38, 0.08);
}

/* ── BASE RESET ── */
*, *::before, *::after { box-sizing: border-box; }

.stApp {
    background-color: var(--bg-base) !important;
    font-family: 'Inter', sans-serif !important;
    color: var(--text-primary) !important;
}

/* Subtle grid texture overlay */
.stApp::before {
    content: '';
    position: fixed;
    inset: 0;
    background-image:
        linear-gradient(rgba(161,161,170,0.06) 1px, transparent 1px),
        linear-gradient(90deg, rgba(161,161,170,0.06) 1px, transparent 1px);
    background-size: 32px 32px;
    pointer-events: none;
    z-index: 0;
}

/* ── SIDEBAR ── */
[data-testid="stSidebar"] {
    background: var(--bg-surface) !important;
    border-right: 1px solid var(--border-medium) !important;
}
[data-testid="stSidebar"] .stMarkdown h1 {
    font-family: 'Inter', sans-serif !important;
    font-size: 1.25rem !important;
    font-weight: 700 !important;
    color: var(--text-primary) !important;
    letter-spacing: -0.03em;
    padding-bottom: 4px;
}
[data-testid="stSidebar"] .stMarkdown p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stRadio label,
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stCheckbox label {
    font-size: 0.85rem !important;
    color: var(--text-secondary) !important;
    font-weight: 500 !important;
    font-family: 'Inter', sans-serif !important;
}
[data-testid="stSidebar"] .stTextInput input {
    background: var(--bg-surface) !important;
    border: 1px solid var(--border-medium) !important;
    border-radius: 8px !important;
    color: var(--text-primary) !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.85rem !important;
    box-shadow: 0 1px 2px rgba(0,0,0,0.02) !important;
    transition: all 0.2s ease;
}
[data-testid="stSidebar"] .stTextInput input:focus {
    border-color: var(--text-primary) !important;
    box-shadow: 0 0 0 1px var(--text-primary) !important;
}

/* ── HEADINGS ── */
h1 {
    font-family: 'Inter', sans-serif !important;
    font-size: 2.4rem !important;
    font-weight: 700 !important;
    color: var(--text-primary) !important;
    letter-spacing: -0.04em !important;
    line-height: 1.1 !important;
}
h2 {
    font-family: 'Inter', sans-serif !important;
    font-size: 1.25rem !important;
    font-weight: 600 !important;
    color: var(--text-primary) !important;
    letter-spacing: -0.01em !important;
}
h3 {
    font-family: 'Inter', sans-serif !important;
    font-size: 1rem !important;
    font-weight: 500 !important;
    color: var(--text-secondary) !important;
}

/* ── METRIC CARDS ── */
[data-testid="stMetric"] {
    background: var(--bg-surface) !important;
    border: 1px solid var(--border-medium) !important;
    border-radius: 16px !important;
    padding: 24px !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.02), 0 1px 2px rgba(0, 0, 0, 0.01) !important;
}
[data-testid="stMetric"]:hover {
    transform: translateY(-2px) !important;
    border-color: var(--border-accent) !important;
    box-shadow: 0 12px 24px rgba(0, 0, 0, 0.04), 0 4px 8px rgba(0, 0, 0, 0.02) !important;
}
[data-testid="stMetric"] label {
    font-family: 'Inter', sans-serif !important;
    font-size: 0.75rem !important;
    font-weight: 600 !important;
    color: var(--text-muted) !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
}
[data-testid="stMetricValue"] {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 2rem !important;
    font-weight: 600 !important;
    color: var(--text-primary) !important;
    letter-spacing: -0.03em !important;
}
[data-testid="stMetricDelta"] {
    font-family: 'Inter', sans-serif !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
}

/* ── TABS (SEGMENTED CONTROL STYLE) ── */
[data-testid="stTabs"] [role="tablist"] {
    background: var(--bg-surface) !important;
    border: 1px solid var(--border-medium) !important;
    border-radius: 12px !important;
    padding: 6px !important;
    gap: 8px !important;
    box-shadow: 0 1px 2px rgba(0,0,0,0.02) !important;
    display: inline-flex !important;
    border-bottom: none !important;
    margin-bottom: 24px !important;
}
[data-testid="stTabs"] [role="tab"] {
    font-family: 'Inter', sans-serif !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    color: var(--text-secondary) !important;
    padding: 8px 16px !important;
    border-radius: 8px !important;
    border: none !important;
    background: transparent !important;
    transition: all 0.2s ease !important;
}
[data-testid="stTabs"] [role="tab"]:hover {
    color: var(--text-primary) !important;
    background: var(--bg-hover) !important;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
    color: var(--text-primary) !important;
    background: var(--bg-surface) !important;
    border: 1px solid var(--border-medium) !important;
    box-shadow: 0 2px 4px rgba(0,0,0,0.02), 0 1px 2px rgba(0,0,0,0.02) !important;
    font-weight: 600 !important;
}

/* ── BUTTONS ── */
.stButton > button[kind="primary"] {
    background: var(--text-primary) !important;
    color: var(--bg-surface) !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.9rem !important;
    font-weight: 600 !important;
    padding: 12px 28px !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 2px 8px rgba(0,0,0,0.1) !important;
}
.stButton > button[kind="primary"]:hover {
    background: var(--text-secondary) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15) !important;
}
.stButton > button[kind="secondary"] {
    background: var(--bg-surface) !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--border-accent) !important;
    border-radius: 8px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.9rem !important;
    font-weight: 500 !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 1px 2px rgba(0,0,0,0.02) !important;
}
.stButton > button[kind="secondary"]:hover {
    border-color: var(--accent-blue) !important;
    color: var(--accent-blue) !important;
}

/* ── DOWNLOAD BUTTON ── */
.stDownloadButton > button {
    background: transparent !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--border-accent) !important;
    border-radius: 8px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.02em !important;
    transition: all 0.2s ease !important;
}
.stDownloadButton > button:hover {
    background: rgba(79,209,199,0.08) !important;
    box-shadow: 0 0 20px rgba(79,209,199,0.2) !important;
}

/* ── SIGNAL CARDS ── */
.signal-card {
    padding: 28px 32px;
    border-radius: 10px;
    text-align: center;
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.1rem;
    font-weight: 500;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin: 12px 0;
    border: 1px solid;
    position: relative;
    overflow: hidden;
}
.signal-card::before {
    content: '';
    position: absolute;
    inset: 0;
    opacity: 0.04;
    background: radial-gradient(ellipse at center, currentColor, transparent 70%);
}
.buy  { color: #065F46; border-color: #A7F3D0; background: #ECFDF5; }
.sell { color: #991B1B; border-color: #FECACA; background: #FEF2F2; }
.hold { color: #92400E; border-color: #FDE68A; background: #FFFBEB; }

/* ── RISK BADGES ── */
.risk-badge {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    padding: 14px 24px;
    border-radius: 8px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.85rem;
    font-weight: 500;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 24px;
    border-left: 3px solid;
}
.risk-high   { color: #991B1B; border-left-color: #EF4444; background: #FEF2F2; }
.risk-medium { color: #92400E; border-left-color: #F59E0B; background: #FFFBEB; }
.risk-low    { color: #065F46; border-left-color: #10B981; background: #ECFDF5; }

/* ── INFO BOXES ── */
.stInfo, .stSuccess, .stWarning {
    border-radius: 8px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.85rem !important;
}

/* ── EXPANDERS ── */
[data-testid="stExpander"] {
    background: var(--bg-surface) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 10px !important;
    margin-bottom: 10px !important;
}
[data-testid="stExpander"] summary {
    font-family: 'Inter', sans-serif !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    color: var(--text-secondary) !important;
    padding: 14px 18px !important;
}
[data-testid="stExpander"] summary:hover { color: var(--text-primary) !important; }

/* ── DATAFRAME ── */
[data-testid="stDataFrame"] {
    border: 1px solid var(--border-subtle) !important;
    border-radius: 10px !important;
    overflow: hidden;
}

/* ── DIVIDERS ── */
hr {
    border: none !important;
    border-top: 1px solid var(--border-subtle) !important;
    margin: 20px 0 !important;
}

/* ── PROGRESS BAR ── */
[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, var(--accent-blue), var(--accent-cyan)) !important;
    border-radius: 4px !important;
}

/* ── COMPANY INFO STRIP ── */
.info-strip {
    display: flex;
    gap: 0;
    margin-bottom: 32px;
    background: var(--bg-surface);
    border: 1px solid var(--border-medium);
    border-radius: 16px;
    overflow: hidden;
    box-shadow: 0 4px 12px rgba(0,0,0,0.02), 0 1px 2px rgba(0,0,0,0.01);
}
.info-item {
    flex: 1;
    padding: 20px 24px;
    border-right: 1px solid var(--border-medium);
}
.info-item:last-child { border-right: none; }
.info-label {
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 8px;
}
.info-value {
    font-family: 'Inter', sans-serif;
    font-size: 1rem;
    font-weight: 600;
    color: var(--text-primary);
}

/* ── PAGE HEADER ── */
.page-header {
    padding: 12px 0 24px;
    border-bottom: none;
    margin-bottom: 4px;
}
.page-header .ticker-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--text-muted);
    letter-spacing: 0.05em;
    margin-bottom: 8px;
    display: flex;
    align-items: center;
    gap: 8px;
}
.page-header .ticker-badge {
    background: var(--text-primary);
    color: var(--bg-surface);
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0;
}
.page-header h1 { 
    margin: 0 !important; 
    padding: 0 !important; 
    font-size: 2.8rem !important;
    letter-spacing: -0.05em !important;
    color: var(--text-primary) !important;
}

/* ── SCROLLBAR ── */
::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: var(--bg-base); }
::-webkit-scrollbar-thumb { background: var(--border-medium); border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: var(--text-muted); }

/* ── SELECTBOX / RADIO INPUTS ── */
[data-testid="stSelectbox"] > div,
[data-testid="stRadio"] > div {
    font-family: 'Inter', sans-serif !important;
    font-size: 0.85rem !important;
}

/* ── HIDE DEFAULT STREAMLIT CHROME ── */
#MainMenu, footer, [data-testid="stDeployButton"] { display: none !important; }
header[data-testid="stHeader"] { background: transparent !important; }

/* ── SECTION LABELS ── */
.section-label {
    font-family: 'Inter', sans-serif;
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 16px;
    padding-bottom: 8px;
    border-bottom: 1px solid var(--border-medium);
}

/* ── TECH SUMMARY CHIPS ── */
.tech-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 12px;
    border-radius: 20px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    font-weight: 500;
    letter-spacing: 0.02em;
    border: 1px solid;
    margin: 4px;
}
.chip-bull  { color: var(--accent-green); border-color: rgba(5,150,105,0.3); background: var(--glow-green); }
.chip-bear  { color: var(--accent-rose);  border-color: rgba(220,38,38,0.3); background: var(--glow-rose); }
.chip-neutral { color: var(--accent-amber); border-color: rgba(217,119,6,0.3); background: rgba(217,119,6,0.07); }

/* ── FOOTER ── */
.app-footer {
    text-align: center;
    padding: 28px;
    margin-top: 40px;
    border-top: 1px solid var(--border-medium);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    color: var(--text-muted);
    letter-spacing: 0.04em;
}

/* ── WELCOME SCREEN ── */
.welcome-hero {
    text-align: center;
    padding: 80px 40px;
    max-width: 600px;
    margin: 0 auto;
}
.welcome-hero .eyebrow {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--text-primary);
    text-transform: uppercase;
    letter-spacing: 0.16em;
    margin-bottom: 18px;
}
.welcome-hero h1 {
    font-size: 2.6rem !important;
    margin-bottom: 18px !important;
}
.welcome-hero p {
    color: var(--text-secondary);
    font-size: 0.95rem;
    line-height: 1.7;
    margin-bottom: 32px;
}
.feature-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin-top: 32px;
    text-align: left;
}
.feature-item {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 8px;
    padding: 16px 18px;
    transition: border-color 0.2s;
}
.feature-item:hover { border-color: var(--border-accent); }
.feature-item .icon { font-size: 1.1rem; margin-bottom: 6px; }
.feature-item .name {
    font-size: 0.8rem;
    font-weight: 500;
    color: var(--text-primary);
    margin-bottom: 2px;
}
.feature-item .desc {
    font-size: 0.73rem;
    color: var(--text-muted);
    line-height: 1.5;
}

.stPlotlyChart {
    border: 1px solid var(--border-medium) !important;
    border-radius: 16px;
    overflow: hidden;
    background: var(--bg-surface) !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.02), 0 1px 2px rgba(0, 0, 0, 0.01) !important;
}
</style>
""", unsafe_allow_html=True)

# ── PLOTLY THEME ──
PLOTLY_THEME = {
    "template": "plotly_white",
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(0,0,0,0)",
    "font": {"family": "JetBrains Mono, monospace", "color": "#52525B", "size": 11},
    "gridcolor": "#F4F4F5",
    "linecolor": "#E4E4E7",
}

def apply_theme(fig, height=500):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor=PLOTLY_THEME["paper_bgcolor"],
        plot_bgcolor=PLOTLY_THEME["plot_bgcolor"],
        font=PLOTLY_THEME["font"],
        height=height,
        margin=dict(l=16, r=16, t=36, b=16),
        legend=dict(
            bgcolor="rgba(255,255,255,0.7)",
            bordercolor="#F4F4F5",
            borderwidth=1,
            font=dict(size=10, color="#52525B")
        ),
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor="#D4D4D8",
            font=dict(family="JetBrains Mono, monospace", size=11, color="#09090B")
        ),
        hovermode='x unified',
    )
    fig.update_xaxes(
        gridcolor=PLOTLY_THEME["gridcolor"],
        linecolor=PLOTLY_THEME["linecolor"],
        showgrid=True, zeroline=False,
        tickfont=dict(size=10, color="#A1A1AA")
    )
    fig.update_yaxes(
        gridcolor=PLOTLY_THEME["gridcolor"],
        linecolor=PLOTLY_THEME["linecolor"],
        showgrid=True, zeroline=False,
        tickfont=dict(size=10, color="#A1A1AA")
    )
    return fig

# --- 2. SIDEBAR ---
with st.sidebar:
    st.markdown('<div style="padding: 8px 0 16px"><span style="font-family:\'Inter\',sans-serif;font-size:1.25rem;color:var(--text-primary);font-weight:700;letter-spacing:-0.03em;">◈ AlphaForecaster</span><br><span style="font-family:\'JetBrains Mono\',monospace;font-size:0.65rem;color:var(--text-secondary);letter-spacing:0.12em;">PRO · v2.0</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-label">Market</div>', unsafe_allow_html=True)
    m1 = st.radio("", ["NSE (India)", "US Markets", "Global"], label_visibility="collapsed")
    
    if m1 == "NSE (India)":
        s1 = st.text_input("Symbol", "TCS", placeholder="e.g. RELIANCE").upper()
        ticker = f"{s1}.NS"
        curr = "₹"
    elif m1 == "US Markets":
        s1 = st.text_input("Symbol", "AAPL", placeholder="e.g. TSLA").upper()
        ticker = s1
        curr = "$"
    else:
        s1 = st.text_input("Symbol", "TSLA", placeholder="e.g. TSLA").upper()
        ticker = s1
        curr = "$"

    st.markdown('<div class="section-label" style="margin-top:16px">Configuration</div>', unsafe_allow_html=True)
    
    with st.expander("Model & Training"):
        speed_preset = st.radio(
            "Speed",
            ["⚡ Fast", "⚖️ Balanced", "🎯 Accurate"],
            index=0,
        )
        if "Fast" in speed_preset:
            default_epochs, default_lookback, batch_size = 20, 30, 64
        elif "Balanced" in speed_preset:
            default_epochs, default_lookback, batch_size = 50, 60, 32
        else:
            default_epochs, default_lookback, batch_size = 80, 90, 16

        data_range = st.selectbox("Data Range", ["1 Year", "2 Years", "3 Years", "5 Years", "Max"], index=1)
        model_complexity = st.radio("Complexity", ["Fast (Single Layer)", "Standard (Multi Layer)"], index=0)
        model_type = st.selectbox("Architecture", ["GRU (Fast & Accurate)", "Standard LSTM", "Bidirectional LSTM", "Stacked LSTM"])
        epochs = st.select_slider("Epochs", options=[5, 10, 20, 50, 100], value=default_epochs)
        forecast_days = st.slider("Forecast Days", 7, 90, 30)

    with st.expander("Benchmark"):
        compare_on = st.checkbox("Enable Comparison")
        ticker2 = None
        if compare_on:
            bench = st.selectbox("Index", ["NIFTY 50 (^NSEI)", "S&P 500 (^GSPC)", "Nasdaq 100 (^NDX)", "Dow Jones (^DJI)"])
            ticker2 = bench.split('(')[-1].strip(')')

    with st.expander("Portfolio"):
        portfolio_on = st.checkbox("Enable Tracker")
        portfolio_stocks = []
        if portfolio_on:
            num_stocks = st.number_input("Stocks", 1, 10, 3)
            for i in range(num_stocks):
                stock = st.text_input(f"Stock {i+1}", key=f"stock_{i}", placeholder="AAPL")
                if stock:
                    portfolio_stocks.append(stock.upper())

    st.markdown('<div class="section-label" style="margin-top:16px">Live Data</div>', unsafe_allow_html=True)
    live_update = st.toggle("Auto-refresh (10s)", value=False)

# --- 3. DATA ENGINE ---
@st.cache_data(ttl=15)
def get_live_price(symbol):
    try:
        df = yf.download(symbol, period="1d", interval="1m", progress=False)
        if not df.empty:
            return float(df['Close'].iloc[-1])
    except: pass
    try:
        tk = yf.Ticker(symbol)
        info = tk.info
        return info.get('currentPrice', info.get('regularMarketPrice', None))
    except:
        return None

@st.cache_data(ttl=3600)
def load_data(symbol, range_type="3 Years"):
    try:
        range_map = {"1 Year": "1y", "2 Years": "2y", "3 Years": "3y", "5 Years": "5y", "Max": "max"}
        period = range_map.get(range_type, "3y")
        df = yf.download(symbol, period=period, progress=False, auto_adjust=True)
        if df.empty: return None
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        return df
    except: return None

@st.cache_data(ttl=3600)
def get_stock_info(symbol):
    try:
        return yf.Ticker(symbol).info
    except:
        return {}

@st.cache_data(ttl=3600)
def calculate_technical_indicators(df):
    df['SMA_20'] = df['Close'].rolling(window=20).mean()
    df['SMA_50'] = df['Close'].rolling(window=50).mean()
    df['SMA_200'] = df['Close'].rolling(window=200).mean()
    df['EMA_12'] = df['Close'].ewm(span=12, adjust=False).mean()
    df['EMA_26'] = df['Close'].ewm(span=26, adjust=False).mean()
    df['MACD'] = df['EMA_12'] - df['EMA_26']
    df['Signal_Line'] = df['MACD'].ewm(span=9, adjust=False).mean()
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))
    df['BB_Middle'] = df['Close'].rolling(window=20).mean()
    bb_std = df['Close'].rolling(window=20).std()
    df['BB_Upper'] = df['BB_Middle'] + (bb_std * 2)
    df['BB_Lower'] = df['BB_Middle'] - (bb_std * 2)
    df['Volatility'] = df['Close'].pct_change().rolling(window=20).std() * np.sqrt(252)
    return df

@st.cache_data(ttl=3600)
def calculate_risk_metrics(df):
    returns = df['Close'].pct_change().dropna()
    excess_returns = returns - 0.02/252
    sharpe_ratio = np.sqrt(252) * excess_returns.mean() / returns.std()
    cumulative = (1 + returns).cumprod()
    running_max = cumulative.cummax()
    drawdown = (cumulative - running_max) / running_max
    max_drawdown = drawdown.min()
    var_95 = np.percentile(returns, 5)
    volatility = returns.std() * np.sqrt(252)
    return {
        'sharpe_ratio': sharpe_ratio,
        'max_drawdown': max_drawdown * 100,
        'var_95': var_95 * 100,
        'volatility': volatility * 100
    }

# Load
data = load_data(ticker, data_range)
comp_data = load_data(ticker2, data_range) if compare_on and ticker2 else None

# --- 4. MAIN INTERFACE ---
if data is not None:
    stock_info = get_stock_info(ticker)
    data = calculate_technical_indicators(data)
    risk_metrics = calculate_risk_metrics(data)

    # ── Header ──
    company_name = stock_info.get('longName', s1) if stock_info else s1
    st.markdown(f"""
    <div class="page-header">
        <div class="ticker-label"><span class="ticker-badge">{ticker}</span> {stock_info.get('exchange', 'Equity')}</div>
        <h1>{company_name}</h1>
    </div>
    """, unsafe_allow_html=True)

    # ── Company Info Strip ──
    if stock_info:
        sector = stock_info.get('sector', '—')
        industry = stock_info.get('industry', '—')
        mktcap = stock_info.get('marketCap', 0)
        mktcap_str = f"{curr}{mktcap/1e9:.1f}B" if mktcap > 1e9 else f"{curr}{mktcap/1e6:.1f}M" if mktcap else "—"
        hi52 = stock_info.get('fiftyTwoWeekHigh', 0)
        lo52 = stock_info.get('fiftyTwoWeekLow', 0)
        st.markdown(f"""
        <div class="info-strip">
            <div class="info-item"><div class="info-label">Sector</div><div class="info-value">{sector}</div></div>
            <div class="info-item"><div class="info-label">Industry</div><div class="info-value">{industry}</div></div>
            <div class="info-item"><div class="info-label">Market Cap</div><div class="info-value">{mktcap_str}</div></div>
            <div class="info-item"><div class="info-label">52W High</div><div class="info-value">{curr}{hi52:.2f}</div></div>
            <div class="info-item"><div class="info-label">52W Low</div><div class="info-value">{curr}{lo52:.2f}</div></div>
        </div>
        """, unsafe_allow_html=True)

    # ── Key Metrics ──
    live_p = get_live_price(ticker) if live_update else None
    last_p = live_p if live_p is not None else float(data['Close'].iloc[-1])
    prev_close = float(data['Close'].iloc[-2]) if len(data) >= 2 else last_p
    delta = ((last_p - prev_close) / prev_close) * 100
    week_change = ((last_p - data['Close'].iloc[-5]) / data['Close'].iloc[-5]) * 100 if len(data) >= 5 else 0
    month_change = ((last_p - data['Close'].iloc[-21]) / data['Close'].iloc[-21]) * 100 if len(data) >= 21 else 0

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Price", f"{curr}{last_p:,.2f}", f"{delta:+.2f}%")
    c2.metric("1W Return", f"{week_change:+.2f}%")
    c3.metric("1M Return", f"{month_change:+.2f}%")
    c4.metric("RSI (14)", f"{data['RSI'].iloc[-1]:.1f}")
    c5.metric("Volatility", f"{risk_metrics['volatility']:.1f}%")
    c6.metric("Sharpe", f"{risk_metrics['sharpe_ratio']:.2f}")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Tabs ──
    tabs = st.tabs(["Market Analysis", "Technicals", "AI Prediction", "Risk", "Portfolio", "Docs"])

    # ── TAB 1: MARKET ANALYSIS ──
    with tabs[0]:
        st.markdown('<div class="section-label">Price & Volume</div>', unsafe_allow_html=True)

        fig = make_subplots(
            rows=2, cols=1, shared_xaxes=True,
            vertical_spacing=0.04,
            row_heights=[0.72, 0.28]
        )
        fig.add_trace(go.Scatter(
            x=data.index, y=data['Close'], name='Price',
            line=dict(color='#0F172A', width=1.5), fill='tozeroy',
            fillcolor='rgba(15, 23, 42, 0.04)'
        ), row=1, col=1)
        fig.add_trace(go.Scatter(
            x=data.index, y=data['SMA_20'], name='SMA 20',
            line=dict(color='#94A3B8', width=1, dash='dot')
        ), row=1, col=1)
        fig.add_trace(go.Scatter(
            x=data.index, y=data['SMA_50'], name='SMA 50',
            line=dict(color='#CBD5E1', width=1, dash='dot')
        ), row=1, col=1)
        colors = np.where(data['Close'].values >= np.roll(data['Close'].values, 1), '#10B981', '#EF4444').tolist()
        colors[0] = '#10B981'
        fig.add_trace(go.Bar(
            x=data.index, y=data['Volume'], name='Volume',
            marker=dict(color=colors, opacity=0.3)
        ), row=2, col=1)
        apply_theme(fig, height=640)
        fig.update_layout(showlegend=True)
        st.plotly_chart(fig, use_container_width=True)

        if compare_on and comp_data is not None:
            st.markdown('<div class="section-label" style="margin-top:24px">Benchmark Comparison</div>', unsafe_allow_html=True)
            n1 = (data['Close'] / data['Close'].iloc[0]) * 100
            n2 = (comp_data['Close'] / comp_data['Close'].iloc[0]) * 100
            fig_comp = go.Figure()
            fig_comp.add_trace(go.Scatter(x=data.index, y=n1, name=ticker, line=dict(color='#0F172A', width=2)))
            fig_comp.add_trace(go.Scatter(x=comp_data.index, y=n2, name=ticker2, line=dict(color='#94A3B8', width=2, dash='dot')))
            apply_theme(fig_comp, height=360)
            fig_comp.update_layout(yaxis_title="Indexed (Base 100)")
            st.plotly_chart(fig_comp, use_container_width=True)

    # ── TAB 2: TECHNICALS ──
    with tabs[1]:
        st.markdown('<div class="section-label">Technical Indicators</div>', unsafe_allow_html=True)

        col_t1, col_t2 = st.columns(2)
        with col_t1:
            fig_rsi = go.Figure()
            fig_rsi.add_trace(go.Scatter(x=data.index, y=data['RSI'], name='RSI', line=dict(color='#475569', width=1.5)))
            fig_rsi.add_hline(y=70, line_dash="dot", line_color="rgba(239, 68, 68, 0.5)", annotation_text="70", annotation_font_size=9)
            fig_rsi.add_hline(y=30, line_dash="dot", line_color="rgba(16, 185, 129, 0.5)", annotation_text="30", annotation_font_size=9)
            fig_rsi.add_hrect(y0=70, y1=100, fillcolor="rgba(239, 68, 68, 0.05)", line_width=0)
            fig_rsi.add_hrect(y0=0, y1=30, fillcolor="rgba(16, 185, 129, 0.05)", line_width=0)
            apply_theme(fig_rsi, height=260)
            fig_rsi.update_layout(title=dict(text="RSI (14)", font=dict(size=11, color="#64748B")), showlegend=False)
            st.plotly_chart(fig_rsi, use_container_width=True)

            fig_macd = go.Figure()
            hist = data['MACD'] - data['Signal_Line']
            fig_macd.add_trace(go.Bar(x=data.index, y=hist, name='Histogram',
                                      marker=dict(color=np.where(hist >= 0, 'rgba(16, 185, 129, 0.4)', 'rgba(239, 68, 68, 0.4)').tolist())))
            fig_macd.add_trace(go.Scatter(x=data.index, y=data['MACD'], name='MACD', line=dict(color='#0F172A', width=1.5)))
            fig_macd.add_trace(go.Scatter(x=data.index, y=data['Signal_Line'], name='Signal', line=dict(color='#94A3B8', width=1.5)))
            apply_theme(fig_macd, height=260)
            fig_macd.update_layout(title=dict(text="MACD", font=dict(size=11, color="#64748B")))
            st.plotly_chart(fig_macd, use_container_width=True)

        with col_t2:
            fig_bb = go.Figure()
            fig_bb.add_trace(go.Scatter(x=data.index, y=data['BB_Upper'], name='Upper', line=dict(color='rgba(148, 163, 184, 0.5)', width=1, dash='dot')))
            fig_bb.add_trace(go.Scatter(x=data.index, y=data['BB_Lower'], name='Lower', line=dict(color='rgba(148, 163, 184, 0.5)', width=1, dash='dot'),
                                        fill='tonexty', fillcolor='rgba(241, 245, 249, 0.5)'))
            fig_bb.add_trace(go.Scatter(x=data.index, y=data['Close'], name='Price', line=dict(color='#0F172A', width=1.5)))
            apply_theme(fig_bb, height=260)
            fig_bb.update_layout(title=dict(text="Bollinger Bands (20,2)", font=dict(size=11, color="#64748B")))
            st.plotly_chart(fig_bb, use_container_width=True)

            fig_vol = go.Figure()
            fig_vol.add_trace(go.Scatter(x=data.index, y=data['Volatility']*100, name='Volatility',
                                         fill='tozeroy', fillcolor='rgba(71, 85, 105, 0.05)',
                                         line=dict(color='#475569', width=1.5)))
            apply_theme(fig_vol, height=260)
            fig_vol.update_layout(title=dict(text="Annualised Volatility %", font=dict(size=11, color="#64748B")), showlegend=False)
            st.plotly_chart(fig_vol, use_container_width=True)

        # Signal Summary
        st.markdown('<div class="section-label" style="margin-top:8px">Signal Summary</div>', unsafe_allow_html=True)
        rsi_val = data['RSI'].iloc[-1]
        macd_bull = data['MACD'].iloc[-1] > data['Signal_Line'].iloc[-1]
        above_sma50 = data['Close'].iloc[-1] > data['SMA_50'].iloc[-1]
        above_bb_upper = data['Close'].iloc[-1] > data['BB_Upper'].iloc[-1]
        below_bb_lower = data['Close'].iloc[-1] < data['BB_Lower'].iloc[-1]

        rsi_chip = ('chip-bear', '● Overbought') if rsi_val > 70 else ('chip-bull', '● Oversold') if rsi_val < 30 else ('chip-neutral', '● RSI Neutral')
        macd_chip = ('chip-bull', '● MACD Bullish') if macd_bull else ('chip-bear', '● MACD Bearish')
        sma_chip = ('chip-bull', '● Above SMA 50') if above_sma50 else ('chip-bear', '● Below SMA 50')
        bb_chip = ('chip-bear', '● BB Overbought') if above_bb_upper else ('chip-bull', '● BB Oversold') if below_bb_lower else ('chip-neutral', '● BB In Range')

        chips = [rsi_chip, macd_chip, sma_chip, bb_chip]
        chips_html = ''.join([f'<span class="tech-chip {c}">{l}</span>' for c, l in chips])
        st.markdown(f'<div style="padding: 4px 0">{chips_html}</div>', unsafe_allow_html=True)

    # ── TAB 3: AI PREDICTION ──
    with tabs[2]:
        st.markdown('<div class="section-label">Deep Learning Forecast</div>', unsafe_allow_html=True)

        col_arch1, col_arch2 = st.columns(2)
        with col_arch1:
            st.markdown(f"""
            <div style="background:var(--bg-surface);border:1px solid var(--border-medium);border-radius:16px;padding:20px;box-shadow:0 1px 3px rgba(0,0,0,0.02)">
            <div class="info-label" style="margin-bottom:12px">Model Configuration</div>
            <div style="font-family:'JetBrains Mono',monospace;font-size:0.85rem;color:var(--text-secondary);line-height:2">
            Architecture &nbsp;&nbsp;<span style="color:var(--text-primary)">{model_type}</span><br>
            Window &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<span style="color:var(--text-primary)">{default_lookback} days</span><br>
            Dropout &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<span style="color:var(--text-primary)">0.2</span><br>
            Optimizer &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<span style="color:var(--text-primary)">Adam / MSE</span><br>
            Epochs &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<span style="color:var(--text-primary)">{epochs}</span>
            </div></div>
            """, unsafe_allow_html=True)
        with col_arch2:
            st.markdown(f"""
            <div style="background:var(--bg-surface);border:1px solid var(--border-medium);border-radius:16px;padding:20px;box-shadow:0 1px 3px rgba(0,0,0,0.02)">
            <div class="info-label" style="margin-bottom:12px">Data Configuration</div>
            <div style="font-family:'JetBrains Mono',monospace;font-size:0.85rem;color:var(--text-secondary);line-height:2">
            Records &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<span style="color:var(--text-primary)">{len(data):,}</span><br>
            Train Split &nbsp;&nbsp;&nbsp;<span style="color:var(--text-primary)">80%</span><br>
            Val Split &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<span style="color:var(--text-primary)">20%</span><br>
            Batch Size &nbsp;&nbsp;&nbsp;&nbsp;<span style="color:var(--text-primary)">{batch_size}</span><br>
            Horizon &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<span style="color:var(--text-primary)">{forecast_days} days</span>
            </div></div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        if 'last_prediction' not in st.session_state:
            st.session_state.last_prediction = {}

        cache_key = f"{ticker}_{data_range}_{epochs}_{model_type}_{forecast_days}_{model_complexity}"
        show_cached = cache_key in st.session_state.last_prediction

        if show_cached:
            st.info("Using cached prediction — click Re-run to refresh.", icon="♻️")
            if st.button("↺ Re-run Analysis", type="secondary", use_container_width=False):
                st.session_state.last_prediction.pop(cache_key, None)
                st.rerun()
            c = st.session_state.last_prediction[cache_key]
            train_preds, test_preds, y_test_actual = c['train_preds'], c['test_preds'], c['y_test_actual']
            rmse, mae, r2, mape = c['rmse'], c['mae'], c['r2'], c['mape']
            f_prices, f_dates = c['f_prices'], c['f_dates']
            history_data = c['history']
            rec, confidence = c['rec'], c['confidence']
            avg_f, trend_strength = c['avg_f'], c['trend_strength']
            historical_dates, errors, forecast_df = c['historical_dates'], c['errors'], c['forecast_df']
            jump_to_results = True
        else:
            jump_to_results = False
            if st.button("▶ Execute AI Analysis", type="primary", use_container_width=True):
                with st.spinner("Loading modules…"):
                    from sklearn.preprocessing import MinMaxScaler
                    from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
                    import tensorflow as tf
                    from tensorflow.keras.models import Sequential
                    from tensorflow.keras.layers import Dense, LSTM, GRU, Dropout, Bidirectional
                    from tensorflow.keras.callbacks import EarlyStopping

                with st.spinner("Training neural network…"):
                    scaler = MinMaxScaler(feature_range=(0, 1))
                    scaled = scaler.fit_transform(data[['Close']].values)
                    win = default_lookback
                    X, y = [], []
                    for i in range(win, len(scaled)):
                        X.append(scaled[i-win:i, 0])
                        y.append(scaled[i, 0])
                    X, y = np.array(X), np.array(y)
                    X = X.reshape(X.shape[0], X.shape[1], 1)
                    split = int(len(X) * 0.8)
                    X_train, X_test, y_train, y_test = X[:split], X[split:], y[:split], y[split:]

                    if model_complexity == "Fast (Single Layer)":
                        layer = GRU if "GRU" in model_type else LSTM
                        model = Sequential([layer(32, input_shape=(win, 1)), Dropout(0.2), Dense(1)])
                    elif model_type == "GRU (Fast & Accurate)":
                        model = Sequential([GRU(50, return_sequences=True, input_shape=(win,1)), Dropout(0.2), GRU(50), Dropout(0.2), Dense(25), Dense(1)])
                    elif model_type == "Bidirectional LSTM":
                        model = Sequential([Bidirectional(LSTM(50, return_sequences=True, input_shape=(win,1))), Dropout(0.2), Bidirectional(LSTM(50)), Dropout(0.2), Dense(25), Dense(1)])
                    elif model_type == "Stacked LSTM":
                        model = Sequential([LSTM(100, return_sequences=True, input_shape=(win,1)), Dropout(0.3), LSTM(50, return_sequences=True), Dropout(0.2), LSTM(50), Dropout(0.2), Dense(25), Dense(1)])
                    else:
                        model = Sequential([LSTM(50, return_sequences=True, input_shape=(win,1)), Dropout(0.2), LSTM(50), Dropout(0.2), Dense(25), Dense(1)])

                    model.compile(optimizer='adam', loss='mean_squared_error')

                    prog_col1, prog_col2, prog_col3, prog_col4 = st.columns(4)
                    epoch_m = prog_col1.empty(); loss_m = prog_col2.empty()
                    time_m = prog_col3.empty(); eta_m = prog_col4.empty()
                    prog_bar = st.progress(0)
                    prog_status = st.empty()

                    import time
                    start_t = time.time()
                    early_stop = EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True)

                    import tensorflow as tf
                    class TrainCallback(tf.keras.callbacks.Callback):
                        def on_epoch_end(self, epoch, logs=None):
                            prog = (epoch + 1) / epochs
                            prog_bar.progress(prog)
                            elapsed = time.time() - start_t
                            eta = (elapsed / (epoch + 1)) * (epochs - epoch - 1)
                            epoch_m.metric("Epoch", f"{epoch+1}/{epochs}")
                            loss_m.metric("Loss", f"{logs['loss']:.5f}")
                            time_m.metric("Elapsed", f"{int(elapsed)}s")
                            eta_m.metric("ETA", f"{int(eta)}s")

                    history = model.fit(X_train, y_train, epochs=epochs, batch_size=batch_size,
                                        verbose=0, validation_split=0.1,
                                        callbacks=[TrainCallback(), early_stop])
                    prog_bar.progress(1.0)
                    prog_status.success(f"Training complete · {int(time.time()-start_t)}s elapsed")

                    train_preds = scaler.inverse_transform(model.predict(X_train, verbose=0))
                    test_preds = scaler.inverse_transform(model.predict(X_test, verbose=0))
                    y_test_actual = scaler.inverse_transform(y_test.reshape(-1, 1))
                    rmse = np.sqrt(mean_squared_error(y_test_actual, test_preds))
                    mae = mean_absolute_error(y_test_actual, test_preds)
                    r2 = r2_score(y_test_actual, test_preds)
                    mape = np.mean(np.abs((y_test_actual - test_preds) / y_test_actual)) * 100

                    lb = scaled[-win:].reshape(1, win, 1)
                    future = []
                    for _ in range(forecast_days):
                        p = model(lb, training=False).numpy()
                        future.append(p[0, 0])
                        lb = np.append(lb[:, 1:, :], p.reshape(1, 1, 1), axis=1)

                    f_prices = scaler.inverse_transform(np.array(future).reshape(-1, 1))
                    f_dates = pd.date_range(data.index[-1], periods=forecast_days+1)[1:]
                    avg_f = np.mean(f_prices)
                    trend_strength = (avg_f - last_p) / last_p * 100

                    if trend_strength > 5:
                        rec = f"Strong bullish momentum · {trend_strength:.2f}% upside expected"
                        confidence = "High" if r2 > 0.8 else "Moderate"
                    elif trend_strength < -5:
                        rec = f"Strong bearish momentum · {abs(trend_strength):.2f}% downside expected"
                        confidence = "High" if r2 > 0.8 else "Moderate"
                    elif trend_strength > 2:
                        rec = f"Moderate bullish trend · {trend_strength:.2f}% upside expected"
                        confidence = "Moderate"
                    elif trend_strength < -2:
                        rec = f"Moderate bearish trend · {abs(trend_strength):.2f}% downside expected"
                        confidence = "Moderate"
                    else:
                        rec = f"Sideways movement expected · ±{abs(trend_strength):.2f}% range"
                        confidence = "Low"

                    historical_dates = data.index[split+win:]
                    errors = y_test_actual.flatten() - test_preds.flatten()
                    forecast_df = pd.DataFrame({
                        'Date': f_dates,
                        'Predicted Price': f_prices.flatten(),
                        'Change from Today': f_prices.flatten() - last_p,
                        'Change %': ((f_prices.flatten() - last_p) / last_p * 100)
                    })
                    history_data = {
                        'loss': [float(x) for x in history.history['loss']],
                        'val_loss': [float(x) for x in history.history.get('val_loss', [])]
                    }
                    st.session_state.last_prediction[cache_key] = {
                        'train_preds': train_preds, 'test_preds': test_preds, 'y_test_actual': y_test_actual,
                        'rmse': rmse, 'mae': mae, 'r2': r2, 'mape': mape,
                        'f_prices': f_prices, 'f_dates': f_dates, 'history': history_data,
                        'rec': rec, 'confidence': confidence, 'avg_f': avg_f, 'trend_strength': trend_strength,
                        'historical_dates': historical_dates, 'errors': errors, 'forecast_df': forecast_df
                    }
                    jump_to_results = True

        if jump_to_results:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="section-label">Model Performance</div>', unsafe_allow_html=True)
            m1c, m2c, m3c, m4c = st.columns(4)
            m1c.metric("RMSE", f"{curr}{rmse:.2f}")
            m2c.metric("MAE", f"{curr}{mae:.2f}")
            m3c.metric("R²", f"{r2:.4f}")
            m4c.metric("MAPE", f"{mape:.2f}%")

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="section-label">Trading Signal</div>', unsafe_allow_html=True)

            if trend_strength > 5:
                st.markdown('<div class="signal-card buy">▲ Strong Buy Signal</div>', unsafe_allow_html=True)
            elif trend_strength < -5:
                st.markdown('<div class="signal-card sell">▼ Strong Sell Signal</div>', unsafe_allow_html=True)
            elif trend_strength > 2:
                st.markdown('<div class="signal-card buy">▲ Moderate Buy</div>', unsafe_allow_html=True)
            elif trend_strength < -2:
                st.markdown('<div class="signal-card sell">▼ Moderate Sell</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="signal-card hold">◆ Hold / Neutral</div>', unsafe_allow_html=True)

            col_rec1, col_rec2 = st.columns(2)
            with col_rec1:
                st.markdown(f"""
                <div style="background:var(--bg-surface);border:1px solid var(--border-subtle);border-radius:10px;padding:16px 20px;margin-top:12px">
                <div class="info-label">Recommendation</div>
                <div style="font-size:0.88rem;color:var(--text-primary);margin-top:6px">{rec}</div>
                <div class="info-label" style="margin-top:12px">Confidence</div>
                <div style="font-family:'JetBrains Mono',monospace;font-size:0.85rem;color:var(--accent-blue)">{confidence}</div>
                </div>
                """, unsafe_allow_html=True)
            with col_rec2:
                st.markdown(f"""
                <div style="background:var(--bg-surface);border:1px solid var(--border-subtle);border-radius:10px;padding:16px 20px;margin-top:12px">
                <div class="info-label">Current Price</div>
                <div style="font-family:'JetBrains Mono',monospace;font-size:1.1rem;color:var(--text-primary);margin-top:6px">{curr}{last_p:.2f}</div>
                <div class="info-label" style="margin-top:12px">Avg Forecast ({forecast_days}d)</div>
                <div style="font-family:'JetBrains Mono',monospace;font-size:1.1rem;color:var(--accent-cyan)">{curr}{avg_f:.2f}</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="section-label">Forecast Chart</div>', unsafe_allow_html=True)

            fig_pred = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.06, row_heights=[0.72, 0.28])
            fig_pred.add_trace(go.Scatter(x=historical_dates, y=y_test_actual.flatten(), name='Actual',
                                          line=dict(color='#94A3B8', width=1.5)), row=1, col=1)
            fig_pred.add_trace(go.Scatter(x=historical_dates, y=test_preds.flatten(), name='Predicted',
                                          line=dict(color='#0F172A', width=1.5)), row=1, col=1)
            fig_pred.add_trace(go.Scatter(x=f_dates, y=f_prices.flatten(), name='Forecast',
                                          line=dict(color='#10B981', width=2, dash='dot')), row=1, col=1)
            err_colors = ['rgba(16, 185, 129, 0.5)' if e >= 0 else 'rgba(239, 68, 68, 0.5)' for e in errors]
            fig_pred.add_trace(go.Bar(x=historical_dates, y=errors, name='Error',
                                      marker=dict(color=err_colors)), row=2, col=1)
            apply_theme(fig_pred, height=640)
            st.plotly_chart(fig_pred, use_container_width=True)

            st.markdown('<div class="section-label">Forecast Table</div>', unsafe_allow_html=True)
            st.dataframe(forecast_df.style.format({
                'Predicted Price': f'{curr}{{:.2f}}',
                'Change from Today': f'{curr}{{:.2f}}',
                'Change %': '{:.2f}%'
            }), use_container_width=True, hide_index=True)

            with st.expander("Training Loss Curve"):
                fig_h = go.Figure()
                fig_h.add_trace(go.Scatter(y=history_data['loss'], name='Train', line=dict(color='#64748B', width=1.5)))
                if history_data['val_loss']:
                    fig_h.add_trace(go.Scatter(y=history_data['val_loss'], name='Validation', line=dict(color='#0F172A', width=1.5)))
                apply_theme(fig_h, height=320)
                fig_h.update_layout(xaxis_title="Epoch", yaxis_title="Loss")
                st.plotly_chart(fig_h, use_container_width=True)

            # PDF
            def make_pdf():
                from fpdf import FPDF
                pdf = FPDF()
                pdf.add_page()
                pdf.set_font("Helvetica", 'B', 22)
                pdf.cell(0, 14, "AI Stock Analysis Report", ln=True, align='C')
                pdf.set_font("Helvetica", size=11)
                pdf.cell(0, 8, f"{ticker}  ·  {datetime.date.today()}", ln=True, align='C')
                pdf.ln(8)
                sections = [
                    ("Model Metrics", [f"RMSE: {curr}{rmse:.4f}", f"MAE: {curr}{mae:.4f}", f"R²: {r2:.4f}", f"MAPE: {mape:.2f}%"]),
                    ("AI Signal", [f"Recommendation: {rec}", f"Confidence: {confidence}", f"Trend: {trend_strength:+.2f}%"]),
                    ("Risk", [f"Sharpe: {risk_metrics['sharpe_ratio']:.2f}", f"Max Drawdown: {risk_metrics['max_drawdown']:.2f}%",
                               f"VaR 95%: {risk_metrics['var_95']:.2f}%", f"Volatility: {risk_metrics['volatility']:.2f}%"]),
                    ("Technicals", [f"Price: {curr}{last_p:.2f}", f"RSI: {data['RSI'].iloc[-1]:.2f}",
                                    f"SMA 50: {curr}{data['SMA_50'].iloc[-1]:.2f}", f"SMA 200: {curr}{data['SMA_200'].iloc[-1]:.2f}"])
                ]
                for title, items in sections:
                    pdf.set_font("Helvetica", 'B', 13)
                    pdf.cell(0, 10, title, ln=True)
                    pdf.set_font("Helvetica", size=10)
                    for item in items:
                        pdf.cell(0, 7, f"  {item}", ln=True)
                    pdf.ln(3)
                pdf.set_font("Helvetica", 'B', 13)
                pdf.cell(0, 10, "Forecast (15 Days)", ln=True)
                pdf.set_font("Courier", size=9)
                for lbl, w in [("Date", 50), ("Price", 50), ("Change %", 50)]:
                    pdf.cell(w, 6, lbl, border=1)
                pdf.ln()
                for i in range(min(15, len(f_dates))):
                    chg = (f_prices[i][0] - last_p) / last_p * 100
                    pdf.cell(50, 6, f"{f_dates[i].date()}", border=1)
                    pdf.cell(50, 6, f"{curr}{f_prices[i][0]:.2f}", border=1)
                    pdf.cell(50, 6, f"{chg:+.2f}%", border=1, ln=True)
                pdf.ln(8)
                pdf.set_font("Helvetica", 'I', 8)
                pdf.multi_cell(0, 5, "Disclaimer: AI-generated for informational purposes only. Not financial advice.")
                return bytes(pdf.output())

            st.download_button("↓ Download PDF Report", data=make_pdf(),
                               file_name=f"AlphaForecaster_{s1}_{datetime.date.today()}.pdf",
                               mime="application/pdf", type="primary", use_container_width=True)

    # ── TAB 4: RISK ──
    with tabs[3]:
        st.markdown('<div class="section-label">Risk Assessment</div>', unsafe_allow_html=True)

        risk_score = 0
        risk_score += 3 if risk_metrics['volatility'] > 40 else 2 if risk_metrics['volatility'] > 25 else 1
        risk_score += 3 if risk_metrics['sharpe_ratio'] < 0 else 2 if risk_metrics['sharpe_ratio'] < 1 else 1
        risk_score += 3 if abs(risk_metrics['max_drawdown']) > 30 else 2 if abs(risk_metrics['max_drawdown']) > 15 else 1

        if risk_score >= 7:
            rl, rc, re = "High Risk", "risk-high", "●"
            msg_type = "warning"
            msg = "Consider reducing position size · Implement stop-loss orders · Diversify exposure · Monitor daily"
        elif risk_score >= 4:
            rl, rc, re = "Medium Risk", "risk-medium", "●"
            msg_type = "info"
            msg = "Maintain reasonable sizing · Set stop-loss levels · Rebalance regularly · Monitor weekly"
        else:
            rl, rc, re = "Low Risk", "risk-low", "●"
            msg_type = "success"
            msg = "Stable characteristics · Standard sizing acceptable · Continue regular monitoring · Suitable for long-term"

        st.markdown(f'<div class="risk-badge {rc}">{re}&nbsp;&nbsp;{rl}</div>', unsafe_allow_html=True)

        col_r1, col_r2, col_r3, col_r4 = st.columns(4)
        col_r1.metric("Sharpe Ratio", f"{risk_metrics['sharpe_ratio']:.2f}")
        col_r2.metric("Max Drawdown", f"{risk_metrics['max_drawdown']:.2f}%")
        col_r3.metric("VaR 95%", f"{risk_metrics['var_95']:.2f}%")
        col_r4.metric("Volatility", f"{risk_metrics['volatility']:.2f}%")

        st.markdown("<br>", unsafe_allow_html=True)

        col_d1, col_d2 = st.columns(2)
        with col_d1:
            returns = data['Close'].pct_change().dropna() * 100
            fig_dist = go.Figure()
            fig_dist.add_trace(go.Histogram(x=returns, nbinsx=60, name='Returns',
                                             marker=dict(color='rgba(148, 163, 184, 0.4)', line=dict(color='rgba(148, 163, 184, 0.8)', width=0.3))))
            apply_theme(fig_dist, height=360)
            fig_dist.update_layout(title=dict(text="Daily Returns Distribution", font=dict(size=11, color="#64748B")),
                                   xaxis_title="Return (%)", showlegend=False)
            st.plotly_chart(fig_dist, use_container_width=True)

        with col_d2:
            cumulative = (1 + data['Close'].pct_change()).cumprod()
            running_max = cumulative.cummax()
            drawdown = (cumulative - running_max) / running_max * 100
            fig_dd = go.Figure()
            fig_dd.add_trace(go.Scatter(x=data.index, y=drawdown, fill='tozeroy',
                                        fillcolor='rgba(225, 29, 72, 0.05)',
                                        line=dict(color='#E11D48', width=1.5), name='Drawdown'))
            apply_theme(fig_dd, height=360)
            fig_dd.update_layout(title=dict(text="Drawdown Analysis", font=dict(size=11, color="#64748B")),
                                 yaxis_title="Drawdown %", showlegend=False)
            st.plotly_chart(fig_dd, use_container_width=True)

        st.markdown('<div class="section-label">Recommendations</div>', unsafe_allow_html=True)
        getattr(st, msg_type)(msg)

    # ── TAB 5: PORTFOLIO ──
    with tabs[4]:
        st.markdown('<div class="section-label">Portfolio Tracker</div>', unsafe_allow_html=True)

        if portfolio_on and portfolio_stocks:
            portfolio_data = {}
            for stock in portfolio_stocks:
                st_ticker = f"{stock}.NS" if m1 == "NSE (India)" and not stock.endswith('.NS') else stock
                dp = load_data(st_ticker, "1 Year")
                if dp is not None:
                    portfolio_data[stock] = {
                        'data': dp,
                        'current': dp['Close'].iloc[-1],
                        'change_1d': ((dp['Close'].iloc[-1] - dp['Close'].iloc[-2]) / dp['Close'].iloc[-2] * 100),
                        'change_1m': ((dp['Close'].iloc[-1] - dp['Close'].iloc[-21]) / dp['Close'].iloc[-21] * 100) if len(dp) >= 21 else 0,
                        'change_ytd': ((dp['Close'].iloc[-1] - dp['Close'].iloc[0]) / dp['Close'].iloc[0] * 100)
                    }

            if portfolio_data:
                for stock, info in portfolio_data.items():
                    cp1, cp2, cp3, cp4 = st.columns([2, 2, 2, 2])
                    cp1.markdown(f'<div style="font-family:\'JetBrains Mono\',monospace;font-size:0.9rem;font-weight:500;color:var(--text-primary);padding-top:20px">{stock}</div>', unsafe_allow_html=True)
                    cp2.metric("Price", f"{curr}{info['current']:.2f}")
                    cp3.metric("1D", f"{info['change_1d']:+.2f}%")
                    cp4.metric("1M", f"{info['change_1m']:+.2f}%")
                    st.markdown('<hr style="margin:8px 0">', unsafe_allow_html=True)

                st.markdown('<div class="section-label" style="margin-top:24px">Relative Performance</div>', unsafe_allow_html=True)
                fig_port = go.Figure()
                colors_list = ['#0F172A', '#334155', '#475569', '#64748B', '#059669', '#F59E0B']
                for i, (stock, info) in enumerate(portfolio_data.items()):
                    norm = (info['data']['Close'] / info['data']['Close'].iloc[0]) * 100
                    fig_port.add_trace(go.Scatter(x=info['data'].index, y=norm, name=stock,
                                                  line=dict(color=colors_list[i % len(colors_list)], width=1.5)))
                apply_theme(fig_port, height=420)
                fig_port.update_layout(yaxis_title="Indexed (Base 100)")
                st.plotly_chart(fig_port, use_container_width=True)

                st.markdown('<div class="section-label">Correlation Matrix</div>', unsafe_allow_html=True)
                corr_df = pd.DataFrame({s: i['data']['Close'].pct_change() for s, i in portfolio_data.items()})
                corr = corr_df.corr()
                fig_corr = go.Figure(data=go.Heatmap(
                    z=corr.values, x=corr.columns, y=corr.columns,
                    colorscale=[[0, '#EF4444'], [0.5, '#FFFFFF'], [1, '#10B981']],
                    zmid=0, text=corr.values, texttemplate='%{text:.2f}',
                    textfont=dict(size=11, family="JetBrains Mono, monospace"),
                ))
                apply_theme(fig_corr, height=380)
                fig_corr.update_layout(title=dict(text="Correlation", font=dict(size=11, color="#64748B")))
                st.plotly_chart(fig_corr, use_container_width=True)
            else:
                st.info("Could not load data for the specified symbols.")
        else:
            st.info("Enable Portfolio Tracker in the sidebar and add symbols to begin.")

    # ── TAB 6: DOCS ──
    with tabs[5]:
        st.markdown('<div class="section-label">Documentation</div>', unsafe_allow_html=True)

        with st.expander("Model Architecture", expanded=True):
            st.markdown("""
**GRU (Gated Recurrent Unit)** — Default. Faster training with comparable accuracy to LSTM. Fewer parameters, less prone to overfitting on smaller datasets.

**Standard LSTM** — Two-layer LSTM with 50 units each. Good general-purpose architecture for most equities.

**Bidirectional LSTM** — Processes sequences in both temporal directions. Better long-term dependency capture at higher compute cost.

**Stacked LSTM** — Three layers (100→50→50 units). Best for high-volatility assets with complex non-linear patterns.

Training uses Adam optimizer, MSE loss, early stopping (patience=5), and dropout regularisation (0.2) to prevent overfitting.
            """)

        with st.expander("Technical Indicators"):
            st.markdown("""
**Moving Averages** — SMA 20/50/200 for trend identification. EMA 12/26 for MACD calculation.

**RSI (14)** — Momentum oscillator. Above 70 = overbought, below 30 = oversold. Use with other signals.

**MACD** — Difference between EMA 12 and EMA 26. Histogram shows momentum. Signal line crossovers indicate entries.

**Bollinger Bands (20, 2σ)** — Price outside bands suggests mean reversion. Contracting bands = low volatility breakout setup.

**Historical Volatility** — Annualised 20-day rolling standard deviation of log returns.
            """)

        with st.expander("Risk Metrics"):
            st.markdown("""
**Sharpe Ratio** — Risk-adjusted return (assumes 2% risk-free rate). Above 1.0 is acceptable; above 2.0 is strong.

**Maximum Drawdown** — Largest peak-to-trough decline in the period. Key measure of downside risk.

**Value at Risk (95%)** — Daily loss not expected to be exceeded 95% of trading days under normal conditions.

**Volatility** — Annualised standard deviation of daily returns. Used to size positions appropriately.
            """)

        with st.expander("Disclaimer"):
            st.markdown("""
⚠️ **For educational and informational purposes only.**

AI predictions are based on historical patterns. Past performance does not guarantee future results. Models cannot anticipate black swan events, earnings surprises, or macro regime changes.

Always conduct independent research and consult a licensed financial advisor before making investment decisions. Never invest more than you can afford to lose.

Data sourced from Yahoo Finance via yfinance. Subject to availability and accuracy limitations.
            """)

else:
    # ── WELCOME SCREEN ──
    st.markdown("""
    <div class="welcome-hero">
        <div class="eyebrow">◈ AlphaForecaster Pro</div>
        <h1>AI Financial<br>Intelligence</h1>
        <p>Enter a stock symbol in the sidebar to begin. Powered by deep learning, technical analysis, and real-time market data.</p>
        <div class="feature-grid">
            <div class="feature-item">
                <div class="icon">◈</div>
                <div class="name">AI Forecasting</div>
                <div class="desc">LSTM & GRU models trained on historical price data</div>
            </div>
            <div class="feature-item">
                <div class="icon">◎</div>
                <div class="name">Technical Analysis</div>
                <div class="desc">RSI, MACD, Bollinger Bands, moving averages</div>
            </div>
            <div class="feature-item">
                <div class="icon">△</div>
                <div class="name">Risk Dashboard</div>
                <div class="desc">Sharpe ratio, VaR, drawdown, volatility</div>
            </div>
            <div class="feature-item">
                <div class="icon">⊞</div>
                <div class="name">Portfolio Tracker</div>
                <div class="desc">Multi-stock comparison and correlation analysis</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ── FOOTER ──
st.markdown("""
<div class="app-footer">
    AlphaForecaster Pro · v2.0 · Powered by TensorFlow &amp; yfinance<br>
    <span style="color:var(--text-secondary)">For educational purposes only · Not financial advice</span>
</div>
""", unsafe_allow_html=True)

# ── AUTO-REFRESH ──
if live_update:
    import time
    time.sleep(10)
    st.rerun()