"""
USGS Earthquake Hazards Program — free, keyless, GeoJSON.
Docs: https://earthquake.usgs.gov/earthquake/feed/v1.0/geojson.php
"""
import pandas as pd
import streamlit as st

from utils.http import safe_get
import config

FEED_URL = "https://earthquake.usgs.gov/earthquake/feed/v1.0/summary/2.5_day.geojson"


@st.cache_data(ttl=config.TTL_EARTHQUAKES, show_spinner=False)
def fetch_earthquakes(min_magnitude: float = 2.5):
    """Returns (DataFrame, error_or_None). DataFrame columns:
    lat, lon, mag, place, time, depth_km, url
    """
    resp, err = safe_get(FEED_URL)
    if err:
        return pd.DataFrame(), f"USGS earthquakes unavailable: {err}"

    try:
        features = resp.json().get("features", [])
    except ValueError:
        return pd.DataFrame(), "USGS earthquakes: bad response format"

    rows = []
    for f in features:
        props = f.get("properties", {})
        geom = f.get("geometry", {})
        coords = geom.get("coordinates", [None, None, None])
        mag = props.get("mag")
        if mag is None or mag < min_magnitude:
            continue
        rows.append({
            "lat": coords[1],
            "lon": coords[0],
            "depth_km": coords[2],
            "mag": mag,
            "place": props.get("place", "Unknown location"),
            "time": pd.to_datetime(props.get("time"), unit="ms", errors="coerce"),
            "url": props.get("url"),
        })

    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.dropna(subset=["lat", "lon"]).sort_values("mag", ascending=False)
    return df, None
