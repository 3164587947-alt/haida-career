/* 用 IIFE 包起来：避免和 app.js 的顶层 const（esc / $ / loadJSON）冲突 */
(function () {

/* 我的专业对口清单 · 生成与分享
   设计目标：让「查自己的专业」这件事，天然值得转给同学。
   所以产物是一张能直接发群里的图，而不是一个只能自己看的页面。 */

const S = {
  dict: null,
  items: [],
  cur: null,
};

const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c =>
  ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

const $ = s => document.querySelector(s);

async function loadJSON(p) {
  const r = await fetch(p, { cache: 'no-cache' });
  if (!r.ok) throw new Error(p);
  return r.json();
}

/* 「水产养殖学」→「水产养殖」：去掉学位后缀，方便和企业的专业词对齐 */
function core(word) {
  return String(word || '')
    .replace(/(学|技术|工程|管理|科学)$/g, '')
    .replace(/(与|及)/g, '')
    .trim();
}

function matchBroad(q) {
  const k = (q || '').trim();
  if (!k) return null;
  const bs = S.dict.broad || [];
  // 1) 专业名精确
  for (const b of bs) if ((b.majors || []).includes(k)) return b;
  // 2) 专业类名精确
  for (const b of bs) if ((b.cats || []).includes(k)) return b;
  // 3) 大类名包含
  for (const b of bs) if (b.name.includes(k)) return b;
  // 4) 专业名包含
  for (const b of bs) {
    const hit = (b.majors || []).find(m => m.includes(k) || k.includes(m));
    if (hit) return b;
  }
  // 5) 专业类名包含
  for (const b of bs) {
    const hit = (b.cats || []).find(c => c.includes(k) || k.includes(c));
    if (hit) return b;
  }
  return null;
}

/* 在某大类里算「明确写了我这个专业方向」的企业 */
function tightHits(broad, word) {
  const k = core(word);
  if (!k || k.length < 2) return [];
  return S.items.filter(i => {
    if (i.majorGroup !== broad.group) return false;
    return (i.majors || []).some(m => {
      const mc = core(m);
      return mc && (mc.includes(k) || k.includes(mc));
    });
  });
}

function render(broad, word) {
  const g = S.dict.groups[broad.group] || {};
  const inGroup = S.items.filter(i => i.majorGroup === broad.group);
  const tight = tightHits(broad, word);
  const zj = inGroup.filter(i => i.region === 'zj');
  const tightZj = tight.filter(i => i.region === 'zj');

  S.cur = { broad, word, inGroup, tight, zj, tightZj, g };

  const top = (tight.length ? tight : inGroup).slice(0, 5);

  $('#sp-result').hidden = false;
  $('#sp-empty').hidden = true;

  $('#sp-word').textContent = word;
  $('#sp-group').textContent = '属于「' + broad.name + '」· ' + g.label;

  $('#sp-figs').innerHTML =
    '<div><b>' + inGroup.length + '</b><em>这个板块的企业</em></div>' +
    '<div><b>' + tight.length + '</b><em>明确写这个方向</em></div>' +
    '<div><b>' + zj.length + '</b><em>在湛江本地</em></div>' +
    '<div><b>' + tightZj.length + '</b><em>本地且对口</em></div>';

  $('#sp-list').innerHTML = top.map(i => {
    const u = i.url && i.url !== '#' ? i.url : '';
    const nm = u
      ? '<a href="' + esc(u) + '" target="_blank" rel="noopener noreferrer">' + esc(i.company) + '</a>'
      : esc(i.company);
    const meta = [i.sub, i.city].filter(Boolean).join(' · ');
    return '<li><div class="sl-main">' + nm
      + (meta ? '<em>' + esc(meta) + '</em>' : '') + '</div></li>';
  }).join('');

  $('#sp-note').textContent = tight.length
    ? '上面 ' + top.length + ' 家是「对口专业里明确写了这个方向」的企业，按库内顺序列出，不代表排名。'
    : '库里还没有企业明确写「' + word + '」，下面按整个板块列出，仍然可以参考。';

  const url = location.origin + location.pathname + '?pro=' + encodeURIComponent(word);
  $('#sp-link').value = url;
  $('#sp-actions').hidden = false;
}

function drawCard() {
  if (!S.cur) return;
  const { broad, word, inGroup, tight, zj, tightZj } = S.cur;
  const W = 720, R = 2, PAD = 36, IN = 42;
  const FONT = '"Microsoft YaHei", "PingFang SC", "Hiragino Sans GB", sans-serif';

  const top = (tight.length ? tight : inGroup).slice(0, 5);

  /* 先用一个临时画布量文字，算出这张图到底要多高——
     固定高度会出现一大片空白，发到群里很难看。 */
  const m = document.createElement('canvas').getContext('2d');
  const nameLines = wrap(m, word, W - PAD * 2 - IN * 2, 'bold 44px ' + FONT);
  const nName = Math.min(2, nameLines.length);

  const L = PAD + IN, RX = W - PAD - IN;
  let y = PAD + 64;
  const nameBase = [];
  for (let i = 0; i < nName; i++) { y += (i === 0 ? 62 : 56); nameBase.push(y); }
  y += 50;                       // 归属行
  const figBase = y + 18 + 30;   // 数字基线
  y = figBase + 62;              // 数字块结束
  const divY = y + 8;
  y = divY + 34;                 // 副标题基线
  y += 6;
  const itemBase = [];
  top.forEach(() => { y += 34; itemBase.push(y); });
  const contentEnd = y;

  const H = contentEnd + 196 + PAD;

  const c = document.createElement('canvas');
  c.width = W * R; c.height = H * R;
  const x = c.getContext('2d');
  x.scale(R, R);

  // 背景 + 卡片
  x.fillStyle = '#eef2f7'; x.fillRect(0, 0, W, H);
  const cw = W - PAD * 2, ch = H - PAD * 2;
  x.fillStyle = '#ffffff';
  x.beginPath();
  if (x.roundRect) x.roundRect(PAD, PAD, cw, ch, 24); else x.rect(PAD, PAD, cw, ch);
  x.fill();

  // 顶部色条
  const grad = x.createLinearGradient(L, 0, RX, 0);
  grad.addColorStop(0, '#1c3d6e'); grad.addColorStop(1, '#2a5b8d');
  x.fillStyle = grad;
  x.beginPath();
  if (x.roundRect) x.roundRect(PAD, PAD, cw, 8, { tl: 24, tr: 24, br: 0, bl: 0 });
  else x.rect(PAD, PAD, cw, 8);
  x.fill();

  // 小标题
  x.fillStyle = '#9aa1a9'; x.font = '15px ' + FONT;
  x.fillText('海大就业导航 · 我的专业对口清单', L, PAD + 64);

  // 专业名
  x.fillStyle = '#15181c'; x.font = 'bold 44px ' + FONT;
  nameLines.slice(0, 2).forEach((line, i) => x.fillText(line, L, nameBase[i]));

  // 归属
  x.fillStyle = '#7a818a'; x.font = '17px ' + FONT;
  x.fillText('属于「' + broad.name + '」', L, nameBase[nName - 1] + 50);

  // 四个数字
  const figs = [
    [inGroup.length, '板块企业'],
    [tight.length, '明确对口'],
    [zj.length, '湛江本地'],
    [tightZj.length, '本地且对口'],
  ];
  const bw = (RX - L) / figs.length;
  figs.forEach(([n, label], idx) => {
    const fx = L + bw * idx;
    x.fillStyle = idx === 1 ? '#1c3d6e' : '#15181c';
    x.font = 'bold 40px ' + FONT;
    x.fillText(String(n), fx, figBase);
    x.fillStyle = '#9aa1a9'; x.font = '14px ' + FONT;
    x.fillText(label, fx, figBase + 26);
  });

  // 分隔线
  x.strokeStyle = '#eff1f4'; x.lineWidth = 1;
  x.beginPath(); x.moveTo(L, divY); x.lineTo(RX, divY); x.stroke();

  // 副标题
  x.fillStyle = '#8d939b'; x.font = '14px ' + FONT;
  x.fillText(tight.length ? '明确写这个方向的企业' : '板块内企业', L, divY + 34);

  // 企业列表
  top.forEach((i, idx) => {
    const by = itemBase[idx];
    x.fillStyle = '#c9d5e4'; x.font = 'bold 15px ' + FONT;
    x.fillText(String(idx + 1), L, by);
    x.fillStyle = '#15181c'; x.font = '19px ' + FONT;
    x.fillText(clip(x, i.company, cw - IN * 2 - 150, '19px ' + FONT), L + 24, by);
    const city = i.city || '';
    x.fillStyle = '#9aa1a9'; x.font = '14px ' + FONT;
    x.fillText(city, RX - x.measureText(city).width, by);
  });

  // 底部
  const fy = contentEnd + 24;
  x.strokeStyle = '#eff1f4';
  x.beginPath(); x.moveTo(L, fy); x.lineTo(RX, fy); x.stroke();

  x.fillStyle = '#15181c'; x.font = 'bold 20px ' + FONT;
  x.fillText('想知道你能投哪家，问我', L, fy + 42);
  x.fillStyle = '#7a818a'; x.font = '15px ' + FONT;
  x.fillText('微信扫码，一对一聊岗位与简历', L, fy + 70);
  x.fillStyle = '#a8aeb6'; x.font = '13px ' + FONT;
  x.fillText('数据截至 ' + (S.updated || '') + ' · 共 ' + S.items.length + ' 条岗位信息', L, fy + 98);
  x.fillText('学生端永久免费 · 不代投简历', L, fy + 120);

  return new Promise(resolve => {
    const img = new Image();
    img.onload = () => {
      const qs = 108, qx = RX - qs, qy = fy + 22;
      x.fillStyle = '#fff'; x.fillRect(qx - 6, qy - 6, qs + 12, qs + 12);
      x.drawImage(img, qx, qy, qs, qs);
      resolve(c);
    };
    img.onerror = () => resolve(c);
    img.src = 'assets/qr-wechat.png';
  });
}

function wrap(ctx, text, maxW, font) {
  ctx.font = font;
  const out = []; let cur = '';
  for (const ch of String(text)) {
    if (ctx.measureText(cur + ch).width > maxW && cur) { out.push(cur); cur = ch; }
    else cur += ch;
  }
  if (cur) out.push(cur);
  return out;
}

function clip(ctx, text, maxW, font) {
  ctx.font = font;
  let s = String(text);
  if (ctx.measureText(s).width <= maxW) return s;
  while (s.length > 1 && ctx.measureText(s + '…').width > maxW) s = s.slice(0, -1);
  return s + '…';
}

function bind() {
  const box = $('#sp-box');
  if (!box) return;

  const qEl = $('#sp-q'), dropEl = $('#sp-drop');

  function renderDrop(kw) {
    const k = (kw || '').trim();
    if (!k) { dropEl.hidden = true; return; }
    const flat = [];
    (S.dict.broad || []).forEach(b => (b.majors || []).forEach(m => flat.push({ m, b })));
    const hit = flat.filter(f => f.m.includes(k)).slice(0, 7);
    if (!hit.length) { dropEl.hidden = true; return; }
    dropEl.innerHTML = hit.map(f =>
      '<button class="mf-item" type="button" data-pro="' + esc(f.m) + '">' +
      '<span class="mf-nm">' + esc(f.m) + '</span>' +
      '<span class="mf-tag">' + esc(f.b.name) + '</span></button>').join('');
    dropEl.hidden = false;
  }

  qEl.addEventListener('input', () => renderDrop(qEl.value));
  qEl.addEventListener('keydown', e => {
    if (e.key === 'Enter') { e.preventDefault(); go(qEl.value); }
  });
  dropEl.addEventListener('click', e => {
    const b = e.target.closest('.mf-item');
    if (!b) return;
    qEl.value = b.dataset.pro;
    dropEl.hidden = true;
    go(b.dataset.pro);
  });
  document.addEventListener('click', e => { if (!box.contains(e.target)) dropEl.hidden = true; });

  $('#sp-go').addEventListener('click', () => go(qEl.value));

  function go(word) {
    const w = (word || '').trim();
    if (!w) return;
    const broad = matchBroad(w);
    if (!broad) {
      $('#sp-empty').hidden = false;
      $('#sp-result').hidden = true;
      $('#sp-empty').textContent = '没找到「' + w + '」。试试写专业全名，比如「水产养殖学」「会计学」「汉语言文学」。';
      return;
    }
    history.replaceState(null, '', '?pro=' + encodeURIComponent(w));
    render(broad, w);
  }

  // 保存图片
  $('#sp-save').addEventListener('click', async () => {
    const btn = $('#sp-save');
    btn.disabled = true;
    btn.textContent = '生成中…';
    try {
      const c = await drawCard();
      const a = document.createElement('a');
      a.download = '广海对口清单-' + (S.cur ? S.cur.word : '') + '.png';
      a.href = c.toDataURL('image/png');
      a.click();
      btn.textContent = '已保存图片';
    } catch (e) {
      btn.textContent = '生成失败，可截图保存';
    }
    setTimeout(() => { btn.disabled = false; btn.textContent = '保存成图片'; }, 2200);
  });

  // 复制链接
  $('#sp-copy').addEventListener('click', () => {
    const v = $('#sp-link');
    v.select();
    const done = () => {
      const t = $('#sp-tip');
      t.textContent = '链接已复制，发到班级群就行';
      t.classList.add('ok');
      setTimeout(() => { t.textContent = ''; t.classList.remove('ok'); }, 2600);
    };
    if (navigator.clipboard) navigator.clipboard.writeText(v.value).then(done).catch(() => {
      try { document.execCommand('copy'); done(); } catch (e) {}
    });
    else { try { document.execCommand('copy'); done(); } catch (e) {} }
  });

  // 系统分享（手机）
  const sh = $('#sp-share');
  if (navigator.share && sh) {
    sh.hidden = false;
    sh.addEventListener('click', () => {
      navigator.share({
        title: '我的专业对口清单 · 海大就业导航',
        text: '我学' + (S.cur ? S.cur.word : '') + '，对口 ' + (S.cur ? S.cur.tight.length || S.cur.inGroup.length : '') + ' 家企业',
        url: $('#sp-link').value,
      }).catch(() => {});
    });
  }

  // URL 带 pro 直接渲染
  const pre = new URLSearchParams(location.search).get('pro');
  if (pre) { qEl.value = pre; go(pre); }
}

async function init() {
  try {
    S.dict = await loadJSON('data/majors.json');
    const [j, i, e] = await Promise.all([
      loadJSON('data/jobs.json'), loadJSON('data/interns.json'), loadJSON('data/exams.json')
    ]);
    S.items = (j.items || []).concat(i.items || [], e.items || []);
    S.updated = j.updated || e.updated || '';
    bind();
  } catch (err) {
    const box = $('#sp-box');
    if (box) box.innerHTML = '<p class="sp-err">数据加载失败，刷新一次试试。</p>';
  }
}

document.addEventListener('DOMContentLoaded', init);

})();
