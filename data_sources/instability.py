"""
Lightweight, transparent Country Instability Index (CII).

Not a claim of ground truth — this is a heuristic built entirely from
public GDELT news signal:
  - article_volume: how much English-language news volume mentions the
    country alongside conflict/unrest keywords in the last 24h
  - avg_tone: mean sentiment of that coverage (GDELT tone, roughly -10..+10,
    negative = more negative sentiment)

score = normalized_volume * 0.5 + normalized_negativity * 0.5, scaled 0-100.
This is intentionally simple and documented so users can judge its
limitations rather than treat it as an authoritative risk score.
"""
import pandas as pd
import streamlit as st

from utils.http import safe_get
import config

DOC_URL = "https://api.gdeltproject.org/api/v2/doc/doc"


def _query_country(country: str):
    query = f'"{country}" (conflict OR unrest OR protest OR violence OR strike OR clash) sourcelang:eng'
    params = {
        "query": query,
        "mode": "ArtList",
        "format": "json",
        "timespan": "24h",
        "maxrecords": 75,
        "sort": "hybridrel",
    }
    resp, err = safe_get(DOC_URL, params=params, timeout=15)
    if err:
        return None, None, err
    try:
        data = resp.json()
    except ValueError:
        return None, None, "bad response"
    articles = data.get("articles", [])
    n = len(articles)
    tones = [a.get("tone") for a in articles if isinstance(a.get("tone"), (int, float))]
    avg_tone = sum(tones) / len(tones) if tones else 0.0
    return n, avg_tone, None


@st.cache_data(ttl=config.TTL_INSTABILITY, show_spinner=False)
def fetch_instability_index(countries=None):
    """
    Returns (DataFrame, error_or_None). DataFrame columns:
    country, article_volume, avg_tone, score (0-100)
    """
    countries = countries or config.WATCHLIST_COUNTRIES
    rows = []
    errors = []
    for c in countries:
        n, tone, err = _query_country(c)
        if err:
            errors.append(f"{c}: {err}")
            continue
        rows.append({"country": c, "article_volume": n, "avg_tone": tone})

    df = pd.DataFrame(rows)
    if df.empty:
        return df, "GDELT instability index: no data returned (" + "; ".join(errors[:3]) + ")"

    max_vol = max(df["article_volume"].max(), 1)
    df["norm_volume"] = (df["article_volume"] / max_vol) * 100
    # more negative tone -> higher risk contribution; clip tone to [-10, 10]
    df["norm_negativity"] = df["avg_tone"].clip(-10, 10).apply(lambda t: (10 - t) / 20 * 100)
    df["score"] = (df["norm_volume"] * 0.5 + df["norm_negativity"] * 0.5).round(1)
    df = df.sort_values("score", ascending=False).reset_index(drop=True)

    soft_error = None
    if errors:
        soft_error = f"{len(errors)} of {len(countries)} countries failed to fetch (rate limiting likely)"
    return df[["country", "article_volume", "avg_tone", "score"]], soft_error
