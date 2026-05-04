import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock
from PIL import Image
import io
from thumbnails import generate_thumbnail, _photo_thumbnail, _video_thumbnail


@pytest.fixture
def real_image(tmp_path):
    img_path = tmp_path / 'photo.jpg'
    img = Image.new('RGB', (800, 600), color=(100, 150, 200))
    img.save(img_path, 'JPEG')
    return img_path


def test_generate_thumbnail_photo(tmp_path, real_image):
    result = generate_thumbnail(str(real_image), 'photo', str(tmp_path / 'thumbs'))
    assert result is not None
    assert Path(result).exists()


def test_generate_thumbnail_creates_dir(tmp_path, real_image):
    thumb_dir = tmp_path / 'new_thumbs'
    result = generate_thumbnail(str(real_image), 'photo', str(thumb_dir))
    assert thumb_dir.exists()
    assert result is not None


def test_thumbnail_is_resized(tmp_path, real_image):
    result = generate_thumbnail(str(real_image), 'photo', str(tmp_path / 'thumbs'))
    thumb = Image.open(result)
    assert thumb.width <= 400
    assert thumb.height <= 400


def test_generate_thumbnail_video_ffmpeg_missing(tmp_path):
    with patch('thumbnails.subprocess.run', side_effect=FileNotFoundError):
        result = generate_thumbnail('/some/video.mp4', 'video', str(tmp_path))
    assert result is None


def test_generate_thumbnail_video_success(tmp_path):
    thumb_path = tmp_path / 'video_thumb.jpg'

    def fake_run(*args, **kwargs):
        thumb_path.write_bytes(b'fake')
        return MagicMock(returncode=0)

    with patch('thumbnails.subprocess.run', side_effect=fake_run):
        result = generate_thumbnail('/some/video.mp4', 'video', str(tmp_path))
    assert result is not None


def test_generate_thumbnail_bad_photo_returns_none(tmp_path):
    bad = tmp_path / 'bad.jpg'
    bad.write_bytes(b'not an image')
    result = generate_thumbnail(str(bad), 'photo', str(tmp_path / 'thumbs'))
    assert result is None
