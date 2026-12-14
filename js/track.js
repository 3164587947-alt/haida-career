/* 轻量埋点 v1
   设计原则：
   1. 统一入口 hcTrack(name, data)，未来换后端只改 ENDPOINT 一处
   2. 默认落 localStorage，零后端也能用；配置 ENDPOINT 后同时上报
   3. 只记动作，不记任何个人信息（无手机号、无姓名、无 cookie 追踪）
   4. 全部失败静默，绝不影响页面 */
(function () {
  'use strict';

  var KEY = 'hc_events_v1';
  var MAX = 2000;                                  // 本地最多存 2000 条
  var ENDPOINT = window.HC_TRACK_ENDPOINT || '';   // 上线后填上报地址，如 https://api.xxx.com/track

  var sid = (function () {
    try {
      var k = 'hc_sid';
      var v = sessionStorage.getItem(k);
      if (!v) {
        v = Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
        sessionStorage.setItem(k, v);
      }
      return v;
    } catch (e) { return 'na'; }
  })();

  function save(rec) {
    try {
      var arr = JSON.parse(localStorage.getItem(KEY) || '[]');
      arr.push(rec);
      if (arr.length > MAX) arr = arr.slice(arr.length - MAX);
      localStorage.setItem(KEY, JSON.stringify(arr));
    } catch (e) {}
  }

  function send(rec) {
    if (ENDPOINT) {
      try {
        fetch(ENDPOINT, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(rec),
          keepalive: true,
          mode: 'cors'
        }).catch(function () {});
      } catch (e) {}
    }
    save(rec);
  }

  function track(name, data) {
    send({
      t: new Date().toISOString(),
      e: name,
      p: location.pathname + location.search,
      ref: document.referrer || '',
      sid: sid,
      d: data || {}
    });
  }

  window.hcTrack = track;

  // ① 页面浏览
  track('page_view');

  // ② 点击委托：外链 / 邮件 / 电话
  document.addEventListener('click', function (ev) {
    var el = ev.target;
    while (el && el !== document.body) {
      if (el.tagName === 'A') break;
      el = el.parentNode;
    }
    if (!el || el.tagName !== 'A') return;

    var href = el.getAttribute('href') || '';
    if (/^mailto:/i.test(href)) { track('contact_mail'); return; }
    if (/^tel:/i.test(href)) { track('contact_tel'); return; }

    if (/^https?:/i.test(href)) {
      try {
        var u = new URL(href, location.href);
        if (u.origin !== location.origin) {
          track('out_link', { host: u.hostname, href: href.slice(0, 200) });
        }
      } catch (e) {}
    }
  }, true);

  // ③ 导出：任意页面加 ?track=export 即可下载 JSON
  try {
    if (/[?&]track=export/.test(location.search)) {
      var data = localStorage.getItem(KEY) || '[]';
      var blob = new Blob([data], { type: 'application/json' });
      var a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'hc-events-' + new Date().toISOString().slice(0, 10) + '.json';
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
    }
  } catch (e) {}
})();
