"""Isparta aşı rotası için Streamlit uygulaması."""

import os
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


def main():
    st.set_page_config(page_title="Isparta Aşı Rotası")
    st.title("Isparta Aşı Rotası")
    env_file = Path(__file__).with_name(".env")
    configured_key = os.environ.get("GOOGLE_MAPS_API_KEY") or dotenv_values(env_file).get("GOOGLE_MAPS_API_KEY")
    configured_key = (configured_key or "").strip()
    if configured_key == "buraya_kendi_anahtarinizi_yazin":
        configured_key = ""
    mode = st.sidebar.radio("Veri kaynağı", (GOOGLE, OSM), index=0 if configured_key else 1)
    if mode == OSM:
        st.caption("Tur, yaklaşık durak koordinatları ve OpenStreetMap yol ağı kullanılarak hesaplanır.")

    with st.sidebar.form("aco_settings"):
        api_key = configured_key
        if mode == GOOGLE and not api_key:
            api_key = st.text_input("Google Maps API anahtarı", type="password").strip()
        n_ants = st.number_input("Karınca sayısı", 1, 100, config.N_ANTS)
        n_iterations = st.number_input("İterasyon sayısı", 1, 500, config.N_ITERATIONS)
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
    st.metric("Tur mesafesi", f"{result.distance:.1f} km")
    if mode == GOOGLE:
        st.markdown('Veri kaynağı <b translate="no">Google Maps</b>', unsafe_allow_html=True)
        for order, url in enumerate(google_maps_links(locations, result.route), start=1):
            st.link_button(f"{order}. parçayı Google Maps’te aç", url)
    else:
        st_folium(
            build_route_map(locations, result.route, geometry),
            height=440, use_container_width=True, returned_objects=[],
        )
        st.caption("Yönlendirme OSRM / FOSSGIS. [Haritayı düzelt](https://www.openstreetmap.org/fixthemap).")

    st.subheader("İterasyon grafiği")
    history = pd.DataFrame({
        "İterasyon": range(1, len(result.history) + 1),
        "Mesafe (km)": result.history,
    })
    st.line_chart(history, x="İterasyon", y="Mesafe (km)")
    st.subheader("Ziyaret sırası")
    st.table(pd.DataFrame({
        "Sıra": range(len(result.route)),
        "Durak": [locations[index]["name"] for index in result.route],
    }).set_index("Sıra"))


if __name__ == "__main__":
    main()
