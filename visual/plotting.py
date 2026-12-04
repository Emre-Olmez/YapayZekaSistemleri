"""Senaryo 0 turunun harita görünümü."""

import folium


def build_route_map(locations, route=None):
    points = [(stop["lat"], stop["lng"]) for stop in locations]
    route_map = folium.Map(location=points[0], zoom_start=9, tiles="OpenStreetMap")

    if route:
        tour_points = [points[stop_index] for stop_index in route]
        folium.PolyLine(tour_points, color="#2563eb", weight=4, opacity=0.8).add_to(route_map)

    # Kapalı turda depo hem başta hem sonda bulunur. Haritada bir kez işaretle.
    ordered_indices = route[:-1] if route else range(len(locations))
    for order, stop_index in enumerate(ordered_indices):
        stop = locations[stop_index]
        label = f"Başlangıç ve dönüş · {stop['name']}" if stop_index == 0 else stop["name"]
        if route and stop_index != 0:
            label = f"{order}. {label}"
        folium.Marker(
            location=points[stop_index],
            tooltip=label,
            icon=folium.Icon(color="red" if stop_index == 0 else "blue"),
        ).add_to(route_map)

    route_map.fit_bounds(points, padding=(22, 22))
    return route_map
