const request = require('supertest');

jest.mock('../lib/redis', () => ({
  client: {
    lRange: jest.fn(),
    hGetAll: jest.fn(),
    hSet: jest.fn(),
  },
}));

const express = require('express');
const photosRouter = require('../routes/photos');
const { client } = require('../lib/redis');

const app = express();
app.use(express.json());
app.use('/api/photos', photosRouter);

beforeEach(() => jest.clearAllMocks());

test('GET /api/photos/:albumId returns photos', async () => {
  client.lRange.mockResolvedValue(['p1']);
  client.hGetAll.mockResolvedValue({
    file_path: '/img.jpg', thumbnail_path: '/thumbs/img_thumb.jpg',
    type: 'photo', weight: '3', date: '2024-06-15', location: 'Rome', description: '',
  });

  const res = await request(app).get('/api/photos/a1');

  expect(res.status).toBe(200);
  expect(res.body).toHaveLength(1);
  expect(res.body[0].id).toBe('p1');
  expect(res.body[0].type).toBe('photo');
});

test('PATCH /api/photos/:photoId updates allowed fields', async () => {
  client.hSet.mockResolvedValue(1);
  const res = await request(app)
    .patch('/api/photos/p1')
    .send({ weight: '5', description: 'Nice shot' });
  expect(res.status).toBe(200);
  expect(client.hSet).toHaveBeenCalledWith('photo:p1', { weight: '5', description: 'Nice shot' });
});

test('PATCH /api/photos/:photoId ignores disallowed fields', async () => {
  client.hSet.mockResolvedValue(1);
  await request(app)
    .patch('/api/photos/p1')
    .send({ weight: '5', file_path: '/hack', album_id: 'other' });
  const call = client.hSet.mock.calls[0][1];
  expect(call).not.toHaveProperty('file_path');
  expect(call).not.toHaveProperty('album_id');
  expect(call).toHaveProperty('weight', '5');
});

test('POST /api/photos/:photoId/cover sets album cover', async () => {
  client.hGetAll.mockResolvedValue({ album_id: 'a1', file_path: '/img.jpg' });
  client.hSet.mockResolvedValue(1);

  const res = await request(app).post('/api/photos/p1/cover');

  expect(res.status).toBe(200);
  expect(client.hSet).toHaveBeenCalledWith('album:a1', 'cover_photo_id', 'p1');
});

test('POST /api/photos/:photoId/cover returns 404 if photo missing', async () => {
  client.hGetAll.mockResolvedValue({});
  const res = await request(app).post('/api/photos/bad/cover');
  expect(res.status).toBe(404);
});
