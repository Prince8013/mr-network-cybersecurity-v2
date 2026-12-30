/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  'use strict';
  var $ = MN.$, out = $('out'), last = null;

  function normUrl(v) {
    v = String(v || '').trim();
    if (!v) return '';
    if (!/^[a-z][a-z0-9+.-]*:\/\//i.test(v)) v = 'https://' + v;
    v = v.replace(/^http:\/\//i, 'https://');
    return v;
  }

  function tsDate(ts) {
    if (!ts || ts.length < 8) return '—';
    return ts.slice(0, 4) + '-' + ts.slice(4, 6) + '-' + ts.slice(6, 8);
  }

  async function avail(url, ts) {
    var q = 'https://archive.org/wayback/available?url=' + encodeURIComponent(url) + (ts ? '&timestamp=' + ts : '');
    var ctl = new AbortController();
    var t = setTimeout(function () { ctl.abort(); }, 12000);
    try {
      var res = await fetch(q, { signal: ctl.signal, cache: 'no-store', headers: { accept: 'application/json' } });
      if (res.status === 429) throw new Error('429');
      if (!res.ok) throw new Error('HTTP ' + res.status);
      var d = await res.json();
      var c = d && d.archived_snapshots && d.archived_snapshots.closest;
      return c && c.available ? { ts: String(c.timestamp), status: String(c.status || ''), url: c.url } : null;
    } finally { clearTimeout(t); }
  }

  async function run() {
    var url = normUrl($('url').value);
    if (!url || !/^https?:\/\/[^\s.]+\.[^\s]+$/i.test(url)) { out.innerHTML = MN.error('اكتب لينك صحيح زي example.com/page'); return; }
    MN.busy($('run'), true, 'بيسأل أرشيف الإنترنت…');
    out.innerHTML = '';
    try {
      var first = await avail(url, '19960101');
      if (!first) {
        out.innerHTML = '<div class="mn-panel"><h3><span>النتيجة</span><span class="mn-chip bad">مش محفوظة</span></h3>' +
          '<p style="font-size:.93rem;line-height:1.95;margin:0">الصفحة دي <b>مش محفوظة</b> في أرشيف الإنترنت — مفيش أي نسخة للّينك ده. يا إما الصفحة جديدة، يا إما مفيش حد طلب أرشفتها، يا إما اللينك غلط.</p></div>';
        return;
      }
      var latest = await avail(url, '29991231');
      var firstYear = parseInt(first.ts.slice(0, 4), 10);
      var nowYear = new Date().getFullYear();
      var span = Math.max(1, nowYear - firstYear);
      var step = Math.max(1, Math.ceil(span / 8));
      var probes = [];
      for (var y = firstYear; y <= nowYear; y += step) probes.push(y);
      if (probes[probes.length - 1] !== nowYear) probes.push(nowYear);

      var timeline = [];
      for (var i = 0; i < probes.length; i++) {
        out.innerHTML = '<div class="mn-panel"><h3>بيفحص سنة ' + probes[i] + '<span class="mn-chip">' + (i + 1) + ' من ' + probes.length + '</span></h3>' +
          '<div class="mn-meter"><i style="width:' + Math.round((i + 1) / probes.length * 100) + '%"></i></div></div>';
        var got = await avail(url, probes[i] + '0601');
        timeline.push({ year: probes[i], hit: !!got, ts: got ? got.ts : null, status: got ? got.status : null });
      }

      var hitYears = timeline.filter(function (x) { return x.hit; });
      var missYears = timeline.filter(function (x) { return !x.hit; });
      last = { url: url, first: first, latest: latest, timeline: timeline, at: new Date().toISOString() };

      var html = '<div class="mn-panel"><h3><span>أرشيف ' + MN.esc(url) + '</span><span class="mn-chip ok">محفوظة</span></h3>';
      html += MN.kv([
        ['أول نسخة محفوظة', tsDate(first.ts) + '  ·  ' + first.ts],
        ['آخر نسخة محفوظة', latest ? tsDate(latest.ts) + '  ·  ' + latest.ts : '—'],
        ['عدد سنين التغطية', String(hitYears.length) + ' من ' + timeline.length + ' سنة اتفحصت'],
        ['حالة آخر نسخة', latest ? latest.status : first.status],
        ['لينك آخر نسخة (للنسخ)', latest ? latest.url : first.url]
      ]);
      html += '</div>';

      html += '<div class="mn-panel"><h3>تغطية الأرشيف سنة بسنة</h3><div class="mn-row">' +
        timeline.map(function (x) {
          return '<span class="mn-chip ' + (x.hit ? 'ok' : 'bad') + '" title="' + (x.ts ? tsDate(x.ts) : 'مفيش نسخة قريبة') + '">' +
            x.year + (x.hit ? ' ✓' : ' ✗') + '</span>';
        }).join('') + '</div>' +
        '<p class="mn-note">علامة ✓ معناها إن الأرشيف رجّع نسخة قريبة من نص السنة دي، و✗ معناها مفيش نسخة قريبة منها — مش معناه إن الصفحة مكانتش موجودة، بس إن مفيش حد أرشفها في الفترة دي.</p></div>';

      html += '<div class="mn-panel"><h3>إيه اللي بيتغيّر في الصفحة؟</h3><p style="font-size:.89rem;line-height:1.95;margin:0">' +
        'التواريخ فوق بتوريك إمتى الصفحة كانت موجودة في الأرشيف وإمتى اختفت منه — ده اللي بيجاوب على سؤال «الصفحة كانت موجودة إمتى». ' +
        'أما مقارنة نص النسختين حرف بحرف، فأرشيف الإنترنت مش بيسمح للصفحات تقرا نسخه مباشرة من المتصفح (حماية CORS)، ' +
        'فالأداة مش بتدّعي إنها بتعمل مقارنة محتوى. اللي بتقدمه بدقة: أول وآخر نسخة، وسنين التغطية، وحالة كل نسخة.</p></div>';

      if (missYears.length) {
        html += '<div class="warnbox">في ' + missYears.length + ' سنة من اللي اتفحصت مفيش نسخة قريبة (' + missYears.map(function (x) { return x.year; }).join('، ') +
          '). لو الصفحة كانت شغالة في الفترة دي، يبقى محتواها مش محفوظ — وأي تغيير حصل فيها في الفترة دي ضاع.</div>';
      }
      html += '<div class="btn-row" style="margin-top:14px"><button class="ghost" id="cpUrl">نسخ لينك آخر نسخة</button></div>';
      out.innerHTML = html;
      var b = $('cpUrl');
      if (b) b.addEventListener('click', function () { MN.copy(latest ? latest.url : first.url, b); });
    } catch (e) {
      out.innerHTML = MN.error(e && e.message === '429'
        ? 'أرشيف الإنترنت بيرفض الطلبات الكتير دلوقتي (429). استنى دقيقة وجرّب تاني.'
        : e && e.name === 'AbortError' ? 'الأرشيف اتأخر في الرد. جرّب تاني.'
          : ('تعذّر الوصول لأرشيف الإنترنت: ' + (e && e.message ? e.message : 'خطأ شبكة')));
    } finally { MN.busy($('run'), false); }
  }

  $('run').addEventListener('click', run);
  $('url').addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); run(); } });
  $('dl').addEventListener('click', function () {
    if (!last) { out.innerHTML = MN.error('افحص لينك الأول.'); return; }
    MN.download('mr-network-wayback-' + MN.stamp() + '.json', MN.json(last), 'application/json');
  });
})();
