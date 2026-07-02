"""
OpenSky Network — free, keyless (anonymous) access to ADS-B state vectors,
strictly rate limited (~400s between anonymous calls recommended). We cache
aggressively and identify likely-military aircraft heuristically via ICAO24
hex ranges is unreliable without a paid enrichment source, so instead we
flag aircraft with military-style callsign prefixes (a common OSINT proxy
used by hobbyist trackers), clearly labeled as a heuristic, not ground truth.
"""
import pandas as pd
import streamlit as st

from utils.http import safe_get
import config

STATES_URL = "https://opensky-network.org/api/states/all"

# Common military / government callsign prefixes used as a heuristic flag.
# This is NOT authoritative — real OSINT platforms cross-reference ICAO24
# hex-range databases. We label results accordingly in the UI.
MIL_PREFIXES = (
    "RCH", "REACH", "CNV", "NATO", "IAM", "FORTE", "AF1", "AF2", "SAM",
    "AME", "GAF", "FAF", "RRR", "CFC", "HKY", "DUKE", "TART", "COBRA",
)


@st.cache_data(ttl=config.TTL_FLIGHTS, show_spinner=False)
def fetch_flights(bbox=None, military_only=True):
    """
    Returns (DataFrame, error_or_None). DataFrame columns:
    icao24, callsign, origin_country, lat, lon, velocity, heading,
    altitude_m, is_likely_military
    """
    params = {}
    if bbox:
        # bbox = (lamin, lomin, lamax, lomax)
        params.update(dict(zip(["lamin", "lomin", "lamax", "lomax"], bbox)))

    resp, err = safe_get(STATES_URL, params=params, timeout=15)
    if err:
        return pd.DataFrame(), f"OpenSky unavailable (rate-limited or down): {err}"

    try:
        data = resp.json()
    except ValueError:
        return pd.DataFrame(), "OpenSky: bad response format"

    states = data.get("states") or []
    rows = []
    for s in states:
        callsign = (s[1] or "").strip()
        lat, lon = s[6], s[5]
        if lat is None or lon is None:
            continue
        is_mil = callsign.upper().startswith(MIL_PREFIXES)
        rows.append({
            "icao24": s[0],
            "callsign": callsign or "N/A",
            "origin_country": s[2],
            "lat": lat,
            "lon": lon,
            "velocity_mps": s[9],
            "heading": s[10],
            "altitude_m": s[13],
            "is_likely_military": is_mil,
        })

    df = pd.DataFrame(rows)
    if df.empty:
        return df, None

    if military_only:
        df = df[df["is_likely_military"]]
    return df, None
