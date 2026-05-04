import requests
import reverse_geocoder


def resolve_location(gps: dict | None) -> str | None:
    if not gps:
        return None
    lat, lon = gps['lat'], gps['lon']
    return _nominatim(lat, lon) or _offline_geocoder(lat, lon)


def _nominatim(lat: float, lon: float) -> str | None:
    try:
        resp = requests.get(
            'https://nominatim.openstreetmap.org/reverse',
            params={'lat': lat, 'lon': lon, 'format': 'json'},
            headers={'User-Agent': 'MemoPlace/1.0'},
            timeout=5,
        )
        if resp.status_code != 200:
            return None
        addr = resp.json().get('address', {})
        city = addr.get('city') or addr.get('town') or addr.get('village')
        country = addr.get('country')
        parts = [p for p in [city, country] if p]
        return ', '.join(parts) or None
    except Exception:
        return None


def _offline_geocoder(lat: float, lon: float) -> str | None:
    try:
        results = reverse_geocoder.search([(lat, lon)])
        if not results:
            return None
        r = results[0]
        parts = [p for p in [r.get('name'), r.get('cc')] if p]
        return ', '.join(parts) or None
    except Exception:
        return None
