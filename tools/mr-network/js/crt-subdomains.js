/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  'use strict';
  var $ = MN.$, out = $('out'), last = null;
  var CAP = 200, TIMEOUT = 30000, TRIES = 3;

  function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }

  async function attempt(domain) {
    var url = 'https://crt.sh/?q=%25.' + encodeURIComponent(domain) + '&output=json';
    var ctl = new AbortController();
    var t = setTimeout(function () { ctl.abort(); }, TIMEOUT);
    try {
      var res = await fetch(url, { signal: ctl.signal, headers: { accept: 'application/json' } });
      var txt = await res.text();
      return { status: res.status, text: txt };
    } finally { clearTimeout(t); }
  }

  /* crt.sh مجانية وبتقع تحت الضغط: بترجع 502 أو صفحة خطأ من غير هيدرز CORS.
     فبنجرب ٣ مرات قبل ما نقول للمستخدم إنها مشغولة. */
  async function query(domain) {
    var lastErr = null;
    for (var i = 0; i < TRIES; i++) {
      try {
        var r = await attempt(domain);
        if (r.status === 200) { r.tries = i + 1; return r; }
        lastErr = new Error('HTTP ' + r.status);
        if (r.status === 429) return r;
        if (r.status === 502 || r.status === 503 || r.status === 504) { await sleep(1600); continue; }
        return r;
      } catch (e) {
        lastErr = e;
        if (e && e.name === 'AbortError') throw e;
        await sleep(1600);
      }
    }
    throw lastErr || new Error('failed');
  }

  function parse(rows, domain) {
    var names = {}, wild = {}, direct = {}, issuers = {}, first = null, lastEnd = null, bad = 0;
    rows.forEach(function (r) {
      var list = String(r.name_value || '').split('\n').concat(String(r.common_name || '').split('\n'));
      list.forEach(function (raw) {
        var n = raw.trim().toLowerCase().replace(/\.$/, '');
        if (!n) return;
        var w = false;
        if (n.indexOf('*.') === 0) { w = true; n = n.slice(2); }
        if (n !== domain && n.slice(-(domain.length + 1)) !== ('.' + domain)) return;
        if (!/^[a-z0-9._-]+$/.test(n)) { bad++; return; }
        if (w) wild[n] = (wild[n] || 0) + 1; else direct[n] = (direct[n] || 0) + 1;
        names[n] = (names[n] || 0) + 1;
      });
      if (r.issuer_name) issuers[r.issuer_name] = (issuers[r.issuer_name] || 0) + 1;
      var nb = r.not_before ? new Date(r.not_before) : null;
      var na = r.not_after ? new Date(r.not_after) : null;
      if (nb && (!first || nb < first)) first = nb;
      if (na && (!lastEnd || na > lastEnd)) lastEnd = na;
    });
    var all = Object.keys(names).sort(function (a, b) { return names[b] - names[a] || a.localeCompare(b); });
    return { all: all, wild: wild, direct: direct, counts: names, issuers: issuers, first: first, lastEnd: lastEnd, bad: bad, rows: rows.length };
  }

  function fmt(d) {
    if (!d || isNaN(d.getTime())) return '—';
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  }

  async function run() {
    var dom = MN.normName($('domain').value);
    if (!dom || !MN.validDomain(dom)) { out.innerHTML = MN.error('اكتب نطاق صحيح زي example.com'); return; }
    MN.busy($('run'), true, 'بيسأل سجلات الشهادات…');
    out.innerHTML = '<div class="mn-panel"><h3>بيستعلم من crt.sh<span class="mn-chip">ممكن ياخد لحد ٢٥ ثانية</span></h3>' +
      '<div class="mn-meter"><i style="width:35%"></i></div><p class="mn-note" style="margin:8px 0 0">لو crt.sh مشغول الأداة بتعيد المحاولة ٣ مرات تلقائيًا. النطاق الكبير ممكن ياخد لحد ٣٠ ثانية للمحاولة الواحدة.</p></div>';
    try {
      var resp = await query(dom);
      if (resp.status === 502 || resp.status === 503 || resp.status === 504) {
        out.innerHTML = '<div class="warnbox"><b>crt.sh مشغول دلوقتي</b> (HTTP ' + resp.status + '). الخدمة مجانية وبتقع تحت الضغط — استنى دقيقة وجرّب تاني.</div>';
        return;
      }
      if (resp.status !== 200) {
        out.innerHTML = MN.error('crt.sh رجّع HTTP ' + resp.status + '. جرّب بعد شوية أو جرّب نطاق تاني.');
        return;
      }
      var rows;
      try { rows = JSON.parse(resp.text); } catch (e) {
        out.innerHTML = MN.error('رد crt.sh مش JSON صالح — غالبًا الخدمة مشغولة. جرّب تاني.');
        return;
      }
      if (!Array.isArray(rows) || !rows.length) {
        out.innerHTML = '<div class="notebox"><b>مفيش أي شهادة مسجّلة للنطاق ده.</b> يا إما النطاق مش بيستخدم TLS، يا إما شهاداته مش متسجلة في سجلات الشفافية (نادر)، يا إما النطاق نفسه مش موجود.</div>';
        return;
      }
      var p = parse(rows, dom);
      last = { domain: dom, names: p.all, wild: p.wild, at: new Date().toISOString(), rows: p.rows };
      var shown = p.all.slice(0, CAP);
      var html = '<div class="mn-panel"><h3><span>اللي ظهر على ' + MN.esc(dom) + '</span><span class="mn-chip ' + (p.all.length ? 'ok' : 'warn') + '">' + p.all.length + ' اسم</span></h3>';
      html += MN.kv([
        ['أسماء فريدة ظهرت', String(p.all.length)],
        ['سجلات شهادات اتقرأت', String(p.rows)],
        ['أقدم شهادة', fmt(p.first)],
        ['آخر شهادة بتخلص', fmt(p.lastEnd)],
        ['أسماء وايلدكارد', String(Object.keys(p.wild).length)],
        ['جهات إصدار', String(Object.keys(p.issuers).length)]
      ]);
      html += '</div>';

      if (p.all.length > CAP) {
        html += '<div class="warnbox"><b>النطاق كبير:</b> ظهر ' + p.all.length + ' اسم — الأداة بتعرض أول ' + CAP +
          ' عشان الصفحة ما تتعلقش. جرّب نطاق أضيق (زي sub.example.com) أو نزّل الـJSON كله من الزرار تحت.</div>';
      }
      html += '<div class="mn-panel"><h3><span>النطاقات الفرعية (' + shown.length + ' من ' + p.all.length + ')</span></h3>' +
        MN.table(['الاسم', 'نوعه', 'ظهور في الشهادات'], shown.map(function (n) {
          var w = !!p.wild[n] && !p.direct[n];
          return { ltr: [0], cells: [n, w ? 'وايلدكارد (*.)' : 'مباشر', String(p.counts[n] || 0)] };
        })) + '</div>';

      var iss = Object.keys(p.issuers).sort(function (a, b) { return p.issuers[b] - p.issuers[a]; }).slice(0, 8);
      html += '<div class="mn-panel"><h3>جهات الإصدار</h3>' + MN.table(['جهة الإصدار', 'عدد الشهادات'], iss.map(function (i) {
        return { ltr: [0], cells: [i, String(p.issuers[i])] };
      })) + '</div>';

      html += '<div class="notebox">الأسماء دي ظهرت في شهادات TLS حقيقية، يعني كانت (أو لسه) بتستخدم HTTPS. راجع كل اسم مش متوقعه: ممكن يكون خدمة قديمة منسية، أو staging، أو أصل مش بتاعك. ولو لقيت اسم مش بتاعك تحت نطاقك، ده مؤشر استيلاء محتمل — راجعه فورًا.</div>';
      html += '<div class="btn-row" style="margin-top:14px"><button class="ghost" id="cpAll">نسخ كل الأسماء</button></div>';
      out.innerHTML = html;
      var cp = $('cpAll');
      if (cp) cp.addEventListener('click', function () { MN.copy(p.all.join('\n'), cp); });
    } catch (e) {
      out.innerHTML = MN.error(e && e.name === 'AbortError'
        ? 'الاستعلام عدّى ٢٦ ثانية واتوقف. ده معناه إن النطاق كبير على crt.sh — جرّب نطاق أضيق (زي sub.example.com) أو جرّب تاني في وقت أقل زحمة.'
        : ('تعذّر الوصول لـcrt.sh: ' + (e && e.message ? e.message : 'خطأ شبكة')));
    } finally { MN.busy($('run'), false); }
  }

  $('run').addEventListener('click', run);
  $('domain').addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); run(); } });
  $('dl').addEventListener('click', function () {
    if (!last) { out.innerHTML = MN.error('استخرج النتايج الأول.'); return; }
    MN.download('mr-network-subdomains-' + last.domain + '-' + MN.stamp() + '.json', MN.json(last), 'application/json');
  });
})();
