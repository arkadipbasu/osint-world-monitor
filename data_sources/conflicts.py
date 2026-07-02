"""
GDELT Project — free, keyless, global news-derived event data.
We use the GDELT GEO 2.0 API, which returns geotagged clusters of recent
news coverage matching a query as GeoJSON, as a proxy for where
conflict/unrest-related reporting is concentrated right now.
Docs: https://blog.gdeltproject.org/gdelt-geo-2-0-api-debuts/
"""
import pandas as pd
import streamlit as st

from utils.http import safe_get
import config

GEO_URL = "https://api.gdeltproject.org/api/v2/geo/geo"

CONFLICT_QUERY = (
    '(conflict OR "armed clash" OR airstrike OR shelling OR offensive '
    'OR insurgency OR militia OR "border clash" OR protest OR unrest '
    'OR coup OR "civil unrest") sourcelang:eng'
)


@st.cache_data(ttl=config.TTL_CONFLICT_EVENTS, show_spinner=False)
def fetch_conflict_events(timespan="24h"):
    """
    Returns (DataFrame, error_or_None). DataFrame columns:
    lat, lon, name, count, html_url
    """
    params = {
        "query": CONFLICT_QUERY,
        "format": "GeoJSON",
        "timespan": timespan,
    }
    resp, err = safe_get(GEO_URL, params=params, timeout=20)
    if err:
        return pd.DataFrame(), f"GDELT conflict layer unavailable: {err}"

    try:
        geo = resp.json()
    except ValueError:
        return pd.DataFrame(), "GDELT: bad response format"

    rows = []
    for feat in geo.get("features", []):
        geom = feat.get("geometry", {})
        props = feat.get("properties", {})
        coords = geom.get("coordinates")
        if not coords or geom.get("type") != "Point":
            continue
        rows.append({
            "lon": coords[0],
            "lat": coords[1],
            "name": props.get("name", "Unknown"),
            "count": props.get("count", 1),
            "html_url": (props.get("html") or ""),
        })

    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.sort_values("count", ascending=False)
    return df, None
