/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  var STATUS = { 0: 'NOERROR', 1: 'FORMERR', 2: 'SERVFAIL', 3: 'NXDOMAIN', 4: 'NOTIMP', 5: 'REFUSED' };
  async function run() {
    var dom = MN.normName($('domain').value);
    if (!dom || !MN.validDomain(dom)) { out.innerHTML = MN.error('اكتب نطاق صحيح، مثال: example.com'); return; }
    var type = $('rtype').value;
    MN.busy($('run'), true, 'بيستعلم من DNS…');
    try {
      var types = type === 'ALL' ? ['A', 'AAAA', 'MX', 'TXT', 'NS', 'CAA', 'SOA'] : [type];
      var data = {}, rows = [], provider = '', total = 0;
      for (var i = 0; i < types.length; i++) {
        var r = await MN.dohRecords(dom, types[i]);
        provider = r.provider;
        data[types[i]] = { status: r.status, ad: r.ad, records: r.records };
        (r.records || []).forEach(function (a) {
          total++;
          rows.push({ __cls: r.status === 0 ? '' : 'bad', ltr: [1, 2],
            cells: [types[i], String(a.name || '').replace(/\.$/, '') === dom ? '—' : a.name, String(a.data).slice(0, 240), a.TTL + ' ث'] });
        });
        if (r.status === 3) rows.push({ __cls: 'bad', cells: [types[i], dom, 'النطاق مش موجود (NXDOMAIN)', '—'] });
      }
      last = { domain: dom, provider: provider, at: new Date().toISOString(), data: data };
      var html = '<div class="mn-panel"><h3><span>نتيجة ' + MN.esc(dom) + '</span><span class="mn-chip ok">' + MN.esc(provider) + '</span></h3>';
      html += MN.kv([['النطاق', dom], ['عدد السجلات', String(total)], ['الحالة', STATUS[data[types[0]].status] || ('كود ' + data[types[0]].status)],
        ['DNSSEC موثّق (AD flag)', data[types[0]].ad ? 'نعم' : 'لأ']]);
      html += '</div>';
      if (rows.length) html += '<div class="mn-panel"><h3>السجلات</h3>' + MN.table(['النوع', 'الاسم', 'القيمة', 'TTL'], rows) + '</div>';
      else html += MN.error('مفيش سجلات من النوع ' + types.join('/') + ' على النطاق ده');
      var nx = types.filter(function (t) { return data[t].status === 3; });
      if (nx.length) html += '<div class="warnbox">النطاق ' + MN.esc(dom) + ' بيرد NXDOMAIN — يعني مش مسجّل أو مش مفعّل في DNS.</div>';
      out.innerHTML = html;
    } catch (e) {
      out.innerHTML = MN.error('تعذّر الاستعلام: ' + e.message);
    }
    MN.busy($('run'), false);
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (!last) return; MN.download('dns-' + last.domain + '-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
  $('cp').onclick = function (e) { if (last) MN.copy(MN.json(last), e.target); };
  if (!window.__MN_NO_AUTORUN) run();
})();
