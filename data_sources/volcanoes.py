"""
Volcanic activity layer.

There is no free, keyless, precisely-geocoded real-time volcano JSON API.
We combine:
  1. A static reference list of well-known active volcanoes (name + coords) —
     low-churn geographic facts, safe to hardcode.
  2. The Smithsonian Global Volcanism Program's public "Weekly Volcanic
     Activity Report" RSS feed, name-matched against the reference list to
     flag which volcanoes have recent reported activity.
If the RSS feed is unreachable, we fall back to showing the static
reference list labeled as "reference only" rather than failing the layer.
"""
import feedparser
import pandas as pd
import streamlit as st

import config

GVP_WEEKLY_RSS = "https://volcano.si.edu/news/WeeklyVolcanoRSS.xml"

# Static reference: name, lat, lon, country. Curated from USGS/Smithsonian
# public data — geographic coordinates of volcanoes don't change.
KNOWN_VOLCANOES = [
    ("Kilauea", 19.421, -155.287, "USA"),
    ("Mauna Loa", 19.475, -155.608, "USA"),
    ("Etna", 37.734, 15.004, "Italy"),
    ("Stromboli", 38.789, 15.213, "Italy"),
    ("Vesuvius", 40.821, 14.426, "Italy"),
    ("Popocatepetl", 19.023, -98.622, "Mexico"),
    ("Fuego", 14.473, -90.880, "Guatemala"),
    ("Sakurajima", 31.585, 130.657, "Japan"),
    ("Merapi", -7.541, 110.446, "Indonesia"),
    ("Semeru", -8.108, 112.922, "Indonesia"),
    ("Krakatau", -6.102, 105.423, "Indonesia"),
    ("Ruang", 2.28, 125.37, "Indonesia"),
    ("Taal", 14.002, 120.993, "Philippines"),
    ("Mayon", 13.257, 123.685, "Philippines"),
    ("Klyuchevskoy", 56.056, 160.642, "Russia"),
    ("Shiveluch", 56.653, 161.360, "Russia"),
    ("Nyiragongo", -1.52, 29.25, "DR Congo"),
    ("Erta Ale", 13.60, 40.67, "Ethiopia"),
    ("Fagradalsfjall", 63.898, -22.27, "Iceland"),
    ("Grimsvotn", 64.416, -17.316, "Iceland"),
    ("Reventador", -0.077, -77.656, "Ecuador"),
    ("Sangay", -2.005, -78.341, "Ecuador"),
    ("Villarrica", -39.42, -71.93, "Chile"),
    ("White Island / Whakaari", -37.52, 177.18, "New Zealand"),
    ("Ibu", 1.488, 127.63, "Indonesia"),
    ("Marapi", -0.381, 100.474, "Indonesia"),
]


@st.cache_data(ttl=config.TTL_VOLCANOES, show_spinner=False)
def fetch_volcanoes():
    """
    Returns (DataFrame, error_or_None). DataFrame columns:
    name, lat, lon, country, active_report
    """
    df = pd.DataFrame(KNOWN_VOLCANOES, columns=["name", "lat", "lon", "country"])
    df["active_report"] = False

    try:
        parsed = feedparser.parse(GVP_WEEKLY_RSS)
        titles = " | ".join(e.get("title", "") for e in parsed.entries).lower()
        if titles.strip():
            df["active_report"] = df["name"].apply(lambda n: n.lower() in titles)
            return df, None
        return df, "GVP weekly report feed empty — showing static reference list"
    except Exception:
        return df, "GVP weekly report feed unavailable — showing static reference list"
