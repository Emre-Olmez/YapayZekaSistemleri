"""Google Maps konum doğrulama ve yönlü sürüş mesafesi matrisi."""

from urllib.parse import urlencode

import requests

from core.geocoding import GeocodingError, geocode_location


MATRIX_URL = "https://routes.googleapis.com/distanceMatrix/v2:computeRouteMatrix"


class GoogleRoutesError(RuntimeError):
    """Google sürüş mesafeleri eksik veya kullanılamıyor."""


def resolve_locations(locations, api_key):
    verified = []
    place_ids = set()
    for location in locations:
        result = geocode_location(location, api_key)
        if result["partial_match"]:
            raise GeocodingError(f"{location['name']}: Google kısmi eşleşme döndürdü. Durak adresini kontrol et.")
        if not result["place_id"] or result["place_id"] in place_ids:
            raise GeocodingError(f"{location['name']}: Benzersiz Google yer kimliği alınamadı.")
        place_ids.add(result["place_id"])
        verified.append(result)
    return verified


def build_google_distance_matrix(locations, api_key):
    waypoints = [{"waypoint": {"placeId": location["place_id"]}} for location in locations]
    try:
        response = requests.post(
            MATRIX_URL,
            json={
                "origins": waypoints,
                "destinations": waypoints,
                "travelMode": "DRIVE",
                "routingPreference": "TRAFFIC_UNAWARE",
            },
            headers={
                "X-Goog-Api-Key": api_key,
                "X-Goog-FieldMask": "originIndex,destinationIndex,distanceMeters,status,condition",
            },
            timeout=35,
            allow_redirects=False,
        )
    except requests.RequestException:
        raise GoogleRoutesError("Google Routes API bağlantısı kurulamadı.") from None
    if response.status_code != 200:
        raise GoogleRoutesError(
            f"Google Routes API HTTP {response.status_code} döndürdü. Proje, anahtar ve API yetkilerini kontrol et."
        )
    try:
        elements = response.json()
    except ValueError:
        raise GoogleRoutesError("Google Routes API geçerli JSON döndürmedi.") from None
    if not isinstance(elements, list):
        raise GoogleRoutesError("Google Routes API beklenen matris yanıtını döndürmedi.")

    size = len(locations)
    matrix = [[0.0 if start == end else None for end in range(size)] for start in range(size)]
    for element in elements:
        if not isinstance(element, dict):
            raise GoogleRoutesError("Google matrisinde geçersiz bir kayıt var.")
        # REST yanıtı varsayılan değer olan 0 indeksini atlayabilir.
        start = element.get("originIndex", 0)
        end = element.get("destinationIndex", 0)
        if any(type(index) is not int or not 0 <= index < size for index in (start, end)):
            raise GoogleRoutesError("Google matrisinde geçersiz bir durak indeksi var.")
        if start == end:
            continue
        meters = element.get("distanceMeters")
        status = element.get("status") or {}
        if (
            element.get("condition") != "ROUTE_EXISTS"
            or not isinstance(status, dict) or status.get("code", 0) != 0
            or type(meters) is not int or meters <= 0
        ):
            raise GoogleRoutesError(
                f"Sürüş mesafesi alınamadı ({locations[start]['name']} → {locations[end]['name']})."
            )
        if matrix[start][end] is not None:
            raise GoogleRoutesError("Google matrisinde bir durak çifti birden fazla kez döndü.")
        matrix[start][end] = meters / 1000

    if any(distance is None for row in matrix for distance in row):
        raise GoogleRoutesError("Google sürüş mesafesi matrisi eksik döndü.")
    return matrix


def google_maps_links(locations, route):
    """Mobil tarayıcılarda da açılabilmesi için turu en çok üç ara durakla böler."""
    links = []
    for offset in range(0, len(route) - 1, 4):
        leg = [locations[index] for index in route[offset:offset + 5]]
        params = {
            "api": 1,
            "origin": leg[0]["address"],
            "origin_place_id": leg[0]["place_id"],
            "destination": leg[-1]["address"],
            "destination_place_id": leg[-1]["place_id"],
            "travelmode": "driving",
        }
        if len(leg) > 2:
            params["waypoints"] = "|".join(stop["address"] for stop in leg[1:-1])
            params["waypoint_place_ids"] = "|".join(stop["place_id"] for stop in leg[1:-1])
        links.append("https://www.google.com/maps/dir/?" + urlencode(params))
    return links


def google_maps_embed_url(locations, route, embed_key):
    """ACO'nun durak sırasını Google Maps yön tarifi haritasına aktarır."""
    waypoints = [f"place_id:{locations[index]['place_id']}" for index in route]
    params = {
        "key": embed_key,
        "origin": waypoints[0],
        "destination": waypoints[-1],
        "waypoints": "|".join(waypoints[1:-1]),
        "mode": "driving",
        "units": "metric",
        "language": "tr",
    }
    return "https://www.google.com/maps/embed/v1/directions?" + urlencode(params)
