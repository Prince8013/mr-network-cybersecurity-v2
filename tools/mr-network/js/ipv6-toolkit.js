/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  function run() {
    var v = $('addr').value.trim();
    if (!v) { out.innerHTML = MN.error('اكتب عنوان IPv6'); return; }
    try {
      var r = MNL2.ipv6Parse(v);
      last = { at: new Date().toISOString(), input: v, result: r };
      var cls = r.isPrivate ? 'warn' : 'ok';
      var html = '<div class="mn-panel"><h3><span>' + MN.esc(v) + '</span><span class="mn-chip ' + cls + '">' + MN.esc(r.type.split('(')[0]) + '</span></h3>';
      html += MN.kv([['الصيغة الكاملة', r.full], ['الصيغة المختصرة', r.compressed], ['النوع', r.type],
        ['البادئة', '/' + r.prefix], ['الشبكة', r.network], ['عدد عناوين الأجهزة', String(r.hosts)],
        ['DNS عكسي (ip6.arpa)', r.reverse], ['IPv4 المكافئ', r.mapped || '—']]) + '</div>';
      html += '<div class="mn-panel"><h3>المجموعات (Hextets)</h3>' + MN.table(['#', 'قيمة سداسية', 'ثنائي'], r.groups.map(function (g, i) {
        return { ltr: [1, 2], cells: [String(i + 1), g, parseInt(g, 16).toString(2).padStart(16, '0')] };
      })) + '</div>';
      var tips = [];
      if (/Link-Local/.test(r.type)) tips.push('عنوان link-local مش بيعبر الراوتر — للشبكة المحلية بس، وبيتولد تلقائيًا من MAC غالبًا.');
      if (/Unique Local/.test(r.type)) tips.push('fc00::/7 للشبكات الداخلية زي 10.0.0.0/8 في IPv4 — مش بيمر على الإنترنت.');
      if (/Global/.test(r.type)) tips.push('عنوان عام: أول 48 بت هي بادئة المشغّل، وآخر 64 بت بتتحدد من الجهاز. عرّفه في الجدار الناري لو مش محتاجه.');
      if (r.prefix !== 64 && /Global/.test(r.type)) tips.push('بادئة /' + r.prefix + ' مش /64 — أغلب الشبكات بتفترض /64 للـ SLAAC، وغيرها ممكن يسبب مشاكل.');
      if (r.mapped) tips.push('العنوان ده IPv4 مغلّف في IPv6 — بيتحول لـ ' + r.mapped + ' عند الخروج.');
      if (tips.length) html += '<div class="mn-panel"><h3>ملاحظات</h3><ul style="padding-inline-start:20px;font-size:.88rem;line-height:2">' +
        tips.map(function (t) { return '<li>' + MN.esc(t) + '</li>'; }).join('') + '</ul></div>';
      out.innerHTML = html;
    } catch (e) { out.innerHTML = MN.error(e.message); }
  }
  $('run').onclick = run;
  $('addr').addEventListener('keydown', function (e) { if (e.key === 'Enter') run(); });
  $('dl').onclick = function () { if (last) MN.download('ipv6-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
  if (!window.__MN_NO_AUTORUN) run();
})();
