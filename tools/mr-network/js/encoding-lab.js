/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  function b64d(s) {
    var t = s.replace(/-/g, '+').replace(/_/g, '/').replace(/\s+/g, '');
    while (t.length % 4) t += '=';
    var raw = atob(t), bytes = new Uint8Array(raw.length);
    for (var i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
    return new TextDecoder('utf-8', { fatal: false }).decode(bytes);
  }
  function b64e(s) {
    var bytes = new TextEncoder().encode(s), bin = '';
    for (var i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
    return btoa(bin);
  }
  function looks(s) {
    var t = s.trim();
    if (/^(?:[A-Za-z0-9+/_-]{4})*(?:[A-Za-z0-9+/_-]{2}==|[A-Za-z0-9+/_-]{3}=|[A-Za-z0-9+/_-]{4})$/.test(t) && t.length >= 8 && t.length % 4 === 0) return 'base64';
    if (/^(?:[0-9a-fA-F]{2}\s*){4,}$/.test(t)) return 'hex';
    if (/%[0-9A-Fa-f]{2}/.test(t) && !/\s/.test(t)) return 'url';
    if (/&#x?[0-9A-Fa-f]+;/.test(t)) return 'html';
    if (/\\u[0-9A-Fa-f]{4}|\\x[0-9A-Fa-f]{2}/.test(t)) return 'unicode';
    if (/^[A-Z2-7]{8,}={0,6}$/.test(t)) return 'base32?';
    return '';
  }
  function decodeOnce(kind, s) {
    if (kind === 'base64') return b64d(s);
    if (kind === 'hex') return new TextDecoder('utf-8').decode(new Uint8Array(s.replace(/\s+/g, '').match(/../g).map(function (h) { return parseInt(h, 16); })));
    if (kind === 'url') return decodeURIComponent(s);
    if (kind === 'html') return s.replace(/&#x([0-9a-f]+);/gi, function (_, h) { return String.fromCodePoint(parseInt(h, 16)); }).replace(/&#(\d+);/g, function (_, d) { return String.fromCodePoint(parseInt(d, 10)); });
    if (kind === 'unicode') return s.replace(/\\u([0-9a-f]{4})/gi, function (_, h) { return String.fromCharCode(parseInt(h, 16)); }).replace(/\\x([0-9a-f]{2})/gi, function (_, h) { return String.fromCharCode(parseInt(h, 16)); });
    return null;
  }
  function run() {
    var input = $('txt').value;
    if (!input.trim()) { out.innerHTML = MN.error('اكتب نص أو قيمة الأول'); return; }
    var steps = [], cur = input, kind = looks(cur), guard = 0;
    while (kind && guard < 6) {
      var next;
      try { next = decodeOnce(kind, cur); } catch (e) { steps.push({ kind: kind, ok: false, note: e.message }); break; }
      if (next === null || next === cur) break;
      var printable = next.replace(/[^\x20-\x7E\u0600-\u06FF\n]/g, '');
      steps.push({ kind: kind, ok: printable.length >= next.length * 0.7, out: next });
      cur = next; kind = looks(cur); guard++;
      if (!steps[steps.length - 1].ok) break;
    }
    last = { at: new Date().toISOString(), input: input, steps: steps, result: cur };
    var html = '<div class="mn-panel"><h3><span>الفك</span><span class="mn-chip ' + (steps.length ? 'ok' : 'warn') + '">' + (steps.length ? steps.length + ' طبقة' : 'مفيش ترميز معروف') + '</span></h3>';
    if (steps.length) {
      html += MN.table(['#', 'الترميز', 'النتيجة'], steps.map(function (s, i) {
        return { __cls: s.ok ? '' : 'bad', ltr: [2], cells: [String(i + 1), s.kind + (s.ok ? '' : ' (نتيجة غير قابلة للقراءة)'), (s.out || s.note || '—').slice(0, 400)] };
      }));
    }
    html += '<div class="chk"><div class="chk-head"><span class="chk-name">الناتج النهائي</span><button class="ghost" data-copy="1" style="padding:4px 12px;font-size:.72rem">نسخ</button></div><div class="chk-val" id="final">' + MN.esc(cur.slice(0, 800)) + '</div></div></div>';
    var enc = { 'Base64': b64e(input), 'Base64URL': b64e(input).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''),
      'Hex': Array.prototype.map.call(new TextEncoder().encode(input), function (b) { return b.toString(16).padStart(2, '0'); }).join(''),
      'URL': encodeURIComponent(input),
      'HTML entities': input.replace(/[\u0600-\u06FF<>&"]/g, function (c) { return '&#' + c.codePointAt(0) + ';'; }),
      'Unicode escapes': Array.prototype.map.call(input, function (c) { var h = c.codePointAt(0).toString(16); return h.length > 4 ? '\\u{' + h + '}' : '\\u' + h.padStart(4, '0'); }).join('') };
    html += '<div class="mn-panel"><h3>تحويل للنص الأصلي</h3>';
    Object.keys(enc).forEach(function (k) {
      html += '<div class="chk"><div class="chk-head"><span class="chk-name">' + k + '</span><button class="ghost" data-copy="' + MN.esc(enc[k]) + '" style="padding:4px 12px;font-size:.72rem">نسخ</button></div><div class="chk-val">' + MN.esc(enc[k].slice(0, 400)) + '</div></div>';
    });
    html += '</div>';
    out.innerHTML = html;
    Array.prototype.forEach.call(out.querySelectorAll('[data-copy]'), function (b) {
      b.onclick = function () {
        var v = b.getAttribute('data-copy');
        MN.copy(v === '1' ? cur : v, b);
      };
    });
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('encoding-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
  if (!window.__MN_NO_AUTORUN) run();
})();
