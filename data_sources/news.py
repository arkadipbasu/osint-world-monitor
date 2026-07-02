"""
RSS news aggregation. All feeds are publicly published RSS/Atom, no keys
required. feedparser handles both formats and is tolerant of malformed XML,
which matters because free public feeds vary widely in quality.
"""
import feedparser
import pandas as pd
import streamlit as st

import config


@st.cache_data(ttl=config.TTL_NEWS, show_spinner=False)
def fetch_news(feeds: dict = None, limit_per_feed: int = 12):
    """
    Returns (DataFrame, error_or_None). DataFrame columns:
    source, title, link, published
    """
    feeds = feeds or config.NEWS_FEEDS
    rows = []
    failed = []
    for source, url in feeds.items():
        try:
            parsed = feedparser.parse(url)
            if parsed.bozo and not parsed.entries:
                failed.append(source)
                continue
            for entry in parsed.entries[:limit_per_feed]:
                rows.append({
                    "source": source,
                    "title": entry.get("title", "").strip(),
                    "link": entry.get("link", ""),
                    "published": entry.get("published", entry.get("updated", "")),
                })
        except Exception:
            failed.append(source)
            continue

    df = pd.DataFrame(rows)
    if not df.empty:
        df["published_dt"] = pd.to_datetime(df["published"], errors="coerce", utc=True)
        df = df.sort_values("published_dt", ascending=False, na_position="last")

    soft_error = f"Feeds unavailable: {', '.join(failed)}" if failed else None
    return df, soft_error
