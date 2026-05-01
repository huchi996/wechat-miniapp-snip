const LANG = {
  en: {
    btnStart: 'Start Capture',
    btnStop: 'Stop',
    btnCert: 'Install Cert',
    btnClear: 'Clear',
    btnExport: 'Export JSON',
    btnPrev: 'Prev',
    btnNext: 'Next',
    allMethods: 'All Methods',
    allDomains: 'All Domains',
    searchPlaceholder: 'Search URL or body...',
    ready: 'Ready',
    proxyOn: 'proxy ON',
    proxyOff: 'proxy OFF',
    certOk: 'cert OK',
    noCert: 'no cert',
    admin: 'admin',
    notAdmin: 'not admin',
    noData: 'No captured data',
    selectEntry: 'Select an entry to view details',
    request: 'Request',
    requestBody: 'Request Body',
    response: 'Response',
    responseBody: 'Response Body',
    binaryData: 'Binary data',
    startedAt: 'Started at',
    certOkMsg: 'Cert installed!',
    certFailMsg: 'Cert failed: ',
    entries: 'entries',
    total: 'total',
    page: 'Page',
  },
  zh: {
    btnStart: '开始抓包',
    btnStop: '停止',
    btnCert: '安装证书',
    btnClear: '清空',
    btnExport: '导出 JSON',
    btnPrev: '上一页',
    btnNext: '下一页',
    allMethods: '所有方法',
    allDomains: '所有域名',
    searchPlaceholder: '搜索 URL 或内容...',
    ready: '就绪',
    proxyOn: '代理 开',
    proxyOff: '代理 关',
    certOk: '证书 OK',
    noCert: '无证书',
    admin: '管理员',
    notAdmin: '非管理员',
    noData: '暂无抓包数据',
    selectEntry: '点击左侧记录查看详情',
    request: '请求',
    requestBody: '请求体',
    response: '响应',
    responseBody: '响应体',
    binaryData: '二进制数据',
    startedAt: '开始于',
    certOkMsg: '证书安装成功！',
    certFailMsg: '证书安装失败：',
    entries: '条',
    total: '条',
    page: '第',
  }
};

let lang = localStorage.getItem('snip-lang') || 'en';
if (lang !== 'en' && lang !== 'zh') lang = 'en';

function t(key) { return LANG[lang][key] || LANG.en[key] || key; }

function toggleLang() {
  lang = lang === 'en' ? 'zh' : 'en';
  localStorage.setItem('snip-lang', lang);
  applyLang();
  updateStatus();
  loadEntries();
  loadDomains();
}

function applyLang() {
  document.getElementById('btn-lang').textContent = lang === 'en' ? 'EN' : '中文';
  document.getElementById('btn-start').textContent = t('btnStart');
  document.getElementById('btn-stop').textContent = t('btnStop');
  document.getElementById('btn-cert').textContent = t('btnCert');
  document.getElementById('btn-clear').textContent = t('btnClear');
  document.getElementById('btn-export').textContent = t('btnExport');
  document.getElementById('btn-prev').textContent = t('btnPrev');
  document.getElementById('btn-next').textContent = t('btnNext');
  document.getElementById('opt-all-methods').textContent = t('allMethods');
  document.getElementById('opt-all-domains').textContent = t('allDomains');
  document.getElementById('filter-search').placeholder = t('searchPlaceholder');
  document.getElementById('empty-detail').textContent = t('selectEntry');
  document.getElementById('stat-info').textContent = t('ready');
}
