"""Google bağlantısı kurulana kadar kullanılacak demo mesafe matrisi."""

from math import asin, cos, radians, sin, sqrt


EARTH_RADIUS_KM = 6371.0088


def _haversine_km(first, second):
    first_lat, first_lng = radians(first["lat"]), radians(first["lng"])
    second_lat, second_lng = radians(second["lat"]), radians(second["lng"])
    delta_lat = second_lat - first_lat
    delta_lng = second_lng - first_lng
    haversine = sin(delta_lat / 2) ** 2
    haversine += cos(first_lat) * cos(second_lat) * sin(delta_lng / 2) ** 2
    return 2 * EARTH_RADIUS_KM * asin(sqrt(min(1.0, haversine)))


def build_demo_distance_matrix(locations):
    """Durak sırasına göre kuş uçuşu mesafeleri kilometre cinsinden döndürür."""
    return [
        [_haversine_km(start, end) for end in locations]
        for start in locations
    ]
