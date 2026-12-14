/* 海大就业导航 · 前端（信息表风格） */

const CHANNELS = {
  job:    { key: 'job',    short: '就业', file: 'data/jobs.json',    desc: '校招与社招：国央企、行业龙头、事务所、外企。' },
  intern: { key: 'intern', short: '实习', file: 'data/interns.json', desc: '大一大二也能投，按门槛分档：入门 / 进阶 / 核心。' },
  exam:   { key: 'exam',   short: '招考', file: 'data/exams.json',   desc: '公务员、选调、事业编、三支一扶、军队文职。' }
};

const MAJORS = {
  marine:  { label: '海洋·水产·食品',    short: '海洋食品' },
  tech:    { label: '机械·船舶·海工',    short: '机械船舶' },
  elec:    { label: '电子·信息·计算机',  short: '电子计算机' },
  energy:  { label: '能源·电力·材料',    short: '能源电力' },
  civ:     { label: '建筑·土木·交通',    short: '建筑土木' },
  bio:     { label: '生物·医药·化工',    short: '生物医药' },
  finance: { label: '财经·会计·金融',    short: '财经' },
  trade:   { label: '外贸·物流·零售',    short: '外贸物流' },
  gov:     { label: '法学·公共管理·编制', short: '法学公管' },
  media:   { label: '传媒·教育·艺术',    short: '传媒艺术' },
  general: { label: '综合·其他',         short: '综合' }
};

const NATURES = { soe: '国央企', foreign: '外企', private: '民企', public: '编制/公共' };
const NAT_CLS = { soe: 'soe', foreign: 'frgn', private: 'priv', public: 'pub' };

const REGIONS = {
  zj: '湛江', gz: '广州', sz: '深圳', fs: '佛山',
  dg: '东莞', zh: '珠海', gd: '广东其他', cn: '全国'
};

const PREF_KEY = 'haida.prefs';
const WATCH_KEY = 'haida.watch';

/* ---------------- 企业关注（到期提醒） ----------------
   说明：站内没有真实的企业网申截止日期，只有「往年招聘窗口」。
   所以提醒逻辑是「窗口结束月的 20 日提醒你去看官网确认」，
   不是假装知道官方截止日。文案必须说清这一点。 */
function getWatch() {
  try { return JSON.parse(localStorage.getItem(WATCH_KEY) || '[]'); } catch (e) { return []; }
}
function setWatch(list) {
  try { localStorage.setItem(WATCH_KEY, JSON.stringify(list)); } catch (e) {}
  document.dispatchEvent(new CustomEvent('watch:change'));
}
const isWatched = id => getWatch().some(x => x.id === id);

function toggleWatch(rec) {
  const list = getWatch();
  const i = list.findIndex(x => x.id === rec.id);
  if (i >= 0) list.splice(i, 1);
  else list.push(rec);
  setWatch(list);
  return i < 0;
}

/* 下一次窗口提醒日：结束月的 20 日；已过则顺延到明年 */
function nextRemindDate(endMonth) {
  const now = new Date(); now.setHours(0, 0, 0, 0);
  const m = Number(endMonth) || 0;
  if (!m) return null;
  let d = new Date(now.getFullYear(), m - 1, 20);
  if (d < now) d = new Date(now.getFullYear() + 1, m - 1, 20);
  return d;
}
const ymd = d => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
const ymd8 = d => '' + d.getFullYear() + String(d.getMonth() + 1).padStart(2, '0') + String(d.getDate()).padStart(2, '0');

/* ---------------- 工具 ---------------- */
const $ = (s, r) => (r || document).querySelector(s);
const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

/* 只放行 http/https，挡掉 javascript: 之类的伪协议 */
const safeUrl = u => {
  const s = String(u == null ? '' : u).trim();
  return /^https?:\/\//i.test(s) ? esc(s) : '';
};

async function loadJSON(p) {
  const r = await fetch(p, { cache: 'no-cache' });
  if (!r.ok) throw new Error(p);
  return r.json();
}

function todayStr() {
  const d = new Date();
  return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
}
function nowStr() {
  const d = new Date();
  return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0')
    + ' ' + String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0');
}
const md = s => { const p = String(s).split('-'); return { m: +p[1], d: +p[2] }; };
const daysUntil = s => Math.round((new Date(s + 'T00:00:00') - new Date(todayStr() + 'T00:00:00')) / 86400000);

function getPrefs() {
  try {
    return Object.assign({ nature: [], grades: [], region: [], city: '' }, JSON.parse(localStorage.getItem(PREF_KEY) || '{}'));
  } catch (e) { return { nature: [], grades: [], region: [], city: '' }; }
}
const setPrefs = p => localStorage.setItem(PREF_KEY, JSON.stringify(p));

/* ---------------- PWA ---------------- */
if ('serviceWorker' in navigator && location.protocol !== 'file:') {
  window.addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));
}

document.addEventListener('DOMContentLoaded', () => {
  const t = $('.menu-btn');
  if (t) t.addEventListener('click', () => $('#mainnav').classList.toggle('open'));
  const meta = $('#now-time');
  if (meta) meta.textContent = nowStr();

  const page = document.body.dataset.page;
  initHero();
  if (page === 'home') initHome();
  else if (page === 'browse') { initBrowse(); initMajorFinder(); initSidebarToggle(); }
  else if (page === 'calendar') { initCalendar(); initWatchPanel(); initSidebarToggle(); }
  else if (page === 'coop') initCoopForm();
  else initSidebarToggle();
});

/* ==========================================================
   表格行
   ========================================================== */
function jobRow(i, idx) {
  const url = safeUrl(i.url);
  const nat = i.nature ? `<span class="tg ${NAT_CLS[i.nature] || ''}">${esc(NATURES[i.nature] || '')}</span>` : '';
  const level = i.level ? `<span class="tg lvl">${esc(i.level)}</span>` : '';
  const grades = (i.grades || []).map(g => `<span class="tg grd">${esc(g)}届</span>`).join('');
  const sub = [i.sub, (i.majors || []).slice(0, 2).join('/')].filter(Boolean).join(' · ');
  const w = isWatched(i.id);

  return `<tr>
    <td class="c-no">${idx}</td>
    <td class="c-name">
      <div class="nm">${url ? `<a href="${url}" target="_blank" rel="noopener noreferrer">${esc(i.company)}</a>` : esc(i.company) + ' <span class="tg">官网待补</span>'}<button class="wb${w ? ' on' : ''}" type="button" data-id="${esc(i.id)}" data-name="${esc(i.company)}" data-end="${i.windowEnd || 0}" data-win="${esc(i.window || '')}" title="${w ? '取消关注' : '关注这家，窗口结束前提醒我'}" aria-label="关注 ${esc(i.company)}">${w ? '★' : '☆'}</button></div>
      <div class="sub">${esc(sub)}</div>
      ${i.note ? `<div class="note">${esc(i.note)}</div>` : ''}
    </td>
    <td class="c-nat">${nat}${level}</td>
    <td class="c-city">${esc(i.city || '—')}</td>
    <td class="c-grade">${grades}</td>
    <td class="c-win">${esc(i.window || '—')}</td>
    <td class="c-act">${url ? `<a class="${i.jobLink ? 'lk-job' : 'lk-site'}" href="${url}" target="_blank" rel="noopener noreferrer" title="${i.jobLink ? '直达官方招聘页' : '企业官网首页'}">${i.jobLink ? '招聘' : '官网'}</a>` : '—'}</td>
  </tr>`;
}

const THEAD = `<tr>
  <th style="width:34px;text-align:right">#</th>
  <th>企业 / 项目</th>
  <th style="width:62px">性质</th>
  <th style="width:108px">城市</th>
  <th style="width:82px">届别</th>
  <th style="width:104px">招聘节奏</th>
  <th style="width:44px;text-align:center">入口</th>
</tr>`;

/* 关注按钮：事件委托，表格重绘也不会丢绑定 */
function bindWatchClick(box) {
  if (!box || box.dataset.wb === '1') return;
  box.dataset.wb = '1';
  box.addEventListener('click', e => {
    const b = e.target.closest('.wb');
    if (!b) return;
    e.preventDefault();
    const on = toggleWatch({
      id: b.dataset.id,
      name: b.dataset.name,
      end: +b.dataset.end || 0,
      win: b.dataset.win || ''
    });
    b.classList.toggle('on', on);
    b.textContent = on ? '★' : '☆';
    b.title = on ? '取消关注' : '关注这家，窗口结束前提醒我';
  });
}

function renderTable(headEl, bodyEl, list, total) {
  if (headEl) headEl.innerHTML = THEAD;
  if (!list.length) {
    bodyEl.innerHTML = `<tr><td colspan="7" style="padding:40px;text-align:center;color:#666">
      没有匹配的记录。<a href="javascript:void(0)" id="empty-clear">清除全部条件</a>
    </td></tr>`;
    const ec = document.getElementById('empty-clear');
    if (ec) ec.addEventListener('click', () => {
      localStorage.removeItem(PREF_KEY);
      location.href = 'browse.html?channel=' + BROWSE.channel;
    });
    return;
  }
  bodyEl.innerHTML = list.map((i, n) => jobRow(i, n + 1)).join('');
  bindWatchClick(bodyEl);
  if (total > list.length) {
    bodyEl.innerHTML += `<tr><td colspan="7" style="padding:0;border-bottom:0">
      <button id="load-more" style="width:100%;padding:13px;border:0;border-top:1px solid #dcdfe3;background:#fbfcfd;color:#1e4c8a;font:inherit;font-size:13px;cursor:pointer">
        加载更多（还有 ${total - list.length} 条）
      </button></td></tr>`;
  }
}

/* ==========================================================
   首页
   ========================================================== */
async function initHome() {
  const keys = Object.keys(CHANNELS);
  const data = await Promise.all(keys.map(k => loadJSON(CHANNELS[k].file).catch(() => ({ items: null }))));
  const by = {};
  let failed = false;
  keys.forEach((k, i) => {
    by[k] = (data[i] && data[i].items) || [];
    if (!data[i] || !data[i].items) failed = true;
  });
  const all = [].concat(by.job, by.intern, by.exam);
  const jobs = by.job;

  // 焦点统计：按通道口径，三项相加 = 总量
  const fs = $('#focus-stats');
  if (fs) {
    fs.innerHTML = `
      <div><b>${by.job.length}</b><span>就业信息</span></div>
      <div><b>${by.intern.length}</b><span>实习信息</span></div>
      <div><b>${by.exam.length}</b><span>招考信息</span></div>`;
  }
  const tn = $('#total-num');
  if (tn) tn.textContent = all.length || '—';

  if (failed && all.length === 0) {
    const box = $('#mod-grid');
    if (box) box.innerHTML = '<div class="empty" style="grid-column:1/-1">数据加载失败，请检查网络后 <a href="index.html">重试</a></div>';
    return;
  }

  // 性质快筛（替代原来的「国央企」模块，避免维度重复）
  const chip = $('#chipbar');
  if (chip) {
    const cnt = {};
    jobs.forEach(i => { cnt[i.nature] = (cnt[i.nature] || 0) + 1; });
    chip.innerHTML = '<span class="lb">按性质快筛</span>' +
      Object.keys(NATURES).filter(k => cnt[k]).map(k =>
        `<a class="chip" href="browse.html?channel=job&nature=${k}">${NATURES[k]}<b>${cnt[k]}</b></a>`
      ).join('');
  }

  // ---- 五个专业群（仅就业通道，口径清晰） ----
  const has = (i, words) => words.some(w => String(i.sub || '').indexOf(w) > -1)
    || words.some(w => (i.tags || []).join('').indexOf(w) > -1);

  function pick(list, prefer, n) {
    const a = list.filter(prefer);
    const b = list.filter(i => !prefer(i));
    const merged = a.concat(b);
    const seenSub = {};
    const out = [];
    // 先按细分去重取，再补齐
    for (const it of merged) {
      if (out.length >= n) break;
      const key = it.sub || '';
      if (seenSub[key] >= 1 && out.length < n - 1) continue;
      seenSub[key] = (seenSub[key] || 0) + 1;
      out.push(it);
    }
    return out;
  }

  const MODS = [
    { title: '海洋·水产·食品', g: 'marine',
      prefer: i => has(i, ['水产', '饲料', '远洋', '渔', '种苗']) },
    { title: '机械·船舶·海工', g: 'tech',
      prefer: i => has(i, ['船', '海工', '风电', '装备', '机械']) },
    { title: '电子·信息·计算机', g: 'elec',
      prefer: i => has(i, ['半导体', '晶圆', '通信', '互联网', '软件', '电子']) },
    { title: '能源·电力·材料', g: 'energy',
      prefer: i => has(i, ['电网', '电力', '核电', '发电', '石化', '钢']) },
    { title: '建筑·土木·交通', g: 'civ',
      prefer: i => has(i, ['建筑', '土木', '地产', '港航', '交通']) },
    { title: '生物·医药·化工', g: 'bio',
      prefer: i => has(i, ['医药', '生物', '制药', '化工', '医疗']) },
    { title: '财经·会计·金融', g: 'finance',
      prefer: i => has(i, ['会计', '审计', '证券', '四大', '八大']) },
    { title: '外贸·物流·零售', g: 'trade',
      prefer: i => has(i, ['外贸', '物流', '零售', '餐饮', '酒店']) },
    { title: '法学·公共管理·编制', g: 'gov',
      prefer: i => has(i, ['律所', '法律', '公共', '编制', '社工']) },
    { title: '传媒·教育·艺术', g: 'media',
      prefer: i => has(i, ['传媒', '出版', '教育', '设计', '艺术']) }
  ];

  const grid = $('#mod-grid');
  if (grid) {
    grid.innerHTML = MODS.map(m => {
      const list = jobs.filter(i => i.majorGroup === m.g);
      const top = pick(list, m.prefer, 4);
      return `<div class="mod">
        <div class="mod-hd">
          <h3>${m.title} <span class="cnt">${list.length}</span></h3>
          <a href="browse.html?channel=job&major=${m.g}">→</a>
        </div>
        <div class="mod-body">
          ${top.map(i => `<a class="mi" href="browse.html?channel=job&q=${encodeURIComponent(i.company)}">
            <span class="nm">${esc(i.company)}</span>
            <span class="mt">${esc(REGIONS[i.region] || '')}</span>
          </a>`).join('')}
        </div>
      </div>`;
    }).join('');
  }

  // ---- 底部三模块 ----
  const extra = $('#mod-extra');
  if (extra) {
    const dedupe = (list, n) => {
      const seen = new Set(), out = [];
      for (const i of list) {
        const k = String(i.company).split(/[·（(]/)[0].trim();
        if (seen.has(k)) continue;
        seen.add(k); out.push(i);
        if (out.length >= n) break;
      }
      return out;
    };
    const mk = (title, list, href, n, badge) => `<div class="mod">
      <div class="mod-hd"><h3>${title} <span class="cnt">${list.length}</span></h3><a href="${href}">→</a></div>
      <div class="mod-body">
        ${dedupe(list, n).map(i => `<a class="mi" href="browse.html?channel=${esc(i.channel)}&q=${encodeURIComponent(String(i.company).split(/[·（(]/)[0].trim())}">
          <span class="nm">${esc(i.company)}</span>
          ${badge && i.level ? '<span class="dot-x">' + esc(i.level) + '</span>' : ''}
        </a>`).join('')}
      </div>
    </div>`;

    const regionRows = Object.keys(REGIONS).map(k => {
      const n = jobs.filter(i => i.region === k).length;
      return { k, n };
    }).filter(r => r.n > 0).sort((a, b) => b.n - a.n).slice(0, 5);

    extra.innerHTML =
      mk('实习信息', by.intern, 'browse.html?channel=intern', 5, true) +
      mk('招考信息', by.exam, 'browse.html?channel=exam', 5, false) +
      `<div class="mod">
        <div class="mod-hd"><h3>按地区看 <span class="cnt">${Object.keys(REGIONS).length}</span></h3><a href="browse.html?channel=job">→</a></div>
        <div class="mod-body">
          ${regionRows.map(r => `<a class="mi" href="browse.html?channel=job&region=${r.k}">
            <span class="nm">${REGIONS[r.k]}</span><span class="dot-x">${r.n}</span>
          </a>`).join('')}
        </div>
      </div>`;
  }

  // ---- 焦点区右栏 + 日历条 ----
  try {
    const ev = await loadJSON('data/events.json');
    const up = (ev.items || []).filter(e => daysUntil(e.date) >= 0).sort((a, b) => a.date.localeCompare(b.date));

    const fbox = $('#focus-events');
    if (fbox) {
      fbox.innerHTML = up.length
        ? up.slice(0, 3).map(e => {
            const { m, d } = md(e.date);
            const left = daysUntil(e.date);
            return `<a class="fs-row" href="${safeUrl(e.url)}" target="_blank" rel="noopener noreferrer">
              <span class="d">${m}月${d}日 · ${left === 0 ? '今天' : left + ' 天后'} · ${esc(e.time || '')}</span>
              <span class="t">${esc(e.title)}</span>
            </a>`;
          }).join('')
        : '<div style="font-size:12px;color:#9dbad8;padding:6px 0">近期暂无场次</div>';
    }

    const box = $('#event-list');
    if (box) box.innerHTML = up.length
      ? up.slice(0, 5).map(evRow).join('')
      : '<div style="padding:24px;text-align:center;color:#a6a6a6;font-size:12.5px">近期暂无场次</div>';
  } catch (e) { /* ignore */ }
}

function evRow(e) {
  const { m, d } = md(e.date);
  const left = daysUntil(e.date);
  const badge = left < 0 ? '已结束' : left === 0 ? '今天' : left === 1 ? '明天' : left + '天后';
  const kind = e.kind || '宣讲会';
  const cls = kind === '招聘会' ? 'jf' : kind === '线上宣讲' ? 'onl' : kind === '企业提醒' ? 'rw' : 'tc';
  const u = safeUrl(e.url);
  const meta = [e.time, e.place, e.campus].filter(Boolean).join(' · ');

  return `<div class="evrow${left < 0 ? ' past' : ''}">
    <div class="d"><b>${m}月${d}日</b><em>${badge}</em></div>
    <div class="m">
      <h4>${u ? `<a href="${u}" target="_blank" rel="noopener noreferrer">${esc(e.title)}</a>` : esc(e.title)}</h4>
      <p>${esc(meta)}</p>
    </div>
    <div class="t"><span class="kg ${cls}">${esc(kind)}</span></div>
  </div>`;
}

/* ==========================================================
   浏览页
   ========================================================== */
let BROWSE = { items: [], channel: 'job', major: '' };


/* ---------------- 窄屏筛选折叠 ---------------- */
function initSidebarToggle() {
  const btn = $('#sb-toggle'), sb = $('.sidebar');
  if (!btn || !sb) return;
  btn.addEventListener('click', () => {
    const open = sb.classList.toggle('open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    const t = btn.querySelector('.sb-tg-t');
    if (t) t.textContent = open ? '收起' : '展开';
  });
}

/* ---------------- 校园合作 · 需求表单 ---------------- */
const COOP_MAIL = 'a3164587947@163.com';

function coopText() {
  const f = $('#coop-form');
  if (!f) return null;
  const g = n => (f.querySelector('[name="' + n + '"]') || {}).value || '';
  const kinds = Array.from(f.querySelectorAll('input[name="kind"]:checked')).map(x => x.value);
  const org = g('org').trim(), person = g('person').trim(), contact = g('contact').trim();
  const when = g('when').trim(), desc = g('desc').trim();

  if (!org || !person || !contact) return { err: '企业名称、联系人、联系方式这三项请填一下' };

  const lines = [
    '企业/机构：' + org,
    '联系人：' + person,
    '联系方式：' + contact,
    '期望时间：' + (when || '未定'),
    '想要的项目：' + (kinds.length ? kinds.join('、') : '未选'),
    '',
    '需求说明：',
    desc || '（暂未填写）',
    '',
    '—— 来自 haida-career 校园合作页'
  ];
  return { subject: '校园合作咨询 · ' + org, body: lines.join('\n') };
}

function initCoopForm() {
  const f = $('#coop-form');
  if (!f) return;
  const hint = $('#cf-hint');

  f.addEventListener('submit', e => {
    e.preventDefault();
    const r = coopText();
    if (!r) return;
    if (r.err) { if (hint) { hint.textContent = r.err; hint.classList.remove('ok'); } return; }
    if (hint) { hint.textContent = '正在打开邮件客户端…'; hint.classList.remove('ok'); }
    location.href = 'mailto:' + COOP_MAIL
      + '?subject=' + encodeURIComponent(r.subject)
      + '&body=' + encodeURIComponent(r.body);
  });

  const copyBtn = $('#cf-copy');
  if (copyBtn) copyBtn.addEventListener('click', () => {
    const r = coopText();
    if (!r) return;
    if (r.err) { if (hint) { hint.textContent = r.err; hint.classList.remove('ok'); } return; }
    const text = r.subject + '\n\n' + r.body;
    const done = () => {
      if (!hint) return;
      hint.textContent = '已复制，粘到微信发给我就行';
      hint.classList.add('ok');
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(() => fallbackCopy(text, done));
    } else {
      fallbackCopy(text, done);
    }
  });

  function fallbackCopy(text, cb) {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.style.cssText = 'position:fixed;left:-9999px;top:0';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); cb(); } catch (e) {
      if (hint) { hint.textContent = '复制失败，请手动选中文字复制'; hint.classList.remove('ok'); }
    }
    document.body.removeChild(ta);
  }
}

/* ---------------- 按大类找（14 个大类覆盖全部专业） ---------------- */
async function initMajorFinder() {
  const box = $('#major-finder');
  if (!box) return;

  /* 先抓 URL 快照：initBrowse 渲染完会用 replaceState 重写地址 */
  const qs0 = new URLSearchParams(location.search);
  const channel = qs0.get('channel') || 'job';

  let dict;
  try { dict = await loadJSON('data/majors.json'); } catch (e) { box.hidden = true; return; }

  const qEl = $('#mf-q'), dropEl = $('#mf-drop'), curEl = $('#mf-cur'), chipsEl = $('#mf-chips');
  const broad = dict.broad || [];
  if (!broad.length) { box.hidden = true; return; }

  const byKey = {};
  broad.forEach(b => { byKey[b.key] = b; });

  /* 把专业名反查到大类，兼容老链接里的 pro=专业名 */
  function broadOfMajor(name) {
    if (!name) return null;
    for (const b of broad) if ((b.majors || []).includes(name)) return b;
    for (const b of broad) {
      const hit = (b.majors || []).find(m => m.includes(name) || name.includes(m));
      if (hit) return b;
    }
    return null;
  }

  const jump = key => {
    const b = byKey[key];
    if (!b) return;
    location.href = 'browse.html?channel=' + encodeURIComponent(channel)
      + '&major=' + encodeURIComponent(b.group) + '&broad=' + encodeURIComponent(b.key);
  };

  /* 一行大类按钮：不输入也能直接点 */
  if (chipsEl) {
    const curKey = qs0.get('broad') || (broadOfMajor(qs0.get('pro')) || {}).key || '';
    const total = (BROWSE.items || []).length;
    chipsEl.innerHTML = '<button class="mf-chip mf-all' + (curKey ? '' : ' on')
      + '" type="button" data-broad="">全部' + (total ? '<b>' + total + '</b>' : '') + '</button>'
      + broad.map(b =>
      '<button class="mf-chip' + (b.key === curKey ? ' on' : '') + '" type="button" data-broad="'
      + esc(b.key) + '">' + esc(b.name) + '<b>' + (b.majors || []).length + '</b></button>'
    ).join('');
    chipsEl.addEventListener('click', e => {
      const btn = e.target.closest('.mf-chip');
      if (!btn) return;
      if (!btn.dataset.broad) { location.href = 'browse.html?channel=' + encodeURIComponent(channel); return; }
      jump(btn.dataset.broad);
    });
  }

  /* 当前所处大类 */
  const curKey = qs0.get('broad') || (broadOfMajor(qs0.get('pro')) || {}).key || '';
  if (curKey && byKey[curKey]) {
    const b = byKey[curKey];
    const g = dict.groups[b.group] || {};
    /* 大类名与板块名常常几乎一样（如「中文·传媒·艺术·教育」），
       重复显示两遍反而啰嗦，名字相近时只留专业数 */
    const same = (g.label || '').replace(/[·\s]/g, '') === (b.name || '').replace(/[·\s]/g, '');
    curEl.innerHTML = '当前范围：<b>' + esc(b.name) + '</b>'
      + '<span class="mf-g">' + (same ? '' : esc(g.label || '') + ' · ')
      + (b.majors || []).length + ' 个专业</span>'
      + '<a href="browse.html?channel=' + esc(channel) + '">看全部</a>';
    curEl.hidden = false;
  } else {
    curEl.hidden = true;
  }

  /* 搜索：大类名 / 专业类名 / 专业名 都能命中，结果按大类返回 */
  function render(kw) {
    const k = (kw || '').trim();
    if (!k) { dropEl.hidden = true; return; }

    const scored = [];
    broad.forEach(b => {
      let score = 0, why = '';
      if (b.name.includes(k)) { score = 3; why = ''; }
      const catHit = (b.cats || []).find(c => c.includes(k));
      if (!score && catHit) { score = 2; why = catHit; }
      const mMatch = (b.majors || []).filter(m => m.includes(k));
      if (!score && mMatch.length) { score = 1; why = mMatch[0]; }
      if (score) scored.push({ b, score, why, n: mMatch.length });
    });
    scored.sort((x, y) => y.score - x.score);

    if (!scored.length) {
      dropEl.innerHTML = '<div class="mf-item muted">没找到「' + esc(k) + '」，直接点上面的板块按钮也行</div>';
      dropEl.hidden = false;
      return;
    }
    dropEl.innerHTML = scored.slice(0, 6).map(x => {
      const g = dict.groups[x.b.group] || {};
      const desc = x.why ? '含「' + x.why + '」等 ' + (x.b.majors || []).length + ' 个专业'
                         : (x.b.majors || []).length + ' 个专业 · ' + (x.b.hint || '');
      return '<button class="mf-item" type="button" data-broad="' + esc(x.b.key) + '">'
        + '<span class="mf-nm">' + esc(x.b.name) + '</span>'
        + '<span class="mf-tag">' + esc(g.short || '') + '</span>'
        + '<span class="mf-cat">' + esc(desc) + '</span>'
        + '</button>';
    }).join('');
    dropEl.hidden = false;
  }

  qEl.addEventListener('input', () => render(qEl.value));
  qEl.addEventListener('focus', () => { if (qEl.value.trim()) render(qEl.value); });
  qEl.addEventListener('keydown', e => {
    if (e.key === 'Enter') {
      const first = dropEl.querySelector('.mf-item[data-broad]');
      if (first) jump(first.dataset.broad);
    }
  });
  dropEl.addEventListener('click', e => {
    const b = e.target.closest('.mf-item');
    if (b && b.dataset.broad) jump(b.dataset.broad);
  });
  document.addEventListener('click', e => { if (!box.contains(e.target)) dropEl.hidden = true; });
}

async function initBrowse() {
  const qs = new URLSearchParams(location.search);
  const channel = CHANNELS[qs.get('channel')] ? qs.get('channel') : 'job';
  const major = MAJORS[qs.get('major')] ? qs.get('major') : '';
  BROWSE.channel = channel;
  BROWSE.major = major;

  const c = CHANNELS[channel];
  document.title = c.short + (major ? '·' + MAJORS[major].label : '') + ' · 海大就业导航';

  const h1 = $('#browse-title');
  if (h1) h1.textContent = c.short + '信息' + (major ? ' — ' + MAJORS[major].label : '');
  const pd = $('#browse-desc');
  if (pd) pd.textContent = major ? MAJORS[major].label + '方向的全部' + c.short + '信息。' : c.desc;

  const crumb = $('#crumb');
  if (crumb) crumb.innerHTML = `<a href="index.html">首页</a><span>›</span><a href="browse.html?channel=${channel}">${c.short}信息</a>` +
    (major ? `<span>›</span>${MAJORS[major].label}` : '');

  /* 板块标签已由「按大类找」取代；保留这段以防其他页面仍引用 */
  const tabsEl = $('#major-tabs');
  if (tabsEl) {
    tabsEl.innerHTML =
      `<a class="${major ? '' : 'on'}" href="browse.html?channel=${channel}">全部</a>` +
      Object.keys(MAJORS).map(k =>
        `<a class="${major === k ? 'on' : ''}" href="browse.html?channel=${channel}&major=${k}">${MAJORS[k].short}</a>`
      ).join('');
  }

  $$('.mainnav a').forEach(a => a.classList.remove('on'));
  const navA = $(`.mainnav a[data-channel="${channel}"]`);
  if (navA) navA.classList.add('on');

  try {
    const d = await loadJSON(c.file);
    BROWSE.items = d.items || [];
  } catch (e) {
    $('#job-grid').innerHTML = '<tr><td colspan="7" style="padding:30px;text-align:center;color:#a6a6a6">数据加载失败</td></tr>';
    return;
  }

  const q0 = qs.get('q');
  if (q0) { const fq = $('#f-q'); if (fq) fq.value = q0.slice(0, 60); }

  const splitParam = v => (v || '').split(',').map(x => x.trim()).filter(Boolean);
  const qNature = splitParam(qs.get('nature')).filter(k => NATURES[k]);
  const qRegion = splitParam(qs.get('region')).filter(k => REGIONS[k]);
  const qGrade = splitParam(qs.get('grade'));
  if (qNature.length || qRegion.length || qGrade.length) {
    setPrefs({ nature: qNature, region: qRegion, grades: qGrade, city: qs.get('city') || '' });
  }

  $('#f-q').addEventListener('input', () => renderJobs());
  $('#f-clear').addEventListener('click', () => {
    localStorage.removeItem(PREF_KEY);
    location.href = 'browse.html?channel=' + channel + (major ? '&major=' + major : '');
  });
  $('#f-city').addEventListener('change', () => { savePrefs(); renderJobs(); });

  buildSide();
  renderJobs();
}

function buildSide() {
  const scoped = BROWSE.items.filter(i => !BROWSE.major || i.majorGroup === BROWSE.major);
  const prefs = getPrefs();

  const grades = new Set();
  const cities = new Set();
  scoped.forEach(i => {
    (i.grades || []).forEach(g => grades.add(g));
    if (i.city) String(i.city).split('/').forEach(s => { const t = s.trim(); if (t) cities.add(t); });
  });

  $('#f-nature').innerHTML = Object.keys(NATURES).map(k => {
    const n = scoped.filter(i => i.nature === k).length;
    if (!n) return '';
    return `<label class="chk"><input type="checkbox" data-nature="${k}"${prefs.nature.includes(k) ? ' checked' : ''}><span>${NATURES[k]}</span><span class="n">${n}</span></label>`;
  }).join('');

  $('#f-region').innerHTML = Object.keys(REGIONS).map(k => {
    const n = scoped.filter(i => i.region === k).length;
    if (!n) return '';
    return `<label class="chk"><input type="checkbox" data-region="${k}"${(prefs.region || []).includes(k) ? ' checked' : ''}><span>${REGIONS[k]}</span><span class="n">${n}</span></label>`;
  }).join('');

  $('#f-grade').innerHTML = [...grades].sort().map(g =>
    `<label class="chk"><input type="checkbox" data-grade="${g}"${prefs.grades.includes(g) ? ' checked' : ''}><span>${g} 届</span></label>`
  ).join('');

  $('#f-city').innerHTML = '<option value="">全部城市</option>' +
    [...cities].sort((a, b) => a.localeCompare(b, 'zh'))
      .map(c => `<option value="${esc(c)}"${prefs.city === c ? ' selected' : ''}>${esc(c)}</option>`).join('');

  $$('.sidebar input[type=checkbox]').forEach(cb => cb.addEventListener('change', () => { savePrefs(); renderJobs(); }));
}

function savePrefs() {
  setPrefs({
    nature: $$('#f-nature input:checked').map(c => c.dataset.nature),
    region: $$('#f-region input:checked').map(c => c.dataset.region),
    grades: $$('#f-grade input:checked').map(c => c.dataset.grade),
    city: $('#f-city').value || ''
  });
  updateHint();
}

function updateHint() {
  const p = getPrefs();
  const parts = [];
  if (p.nature.length) parts.push(p.nature.map(k => NATURES[k]).join('、'));
  if ((p.region || []).length) parts.push(p.region.map(k => REGIONS[k]).join('、'));
  if (p.grades.length) parts.push(p.grades.join('、') + '届');
  if (p.city) parts.push(p.city);

  const el = $('#pref-hint');
  if (!el) return;
  el.innerHTML = parts.length
    ? `<span>当前筛选：<b>${esc(parts.join(' · '))}</b>（已记入本地，下次打开自动恢复）</span><a href="calendar.html">查看招聘日历</a>`
    : `<span>勾选左侧条件可缩小范围，选择结果会被记住，下次打开自动恢复。</span><span></span>`;
}

let SHOWN = 60;

function renderJobs(reset) {
  if (reset) SHOWN = 60;
  const p = getPrefs();
  const q = ($('#f-q').value || '').trim().toLowerCase();

  let list = BROWSE.items.slice();
  if (BROWSE.major) list = list.filter(i => i.majorGroup === BROWSE.major);
  if (p.nature.length) list = list.filter(i => p.nature.includes(i.nature));
  if ((p.region || []).length) list = list.filter(i => p.region.includes(i.region));
  if (p.grades.length) list = list.filter(i => (i.grades || []).some(g => p.grades.includes(g)));
  if (p.city) list = list.filter(i => String(i.city || '').includes(p.city));
  if (q) list = list.filter(i => [
    i.company, i.sub, i.city, i.note,
    (i.tags || []).join(' '), (i.majors || []).join(' '), (i.grades || []).join(' '),
    NATURES[i.nature] || '', REGIONS[i.region] || ''
  ].join(' ').toLowerCase().includes(q));

  const proSel = new URLSearchParams(location.search).get('pro') || '';
  if (proSel) {
    list.sort((a, b) => {
      const ai = (a.majors || []).includes(proSel) ? 0 : 1;
      const bi = (b.majors || []).includes(proSel) ? 0 : 1;
      return ai - bi;
    });
  }

  const cnt = $('#result-count');
  if (cnt) {
    cnt.innerHTML = list.length > SHOWN
      ? `显示 <b>${SHOWN}</b> / 共 <b>${list.length}</b> 条`
      : `共 <b>${list.length}</b> 条`;
  }

  renderTable($('#job-head'), $('#job-grid'), list.slice(0, SHOWN), list.length);

  const lm = document.getElementById('load-more');
  if (lm) lm.addEventListener('click', () => { SHOWN += 60; renderJobs(); });

  // 同步筛选到 URL（便于分享）
  if (BROWSE.channel) {
    const u = new URLSearchParams();
    u.set('channel', BROWSE.channel);
    if (BROWSE.major) u.set('major', BROWSE.major);
    const _b = new URLSearchParams(location.search).get('broad');
    if (_b) u.set('broad', _b);
    if (p.nature.length) u.set('nature', p.nature.join(','));
    if ((p.region || []).length) u.set('region', p.region.join(','));
    if (p.grades.length) u.set('grade', p.grades.join(','));
    if (p.city) u.set('city', p.city);
    if (q) u.set('q', q);
    // 带上「按专业找」的专业参数，否则一渲染就被这行重写丢掉
    const keepPro = new URLSearchParams(location.search).get('pro');
    if (keepPro) u.set('pro', keepPro);
    history.replaceState(null, '', 'browse.html?' + u.toString());
  }

  updateHint();
}

/* ==========================================================
   日历页
   ========================================================== */
const CAL_KINDS = [['', '全部'], ['宣讲会', '宣讲会'], ['招聘会', '招聘会'], ['线上宣讲', '线上宣讲'], ['企业提醒', '企业提醒']];

async function initCalendar() {
  const grid = $('#cal-grid');
  if (!grid) return;

  let data;
  try { data = await loadJSON('data/events.json'); }
  catch (e) {
    grid.innerHTML = '<div class="empty" style="grid-column:1/-1">数据加载失败</div>';
    return;
  }

  const all = data.items || [];
  const base = all.filter(e => e.date).sort((a, b) => a.date.localeCompare(b.date));

  /* 已关注的公司：把「往年窗口结束月的提醒日」也做成日历条目，
     这样月历里既看得到学校宣讲会，也看得到自己关心的企业节点。 */
  const watchItems = () => getWatch().map(it => {
    const d = nextRemindDate(it.end);
    if (!d) return null;
    return {
      id: 'w-' + it.id, date: ymd(d), time: '',
      title: it.name + ' · 往年 ' + it.end + ' 月截止',
      kind: '企业提醒', place: '去官网确认今年时间',
      campus: '', url: '', watch: true
    };
  }).filter(Boolean);

  let dated = base.concat(watchItems()).sort((a, b) => a.date.localeCompare(b.date));
  const anns = all.filter(e => !e.date && e.kind === '招聘公告');
  const today = todayStr();

  // 默认落在「下一个有场次的月份」，避免月初打开看到空日历
  const future = dated.filter(e => e.date >= today);
  const st = { month: today.slice(0, 7), kind: '', sel: today };
  if (future.length && !future.some(e => e.date.slice(0, 7) === st.month)) {
    st.month = future[0].date.slice(0, 7);
    st.sel = future[0].date;
  }

  const upd = $('#cal-updated2');
  if (upd) upd.textContent = data.updated || todayStr();
  const cnt = $('#cal-count');
  if (cnt) cnt.textContent = future.length;

  const hint = $('#cal-pref');
  if (hint) {
    hint.innerHTML = `<span>共 <b>${dated.length}</b> 场有日期记录，其中未来 <b>${future.length}</b> 场。数据每日从学校就业网同步。</span>`
      + '<a href="https://gdou.jysd.com/teachin" target="_blank" rel="noopener">就业网原始页 ↗</a>';
  }

  const shown = () => st.kind ? dated.filter(e => e.kind === st.kind) : dated;

  function renderKinds() {
    $('#cal-kinds').innerHTML = CAL_KINDS.map(([k, label]) => {
      const n = k ? dated.filter(e => e.kind === k).length : dated.length;
      return `<button class="kcal${st.kind === k ? ' on' : ''}" data-kind="${k}">${label}<b>${n}</b></button>`;
    }).join('');
    $$('#cal-kinds .kcal').forEach(b => b.addEventListener('click', () => {
      st.kind = b.dataset.kind;
      renderKinds(); renderGrid(); renderUpcoming();
    }));
  }

  function renderGrid() {
    const [y, m] = st.month.split('-').map(Number);
    $('#cal-month').textContent = y + ' 年 ' + m + ' 月';

    const first = new Date(y, m - 1, 1).getDay();      // 0=周日
    const pad = (first + 6) % 7;                        // 周一为一周起始
    const days = new Date(y, m, 0).getDate();

    const map = {};
    shown().forEach(e => { (map[e.date] = map[e.date] || []).push(e); });

    const cells = [];
    for (let i = 0; i < pad; i++) cells.push('<div class="cal-cell out"></div>');
    for (let d = 1; d <= days; d++) {
      const ds = st.month + '-' + String(d).padStart(2, '0');
      const list = map[ds] || [];
      const cls = ['cal-cell'];
      if (ds === today) cls.push('today');
      if (ds === st.sel) cls.push('sel');
      if (list.length) cls.push('has');
      cells.push(`<div class="${cls.join(' ')}" data-date="${ds}">
        <b>${d}</b>
        ${list.slice(0, 2).map(e => `<span class="cd${e.kind === '招聘会' ? ' jf' : e.kind === '线上宣讲' ? ' onl' : e.kind === '企业提醒' ? ' rw' : ''}">${esc(String(e.title).slice(0, 9))}</span>`).join('')}
        ${list.length > 2 ? `<span class="cd more">+${list.length - 2}</span>` : ''}
      </div>`);
    }
    while (cells.length % 7) cells.push('<div class="cal-cell out"></div>');
    grid.innerHTML = cells.join('');

    $$('#cal-grid .cal-cell[data-date]').forEach(c => c.addEventListener('click', () => {
      st.sel = c.dataset.date;
      renderGrid(); renderDay();
    }));
  }

  function renderDay() {
    const box = $('#cal-day');
    const hd = $('#cal-day-hd');
    const list = shown().filter(e => e.date === st.sel);
    const { m, d } = md(st.sel);
    const wd = '日一二三四五六'[new Date(st.sel + 'T00:00:00').getDay()];
    if (hd) hd.innerHTML = `${m} 月 ${d} 日 · 周${wd}`
      + `<span style="float:right;font-weight:400;color:#808080">${list.length ? list.length + ' 场' : '无场次'}</span>`;
    box.innerHTML = list.length
      ? list.map(evRow).join('')
      : '<div class="cal-empty">这天没有安排场次，点日历上带色块的日子看看。</div>';
  }

  function renderUpcoming() {
    const box = $('#cal-upcoming');
    const list = shown().filter(e => e.date >= today).slice(0, 8);
    box.innerHTML = list.length
      ? list.map(evRow).join('')
      : '<div class="cal-empty">近期没有新场次。春季学期开学后会陆续更新。</div>';
  }

  function renderAnns() {
    const box = $('#cal-ann');
    box.innerHTML = anns.length
      ? anns.slice(0, 12).map(a => `<div class="evrow">
          <div class="d"><b>${esc((a.pubDate || '').slice(5).replace('-', '.'))}</b><em>发布</em></div>
          <div class="m"><h4><a href="${esc(a.url)}" target="_blank" rel="noopener noreferrer">${esc(a.title)}</a></h4></div>
          <div class="t"><span class="kg ann">公告</span></div>
        </div>`).join('')
      : '<div class="cal-empty">暂无公告。</div>';
  }

  $('#cal-prev').addEventListener('click', () => {
    st.month = shiftMonth(st.month, -1);
    st.sel = st.month === today.slice(0, 7) ? today : st.month + '-01';
    renderGrid(); renderDay();
  });
  $('#cal-next').addEventListener('click', () => {
    st.month = shiftMonth(st.month, 1);
    st.sel = st.month === today.slice(0, 7) ? today : st.month + '-01';
    renderGrid(); renderDay();
  });
  $('#cal-today').addEventListener('click', () => {
    st.month = today.slice(0, 7); st.sel = today; renderGrid(); renderDay();
  });

  renderKinds(); renderGrid(); renderDay(); renderUpcoming(); renderAnns();

  /* 关注变化后，月历里的「企业提醒」要跟着更新，不必刷新整页 */
  document.addEventListener('watch:change', () => {
    dated = base.concat(watchItems()).sort((a, b) => a.date.localeCompare(b.date));
    const cntEl = $('#cal-count');
    if (cntEl) cntEl.textContent = dated.filter(e => e.date >= todayStr()).length;
    renderKinds(); renderGrid(); renderDay(); renderUpcoming();
  });
}

function shiftMonth(ym, delta) {
  let [y, m] = ym.split('-').map(Number);
  m += delta;
  while (m < 1) { m += 12; y -= 1; }
  while (m > 12) { m -= 12; y += 1; }
  return y + '-' + String(m).padStart(2, '0');
}


/* ---------------- 企业校招提醒面板 ---------------- */
function escICS(s) {
  return String(s == null ? '' : s)
    .replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n');
}

function makeICS(list) {
  const pad = n => String(n).padStart(2, '0');
  const d0 = new Date();
  const stamp = d0.getUTCFullYear() + pad(d0.getUTCMonth() + 1) + pad(d0.getUTCDate()) + 'T'
    + pad(d0.getUTCHours()) + pad(d0.getUTCMinutes()) + pad(d0.getUTCSeconds()) + 'Z';
  const out = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//haida-career//watch//CN', 'CALSCALE:GREGORIAN'];
  list.forEach(it => {
    const d = nextRemindDate(it.end);
    if (!d) return;
    out.push('BEGIN:VEVENT');
    out.push('UID:' + it.id + '-' + ymd8(d) + '@haida-career');
    out.push('DTSTAMP:' + stamp);
    out.push('DTSTART;VALUE=DATE:' + ymd8(d));
    out.push('DTEND;VALUE=DATE:' + ymd8(new Date(d.getTime() + 86400000)));
    out.push('SUMMARY:' + escICS(it.name + ' 校招窗口往年 ' + it.end + ' 月结束'));
    out.push('DESCRIPTION:' + escICS('这是往年规律的提醒，不是官方截止日期。请打开官网确认今年的具体时间。'));
    out.push('BEGIN:VALARM');
    out.push('TRIGGER:-PT9H');
    out.push('ACTION:DISPLAY');
    out.push('DESCRIPTION:' + escICS(it.name + ' 校招窗口提醒'));
    out.push('END:VALARM');
    out.push('END:VEVENT');
  });
  out.push('END:VCALENDAR');
  /* RFC 5545：单行不超过 75 个八位组，超出部分用「空格 + 续行」折行。
     不折行时部分手机日历会解析失败（实测最长一行 162 字节）。 */
  return out.map(foldICS).join('\r\n') + '\r\n';
}

function foldICS(line) {
  const bytes = s => {
    let n = 0;
    for (let i = 0; i < s.length; i++) {
      const c = s.charCodeAt(i);
      n += c < 0x80 ? 1 : c < 0x800 ? 2 : 3;
    }
    return n;
  };
  if (bytes(line) <= 73) return line;
  const parts = [];
  let cur = '';
  for (const ch of line) {
    if (bytes(cur + ch) > 73) { parts.push(cur); cur = ' ' + ch; }
    else cur += ch;
  }
  if (cur) parts.push(cur);
  return parts.join('\r\n');
}

async function initWatchPanel() {
  const panel = $('#watch-panel');
  if (!panel) return;

  let jobs = [];
  try {
    const d = await loadJSON('data/jobs.json');
    jobs = d.items || [];
  } catch (e) {
    panel.querySelector('.panel-bd').innerHTML = '<div class="wp-empty">数据加载失败，刷新再试。</div>';
    return;
  }

  const qEl = $('#wp-q'), resEl = $('#wp-result'), mineEl = $('#wp-mine'),
    icsBtn = $('#wp-ics'), hintEl = $('#wp-hint');

  function rowOf(it, removable) {
    const on = isWatched(it.id);
    const nd = nextRemindDate(it.end);
    const dateCell = `<span class="wp-date">${nd ? ymd(nd) : '—'}</span>`;
    return `<div class="wp-row">
      <span class="wp-nm">${esc(it.name)}</span>
      <span class="wp-win">${esc(it.win || '窗口未知')}</span>
      ${removable
        ? dateCell + `<button class="wp-x" type="button" data-id="${esc(it.id)}" aria-label="取消关注">×</button>`
        : `<button class="wb${on ? ' on' : ''}" type="button" data-id="${esc(it.id)}" data-name="${esc(it.name)}" data-end="${it.end || 0}" data-win="${esc(it.win || '')}" aria-label="关注 ${esc(it.name)}">${on ? '★' : '☆'}</button>`}
    </div>`;
  }

  function renderMine() {
    const list = getWatch();
    if (!list.length) {
      mineEl.innerHTML = '<div class="wp-empty">还没有关注任何公司。在上面搜一家，点 ★ 就行。</div>';
      icsBtn.disabled = true;
      hintEl.textContent = '导出的 .ics 可在手机日历里定时提醒';
      return;
    }
    mineEl.innerHTML = `<div class="wp-hd">已关注 ${list.length} 家 <span>提醒日按往年窗口推算</span></div>`
      + list.map(it => rowOf(it, true)).join('');
    icsBtn.disabled = false;
    hintEl.textContent = '导入后手机日历会在提醒日当天弹出';
  }

  function renderResult() {
    const k = (qEl.value || '').trim();
    if (!k) { resEl.innerHTML = ''; return; }
    const hit = jobs.filter(i => (i.company || '').includes(k)).slice(0, 8);
    if (!hit.length) {
      resEl.innerHTML = `<div class="wp-empty">没找到「${esc(k)}」。换个更短的关键词，或在「就业信息」里搜。</div>`;
      return;
    }
    resEl.innerHTML = `<div class="wp-hd">匹配 ${hit.length} 家</div>`
      + hit.map(i => rowOf({ id: i.id, name: i.company, end: i.windowEnd, win: i.window }, false)).join('');
  }

  qEl.addEventListener('input', renderResult);

  panel.addEventListener('click', e => {
    const x = e.target.closest('.wp-x');
    if (x) {
      setWatch(getWatch().filter(i => i.id !== x.dataset.id));
      return;
    }
    const b = e.target.closest('.wb');
    if (!b) return;
    toggleWatch({
      id: b.dataset.id,
      name: b.dataset.name,
      end: +b.dataset.end || 0,
      win: b.dataset.win || ''
    });
  });

  document.addEventListener('watch:change', () => { renderMine(); renderResult(); });

  icsBtn.addEventListener('click', () => {
    const list = getWatch();
    if (!list.length) return;
    const blob = new Blob([makeICS(list)], { type: 'text/calendar;charset=utf-8' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = '海大就业提醒.ics';
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 3000);
  });

  renderMine();
}

/* ---------------- 首页轮播 ---------------- */
function initHero() {
  const hero = document.getElementById('hero');
  if (!hero) return;
  const slides = Array.from(hero.querySelectorAll('.slide'));
  const dots = Array.from(hero.querySelectorAll('.slide-dots i'));
  if (slides.length < 2) return;

  let idx = 0, timer = null;

  function go(n) {
    idx = (n + slides.length) % slides.length;
    slides.forEach((s, i) => s.classList.toggle('on', i === idx));
    dots.forEach((d, i) => d.classList.toggle('on', i === idx));
  }
  function start() {
    stop();
    timer = setInterval(() => go(idx + 1), 6000);
  }
  function stop() { if (timer) { clearInterval(timer); timer = null; } }

  const prev = hero.querySelector('.slide-arrow.prev');
  const next = hero.querySelector('.slide-arrow.next');
  if (prev) prev.addEventListener('click', e => { e.preventDefault(); go(idx - 1); start(); });
  if (next) next.addEventListener('click', e => { e.preventDefault(); go(idx + 1); start(); });
  dots.forEach((d, i) => d.addEventListener('click', () => { go(i); start(); }));

  hero.addEventListener('mouseenter', stop);
  hero.addEventListener('mouseleave', start);
  start();
}
