/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  function ip2n(ip) { var p = ip.split('.'); if (p.length !== 4) return null; var n = 0; for (var i = 0; i < 4; i++) { var v = parseInt(p[i], 10); if (isNaN(v) || v < 0 || v > 255) return null; n = n * 256 + v; } return n; }
  function n2ip(n) { return [Math.floor(n / 16777216) % 256, Math.floor(n / 65536) % 256, Math.floor(n / 256) % 256, n % 256].join('.'); }
  function run() {
    var netIn = $('net').value.trim();
    var parts = netIn.split('/');
    var base = ip2n(parts[0]), prefix = parseInt(parts[1], 10);
    if (base === null || isNaN(prefix) || prefix < 0 || prefix > 32) { out.innerHTML = MN.error('اكتب شبكة صحيحة بالشكل 192.168.1.0/24'); return; }
    var size = Math.pow(2, 32 - prefix);
    if (base % size !== 0) { out.innerHTML = MN.error('العنوان ' + parts[0] + ' مش بداية شبكة لبادئة /' + prefix + ' — لازم يبقى مضاعف لـ ' + size); return; }
    var lines = $('needs').value.split('\n').map(function (l) { return l.trim(); }).filter(Boolean);
    var needs = [];
    for (var i = 0; i < lines.length; i++) {
      var m = lines[i].match(/^([^=]+)=\s*(\d+)\s*$/);
      if (!m) { out.innerHTML = MN.error('السطر «' + MN.esc(lines[i]) + '» مش بالشكل الصحيح (الاسم = عدد الأجهزة)'); return; }
      needs.push({ name: m[1].trim(), hosts: parseInt(m[2], 10) });
    }
    if (!needs.length) { out.innerHTML = MN.error('اكتب احتياج واحد على الأقل'); return; }
    needs.sort(function (a, b) { return b.hosts - a.hosts; });
    var cursor = base, rows = [], overflow = false, wasted = 0;
    needs.forEach(function (n) {
      var need = n.hosts + 2; // network + broadcast
      var bits = 0;
      while (Math.pow(2, bits) < need) bits++;
      var block = Math.pow(2, bits);
      var p = 32 - bits;
      if (p < prefix) p = prefix;
      var blockSize = Math.pow(2, 32 - p);
      if (cursor + blockSize > base + size) { overflow = true; rows.push({ __cls: 'bad', ltr: [1, 2, 3, 4], cells: [n.name, '—', '—', '—', '—', 'مش لاقي مساحة'] }); return; }
      var netAddr = cursor, bcast = cursor + blockSize - 1;
      rows.push({ __cls: '', ltr: [1, 2, 3, 4], cells: [n.name, n2ip(netAddr) + '/' + p, n2ip(netAddr + 1), n2ip(bcast - 1), n2ip(bcast), String(blockSize - 2)] });
      wasted += (blockSize - 2) - n.hosts;
      cursor += blockSize;
    });
    var used = cursor - base, free = size - used;
    last = { at: new Date().toISOString(), network: netIn, needs: needs, rows: rows, freeAddresses: free };
    var html = '<div class="mn-panel"><h3><span>تقسيم ' + MN.esc(netIn) + '</span><span class="mn-chip ' + (overflow ? 'bad' : 'ok') + '">' + (overflow ? 'مش كفاية' : 'تمام') + '</span></h3>';
    html += MN.kv([['عدد الشبكات الفرعية', String(needs.length)], ['عنوان الشبكة الأساسية', n2ip(base) + '/' + prefix],
      ['حجم الشبكة', size.toLocaleString('en-US') + ' عنوان'], ['المستخدم', used.toLocaleString('en-US')],
      ['الفاضي', free.toLocaleString('en-US') + ' عنوان'], ['أجهزة زيادة عن الطلب', wasted.toLocaleString('en-US')]]) + '</div>';
    html += '<div class="mn-panel"><h3>التقسيم (من الأكبر للأصغر)</h3>' + MN.table(['الاسم', 'الشبكة', 'أول عنوان', 'آخر عنوان', 'البث', 'أجهزة متاحة'], rows) + '</div>';
    if (overflow) html += '<div class="warnbox">الاحتياجات أكبر من الشبكة الأساسية. كبّر البادئة (شبكة أوسع) أو قلّل عدد الأجهزة.</div>';
    else if (free > 0) html += '<div class="notebox">فاضل ' + free + ' عنوان في الشبكة — تقدر تستخدمهم لشبكة فرعية إضافية أو تحفظهم للتوسع.</div>';
    out.innerHTML = html;
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('vlsm-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
  if (!window.__MN_NO_AUTORUN) run();
})();
