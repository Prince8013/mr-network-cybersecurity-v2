/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  function parseDate(s) {
    if (!s) return null;
    var m = String(s).match(/(\d{1,2})\s+([A-Za-z]{3})\s+(\d{4})\s+(\d{1,2}):(\d{2})(?::(\d{2}))?\s*([+-]\d{4})/);
    if (!m) return null;
    var mon = { Jan: 0, Feb: 1, Mar: 2, Apr: 3, May: 4, Jun: 5, Jul: 6, Aug: 7, Sep: 8, Oct: 9, Nov: 10, Dec: 11 }[m[2]];
    if (mon === undefined) return null;
    var off = m[7], sign = off[0] === '-' ? -1 : 1;
    var offMin = sign * (parseInt(off.slice(1, 3), 10) * 60 + parseInt(off.slice(3, 5), 10));
    var t = Date.UTC(+m[3], mon, +m[1], +m[4], +m[5], +(m[6] || 0)) - offMin * 60000;
    return t;
  }
  function run() {
    var raw = $('raw').value;
    if (!raw.trim()) { out.innerHTML = MN.error('الصق رأس الرسالة الأول'); return; }
    var H = MNL.parseHeaders(raw);
    if (!H.list.length) { out.innerHTML = MN.error('مفيش هيدرات واضحة — تأكد إنك نسخت الهيدرات كاملة'); return; }
    var hops = [];
    H.all('received').forEach(function (r, i) {
      var from = (r.match(/from\s+([^\s;()]+)/i) || [])[1] || '';
      var by = (r.match(/by\s+([^\s;()]+)/i) || [])[1] || '';
      var ip = (r.match(/\[((?:\d{1,3}\.){3}\d{1,3}|[0-9a-f:]{6,})\]/i) || [])[1] || '';
      var dt = parseDate(r);
      hops.push({ n: i + 1, from: from, by: by, ip: ip, t: dt, raw: r });
    });
    var timed = hops.filter(function (h) { return h.t; }).sort(function (a, b) { return a.t - b.t; });
    var rows = timed.map(function (h, i) {
      var prev = i ? timed[i - 1].t : null;
      var delay = prev ? Math.round((h.t - prev) / 1000) : null;
      return { __cls: delay !== null && delay > 300 ? 'warn' : '', ltr: [2],
        cells: [String(i + 1), new Date(h.t).toISOString().replace('T', ' ').slice(0, 19),
          h.from || '—', h.by || '—', delay === null ? '—' : delay + ' ث', h.ip || '—'] };
    });
    var issues = [];
    if (hops.length && timed.length < hops.length) issues.push({ sev: 'med', msg: 'فيه قفزات من غير تاريخ مقروء (' + (hops.length - timed.length) + ') — مش قادر أحسب تأخيرها' });
    var total = timed.length ? Math.round((timed[timed.length - 1].t - timed[0].t) / 1000) : null;
    if (total !== null && total > 3600) issues.push({ sev: 'low', msg: 'إجمالي زمن العبور ' + Math.round(total / 60) + ' دقيقة — تسليم بطيء أو إعادة محاولة' });
    var slow = rows.filter(function (r) { return /ث/.test(r.cells[4]) && parseInt(r.cells[4], 10) > 300; });
    if (slow.length) issues.push({ sev: 'med', msg: slow.length + ' قفزة اتأخرت أكتر من 5 دقايق — سيرفر وسيط بطيء أو قايمة انتظار' });
    var from = H.get('from'), mid = H.get('message-id');
    var domOf = function (s) { var m = String(s || '').match(/@([a-z0-9.-]+\.[a-z]{2,})/i); return m ? m[1].toLowerCase() : ''; };
    var midDom = domOf(mid);
    if (midDom && domOf(from) && midDom !== domOf(from)) issues.push({ sev: 'med', msg: 'دومين Message-ID (' + midDom + ') مختلف عن دومين المرسل (' + domOf(from) + ')' });
    var oip = H.get('x-originating-ip');
    var spam = H.get('x-spam-status') || H.get('x-spam-flag');
    if (/^yes/i.test(spam || '')) issues.push({ sev: 'high', msg: 'السيرفر الوسيط علّم الرسالة كسبام: ' + spam });
    var mailer = H.get('x-mailer') || H.get('user-agent');
    if (mailer && /php|python|smtplib|mass|bulk/i.test(mailer)) issues.push({ sev: 'low', msg: 'الرسالة مبعوتة بسكربت (' + mailer + ') مش عميل بريد عادي' });
    var inReply = H.get('in-reply-to'), refs = H.get('references');
    if (inReply && !refs) issues.push({ sev: 'info', msg: 'فيه In-Reply-To من غير References — رد غير مكتمل الخيوط' });
    last = { at: new Date().toISOString(), hops: timed, totalSeconds: total, from: from, subject: H.get('subject'), issues: issues };
    var html = '<div class="mn-panel"><h3><span>مسار التسليم</span><span class="mn-chip ' + (hops.length ? 'ok' : 'warn') + '">' + hops.length + ' قفزة</span></h3>';
    html += MN.kv([['من', from || '—'], ['إلى', H.get('to') || '—'], ['الموضوع', H.get('subject') || '—'],
      ['التاريخ', H.get('date') || '—'], ['Message-ID', mid || '—'], ['زمن العبور الكلي', total === null ? '—' : (total >= 60 ? Math.round(total / 60) + ' دقيقة' : total + ' ثانية')],
      ['X-Originating-IP', oip || '—'], ['X-Mailer', mailer || '—'], ['X-Spam-Status', spam || '—']]) + '</div>';
    if (rows.length) {
      html += '<div class="mn-panel"><h3>القفزات بالترتيب الزمني</h3>' + MN.table(['#', 'الوقت (UTC)', 'من', 'بواسطة', 'تأخير', 'IP'], rows) +
        '<p class="mn-note">التأخير محسوب بين كل قفزة واللي قبلها. القفزة اللي بتاخد أكتر من 5 دقايق ملوّنة — ممكن تكون قايمة انتظار أو إعادة محاولة.</p></div>';
    }
    if (issues.length) {
      html += '<div class="mn-panel"><h3>الملاحظات</h3>';
      issues.forEach(function (i) { html += MN.row(MN.esc(i.msg), { crit: 'خطير', high: 'عالي', med: 'متوسط', low: 'منخفض', info: 'معلومة' }[i.sev], i.sev === 'high' || i.sev === 'crit' ? 'bad' : i.sev === 'med' ? 'warn' : 'na'); });
      html += '</div>';
    } else html += '<div class="notebox">المسار سليم: كل القفزات متسلسلة زمنيًا ومفيش تأخير غير طبيعي.</div>';
    out.innerHTML = html;
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('email-path-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
})();
