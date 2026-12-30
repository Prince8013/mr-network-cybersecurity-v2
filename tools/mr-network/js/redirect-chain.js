/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  var SEV = { crit: 'خطير', high: 'عالي', med: 'متوسط', low: 'منخفض', info: 'معلومة' };
  function run() {
    var txt = $('hdrs').value;
    if (!txt.trim()) { out.innerHTML = MN.error('الصق ناتج curl أو خطوات التحويل'); return; }
    var r = MNL.redirectParse(txt);
    if (!r.hops.length) { out.innerHTML = MN.error('مفيش ردود HTTP في النص. جرّب: curl -sIL https://example.com'); return; }
    last = { at: new Date().toISOString(), hops: r.hops, issues: r.issues };
    var html = '<div class="mn-panel"><h3><span>سلسلة التحويل</span><span class="mn-chip">' + r.hops.length + ' خطوة</span></h3>';
    html += MN.table(['#', 'الكود', 'الوجهة', 'السيرفر'], r.hops.map(function (h, i) {
      return { __cls: h.code >= 300 && h.code < 400 ? 'warn' : h.code >= 400 ? 'bad' : 'ok', ltr: [2],
        cells: [String(i + 1), String(h.code) + ' ' + (h.reason || ''), h.location || '—', h.server || '—'] };
    }));
    html += '</div>';
    if (r.issues.length) {
      html += '<div class="mn-panel"><h3>الملاحظات</h3>';
      r.issues.forEach(function (i) { html += MN.row(MN.esc(i.msg), SEV[i.sev] || i.sev, i.sev === 'crit' || i.sev === 'high' ? 'bad' : i.sev === 'med' ? 'warn' : 'na'); });
      html += '</div>';
    } else html += '<div class="notebox">مفيش ملاحظات على السلسلة.</div>';
    out.innerHTML = html;
  }
  async function probe() {
    var url = $('url').value.trim();
    if (!/^https?:\/\//i.test(url)) { out.innerHTML = MN.error('اكتب رابط كامل'); return; }
    MN.busy($('probe'), true, 'بيتبع التحويلات…');
    try {
      var r = await fetch(url, { redirect: 'follow', mode: 'cors', cache: 'no-store' });
      var finalUrl = r.url || url;
      last = { at: new Date().toISOString(), requested: url, finalUrl: finalUrl, status: r.status, redirected: finalUrl !== url };
      var html = '<div class="mn-panel"><h3><span>نتيجة الاختبار المباشر</span><span class="mn-chip ' + (finalUrl !== url ? 'warn' : 'ok') + '">' + (finalUrl !== url ? 'فيه تحويل' : 'مفيش تحويل') + '</span></h3>';
      html += MN.kv([['الرابط المطلوب', url], ['آخر عنوان', finalUrl], ['كود الرد', String(r.status)],
        ['بروتوكول', finalUrl.split(':')[0]]]) + '</div>';
      if (finalUrl.indexOf('http:') === 0) html += '<div class="warnbox">الرابط النهائي على HTTP غير مشفّر — أي بيانات بتتبعت ممكن تتقرا في الطريق.</div>';
      out.innerHTML = html;
    } catch (e) {
      out.innerHTML = MN.error('المتصفح منع قراءة الرد (' + e.message + '). ده طبيعي لو الموقع مش بيسمح لموقعنا — استخدم ناتج curl في الخانة اللي فوق.');
    }
    MN.busy($('probe'), false);
  }
  $('run').onclick = run;
  $('probe').onclick = probe;
  $('dl').onclick = function () { if (last) MN.download('redirects-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
})();
