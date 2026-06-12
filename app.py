import os
import streamlit as st
import plotly.graph_objects as go
import pandas as pd

from data_loader import load_data
from risk_engine import compute_risk_table
from lookups import carrier_label, airport_label, CARRIER_NAMES, AIRPORT_NAMES


st.set_page_config(
    page_title="Runway",
    page_icon="✈",
    layout="wide",
    initial_sidebar_state="expanded",
)


# Design tokens used in both CSS and Plotly layouts
BG         = "#0A1628"
BG_CARD    = "#0F2040"
BG_CHART   = "#0D1B35"
BORDER     = "#1E3A5F"
ACCENT     = "#1E90FF"
ACCENT_DIM = "#1060B0"
TEXT       = "#E8F4FD"
TEXT_MUT   = "#7BA3C8"
DIV        = "rgba(30,144,255,0.15)"
C_HIGH     = "#FF6B6B"
C_MONITOR  = "#FBB03B"
C_OK       = "#4ADE80"
FONT_BODY  = "Inter, DM Sans, Helvetica Neue, sans-serif"
FONT_MONO  = "'Space Mono', 'JetBrains Mono', 'Courier New', monospace"


st.markdown(f"""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">

<style>

/* Base reset */
html, body, [data-testid="stApp"] {{
  background-color: {BG};
  font-family: {FONT_BODY};
  color: {TEXT};
}}

/* Dot grid texture */
[data-testid="stApp"] {{
  background-image: radial-gradient(circle, {BORDER} 1px, transparent 1px);
  background-size: 28px 28px;
}}

/* Hide Streamlit chrome: top header bar, footer, and main menu */
header[data-testid="stHeader"] {{
  display: none !important;
}}
#MainMenu {{
  display: none !important;
}}
footer {{
  display: none !important;
}}
[data-testid="stToolbar"] {{
  display: none !important;
}}

/* Fixed status bar */
#runway-statusbar {{
  position: fixed;
  top: 0; left: 0; right: 0;
  z-index: 9999;
  background: #050E1A;
  border-bottom: 1px solid {BORDER};
  padding: 5px 24px;
  font-family: {FONT_MONO};
  font-size: 0.68rem;
  color: {TEXT_MUT};
  letter-spacing: 0.06em;
  display: flex;
  gap: 2rem;
  align-items: center;
}}
#runway-statusbar .sb-accent {{ color: {ACCENT}; }}

/* Content offset below status bar */
.block-container {{
  padding-top: 3.5rem !important;
  padding-bottom: 3rem !important;
  max-width: 1200px;
}}

/* Sidebar */
[data-testid="stSidebar"] {{
  background-color: {BG_CARD} !important;
  border-right: 1px solid {BORDER} !important;
}}
[data-testid="stSidebar"] * {{
  color: {TEXT} !important;
}}
[data-testid="stSidebar"] .stCaption {{
  color: {TEXT_MUT} !important;
}}
[data-testid="stSidebar"] [data-baseweb="select"] > div {{
  background-color: #0A1628 !important;
  border: 1px solid {BORDER} !important;
  border-radius: 6px !important;
  color: {TEXT} !important;
  font-family: {FONT_BODY} !important;
}}
[data-testid="stSidebar"] label {{
  font-size: 0.72rem !important;
  letter-spacing: 0.07em !important;
  text-transform: uppercase !important;
  color: {TEXT_MUT} !important;
  font-weight: 500 !important;
}}
[data-testid="stSidebar"] .stButton > button {{
  background: {ACCENT} !important;
  color: #ffffff !important;
  border: none !important;
  border-radius: 6px !important;
  font-family: {FONT_MONO} !important;
  font-size: 0.8rem !important;
  letter-spacing: 0.08em !important;
  font-weight: 700 !important;
  padding: 0.6rem 1rem !important;
  width: 100% !important;
  transition: background 0.15s;
}}
[data-testid="stSidebar"] .stButton > button:hover {{
  background: {ACCENT_DIM} !important;
}}

/* Animated airplane */
@keyframes float {{
  0%   {{ transform: translateY(0px); }}
  50%  {{ transform: translateY(-4px); }}
  100% {{ transform: translateY(0px); }}
}}
.plane-icon {{
  display: inline-block;
  animation: float 3s ease-in-out infinite;
  font-size: 1.4rem;
  margin-right: 8px;
}}

/* KPI cards */
[data-testid="metric-container"] {{
  background: {BG_CARD} !important;
  border: 1px solid {BORDER} !important;
  border-radius: 10px !important;
  padding: 1.1rem 1.3rem !important;
}}
[data-testid="stMetricValue"] {{
  font-family: {FONT_MONO} !important;
  font-size: 2.1rem !important;
  font-weight: 700 !important;
  color: {ACCENT} !important;
}}
[data-testid="stMetricLabel"] {{
  font-size: 0.68rem !important;
  color: {TEXT_MUT} !important;
  font-weight: 500 !important;
  letter-spacing: 0.1em !important;
  text-transform: uppercase !important;
}}

/* Section headings */
h1, h2, h3 {{
  font-family: {FONT_BODY} !important;
  color: {TEXT} !important;
}}
h2 {{
  font-size: 0.8rem !important;
  font-weight: 600 !important;
  letter-spacing: 0.12em !important;
  text-transform: uppercase !important;
  color: {TEXT_MUT} !important;
  margin-bottom: 0.75rem !important;
}}
.stCaption {{
  color: {TEXT_MUT} !important;
}}

/* Monospace helpers */
.mono {{
  font-family: {FONT_MONO};
  font-size: 0.95em;
  color: {TEXT};
  letter-spacing: 0.04em;
}}
.airport-code {{
  font-family: {FONT_MONO};
  font-size: 1.05em;
  font-weight: 700;
  color: {ACCENT};
  letter-spacing: 0.06em;
}}

/* Section divider */
.rw-divider {{
  height: 1px;
  background: {DIV};
  margin: 1.75rem 0;
  border: none;
}}

/* Risk badges: outlined pill in monospace */
.badge-high {{
  font-family: {FONT_MONO};
  font-size: 0.7rem;
  color: {C_HIGH};
  border: 1px solid {C_HIGH};
  border-radius: 4px;
  padding: 2px 8px;
  letter-spacing: 0.08em;
  white-space: nowrap;
}}
.badge-monitor {{
  font-family: {FONT_MONO};
  font-size: 0.7rem;
  color: {C_MONITOR};
  border: 1px solid {C_MONITOR};
  border-radius: 4px;
  padding: 2px 8px;
  letter-spacing: 0.08em;
  white-space: nowrap;
}}
.badge-ok {{
  font-family: {FONT_MONO};
  font-size: 0.7rem;
  color: {C_OK};
  border: 1px solid {C_OK};
  border-radius: 4px;
  padding: 2px 8px;
  letter-spacing: 0.08em;
  white-space: nowrap;
}}

/* Watchlist table */
.runway-table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 0.875rem;
}}
.runway-table th {{
  background: #07111F;
  color: {TEXT_MUT};
  font-family: {FONT_MONO};
  font-size: 0.65rem;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  padding: 0.65rem 0.9rem;
  text-align: left;
  border-bottom: 1px solid {BORDER};
  font-weight: 400;
}}
.runway-table td {{
  padding: 0.55rem 0.9rem;
  border-bottom: 1px solid rgba(30,58,95,0.5);
  color: {TEXT};
  vertical-align: middle;
}}
.runway-table td.mono-cell {{
  font-family: {FONT_MONO};
  font-size: 0.82rem;
  color: {TEXT_MUT};
}}
.runway-table tr:hover td {{
  background: rgba(30,144,255,0.05);
}}

/* Drill-down hero finding */
.finding-hero {{
  background: {BG_CARD};
  border: 1px solid {BORDER};
  border-radius: 12px;
  padding: 2rem 2.5rem;
  margin-top: 1rem;
  text-align: center;
}}
.finding-hero .pct {{
  font-family: {FONT_MONO};
  font-size: 4rem;
  font-weight: 700;
  line-height: 1;
  margin-bottom: 0.4rem;
}}
.finding-hero .verdict {{
  font-size: 1rem;
  font-weight: 600;
  color: {TEXT};
  margin-bottom: 0.3rem;
}}
.finding-hero .sub {{
  font-size: 0.85rem;
  color: {TEXT_MUT};
}}
.finding-actionable {{ color: {C_HIGH}; }}
.finding-external   {{ color: {ACCENT}; }}

/* Info/warning boxes */
[data-testid="stInfo"], [data-testid="stWarning"] {{
  background: {BG_CARD} !important;
  border-color: {BORDER} !important;
  color: {TEXT} !important;
  border-radius: 8px !important;
}}

/* Selectboxes in main area */
[data-baseweb="select"] > div {{
  background-color: {BG_CARD} !important;
  border: 1px solid {BORDER} !important;
  color: {TEXT} !important;
}}
[data-baseweb="popover"] {{
  background-color: {BG_CARD} !important;
  border: 1px solid {BORDER} !important;
}}
[data-baseweb="menu"] li {{
  background: {BG_CARD} !important;
  color: {TEXT} !important;
}}
[data-baseweb="menu"] li:hover {{
  background: {BG} !important;
}}

</style>

<div id="runway-statusbar">
  <span class="sb-accent">RUNWAY</span>&nbsp;v1.0
  &nbsp;&nbsp;DATA: BTS ON-TIME PERFORMANCE
  &nbsp;&nbsp;PERIOD: <span class="sb-accent">JAN&ndash;JUN 2024</span>
  &nbsp;&nbsp;CARRIER DELAY ANALYSIS
</div>
""", unsafe_allow_html=True)


DATA_DIR = os.path.dirname(__file__)
df = load_data(DATA_DIR)


with st.sidebar:
    st.markdown(f"""
    <div style="padding: 0.5rem 0 0.25rem; display: flex; align-items: center;">
      <span class="plane-icon">✈</span>
      <div>
        <span style="font-family:{FONT_MONO}; font-size:1.1rem; font-weight:700;
                     color:{ACCENT}; letter-spacing:0.08em;">RUNWAY</span>
        <div style="font-size:0.7rem; color:{TEXT_MUT}; margin-top:2px;
                    font-family:{FONT_MONO}; letter-spacing:0.05em;">
          CONTROLLABLE DELAY RISK
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    all_carriers = sorted(df["carrier"].unique())
    carrier = st.selectbox(
        "Carrier",
        options=all_carriers,
        format_func=carrier_label,
    )

    carrier_origins = sorted(df[df["carrier"] == carrier]["origin"].unique())
    origin = st.selectbox(
        "Origin airport",
        options=carrier_origins,
        format_func=airport_label,
    )

    st.write("")
    analyze = st.button("ANALYZE ROUTES", type="primary", use_container_width=True)

    st.divider()
    st.markdown(f"""
    <div style="font-size:0.72rem; color:{TEXT_MUT}; line-height:1.6;">
      <div style="color:{TEXT}; font-weight:600; margin-bottom:4px; font-size:0.72rem;
                  letter-spacing:0.08em; text-transform:uppercase;">Risk score</div>
      Carrier delay rate x avg carrier delay minutes per flight.<br><br>
      Flags set at the <span style="color:{C_HIGH};">75th percentile</span> (High Risk)
      and <span style="color:{C_MONITOR};">50th percentile</span> (Monitor)
      within the selected carrier and origin.
    </div>
    """, unsafe_allow_html=True)


carrier_name = CARRIER_NAMES.get(carrier, carrier)
origin_city  = AIRPORT_NAMES.get(origin, origin)

st.markdown(f"""
<div style="margin-bottom: 0.25rem;">
  <span style="font-size:1.5rem; font-weight:700; color:{TEXT};">{carrier_name}</span>
  <span style="color:{TEXT_MUT}; margin:0 0.5rem;">·</span>
  <span class="airport-code">{origin}</span>
  <span style="color:{TEXT_MUT}; margin:0 0.5rem; font-size:0.9rem;">DEPARTURES</span>
</div>
<div style="font-size:0.8rem; color:{TEXT_MUT}; font-family:{FONT_MONO}; letter-spacing:0.04em;">
  {origin_city.upper()}
</div>
""", unsafe_allow_html=True)

if not analyze:
    st.markdown("<div class='rw-divider'></div>", unsafe_allow_html=True)
    st.info("Select a carrier and origin airport in the sidebar, then click ANALYZE ROUTES.")
    st.stop()


risk = compute_risk_table(df, carrier, origin)

if risk.empty:
    st.warning("No flights found for this combination.")
    st.stop()


n_routes      = len(risk)
n_high        = (risk["flag"] == "HIGH RISK").sum()
n_monitor     = (risk["flag"] == "MONITOR").sum()
total_flights = int(risk["total_flights"].sum())

k1, k2, k3, k4 = st.columns(4)
k1.metric("Routes analysed", n_routes)
k2.metric("Total flights", f"{total_flights:,}")
k3.metric("High risk", n_high)
k4.metric("Monitor", n_monitor)

st.markdown("<div class='rw-divider'></div>", unsafe_allow_html=True)


st.markdown("## Top 10 riskiest routes")

top10 = risk.head(10).copy()

CHART_FLAG_COLORS = {
    "HIGH RISK": C_HIGH,
    "MONITOR":   C_MONITOR,
    "OK":        C_OK,
}

fig = go.Figure()
for flag_val, color in CHART_FLAG_COLORS.items():
    sub = top10[top10["flag"] == flag_val]
    if sub.empty:
        continue
    fig.add_trace(go.Bar(
        y=sub["route"],
        x=sub["composite_score"],
        orientation="h",
        name=flag_val,
        marker=dict(color=color, opacity=0.85, line=dict(color=color, width=1)),
        text=sub["composite_score"].map("{:.3f}".format),
        textposition="outside",
        textfont=dict(family=FONT_MONO, size=11, color=TEXT_MUT),
        hovertemplate="<b>%{y}</b><br>Risk score: %{x:.3f}<extra></extra>",
    ))

fig.update_layout(
    height=max(320, len(top10) * 46),
    margin=dict(l=0, r=60, t=8, b=8),
    plot_bgcolor=BG_CHART,
    paper_bgcolor="rgba(0,0,0,0)",
    xaxis=dict(
        title=dict(text="COMPOSITE RISK SCORE", font=dict(family=FONT_MONO, size=10, color=TEXT_MUT)),
        gridcolor=BORDER,
        zeroline=False,
        tickfont=dict(family=FONT_MONO, size=10, color=TEXT_MUT),
        color=TEXT_MUT,
    ),
    yaxis=dict(
        autorange="reversed",
        tickfont=dict(family=FONT_MONO, size=12, color=TEXT),
        color=TEXT_MUT,
        gridcolor="rgba(0,0,0,0)",
    ),
    legend=dict(
        orientation="h",
        yanchor="bottom", y=1.03,
        xanchor="left", x=0,
        font=dict(family=FONT_MONO, size=10, color=TEXT_MUT),
        bgcolor="rgba(0,0,0,0)",
    ),
    barmode="stack",
    font=dict(family=FONT_BODY, color=TEXT),
)
st.plotly_chart(fig, use_container_width=True)

st.markdown("<div class='rw-divider'></div>", unsafe_allow_html=True)


st.markdown("## Full route watchlist")

BADGE = {
    "HIGH RISK": '<span class="badge-high">[ HIGH RISK ]</span>',
    "MONITOR":   '<span class="badge-monitor">[ MONITOR ]</span>',
    "OK":        '<span class="badge-ok">[ OK ]</span>',
}

display = risk[
    ["flag", "route", "total_flights", "carrier_delay_rate",
     "avg_carrier_delay", "composite_score"]
].copy()

display["flag"]               = display["flag"].map(BADGE)
display["route"]              = display["route"].apply(
    lambda r: f'<span class="mono">{r}</span>')
display["total_flights"]      = display["total_flights"].apply(
    lambda v: f'<span class="mono-cell">{v:,}</span>')
display["carrier_delay_rate"] = display["carrier_delay_rate"].apply(
    lambda v: f'<span class="mono-cell">{v:.1%}</span>')
display["avg_carrier_delay"]  = display["avg_carrier_delay"].apply(
    lambda v: f'<span class="mono-cell">{v:.1f}</span>')
display["composite_score"]    = display["composite_score"].apply(
    lambda v: f'<span class="mono-cell">{v:.3f}</span>')

display.columns = [
    "Status", "Route", "Flights",
    "Carrier Delay Rate", "Avg Delay (min)", "Risk Score"
]

table_html = (
    display.to_html(escape=False, index=False)
    .replace('<table ', '<table class="runway-table" ')
)
st.markdown(table_html, unsafe_allow_html=True)

st.markdown("<div class='rw-divider'></div>", unsafe_allow_html=True)


st.markdown("## Route drill-down")
st.markdown(
    f'<div style="font-size:0.8rem; color:{TEXT_MUT}; margin-bottom:1rem;">'
    "Select a route to see what is driving delays and whether it falls within the carrier's control."
    "</div>",
    unsafe_allow_html=True,
)

selected_route = st.selectbox(
    "route",
    options=risk["route"].tolist(),
    label_visibility="collapsed",
)

row = risk[risk["route"] == selected_route].iloc[0]

breakdown = pd.DataFrame({
    "Cause": ["Carrier", "Weather", "NAS / Air Traffic", "Late Aircraft"],
    "Avg min per flight": [
        row["avg_carrier_delay"],
        row["avg_weather_delay"],
        row["avg_nas_delay"],
        row["avg_late_aircraft_delay"],
    ],
})

CAUSE_COLORS = {
    "Carrier":            C_HIGH,
    "Weather":            "#60A5FA",
    "NAS / Air Traffic":  "#A78BFA",
    "Late Aircraft":      C_MONITOR,
}

fig2 = go.Figure()
for _, r in breakdown.iterrows():
    fig2.add_trace(go.Bar(
        x=[r["Cause"]],
        y=[r["Avg min per flight"]],
        name=r["Cause"],
        marker=dict(
            color=CAUSE_COLORS[r["Cause"]],
            opacity=0.85,
            line=dict(color=CAUSE_COLORS[r["Cause"]], width=1),
        ),
        text=[f"{r['Avg min per flight']:.1f}"],
        textposition="outside",
        textfont=dict(family=FONT_MONO, size=11, color=TEXT_MUT),
        hovertemplate=f"<b>{r['Cause']}</b><br>%{{y:.1f}} min per flight<extra></extra>",
    ))

fig2.update_layout(
    height=300,
    margin=dict(l=0, r=0, t=8, b=8),
    plot_bgcolor=BG_CHART,
    paper_bgcolor="rgba(0,0,0,0)",
    xaxis=dict(
        tickfont=dict(family=FONT_MONO, size=11, color=TEXT),
        color=TEXT_MUT,
        gridcolor="rgba(0,0,0,0)",
    ),
    yaxis=dict(
        title=dict(text="AVG MIN PER FLIGHT", font=dict(family=FONT_MONO, size=10, color=TEXT_MUT)),
        gridcolor=BORDER,
        zeroline=False,
        tickfont=dict(family=FONT_MONO, size=10, color=TEXT_MUT),
        color=TEXT_MUT,
    ),
    showlegend=False,
    font=dict(family=FONT_BODY, color=TEXT),
)
st.plotly_chart(fig2, use_container_width=True)


total_delay = (
    row["avg_carrier_delay"] + row["avg_weather_delay"]
    + row["avg_nas_delay"] + row["avg_late_aircraft_delay"] + 1e-9
)
actionability = row["avg_carrier_delay"] / total_delay

if actionability >= 0.5:
    hero_color   = "finding-actionable"
    verdict_text = "Carrier controlled problem"
    sub_text     = (
        f"<strong>{actionability:.0%}</strong> of all delay minutes on "
        f"<span class='mono'>{selected_route}</span> are caused by the carrier. "
        "Internal operations improvements can directly reduce this number."
    )
else:
    hero_color   = "finding-external"
    verdict_text = "Primarily external factors"
    sub_text     = (
        f"Only <strong>{actionability:.0%}</strong> of delay minutes on "
        f"<span class='mono'>{selected_route}</span> are carrier driven. "
        "Weather and ATC account for the majority, leaving limited scope for airline intervention."
    )

st.markdown(f"""
<div class="finding-hero">
  <div class="pct {hero_color}">{actionability:.0%}</div>
  <div class="verdict">{verdict_text}</div>
  <div class="sub">{sub_text}</div>
</div>
""", unsafe_allow_html=True)
