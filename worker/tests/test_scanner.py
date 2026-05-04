import pytest
from pathlib import Path
from unittest.mock import patch
from scanner import scan_folder, _dms_to_decimal, _parse_gps


def test_scan_nonexistent_folder():
    with pytest.raises(FileNotFoundError):
        scan_folder('/nonexistent/path/xyz')


def test_scan_empty_folder(tmp_path):
    result = scan_folder(str(tmp_path))
    assert result == []


def test_scan_ignores_non_media(tmp_path):
    (tmp_path / 'readme.txt').write_bytes(b'text')
    (tmp_path / 'data.csv').write_bytes(b'csv')
    with patch('scanner._read_exif', return_value={}):
        result = scan_folder(str(tmp_path))
    assert result == []


def test_scan_finds_photo_and_video(tmp_path):
    (tmp_path / 'photo.jpg').write_bytes(b'fake')
    (tmp_path / 'clip.mp4').write_bytes(b'fake')
    with patch('scanner._read_exif', return_value={}):
        result = scan_folder(str(tmp_path))
    assert len(result) == 2
    types = {r['type'] for r in result}
    assert types == {'photo', 'video'}


def test_scan_result_has_required_fields(tmp_path):
    (tmp_path / 'img.jpg').write_bytes(b'fake')
    with patch('scanner._read_exif', return_value={'date': '2024-06-15 14:30:00'}):
        result = scan_folder(str(tmp_path))
    photo = result[0]
    assert 'id' in photo
    assert photo['type'] == 'photo'
    assert photo['date'] == '2024-06-15 14:30:00'
    assert photo['weight'] == 3


def test_dms_to_decimal_north():
    result = _dms_to_decimal((41, 54, 0), 'N')
    assert abs(result - 41.9) < 0.01


def test_dms_to_decimal_south():
    result = _dms_to_decimal((41, 54, 0), 'S')
    assert result < 0


def test_dms_to_decimal_west():
    result = _dms_to_decimal((12, 30, 0), 'W')
    assert result < 0


def test_parse_gps_returns_none_on_missing_keys():
    result = _parse_gps({'GPSLatitude': (41, 54, 0)})  # missing ref and lon
    assert result is None
