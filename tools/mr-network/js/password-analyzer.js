/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  var SEV = { crit: 'خطير', high: 'عالي', med: 'متوسط', low: 'منخفض', info: 'معلومة' };
  function run() {
    var pw = $('pw').value;
    if (!pw) { out.innerHTML = MN.error('اكتب كلمة المرور'); return; }
    var a = MNL2.pwAnalyze(pw);
    last = { at: new Date().toISOString(), length: a.length, entropy: a.entropy, score: a.score, strength: a.strength, issues: a.issues, crack: a.crack };
    var cls = a.score >= 60 ? 'ok' : a.score >= 40 ? 'warn' : 'bad';
    var html = '<div class="mn-panel"><h3><span>التقييم</span><span class="mn-chip ' + cls + '">' + MN.esc(a.strength) + '</span></h3>';
    html += MN.scoreBar(a.score, 'من 100', 100);
    html += MN.kv([['الطول', a.length + ' حرف'], ['مساحة الحروف', a.pools + ' رمز ممكن'],
      ['الإنتروبيا', a.entropy + ' بت'], ['حروف صغيرة/كبيرة/أرقام/رموز',
        [a.classes.lower ? '✓' : '✗', a.classes.upper ? '✓' : '✗', a.classes.digit ? '✓' : '✗', a.classes.symbol ? '✓' : '✗'].join(' ')],
      ['فيه عربي؟', a.hasArabic ? 'نعم' : 'لأ']]) + '</div>';
    html += '<div class="mn-panel"><h3>زمن الكسر المتوقع</h3>' + MN.table(['قوة المهاجم', 'الزمن'], a.crack.map(function (c) {
      return { __cls: c.sec < 3600 ? 'bad' : c.sec < 2592000 ? 'warn' : 'ok', cells: [c.label, c.time] };
    })) + '<p class="mn-note">الحساب على أساس هجوم تخمين كامل لمساحة كلمة السر (نصف الاحتمالات في المتوسط). لو الكلمة موجودة في قوايم مسربة، الزمن بيبقى ثواني مهما كانت معقدة.</p></div>';
    if (a.issues.length) {
      html += '<div class="mn-panel"><h3>الملاحظات</h3>';
      a.issues.forEach(function (i) { html += MN.row(MN.esc(i.msg), SEV[i.sev] || i.sev, i.sev === 'crit' || i.sev === 'high' ? 'bad' : i.sev === 'med' ? 'warn' : 'na'); });
      html += '</div>';
    } else html += '<div class="notebox">مفيش أنماط شائعة في الكلمة دي.</div>';
    var tips = [];
    if (a.length < 16) tips.push('الطول أهم من التعقيد: 16 حرف أو أكثر');
    if (!a.hasArabic && a.entropy < 60) tips.push('جرّب عبارة طويلة (4 كلمات مش مترابطة) بدل كلمة قصيرة معقدة');
    if (a.issues.some(function (i) { return /سنة/.test(i.msg); })) tips.push('بلاش سنين الميلاد — أول حاجة بيجرّبها أي كراك');
    tips.push('استخدم كلمة مختلفة لكل موقع + مدير كلمات مرور + مصادقة ثنائية');
    html += '<div class="mn-panel"><h3>توصيات</h3><ul style="padding-inline-start:20px;font-size:.88rem;line-height:2">' +
      tips.map(function (t) { return '<li>' + MN.esc(t) + '</li>'; }).join('') + '</ul></div>';
    out.innerHTML = html;
  }
  $('run').onclick = run;
  $('pw').addEventListener('input', run);
  $('dl').onclick = function () {
    if (!last) return;
    var lines = ['تقرير تحليل كلمة مرور — Mr Network Cybersecurity', 'التاريخ: ' + new Date().toISOString(),
      'الطول: ' + last.length, 'الإنتروبيا: ' + last.entropy + ' بت', 'الدرجة: ' + last.score + '/100 (' + last.strength + ')', '', 'الملاحظات:'];
    last.issues.forEach(function (i) { lines.push('- [' + i.sev + '] ' + i.msg); });
    lines.push('', 'زمن الكسر:');
    last.crack.forEach(function (c) { lines.push('- ' + c.label + ': ' + c.time); });
    MN.download('password-report-' + MN.stamp() + '.txt', lines.join('\n'), 'text/plain;charset=utf-8');
  };
  if (!window.__MN_NO_AUTORUN) run();
})();
