import redis
from datetime import datetime

r = redis.Redis(host='localhost', port=6379, decode_responses=True)


def save_album(album: dict) -> None:
    aid = album['id']
    fields = {k: v or '' for k, v in album.items() if k != 'id'}
    r.hset(f'album:{aid}', mapping=fields)
    r.zadd('albums:list', {aid: _date_score(album.get('date'))})


def save_photo(photo: dict) -> None:
    pid = photo['id']
    aid = photo['album_id']
    fields = {k: str(v) if v is not None else '' for k, v in photo.items() if k != 'id'}
    r.hset(f'photo:{pid}', mapping=fields)
    r.rpush(f'album:{aid}:photos', pid)
    if photo.get('date'):
        r.zadd('photos:by_date', {pid: _date_score(photo['date'])})


def get_all_albums() -> list[dict]:
    ids = r.zrevrange('albums:list', 0, -1)
    albums = []
    for aid in ids:
        data = r.hgetall(f'album:{aid}')
        if data:
            albums.append({'id': aid, **data})
    return albums


def get_album_photos(album_id: str) -> list[dict]:
    ids = r.lrange(f'album:{album_id}:photos', 0, -1)
    photos = []
    for pid in ids:
        data = r.hgetall(f'photo:{pid}')
        if data:
            photos.append({'id': pid, **data})
    return photos


def update_photo(photo_id: str, fields: dict) -> None:
    r.hset(f'photo:{photo_id}', mapping=fields)


def set_album_cover(album_id: str, photo_id: str) -> None:
    r.hset(f'album:{album_id}', 'cover_photo_id', photo_id)


def get_photo(photo_id: str) -> dict | None:
    data = r.hgetall(f'photo:{photo_id}')
    return {'id': photo_id, **data} if data else None


def get_photos_on_this_day(month: int, day: int, years_back: list[int]) -> list[dict]:
    current_year = datetime.now().year
    all_ids = r.zrange('photos:by_date', 0, -1)
    results = []
    for pid in all_ids:
        data = r.hgetall(f'photo:{pid}')
        if not data or not data.get('date'):
            continue
        try:
            dt = datetime.strptime(data['date'][:10], '%Y-%m-%d')
            years_ago = current_year - dt.year
            if dt.month == month and dt.day == day and years_ago in years_back:
                results.append({'id': pid, 'years_ago': years_ago, **data})
        except ValueError:
            continue
    return results


def get_random_photos_weighted(n: int = 10) -> list[dict]:
    import random
    all_ids = r.zrange('photos:by_date', 0, -1)
    pool = []
    for pid in all_ids:
        data = r.hgetall(f'photo:{pid}')
        if data:
            weight = int(data.get('weight', 3))
            pool.extend([{'id': pid, **data}] * weight)

    if not pool:
        return []

    random.shuffle(pool)
    seen, results = set(), []
    for item in pool:
        if item['id'] not in seen and len(results) < n:
            seen.add(item['id'])
            results.append(item)
    return results


def _date_score(date_str: str | None) -> float:
    if not date_str:
        return 0.0
    try:
        return datetime.strptime(date_str[:10], '%Y-%m-%d').timestamp()
    except (ValueError, AttributeError):
        return 0.0
