import uuid
from pathlib import Path
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS

PHOTO_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp', '.heic'}
VIDEO_EXTENSIONS = {'.mp4', '.mov', '.avi', '.mkv'}


def scan_folder(folder_path: str) -> list[dict]:
    folder = Path(folder_path)
    if not folder.exists():
        raise FileNotFoundError(f"Folder not found: {folder_path}")
    files = []
    for f in sorted(folder.iterdir()):
        ext = f.suffix.lower()
        if ext in PHOTO_EXTENSIONS:
            files.append(_process_photo(f))
        elif ext in VIDEO_EXTENSIONS:
            files.append(_process_video(f))
    return files


def _process_photo(path: Path) -> dict:
    exif = _read_exif(path)
    return {
        'id': str(uuid.uuid4()),
        'file_path': str(path),
        'type': 'photo',
        'date': exif.get('date'),
        'gps': exif.get('gps'),
        'description': '',
        'weight': 3,
    }


def _process_video(path: Path) -> dict:
    return {
        'id': str(uuid.uuid4()),
        'file_path': str(path),
        'type': 'video',
        'date': None,
        'gps': None,
        'description': '',
        'weight': 3,
    }


def _read_exif(path: Path) -> dict:
    try:
        img = Image.open(path)
        exif_raw = img._getexif()
        if not exif_raw:
            return {}
        exif = {TAGS.get(k, k): v for k, v in exif_raw.items()}
        result = {}
        if 'DateTimeOriginal' in exif:
            raw = exif['DateTimeOriginal']  # "2024:06:15 14:30:00"
            result['date'] = raw[:10].replace(':', '-') + raw[10:]
        if 'GPSInfo' in exif:
            gps = _parse_gps(exif['GPSInfo'])
            if gps:
                result['gps'] = gps
        return result
    except Exception:
        return {}


def _parse_gps(gps_info: dict) -> dict | None:
    gps = {GPSTAGS.get(k, k): v for k, v in gps_info.items()}
    try:
        lat = _dms_to_decimal(gps['GPSLatitude'], gps['GPSLatitudeRef'])
        lon = _dms_to_decimal(gps['GPSLongitude'], gps['GPSLongitudeRef'])
        return {'lat': lat, 'lon': lon}
    except (KeyError, TypeError):
        return None


def _dms_to_decimal(dms: tuple, ref: str) -> float:
    d, m, s = dms
    decimal = float(d) + float(m) / 60 + float(s) / 3600
    if ref in ('S', 'W'):
        decimal = -decimal
    return decimal
