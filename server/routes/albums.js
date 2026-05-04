const { Router } = require('express');
const { client } = require('../lib/redis');
const { scanFolder } = require('../lib/worker');

const router = Router();

router.get('/', async (req, res) => {
  const ids = await client.zRange('albums:list', 0, -1, { REV: true });
  const albums = await Promise.all(
    ids.map(async (id) => {
      const data = await client.hGetAll(`album:${id}`);
      return { id, ...data };
    })
  );
  res.json(albums.filter((a) => a.title));
});

router.post('/', async (req, res) => {
  const { folder_path, title, description, location } = req.body;
  if (!folder_path || !title) {
    return res.status(400).json({ error: 'folder_path and title are required' });
  }
  try {
    const result = await scanFolder({ folder_path, title, description, location });
    res.json(result);
  } catch (err) {
    res.status(400).json({ error: err.message });
  }
});

module.exports = router;
