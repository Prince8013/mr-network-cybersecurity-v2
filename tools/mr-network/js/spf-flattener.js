/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  function collect(node, ips, other, seen) {
    var p = node.parsed;
    if (p) {
      p.mechanisms.forEach(function (m) {
        if (m.type === 'ip4' || m.type === 'ip6') { if (ips.indexOf(m.raw) < 0) ips.push(m.raw); }
        else if (['all', 'include', 'redirect'].indexOf(m.type) < 0) { if (other.indexOf(m.raw) < 0) other.push(m.raw); }
      });
    }
    (node.nested || []).forEach(function (n) {
      if (seen[n.domain]) return;
      seen[n.domain] = 1;
      collect(n, ips, other, seen);
    });
  }
  function countLookups(node) {
    var n = node.lookups || 0;
    (node.nested || []).forEach(function (x) { n += countLookups(x); });
    return n;
  }
  async function run() {
    var dom = MN.normName($('domain').value);
    if (!dom || !MN.validDomain(dom)) { out.innerHTML = MN.error('اكتب نطاق صحيح'); return; }
    MN.busy($('run'), true, 'بيجمع include…');
    try {
      var res = await MNL.spfResolve(dom, function (n, t) { return MN.dohRecords(n, t); });
      if (!res.record) { out.innerHTML = MN.error('مفيش سجل SPF على ' + dom); MN.busy($('run'), false); return; }
      var ips = [], other = [], seen = {};
      seen[dom] = 1;
      collect(res, ips, other, seen);
      var allQual = (res.parsed && res.parsed.all) || 'softfail';
      var tail = allQual === 'fail' ? '-all' : allQual === 'pass' ? '+all' : allQual === 'neutral' ? '?all' : '~all';
      var flat = 'v=spf1 ' + ips.concat(other).join(' ') + ' ' + tail;
      var before = countLookups(res);
      last = { at: new Date().toISOString(), domain: dom, original: res.record, flattened: flat, ip4: ips.length, lookupsBefore: before, lookupsAfter: 0 };
      var html = '<div class="mn-panel"><h3><span>السجل المسطّح لـ ' + MN.esc(dom) + '</span><span class="mn-chip ok">0 استعلام</span></h3>';
      html += '<pre class="mn-pre">' + MN.esc(flat) + '</pre>';
      html += MN.kv([['السجل الأصلي', res.record], ['عدد الـ IP المسطّح', String(ips.length)],
        ['استعلامات قبل التسطيح', String(before) + ' من 10'], ['استعلامات بعد التسطيح', '0'],
        ['آخر ميكانيزم', tail], ['طول السجل', flat.length + ' حرف']]) + '</div>';
      if (flat.length > 450) html += '<div class="warnbox">السجل المسطّح أطول من 450 حرف — بعض المستقبلين بيعتبروا السجل الطويل جدًا مش صالح. قسّمه على include داخلي عندك أو استخدم مزوّد تسطيح.</div>';
      if (before > 10) html += '<div class="warnbox">السجل الأصلي فيه ' + before + ' استعلام — أكبر من الحد (10)، يعني permerror. التسطيح بيحل ده.</div>';
      if (other.length) html += '<div class="mn-panel"><h3>ميكانيزمات محتفظ بها</h3><div>' + other.map(function (o) { return '<span class="mn-chip">' + MN.esc(o) + '</span>'; }).join('') + '</div><p class="mn-note">دي ميكانيزمات مش IP (زي a أو mx أو exists) — اتنقلت زي ما هي، ولسه بتتحسب كاستعلام.</p></div>';
      out.innerHTML = html;
    } catch (e) { out.innerHTML = MN.error(e.message); }
    MN.busy($('run'), false);
  }
  $('run').onclick = run;
  $('cp').onclick = function (e) { if (last) MN.copy(last.flattened, e.target); };
  $('dl').onclick = function () { if (last) MN.download('spf-flat-' + last.domain + '-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
  if (!window.__MN_NO_AUTORUN) run();
})();
