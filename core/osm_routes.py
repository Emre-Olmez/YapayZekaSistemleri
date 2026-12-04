"""OpenStreetMap yol ağı üzerinde OSRM sürüş mesafeleri ve rota geometrisi."""

from math import isfinite
from threading import Lock
from time import monotonic, sleep

import requests


OSRM_URL = "https://routing.openstreetmap.de/routed-car"
_request_lock = Lock()
_next_request = 0.0


class OSMRoutingError(RuntimeError):
    """OSRM kullanılabilir bir yol sonucu döndürmedi."""


def _request_osrm(service, locations, params):
    global _next_request
    coordinates = ";".join(f"{stop['lng']:.6f},{stop['lat']:.6f}" for stop in locations)
    with _request_lock:
        delay = _next_request - monotonic()
        if delay > 0:
            sleep(delay)
        _next_request = monotonic() + 1.0
        try:
            response = requests.get(
                f"{OSRM_URL}/{service}/v1/driving/{coordinates}",
                params=params,
                headers={"User-Agent": "Isparta-Asi-Rotasi/1.0 (Yapay Zeka Sistemleri course project)"},
                timeout=25,
                allow_redirects=False,
            )
        except requests.RequestException:
            raise OSMRoutingError("OpenStreetMap yönlendirme servisine ulaşılamadı.") from None
        if response.status_code != 200:
            raise OSMRoutingError(f"OpenStreetMap yönlendirme servisi HTTP {response.status_code} döndürdü.")
        try:
            payload = response.json()
        except ValueError:
            raise OSMRoutingError("OSRM geçerli JSON döndürmedi.") from None
    if not isinstance(payload, dict) or payload.get("code") != "Ok":
        raise OSMRoutingError("OSRM yol hesabı yapılamadı.")
    return payload


def build_osm_distance_matrix(locations):
    payload = _request_osrm("table", locations, {"annotations": "distance"})
    distances = payload.get("distances")
    size = len(locations)
    if not isinstance(distances, list) or len(distances) != size:
        raise OSMRoutingError("OSRM sürüş mesafesi matrisi eksik döndü.")
    matrix = []
    for start, row in enumerate(distances):
        if not isinstance(row, list) or len(row) != size:
            raise OSMRoutingError("OSRM sürüş mesafesi matrisi eksik döndü.")
        converted = []
        for end, meters in enumerate(row):
            if start == end:
                converted.append(0.0)
                continue
            if type(meters) not in (float, int) or not isfinite(meters) or meters <= 0:
                raise OSMRoutingError(
                    f"Sürüş mesafesi alınamadı ({locations[start]['name']} → {locations[end]['name']})."
                )
            converted.append(meters / 1000)
        matrix.append(converted)
    return matrix


def fetch_osm_route(locations, route):
    ordered = [locations[index] for index in route]
    payload = _request_osrm(
        "route", ordered, {"overview": "full", "geometries": "geojson", "continue_straight": "false"}
    )
    try:
        coordinates = payload["routes"][0]["geometry"]["coordinates"]
        geometry = [(lat, lng) for lng, lat in coordinates]
        if len(geometry) < 2 or any(
            type(lat) not in (float, int) or type(lng) not in (float, int)
            or not -90 <= lat <= 90 or not -180 <= lng <= 180
            for lat, lng in geometry
        ):
            raise ValueError
    except (IndexError, KeyError, TypeError, ValueError):
        raise OSMRoutingError("OSRM rotasının yol geometrisi eksik.") from None
    return geometry
