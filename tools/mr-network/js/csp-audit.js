/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  var SEV = { crit: 'خطير', high: 'عالي', med: 'متوسط', low: 'منخفض', info: 'معلومة' };
  function run() {
    var pol = $('pol').value.trim();
    if (!pol) { out.innerHTML = MN.error('الصق سياسة CSP الأول'); return; }
    var c = MNL.cspParse(pol);
    last = { at: new Date().toISOString(), policy: pol, score: c.score, directives: c.directives, issues: c.issues };
    var cls = c.score >= 70 ? 'ok' : c.score >= 45 ? 'warn' : 'bad';
    var html = '<div class="mn-panel"><h3><span>تقييم السياسة</span><span class="mn-chip ' + cls + '">' + c.score + '/100</span></h3>' + MN.scoreBar(c.score, 'قوة CSP', 100) +
      MN.kv([['عدد التوجيهات', String(c.count)], ['توجيهات خطيرة', String(c.crit)]]) + '</div>';
    html += '<div class="mn-panel"><h3>التوجيهات</h3>' + MN.table(['التوجيه', 'القيم'], Object.keys(c.directives).map(function (k) {
      return { ltr: [0, 1], cells: [k, c.directives[k].join(' ') || '(فاضي)'] };
    })) + '</div>';
    if (c.issues.length) {
      html += '<div class="mn-panel"><h3>الملاحظات</h3>';
      c.issues.forEach(function (i) { html += MN.row(MN.esc(i.msg), SEV[i.sev] || i.sev, i.sev === 'crit' || i.sev === 'high' ? 'bad' : i.sev === 'med' ? 'warn' : 'na'); });
      html += '</div>';
    } else html += '<div class="notebox">مفيش ملاحظات — سياسة قوية.</div>';
    out.innerHTML = html;
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('csp-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
})();
