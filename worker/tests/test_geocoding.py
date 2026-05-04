import pytest
from unittest.mock import patch, MagicMock
from geocoding import resolve_location, _nominatim, _offline_geocoder


def test_resolve_location_none_gps():
    assert resolve_location(None) is None


def test_nominatim_success():
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        'address': {'city': 'Rome', 'country': 'Italy'}
    }
    with patch('geocoding.requests.get', return_value=mock_resp):
        result = _nominatim(41.9, 12.5)
    assert result == 'Rome, Italy'


def test_nominatim_uses_town_fallback():
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        'address': {'town': 'Tivoli', 'country': 'Italy'}
    }
    with patch('geocoding.requests.get', return_value=mock_resp):
        result = _nominatim(41.9, 12.5)
    assert result == 'Tivoli, Italy'


def test_nominatim_returns_none_on_exception():
    with patch('geocoding.requests.get', side_effect=Exception('timeout')):
        assert _nominatim(41.9, 12.5) is None


def test_nominatim_returns_none_on_bad_status():
    mock_resp = MagicMock()
    mock_resp.status_code = 503
    with patch('geocoding.requests.get', return_value=mock_resp):
        assert _nominatim(41.9, 12.5) is None


def test_offline_geocoder_returns_city_country():
    with patch('geocoding.reverse_geocoder.search', return_value=[{'name': 'Rome', 'cc': 'IT'}]):
        result = _offline_geocoder(41.9, 12.5)
    assert result == 'Rome, IT'


def test_offline_geocoder_returns_none_on_exception():
    with patch('geocoding.reverse_geocoder.search', side_effect=Exception):
        assert _offline_geocoder(41.9, 12.5) is None


def test_resolve_location_falls_back_to_offline():
    with patch('geocoding._nominatim', return_value=None), \
         patch('geocoding._offline_geocoder', return_value='Rome, IT'):
        result = resolve_location({'lat': 41.9, 'lon': 12.5})
    assert result == 'Rome, IT'


def test_resolve_location_returns_none_when_both_fail():
    with patch('geocoding._nominatim', return_value=None), \
         patch('geocoding._offline_geocoder', return_value=None):
        result = resolve_location({'lat': 41.9, 'lon': 12.5})
    assert result is None
