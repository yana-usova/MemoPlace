import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch


@pytest.fixture
def client():
    from main import app
    return TestClient(app)


def test_scan_folder_not_found(client):
    with patch('main.scan_folder', side_effect=FileNotFoundError('not found')):
        resp = client.post('/scan', json={'folder_path': '/bad', 'title': 'Test'})
    assert resp.status_code == 404
    assert 'not found' in resp.json()['detail']


def test_scan_missing_title(client):
    resp = client.post('/scan', json={'folder_path': '/photos'})
    assert resp.status_code == 422


def test_scan_success_empty_folder(client):
    with patch('main.scan_folder', return_value=[]), \
         patch('main.save_album'), \
         patch('main.save_photo'):
        resp = client.post('/scan', json={'folder_path': '/photos', 'title': 'Empty'})
    assert resp.status_code == 200
    data = resp.json()
    assert data['album']['title'] == 'Empty'
    assert data['photos'] == []


def test_scan_success_with_photo(client):
    mock_files = [{
        'id': 'photo-1',
        'file_path': '/photos/img.jpg',
        'type': 'photo',
        'date': '2024-06-15 14:30:00',
        'gps': {'lat': 41.9, 'lon': 12.5},
        'description': '',
        'weight': 3,
    }]
    with patch('main.scan_folder', return_value=mock_files), \
         patch('main.generate_thumbnail', return_value='/thumbs/img_thumb.jpg'), \
         patch('main.resolve_location', return_value='Rome, Italy'), \
         patch('main.save_album') as mock_save_album, \
         patch('main.save_photo') as mock_save_photo:
        resp = client.post('/scan', json={'folder_path': '/photos', 'title': 'Rome Trip'})

    assert resp.status_code == 200
    data = resp.json()
    assert data['album']['title'] == 'Rome Trip'
    assert data['album']['location'] == 'Rome, Italy'
    assert data['album']['cover_photo_id'] == 'photo-1'
    assert len(data['photos']) == 1
    assert data['photos'][0]['thumbnail_path'] == '/thumbs/img_thumb.jpg'
    mock_save_album.assert_called_once()
    mock_save_photo.assert_called_once()


def test_scan_uses_provided_location(client):
    mock_files = [{
        'id': 'p1', 'file_path': '/img.jpg', 'type': 'photo',
        'date': '2024-06-15', 'gps': {'lat': 41.9, 'lon': 12.5},
        'description': '', 'weight': 3,
    }]
    with patch('main.scan_folder', return_value=mock_files), \
         patch('main.generate_thumbnail', return_value=None), \
         patch('main.resolve_location') as mock_geo, \
         patch('main.save_album'), patch('main.save_photo'):
        resp = client.post('/scan', json={
            'folder_path': '/photos', 'title': 'Trip', 'location': 'Venice'
        })

    data = resp.json()
    assert data['album']['location'] == 'Venice'
    mock_geo.assert_not_called()
