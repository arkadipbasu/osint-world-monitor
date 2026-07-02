"""
US National Weather Service alerts — free, keyless, JSON-LD API.
Coverage is US-only (NWS mandate), which is a known limitation of the
free tier of this layer; documented in the UI rather than hidden.
Docs: https://www.weather.gov/documentation/services-web-api
"""
import pandas as pd
import streamlit as st

from utils.http import safe_get
import config

ALERTS_URL = "https://api.weather.gov/alerts/active"


@st.cache_data(ttl=config.TTL_WEATHER_ALERTS, show_spinner=False)
def fetch_weather_alerts(severity_min=("Severe", "Extreme")):
    """
    Returns (DataFrame, error_or_None). DataFrame columns:
    lat, lon, event, severity, headline, area_desc
    """
    resp, err = safe_get(ALERTS_URL, headers={"Accept": "application/geo+json"})
    if err:
        return pd.DataFrame(), f"NWS alerts unavailable: {err}"

    try:
        data = resp.json()
    except ValueError:
        return pd.DataFrame(), "NWS: bad response format"

    rows = []
    for feat in data.get("features", []):
        props = feat.get("properties", {})
        geom = feat.get("geometry")
        if not geom or geom.get("type") not in ("Point", "Polygon"):
            continue
        severity = props.get("severity", "Unknown")
        if severity_min and severity not in severity_min:
            continue
        # For polygons, use centroid approximation (average of ring points)
        if geom["type"] == "Point":
            lon, lat = geom["coordinates"]
        else:
            ring = geom["coordinates"][0]
            lon = sum(p[0] for p in ring) / len(ring)
            lat = sum(p[1] for p in ring) / len(ring)
        rows.append({
            "lat": lat,
            "lon": lon,
            "event": props.get("event", "Alert"),
            "severity": severity,
            "headline": props.get("headline", ""),
            "area_desc": props.get("areaDesc", ""),
        })

    return pd.DataFrame(rows), None
