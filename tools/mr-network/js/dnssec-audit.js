/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  async function run() {
    var dom = MN.normName($('domain').value);
    if (!dom || !MN.validDomain(dom)) { out.innerHTML = MN.error('اكتب نطاق صحيح'); return; }
    MN.busy($('run'), true, 'بيقرأ DS وDNSKEY…');
    try {
      var ds = await MN.dohRecords(dom, 'DS');
      var key = await MN.dohRecords(dom, 'DNSKEY');
      var a = await MN.dohRecords(dom, 'A');
      var dsRows = (ds.records || []).map(function (r) { return r.data; });
      var keyRows = (key.records || []).map(function (r) { return String(r.data).split(' ').slice(0, 4).join(' ') + ' …'; });
      var signed = dsRows.length > 0 || keyRows.length > 0;
      var validated = !!a.ad;
      var issues = [];
      if (!signed) issues.push('الدومين مش موقّع DNSSEC — أي حد في مسار DNS يقدر يزوّر الردود (DNS spoofing)');
      if (signed && !validated) issues.push('فيه مفاتيح لكن المُحلِّل (Cloudflare) مرجّعش AD flag — السلسلة ممكن تكون مكسورة أو الأب مش موقّع');
      if (signed && validated) issues.push('التوقيع موجود والسلسلة متحققة (AD=1) — الردود محمية من التزوير');
      if (dsRows.length > 1) issues.push('أكثر من سجل DS — ده طبيعي أثناء تدوير المفاتيح، بس راجع تواريخه');
      last = { domain: dom, at: new Date().toISOString(), ds: dsRows, dnskey: keyRows, ad: validated, provider: a.provider };
      var html = '<div class="mn-panel"><h3><span>DNSSEC لـ ' + MN.esc(dom) + '</span><span class="mn-chip ' + (validated ? 'ok' : signed ? 'warn' : 'bad') + '">' + (validated ? 'موقّع ومتحقَّق' : signed ? 'موقّع جزئيًا' : 'غير موقّع') + '</span></h3>';
      html += MN.kv([['سجلات DS', String(dsRows.length)], ['سجلات DNSKEY', String(keyRows.length)],
        ['AD flag من المُحلِّل', validated ? 'نعم (1)' : 'لأ (0)'], ['المُحلِّل', a.provider],
        ['حالة DS', String(ds.status)], ['حالة DNSKEY', String(key.status)]]);
      html += '</div>';
      html += '<div class="mn-panel"><h3>التقييم</h3>';
      issues.forEach(function (m, i) { html += MN.row(MN.esc(m), i === 0 && !signed ? 'غير موقّع' : (validated ? 'سليم' : 'ملاحظة'), !signed ? 'bad' : validated ? 'ok' : 'warn'); });
      html += '</div>';
      if (dsRows.length) html += '<div class="mn-panel"><h3>سجلات DS</h3><pre class="mn-pre">' + MN.esc(dsRows.join('\n')) + '</pre></div>';
      if (keyRows.length) html += '<div class="mn-panel"><h3>سجلات DNSKEY</h3><pre class="mn-pre">' + MN.esc(keyRows.join('\n')) + '</pre></div>';
      out.innerHTML = html;
    } catch (e) { out.innerHTML = MN.error(e.message); }
    MN.busy($('run'), false);
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('dnssec-' + last.domain + '-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
  if (!window.__MN_NO_AUTORUN) run();
})();
