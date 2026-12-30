/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  var SEV = { crit: 'خطير', high: 'عالي', med: 'متوسط', low: 'منخفض', info: 'معلومة' };
  function fmtFp(fp) { return fp ? fp.match(/.{1,2}/g).join(':').toUpperCase() : '—'; }
  async function render(certs, rawLen) {
    var html = '';
    for (var i = 0; i < certs.length; i++) {
      var c = certs[i], fp = await MNL2.fingerprints(c.der), f = MNL2.certFindings(c);
      var cn = c.cn || '—';
      html += '<div class="mn-panel"><h3><span>' + (i === 0 ? 'الشهادة' : 'شهادة سلسلة #' + (i + 1)) + ': ' + MN.esc(cn) + '</span>' +
        '<span class="mn-chip ' + (c.expired ? 'bad' : c.daysLeft < 30 ? 'warn' : 'ok') + '">' + (c.expired ? 'منتهية' : 'باقي ' + c.daysLeft + ' يوم') + '</span></h3>';
      html += MN.kv([
        ['الاسم (CN)', cn], ['جهة الإصدار', c.issuerO + ' — ' + c.issuerCN],
        ['الموضوع', c.subject.map(function (p) { return p.key + '=' + p.value; }).join(', ')],
        ['صالح من', c.notBefore.date.toISOString().slice(0, 19).replace('T', ' ')],
        ['صالح لحد', c.notAfter.date.toISOString().slice(0, 19).replace('T', ' ')],
        ['إصدار الشهادة', 'v' + c.version], ['الرقم التسلسلي', c.serial],
        ['خوارزمية التوقيع', c.sigAlg], ['نوع المفتاح', c.keyType + (c.curve ? ' / ' + c.curve : '') + (c.keyBits ? ' / ' + c.keyBits + ' بت' : '')],
        ['CA؟', c.isCA ? 'نعم' : 'لأ'], ['الاستخدامات', c.keyUsage.join(', ') || '—'], ['الغرض', c.extKeyUsage.join(', ') || '—'],
        ['عدد أسماء SAN', String(c.sans.length)], ['حجم الشهادة', MN.bytes(c.der.length)],
        ['بصمة SHA-256', fmtFp(fp['SHA-256'])], ['بصمة SHA-1', fmtFp(fp['SHA-1'])], ['بصمة SHA-512', fmtFp(fp['SHA-512'])]
      ]);
      html += '</div>';
      if (c.sans.length) {
        html += '<div class="mn-panel"><h3>الأسماء (SAN)</h3><div>' + c.sans.map(function (s) {
          return '<span class="mn-chip">' + MN.esc(s.type + ': ' + s.value) + '</span>';
        }).join('') + '</div></div>';
      }
      if (f.length) {
        html += '<div class="mn-panel"><h3>الملاحظات</h3>';
        f.forEach(function (x) { html += MN.row(MN.esc(x.msg), SEV[x.sev] || x.sev, x.sev === 'crit' || x.sev === 'high' ? 'bad' : x.sev === 'med' ? 'warn' : 'na'); });
        html += '</div>';
      } else html += '<div class="notebox">مفيش ملاحظات على الشهادة دي.</div>';
    }
    out.innerHTML = html;
  }
  async function run() {
    var text = $('pem').value;
    var pems = MNL2.parsePEM(text);
    if (!pems.length) { out.innerHTML = MN.error('مفيش شهادة PEM في النص. الصق من -----BEGIN CERTIFICATE----- لـ -----END CERTIFICATE-----'); return; }
    MN.busy($('run'), true, 'بيفك الشهادة…');
    try {
      var certs = pems.filter(function (p) { return /CERTIFICATE/i.test(p.label); }).map(function (p) { return MNL2.parseCert(p.der); });
      if (!certs.length) throw new Error('الملف مفيهوش شهادة X.509');
      last = { at: new Date().toISOString(), count: certs.length, certs: certs.map(function (c) {
        return { cn: c.cn, issuer: c.issuerCN, notBefore: c.notBefore.iso, notAfter: c.notAfter.iso, daysLeft: c.daysLeft,
          key: c.keyType + ' ' + (c.keyBits || ''), sig: c.sigAlg, sans: c.sans.map(function (s) { return s.value; }) };
      }) };
      var head = '<div class="mn-panel"><h3><span>نتيجة الفحص</span><span class="mn-chip ok">' + certs.length + ' شهادة</span></h3>' +
        MN.kv([['عدد الشهادات في النص', String(certs.length)], ['نوع الملف', pems[0].label]]) + '</div>';
      out.innerHTML = head;
      await render(certs);
      out.innerHTML = head + out.innerHTML;
    } catch (e) { out.innerHTML = MN.error(e.message); }
    MN.busy($('run'), false);
  }
  $('run').onclick = run;
  $('pick').onclick = function () { $('file').click(); };
  $('file').onchange = async function (e) {
    var f = e.target.files && e.target.files[0];
    if (!f) return;
    var buf = await MN.readFile(f);
    var bytes = new Uint8Array(buf);
    var isPem = /-----BEGIN/.test(String.fromCharCode.apply(null, bytes.slice(0, 60)));
    if (isPem) { $('pem').value = new TextDecoder().decode(bytes); run(); return; }
    try {
      var c = MNL2.parseCert(bytes);
      var fp = await MNL2.fingerprints(bytes);
      var fnd = MNL2.certFindings(c);
      last = { at: new Date().toISOString(), count: 1, certs: [{ cn: c.cn, issuer: c.issuerCN, notBefore: c.notBefore.iso, notAfter: c.notAfter.iso, daysLeft: c.daysLeft, sig: c.sigAlg }] };
      out.innerHTML = '<div class="mn-panel"><h3><span>' + MN.esc(c.cn) + '</span><span class="mn-chip ok">DER</span></h3>' +
        MN.kv([['جهة الإصدار', c.issuerCN], ['صالح لحد', c.notAfter.date.toISOString().slice(0, 10)], ['باقي', c.daysLeft + ' يوم'],
          ['المفتاح', c.keyType + ' ' + (c.keyBits || '')], ['التوقيع', c.sigAlg], ['بصمة SHA-256', fmtFp(fp['SHA-256'])]]) + '</div>' +
        (fnd.length ? '<div class="mn-panel"><h3>الملاحظات</h3>' + fnd.map(function (x) { return MN.row(MN.esc(x.msg), SEV[x.sev], x.sev === 'crit' || x.sev === 'high' ? 'bad' : 'warn'); }).join('') + '</div>' : '');
    } catch (err) { out.innerHTML = MN.error('الملف مش شهادة قابلة للقراءة: ' + err.message); }
  };
  $('dl').onclick = function () { if (last) MN.download('cert-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
})();
