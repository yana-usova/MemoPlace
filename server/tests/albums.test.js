const request = require('supertest');

jest.mock('../lib/redis', () => ({
  client: {
    zRange: jest.fn(),
    hGetAll: jest.fn(),
  },
}));
jest.mock('../lib/worker', () => ({
  scanFolder: jest.fn(),
}));

const express = require('express');
const albumsRouter = require('../routes/albums');
const { client } = require('../lib/redis');
const { scanFolder } = require('../lib/worker');

const app = express();
app.use(express.json());
app.use('/api/albums', albumsRouter);

beforeEach(() => jest.clearAllMocks());

test('GET /api/albums returns list', async () => {
  client.zRange.mockResolvedValue(['a1']);
  client.hGetAll.mockResolvedValue({
    title: 'Rome', description: 'Trip', date: '2024-06-15',
    location: 'Rome', cover_photo_id: 'p1', folder_path: '/photos',
  });

  const res = await request(app).get('/api/albums');

  expect(res.status).toBe(200);
  expect(res.body).toHaveLength(1);
  expect(res.body[0].title).toBe('Rome');
  expect(res.body[0].id).toBe('a1');
});

test('GET /api/albums filters empty entries', async () => {
  client.zRange.mockResolvedValue(['a1', 'a2']);
  client.hGetAll
    .mockResolvedValueOnce({ title: 'Rome' })
    .mockResolvedValueOnce({});

  const res = await request(app).get('/api/albums');

  expect(res.status).toBe(200);
  expect(res.body).toHaveLength(1);
});

test('POST /api/albums calls worker and returns result', async () => {
  scanFolder.mockResolvedValue({ album: { id: 'a1', title: 'Test' }, photos: [] });

  const res = await request(app)
    .post('/api/albums')
    .send({ folder_path: '/photos', title: 'Test' });

  expect(res.status).toBe(200);
  expect(res.body.album.title).toBe('Test');
  expect(scanFolder).toHaveBeenCalledWith({
    folder_path: '/photos', title: 'Test', description: undefined, location: undefined,
  });
});

test('POST /api/albums returns 400 if folder_path missing', async () => {
  const res = await request(app).post('/api/albums').send({ title: 'Test' });
  expect(res.status).toBe(400);
});

test('POST /api/albums returns 400 if title missing', async () => {
  const res = await request(app).post('/api/albums').send({ folder_path: '/photos' });
  expect(res.status).toBe(400);
});

test('POST /api/albums returns 400 on worker error', async () => {
  scanFolder.mockRejectedValue(new Error('Folder not found'));
  const res = await request(app)
    .post('/api/albums')
    .send({ folder_path: '/bad', title: 'Test' });
  expect(res.status).toBe(400);
  expect(res.body.error).toBe('Folder not found');
});
