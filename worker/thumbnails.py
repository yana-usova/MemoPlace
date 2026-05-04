import subprocess
from pathlib import Path
from PIL import Image

THUMBNAIL_SIZE = (400, 400)


def generate_thumbnail(file_path: str, file_type: str, thumb_dir: str | None = None) -> str | None:
    if thumb_dir is None:
        thumb_dir = str(Path(__file__).parent.parent / 'thumbnails')
    dest_dir = Path(thumb_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    src = Path(file_path)
    dest = dest_dir / f"{src.stem}_thumb.jpg"

    if file_type == 'photo':
        return _photo_thumbnail(src, dest)
    elif file_type == 'video':
        return _video_thumbnail(src, dest)
    return None


def _photo_thumbnail(src: Path, dest: Path) -> str | None:
    try:
        with Image.open(src) as img:
            img.thumbnail(THUMBNAIL_SIZE)
            img.convert('RGB').save(dest, 'JPEG', quality=85)
        return str(dest)
    except Exception:
        return None


def _video_thumbnail(src: Path, dest: Path) -> str | None:
    try:
        subprocess.run(
            ['ffmpeg', '-i', str(src), '-ss', '00:00:01', '-vframes', '1',
             '-q:v', '2', str(dest), '-y'],
            capture_output=True,
            timeout=30,
        )
        return str(dest) if dest.exists() else None
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return None
