const request = require('supertest');

jest.mock('../lib/redis', () => ({
  client: {
    zRange: jest.fn(),
    hGetAll: jest.fn(),
  },
}));

const express = require('express');
const memoriesRouter = require('../routes/memories');
const { client } = require('../lib/redis');

const app = express();
app.use(express.json());
app.use('/api/memories', memoriesRouter);

beforeEach(() => jest.clearAllMocks());

test('GET /api/memories returns on_this_day and random', async () => {
  client.zRange.mockResolvedValue([]);
  const res = await request(app).get('/api/memories');
  expect(res.status).toBe(200);
  expect(res.body).toHaveProperty('on_this_day');
  expect(res.body).toHaveProperty('random');
  expect(Array.isArray(res.body.on_this_day)).toBe(true);
  expect(Array.isArray(res.body.random)).toBe(true);
});

test('GET /api/memories includes photos from 1 year ago on same day', async () => {
  const now = new Date();
  const oneYearAgo = new Date(now);
  oneYearAgo.setFullYear(now.getFullYear() - 1);
  const dateStr = oneYearAgo.toISOString().slice(0, 10);

  client.zRange.mockResolvedValue(['p1']);
  client.hGetAll.mockResolvedValue({
    file_path: '/img.jpg', thumbnail_path: '/t.jpg',
    type: 'photo', weight: '3', date: dateStr, location: 'Rome', description: '',
  });

  const res = await request(app).get('/api/memories');

  expect(res.status).toBe(200);
  expect(res.body.on_this_day).toHaveLength(1);
  expect(res.body.on_this_day[0].years_ago).toBe(1);
});

test('GET /api/memories includes photos in weighted random', async () => {
  client.zRange.mockResolvedValue(['p1']);
  client.hGetAll.mockResolvedValue({
    file_path: '/img.jpg', thumbnail_path: '/t.jpg',
    type: 'photo', weight: '5', date: '2020-01-01', location: '', description: '',
  });

  const res = await request(app).get('/api/memories');

  expect(res.body.random).toHaveLength(1);
  expect(res.body.random[0].id).toBe('p1');
});
