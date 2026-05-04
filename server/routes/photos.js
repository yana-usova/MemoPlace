const { Router } = require('express');
const path = require('path');
const fs = require('fs');
const { client } = require('../lib/redis');

const router = Router();

const EDITABLE_FIELDS = ['description', 'weight', 'location', 'date'];

router.get('/thumbnail/:photoId', async (req, res) => {
  const data = await client.hGetAll(`photo:${req.params.photoId}`);
  if (!data.thumbnail_path) return res.status(404).json({ error: 'No thumbnail' });
  const abs = path.resolve('/', data.thumbnail_path);
  if (!fs.existsSync(abs)) return res.status(404).json({ error: 'File not found' });
  res.sendFile(abs);
});

router.get('/:albumId', async (req, res) => {
  const ids = await client.lRange(`album:${req.params.albumId}:photos`, 0, -1);
  const photos = await Promise.all(
    ids.map(async (id) => {
      const data = await client.hGetAll(`photo:${id}`);
      return { id, ...data };
    })
  );
  res.json(photos.filter((p) => p.file_path));
});

router.patch('/:photoId', async (req, res) => {
  const fields = {};
  for (const key of EDITABLE_FIELDS) {
    if (req.body[key] !== undefined) fields[key] = String(req.body[key]);
  }
  await client.hSet(`photo:${req.params.photoId}`, fields);
  res.json({ ok: true });
});

router.post('/:photoId/cover', async (req, res) => {
  const photo = await client.hGetAll(`photo:${req.params.photoId}`);
  if (!photo.album_id) return res.status(404).json({ error: 'Photo not found' });
  await client.hSet(`album:${photo.album_id}`, 'cover_photo_id', req.params.photoId);
  res.json({ ok: true });
});

module.exports = router;
