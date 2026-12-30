/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  var RESOLVERS = [
    { name: 'Cloudflare', url: 'https://cloudflare-dns.com/dns-query', hdr: true },
    { name: 'Google', url: 'https://dns.google/resolve', hdr: false }
  ];
  async function ask(r, name, type) {
    var url = r.url + '?name=' + encodeURIComponent(name) + '&type=' + type;
    var t0 = performance.now();
    var res = await fetch(url, { headers: r.hdr ? { accept: 'application/dns-json' } : {}, cache: 'no-store' });
    var d = await res.json();
    return { resolver: r.name, status: d.Status, ms: Math.round(performance.now() - t0),
      answers: (d.Answer || []).map(function (a) { return { type: a.type, data: String(a.data), ttl: a.TTL }; }) };
  }
  async function run() {
    var dom = MN.normName($('domain').value), type = $('rtype').value;
    if (!dom || !MN.validDomain(dom)) { out.innerHTML = MN.error('اكتب نطاق صحيح'); return; }
    MN.busy($('run'), true, 'بيسأل المُحلِّلات…');
    try {
      var results = [];
      for (var i = 0; i < RESOLVERS.length; i++) {
        try { results.push(await ask(RESOLVERS[i], dom, type)); }
        catch (e) { results.push({ resolver: RESOLVERS[i].name, status: 'error', ms: 0, answers: [], error: e.message }); }
      }
      var sets = results.map(function (r) { return r.answers.map(function (a) { return a.data; }).sort().join('|'); });
      var same = sets.every(function (s) { return s === sets[0]; });
      var ttls = results.map(function (r) { return r.answers.length ? Math.min.apply(null, r.answers.map(function (a) { return a.ttl; })) : null; });
      last = { at: new Date().toISOString(), domain: dom, type: type, results: results, consistent: same };
      var html = '<div class="mn-panel"><h3><span>انتشار ' + type + ' على ' + MN.esc(dom) + '</span><span class="mn-chip ' + (same ? 'ok' : 'warn') + '">' + (same ? 'متسق' : 'فيه فرق') + '</span></h3>';
      html += MN.table(['المُحلِّل', 'الحالة', 'عدد الردود', 'أقل TTL', 'زمن الرد'], results.map(function (r, i) {
        return { ltr: [3], cells: [r.resolver, String(r.status), String(r.answers.length), ttls[i] === null ? '—' : ttls[i] + ' ث', r.ms + ' مللي'] };
      })) + '</div>';
      results.forEach(function (r) {
        html += '<div class="mn-panel"><h3>' + MN.esc(r.resolver) + '</h3>';
        if (!r.answers.length) html += '<p class="mn-note">مفيش ردود من النوع ' + type + ' (كود ' + r.status + ')</p>';
        else html += '<pre class="mn-pre">' + MN.esc(r.answers.map(function (a) { return a.data + '  (TTL ' + a.ttl + ')'; }).join('\n')) + '</pre>';
        html += '</div>';
      });
      if (!same) html += '<div class="warnbox">الردود مختلفة بين المُحلِّلات. لو لسه مغير السجل، استنى حسب الـ TTL القديم. لو الفرق مستمر بعد 24 ساعة، راجع السجل على السيرفرات الأربعة (NS) نفسهم.</div>';
      else html += '<div class="notebox">المُحلِّلات التانية متسقة — السجل منتشر على الأقل عند المستخدمين اللي بيستخدموا الخدمتين دول.</div>';
      out.innerHTML = html;
    } catch (e) { out.innerHTML = MN.error(e.message); }
    MN.busy($('run'), false);
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('dns-compare-' + last.domain + '-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
  if (!window.__MN_NO_AUTORUN) run();
})();
