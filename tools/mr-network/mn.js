/* Mr Network License 1.0 — Copyright (c) 2026 Ahmed Hamdi (المهندس أحمد حمدي).
   ابتكار وتنفيذ المهندس أحمد حمدي — Mr Network Cybersecurity.
   نواة أدوات Mr Network: مساعدات عرض وشبكة، كلها جوه المتصفح. */
(function (root) {
  'use strict';
  var MN = {};

  MN.$ = function (id) { return document.getElementById(id); };
  MN.esc = function (s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  };
  MN.bytes = function (n) {
    if (n < 1024) return n + ' بايت';
    if (n < 1048576) return (n / 1024).toFixed(1) + ' ك.ب';
    return (n / 1048576).toFixed(2) + ' م.ب';
  };
  MN.copy = function (text, btn) {
    var done = function () {
      if (!btn) return;
      var old = btn.textContent; btn.textContent = 'اتنسخ ✓';
      setTimeout(function () { btn.textContent = old; }, 1200);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, function () { MN.fallbackCopy(text); done(); });
    } else { MN.fallbackCopy(text); done(); }
  };
  MN.fallbackCopy = function (text) {
    var ta = document.createElement('textarea');
    ta.value = text; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    try { document.execCommand('copy'); } catch (e) {}
    ta.remove();
  };
  /* التحميل من نفس الدومين عبر Blob — مفيش أي رابط خارجي */
  MN.download = function (name, text, mime) {
    var blob = new Blob([text], { type: mime || 'text/plain;charset=utf-8' });
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url; a.download = name; a.rel = 'noopener';
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
  };
  MN.json = function (obj) { return JSON.stringify(obj, null, 2); };

  MN.pill = function (text, cls) {
    return '<span class="st ' + (cls || 'na') + '">' + MN.esc(text) + '</span>';
  };
  MN.row = function (label, value, cls) {
    return '<div class="chk"><div class="chk-head"><span class="chk-name">' + label + '</span>' +
      (cls ? MN.pill(value, cls) : '') + '</div>' +
      (cls ? '' : '<div class="chk-val">' + MN.esc(value) + '</div>') + '</div>';
  };
  MN.kv = function (pairs) {
    var out = '<dl class="mn-kv">';
    pairs.forEach(function (p) {
      if (p == null) return;
      out += '<dt>' + MN.esc(p[0]) + '</dt><dd>' + (p[2] ? p[1] : MN.esc(p[1] == null || p[1] === '' ? '—' : p[1])) + '</dd>';
    });
    return out + '</dl>';
  };
  MN.table = function (heads, rows, cls) {
    var out = '<div class="mn-scroll"><table class="mn-tbl">' + (cls ? '<caption class="mn-note">' + MN.esc(cls) + '</caption>' : '') + '<thead><tr>';
    heads.forEach(function (h) { out += '<th>' + MN.esc(h) + '</th>'; });
    out += '</tr></thead><tbody>';
    rows.forEach(function (r) {
      var trCls = r.__cls ? ' class="' + r.__cls + '"' : '';
      out += '<tr' + trCls + '>';
      (r.cells || r).forEach(function (c, i) {
        var isLtr = r.ltr && r.ltr.indexOf(i) >= 0;
        out += '<td' + (isLtr ? ' class="ltr"' : '') + '>' + (c && c.html ? c.html : MN.esc(c)) + '</td>';
      });
      out += '</tr>';
    });
    return out + '</tbody></table></div>';
  };
  MN.panel = function (title, inner, extra) {
    return '<div class="mn-panel"><h3><span>' + title + '</span>' + (extra || '') + '</h3>' + inner + '</div>';
  };
  MN.scoreBar = function (score, label, max) {
    max = max || 100;
    var pct = Math.max(0, Math.min(100, Math.round(score / max * 100)));
    var color = pct >= 80 ? 'var(--green)' : pct >= 50 ? '#ffcf6b' : 'var(--red)';
    return '<div class="mn-score"><b>' + score + '</b><small>' + MN.esc(label || ('من ' + max)) + '</small>' +
      '<div class="mn-meter"><i style="width:' + pct + '%;background:' + color + '"></i></div></div>';
  };
  MN.busy = function (btn, on, text) {
    if (!btn) return;
    if (on) { btn.dataset.old = btn.textContent; btn.disabled = true; btn.innerHTML = '<span class="mn-loading"></span> ' + (text || 'بيشتغل…'); }
    else { btn.disabled = false; if (btn.dataset.old) btn.textContent = btn.dataset.old; }
  };
  MN.error = function (msg) {
    return '<div class="warnbox" style="margin-top:14px"><b>خطأ:</b> ' + MN.esc(msg) + '</div>';
  };

  /* DNS-over-HTTPS: Cloudflare ثم Google كبديل. بدون مفتاح وبدون سيرفر. */
  MN.dohProviders = [
    { name: 'Cloudflare', url: 'https://cloudflare-dns.com/dns-query', hdr: true },
    { name: 'Google', url: 'https://dns.google/resolve', hdr: false }
  ];
  MN.doh = async function (name, type, opts) {
    type = (type || 'A').toUpperCase();
    var lastErr = null;
    for (var i = 0; i < MN.dohProviders.length; i++) {
      var p = MN.dohProviders[i];
      var url = p.url + '?name=' + encodeURIComponent(name) + '&type=' + encodeURIComponent(type) + (opts && opts.cd ? '&cd=1' : '');
      try {
        var ctl = new AbortController();
        var t = setTimeout(function () { ctl.abort(); }, 9000);
        var res = await fetch(url, {
          headers: p.hdr ? { accept: 'application/dns-json' } : {},
          signal: ctl.signal, cache: 'no-store'
        });
        clearTimeout(t);
        if (!res.ok) { lastErr = new Error(p.name + ' HTTP ' + res.status); continue; }
        var data = await res.json();
        data.__provider = p.name;
        return data;
      } catch (e) { lastErr = e; }
    }
    throw lastErr || new Error('تعذّر الوصول لخدمة DNS');
  };
  MN.dohRecords = async function (name, type, opts) {
    var d = await MN.doh(name, type, opts);
    return { provider: d.__provider, status: d.Status, ad: d.AD, records: (d.Answer || []).filter(function (a) { return a.type !== undefined; }) };
  };
  MN.normName = function (v) {
    v = String(v || '').trim();
    v = v.replace(/^https?:\/\//i, '').replace(/\/.*$/, '').replace(/^www\./i, '');
    v = v.replace(/\.$/, '').toLowerCase();
    return v;
  };
  MN.validDomain = function (v) {
    return /^(?=.{1,253}$)([a-z0-9\u00a1-\uffff](?:[a-z0-9\u00a1-\uffff-]{0,61}[a-z0-9\u00a1-\uffff])?\.)+[a-z\u00a1-\uffff]{2,}$/i.test(v);
  };
  MN.today = function () {
    var d = new Date();
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  };
  MN.stamp = function () {
    var d = new Date();
    return MN.today() + '_' + String(d.getHours()).padStart(2, '0') + String(d.getMinutes()).padStart(2, '0');
  };
  MN.readFile = function (file) {
    return new Promise(function (ok, bad) {
      var fr = new FileReader();
      fr.onload = function () { ok(fr.result); };
      fr.onerror = function () { bad(fr.error || new Error('تعذّر قراءة الملف')); };
      fr.readAsArrayBuffer(file);
    });
  };
  MN.hex = function (buf) {
    return Array.prototype.map.call(new Uint8Array(buf), function (b) { return b.toString(16).padStart(2, '0'); }).join('');
  };
  MN.b64url = function (s) { return s.replace(/-/g, '+').replace(/_/g, '/').replace(/=+$/, ''); };

  root.MN = MN;
})(typeof window !== 'undefined' ? window : globalThis);
