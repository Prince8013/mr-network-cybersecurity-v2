/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  var NAMES = { ipv4: 'عناوين IPv4', ipv6: 'عناوين IPv6', url: 'روابط URL', domain: 'دومينات', email: 'إيميلات', hash: 'بصمات ملفات', cve: 'ثغرات CVE', path: 'مسارات مشبوهة' };
  function run() {
    var txt = $('txt').value;
    if (!txt.trim()) { out.innerHTML = MN.error('الصق نص الأول'); return; }
    var r = MNL2.extractIOCs(txt);
    last = { at: new Date().toISOString(), total: r.total, found: r.found };
    var html = '<div class="mn-panel"><h3><span>النتيجة</span><span class="mn-chip ' + (r.total ? 'ok' : 'warn') + '">' + r.total + ' مؤشر</span></h3>';
    html += MN.kv(Object.keys(NAMES).map(function (k) { return [NAMES[k], String(r.found[k].length)]; })) + '</div>';
    Object.keys(NAMES).forEach(function (k) {
      if (!r.found[k].length) return;
      var rows = r.found[k].map(function (v) {
        var verdict = MNL2.iocVerdict(v, k);
        return { __cls: verdict.length ? 'warn' : '', ltr: [0, 1], cells: [v, verdict.join('؛ ') || '—'] };
      });
      html += '<div class="mn-panel"><h3>' + NAMES[k] + ' <span class="mn-chip">' + r.found[k].length + '</span></h3>' +
        MN.table(['المؤشر', 'ملاحظة تحليلية'], rows) + '</div>';
    });
    if (!r.total) html += '<div class="warnbox">مفيش أي مؤشر معروف في النص.</div>';
    var flat = [];
    Object.keys(NAMES).forEach(function (k) { r.found[k].forEach(function (v) { flat.push({ type: k, value: v, defanged: MNL2.defang(v) }); }); });
    last.flat = flat;
    out.innerHTML = html;
  }
  $('run').onclick = run;
  $('cp').onclick = function (e) {
    if (!last) return;
    MN.copy(last.flat.map(function (x) { return x.type + '\t' + x.defanged; }).join('\n'), e.target);
  };
  $('dl').onclick = function () {
    if (!last) return;
    var csv = 'type,value,defanged\n' + last.flat.map(function (x) {
      return [x.type, '"' + x.value.replace(/"/g, '""') + '"', '"' + x.defanged + '"'].join(',');
    }).join('\n');
    MN.download('iocs-' + MN.stamp() + '.csv', '\ufeff' + csv, 'text/csv;charset=utf-8');
  };
})();
