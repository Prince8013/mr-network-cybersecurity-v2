/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  'use strict';
  var $ = MN.$, out = $('out'), last = null, cleanBytes = null, cleanName = '';

  /* ---------- JPEG ---------- */
  function jpegSegments(b) {
    var segs = [], i = 2, n = b.length;
    while (i < n - 3) {
      if (b[i] !== 0xFF) { i++; continue; }
      var m = b[i + 1];
      if (m === 0xFF) { i++; continue; }
      if (m === 0xD8 || m === 0x01 || (m >= 0xD0 && m <= 0xD7)) { i += 2; continue; }
      if (m === 0xDA) { segs.push({ m: m, start: i, end: n, scan: true }); break; }
      var len = (b[i + 2] << 8) | b[i + 3];
      if (len < 2) break;
      segs.push({ m: m, start: i, end: i + 2 + len, len: len, data: b.subarray(i + 4, i + 2 + len) });
      i += 2 + len;
    }
    return segs;
  }
  function ascii(b) {
    var s = '';
    for (var i = 0; i < b.length; i++) { if (b[i] === 0) break; s += String.fromCharCode(b[i]); }
    return s;
  }
  function segKind(seg) {
    if (seg.m === 0xE1) {
      var head = ascii(seg.data.subarray(0, 29));
      if (head.indexOf('Exif') === 0) return 'exif';
      if (head.indexOf('http://ns.adobe.com/xap/') === 0) return 'xmp';
      return 'app1';
    }
    if (seg.m === 0xE0) return ascii(seg.data.subarray(0, 4)) === 'JFIF' ? 'jfif' : 'app0';
    if (seg.m >= 0xE0 && seg.m <= 0xEF) return 'appn';
    if (seg.m === 0xFE) return 'com';
    return 'other';
  }

  /* ---------- TIFF / EXIF ---------- */
  function parseTiff(b) {
    if (b.length < 8) return null;
    var le = b[0] === 0x49 && b[1] === 0x49;
    if (!le && !(b[0] === 0x4D && b[1] === 0x4D)) return null;
    function u16(o) { return le ? (b[o] | (b[o + 1] << 8)) : ((b[o] << 8) | b[o + 1]); }
    function u32(o) { return le ? ((b[o] | (b[o + 1] << 8) | (b[o + 2] << 16) | (b[o + 3] << 24)) >>> 0) : (((b[o] << 24) | (b[o + 1] << 16) | (b[o + 2] << 8) | b[o + 3]) >>> 0); }
    var SIZE = { 1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 6: 1, 7: 1, 8: 2, 9: 4, 10: 8, 11: 4, 12: 8 };
    function readIfd(off, into) {
      if (off + 2 > b.length) return;
      var n = u16(off);
      for (var k = 0; k < n; k++) {
        var e = off + 2 + k * 12;
        if (e + 12 > b.length) break;
        var tag = u16(e), type = u16(e + 2), count = u32(e + 4);
        var size = (SIZE[type] || 1) * count;
        var p = size <= 4 ? e + 8 : u32(e + 8);
        if (p + size > b.length) continue;
        var v = null;
        if (type === 2) v = ascii(b.subarray(p, p + count));
        else if (type === 1 || type === 7) { v = []; for (var q = 0; q < Math.min(count, 32); q++) v.push(b[p + q]); }
        else if (type === 3) { if (count === 1) v = u16(p); else { v = []; for (var q2 = 0; q2 < count && q2 < 64; q2++) v.push(u16(p + q2 * 2)); } }
        else if (type === 4 || type === 9) { if (count === 1) v = u32(p); else { v = []; for (var q3 = 0; q3 < count && q3 < 64; q3++) v.push(u32(p + q3 * 4)); } }
        else if (type === 5 || type === 10) {
          var arr = [];
          for (var q4 = 0; q4 < count && q4 < 16; q4++) {
            var num = u32(p + q4 * 8), den = u32(p + q4 * 8 + 4);
            arr.push(den ? num / den : 0);
          }
          v = count === 1 ? arr[0] : arr;
        }
        into[tag] = v;
      }
    }
    var ifd0 = {}, exif = {}, gps = {};
    readIfd(u32(4), ifd0);
    if (ifd0[0x8769]) readIfd(ifd0[0x8769], exif);
    if (ifd0[0x8825]) readIfd(ifd0[0x8825], gps);
    return { ifd0: ifd0, exif: exif, gps: gps, le: le };
  }

  function gpsDec(arr, ref) {
    if (!arr || !arr.length) return null;
    var d = arr[0] || 0, m = arr[1] || 0, s = arr[2] || 0;
    var v = d + m / 60 + s / 3600;
    if (String(ref || '').toUpperCase() === 'S' || String(ref || '').toUpperCase() === 'W') v = -v;
    return v;
  }

  /* ---------- PNG ---------- */
  function pngChunks(b) {
    var chunks = [], i = 8;
    while (i + 8 <= b.length) {
      var len = ((b[i] << 24) | (b[i + 1] << 16) | (b[i + 2] << 8) | b[i + 3]) >>> 0;
      var type = ascii(b.subarray(i + 4, i + 8));
      var end = i + 8 + len + 4;
      if (end > b.length + 4) break;
      chunks.push({ type: type, start: i, end: Math.min(end, b.length) });
      i = end;
      if (type === 'IEND') break;
    }
    return chunks;
  }

  function jpegClean(b, mode) {
    var segs = jpegSegments(b), removed = 0, parts = [new Uint8Array([0xFF, 0xD8])];
    segs.forEach(function (s) {
      if (s.scan) { parts.push(b.subarray(s.start, s.end)); return; }
      var kind = segKind(s);
      var drop = false;
      if (mode === 'meta') drop = (s.m >= 0xE0 && s.m <= 0xEF && kind !== 'jfif') || s.m === 0xFE;
      else drop = (kind === 'exif' || kind === 'xmp');
      if (drop) { removed += (s.end - s.start); return; }
      parts.push(b.subarray(s.start, s.end));
    });
    var total = parts.reduce(function (a, p) { return a + p.length; }, 0);
    var outB = new Uint8Array(total), off = 0;
    parts.forEach(function (p) { outB.set(p, off); off += p.length; });
    return { bytes: outB, removed: removed };
  }

  function pngClean(b, mode) {
    var chunks = pngChunks(b), removed = 0;
    var keep = [b.subarray(0, 8)];
    chunks.forEach(function (c) {
      var drop;
      if (mode === 'meta') drop = ['eXIf', 'tEXt', 'iTXt', 'zTXt', 'tIME'].indexOf(c.type) >= 0;
      else drop = c.type === 'eXIf';
      if (drop) { removed += (c.end - c.start); return; }
      keep.push(b.subarray(c.start, c.end));
    });
    var total = keep.reduce(function (a, p) { return a + p.length; }, 0);
    var outB = new Uint8Array(total), off = 0;
    keep.forEach(function (p) { outB.set(p, off); off += p.length; });
    return { bytes: outB, removed: removed };
  }

  function fmtNum(v) {
    if (v == null) return '—';
    if (Array.isArray(v)) return v.join(', ');
    if (typeof v === 'number') return (Math.round(v * 10000) / 10000).toString();
    return String(v);
  }

  function readAll(b, name) {
    var isJpeg = b[0] === 0xFF && b[1] === 0xD8;
    var isPng = b[0] === 0x89 && b[1] === 0x50 && b[2] === 0x4E && b[3] === 0x47;
    var info = { name: name, size: b.length, type: isJpeg ? 'JPEG' : isPng ? 'PNG' : 'غير معروف', fields: [], gps: null, exifBytes: 0, xmp: false, segments: 0 };

    if (isJpeg) {
      var segs = jpegSegments(b);
      info.segments = segs.length;
      segs.forEach(function (s) {
        var kind = segKind(s);
        if (kind === 'exif') {
          info.exifBytes += s.end - s.start;
          var t = parseTiff(s.data.subarray(6));
          if (t) {
            var f = t.ifd0, e = t.exif, g = t.gps;
            var add = function (label, val) { if (val != null && val !== '' && val !== '—') info.fields.push([label, fmtNum(val)]); };
            add('الصانع (Make)', f[0x010F]);
            add('الموديل (Model)', f[0x0110]);
            add('البرنامج (Software)', f[0x0131]);
            add('تاريخ التعديل (DateTime)', f[0x0132]);
            add('اسم المستخدم / الفنان (Artist)', f[0x013B]);
            add('حقوق النشر', f[0x8298]);
            add('تاريخ التصوير الأصلي', e[0x9003]);
            add('تاريخ ووقت الترقيم', e[0x9004]);
            add('العدسة (LensModel)', e[0xA434]);
            add('الرقم التسلسلي للجسم', e[0xA431]);
            add('ISO', e[0x8827]);
            add('سرعة الغالق', e[0x829A]);
            add('فتحة العدسة (FNumber)', e[0x829D]);
            add('البُعد البؤري', e[0x920A]);
            if (g && (g[0x0001] || g[0x0003])) {
              var lat = gpsDec(g[0x0002], g[0x0001]);
              var lon = gpsDec(g[0x0004], g[0x0003]);
              if (lat != null && lon != null) {
                info.gps = { lat: lat, lon: lon };
                add('إحداثيات GPS', lat.toFixed(6) + ', ' + lon.toFixed(6));
              }
              add('الارتفاع', g[0x0006] != null ? fmtNum(g[0x0006]) + ' م' : null);
              add('تاريخ GPS', g[0x001D]);
            }
          }
        }
        if (kind === 'xmp') { info.xmp = true; info.exifBytes += s.end - s.start; }
      });
    } else if (isPng) {
      var cs = pngChunks(b);
      info.segments = cs.length;
      cs.forEach(function (c) {
        if (['eXIf', 'tEXt', 'iTXt', 'zTXt', 'tIME'].indexOf(c.type) >= 0) {
          info.exifBytes += (c.end - c.start);
          if (c.type === 'eXIf') {
            var t2 = parseTiff(b.subarray(c.start + 8, c.end - 4));
            if (t2) {
              var f2 = t2.ifd0;
              if (f2[0x010F]) info.fields.push(['الصانع (Make)', fmtNum(f2[0x010F])]);
              if (f2[0x0110]) info.fields.push(['الموديل (Model)', fmtNum(f2[0x0110])]);
              if (f2[0x0131]) info.fields.push(['البرنامج (Software)', fmtNum(f2[0x0131])]);
              if (f2[0x0132]) info.fields.push(['تاريخ التعديل', fmtNum(f2[0x0132])]);
              if (f2[0x013B]) info.fields.push(['اسم المستخدم / الفنان', fmtNum(f2[0x013B])]);
            }
          }
          if (c.type === 'tEXt' || c.type === 'iTXt') {
            var txt = ascii(b.subarray(c.start + 8, Math.min(c.end - 4, c.start + 120)));
            if (txt) info.fields.push(['نص مخزّن في الصورة (' + c.type + ')', txt.replace(/\u0000/g, ' ')]);
          }
        }
      });
    }
    return info;
  }

  function show(b, file) {
    cleanBytes = null;
    var info = readAll(b, file.name);
    last = info;
    var mode = $('all').value;
    var res = null;
    if (info.type === 'JPEG') res = jpegClean(b, mode);
    else if (info.type === 'PNG') res = pngClean(b, mode);
    if (res) { cleanBytes = res.bytes; cleanName = file.name.replace(/(\.[a-z0-9]+)$/i, '-clean$1'); }

    var html = '<div class="mn-panel"><h3><span>' + MN.esc(info.name) + '</span><span class="mn-chip ' + (info.exifBytes ? 'bad' : 'ok') + '">' +
      (info.exifBytes ? 'فيه ميتاداتا' : 'نضيفة') + '</span></h3>';
    html += MN.kv([
      ['النوع', info.type],
      ['الحجم', MN.bytes(info.size)],
      ['أقسام الصورة', String(info.segments)],
      ['حجم الميتاداتا', info.exifBytes ? MN.bytes(info.exifBytes) : 'مفيش'],
      ['XMP', info.xmp ? 'موجود' : 'مفيش']
    ]);
    html += '</div>';

    if (info.gps) {
      html += '<div class="warnbox"><b>الصورة دي فيها مكان التصوير بالـGPS:</b> ' + MN.esc(info.gps.lat.toFixed(6)) + ' , ' + MN.esc(info.gps.lon.toFixed(6)) +
        ' — أي حد يفتح الصورة يقدر يعرف المكان ده. لو هتنشرها، انزل النسخة النضيفة.</div>';
    }
    if (info.fields.length) {
      html += '<div class="mn-panel"><h3>اللي ماشي مع الصورة</h3>' + MN.table(['الحقل', 'القيمة'], info.fields.map(function (f) {
        return { ltr: [1], cells: [f[0], f[1]] };
      })) + '</div>';
    } else {
      html += '<div class="notebox">مفيش حقول EXIF مقروءة في الصورة دي — يا إما اتنضفت قبل كده، يا إما الكاميرا مش بتكتب ميتاداتا.</div>';
    }

    if (cleanBytes) {
      html += '<div class="mn-panel"><h3><span>النسخة النضيفة</span><span class="mn-chip ok">' + MN.bytes(cleanBytes.length) + '</span></h3>' +
        '<p style="font-size:.88rem;line-height:1.9;margin:0 0 10px">اتشال منها <b>' + MN.bytes(res ? res.removed : 0) + '</b> ميتاداتا. دوس «نزّل النسخة النضيفة» ودي اللي تنشرها.</p>' +
        '<div id="prev" class="mn-note">بيجهّز المعاينة…</div></div>';
    }
    out.innerHTML = html;

    var dl = $('dl');
    dl.disabled = !cleanBytes;
    dl.textContent = cleanBytes ? 'نزّل النسخة النضيفة' : 'نزّل النسخة النضيفة';

    if (cleanBytes) {
      var blob = new Blob([cleanBytes], { type: info.type === 'PNG' ? 'image/png' : 'image/jpeg' });
      var u = URL.createObjectURL(blob);
      var prev = $('prev');
      if (prev) prev.innerHTML = '<img src="' + u + '" alt="النسخة النضيفة" style="max-width:100%;max-height:260px;border:1px solid var(--border)">';
    }
  }

  $('run').addEventListener('click', function () {
    var f = $('file').files && $('file').files[0];
    if (!f) { out.innerHTML = MN.error('اختار صورة الأول.'); return; }
    if (f.size > 25 * 1024 * 1024) { out.innerHTML = MN.error('الصورة أكبر من ٢٥ م.ب — الأفضل تصغّرها الأول.'); return; }
    var fr = new FileReader();
    fr.onload = function () {
      var b = new Uint8Array(fr.result);
      if (b[0] !== 0xFF && b[0] !== 0x89) { out.innerHTML = MN.error('الملف ده مش صورة JPG أو PNG صالحة.'); return; }
      try { show(b, f); } catch (e) { out.innerHTML = MN.error('تعذّر تحليل الصورة: ' + (e && e.message ? e.message : 'خطأ غير متوقع')); }
    };
    fr.onerror = function () { out.innerHTML = MN.error('تعذّر قراءة الملف من جهازك.'); };
    fr.readAsArrayBuffer(f);
  });
  $('all').addEventListener('change', function () {
    var f = $('file').files && $('file').files[0];
    if (f) $('run').click();
  });
  $('dl').addEventListener('click', function () {
    if (!cleanBytes) { out.innerHTML = MN.error('افحص صورة الأول.'); return; }
    var blob = new Blob([cleanBytes], { type: last.type === 'PNG' ? 'image/png' : 'image/jpeg' });
    var u = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = u; a.download = cleanName || 'clean.jpg'; a.rel = 'noopener';
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(u); }, 5000);
    this.textContent = 'اتنزّلت ✓';
  });
})();
