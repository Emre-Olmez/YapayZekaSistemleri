"""Isparta duraklarının adreslerini Google Geocoding API ile sorgular."""

import argparse
from getpass import getpass
import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

from data.coordinates import LOCATIONS


GEOCODING_URL = "https://maps.googleapis.com/maps/api/geocode/json"


class GeocodingError(RuntimeError):
    """Bir durak için kullanılabilir sonuç alınamadı."""


def geocode_location(location, api_key):
    """Durak bilgilerini koruyarak Google adresini, koordinatı ve yer kimliğini döndürür."""
    name = location["name"]
    address = location["address"]
    api_key = api_key.strip()
    if not api_key:
        raise GeocodingError("Google Maps API anahtarı boş.")

    query = urlencode(
        {"address": address, "components": "country:TR", "language": "tr", "key": api_key}
    )
    try:
        with urlopen(f"{GEOCODING_URL}?{query}", timeout=15) as response:
            payload = json.load(response)
    except HTTPError as error:
        raise GeocodingError(f"{name}: Google HTTP {error.code} döndürdü.") from None
    except (URLError, TimeoutError):
        raise GeocodingError(f"{name}: Google API bağlantısı kurulamadı veya zaman aşımına uğradı.") from None
    except ValueError:
        raise GeocodingError(f"{name}: Google geçerli bir JSON yanıtı döndürmedi.") from None

    if not isinstance(payload, dict):
        raise GeocodingError(f"{name}: Google yanıtı beklenen biçimde değil.")

    if payload.get("status") != "OK":
        status = payload.get("status", "Bilinmeyen durum")
        detail = payload.get("error_message") or ""
        message = f"{status}. {detail}".strip().replace(api_key, "[gizli]")
        raise GeocodingError(f"{name}: {message}")

    try:
        result = payload["results"][0]
        coordinates = result["geometry"]["location"]
        return {
            **location,
            "formatted_address": result["formatted_address"],
            "place_id": result["place_id"],
            "lat": coordinates["lat"],
            "lng": coordinates["lng"],
            "partial_match": result.get("partial_match", False),
        }
    except (IndexError, KeyError, TypeError):
        raise GeocodingError(f"{name}: Google yanıtında adres veya koordinat eksik.") from None


def main():
    parser = argparse.ArgumentParser(description="Isparta duraklarını Google üzerinden doğrular.")
    parser.add_argument("--all", action="store_true", help="Başlangıç noktasıyla birlikte 15 köyü sorgula.")
    args = parser.parse_args()

    api_key = os.environ.get("GOOGLE_MAPS_API_KEY") or getpass("Google Maps API anahtarı: ")
    locations = LOCATIONS if args.all else LOCATIONS[:1]

    try:
        for location in locations:
            result = geocode_location(location, api_key)
            print(f"{result['name']} → {result['formatted_address']}")
            print(f"  Enlem {result['lat']}, boylam {result['lng']}")
            if result["partial_match"]:
                print("  Google kısmi eşleşme bildirdi. Adresi kontrol et.")
    except GeocodingError as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
