const WORKER_URL = process.env.WORKER_URL || 'http://localhost:8001';

async function scanFolder(data) {
  const res = await fetch(`${WORKER_URL}/scan`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Worker error' }));
    throw new Error(err.detail || 'Worker error');
  }
  return res.json();
}

module.exports = { scanFolder };
