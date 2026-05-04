const { Router } = require('express');
const { client } = require('../lib/redis');

const router = Router();

router.get('/', async (req, res) => {
  const now = new Date();
  const month = now.getMonth() + 1;
  const day = now.getDate();
  const currentYear = now.getFullYear();

  const allIds = await client.zRange('photos:by_date', 0, -1);
  const onThisDay = [];
  const allPhotos = [];

  for (const id of allIds) {
    const data = await client.hGetAll(`photo:${id}`);
    if (!data.file_path) continue;
    const photo = { id, ...data };
    allPhotos.push(photo);

    if (data.date) {
      const dateStr = data.date.replace(/^(\d{4}):(\d{2}):(\d{2})/, '$1-$2-$3');
      const dt = new Date(dateStr);
      if (isNaN(dt.getTime())) continue;
      const yearsAgo = currentYear - dt.getFullYear();
      if (dt.getMonth() + 1 === month && dt.getDate() === day && [1, 2, 3].includes(yearsAgo)) {
        onThisDay.push({ ...photo, years_ago: yearsAgo });
      }
    }
  }

  const pool = allPhotos.flatMap((p) => Array(parseInt(p.weight || '3', 10)).fill(p));
  pool.sort(() => Math.random() - 0.5);
  const seen = new Set();
  const random = [];
  for (const p of pool) {
    if (!seen.has(p.id) && random.length < 10) {
      seen.add(p.id);
      random.push(p);
    }
  }

  res.json({ on_this_day: onThisDay, random });
});

module.exports = router;
