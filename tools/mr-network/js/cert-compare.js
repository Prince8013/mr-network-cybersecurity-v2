/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  function fp(fp) { return fp ? fp.match(/.{1,2}/g).join(':').toUpperCase() : '—'; }
  async function load(id) {
    var pems = MNL2.parsePEM($(id).value);
    if (!pems.length) throw new Error('مفيش شهادة في الخانة: ' + (id === 'pemA' ? 'الأولى' : 'التانية'));
    var c = MNL2.parseCert(pems[0].der);
    c.fp = await MNL2.fingerprints(pems[0].der);
    return c;
  }
  async function run() {
    MN.busy($('run'), true, 'بيقارن…');
    try {
      var A = await load('pemA'), B = await load('pemB');
      var same = A.fp['SHA-256'] === B.fp['SHA-256'];
      var sameKey = A.keyBits === B.keyBits && A.serial !== B.serial && A.cn === B.cn && A.sigAlg === B.sigAlg && A.der.length === B.der.length;
      var aNames = A.sans.map(function (s) { return s.value; }), bNames = B.sans.map(function (s) { return s.value; });
      var added = bNames.filter(function (n) { return aNames.indexOf(n) < 0; });
      var removed = aNames.filter(function (n) { return bNames.indexOf(n) < 0; });
      var verdict = same ? 'نفس الشهادة بالظبط — مفيش أي تغيير' :
        (A.cn === B.cn && A.issuerCN === B.issuerCN ? 'شهادة متجددة لنفس الاسم' : 'شهادتان مختلفتان (اسم أو جهة إصدار مختلفين)');
      last = { at: new Date().toISOString(), verdict: verdict, same: same, added: added, removed: removed,
        a: { cn: A.cn, fp: A.fp['SHA-256'], notAfter: A.notAfter.iso }, b: { cn: B.cn, fp: B.fp['SHA-256'], notAfter: B.notAfter.iso } };
      var html = '<div class="mn-panel"><h3><span>النتيجة</span><span class="mn-chip ' + (same ? 'warn' : 'ok') + '">' + MN.esc(verdict) + '</span></h3>';
      html += MN.kv([['بصمة A (SHA-256)', fp(A.fp['SHA-256'])], ['بصمة B (SHA-256)', fp(B.fp['SHA-256'])],
        ['متطابقتين؟', same ? 'نعم — نفس الشهادة' : 'لأ'],
        ['اسم A / B', A.cn + ' / ' + B.cn], ['جهة الإصدار A / B', A.issuerCN + ' / ' + B.issuerCN],
        ['ينتهي A / B', A.notAfter.date.toISOString().slice(0, 10) + ' / ' + B.notAfter.date.toISOString().slice(0, 10)],
        ['مفتاح A / B', A.keyType + ' ' + (A.keyBits || '') + ' / ' + B.keyType + ' ' + (B.keyBits || '')],
        ['توقيع A / B', A.sigAlg + ' / ' + B.sigAlg]]);
      html += '</div>';
      html += '<div class="mn-panel"><h3>الأسماء (SAN)</h3>' + MN.kv([
        ['موجود في الاتنين', String(bNames.filter(function (n) { return aNames.indexOf(n) >= 0; }).length)],
        ['اتضاف في B', added.join(', ') || 'مفيش'], ['اتشال من A', removed.join(', ') || 'مفيش']]) + '</div>';
      if (added.length || removed.length) {
        html += '<div class="warnbox">أي اسم اتشال من الشهادة الجديدة هيدّي تحذير شهادة عند الزوار اللي بيفتحوه. وأي اسم اتضاف لازم يكون اتظبط في DNS أو هيدّي تحذير برضه.</div>';
      }
      out.innerHTML = html;
    } catch (e) { out.innerHTML = MN.error(e.message); }
    MN.busy($('run'), false);
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('cert-compare-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
})();
