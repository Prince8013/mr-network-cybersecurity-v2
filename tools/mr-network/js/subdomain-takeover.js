/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  var NAMES = ['www', 'mail', 'webmail', 'smtp', 'imap', 'autodiscover', 'dev', 'staging', 'stage', 'test', 'beta', 'demo', 'old', 'new', 'backup',
    'blog', 'shop', 'store', 'cdn', 'static', 'assets', 'img', 'media', 'files', 'api', 'app', 'admin', 'portal', 'dashboard', 'docs', 'support',
    'help', 'status', 'git', 'ci', 'jenkins', 'vpn', 'remote', 'login', 'auth', 'sso', 'id', 'monitor', 'analytics', 'pay', 'payment', 'checkout', 'secure'];
  var SERVICES = [
    ['s3.amazonaws.com', 'Amazon S3'], ['s3-website', 'Amazon S3'], ['cloudfront.net', 'CloudFront'], ['elasticbeanstalk.com', 'Elastic Beanstalk'],
    ['herokuapp.com', 'Heroku'], ['herokudns.com', 'Heroku'], ['github.io', 'GitHub Pages'], ['gitlab.io', 'GitLab Pages'],
    ['azurewebsites.net', 'Azure App Service'], ['cloudapp.azure.com', 'Azure VM'], ['trafficmanager.net', 'Azure Traffic Manager'],
    ['netlify.app', 'Netlify'], ['netlify.com', 'Netlify'], ['vercel.app', 'Vercel'], ['vercel-dns.com', 'Vercel'], ['now.sh', 'Vercel'],
    ['surge.sh', 'Surge'], ['bitbucket.io', 'Bitbucket'], ['pantheonsite.io', 'Pantheon'], ['wpengine.com', 'WP Engine'],
    ['onrender.com', 'Render'], ['fly.dev', 'Fly.io'], ['webflow.io', 'Webflow'], ['myshopify.com', 'Shopify'], ['shopifypreview.com', 'Shopify'],
    ['ghost.io', 'Ghost'], ['readme.io', 'ReadMe'], ['statuspage.io', 'Statuspage'], ['unbounce.com', 'Unbounce'],
    ['zendesk.com', 'Zendesk'], ['helpscoutdocs.com', 'Help Scout'], ['freshdesk.com', 'Freshdesk'], ['desk.com', 'Desk'],
    ['uservoice.com', 'UserVoice'], ['kayako.com', 'Kayako'], ['jetbrains.space', 'JetBrains Space'], ['gitbook.io', 'GitBook'],
    ['tumblr.com', 'Tumblr'], ['squarespace.com', 'Squarespace'], ['bigcartel.com', 'Big Cartel'], ['sendgrid.net', 'SendGrid'],
    ['mailgun.org', 'Mailgun'], ['fastly.net', 'Fastly'], ['cloudflare.net', 'Cloudflare'], ['wordpress.com', 'WordPress.com'],
    ['teamwork.com', 'Teamwork'], ['agilecrm.com', 'Agile CRM'], ['cargocollective.com', 'Cargo'], ['smugmug.com', 'SmugMug']
  ];
  function svcOf(target) {
    var t = String(target || '').toLowerCase();
    for (var i = 0; i < SERVICES.length; i++) if (t.indexOf(SERVICES[i][0]) >= 0) return SERVICES[i][1] + ' (' + SERVICES[i][0] + ')';
    return '';
  }
  async function probe(host) {
    var row = { host: host, status: '', cname: '', svc: '', targetAlive: null, verdict: 'مش موجود' };
    var c;
    try { c = await MN.dohRecords(host, 'CNAME'); } catch (e) { row.status = 'خطأ DNS'; return row; }
    var cn = (c.records || []).filter(function (x) { return x.type === 5; }).map(function (x) { return String(x.data).replace(/\.$/, ''); })[0] || '';
    var a = await MN.dohRecords(host, 'A');
    var hasA = (a.records || []).some(function (x) { return x.type === 1; });
    if (!cn && !hasA) { row.status = (a.status === 3 ? 'NXDOMAIN' : 'مفيش سجلات'); return row; }
    row.status = hasA ? 'فيه A' : (cn ? 'CNAME بس' : 'موجود');
    row.cname = cn;
    row.svc = svcOf(cn);
    if (cn) {
      try {
        var t = await MN.dohRecords(cn, 'A');
        row.targetAlive = (t.records || []).some(function (x) { return x.type === 1; }) || t.status === 0;
        if (t.status === 3) row.targetAlive = false;
      } catch (e) { row.targetAlive = null; }
    }
    if (row.svc && row.targetAlive === false) { row.verdict = 'خطر استيلاء'; row.risk = 'crit'; }
    else if (row.svc) { row.verdict = 'على خدمة استضافة — راجعها'; row.risk = 'med'; }
    else if (cn) { row.verdict = 'CNAME لهدف خارجي'; row.risk = 'low'; }
    else { row.verdict = 'نشط'; row.risk = ''; }
    return row;
  }
  async function run() {
    var dom = MN.normName($('domain').value);
    if (!dom || !MN.validDomain(dom)) { out.innerHTML = MN.error('اكتب نطاق صحيح'); return; }
    MN.busy($('run'), true, 'بيفحص 48 اسم…');
    var rows = [];
    try {
      for (var i = 0; i < NAMES.length; i += 4) {
        var got = await Promise.all(NAMES.slice(i, i + 4).map(function (n) { return probe(n + '.' + dom); }));
        rows = rows.concat(got);
        out.innerHTML = '<div class="mn-panel"><h3>بيشتغل… <span class="mn-chip">' + rows.length + ' من ' + NAMES.length + '</span></h3>' +
          '<div class="mn-meter"><i style="width:' + Math.round(rows.length / NAMES.length * 100) + '%"></i></div></div>';
      }
      var exist = rows.filter(function (r) { return r.status !== 'NXDOMAIN' && r.status !== 'خطأ DNS' && r.status !== 'مفيش سجلات'; });
      var risky = rows.filter(function (r) { return r.risk === 'crit' || r.risk === 'med'; });
      last = { domain: dom, at: new Date().toISOString(), checked: NAMES.length, existing: exist, risky: risky, all: rows };
      var html = '<div class="mn-panel"><h3><span>نتيجة ' + MN.esc(dom) + '</span><span class="mn-chip ' + (risky.some(function (r) { return r.risk === 'crit'; }) ? 'bad' : risky.length ? 'warn' : 'ok') + '">' + risky.length + ' تحتاج مراجعة</span></h3>';
      html += MN.kv([['الأسماء المفحوصة', String(NAMES.length)], ['أسماء موجودة', String(exist.length)], ['على خدمة استضافة', String(risky.length)]]);
      html += '</div>';
      if (exist.length) {
        html += '<div class="mn-panel"><h3>الأسماء الموجودة</h3>' + MN.table(['النطاق الفرعي', 'CNAME', 'الخدمة', 'هدف حي؟', 'التقييم'], exist.map(function (r) {
          return { __cls: r.risk === 'crit' ? 'bad' : r.risk === 'med' ? 'warn' : '', ltr: [0, 1],
            cells: [r.host, r.cname || '—', r.svc || '—', r.targetAlive === null ? '—' : r.targetAlive ? 'نعم' : 'لأ', r.verdict] };
        })) + '</div>';
      }
      if (risky.length) html += '<div class="warnbox">راجع كل اسم هنا: لو الخدمة مش عليها محتوى أو الحساب اتشال، أي حد يقدر يسجّل نفس الاسم على نفس الخدمة ويستضيف صفحة باسمك.</div>';
      out.innerHTML = html;
    } catch (e) { out.innerHTML = MN.error(e.message); }
    MN.busy($('run'), false);
  }
  $('run').onclick = run;
  $('dl').onclick = function () { if (last) MN.download('subdomains-' + last.domain + '-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
})();
