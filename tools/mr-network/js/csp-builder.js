/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  function val(id, dflt) { var v = $(id).value.trim(); return v || dflt; }
  function run() {
    var scripts = val('scripts', "'self'"), styles = val('styles', "'self'"), images = val('images', "'self'"), frames = val('frames', "'none'");
    var parts = [
      "default-src 'none'",
      'script-src ' + scripts,
      'style-src ' + styles,
      'img-src ' + images,
      "font-src 'self'",
      "connect-src 'self'",
      "frame-src " + frames,
      "frame-ancestors 'none'",
      "base-uri 'none'",
      "form-action 'self'",
      "object-src 'none'",
      'upgrade-insecure-requests'
    ];
    var policy = parts.join('; ');
    var a = MNL.cspParse(policy);
    last = { at: new Date().toISOString(), policy: policy, score: a.score, issues: a.issues };
    var html = '<div class="mn-panel"><h3><span>الهيدر الجاهز</span><span class="mn-chip ' + (a.score >= 80 ? 'ok' : a.score >= 50 ? 'warn' : 'bad') + '">' + a.score + '/100</span></h3>';
    html += '<pre class="mn-pre">Content-Security-Policy: ' + MN.esc(policy) + '</pre>';
    html += '<p class="mn-note">حطه في إعدادات السيرفر كـ header، مش meta، عشان يشتغل مع frame-ancestors وreport-to. ابدأ بـ Content-Security-Policy-Report-Only لو خايف يكسر حاجة.</p></div>';
    html += '<div class="mn-panel"><h3>التقييم</h3>' + MN.scoreBar(a.score, 'قوة السياسة', 100);
    if (a.issues.length) a.issues.forEach(function (i) { html += MN.row(MN.esc(i.msg), { crit: 'خطير', high: 'عالي', med: 'متوسط', low: 'منخفض', info: 'معلومة' }[i.sev], i.sev === 'crit' || i.sev === 'high' ? 'bad' : i.sev === 'med' ? 'warn' : 'na'); });
    else html += '<div class="notebox">السياسة من غير ملاحظات — قوية.</div>';
    html += '</div>';
    if (/unsafe-inline/.test(scripts)) html += '<div class="warnbox">script-src فيها unsafe-inline — أي XSS هيشتغل. الحل: nonce أو hash لكل سكربت داخلي، وشيل الـ inline handlers (onclick="") من الصفحة.</div>';
    if (/https:/.test(scripts) || /\*/.test(scripts)) html += '<div class="warnbox">script-src مفتوحة (https: أو *) — أي مصدر يقدر يحمّل سكربت. حدّد الدومينات بالاسم.</div>';
    out.innerHTML = html;
  }
  $('run').onclick = run;
  $('cp').onclick = function (e) { if (last) MN.copy('Content-Security-Policy: ' + last.policy, e.target); };
  $('dl').onclick = function () { if (last) MN.download('csp-policy-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
  if (!window.__MN_NO_AUTORUN) run();
})();
