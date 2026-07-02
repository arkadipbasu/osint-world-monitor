"""
NASA FIRMS (Fire Information for Resource Management System) — free but
requires a personal MAP_KEY (instant, free signup at
https://firms.modaps.eosdis.gov/api/). Stored in st.secrets["FIRMS_MAP_KEY"]
or entered by the user in the sidebar. Layer degrades gracefully with
guidance if no key is present, rather than crashing the dashboard.
"""
import io
import pandas as pd
import streamlit as st

from utils.http import safe_get
import config

BASE_URL = "https://firms.modaps.eosdis.gov/api/area/csv"


@st.cache_data(ttl=config.TTL_FIRES, show_spinner=False)
def fetch_fires(map_key: str, source: str = "VIIRS_SNPP_NRT", day_range: int = 1):
    """
    Returns (DataFrame, error_or_None). DataFrame columns:
    lat, lon, brightness, confidence, acq_date, frp (fire radiative power)
    """
    if not map_key:
        return pd.DataFrame(), "No NASA FIRMS MAP_KEY configured (free at firms.modaps.eosdis.gov/api/)"

    # world extent
    url = f"{BASE_URL}/{map_key}/{source}/world/{day_range}"
    resp, err = safe_get(url)
    if err:
        return pd.DataFrame(), f"NASA FIRMS unavailable: {err}"

    text = resp.text.strip()
    if not text or text.lower().startswith("invalid"):
        return pd.DataFrame(), "NASA FIRMS: invalid MAP_KEY or no data"

    try:
        df = pd.read_csv(io.StringIO(text))
    except Exception as e:
        return pd.DataFrame(), f"NASA FIRMS: could not parse response ({e})"

    if df.empty:
        return df, None

    df = df.rename(columns={"latitude": "lat", "longitude": "lon"})
    keep = [c for c in ["lat", "lon", "brightness", "bright_ti4", "confidence",
                         "acq_date", "acq_time", "frp"] if c in df.columns]
    df = df[keep].dropna(subset=["lat", "lon"])
    return df, None
