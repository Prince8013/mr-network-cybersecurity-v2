/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  /* MD5 من مواصفة RFC 1321 — تنفيذ أصلي */
  function md5(bytes) {
    var K = [], S = [7, 12, 17, 22, 5, 9, 14, 20, 4, 11, 16, 23, 6, 10, 15, 21];
    for (var i = 0; i < 64; i++) K[i] = Math.floor(Math.abs(Math.sin(i + 1)) * 4294967296) | 0;
    var len = bytes.length, withPad = len + 9, blocks = Math.ceil(withPad / 64), total = blocks * 64;
    var buf = new Uint8Array(total);
    buf.set(bytes); buf[len] = 0x80;
    var bits = len * 8;
    var dv = new DataView(buf.buffer);
    dv.setUint32(total - 8, bits >>> 0, true);
    dv.setUint32(total - 4, Math.floor(bits / 4294967296), true);
    var a0 = 0x67452301, b0 = 0xefcdab89, c0 = 0x98badcfe, d0 = 0x10325476;
    for (var b = 0; b < blocks; b++) {
      var M = new Array(16);
      for (var j = 0; j < 16; j++) M[j] = dv.getUint32(b * 64 + j * 4, true);
      var A = a0, B = b0, C = c0, D = d0;
      for (var k = 0; k < 64; k++) {
        var F, g;
        if (k < 16) { F = (B & C) | (~B & D); g = k; }
        else if (k < 32) { F = (D & B) | (~D & C); g = (5 * k + 1) % 16; }
        else if (k < 48) { F = B ^ C ^ D; g = (3 * k + 5) % 16; }
        else { F = C ^ (B | ~D); g = (7 * k) % 16; }
        F = (F + A + K[k] + M[g]) | 0;
        var s = S[(k >> 4) * 4 + (k % 4)];
        A = D; D = C; C = B;
        B = (B + ((F << s) | (F >>> (32 - s)))) | 0;
      }
      a0 = (a0 + A) | 0; b0 = (b0 + B) | 0; c0 = (c0 + C) | 0; d0 = (d0 + D) | 0;
    }
    var outBuf = new Uint8Array(16), ov = new DataView(outBuf.buffer);
    ov.setUint32(0, a0 >>> 0, true); ov.setUint32(4, b0 >>> 0, true); ov.setUint32(8, c0 >>> 0, true); ov.setUint32(12, d0 >>> 0, true);
    return MN.hex(outBuf);
  }
  async function calc(bytes) {
    var r = { 'MD5': md5(bytes) };
    var algos = ['SHA-1', 'SHA-256', 'SHA-384', 'SHA-512'];
    for (var i = 0; i < algos.length; i++) r[algos[i]] = await MNL2.digest(algos[i], bytes);
    if ($('hmacKey').value) {
      r['HMAC-SHA256'] = await MNL2.hmac('SHA-256', $('hmacKey').value, bytes);
      r['HMAC-SHA512'] = await MNL2.hmac('SHA-512', $('hmacKey').value, bytes);
    }
    return r;
  }
  async function run() {
    var text = $('txt').value;
    MN.busy($('run'), true, 'بيحسب…');
    try {
      var bytes = new TextEncoder().encode(text);
      var r = await calc(bytes);
      var html = '<div class="mn-panel"><h3><span>البصمات</span><span class="mn-chip">' + MN.bytes(bytes.length) + ' نص UTF-8</span></h3>';
      Object.keys(r).forEach(function (k) {
        html += '<div class="chk"><div class="chk-head"><span class="chk-name">' + k + '</span><button class="ghost" data-copy="' + MN.esc(r[k]) + '" style="padding:4px 12px;font-size:.72rem">نسخ</button></div>' +
          '<div class="chk-val">' + MN.esc(r[k]) + '</div></div>';
      });
      html += '</div>';
      var id = MNL2.hashIdentify($('hashIn').value);
      if ($('hashIn').value.trim()) {
        html += '<div class="mn-panel"><h3>نوع البصمة الملصوقة</h3>' + MN.kv([['النوع المرجّح', id.name], ['الطول', String(id.bits || '—') + ' بت'], ['ملاحظة', id.note]]) + '</div>';
      }
      last = { at: new Date().toISOString(), bytes: bytes.length, hashes: r, identified: $('hashIn').value ? id : null };
      out.innerHTML = html;
      Array.prototype.forEach.call(out.querySelectorAll('[data-copy]'), function (b) {
        b.onclick = function () { MN.copy(b.getAttribute('data-copy'), b); };
      });
    } catch (e) { out.innerHTML = MN.error(e.message); }
    MN.busy($('run'), false);
  }
  $('run').onclick = run;
  $('pick').onclick = function () { $('file').click(); };
  $('file').onchange = async function (e) {
    var f = e.target.files && e.target.files[0];
    if (!f) return;
    MN.busy($('run'), true, 'بيقرا الملف…');
    var buf = await MN.readFile(f);
    var bytes = new Uint8Array(buf);
    var r = await calc(bytes);
    var html = '<div class="mn-panel"><h3><span>بصمة الملف: ' + MN.esc(f.name) + '</span><span class="mn-chip ok">' + MN.bytes(bytes.length) + '</span></h3>';
    Object.keys(r).forEach(function (k) {
      html += '<div class="chk"><div class="chk-head"><span class="chk-name">' + k + '</span><button class="ghost" data-copy="' + MN.esc(r[k]) + '" style="padding:4px 12px;font-size:.72rem">نسخ</button></div><div class="chk-val">' + MN.esc(r[k]) + '</div></div>';
    });
    html += '</div>';
    last = { at: new Date().toISOString(), file: f.name, bytes: bytes.length, hashes: r };
    out.innerHTML = html;
    Array.prototype.forEach.call(out.querySelectorAll('[data-copy]'), function (b) { b.onclick = function () { MN.copy(b.getAttribute('data-copy'), b); }; });
    MN.busy($('run'), false);
  };
  $('dl').onclick = function () { if (last) MN.download('hash-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
  if (!window.__MN_NO_AUTORUN) run();
})();
