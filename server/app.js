const express = require('express');
const path = require('path');

const app = express();
app.use(express.json());
app.use(express.static(path.join(__dirname, '../public')));
app.use('/thumbnails', express.static(path.join(__dirname, '../thumbnails')));
app.use('/api/albums', require('./routes/albums'));
app.use('/api/photos', require('./routes/photos'));
app.use('/api/memories', require('./routes/memories'));
app.use('/media', require('./routes/media'));

module.exports = app;
