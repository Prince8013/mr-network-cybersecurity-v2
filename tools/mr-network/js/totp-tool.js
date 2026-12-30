/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null, timer = null;
  async function run() {
    var secret = $('secret').value.trim();
    if (!secret) { out.innerHTML = MN.error('اكتب المفتاح السري (Base32)'); return; }
    try {
      var opts = { digits: parseInt($('digits').value, 10), period: parseInt($('period').value, 10), algo: $('algo').value };
      var t = await MNL2.totp(secret, opts);
      var next = [];
      for (var i = 1; i <= 3; i++) {
        var n = await MNL2.totp(secret, { digits: opts.digits, period: opts.period, algo: opts.algo, at: Date.now() + i * opts.period * 1000 });
        next.push({ in: i * opts.period, code: n.code });
      }
      last = { at: new Date().toISOString(), digits: opts.digits, period: opts.period, algo: opts.algo, code: t.code, counter: t.counter, next: next };
      var pct = Math.round((opts.period - t.remain) / opts.period * 100);
      var html = '<div class="mn-panel"><h3><span>الكود الحالي</span><span class="mn-chip ' + (t.remain > 5 ? 'ok' : 'warn') + '">باقي ' + t.remain + ' ث</span></h3>';
      html += '<div style="text-align:center;padding:10px 0"><div style="font-family:Orbitron,monospace;font-size:2.6rem;letter-spacing:.22em;color:var(--cyan);direction:ltr">' + t.code.slice(0, Math.ceil(t.code.length / 2)) + ' ' + t.code.slice(Math.ceil(t.code.length / 2)) + '</div>' +
        '<div class="mn-meter" style="margin:14px auto 0;max-width:320px"><i style="width:' + pct + '%"></i></div></div>';
      html += MN.kv([['الخوارزمية', opts.algo], ['الأرقام', String(opts.digits)], ['المدة', opts.period + ' ثانية'],
        ['العداد (Counter)', String(t.counter)], ['الوقت الحالي', new Date().toISOString().replace('T', ' ').slice(0, 19)]]) + '</div>';
      html += '<div class="mn-panel"><h3>الأكواد الجاية</h3>' + MN.table(['بعد', 'الكود'], next.map(function (n) {
        return { ltr: [1], cells: [n.in + ' ثانية', n.code] };
      })) + '</div>';
      html += '<div class="mn-panel"><h3>كود HMAC لعدّاد معيّن (HOTP)</h3>' + MN.kv([['العداد الحالي', String(t.counter)], ['نفس الكود', t.code]]) + '</div>';
      out.innerHTML = html;
    } catch (e) { out.innerHTML = MN.error(e.message); }
  }
  $('run').onclick = function () { run(); };
  ['digits', 'period', 'algo', 'secret'].forEach(function (id) { $(id).addEventListener('change', function () { run(); }); });
  $('dl').onclick = function () { if (last) MN.download('totp-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
  if (!window.__MN_NO_AUTORUN) {
    run();
    timer = setInterval(function () {
      if (document.hidden) return;
      var s = $('secret').value.trim();
      if (!s) return;
      MNL2.totp(s, { digits: parseInt($('digits').value, 10), period: parseInt($('period').value, 10), algo: $('algo').value }).then(function (t) {
        var chip = out.querySelector('.mn-chip');
        if (chip) chip.textContent = 'باقي ' + t.remain + ' ث';
        if (t.remain === parseInt($('period').value, 10)) run();
      }).catch(function () {});
    }, 1000);
  }
})();
