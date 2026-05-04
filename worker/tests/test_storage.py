import pytest
from unittest.mock import patch, MagicMock, call
from datetime import datetime
import storage


@pytest.fixture
def mock_r():
    with patch('storage.r') as mock:
        mock.zrange.return_value = []
        mock.lrange.return_value = []
        mock.hgetall.return_value = {}
        yield mock


def test_save_album_calls_hset(mock_r):
    album = {
        'id': 'a1', 'title': 'Rome Trip', 'description': 'Great',
        'date': '2024-06-15', 'location': 'Rome', 'cover_photo_id': 'p1',
        'folder_path': '/photos/rome',
    }
    storage.save_album(album)
    mock_r.hset.assert_called_once()
    args = mock_r.hset.call_args
    assert args[0][0] == 'album:a1'


def test_save_album_adds_to_sorted_set(mock_r):
    album = {
        'id': 'a1', 'title': 'Test', 'description': '',
        'date': '2024-06-15', 'location': '', 'cover_photo_id': '',
        'folder_path': '/p',
    }
    storage.save_album(album)
    mock_r.zadd.assert_called_once()
    key = mock_r.zadd.call_args[0][0]
    assert key == 'albums:list'


def test_save_photo_calls_hset_and_rpush(mock_r):
    photo = {
        'id': 'p1', 'album_id': 'a1', 'file_path': '/photos/img.jpg',
        'thumbnail_path': '/thumbs/img_thumb.jpg', 'description': '',
        'date': '2024-06-15', 'location': '', 'weight': '3', 'type': 'photo',
    }
    storage.save_photo(photo)
    mock_r.hset.assert_called_once()
    mock_r.rpush.assert_called_once_with('album:a1:photos', 'p1')


def test_save_photo_adds_to_by_date_when_date_set(mock_r):
    photo = {
        'id': 'p1', 'album_id': 'a1', 'file_path': '/img.jpg',
        'thumbnail_path': '', 'description': '',
        'date': '2024-06-15', 'location': '', 'weight': '3', 'type': 'photo',
    }
    storage.save_photo(photo)
    mock_r.zadd.assert_called_once_with('photos:by_date', {'p1': pytest.approx(1718409600, abs=100000)})


def test_save_photo_skips_by_date_when_no_date(mock_r):
    photo = {
        'id': 'p1', 'album_id': 'a1', 'file_path': '/img.jpg',
        'thumbnail_path': '', 'description': '',
        'date': '', 'location': '', 'weight': '3', 'type': 'photo',
    }
    storage.save_photo(photo)
    mock_r.zadd.assert_not_called()


def test_update_photo(mock_r):
    storage.update_photo('p1', {'weight': '5'})
    mock_r.hset.assert_called_once_with('photo:p1', mapping={'weight': '5'})


def test_set_album_cover(mock_r):
    storage.set_album_cover('a1', 'p1')
    mock_r.hset.assert_called_once_with('album:a1', 'cover_photo_id', 'p1')


def test_get_all_albums_returns_list(mock_r):
    mock_r.zrevrange.return_value = ['a1']
    mock_r.hgetall.return_value = {'title': 'Test', 'date': '2024-06-15'}
    result = storage.get_all_albums()
    assert len(result) == 1
    assert result[0]['id'] == 'a1'
    assert result[0]['title'] == 'Test'


def test_get_album_photos_returns_list(mock_r):
    mock_r.lrange.return_value = ['p1']
    mock_r.hgetall.return_value = {'file_path': '/img.jpg', 'type': 'photo'}
    result = storage.get_album_photos('a1')
    assert len(result) == 1
    assert result[0]['id'] == 'p1'
