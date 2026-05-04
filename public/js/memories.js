const loading = document.getElementById('loading');
const content = document.getElementById('content');
const onThisDayGrid = document.getElementById('onThisDayGrid');
const onThisDaySection = document.getElementById('onThisDaySection');
const randomGrid = document.getElementById('randomGrid');

async function load() {
  const res = await fetch('/api/memories');
  const data = await res.json();
  loading.style.display = 'none';
  content.style.display = 'block';

  if (data.on_this_day.length === 0) {
    onThisDaySection.style.display = 'none';
  } else {
    onThisDayGrid.innerHTML = data.on_this_day.map((p) => `
      <div>
        <span class="years-ago-badge">${p.years_ago} ${yearWord(p.years_ago)} назад</span>
        <img class="photo-thumb" src="/api/photos/thumbnail/${p.id}" alt=""
             onclick="openPhoto('${p.id}', '${escAttr(p.file_path)}')" loading="lazy">
      </div>
    `).join('');
  }

  if (data.random.length === 0) {
    randomGrid.innerHTML = '<div class="empty-state"><p>Добавьте фото, чтобы увидеть воспоминания</p></div>';
  } else {
    randomGrid.innerHTML = data.random.map((p) => `
      <img class="photo-thumb" src="/api/photos/thumbnail/${p.id}" alt=""
           onclick="openPhoto('${p.id}', '${escAttr(p.file_path)}')" loading="lazy">
    `).join('');
  }
}

function openPhoto(photoId, filePath) {
  window.open(`/media/${encodeURIComponent(filePath)}`, '_blank');
}

function yearWord(n) {
  if (n === 1) return 'год';
  if (n >= 2 && n <= 4) return 'года';
  return 'лет';
}

function escAttr(str) {
  return String(str || '').replace(/'/g, "\\'").replace(/"/g, '&quot;');
}

load();
