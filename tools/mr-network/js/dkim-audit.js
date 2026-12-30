/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  var SEV = { crit: 'خطير', high: 'عالي', med: 'متوسط', low: 'منخفض', info: 'معلومة' };
  async function run() {
    var dom = MN.normName($('domain').value), sel = $('sel').value.trim().replace(/\.$/, '');
    if (!dom || !MN.validDomain(dom)) { out.innerHTML = MN.error('اكتب نطاق صحيح'); return; }
    if (!sel) { out.innerHTML = MN.error('اكتب المُحدِّد'); return; }
    MN.busy($('run'), true, 'بيقرأ مفتاح DKIM…');
    try {
      var host = sel + '._domainkey.' + dom;
      var r = await MN.dohRecords(host, 'TXT');
      var txt = (r.records || []).map(function (x) { return MNL.cleanTxt(x.data); }).filter(function (x) { return /(^|;)\s*(v=DKIM1|k=|p=)/i.test(x); })[0] || '';
      var d = MNL.dkimParse(txt, sel, dom);
      last = { domain: dom, selector: sel, at: new Date().toISOString(), record: txt, tags: d.tags, bits: d.bits, algo: d.algo, issues: d.issues, provider: r.provider };
      var status = r.status === 3 ? 'NXDOMAIN' : (r.status === 0 ? 'NOERROR' : 'كود ' + r.status);
      var good = !!txt && d.issues.filter(function (i) { return i.sev === 'crit' || i.sev === 'high'; }).length === 0;
      var html = '<div class="mn-panel"><h3><span>' + MN.esc(host) + '</span><span class="mn-chip ' + (good ? 'ok' : 'bad') + '">' + (good ? 'مفتاح سليم' : 'محتاج مراجعة') + '</span></h3>';
      html += MN.kv([['الاستعلام', host], ['حالة DNS', status], ['المزود', r.provider],
        ['v', d.tags.v || '—'], ['k (نوع المفتاح)', d.tags.k || 'rsa'], ['حجم المفتاح', d.bits ? d.bits + ' بت' : '—'],
        ['الخوارزمية', d.algo || '—'], ['طول p', String((d.tags.p || '').length) + ' حرف base64']]);
      html += '</div>';
      if (d.issues.length) {
        html += '<div class="mn-panel"><h3>الملاحظات</h3>';
        d.issues.forEach(function (i) { html += MN.row(MN.esc(i.msg), SEV[i.sev] || i.sev, i.sev === 'crit' || i.sev === 'high' ? 'bad' : i.sev === 'med' ? 'warn' : 'na'); });
        html += '</div>';
      }
      if (txt) html += '<div class="mn-panel"><h3>السجل الخام</h3><pre class="mn-pre">' + MN.esc(txt) + '</pre></div>';
      else html += '<div class="warnbox">مفيش سجل DKIM على <code>' + MN.esc(host) + '</code>. يا إما المُحدِّد غلط، يا إما الدومين مش بيوقّع DKIM خالص.</div>';
      out.innerHTML = html;
    } catch (e) { out.innerHTML = MN.error(e.message); }
    MN.busy($('run'), false);
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('dkim-' + last.domain + '-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
  if (!window.__MN_NO_AUTORUN) run();
})();
