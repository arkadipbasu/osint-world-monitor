"""
Central configuration for the OSINT World Monitor dashboard.
All tunables (cache TTLs, endpoints, layer metadata) live here so the
rest of the codebase never hardcodes magic numbers or URLs.
"""

APP_TITLE = "World Monitor OSS"
APP_TAGLINE = "Open-source real-time global situational awareness"

# ---------------------------------------------------------------------------
# Cache TTLs (seconds) — tuned per source's real update cadence to avoid
# hammering free public APIs while still feeling "live".
# ---------------------------------------------------------------------------
TTL_EARTHQUAKES = 120
TTL_FIRES = 900          # NASA FIRMS updates ~ every few hours
TTL_FLIGHTS = 30         # OpenSky anonymous rate limit is strict
TTL_CONFLICT_EVENTS = 900
TTL_NEWS = 300
TTL_WEATHER_ALERTS = 600
TTL_INSTABILITY = 900
TTL_VOLCANOES = 3600

# ---------------------------------------------------------------------------
# Map defaults
# ---------------------------------------------------------------------------
MAP_DEFAULT_CENTER = [20.0, 10.0]
MAP_DEFAULT_ZOOM = 2
MAP_TILES = "CartoDB dark_matter"

# ---------------------------------------------------------------------------
# Layer registry — single source of truth for sidebar toggles, colors,
# and default visibility. Adding a new layer = add an entry here + a
# fetch function in data_sources/.
# ---------------------------------------------------------------------------
LAYERS = {
    "conflicts": {
        "label": "⚔️ Conflict & Unrest Events (GDELT)",
        "color": "#ff4d4d",
        "default_on": True,
        "group": "Security",
    },
    "earthquakes": {
        "label": "🌐 Earthquakes (USGS)",
        "color": "#ffb020",
        "default_on": True,
        "group": "Natural Hazards",
    },
    "fires": {
        "label": "🔥 Active Fires (NASA FIRMS)",
        "color": "#ff6a00",
        "default_on": False,
        "group": "Natural Hazards",
    },
    "flights_mil": {
        "label": "✈️ Military Aircraft (OpenSky)",
        "color": "#7dd3fc",
        "default_on": False,
        "group": "Security",
    },
    "weather_alerts": {
        "label": "⛈️ Severe Weather Alerts (NWS)",
        "color": "#a78bfa",
        "default_on": False,
        "group": "Natural Hazards",
    },
    "volcanoes": {
        "label": "🌋 Active Volcanoes (Smithsonian GVP)",
        "color": "#f97316",
        "default_on": False,
        "group": "Natural Hazards",
    },
    "chokepoints": {
        "label": "🚢 Maritime Chokepoints",
        "color": "#38bdf8",
        "default_on": False,
        "group": "Infrastructure",
    },
}

LAYER_GROUPS = ["Security", "Natural Hazards", "Infrastructure"]

# ---------------------------------------------------------------------------
# Curated reference data — maritime chokepoints (static, low-churn facts,
# safe to hardcode; no free live feed exists for this).
# ---------------------------------------------------------------------------
MARITIME_CHOKEPOINTS = [
    {"name": "Strait of Hormuz", "lat": 26.5667, "lon": 56.25, "note": "~20% of global oil transits here"},
    {"name": "Strait of Malacca", "lat": 2.5, "lon": 101.4, "note": "Busiest shipping lane by volume"},
    {"name": "Suez Canal", "lat": 30.44, "lon": 32.34, "note": "Asia-Europe shortcut, ~12% of global trade"},
    {"name": "Panama Canal", "lat": 9.08, "lon": -79.68, "note": "Atlantic-Pacific link, drought-sensitive"},
    {"name": "Bab-el-Mandeb", "lat": 12.58, "lon": 43.33, "note": "Red Sea / Gulf of Aden gateway"},
    {"name": "Bosporus Strait", "lat": 41.12, "lon": 29.07, "note": "Black Sea grain & energy corridor"},
    {"name": "Danish Straits", "lat": 55.7, "lon": 12.6, "note": "Baltic Sea energy trade route"},
    {"name": "Taiwan Strait", "lat": 24.0, "lon": 119.5, "note": "~50% of container fleet transits annually"},
]

# GDELT news-tone based, curated watch list for the instability index panel.
# Kept small and static to bound API calls; user-editable in config.
WATCHLIST_COUNTRIES = [
    "Ukraine", "Russia", "Israel", "Palestine", "Iran", "Taiwan", "China",
    "North Korea", "South Korea", "India", "Pakistan", "Sudan", "Syria",
    "Yemen", "Myanmar", "Haiti", "Venezuela", "Ethiopia", "Lebanon",
]

NEWS_FEEDS = {
    "BBC World": "https://feeds.bbci.co.uk/news/world/rss.xml",
    "Al Jazeera": "https://www.aljazeera.com/xml/rss/all.xml",
    "DW World": "https://rss.dw.com/rdf/rss-en-world",
    "NYT World": "https://rss.nytimes.com/services/xml/rss/nyt/World.xml",
    "The Guardian World": "https://www.theguardian.com/world/rss",
    "UN News": "https://news.un.org/feed/subscribe/en/news/all/rss.xml",
}
