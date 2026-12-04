"""Senaryo 0 turunun harita görünümü."""

import folium


def build_route_map(locations, route, geometry):
    route_map = folium.Map(tiles="OpenStreetMap")
    folium.PolyLine(geometry).add_to(route_map)

    # Kapalı turda depo hem başta hem sonda bulunur. Haritada bir kez işaretle.
    for order, stop_index in enumerate(route[:-1]):
        stop = locations[stop_index]
        folium.Marker(
            location=(stop["lat"], stop["lng"]),
            tooltip=f"{order}. {stop['name']}",
        ).add_to(route_map)

    route_map.fit_bounds(route_map.get_bounds())
    return route_map
