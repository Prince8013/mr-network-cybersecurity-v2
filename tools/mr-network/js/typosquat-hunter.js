/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  async function resolveOne(v) {
    try {
      var r = await MN.dohRecords(v, 'A');
      if (r.status === 0 && r.records.length) {
        return { domain: v, status: 'مسجّل', ips: r.records.filter(function (x) { return x.type === 1; }).map(function (x) { return x.data; }).slice(0, 4) };
      }
      if (r.status === 3) return { domain: v, status: 'مش موجود', ips: [] };
      return { domain: v, status: 'بدون A', ips: [] };
    } catch (e) { return { domain: v, status: 'خطأ', ips: [], err: e.message }; }
  }
  async function run() {
    var dom = MN.normName($('domain').value);
    if (!dom || !MN.validDomain(dom)) { out.innerHTML = MN.error('اكتب نطاق صحيح'); return; }
    MN.busy($('run'), true, 'بيولّد البدائل…');
    var variants = MNL2.typoVariants(dom);
    var results = [];
    try {
      for (var i = 0; i < variants.length; i += 4) {
        var chunk = variants.slice(i, i + 4);
        var got = await Promise.all(chunk.map(resolveOne));
        results = results.concat(got);
        out.innerHTML = '<div class="mn-panel"><h3>بيشتغل… <span class="mn-chip">' + results.length + ' من ' + variants.length + '</span></h3>' +
          '<div class="mn-meter"><i style="width:' + Math.round(results.length / variants.length * 100) + '%"></i></div></div>';
      }
      var reg = results.filter(function (r) { return r.status === 'مسجّل'; });
      last = { domain: dom, at: new Date().toISOString(), checked: results.length, registered: reg, all: results };
      var rows = reg.map(function (r) { return { __cls: 'bad', ltr: [0, 1], cells: [r.domain, r.ips.join(', ') || '—', 'مسجّل'] }; });
      var html = '<div class="mn-panel"><h3><span>نطاقات مشابهة مسجّلة لـ ' + MN.esc(dom) + '</span><span class="mn-chip ' + (reg.length ? 'bad' : 'ok') + '">' + reg.length + ' من ' + results.length + '</span></h3>';
      html += MN.kv([['البدائل المولّدة', String(variants.length)], ['البدائل المفحوصة', String(results.length)], ['المسجّل منها', String(reg.length)]]);
      html += '</div>';
      if (reg.length) {
        html += '<div class="mn-panel"><h3>المسجّل (راجعه — ممكن يكون انتحال)</h3>' + MN.table(['النطاق', 'عناوين A', 'الحالة'], rows) + '</div>';
        html += '<div class="warnbox">أي نطاق هنا مش بتاعك ومش معروف عندك ممكن يكون بيستخدم في تصيّد عملاءك. راجع اللي بيستضيفه، ولو بيقلّد علامتك، ارفع شكوى لمسجّل الدومين أو لـ Google Safe Browsing.</div>';
      } else html += '<div class="notebox">مفيش أي بديل مشابه مسجّل من اللي اتفحص (' + results.length + ' بديل) — وضع كويس.</div>';
      var free = results.filter(function (r) { return r.status === 'مش موجود'; }).length;
      html += '<div class="mn-panel"><h3>تفصيل الفحص</h3>' + MN.table(['النطاق', 'الحالة', 'ملاحظة'], results.map(function (r) {
        return { __cls: r.status === 'مسجّل' ? 'bad' : '', ltr: [0], cells: [r.domain, r.status, r.ips.join(', ') || '—'] };
      })) + '</div>';
      out.innerHTML = html;
    } catch (e) { out.innerHTML = MN.error(e.message); }
    MN.busy($('run'), false);
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('typosquat-' + last.domain + '-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
})();
