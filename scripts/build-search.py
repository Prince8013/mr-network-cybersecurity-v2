# -*- coding: utf-8 -*-
"""يبني صفحة البحث الشاملة من directory.html + أدوات المهندس. كل الأرقام بتتحسب من البيانات."""
import re, json, os, html

SITE = '/workspace/site'
d = open(os.path.join(SITE, 'directory.html'), encoding='utf-8').read()

# section headings in order
secs = [(m.start(), re.sub(r'<[^>]+>', '', m.group(1)).strip())
        for m in re.finditer(r'<h2[^>]*>(.*?)</h2>', d, re.S)]

rows = []
for m in re.finditer(r'<article\b([^>]*)>(.*?)</article>', d, re.S):
    attrs, body = m.group(1), m.group(2)
    name = re.search(r'class="dc-name"[^>]*>(.*?)</a>', body, re.S)
    link = re.search(r'class="dc-name"\s+href="([^"]+)"', body)
    desc = re.search(r'class="dc-desc"[^>]*>(.*?)</p>', body, re.S)
    free = 'data-f="1"' in attrs
    acct = 'data-a="1"' in attrs
    sec = ''
    for pos, s in secs:
        if pos < m.start():
            sec = s
    def clean(x):
        return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', x or ''))).strip()
    rows.append({'n': clean(name.group(1) if name else ''), 'd': clean(desc.group(1) if desc else ''),
                 'u': link.group(1) if link else '#', 's': sec, 'f': 1 if free else 0,
                 'a': 1 if acct else 0, 't': 'd'})

own = []
idx = open(os.path.join(SITE, 'tools/ahmed/index.html'), encoding='utf-8').read()
CATS = {'crypto': 'تشفير وترميز', 'network': 'شبكات', 'osint': 'استخبارات مفتوحة',
        'analysis': 'تحليل', 'gen': 'مولّدات', 'daily': 'أدوات يومية', 'text': 'نصوص ومستندات'}
for m in re.finditer(r'<article\b([^>]*)>(.*?)</article>', idx, re.S):
    attrs, body = m.group(1), m.group(2)
    slug = re.search(r'href="([^"]+)\.html"', body)
    name = re.search(r'<h3>(.*?)<span>', body, re.S)
    one = re.search(r'class="t-one"[^>]*>(.*?)</p>', body, re.S)
    cat = re.search(r'data-cat="([^"]+)"', attrs)
    if not (slug and name):
        continue
    own.append({'n': re.sub(r'<[^>]+>', '', name.group(1)).strip(),
                'd': html.unescape(re.sub(r'<[^>]+>', '', one.group(1)).strip()) if one else '',
                'u': 'tools/ahmed/' + slug.group(1) + '.html',
                's': CATS.get(cat.group(1) if cat else '', 'أدوات المهندس'),
                'f': 1, 'a': 0, 't': 'o'})

data = own + rows
counts = {
    'total': len(data), 'own': len(own), 'dir': len(rows),
    'free': sum(1 for x in data if x['f']), 'noacct': sum(1 for x in data if not x['a']),
    'sections': len(set(x['s'] for x in data if x['s'])),
}
payload = json.dumps(data, ensure_ascii=False, separators=(',', ':'))

PAGE = '''<!DOCTYPE html>
<!--
  Mr Network License 1.0 — Copyright (c) 2026 Ahmed Hamdi (المهندس أحمد حمدي)
  ابتكار وتنفيذ المهندس أحمد حمدي — Mr Network Cybersecurity
  كل الحقوق محفوظة. النص الكامل للترخيص في LICENSE وLICENSE-AR.md
-->
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>البحث الشامل — %(total)s أداة في مكان واحد — Mr Network Cybersecurity</title>
<meta name="description" content="بحث واحد في %(total)s أداة: %(own)s أداة من ابتكار المهندس أحمد حمدي و%(dir)s أداة في الدليل الشامل. بحث بالاسم والوصف والقسم، بفلتر مجاني وبدون حساب.">
<meta property="og:type" content="website">
<meta property="og:title" content="البحث الشامل — %(total)s أداة — Mr Network Cybersecurity">
<meta property="og:site_name" content="Mr Network Cybersecurity">
<meta property="og:locale" content="ar_EG">
<meta name="theme-color" content="#020810">
<link rel="icon" type="image/svg+xml" href="assets/favicon.svg">
<link rel="stylesheet" href="assets/fonts/fonts.css">
<link rel="stylesheet" href="assets/cyber.css">
<style>
.shero{padding:52px 0 20px}
.shero h1{font-size:clamp(1.6rem,4vw,2.7rem);line-height:1.4;color:var(--white);margin:0 0 12px}
.shero h1 span{color:var(--cyan)}
.shero p{color:rgba(200,223,240,.72);max-width:820px;line-height:2;font-size:.95rem;margin:0}
.sbar{position:sticky;top:0;z-index:40;background:rgba(2,8,16,.95);backdrop-filter:blur(8px);border-bottom:1px solid var(--border);padding:14px 0;margin-top:20px}
.sbar-in{display:flex;gap:10px;flex-wrap:wrap;align-items:center;padding:0 5vw;max-width:1400px;margin:0 auto}
#q{flex:1 1 420px;background:#04101c;border:1px solid var(--border);color:var(--white);padding:13px 16px;font-family:'Cairo',sans-serif;font-size:.95rem;outline:none}
#q:focus{border-color:var(--cyan);box-shadow:0 0 0 2px rgba(0,229,255,.08)}
.chip{background:transparent;border:1px solid rgba(0,229,255,.25);color:var(--text);font-size:.8rem;padding:9px 14px;cursor:pointer;font-family:'Cairo',sans-serif;font-weight:600}
.chip.active{background:rgba(0,229,255,.18);border-color:var(--cyan);color:#eaf7ff}
select.sel{background:#04101c;border:1px solid var(--border);color:var(--text);padding:9px 12px;font-family:'Cairo',sans-serif;font-size:.82rem}
.smain{padding:16px 5vw 70px;max-width:1400px;margin:0 auto}
#count{color:var(--cyan);font-weight:700;font-size:.9rem;margin:6px 0 16px}
.res{display:grid;gap:10px}
.rc{border:1px solid var(--border);background:rgba(0,229,255,.02);padding:14px 16px}
.rc:hover{border-color:rgba(0,229,255,.4)}
.rc-top{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:6px}
.rc-name{color:var(--white);font-weight:700;font-size:1rem;text-decoration:none}
.rc-name:hover{color:var(--cyan)}
.rc-sec{font-size:.7rem;color:rgba(200,223,240,.55);border:1px solid var(--border);padding:2px 8px}
.rc-desc{color:rgba(200,223,240,.68);font-size:.84rem;line-height:1.9;margin:0}
.rc-tags{display:flex;gap:6px;margin-top:8px;flex-wrap:wrap}
.tg{font-size:.68rem;padding:2px 8px;border:1px solid rgba(0,229,255,.25);color:rgba(200,223,240,.7)}
.tg.free{color:var(--green);border-color:rgba(0,255,136,.35)}
.tg.own{color:#ffd166;border-color:rgba(255,209,102,.4)}
.more{display:block;margin:18px auto;background:transparent;border:1px solid rgba(0,229,255,.35);color:var(--cyan);padding:11px 22px;font-family:'Cairo',sans-serif;font-weight:700;cursor:pointer}
.note{color:rgba(200,223,240,.5);font-size:.78rem;line-height:1.9;margin-top:22px}
</style>
</head>
<body>
<header class="nav">
  <a class="logo" href="index.html">
    <svg class="logo-icon" viewBox="0 0 48 48" fill="none" aria-hidden="true"><path d="M24 3 6 10v13c0 11 7.6 19.6 18 22 10.4-2.4 18-11 18-22V10L24 3Z" stroke="#00e5ff" stroke-width="1.6"/><path d="M24 12v22M15 20l9 7 9-7" stroke="#00e5ff" stroke-width="1.4" opacity=".75"/><circle cx="24" cy="24" r="3" fill="#00ff88"/></svg>
    <div><div class="logo-text">MR NETWORK</div><div class="logo-sub">CYBERSECURITY</div></div>
  </a>
  <nav><ul>
    <li><a href="tools/ahmed/index.html">أدوات المهندس</a></li>
    <li><a href="tools.html">كل الأدوات</a></li>
    <li><a href="directory.html">الدليل الشامل</a></li>
    <li><a href="lab.html">المسار التعليمي</a></li>
    <li><a href="about.html">عن الموقع</a></li>
  </ul></nav>
  <a class="nav-cta" href="index.html">الرئيسية</a>
</header>

<section class="shero"><div style="padding:0 5vw;max-width:1400px;margin:0 auto">
  <h1>بحث واحد في <span>%(total)s أداة</span></h1>
  <p>%(own)s أداة من ابتكار وتطوير المهندس أحمد حمدي + %(dir)s أداة في الدليل الشامل، على %(sections)s قسم. اكتب اسم الأداة أو وظيفتها بالعربي أو الإنجليزي، وفلتر بالمكان اللي يناسبك.</p>
</div></section>

<div class="sbar"><div class="sbar-in">
  <input id="q" type="search" placeholder="ابحث بالاسم أو الوظيفة… مثال: تباين، hash، سجلات، QR" autocomplete="off">
  <button class="chip active" data-f="all" type="button">الكل</button>
  <button class="chip" data-f="own" type="button">أدوات المهندس (%(own)s)</button>
  <button class="chip" data-f="free" type="button">مجاني</button>
  <button class="chip" data-f="noacct" type="button">بدون حساب</button>
  <select class="sel" id="sec"><option value="">كل الأقسام</option></select>
</div></div>

<div class="smain">
  <div id="count"></div>
  <div class="res" id="res"></div>
  <button class="more" id="more" type="button" style="display:none">اعرض المزيد</button>
  <p class="note">كل البحث بيحصل جوه متصفحك على بيانات مضمّنة في الصفحة — مفيش أي كلمة بتتبعت لأي سيرفر. الصفحة دي جزء من موقع Mr Network Cybersecurity، من ابتكار وتطوير المهندس أحمد حمدي.</p>
</div>

<footer>
  <div class="footer-logo">MR NETWORK</div>
  <div class="footer-sub">CYBERSECURITY · OPEN SOURCE TOOLKIT</div>
  <div class="footer-links">
    <a href="index.html">الرئيسية</a>
    <a href="tools/ahmed/index.html">أدوات المهندس</a>
    <a href="tools.html">كل الأدوات</a>
    <a href="directory.html">الدليل الشامل</a>
    <a href="lab.html">المسار التعليمي</a>
    <a href="about.html">عن الموقع</a>
    <a href="privacy.html">الخصوصية</a>
  </div>
  <div class="footer-lic">Mr Network License 1.0 — © 2026 المهندس أحمد حمدي. كل الحقوق محفوظة.</div>
</footer>
<script>
const DATA = %(payload)s;
const norm = s => (s || '').toString().toLowerCase()
  .replace(/[\\u064B-\\u0652\\u0670]/g, '')
  .replace(/[\\u0622\\u0623\\u0625\\u0627]/g, 'ا').replace(/\\u0649/g, 'ي').replace(/\\u0629/g, 'ه')
  .replace(/[\\u0640]/g, '').replace(/\\s+/g, ' ').trim();
DATA.forEach(x => { x._n = norm(x.n + ' ' + x.d + ' ' + x.s); });
const secs = [...new Set(DATA.map(x => x.s).filter(Boolean))].sort((a, b) => a.localeCompare(b, 'ar'));
const sel = document.getElementById('sec');
secs.forEach(s => { const o = document.createElement('option'); o.value = s; o.textContent = s; sel.appendChild(o); });
let filter = 'all', shown = 0, results = [];
const PER = 60;
function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }
function pass(x) {
  if (filter === 'own' && x.t !== 'o') return false;
  if (filter === 'free' && !x.f) return false;
  if (filter === 'noacct' && x.a) return false;
  return true;
}
function render(reset) {
  if (reset) { shown = 0; document.getElementById('res').innerHTML = ''; }
  const box = document.getElementById('res');
  const chunk = results.slice(shown, shown + PER);
  box.insertAdjacentHTML('beforeend', chunk.map(x =>
    '<article class="rc"><div class="rc-top"><a class="rc-name" href="' + esc(x.u) + '"' + (x.t === 'd' ? ' target="_blank" rel="noreferrer noopener"' : '') + '>' + esc(x.n) + '</a>' +
    (x.s ? '<span class="rc-sec">' + esc(x.s) + '</span>' : '') + '</div>' +
    (x.d ? '<p class="rc-desc">' + esc(x.d) + '</p>' : '') +
    '<div class="rc-tags">' + (x.t === 'o' ? '<span class="tg own">من ابتكار المهندس أحمد حمدي</span>' : '') +
    (x.f ? '<span class="tg free">مجاني</span>' : '<span class="tg">مدفوع/تجريبي</span>') +
    (x.a ? '<span class="tg">بحساب</span>' : '<span class="tg">بدون حساب</span>') + '</div></article>').join(''));
  shown += chunk.length;
  document.getElementById('more').style.display = shown < results.length ? 'block' : 'none';
}
function update() {
  const q = norm(document.getElementById('q').value);
  const sec = sel.value;
  results = DATA.filter(x => pass(x) && (!sec || x.s === sec) && (!q || q.split(' ').every(w => x._n.includes(w))));
  document.getElementById('count').textContent = results.length.toLocaleString('en-US') + ' أداة' + (q ? ' مطابقة لـ«' + document.getElementById('q').value.trim() + '»' : '');
  render(true);
}
document.querySelectorAll('.chip').forEach(c => c.addEventListener('click', () => {
  document.querySelectorAll('.chip').forEach(x => x.classList.remove('active'));
  c.classList.add('active'); filter = c.dataset.f; update();
}));
sel.addEventListener('change', update);
let t = null;
document.getElementById('q').addEventListener('input', () => { clearTimeout(t); t = setTimeout(update, 120); });
document.getElementById('more').addEventListener('click', () => render(false));
document.getElementById('q').value = new URLSearchParams(location.search).get('q') || '';
update();
</script>
</body></html>'''

out = PAGE % dict(total=counts['total'], own=counts['own'], dir=counts['dir'],
                   sections=counts['sections'], payload=payload)
open(os.path.join(SITE, 'search.html'), 'w', encoding='utf-8').write(out)
print('search.html:', counts, 'size', len(out) // 1024, 'KB')
json.dump(counts, open('/workspace/build/search-counts.json', 'w'), ensure_ascii=False)
