"""Isparta aşı rotası için Streamlit uygulaması."""

import os
from html import escape
from pathlib import Path

from dotenv import dotenv_values
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

import config
from core.ant_algorithm import optimize_route
from core.geocoding import GeocodingError
from core.google_routes import (
    GoogleRoutesError,
    build_google_distance_matrix,
    google_maps_embed_url,
    google_maps_links,
    resolve_locations,
)
from core.osm_routes import OSMRoutingError, build_osm_distance_matrix, fetch_osm_route
from data.coordinates import LOCATIONS
from visual.plotting import build_route_map


GOOGLE = "Google Maps"
OSM = "OpenStreetMap"


def calculate_tour(mode, api_key, **settings):
    if mode == GOOGLE:
        if not api_key:
            raise GoogleRoutesError("Google Maps API anahtarını gir.")
        locations = resolve_locations(LOCATIONS, api_key)
        distances = build_google_distance_matrix(locations, api_key)
    elif mode == OSM:
        locations = LOCATIONS
        distances = build_osm_distance_matrix(locations)
    else:
        raise ValueError(f"Geçersiz veri kaynağı: {mode}")

    result = optimize_route(distances, **settings)
    geometry = fetch_osm_route(locations, result.route) if mode == OSM else None
    return locations, result, geometry


def show_google_map(locations, route, api_key, embed_key):
    st.markdown('Veri kaynağı <b translate="no">Google Maps</b>', unsafe_allow_html=True)
    if embed_key and embed_key != api_key:
        map_url = escape(google_maps_embed_url(locations, route, embed_key), quote=True)
        st.markdown(
            f'<iframe title="Google Maps rota haritası" src="{map_url}" '
            'width="100%" height="440" referrerpolicy="strict-origin-when-cross-origin"></iframe>',
            unsafe_allow_html=True,
        )
        return

    if embed_key:
        st.warning("Gömülü harita için ayrı bir Maps Embed API anahtarı kullan.")
    for order, url in enumerate(google_maps_links(locations, route), start=1):
        st.link_button(f"{order}. bölümü Google Maps’te aç", url)


def main():
    st.set_page_config(page_title="Isparta Aşı Rotası")
    st.title("Isparta Aşı Rotası")
    st.caption("Isparta merkezden 15 köye gidip merkeze dönen araç turu.")
    local_settings = dotenv_values(Path(__file__).with_name(".env"))
    configured_key = os.environ.get("GOOGLE_MAPS_API_KEY") or local_settings.get("GOOGLE_MAPS_API_KEY")
    configured_key = (configured_key or "").strip()
    if configured_key == "buraya_kendi_anahtarinizi_yazin":
        configured_key = ""
    mode = st.radio("Veri kaynağı", (GOOGLE, OSM), index=0 if configured_key else 1, horizontal=True)

    with st.form("aco_settings"):
        api_key = configured_key
        if mode == GOOGLE and not api_key:
            api_key = st.text_input("Google Maps API anahtarı", type="password").strip()
        ants_column, iterations_column = st.columns(2)
        n_ants = ants_column.number_input("Karınca sayısı", 1, 100, config.N_ANTS)
        n_iterations = iterations_column.number_input("İterasyon sayısı", 1, 500, config.N_ITERATIONS)
        submitted = st.form_submit_button("Rotayı hesapla", type="primary")

    if submitted:
        st.session_state.pop("route_result", None)
        try:
            with st.spinner("Rota hesaplanıyor…"):
                tour = calculate_tour(
                    mode, api_key, n_ants=n_ants, n_iterations=n_iterations,
                )
            st.session_state["route_result"] = (mode, tour)
        except (GeocodingError, GoogleRoutesError, OSMRoutingError, ValueError) as error:
            st.error(str(error))

    saved_mode, tour = st.session_state.get("route_result", (None, None))
    if saved_mode != mode or tour is None:
        return

    locations, result, geometry = tour
    st.metric("Toplam tur mesafesi", f"{result.distance:.1f} km")
    map_tab, stops_tab, chart_tab = st.tabs(("Harita", "Ziyaret sırası", "İterasyon grafiği"))

    with map_tab:
        if mode == GOOGLE:
            embed_key = os.environ.get("GOOGLE_MAPS_EMBED_API_KEY") or local_settings.get("GOOGLE_MAPS_EMBED_API_KEY")
            show_google_map(locations, result.route, api_key, (embed_key or "").strip())
        else:
            st_folium(
                build_route_map(locations, result.route, geometry),
                height=440, use_container_width=True, returned_objects=[],
            )
            st.caption(
                "Yaklaşık durak koordinatları · OSRM / FOSSGIS. "
                "[Haritayı düzelt](https://www.openstreetmap.org/fixthemap)."
            )

    with stops_tab:
        st.table(pd.DataFrame({
            "Sıra": range(len(result.route)),
            "Durak": [locations[index]["name"] for index in result.route],
        }).set_index("Sıra"))

    with chart_tab:
        history = pd.DataFrame({
            "İterasyon": range(1, len(result.history) + 1),
            "En iyi mesafe (km)": result.history,
        })
        st.line_chart(history, x="İterasyon", y="En iyi mesafe (km)")


if __name__ == "__main__":
    main()
