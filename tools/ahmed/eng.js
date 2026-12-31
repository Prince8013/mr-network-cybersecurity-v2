/* Mr Network License 1.0 — Copyright (c) 2026 Ahmed Hamdi (المهندس أحمد حمدي)
   ابتكار وتطوير المهندس أحمد حمدي — Mr Network Cybersecurity
   مساعدات مشتركة لأدوات قسم «أدوات المهندس». كل الحساب في المتصفح. */
var E = (function () {
  'use strict';
  function $(id) { return document.getElementById(id); }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function state(s) { document.body.dataset.state = s; }
  function busy(btn, on, label) {
    if (!btn) return;
    if (on) {
      if (!btn.dataset.old) btn.dataset.old = btn.textContent;
      btn.disabled = true;
      btn.innerHTML = '<span class="mn-loading"></span> ' + (label || 'بيشتغل…');
    } else {
      btn.disabled = false;
      if (btn.dataset.old) btn.textContent = btn.dataset.old;
    }
  }
  function err(t) { return '<div class="warnbox"><b>خطأ:</b> ' + esc(t) + '</div>'; }
  function note(t) { return '<div class="notebox">' + t + '</div>'; }
  function warn(t) { return '<div class="warnbox">' + t + '</div>'; }
  function panel(title, inner) { return '<div class="mn-panel">' + (title ? '<h3>' + title + '</h3>' : '') + inner + '</div>'; }
  function kv(rows) {
    var h = '<dl class="mn-kv">';
    rows.forEach(function (r) {
      var raw = r[2] === true;
      h += '<dt>' + esc(r[0]) + '</dt><dd' + (raw ? ' style="direction:rtl;text-align:right;font-family:inherit;font-size:.86rem"' : '') + '>' + (raw ? String(r[1] == null ? '' : r[1]) : esc(r[1])) + '</dd>';
    });
    return h + '</dl>';
  }
  function table(head, rows, cls) {
    var h = '<div class="mn-scroll"><table class="mn-tbl' + (cls ? ' ' + cls : '') + '">';
    if (head && head.length) { h += '<thead><tr>'; head.forEach(function (c) { h += '<th>' + esc(c) + '</th>'; }); h += '</tr></thead>'; }
    h += '<tbody>';
    rows.forEach(function (r) {
      var rowCls = '', cells = r;
      if (r && r.cells) { cells = r.cells; rowCls = r.cls ? ' class="' + r.cls + '"' : ''; }
      h += '<tr' + rowCls + '>';
      cells.forEach(function (c, i) {
        var ltr = i > 0 && /^[\x00-\x7F\s]*$/.test(String(c == null ? '' : c));
        h += '<td' + (ltr ? ' class="ltr"' : '') + '>' + esc(c) + '</td>';
      });
      h += '</tr>';
    });
    return h + '</tbody></table></div>';
  }
  function pre(t) { return '<pre class="mn-pre">' + esc(t) + '</pre>'; }
  function copy(text, btn) {
    var done = function () {
      if (!btn) return;
      var o = btn.textContent; btn.textContent = 'اتنسخ ✓';
      setTimeout(function () { btn.textContent = o; }, 1400);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text).then(done, function () { fallback(); });
    }
    fallback();
    function fallback() {
      var ta = document.createElement('textarea');
      ta.value = text; document.body.appendChild(ta); ta.select();
      try { document.execCommand('copy'); } catch (e) { }
      ta.remove(); done();
    }
  }
  function download(name, text, mime) {
    var b = new Blob([text], { type: mime || 'text/plain;charset=utf-8' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(b); a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000);
  }
  function fetchText(url, opts, ms) {
    var ctl = new AbortController();
    var t = setTimeout(function () { ctl.abort(); }, ms || 15000);
    var o = Object.assign({ cache: 'no-store', signal: ctl.signal }, opts || {});
    return fetch(url, o).then(function (res) {
      return res.text().then(function (txt) { clearTimeout(t); return { status: res.status, ok: res.ok, text: txt }; });
    }, function (e) { clearTimeout(t); throw e; });
  }
  function fetchJSON(url, opts, ms) {
    return fetchText(url, opts, ms).then(function (r) {
      var d = null;
      try { d = JSON.parse(r.text); } catch (e) { }
      return { status: r.status, ok: r.ok, data: d, text: r.text };
    });
  }
  function fmtBytes(n) {
    if (n < 1024) return n + ' بايت';
    if (n < 1048576) return (n / 1024).toFixed(1) + ' ك.ب';
    return (n / 1048576).toFixed(2) + ' م.ب';
  }
  function wrap(btn, fn) {
    return function (ev) {
      if (ev && ev.preventDefault) ev.preventDefault();
      var out = $('out');
      busy(btn, true, btn ? btn.dataset.busy : '');
      state('busy');
      if (out) out.innerHTML = '';
      return Promise.resolve().then(fn).then(function () { state('ok'); }, function (e) {
        if (out) out.innerHTML = err(e && e.message ? e.message : String(e));
        state('error');
      }).then(function () { busy(btn, false); });
    };
  }
  return {
    $: $, esc: esc, state: state, busy: busy, err: err, note: note, warn: warn,
    panel: panel, kv: kv, table: table, pre: pre, copy: copy, download: download,
    fetchText: fetchText, fetchJSON: fetchJSON, fmtBytes: fmtBytes, wrap: wrap
  };
})();
