let currentPage = 1;
let totalPages = 0;
let totalEntries = 0;
let allEntries = [];
let pollTimer = null;
let searchTimer = null;

async function api(url) {
  const r = await fetch(url);
  return r.json();
}

async function doStart() {
  const r = await api('/api/action/start');
  if (r.success) {
    document.getElementById('btn-start').disabled = true;
    document.getElementById('btn-stop').disabled = false;
    startPolling();
  }
  updateStatus();
}

async function doStop() {
  await api('/api/action/stop');
  document.getElementById('btn-start').disabled = false;
  document.getElementById('btn-stop').disabled = true;
  stopPolling();
  loadEntries();
  updateStatus();
}

async function doCert() {
  const r = await api('/api/action/cert');
  updateStatus();
  alert(r.success ? t('certOkMsg') : t('certFailMsg') + r.message);
}

async function doClear() {
  await api('/api/action/clear');
  allEntries = [];
  totalEntries = 0;
  currentPage = 1;
  renderList([]);
  renderDetail(null);
  updateStatus();
}

function doExport() {
  window.open('/api/action/export', '_blank');
}

async function updateStatus() {
  const s = await api('/api/status');
  document.getElementById('badge-proxy').textContent = s.running ? t('proxyOn') : t('proxyOff');
  document.getElementById('badge-proxy').className = 'badge ' + (s.running ? 'badge-green' : 'badge-red');
  document.getElementById('badge-cert').textContent = s.cert_installed ? t('certOk') : t('noCert');
  document.getElementById('badge-cert').className = 'badge ' + (s.cert_installed ? 'badge-green' : 'badge-red');
  document.getElementById('badge-admin').textContent = s.is_admin ? t('admin') : t('notAdmin');
  document.getElementById('badge-admin').className = 'badge ' + (s.is_admin ? 'badge-green' : 'badge-yellow');
  document.getElementById('btn-start').disabled = s.running;
  document.getElementById('btn-stop').disabled = !s.running;
  if (s.running) {
    startPolling();
  }
  if (s.start_time) {
    var txt = t('startedAt') + ' ' + s.start_time + ' | PID ' + s.pid;
    if (s.restarted) txt += ' (restarted)';
    document.getElementById('stat-info').textContent = txt;
  }
  if (s.last_capture) {
    document.getElementById('badge-count').textContent = s.last_capture.count + ' ' + t('entries');
  }
}

async function loadDomains() {
  const domains = await api('/api/domains');
  const sel = document.getElementById('filter-domain');
  const cur = sel.value;
  sel.innerHTML = '<option value="" id="opt-all-domains">' + t('allDomains') + '</option>';
  domains.forEach(function(d) {
    const opt = document.createElement('option');
    opt.value = d[0]; opt.textContent = d[0] + ' (' + d[1] + ')';
    sel.appendChild(opt);
  });
  sel.value = cur;
}

async function loadEntries() {
  const method = document.getElementById('filter-method').value;
  const domain = document.getElementById('filter-domain').value;
  const search = document.getElementById('filter-search').value;
  let url = '/api/entries?page=' + currentPage + '&per_page=50';
  if (method) url += '&method=' + method;
  if (domain) url += '&domain=' + encodeURIComponent(domain);
  if (search) url += '&search=' + encodeURIComponent(search);
  const r = await api(url);
  allEntries = r.entries;
  totalEntries = r.total;
  totalPages = r.pages;
  currentPage = r.page;
  renderList(r.entries);
  document.getElementById('page-info').textContent =
    t('page') + ' ' + r.page + ' / ' + r.pages + ' (' + r.total + ' ' + t('total') + ')';
  document.getElementById('badge-count').textContent = r.total + ' ' + t('entries');
}

function renderList(entries) {
  const el = document.getElementById('entries-list');
  if (!entries.length) {
    el.innerHTML = '<div class="empty-state">' + t('noData') + '</div>';
    return;
  }
  el.innerHTML = entries.map(function(e, i) {
    const globalIdx = (currentPage - 1) * 50 + i;
    const cls = 'method-' + e.method;
    const scls = (e.status >= 200 && e.status < 300) ? 'status-ok' : 'status-err';
    const shortUrl = e.url.length > 80 ? e.url.substring(0, 80) + '...' : e.url;
    return '<div class="entry-row" data-idx="' + globalIdx + '" onclick="showDetail(' + globalIdx + ')">'
      + '<span class="method ' + cls + '">' + e.method + '</span>'
      + '<span class="status ' + scls + '">' + e.status + '</span>'
      + '<span class="time">' + (e.timestamp || '') + '</span>'
      + '<div class="url">' + escHtml(shortUrl) + '</div>'
      + '</div>';
  }).join('');
}

async function showDetail(globalIdx) {
  document.querySelectorAll('.entry-row').forEach(function(r) { r.classList.remove('active'); });
  const row = document.querySelector('[data-idx="' + globalIdx + '"]');
  if (row) row.classList.add('active');
  const r = await api('/api/entry/' + globalIdx);
  renderDetail(r);
}

function renderDetail(e) {
  const el = document.getElementById('detail-content');
  const empty = document.getElementById('empty-detail');
  if (!e) { el.style.display = 'none'; empty.style.display = 'flex'; return; }
  empty.style.display = 'none'; el.style.display = 'block';

  let html = '';
  html += '<div class="detail-section"><h3>' + t('request') + '</h3>';
  html += '<pre>' + escHtml(e.method + ' ' + e.url) + '</pre>';
  if (e.content_type) html += '<pre>Content-Type: ' + escHtml(e.content_type) + '</pre>';
  if (e.request_body) {
    html += '<h3 style="margin-top:12px">' + t('requestBody') + '</h3>';
    html += '<pre>' + formatBody(e.request_body) + '</pre>';
  }
  html += '</div>';

  html += '<div class="detail-section"><h3>' + t('response') + '</h3>';
  html += '<pre>Status: ' + e.status + '</pre>';
  if (e.response_body) {
    html += '<h3 style="margin-top:12px">' + t('responseBody') + '</h3>';
    html += '<pre>' + formatBody(e.response_body) + '</pre>';
  } else if (e.response_body_length) {
    html += '<pre>[' + t('binaryData') + ', ' + e.response_body_length + ' bytes]</pre>';
  }
  html += '</div>';

  el.innerHTML = html;
}

function formatBody(body) {
  try {
    const obj = JSON.parse(body);
    return escHtml(JSON.stringify(obj, null, 2));
  } catch(e) { return escHtml(body); }
}

function escHtml(s) {
  const d = document.createElement('div');
  d.textContent = s || '';
  return d.innerHTML;
}

function prevPage() { if (currentPage > 1) { currentPage--; loadEntries(); } }
function nextPage() { if (currentPage < totalPages) { currentPage++; loadEntries(); } }

function debounceSearch() {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(function() { currentPage = 1; loadEntries(); }, 300);
}

function startPolling() {
  stopPolling();
  pollTimer = setInterval(function() {
    loadEntries();
    loadDomains();
    updateStatus();
  }, 2000);
}

function stopPolling() {
  if (pollTimer) { clearInterval(pollTimer); pollTimer = null; }
}

// Init
applyLang();
updateStatus();
loadEntries();
loadDomains();
