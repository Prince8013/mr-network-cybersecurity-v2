/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  var SEV = { crit: 'خطير', high: 'عالي', med: 'متوسط', low: 'منخفض', info: 'معلومة' };
  function run() {
    var txt = $('ck').value;
    if (!txt.trim()) { out.innerHTML = MN.error('الصق سطور الكوكيز الأول'); return; }
    var a = MNL.cookieAudit(txt);
    last = { at: new Date().toISOString(), score: a.score, cookies: a.cookies.map(function (c) {
      return { name: c.name, secure: !!c.attrs.secure, httpOnly: !!c.attrs.httponly, sameSite: c.attrs.samesite || '', domain: c.attrs.domain || '', path: c.attrs.path || '', session: !!c.session, issues: c.issues };
    }), issues: a.issues };
    var cls = a.score >= 75 ? 'ok' : a.score >= 45 ? 'warn' : 'bad';
    var html = '<div class="mn-panel"><h3><span>تقييم الكوكيز</span><span class="mn-chip ' + cls + '">' + a.score + '/100</span></h3>' + MN.scoreBar(a.score, 'من 100', 100) +
      MN.kv([['عدد الكوكيز', String(a.cookies.length)], ['عدد الملاحظات', String(a.issues.length)]]) + '</div>';
    if (a.cookies.length) {
      html += '<div class="mn-panel"><h3>الكوكيز</h3>' + MN.table(['الاسم', 'Secure', 'HttpOnly', 'SameSite', 'العمر', 'Domain'], a.cookies.map(function (c) {
        return { __cls: c.issues.some(function (i) { return i.sev === 'high' || i.sev === 'crit'; }) ? 'bad' : c.issues.length ? 'warn' : 'ok', ltr: [0],
          cells: [c.name, c.attrs.secure ? '✓' : '✗', c.attrs.httponly ? '✓' : '✗', (c.attrs.samesite || '—'),
            c.session ? 'جلسة' : (c.attrs['max-age'] ? c.attrs['max-age'] + ' ث' : 'بتاريخ'), c.attrs.domain || '—'] };
      })) + '</div>';
    }
    if (a.issues.length) {
      html += '<div class="mn-panel"><h3>الملاحظات</h3>';
      a.issues.forEach(function (i) { html += MN.row(MN.esc(i.msg), SEV[i.sev] || i.sev, i.sev === 'crit' || i.sev === 'high' ? 'bad' : i.sev === 'med' ? 'warn' : 'na'); });
      html += '</div>';
    }
    out.innerHTML = html;
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('cookies-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
})();
