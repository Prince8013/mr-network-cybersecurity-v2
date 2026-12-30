/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  function run() {
    var txt = $('hdrs').value;
    if (!txt.trim()) { out.innerHTML = MN.error('الصق هيدرات الرد الأول'); return; }
    var H = MNL.parseHeaders(txt);
    var lim = H.get('ratelimit-limit') || H.get('x-ratelimit-limit');
    var rem = H.get('ratelimit-remaining') || H.get('x-ratelimit-remaining');
    var reset = H.get('ratelimit-reset') || H.get('x-ratelimit-reset');
    var policy = H.get('ratelimit-policy') || '';
    var used = H.get('x-ratelimit-used');
    var retry = H.get('retry-after');
    var resource = H.get('x-ratelimit-resource');
    var found = !!(lim || rem || reset || retry || policy);
    var L = parseInt(lim, 10), R = parseInt(rem, 10), S = parseInt(reset, 10);
    var resetInfo = '';
    if (!isNaN(S)) {
      var deltaSec = S > 1e9 ? S - Math.floor(Date.now() / 1000) : S;
      resetInfo = deltaSec > 0 ? 'بعد ' + MNL2.humanDur(deltaSec) : 'فات (الحصة المفروض اتجددت)';
    }
    var pct = (!isNaN(L) && !isNaN(R) && L > 0) ? Math.round((L - R) / L * 100) : null;
    var issues = [];
    if (!found) issues.push({ sev: 'info', msg: 'مفيش هيدرات حدود معدل في الرد — الـ API ممكن يكون مش مطبّق حدود أو مخفيها' });
    if (!isNaN(R) && R === 0) issues.push({ sev: 'high', msg: 'الحصة خلصت (Remaining = 0) — أي طلب جديد هيترفض لحد التجديد' });
    else if (pct !== null && pct >= 90) issues.push({ sev: 'med', msg: 'استهلكت ' + pct + '% من الحصة — قربت من الحد' });
    if (retry) issues.push({ sev: 'high', msg: 'فيه Retry-After = ' + retry + ' — السيرفر بيطلب منك توقف قبل المحاولة التانية' });
    if (H.get('x-ratelimit-resource')) issues.push({ sev: 'info', msg: 'الحصة دي خاصة بمورد: ' + H.get('x-ratelimit-resource') });
    last = { at: new Date().toISOString(), limit: L || null, remaining: R || null, reset: S || null, retryAfter: retry || null, policy: policy || null, percentUsed: pct };
    var html = '<div class="mn-panel"><h3><span>حالة حدود المعدل</span><span class="mn-chip ' + (!found ? 'warn' : (pct !== null && pct >= 90) || retry ? 'bad' : 'ok') + '">' + (!found ? 'مفيش هيدرات' : (pct === null ? 'موجود' : pct + '% مستهلك')) + '</span></h3>';
    html += MN.kv([['الحد (Limit)', isNaN(L) ? '—' : String(L)], ['الباقي (Remaining)', isNaN(R) ? '—' : String(R)],
      ['المستخدم (Used)', used || (isNaN(L) || isNaN(R) ? '—' : String(L - R))], ['التجديد (Reset)', isNaN(S) ? '—' : (resetInfo || String(S))],
      ['سياسة النافذة (Policy)', policy || '—'], ['Retry-After', retry || '—'], ['المورد', resource || '—']]) + '</div>';
    if (pct !== null) html += '<div class="mn-panel"><h3>الاستهلاك</h3>' + MN.scoreBar(pct, '% من الحصة مستهلك', 100) + '</div>';
    if (issues.length) {
      html += '<div class="mn-panel"><h3>الملاحظات</h3>';
      issues.forEach(function (i) { html += MN.row(MN.esc(i.msg), { high: 'عالي', med: 'متوسط', info: 'معلومة' }[i.sev], i.sev === 'high' ? 'bad' : i.sev === 'med' ? 'warn' : 'na'); });
      html += '</div>';
    }
    out.innerHTML = html;
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('ratelimit-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
})();
