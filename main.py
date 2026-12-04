"""Isparta aşı rotası için Streamlit uygulaması."""

import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

import config
from core.ant_algorithm import optimize_route
from core.matrix_utils import build_demo_distance_matrix
from data.coordinates import LOCATIONS
from visual.plotting import build_route_map


def main():
    st.set_page_config(page_title="Isparta Aşı Rotası", layout="wide")
    st.title("Isparta Aşı Rotası")
    st.caption("İl Sağlık Müdürlüğünden başlayıp 15 köyü ziyaret eden ve merkeze dönen tur")
    st.info("Demo modu yaklaşık koordinatlara ve kuş uçuşu mesafelere dayanır.")

    with st.sidebar.form("aco_settings"):
        st.subheader("Algoritma ayarları")
        n_ants = st.number_input("Karınca sayısı", 1, 100, config.N_ANTS)
        n_iterations = st.number_input("İterasyon sayısı", 1, 500, config.N_ITERATIONS)
        alpha = st.number_input("Feromon etkisi (α)", 0.0, 10.0, config.ALPHA, step=0.1)
        beta = st.number_input("Mesafe etkisi (β)", 0.0, 10.0, config.BETA, step=0.1)
        rho = st.number_input("Buharlaşma oranı (ρ)", 0.01, 0.99, config.RHO, step=0.01)
        submitted = st.form_submit_button("Rotayı hesapla", type="primary")

    if submitted:
        with st.spinner("Rota hesaplanıyor…"):
            st.session_state["aco_result"] = optimize_route(
                build_demo_distance_matrix(LOCATIONS),
                n_ants=n_ants,
                n_iterations=n_iterations,
                alpha=alpha,
                beta=beta,
                rho=rho,
            )

    result = st.session_state.get("aco_result")
    if result:
        st.metric("Bulunan en kısa demo turu", f"{result.distance:.1f} km")

    route = result.route if result else None
    st_folium(build_route_map(LOCATIONS, route), height=440, use_container_width=True, returned_objects=[])

    if result:
        st.subheader("İterasyonlara göre en iyi mesafe")
        history = pd.DataFrame({
            "İterasyon": range(1, len(result.history) + 1),
            "Mesafe (km)": result.history,
        })
        st.line_chart(history, x="İterasyon", y="Mesafe (km)")
        st.subheader("Ziyaret sırası")
        st.table(pd.DataFrame({
            "Sıra": range(len(result.route)),
            "Durak": [LOCATIONS[index]["name"] for index in result.route],
        }).set_index("Sıra"))
    else:
        st.subheader("Duraklar")
        st.table(pd.DataFrame({
            "Durak": [stop["name"] for stop in LOCATIONS],
            "Adres": [stop["address"] for stop in LOCATIONS],
        }).set_index("Durak"))


if __name__ == "__main__":
    main()
