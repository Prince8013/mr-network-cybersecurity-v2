/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  function run() {
    var txt = $('hdrs').value;
    if (!txt.trim()) { out.innerHTML = MN.error('الصق الهيدرات الأول'); return; }
    var H = MNL.parseHeaders(txt);
    if (!H.list.length) { out.innerHTML = MN.error('مقدرتش أقرا أي هيدر — تأكد إن كل سطر فيه نقطتين (: )'); return; }
    var a = MNL.auditHeaders(H);
    last = { at: new Date().toISOString(), score: a.score, headers: H.map, findings: a.findings };
    var cls = a.score >= 75 ? 'ok' : a.score >= 45 ? 'warn' : 'bad';
    var missing = a.findings.filter(function (f) { return f.status === 'bad'; });
    var weak = a.findings.filter(function (f) { return f.status === 'warn'; });
    var html = '<div class="mn-panel"><h3><span>درجة هيدرات الأمان</span><span class="mn-chip ' + cls + '">' + a.score + '/100</span></h3>' + MN.scoreBar(a.score, 'من 100', 100) +
      MN.kv([['عدد الهيدرات المقروءة', String(H.list.length)], ['ناقص', String(missing.length)], ['ضعيف/جزئي', String(weak.length)]]) + '</div>';
    html += '<div class="mn-panel"><h3>التفصيل</h3>';
    a.findings.forEach(function (f) {
      var st = f.status === 'ok' ? 'ok' : f.status === 'warn' ? 'warn' : f.status === 'bad' ? 'bad' : 'na';
      html += '<div class="chk"><div class="chk-head"><span class="chk-name">' + MN.esc(f.name) + '</span>' + MN.pill(f.status === 'ok' ? 'موجود' : f.status === 'warn' ? 'محتاج تحسين' : f.status === 'bad' ? 'ناقص' : 'معلومة', st) + '</div>' +
        (f.value ? '<div class="chk-val">' + MN.esc(f.value) + '</div>' : '') + '<p class="exp">' + MN.esc(f.msg) + '</p></div>';
    });
    html += '</div>';
    out.innerHTML = html;
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('headers-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
})();
