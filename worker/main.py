import uuid
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from scanner import scan_folder
from thumbnails import generate_thumbnail
from geocoding import resolve_location
from storage import save_album, save_photo

app = FastAPI()


class ScanRequest(BaseModel):
    folder_path: str
    title: str
    description: str = ''
    location: str = ''


@app.post('/scan')
async def scan(req: ScanRequest):
    try:
        files = scan_folder(req.folder_path)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

    album_id = str(uuid.uuid4())
    album_date = files[0]['date'] if files else ''

    album_location = req.location
    if not album_location:
        for f in files:
            if f.get('gps'):
                album_location = resolve_location(f['gps']) or ''
                break

    photos = []
    cover_photo_id = ''
    for i, f in enumerate(files):
        thumb = generate_thumbnail(f['file_path'], f['type'])
        photo_location = ''
        if not req.location and f.get('gps'):
            photo_location = resolve_location(f.get('gps')) or ''
        photo = {
            'id': f['id'],
            'album_id': album_id,
            'file_path': f['file_path'],
            'thumbnail_path': thumb or '',
            'description': f.get('description', ''),
            'date': f.get('date') or '',
            'location': photo_location,
            'weight': str(f.get('weight', 3)),
            'type': f['type'],
        }
        save_photo(photo)
        photos.append(photo)
        if i == 0:
            cover_photo_id = f['id']

    album = {
        'id': album_id,
        'title': req.title,
        'description': req.description,
        'date': album_date or '',
        'location': album_location,
        'cover_photo_id': cover_photo_id,
        'folder_path': req.folder_path,
    }
    save_album(album)
    return {'album': album, 'photos': photos}
