/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  var SEV = { crit: 'خطير', high: 'عالي', med: 'متوسط', low: 'منخفض', info: 'معلومة', ok: 'سليم' };
  var CLAIMS = { iss: 'المُصدر', sub: 'الموضوع', aud: 'الجمهور', exp: 'انتهاء', nbf: 'يبدأ', iat: 'إصدار', jti: 'المعرّف', scope: 'الصلاحيات', role: 'الدور', email: 'البريد' };
  function ts(v) { return typeof v === 'number' ? new Date(v * 1000).toISOString().replace('T', ' ').slice(0, 19) : String(v); }
  async function run() {
    var tok = $('tok').value.trim();
    if (!tok) { out.innerHTML = MN.error('الصق التوكن الأول'); return; }
    MN.busy($('run'), true, 'بيفك…');
    try {
      var j = MNL2.jwtDecode(tok);
      var f = MNL2.jwtFindings(j);
      var rows = Object.keys(j.payload).map(function (k) {
        return { ltr: [1], cells: [k, CLAIMS[k] || '', MN.esc(ts(j.payload[k])), typeof j.payload[k] === 'object' ? 'كائن/مصفوفة' : 'قيمة'] };
      });
      var html = '<div class="mn-panel"><h3><span>الهيدر</span><span class="mn-chip ' + (/^none$/i.test(j.header.alg || '') ? 'bad' : 'ok') + '">' + MN.esc(j.header.alg || '—') + '</span></h3>' +
        '<pre class="mn-pre">' + MN.esc(MN.json(j.header)) + '</pre></div>';
      html += '<div class="mn-panel"><h3>الادعاءات (Claims)</h3>' + MN.table(['الادعاء', 'المعنى', 'القيمة', 'النوع'], rows) + '</div>';
      if (j.payload.exp) {
        var now = Math.floor(Date.now() / 1000);
        html += '<div class="mn-panel"><h3>الصلاحية</h3>' + MN.kv([
          ['انتهاء', ts(j.payload.exp)], ['الآن', ts(now)],
          ['الحالة', j.payload.exp < now ? 'منتهي من ' + MNL2.humanDur(now - j.payload.exp) : 'صالح لسه ' + MNL2.humanDur(j.payload.exp - now)]]) + '</div>';
      }
      var sec = $('secret').value;
      if (sec) {
        var alg = j.header.alg || 'HS256';
        if (/^HS/i.test(alg)) {
          var v = await MNL2.jwtVerifyHMAC(tok, sec, alg);
          html += '<div class="mn-panel"><h3>التحقق من التوقيع</h3>' +
            MN.row(v.ok ? 'التوقيع سليم بالمفتاح ده — التوكن مش متعدّل' : 'التوقيع مش مطابق — يا المفتاح غلط يا التوكن اتعدّل', v.ok ? 'مطابق' : 'غير مطابق', v.ok ? 'ok' : 'bad') +
            MN.kv([['الخوارزمية', v.alg + ' / ' + v.hash], ['التوقيع المحسوب', v.expected], ['التوقيع في التوكن', v.given]]) + '</div>';
        } else {
          html += '<div class="mn-panel"><h3>التحقق من التوقيع</h3><p class="mn-note">الخوارزمية ' + MN.esc(alg) + ' مش HMAC — التحقق منها محتاج المفتاح العام من مزوّد الهوية، والأداة دي بتشتغل في المتصفح ومش بتحتفظ بمفاتيح.</p></div>';
        }
      }
      if (f.length) {
        html += '<div class="mn-panel"><h3>الملاحظات</h3>';
        f.forEach(function (x) { html += MN.row(MN.esc(x.msg), SEV[x.sev] || x.sev, x.sev === 'ok' || x.sev === 'info' ? 'na' : x.sev === 'med' || x.sev === 'low' ? 'warn' : 'bad'); });
        html += '</div>';
      }
      last = { at: new Date().toISOString(), header: j.header, payload: j.payload, findings: f, verified: !!sec };
      out.innerHTML = html;
    } catch (e) { out.innerHTML = MN.error(e.message); }
    MN.busy($('run'), false);
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('jwt-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
})();
