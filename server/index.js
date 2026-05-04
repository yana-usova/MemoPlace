const app = require('./app');
const { client } = require('./lib/redis');

async function start() {
  await client.connect();
  app.listen(3000, () => console.log('MemoPlace running on http://localhost:3000'));
}

start();
