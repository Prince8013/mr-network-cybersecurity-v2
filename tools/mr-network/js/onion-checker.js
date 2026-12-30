/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  'use strict';
  var $ = MN.$, out = $('out'), last = null;
  var REF = 'duckduckgogg42xjoc72x3sjasowoarfbgcmvfimaftt6twagswzczad';

  function hex(b) {
    return Array.prototype.map.call(b, function (x) { return x.toString(16).padStart(2, '0'); }).join('');
  }
  function clean(v) {
    v = String(v || '').trim().toLowerCase();
    v = v.replace(/^[a-z][a-z0-9+.-]*:\/\//, '');
    v = v.replace(/[\/?#].*$/, '');
    v = v.replace(/^www\./, '');
    v = v.replace(/\.onion$/, '');
    return v;
  }

  function analyze(raw) {
    var addr = clean(raw);
    var r = { raw: String(raw || '').trim(), addr: addr, checks: [], verdict: 'empty', score: 0, bytes: null, ver: null };
    if (!addr) return r;
    var isV3 = addr.length === 56, isV2 = addr.length === 16;
    r.checks.push({ n: 'الطول', ok: isV3 || isV2, v: addr.length + ' حرف', e: '56 حرف للـv3 أو 16 للـv2' });

    var badChars = addr.match(/[^a-z2-7]/g) || [];
    var uniq = [];
    badChars.forEach(function (c) { if (uniq.indexOf(c) < 0) uniq.push(c); });
    r.checks.push({ n: 'الحروف (base32)', ok: !badChars.length, v: badChars.length ? ('فيه حروف ممنوعة: ' + uniq.join('، ')) : 'كلها من أبجدية base32', e: 'a-z و2-7 بس' });

    if (!isV3 && !isV2) {
      r.verdict = 'bad';
      r.why = 'الطول مش طول عنوان onion معروف — ' + addr.length + ' حرف. عنوان v3 لازم 56 حرف بالظبط، والقديم v2 كان 16.';
      return r;
    }
    var d = MNSHA3.b32decode(addr);
    if (!d.ok) {
      r.verdict = 'bad';
      r.why = 'الحرف «' + d.bad + '» في المكان ' + (d.at + 1) + ' مش من أبجدية base32 (a-z و2-7).';
      return r;
    }
    r.bytes = d.bytes;

    if (isV2) {
      r.verdict = 'v2';
      r.why = 'عنوان v2 قديم: 16 حرف = 10 بايت من SHA-1 للمفتاح. التحقق منه أوفلاين مستحيل لأن العنوان نفسه مش بيحمل checksum.';
      return r;
    }

    var bytes = d.bytes;
    var ver = bytes[34];
    r.ver = ver;
    r.checks.push({ n: 'بايت النسخة', ok: ver === 3, v: '0x' + hex([ver]), e: '0x03 للـv3' });

    var pub = bytes.subarray(0, 32);
    var ck = bytes.subarray(32, 34);
    var pre = new TextEncoder().encode('.onion checksum');
    var buf = new Uint8Array(pre.length + 33);
    buf.set(pre, 0);
    buf.set(pub, pre.length);
    buf[pre.length + 32] = 3;
    var h = MNSHA3.sha3_256(buf);
    var ok = ck[0] === h[0] && ck[1] === h[1];
    r.checks.push({ n: 'الـchecksum', ok: ok, v: 'المحفوظ ' + hex(ck) + ' · المحسوب ' + hex(h.subarray(0, 2)), e: 'أول بايتين من SHA3-256(".onion checksum" + المفتاح + النسخة)' });
    r.calc = hex(h.subarray(0, 2));
    r.stored = hex(ck);

    if (!ok) {
      r.verdict = 'bad';
      r.why = 'الـchecksum مش مطابق: العنوان محفوظ فيه ' + r.stored + ' والحساب الحقيقي طلع ' + r.calc + '. يعني حرف واحد على الأقل اتغيّر بعد ما العنوان اتعمل — العنوان مش بتاع أي خدمة حقيقية.';
      r.score = 5;
      return r;
    }
    if (ver !== 3) {
      r.verdict = 'bad';
      r.why = 'بايت النسخة ' + '0x' + hex([ver]) + ' مش 0x03 — العنوان منسوب لنسخة مش موجودة.';
      r.score = 10;
      return r;
    }
    r.verdict = 'ok';
    r.why = 'كل الفحوصات عدّت: 56 حرف، base32 سليم، النسخة 0x03، والـchecksum مطابق للحساب. العنوان ده سليم رياضيًا.';
    r.score = 100;
    return r;
  }

  function render(r) {
    if (r.verdict === 'empty') { out.innerHTML = MN.error('اكتب عنوان onion الأول.'); return; }
    var pill = r.verdict === 'ok' ? 'ok' : r.verdict === 'v2' ? 'warn' : 'bad';
    var label = r.verdict === 'ok' ? 'سليم' : r.verdict === 'v2' ? 'قديم (v2)' : 'متزوّر';
    var html = '<div class="mn-panel"><h3><span>نتيجة الفحص</span><span class="mn-chip ' + pill + '">' + label + '</span></h3>';
    if (r.verdict !== 'empty') html += MN.scoreBar(r.score, 'درجة الثقة في العنوان');
    html += '<p style="font-size:.9rem;line-height:1.9;margin:0 0 12px">' + MN.esc(r.why) + '</p>';
    html += MN.kv([
      ['العنوان بعد التنضيف', r.addr + '.onion'],
      ['الطول', r.addr.length + ' حرف'],
      ['الحجم بعد فك base32', r.bytes ? r.bytes.length + ' بايت' : '—'],
      ['بايت النسخة', r.ver != null ? '0x' + hex([r.ver]) : '—'],
      ['checksum محفوظ', r.stored || '—'],
      ['checksum محسوب', r.calc || '—']
    ]);
    html += '</div>';
    html += '<div class="mn-panel"><h3>الفحوصات واحدة واحدة</h3>' + MN.table(['الفحص', 'النتيجة', 'اللي لقيته', 'المفروض'], r.checks.map(function (c) {
      return { __cls: c.ok ? 'ok' : 'bad', cells: [c.n, c.ok ? 'عدّى' : 'فشل', c.v, c.e] };
    })) + '</div>';
    if (r.verdict === 'ok') {
      html += '<div class="notebox">العنوان سليم — بس خد بالك: الـchecksum بتثبت إن العنوان مش متعدّل، مش بتثبت إن اللي وراه أمين. أي خدمة على Tor لازم تتحقق منها من مصدر تعرفه.</div>';
    } else if (r.verdict === 'v2') {
      html += '<div class="warnbox">عناوين v2 اتشالت من شبكة Tor من أكتوبر ٢٠٢١. أي عنوان 16 حرف دلوقتي مش هيفتح أصلًا.</div>';
    } else {
      html += '<div class="warnbox">عنوان بchecksum غلط معناه إن حد عدّل حرف أو أكتر — النوع ده من العناوين بيستخدم في التصيّد وانتحال الخدمات. متحاولش تفتحه.</div>';
    }
    html += '<div class="btn-row" style="margin-top:14px"><button class="ghost" id="cpRep">نسخ التقرير</button></div>';
    out.innerHTML = html;
    last = r;
    var b = $('cpRep');
    if (b) b.addEventListener('click', function () {
      MN.copy('عنوان: ' + r.addr + '.onion\nالحكم: ' + (r.verdict === 'ok' ? 'سليم' : r.verdict === 'v2' ? 'v2 قديم' : 'متزوّر') + '\n' + r.why + '\n' +
        r.checks.map(function (c) { return '- ' + c.n + ': ' + (c.ok ? 'عدّى' : 'فشل') + ' — ' + c.v; }).join('\n'), b);
    });
  }

  $('run').addEventListener('click', function () { render(analyze($('addr').value)); });
  $('ex').addEventListener('click', function () { $('addr').value = REF + '.onion'; render(analyze($('addr').value)); });
  $('bad').addEventListener('click', function () {
    var t = REF.split('');
    t[10] = t[10] === 'z' ? 'y' : 'z';
    $('addr').value = t.join('') + '.onion';
    render(analyze($('addr').value));
  });
  $('addr').addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); render(analyze($('addr').value)); } });
})();
