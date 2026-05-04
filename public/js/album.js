const params = new URLSearchParams(location.search);
const albumId = params.get('id');
let currentPhotoId = null;

const photosGrid = document.getElementById('photosGrid');
const loading = document.getElementById('loading');
const lightbox = document.getElementById('lightbox');
const lightboxMedia = document.getElementById('lightboxMedia');
const weightSlider = document.getElementById('weightSlider');
const weightValue = document.getElementById('weightValue');
const photoDescription = document.getElementById('photoDescription');
const photoLocation = document.getElementById('photoLocation');
const photoDate = document.getElementById('photoDate');

async function init() {
  if (!albumId) { location.href = '/'; return; }

  const [albumRes, photosRes] = await Promise.all([
    fetch(`/api/albums`),
    fetch(`/api/photos/${albumId}`),
  ]);
  const albums = await albumRes.json();
  const photos = await photosRes.json();
  const album = albums.find((a) => a.id === albumId);

  loading.style.display = 'none';

  if (album) {
    document.title = `${album.title} — MemoPlace`;
    document.getElementById('albumHeader').innerHTML = `
      <h2 style="font-size:1.8rem;font-weight:700">${escHtml(album.title)}</h2>
      <div style="color:#888;font-size:0.9rem;margin-top:4px">
        ${album.date ? formatDate(album.date) : ''}
        ${album.location ? ' · ' + escHtml(album.location) : ''}
      </div>
      ${album.description ? `<p style="margin-top:12px;color:#555">${escHtml(album.description)}</p>` : ''}
    `;
  }

  if (photos.length === 0) {
    photosGrid.innerHTML = '<div class="empty-state"><h2>Нет фото</h2></div>';
    return;
  }

  photosGrid.innerHTML = photos.map((p) => `
    <div class="photo-item" data-id="${p.id}" data-type="${p.type}"
         data-path="${escAttr(p.file_path)}" data-thumb="${escAttr(p.thumbnail_path)}">
      ${p.thumbnail_path
        ? `<img src="/api/photos/thumbnail/${p.id}" alt="" loading="lazy">`
        : `<div style="width:100%;aspect-ratio:1;background:#e8e8e8;display:flex;align-items:center;justify-content:center;font-size:2rem">${p.type === 'video' ? '🎬' : '📷'}</div>`}
      ${p.type === 'video' ? '<span class="video-badge">▶ Видео</span>' : ''}
    </div>
  `).join('');

  photosGrid.addEventListener('click', (e) => {
    const item = e.target.closest('.photo-item');
    if (!item) return;
    openLightbox(item.dataset.id, item.dataset.type, item.dataset.path);
  });
}

async function openLightbox(photoId, type, filePath) {
  currentPhotoId = photoId;
  const res = await fetch(`/api/photos/${albumId}`);
  const photos = await res.json();
  const photo = photos.find((p) => p.id === photoId);
  if (!photo) return;

  if (type === 'video') {
    lightboxMedia.innerHTML = `<video controls src="/media/${encodeURIComponent(filePath)}"></video>`;
  } else {
    lightboxMedia.innerHTML = `<img src="/media/${encodeURIComponent(filePath)}" alt="">`;
  }

  weightSlider.value = photo.weight || 3;
  weightValue.textContent = `${photo.weight || 3} / 5`;
  photoDescription.value = photo.description || '';
  photoLocation.value = photo.location || '';
  photoDate.value = photo.date ? photo.date.slice(0, 10) : '';

  lightbox.classList.add('open');
}

weightSlider.addEventListener('input', () => {
  weightValue.textContent = `${weightSlider.value} / 5`;
});

document.getElementById('lightboxClose').addEventListener('click', () => {
  lightbox.classList.remove('open');
  currentPhotoId = null;
});

lightbox.addEventListener('click', (e) => {
  if (e.target === lightbox) {
    lightbox.classList.remove('open');
    currentPhotoId = null;
  }
});

document.getElementById('savePhotoBtn').addEventListener('click', async () => {
  if (!currentPhotoId) return;
  await fetch(`/api/photos/${currentPhotoId}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      weight: weightSlider.value,
      description: photoDescription.value,
      location: photoLocation.value,
      date: photoDate.value,
    }),
  });
  lightbox.classList.remove('open');
});

document.getElementById('setCoverBtn').addEventListener('click', async () => {
  if (!currentPhotoId) return;
  await fetch(`/api/photos/${currentPhotoId}/cover`, { method: 'POST' });
  lightbox.classList.remove('open');
});

function escHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;')
    .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function escAttr(str) { return escHtml(str || ''); }

function formatDate(dateStr) {
  try {
    return new Date(dateStr).toLocaleDateString('ru-RU', { day: 'numeric', month: 'long', year: 'numeric' });
  } catch { return dateStr; }
}

init();
