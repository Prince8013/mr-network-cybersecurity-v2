/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  var SEV = { crit: 'خطير', high: 'عالي', med: 'متوسط', low: 'منخفض', info: 'معلومة' };
  async function run() {
    var dom = MN.normName($('domain').value);
    if (!dom || !MN.validDomain(dom)) { out.innerHTML = MN.error('اكتب نطاق صحيح'); return; }
    MN.busy($('run'), true, 'بيقرأ _dmarc…');
    try {
      var r = await MN.dohRecords('_dmarc.' + dom, 'TXT');
      var txts = (r.records || []).map(function (x) { return MNL.cleanTxt(x.data); }).filter(function (x) { return /v=DMARC1/i.test(x); });
      var d = MNL.dmarcParse(txts[0] || '', dom);
      last = { domain: dom, at: new Date().toISOString(), record: d.record, tags: d.tags, score: d.score, grade: d.grade, issues: d.issues, provider: r.provider };
      var html = '<div class="mn-panel"><h3><span>سياسة DMARC لـ ' + MN.esc(dom) + '</span><span class="mn-chip ' + (d.score >= 70 ? 'ok' : d.score >= 40 ? 'warn' : 'bad') + '">' + d.grade + ' · ' + d.score + '/100</span></h3>';
      html += MN.scoreBar(d.score, 'قوة السياسة', 100);
      html += MN.kv([['السجل', d.record || 'مفيش'],
        ['السياسة p', (d.tags.p || '—')], ['سياسة النطاقات الفرعية sp', d.tags.sp || 'زي p'],
        ['نسبة التطبيق pct', d.tags.pct || '100'], ['تقارير rua', d.tags.rua || '—'],
        ['محاذاة DKIM', d.tags.adkim || 'relaxed'], ['محاذاة SPF', d.tags.aspf || 'relaxed'], ['الاستعلام من', r.provider]]);
      html += '</div>';
      if (d.issues.length) {
        html += '<div class="mn-panel"><h3>الملاحظات (' + d.issues.length + ')</h3>';
        d.issues.forEach(function (i) { html += MN.row(MN.esc(i.msg), SEV[i.sev] || i.sev, i.sev === 'crit' || i.sev === 'high' ? 'bad' : i.sev === 'med' ? 'warn' : 'na'); });
        html += '</div>';
      }
      if (!d.record) html += '<div class="warnbox">مفيش سجل DMARC على <code>_dmarc.' + MN.esc(dom) + '</code> — يعني أي حد يقدر يبعت باسم الدومين ومفيش تقارير بتوصلك.</div>';
      out.innerHTML = html;
    } catch (e) { out.innerHTML = MN.error(e.message); }
    MN.busy($('run'), false);
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('dmarc-' + last.domain + '-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
  if (!window.__MN_NO_AUTORUN) run();
})();
