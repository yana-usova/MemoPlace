const grid = document.getElementById('albumsGrid');
const loading = document.getElementById('loading');
const emptyState = document.getElementById('emptyState');
const modalOverlay = document.getElementById('modalOverlay');
const formError = document.getElementById('formError');
const submitBtn = document.getElementById('submitBtn');

async function loadAlbums() {
  const res = await fetch('/api/albums');
  const albums = await res.json();
  loading.style.display = 'none';

  if (albums.length === 0) {
    emptyState.style.display = 'block';
    return;
  }

  grid.innerHTML = albums.map((a) => `
    <a class="album-card" href="/album.html?id=${a.id}">
      ${a.cover_photo_id
        ? `<img class="album-cover" src="/api/photos/thumbnail/${a.cover_photo_id}" alt="${escHtml(a.title)}" loading="lazy">`
        : `<div class="album-cover-placeholder">📷</div>`}
      <div class="album-info">
        <div class="album-title">${escHtml(a.title)}</div>
        <div class="album-meta">
          ${a.date ? `<span>${formatDate(a.date)}</span>` : ''}
          ${a.location ? `<span>${escHtml(a.location)}</span>` : ''}
        </div>
        ${a.description ? `<div class="album-description">${escHtml(a.description)}</div>` : ''}
      </div>
    </a>
  `).join('');
}

document.getElementById('addAlbumBtn').addEventListener('click', () => {
  modalOverlay.classList.add('open');
});

document.getElementById('cancelBtn').addEventListener('click', closeModal);
modalOverlay.addEventListener('click', (e) => {
  if (e.target === modalOverlay) closeModal();
});

function closeModal() {
  modalOverlay.classList.remove('open');
  document.getElementById('addAlbumForm').reset();
  formError.classList.remove('show');
}

document.getElementById('addAlbumForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  formError.classList.remove('show');
  submitBtn.disabled = true;
  submitBtn.textContent = 'Создаём...';

  const body = {
    folder_path: document.getElementById('folderPath').value.trim(),
    title: document.getElementById('albumTitle').value.trim(),
    description: document.getElementById('albumDescription').value.trim(),
    location: document.getElementById('albumLocation').value.trim(),
  };

  try {
    const res = await fetch('/api/albums', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || 'Ошибка');
    closeModal();
    loadAlbums();
  } catch (err) {
    formError.textContent = err.message;
    formError.classList.add('show');
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = 'Создать';
  }
});

function escHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function formatDate(dateStr) {
  try {
    return new Date(dateStr).toLocaleDateString('ru-RU', { day: 'numeric', month: 'long', year: 'numeric' });
  } catch {
    return dateStr;
  }
}

loadAlbums();
