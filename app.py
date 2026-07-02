"""
World Monitor OSS — open-source OSINT situational-awareness dashboard.
Built entirely on free / keyless public APIs. Designed for one-click
deployment on Streamlit Community Cloud.

Run locally:
    streamlit run app.py
"""
import time
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_folium import st_folium

import config
from utils.mapbuilder import (
    new_map, add_conflicts, add_earthquakes, add_fires, add_flights,
    add_weather_alerts, add_volcanoes, add_chokepoints,
)
from data_sources.earthquakes import fetch_earthquakes
from data_sources.fires import fetch_fires
from data_sources.flights import fetch_flights
from data_sources.conflicts import fetch_conflict_events
from data_sources.news import fetch_news
from data_sources.weather import fetch_weather_alerts
from data_sources.volcanoes import fetch_volcanoes
from data_sources.instability import fetch_instability_index

st.set_page_config(
    page_title=config.APP_TITLE,
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Styling
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    #MainMenu, footer {visibility: hidden;}
    .block-container {padding-top: 1.2rem; padding-bottom: 1rem; max-width: 1600px;}
    h1, h2, h3 {font-family: 'JetBrains Mono', 'Courier New', monospace; letter-spacing: -0.5px;}
    .status-pill {
        display: inline-block; padding: 2px 10px; border-radius: 12px;
        font-size: 0.72rem; font-weight: 600; margin-right: 6px;
    }
    .pill-live {background: rgba(0,217,163,0.15); color: #00d9a3; border: 1px solid #00d9a3;}
    .pill-warn {background: rgba(255,176,32,0.15); color: #ffb020; border: 1px solid #ffb020;}
    .source-note {color: #7d8494; font-size: 0.75rem;}
    div[data-testid="stMetricValue"] {font-size: 1.6rem;}
    .stTabs [data-baseweb="tab"] {font-family: monospace;}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Sidebar — layer controls & settings
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown(f"## 🌐 {config.APP_TITLE}")
    st.caption(config.APP_TAGLINE)
    st.write("arkadipbasu.github.io")
    st.markdown("---")

    st.markdown("### Map Layers")
    active_layers = {}
    for group in config.LAYER_GROUPS:
        st.markdown(f"**{group}**")
        for key, meta in config.LAYERS.items():
            if meta["group"] == group:
                active_layers[key] = st.checkbox(
                    meta["label"], value=meta["default_on"], key=f"layer_{key}"
                )

    st.markdown("---")
    st.markdown("### Settings")
    min_mag = st.slider("Min earthquake magnitude", 2.5, 7.0, 3.5, 0.5)
    mil_only = st.checkbox("Flights: military-flagged only", value=True)

    firms_key = st.secrets.get("FIRMS_MAP_KEY", "") if hasattr(st, "secrets") else ""
    if not firms_key:
        firms_key = st.text_input(
            "NASA FIRMS MAP_KEY (optional, for 🔥 layer)",
            type="password",
            help="Free instant key: https://firms.modaps.eosdis.gov/api/",
        )

    st.markdown("---")
    if st.button("🔄 Refresh all data now", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.markdown(
        '<span class="source-note">Sources: USGS · NASA FIRMS · OpenSky · GDELT · '
        'NWS · Smithsonian GVP · public RSS. All free & keyless except FIRMS.</span>',
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
h1, h2 = st.columns([3, 1])
with h1:
    st.markdown(f"# 🌐 {config.APP_TITLE}")
with h2:
    st.markdown(
        f"<div style='text-align:right; padding-top:18px;'>"
        f"<span class='status-pill pill-live'>● LIVE</span>"
        f"<span class='source-note'>{time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}</span>"
        f"</div>", unsafe_allow_html=True
    )

# ---------------------------------------------------------------------------
# Fetch data for active layers only (avoid unnecessary API calls)
# ---------------------------------------------------------------------------
errors = []
layer_data = {}

if active_layers.get("conflicts"):
    df, err = fetch_conflict_events()
    layer_data["conflicts"] = df
    if err: errors.append(err)

if active_layers.get("earthquakes"):
    df, err = fetch_earthquakes(min_magnitude=min_mag)
    layer_data["earthquakes"] = df
    if err: errors.append(err)

if active_layers.get("fires"):
    df, err = fetch_fires(firms_key)
    layer_data["fires"] = df
    if err: errors.append(err)

if active_layers.get("flights_mil"):
    df, err = fetch_flights(military_only=mil_only)
    layer_data["flights_mil"] = df
    if err: errors.append(err)

if active_layers.get("weather_alerts"):
    df, err = fetch_weather_alerts()
    layer_data["weather_alerts"] = df
    if err: errors.append(err)

if active_layers.get("volcanoes"):
    df, err = fetch_volcanoes()
    layer_data["volcanoes"] = df
    if err: errors.append(err)

# ---------------------------------------------------------------------------
# Top metrics strip
# ---------------------------------------------------------------------------
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Conflict/unrest signals (24h)", len(layer_data.get("conflicts", pd.DataFrame())))
m2.metric(f"Earthquakes ≥M{min_mag}", len(layer_data.get("earthquakes", pd.DataFrame())))
m3.metric("Active fire detections", len(layer_data.get("fires", pd.DataFrame())))
m4.metric("Flagged military aircraft", len(layer_data.get("flights_mil", pd.DataFrame())))
m5.metric("Severe weather alerts", len(layer_data.get("weather_alerts", pd.DataFrame())))

if errors:
    with st.expander(f"⚠️ {len(errors)} source(s) degraded — click for details", expanded=False):
        for e in errors:
            st.markdown(f"- {e}")

st.markdown("---")

# ---------------------------------------------------------------------------
# Tabs: Map / Instability Index / News Feed
# ---------------------------------------------------------------------------
tab_map, tab_risk, tab_news = st.tabs(["🗺️ Global Map", "📊 Country Instability Index", "📰 Live News Feed"])

with tab_map:
    fmap = new_map()
    if active_layers.get("conflicts"):
        add_conflicts(fmap, layer_data.get("conflicts", pd.DataFrame()))
    if active_layers.get("earthquakes"):
        add_earthquakes(fmap, layer_data.get("earthquakes", pd.DataFrame()))
    if active_layers.get("fires"):
        add_fires(fmap, layer_data.get("fires", pd.DataFrame()))
    if active_layers.get("flights_mil"):
        add_flights(fmap, layer_data.get("flights_mil", pd.DataFrame()))
    if active_layers.get("weather_alerts"):
        add_weather_alerts(fmap, layer_data.get("weather_alerts", pd.DataFrame()))
    if active_layers.get("volcanoes"):
        add_volcanoes(fmap, layer_data.get("volcanoes", pd.DataFrame()))
    if active_layers.get("chokepoints"):
        add_chokepoints(fmap, config.MARITIME_CHOKEPOINTS)

    import folium
    folium.LayerControl(collapsed=False).add_to(fmap)
    st_folium(fmap, width=None, height=620, returned_objects=[])

with tab_risk:
    st.markdown("#### Country Instability Index (heuristic)")
    st.caption(
        "Composite of 24h GDELT news volume + sentiment for a fixed watchlist. "
        "This is a transparent heuristic, not a validated risk model — treat as a "
        "conversation starter, not ground truth."
    )
    with st.spinner("Scoring watchlist countries from live news signal..."):
        risk_df, risk_err = fetch_instability_index()
    if risk_err:
        st.warning(risk_err)
    if not risk_df.empty:
        fig = px.bar(
            risk_df, x="score", y="country", orientation="h",
            color="score", color_continuous_scale=["#00d9a3", "#ffb020", "#ff4d4d"],
            labels={"score": "Instability score (0-100)", "country": ""},
            height=520,
        )
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font_color="#e6e9ef", yaxis={"categoryorder": "total ascending"},
            coloraxis_showscale=False, margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig, use_container_width=True)
        with st.expander("Raw scoring data"):
            st.dataframe(risk_df, use_container_width=True, hide_index=True)
    else:
        st.info("No instability data available right now.")

with tab_news:
    st.markdown("#### Aggregated Headlines")
    news_df, news_err = fetch_news()
    if news_err:
        st.caption(f"⚠️ {news_err}")
    if not news_df.empty:
        sources = ["All"] + sorted(news_df["source"].unique().tolist())
        pick = st.selectbox("Filter by source", sources)
        view = news_df if pick == "All" else news_df[news_df["source"] == pick]
        for _, row in view.head(60).iterrows():
            st.markdown(
                f"**[{row['title']}]({row['link']})**  \n"
                f"<span class='source-note'>{row['source']} · {row['published']}</span>",
                unsafe_allow_html=True,
            )
            st.markdown("---")
    else:
        st.info("No news items available right now.")

st.markdown(
    "<div class='source-note' style='margin-top:1rem;'>"
    "World Monitor OSS is an independent open-source project inspired by worldmonitor.app, "
    "built entirely on free public data sources (USGS, NASA FIRMS, OpenSky Network, GDELT Project, "
    "NWS, Smithsonian GVP, public RSS feeds). Not affiliated with worldmonitor.app. "
    "Data is provided as-is for situational awareness, not for operational or life-safety decisions."
    "</div>", unsafe_allow_html=True,
)
