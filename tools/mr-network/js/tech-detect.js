/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  function run() {
    var htxt = $('hdrs').value, html = $('html').value;
    if (!htxt.trim() && !html.trim()) { out.innerHTML = MN.error('الصق هيدرات أو كود صفحة'); return; }
    var H = MNL.parseHeaders(htxt);
    var hits = MNL.techDetect(H).concat(MNL.techFromBody(html));
    var seen = {}, uniq = [];
    hits.forEach(function (h) { if (!seen[h.name]) { seen[h.name] = 1; uniq.push(h); } });
    last = { at: new Date().toISOString(), found: uniq, headerCount: H.list.length };
    var html2 = '<div class="mn-panel"><h3><span>التقنيات المكتشفة</span><span class="mn-chip ' + (uniq.length ? 'ok' : 'warn') + '">' + uniq.length + '</span></h3>';
    html2 += MN.table(['التقنية', 'الدليل', 'الثقة'], uniq.map(function (h) {
      return { ltr: [1], cells: [h.name, h.why, h.conf] };
    }));
    html2 += '</div>';
    html2 += '<div class="mn-panel"><h3>الهيدرات الحساسة</h3>';
    var sensitive = [['server', 'السيرفر'], ['x-powered-by', 'التقنية'], ['x-aspnet-version', 'إصدار ASP.NET'], ['x-generator', 'المولّد']];
    sensitive.forEach(function (s) {
      var v = H.get(s[0]);
      html2 += MN.row(s[1] + (v ? ': ' + MN.esc(v) : ''), v ? 'مكشوف' : 'مخفي', v ? 'warn' : 'ok');
    });
    html2 += '</div>';
    out.innerHTML = html2;
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('tech-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
})();
