"""
Builds the composite Folium map from whichever layers are active.
Kept separate from app.py so the Streamlit page script stays readable.
"""
import folium
from folium.plugins import MarkerCluster

import config


def new_map():
    m = folium.Map(
        location=config.MAP_DEFAULT_CENTER,
        zoom_start=config.MAP_DEFAULT_ZOOM,
        tiles=config.MAP_TILES,
        control_scale=True,
        world_copy_jump=True,
    )
    return m


def add_conflicts(m, df):
    if df.empty:
        return
    fg = folium.FeatureGroup(name=config.LAYERS["conflicts"]["label"], show=True)
    for _, r in df.head(300).iterrows():
        radius = 4 + min(r["count"], 50) / 5
        folium.CircleMarker(
            location=[r["lat"], r["lon"]],
            radius=radius,
            color=config.LAYERS["conflicts"]["color"],
            fill=True,
            fill_opacity=0.55,
            weight=1,
            popup=folium.Popup(
                f"<b>{r['name']}</b><br>Article mentions (24h): {r['count']}"
                + (f'<br><a href="{r["html_url"]}" target="_blank">View coverage</a>' if r.get("html_url") else ""),
                max_width=280,
            ),
        ).add_to(fg)
    fg.add_to(m)


def add_earthquakes(m, df):
    if df.empty:
        return
    fg = folium.FeatureGroup(name=config.LAYERS["earthquakes"]["label"], show=True)
    for _, r in df.iterrows():
        radius = max(3, r["mag"] * 2.2)
        folium.CircleMarker(
            location=[r["lat"], r["lon"]],
            radius=radius,
            color=config.LAYERS["earthquakes"]["color"],
            fill=True,
            fill_opacity=0.65,
            weight=1,
            popup=folium.Popup(
                f"<b>M{r['mag']}</b> — {r['place']}<br>"
                f"Depth: {r['depth_km']:.1f} km<br>"
                f"Time (UTC): {r['time']}<br>"
                f'<a href="{r["url"]}" target="_blank">USGS details</a>',
                max_width=280,
            ),
        ).add_to(fg)
    fg.add_to(m)


def add_fires(m, df):
    if df.empty:
        return
    fg = folium.FeatureGroup(name=config.LAYERS["fires"]["label"], show=False)
    cluster = MarkerCluster(disableClusteringAtZoom=6).add_to(fg)
    for _, r in df.head(2000).iterrows():
        folium.CircleMarker(
            location=[r["lat"], r["lon"]],
            radius=3,
            color=config.LAYERS["fires"]["color"],
            fill=True,
            fill_opacity=0.7,
            weight=0,
        ).add_to(cluster)
    fg.add_to(m)


def add_flights(m, df):
    if df.empty:
        return
    fg = folium.FeatureGroup(name=config.LAYERS["flights_mil"]["label"], show=False)
    for _, r in df.iterrows():
        alt = r["altitude_m"]
        alt_txt = f"{alt:,.0f} m" if alt is not None else "unknown"
        folium.CircleMarker(
            location=[r["lat"], r["lon"]],
            radius=4,
            color=config.LAYERS["flights_mil"]["color"],
            fill=True,
            fill_opacity=0.8,
            weight=1,
            popup=folium.Popup(
                f"<b>{r['callsign']}</b><br>Origin: {r['origin_country']}<br>"
                f"Altitude: {alt_txt}<br>"
                f"<i>Military flag is a callsign-prefix heuristic, not confirmed ID</i>",
                max_width=260,
            ),
        ).add_to(fg)
    fg.add_to(m)


def add_weather_alerts(m, df):
    if df.empty:
        return
    fg = folium.FeatureGroup(name=config.LAYERS["weather_alerts"]["label"], show=False)
    for _, r in df.iterrows():
        folium.CircleMarker(
            location=[r["lat"], r["lon"]],
            radius=6,
            color=config.LAYERS["weather_alerts"]["color"],
            fill=True,
            fill_opacity=0.5,
            weight=1,
            popup=folium.Popup(
                f"<b>{r['event']}</b> ({r['severity']})<br>{r['area_desc']}<br>{r['headline']}",
                max_width=280,
            ),
        ).add_to(fg)
    fg.add_to(m)


def add_volcanoes(m, df):
    if df.empty:
        return
    fg = folium.FeatureGroup(name=config.LAYERS["volcanoes"]["label"], show=False)
    for _, r in df.iterrows():
        color = "#ff2d2d" if r["active_report"] else config.LAYERS["volcanoes"]["color"]
        folium.CircleMarker(
            location=[r["lat"], r["lon"]],
            radius=6 if r["active_report"] else 4,
            color=color,
            fill=True,
            fill_opacity=0.75,
            weight=1,
            popup=folium.Popup(
                f"<b>{r['name']}</b> ({r['country']})<br>"
                f"{'⚠️ In latest weekly activity report' if r['active_report'] else 'No recent activity flagged'}",
                max_width=250,
            ),
        ).add_to(fg)
    fg.add_to(m)


def add_chokepoints(m, points):
    fg = folium.FeatureGroup(name=config.LAYERS["chokepoints"]["label"], show=False)
    for p in points:
        folium.Marker(
            location=[p["lat"], p["lon"]],
            icon=folium.Icon(color="blue", icon="ship", prefix="fa"),
            popup=folium.Popup(f"<b>{p['name']}</b><br>{p['note']}", max_width=250),
        ).add_to(fg)
    fg.add_to(m)
