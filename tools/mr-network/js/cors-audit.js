/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  var SEV = { crit: 'خطير', high: 'عالي', med: 'متوسط', low: 'منخفض', info: 'معلومة' };
  async function probe() {
    var url = $('url').value.trim();
    if (!/^https?:\/\//i.test(url)) { out.innerHTML = MN.error('اكتب رابط كامل يبدأ بـ https://'); return; }
    MN.busy($('probe'), true, 'بيبعت الطلب…');
    var started = performance.now();
    var res = { url: url, at: new Date().toISOString() };
    try {
      var r = await fetch(url, { method: 'GET', mode: 'cors', credentials: 'omit', cache: 'no-store' });
      res.allowed = true; res.status = r.status; res.type = r.type;
      res.ms = Math.round(performance.now() - started);
      var exposed = [];
      r.headers.forEach(function (v, k) { exposed.push(k); });
      res.readableHeaders = exposed;
      var txt = '';
      try { txt = (await r.text()).slice(0, 200); } catch (e) {}
      res.sample = txt;
    } catch (e) {
      res.allowed = false; res.ms = Math.round(performance.now() - started); res.error = e.message;
    }
    last = res;
    var html = '<div class="mn-panel"><h3><span>اختبار CORS مباشر</span><span class="mn-chip ' + (res.allowed ? 'ok' : 'bad') + '">' + (res.allowed ? 'مسموح' : 'مرفوض') + '</span></h3>';
    html += MN.kv([['الرابط', url], ['النتيجة', res.allowed ? 'المتصفح قرأ الرد' : 'المتصفح منع القراءة'],
      ['كود الرد', String(res.status || '—')], ['زمن الطلب', res.ms + ' مللي ثانية'],
      ['عدد الهيدرات المقروءة', String((res.readableHeaders || []).length)]]);
    html += '</div>';
    html += '<div class="mn-panel"><h3>معنى النتيجة</h3><p class="mn-note">' +
      (res.allowed
        ? 'الدومين ده بيسمح للمواقع التانية تقرا منه (أو على الأقل لموقعنا). لو الـ API المفروض يكون خاص، ده إعداد فضفاض لازم يتضيّق على الأصل المسموح بس.'
        : 'المتصفح منع القراءة: يا الدومين مش بيبعت Access-Control-Allow-Origin لموقعنا، يا الطلب اترفض لأصل تاني. ده الإعداد الصح لـ API خاص.') +
      '</p></div>';
    if (res.readableHeaders && res.readableHeaders.length)
      html += '<div class="mn-panel"><h3>هيدرات ظاهرة للموقع التاني</h3><div>' + res.readableHeaders.map(function (h) { return '<span class="mn-chip">' + MN.esc(h) + '</span>'; }).join('') + '</div></div>';
    out.innerHTML = html;
    MN.busy($('probe'), false);
  }
  function run() {
    var txt = $('hdrs').value;
    if (!txt.trim()) { out.innerHTML = MN.error('الصق هيدرات الرد الأول، أو استخدم الاختبار المباشر'); return; }
    var H = MNL.parseHeaders(txt);
    var a = MNL.corsAudit(H);
    last = { at: new Date().toISOString(), mode: 'headers', score: a.score, issues: a.issues, headers: H.map };
    var cls = a.notApplicable ? 'na' : a.score >= 80 ? 'ok' : a.score >= 50 ? 'warn' : 'bad';
    var html = '<div class="mn-panel"><h3><span>تحليل هيدرات CORS</span><span class="mn-chip ' + cls + '">' + (a.notApplicable ? 'مفيش CORS' : a.score + '/100') + '</span></h3>' + (a.notApplicable ? '' : MN.scoreBar(a.score, 'من 100', 100)) +
      MN.kv([['Allow-Origin', a.acao || 'مفيش'], ['Allow-Credentials', a.acac || 'مفيش'],
        ['Allow-Methods', H.get('access-control-allow-methods') || '—'], ['Allow-Headers', H.get('access-control-allow-headers') || '—'],
        ['Max-Age', H.get('access-control-max-age') || '—']]) + '</div>';
    if (a.issues.length) {
      html += '<div class="mn-panel"><h3>الملاحظات</h3>';
      a.issues.forEach(function (i) { html += MN.row(MN.esc(i.msg), SEV[i.sev] || i.sev, i.sev === 'crit' || i.sev === 'high' ? 'bad' : i.sev === 'med' ? 'warn' : 'na'); });
      html += '</div>';
    }
    out.innerHTML = html;
  }
  $('probe').onclick = probe;
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('cors-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
})();
