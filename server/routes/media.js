const { Router } = require('express');
const path = require('path');
const fs = require('fs');

const router = Router();

router.get('/*', (req, res) => {
  const filePath = req.params[0];
  if (!filePath || filePath.includes('..')) {
    return res.status(400).json({ error: 'Invalid path' });
  }
  const abs = path.resolve('/', filePath);
  if (!fs.existsSync(abs)) return res.status(404).json({ error: 'File not found' });
  res.sendFile(abs);
});

module.exports = router;
