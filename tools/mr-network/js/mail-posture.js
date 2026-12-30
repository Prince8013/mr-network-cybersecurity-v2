/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  var SELECTORS = ['default', 'google', 'selector1', 'selector2', 's1', 's2', 'mail', 'dkim', 'k1'];
  async function run() {
    var dom = MN.normName($('domain').value);
    if (!dom || !MN.validDomain(dom)) { out.innerHTML = MN.error('اكتب نطاق صحيح'); return; }
    MN.busy($('run'), true, 'بيفحص MX وSPF وDMARC وDKIM…');
    try {
      var mx = await MN.dohRecords(dom, 'MX');
      var spf = await MNL.spfResolve(dom, function (n, t) { return MN.dohRecords(n, t); });
      var dm = await MN.dohRecords('_dmarc.' + dom, 'TXT');
      var dmTxt = (dm.records || []).map(function (x) { return MNL.cleanTxt(x.data); }).filter(function (x) { return /v=DMARC1/i.test(x); })[0] || '';
      var d = MNL.dmarcParse(dmTxt, dom);
      var found = [];
      for (var i = 0; i < SELECTORS.length; i++) {
        var r = await MN.dohRecords(SELECTORS[i] + '._domainkey.' + dom, 'TXT');
        var t = (r.records || []).map(function (x) { return MNL.cleanTxt(x.data); }).filter(function (x) { return /(^|;)\s*(v=DKIM1|k=|p=)/i.test(x); })[0] || '';
        if (t) { var k = MNL.dkimParse(t, SELECTORS[i], dom); found.push({ sel: SELECTORS[i], bits: k.bits, revoked: !k.tags.p }); }
      }
      function cnt(n) { var c = n.lookups || 0; (n.nested || []).forEach(function (x) { c += cnt(x); }); return c; }
      var lookups = cnt(spf);
      var mxRows = (mx.records || []).filter(function (x) { return x.type === 15; }).map(function (x) { return x.data; });
      var score = 0, todo = [];
      if (mxRows.length) score += 20; else todo.push('مفيش سجلات MX — النطاق مش بيستقبل بريد');
      if (spf.record) { score += 20; if (lookups > 10) todo.push('SPF فيه ' + lookups + ' استعلام (أكبر من 10) — هيبقى permerror'); }
      else todo.push('مفيش سجل SPF');
      if ((spf.parsed && spf.parsed.all) === 'fail') score += 10;
      else if (spf.record) todo.push('SPF مش بينتهي بـ -all — أي سيرفر يقدر يبعت باسمك ضمنيًا');
      if (d.tags.p === 'reject') score += 30;
      else if (d.tags.p === 'quarantine') { score += 18; todo.push('DMARC على quarantine — الأفضل reject بعد ما تتأكد من التقارير'); }
      else if (d.tags.p === 'none') todo.push('DMARC p=none — بيسجّل بس ومش بيمنع الانتحال');
      else todo.push('مفيش DMARC');
      if (found.length) score += 20; else todo.push('مفيش مفتاح DKIM على المُحدِّدات الشائعة — التوقيع غالبًا مش متظبط');
      var html = '<div class="mn-panel"><h3><span>جاهزية بريد ' + MN.esc(dom) + '</span><span class="mn-chip ' + (score >= 80 ? 'ok' : score >= 50 ? 'warn' : 'bad') + '">' + score + '/100</span></h3>';
      html += MN.scoreBar(score, 'من 100', 100);
      html += MN.kv([['سجلات MX', mxRows.length ? mxRows.join(' | ') : 'مفيش'],
        ['SPF', spf.record || 'مفيش'], ['استعلامات SPF', String(lookups) + ' من 10'],
        ['DMARC', dmTxt || 'مفيش'], ['سياسة DMARC', d.tags.p || '—'],
        ['DKIM', found.length ? found.map(function (f) { return f.sel + ' (' + (f.bits || '?') + ' بت' + (f.revoked ? '، ملغي' : '') + ')'; }).join(', ') : 'مفيش على المُحدِّدات الشائعة']]) + '</div>';
      html += '<div class="mn-panel"><h3>الأولويات</h3>';
      if (!todo.length) html += '<div class="notebox">كل الأساسيات موجودة: MX وSPF صارم وDMARC reject وDKIM شغال.</div>';
      else todo.forEach(function (t, i) { html += MN.row(MN.esc(t), i === 0 ? 'ابدأ بده' : 'بعد كده', i === 0 ? 'bad' : 'warn'); });
      html += '</div>';
      last = { at: new Date().toISOString(), domain: dom, score: score, mx: mxRows, spf: spf.record, lookups: lookups, dmarc: dmTxt, dkim: found, todo: todo };
      out.innerHTML = html;
    } catch (e) { out.innerHTML = MN.error(e.message); }
    MN.busy($('run'), false);
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('mail-posture-' + last.domain + '-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
  if (!window.__MN_NO_AUTORUN) run();
})();
