# World Monitor OSS

An open-source, Streamlit-based real-time global situational-awareness
dashboard, inspired by [worldmonitor.app](https://worldmonitor.app), built
entirely on **free, mostly-keyless public APIs**. No video streaming, no
paid data — just a clean, layered world map plus a live news feed and a
transparent country-instability heuristic.

Not affiliated with worldmonitor.app. This is an independent implementation
built for self-hosting on Streamlit Community Cloud or your own server.

## What's included

| Layer | Source | Auth needed | Notes |
|---|---|---|---|
| ⚔️ Conflict & unrest events | [GDELT Project](https://www.gdeltproject.org/) GEO 2.0 API | No | News-derived geotagged clusters, 24h window |
| 🌐 Earthquakes | [USGS](https://earthquake.usgs.gov/) | No | Live GeoJSON feed, filterable by magnitude |
| 🔥 Active fires | [NASA FIRMS](https://firms.modaps.eosdis.gov/) | **Free instant key** | Satellite-detected thermal anomalies |
| ✈️ Military aircraft | [OpenSky Network](https://opensky-network.org/) | No (rate-limited) | Callsign-prefix heuristic, not confirmed ID |
| ⛈️ Severe weather alerts | [NWS](https://www.weather.gov/documentation/services-web-api) | No | US coverage only (NWS mandate) |
| 🌋 Volcanic activity | Smithsonian GVP weekly RSS + static coord reference | No | Static coordinates cross-checked against latest weekly report |
| 🚢 Maritime chokepoints | Curated static reference | — | 8 major global chokepoints |
| 📰 News feed | Public RSS (BBC, Al Jazeera, DW, NYT, Guardian, UN News) | No | |
| 📊 Country Instability Index | GDELT DOC 2.0 API (news volume + tone) | No | Transparent heuristic, documented limitations in-app |

Every data source module lives in `data_sources/` and returns
`(DataFrame, error_or_None)` — if a free API is down, rate-limited, or
returns garbage, the dashboard shows a soft warning for that layer instead
of crashing.

## Architecture

```
osint-world-monitor/
├── app.py                  # Streamlit page: layout, sidebar, tabs
├── config.py                # Layer registry, TTLs, endpoints, watchlists
├── data_sources/             # One module per API, all independently cached
│   ├── earthquakes.py
│   ├── fires.py
│   ├── flights.py
│   ├── conflicts.py
│   ├── instability.py
│   ├── news.py
│   ├── weather.py
│   └── volcanoes.py
├── utils/
│   ├── http.py                # Shared safe_get() wrapper (timeouts, no raises)
│   └── mapbuilder.py          # Folium layer-drawing functions
└── .streamlit/
    ├── config.toml            # Dark theme
    └── secrets.toml.example   # Optional key template
```

Each `fetch_*` function is wrapped in `st.cache_data(ttl=...)` with a TTL
tuned to that source's real update cadence (see `config.py`), so the
dashboard stays responsive and doesn't hammer free public APIs.

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate   # optional
pip install -r requirements.txt
streamlit run app.py
```

The app works with **zero configuration**. To enable the fire layer, get a
free instant key at https://firms.modaps.eosdis.gov/api/ and either:

- paste it into the sidebar field at runtime, or
- create `.streamlit/secrets.toml` from `secrets.toml.example` and set
  `FIRMS_MAP_KEY`.

## Deploy to Streamlit Community Cloud

1. Push this folder to a public (or private) GitHub repo.
2. Go to [share.streamlit.io](https://share.streamlit.io), click **New app**,
   point it at your repo, branch `main`, main file `app.py`.
3. (Optional) In **App settings → Secrets**, paste:
   ```toml
   FIRMS_MAP_KEY = "your_key_here"
   ```
4. Deploy. Cold start takes ~1-2 minutes; subsequent loads are fast thanks
   to per-layer caching.

## Extending

To add a new layer:
1. Create `data_sources/your_source.py` with a `fetch_x()` function
   returning `(DataFrame, error_or_None)`, cached via `st.cache_data`.
2. Add an entry to `LAYERS` in `config.py`.
3. Add a corresponding `add_x(map, df)` function in `utils/mapbuilder.py`.
4. Wire it into the fetch block and tab rendering in `app.py`.

## Known limitations (documented, not hidden)

- **Instability Index** is a transparent heuristic (news volume + sentiment
  from a fixed watchlist), not a validated geopolitical risk model.
- **Military aircraft flag** is a callsign-prefix heuristic; it will miss
  aircraft using non-obvious callsigns and may false-positive on civilian
  charters using similar prefixes.
- **Severe weather alerts** only cover the United States (NWS mandate) —
  there is no free global equivalent with comparable granularity.
- **OpenSky** anonymous access is rate-limited; under heavy load the flight
  layer may show a stale/degraded state.
- **Volcano layer** activity flags depend on name-matching against a weekly
  text report and can miss volcanoes reported under alternate spellings.

## License

MIT for this codebase. Each upstream data source has its own terms of use —
review them before any commercial or high-stakes use (USGS/NWS/NASA data is
public domain; GDELT and OpenSky have their own usage policies).
