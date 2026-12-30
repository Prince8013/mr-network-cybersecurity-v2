/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  var SEV = { crit: 'خطير', high: 'عالي', med: 'متوسط', low: 'منخفض', info: 'معلومة' };
  function run() {
    var raw = $('raw').value;
    if (!raw.trim()) { out.innerHTML = MN.error('الصق رأس الرسالة الأول'); return; }
    var r = MNL.emailAuthParse(raw);
    if (!r.from && !r.received.length) { out.innerHTML = MN.error('مفيش هيدرات إيميل واضحة في النص'); return; }
    last = { at: new Date().toISOString(), from: r.from, returnPath: r.returnPath, replyTo: r.replyTo, subject: r.subject, auth: r.auth, issues: r.issues, hops: r.hops };
    if (r.from && (!r.fromDom || r.fromDom.indexOf('.') < 0)) r.issues.unshift({ sev: 'high', msg: 'دومين المرسل غير صالح (' + (r.fromDom || 'مفيش دومين') + ') — عنوان مش قابل للرد ومؤشر تزوير' });
    if (r.subjectRisk === 'عالية') { /* already in issues */ }
    var crit = r.issues.filter(function (i) { return i.sev === 'crit'; }).length;
    var high = r.issues.filter(function (i) { return i.sev === 'high'; }).length;
    var verdict = crit ? 'مشبوه جدًا — راجع قبل أي إجراء' : high ? 'مشبوه — فيه علامات انتحال' : 'مفيش علامات انتحال واضحة';
    var cls = crit ? 'bad' : high ? 'warn' : 'ok';
    var html = '<div class="mn-panel"><h3><span>الحكم الأولي</span><span class="mn-chip ' + cls + '">' + MN.esc(verdict) + '</span></h3>';
    html += MN.kv([['من (From)', r.from || '—'], ['Return-Path', r.returnPath || '—'], ['Reply-To', r.replyTo || '—'],
      ['الموضوع', r.subject || '—'], ['التاريخ', r.date || '—'], ['Message-ID', r.messageId || '—'],
      ['SPF', r.auth.spf || 'غير مذكور'], ['DKIM', r.auth.dkim || 'غير مذكور'], ['DMARC', r.auth.dmarc || 'غير مذكور']]);
    html += '</div>';
    html += '<div class="mn-panel"><h3>المصادقة</h3>' + MN.table(['الفحص', 'النتيجة'], ['spf', 'dkim', 'dmarc', 'arc'].map(function (k) {
      var v = r.auth[k] || '—';
      return { __cls: v === 'pass' ? 'ok' : v === 'fail' ? 'bad' : v === 'softfail' ? 'warn' : '', cells: [k.toUpperCase(), v] };
    })) + '</div>';
    if (r.issues.length) {
      html += '<div class="mn-panel"><h3>الملاحظات (' + r.issues.length + ')</h3>';
      r.issues.forEach(function (i) { html += MN.row(MN.esc(i.msg), SEV[i.sev] || i.sev, i.sev === 'crit' || i.sev === 'high' ? 'bad' : i.sev === 'med' ? 'warn' : 'na'); });
      html += '</div>';
    }
    if (r.hops.length) {
      html += '<div class="mn-panel"><h3>سلسلة الاستلام</h3>' + MN.table(['#', 'من', 'بواسطة', 'IP'], r.hops.map(function (h, i) {
        return { ltr: [1, 2, 3], cells: [String(i + 1), h.from || '—', h.by || '—', h.ip || '—'] };
      })) + '<p class="mn-note">الترتيب من الأحدث للأقدم زي ما هو في الهيدر. آخر قفزة هي الأقرب لسيرفرك.</p></div>';
    }
    out.innerHTML = html;
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('email-auth-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
})();
