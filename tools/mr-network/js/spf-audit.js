/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  var SEV = { crit: 'خطير', high: 'عالي', med: 'متوسط', low: 'منخفض', info: 'معلومة' };
  function chain(node, depth, rows) {
    rows.push({ __cls: depth === 0 ? '' : '', ltr: [1], cells: [
      new Array(depth + 1).join('— ') + node.domain, (node.record || 'مفيش'), String(node.lookups || 0),
      node.count > 1 ? 'مكرر ×' + node.count : 'واحد' ] });
    (node.nested || []).forEach(function (n) { chain(n, depth + 1, rows); });
  }
  async function run() {
    var dom = MN.normName($('domain').value);
    if (!dom || !MN.validDomain(dom)) { out.innerHTML = MN.error('اكتب نطاق صحيح'); return; }
    MN.busy($('run'), true, 'بيقرأ TXT ويتبع include…');
    try {
      var res = await MNL.spfResolve(dom, function (n, t) { return MN.dohRecords(n, t); });
      var rows = [];
      function countLookups(node) {
        var n = node.lookups || 0;
        (node.nested || []).forEach(function (x) { n += countLookups(x); });
        return n;
      }
      var lookups = countLookups(res);
      chain(res, 0, rows);
      var problems = res.problems.slice();
      if (lookups > 10) problems.push({ sev: 'crit', msg: 'عدد الاستعلامات ' + lookups + ' أكبر من 10 — SPF هيرجع permerror والمستقبلين هيتجاهلوه' });
      else if (lookups === 10) problems.push({ sev: 'med', msg: 'عدد الاستعلامات 10 بالظبط — على الحد، أي include جديد هيكسره' });
      var crit = problems.filter(function (p) { return p.sev === 'crit'; }).length;
      var high = problems.filter(function (p) { return p.sev === 'high'; }).length;
      var med = problems.filter(function (p) { return p.sev === 'med'; }).length;
      var score = Math.max(0, 100 - crit * 35 - high * 20 - med * 8);
      last = { domain: dom, at: new Date().toISOString(), lookups: lookups, record: res.record, problems: problems, tree: res };
      var html = '<div class="mn-panel"><h3><span>سجل SPF لـ ' + MN.esc(dom) + '</span><span class="mn-chip ' + (score >= 70 ? 'ok' : score >= 40 ? 'warn' : 'bad') + '">' + score + '/100</span></h3>';
      html += MN.scoreBar(score, 'تقييم السجل', 100);
      html += MN.kv([['السجل', res.record || '—'], ['عدد الاستعلامات DNS', lookups + ' من 10'],
        ['عدد سجلات SPF', String(res.count)], ['آخر ميكانيزم', (res.parsed && res.parsed.all) || 'مفيش all']]);
      html += '</div>';
      if (problems.length) {
        html += '<div class="mn-panel"><h3>الملاحظات</h3>';
        problems.forEach(function (p) { html += MN.row(MN.esc(p.msg), SEV[p.sev] || p.sev, p.sev === 'crit' || p.sev === 'high' ? 'bad' : p.sev === 'med' ? 'warn' : 'na'); });
        html += '</div>';
      } else html += '<div class="notebox">مفيش ملاحظات على السجل — سليم وعدد الاستعلامات في الحد.</div>';
      html += '<div class="mn-panel"><h3>شجرة include</h3>' + MN.table(['الدومين', 'السجل', 'استعلاماته', 'العدد'], rows) + '</div>';
      out.innerHTML = html;
    } catch (e) { out.innerHTML = MN.error(e.message); }
    MN.busy($('run'), false);
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('spf-' + last.domain + '-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
  if (!window.__MN_NO_AUTORUN) run();
})();
