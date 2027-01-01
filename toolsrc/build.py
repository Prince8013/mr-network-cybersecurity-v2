# -*- coding: utf-8 -*-
"""يبني صفحات أدوات المهندس + صفحة الفهرس من تعريفات بايثون."""
import os, sys, json, importlib

SITE = os.environ.get('MN_SITE') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = SITE + '/tools/ahmed'
BASE = 'https://prince8013.github.io/mr-network-cybersecurity-v2/'

CATS = [
    ('crypto',   'تشفير وترميز'),
    ('network',  'شبكات'),
    ('osint',    'استخبارات مفتوحة'),
    ('analysis', 'تحليل'),
    ('gen',      'مولّدات'),
    ('daily',    'أدوات يومية'),
    ('text',     'نصوص ومستندات'),
]
CATNAME = dict(CATS)

LICENSE_HEAD = '''<!--
  Mr Network License 1.0 — Copyright (c) 2026 Ahmed Hamdi (المهندس أحمد حمدي)
  ابتكار وتطوير المهندس أحمد حمدي — Mr Network Cybersecurity
  كل الحقوق محفوظة. النص الكامل للترخيص في LICENSE وLICENSE-AR.md
-->'''

LOGO = '''<svg class="logo-icon" viewBox="0 0 48 48" fill="none" aria-hidden="true">
      <path d="M24 3 6 10v13c0 11 7.6 19.6 18 22 10.4-2.4 18-11 18-22V10L24 3Z" stroke="#00e5ff" stroke-width="1.6"/>
      <path d="M24 12v22M15 20l9 7 9-7" stroke="#00e5ff" stroke-width="1.4" opacity=".75"/>
      <circle cx="24" cy="24" r="3" fill="#00ff88"/>
    </svg>'''

NAV = '''<header class="nav">
  <a class="logo" href="../../index.html">
    ''' + LOGO + '''
    <div><div class="logo-text">MR NETWORK</div><div class="logo-sub">CYBERSECURITY</div></div>
  </a>
  <nav><ul>
    <li><a href="index.html">أدوات المهندس</a></li>
    <li><a href="../index.html">كل الأدوات</a></li>
    <li><a href="../../search.html">بحث شامل</a></li>
    <li><a href="../../index.html#own">أدواتنا</a></li>
    <li><a href="../../about.html">عن الموقع</a></li>
  </ul></nav>
  <a class="nav-cta" href="../../index.html">الرئيسية</a>
</header>'''

FOOTER = '''<footer>
  <div class="footer-logo">MR NETWORK</div>
  <div class="footer-sub">CYBERSECURITY · OPEN SOURCE TOOLKIT</div>
  <div class="footer-links">
    <a href="index.html">أدوات المهندس</a>
    <a href="../index.html">كل الأدوات</a>
    <a href="../../index.html">الرئيسية</a>
    <a href="https://wa.me/201008013940" target="_blank" rel="noreferrer">واتساب 01008013940</a>
    <a href="mailto:Ahmed.Hamdi01008013@gmail.com">Ahmed.Hamdi01008013@gmail.com</a>
  </div>
  <div class="footer-copy">
    © 2026 Mr Network — إشراف وتطوير: المهندس أحمد حمدي · Ahmed8013<br>
    Mr Network License 1.0 · ابتكار وتطوير المهندس أحمد حمدي
  </div>
</footer>'''

PAGE = '''<!DOCTYPE html>
''' + LICENSE_HEAD + '''
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>__TITLE__</title>
<meta name="description" content="__DESC__">
<meta property="og:type" content="website">
<meta property="og:url" content="__URL__">
<link rel="canonical" href="__URL__">
<meta property="og:site_name" content="Mr Network Cybersecurity">
<meta property="og:locale" content="ar_EG">
<meta property="og:title" content="__TITLE__">
<meta property="og:description" content="__DESC__">
<meta property="og:image" content="__BASE__assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="__TITLE__">
<meta name="twitter:description" content="__DESC__">
<meta name="twitter:image" content="__BASE__assets/og.png">
<meta name="theme-color" content="#020810">
<link rel="icon" type="image/svg+xml" href="../../assets/favicon.svg">
<link rel="apple-touch-icon" href="../../assets/favicon.svg">
<link rel="stylesheet" href="../../assets/fonts/fonts.css">
<link rel="stylesheet" href="../../assets/cyber.css">
<link rel="stylesheet" href="../mr-network/mn.css">
<style>
#out:empty{display:none}
.mn-kv dd.wrap{direction:rtl;text-align:right;font-family:'Cairo',sans-serif;font-size:.86rem}
</style>
</head>
<body class="inner">
<div class="grid-bg"></div>
<div class="scanline"></div>
__NAV__

<main class="tool-shell">
  <div class="tool-head">
    <div class="section-tag">__CAT__ · من ابتكار وتطوير المهندس أحمد حمدي</div>
    <h1>__NAME__</h1>
    <p>__LEAD__</p>
  </div>

__BODY__

  <div id="out" class="mn-out" style="margin-top:18px"></div>

  <p class="mn-note">__PRIVACY__</p>
  <p class="mn-note">Mr Network License 1.0 — ابتكار وتطوير المهندس أحمد حمدي. الكود كله جوه الصفحة، ومفيش أي مكتبة خارجية بتتحمّل.</p>
</main>

''' + FOOTER + '''
<script src="../../assets/cyber.js"></script>
__LIBS__<script src="eng.js"></script>
<script>
__JS__
</script>
</body>
</html>
'''


def build_page(t):
    body = t['body'].strip('\n')
    js = t['js'].strip('\n')
    url = BASE + 'tools/ahmed/' + t['slug'] + '.html'
    h = PAGE
    h = h.replace('__TITLE__', t['name'] + ' — Mr Network Cybersecurity')
    h = h.replace('__DESC__', t['lead'])
    h = h.replace('__URL__', url)
    h = h.replace('__BASE__', BASE)
    h = h.replace('__NAV__', NAV)
    h = h.replace('__CAT__', CATNAME[t['cat']])
    h = h.replace('__NAME__', t['name'])
    h = h.replace('__LEAD__', t['lead'])
    h = h.replace('__BODY__', body)
    h = h.replace('__PRIVACY__', t['privacy'])
    h = h.replace('__LIBS__', ''.join('<script src="%s"></script>\n' % l for l in t.get('libs', [])))
    h = h.replace('__JS__', js)
    return h


def load_tools():
    tools = []
    for mod in ['tools_a', 'tools_b', 'tools_c', 'tools_d', 'tools_e', 'tools_f', 'tools_g', 'tools_h']:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), mod + '.py')
        if not os.path.exists(p):
            continue
        sys.path.insert(0, os.path.dirname(p))
        m = importlib.import_module(mod)
        importlib.reload(m)
        tools.extend(m.TOOLS)
    return tools


def build_index(tools):
    counts = {}
    for t in tools:
        counts[t['cat']] = counts.get(t['cat'], 0) + 1
    chips = '<button class="chip active" data-cat="all">الكل (' + str(len(tools)) + ')</button>'
    for key, label in CATS:
        if counts.get(key):
            chips += '<button class="chip" data-cat="' + key + '">' + label + ' (' + str(counts[key]) + ')</button>'
    cards = []
    for t in tools:
        cards.append(
            '      <article class="tcard own" data-cat="' + t['cat'] + '" data-key="' + (t['name'] + ' ' + t['lead'] + ' ' + t.get('keys', '')).replace('"', '') + '">\n'
            '        <div class="t-head"><h3>' + t['name'] + '<span>Mr Network</span></h3>'
            '<button class="det" type="button" aria-expanded="false">التفاصيل</button></div>\n'
            '        <p class="t-one">' + t['lead'] + '</p>\n'
            '        <div class="t-body" hidden>\n'
            '          <p><b>بتعمل إيه:</b> ' + t['what'] + '</p>\n'
            '          <p><b>إمتى تستخدمها:</b> ' + t['when'] + '</p>\n'
            '          <p><b>حدودها:</b> ' + t['limits'] + '</p>\n'
            '          <a class="t-open" href="' + t['slug'] + '.html">افتح الأداة ←</a>\n'
            '        </div>\n'
            '      </article>'
        )
    cards = '\n'.join(cards)
    idx = '''<!DOCTYPE html>
''' + LICENSE_HEAD + '''
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>أدوات المهندس — __N__ أداة — Mr Network Cybersecurity</title>
<meta name="description" content="__N__ أداة من ابتكار وتطوير المهندس أحمد حمدي: تشفير وترميز، شبكات، استخبارات مفتوحة، تحليل، مولّدات وأدوات يومية — كلها بتشتغل في المتصفح من غير حساب ولا مفتاح ولا دفع.">
<meta property="og:type" content="website">
<meta property="og:url" content="__BASE__tools/ahmed/index.html">
<link rel="canonical" href="__BASE__tools/ahmed/index.html">
<meta property="og:site_name" content="Mr Network Cybersecurity">
<meta property="og:locale" content="ar_EG">
<meta property="og:title" content="أدوات المهندس — __N__ أداة تعمل في المتصفح">
<meta property="og:description" content="__N__ أداة من ابتكار وتطوير المهندس أحمد حمدي — بدون سيرفر وبدون مفتاح.">
<meta property="og:image" content="__BASE__assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="__BASE__assets/og.png">
<meta name="theme-color" content="#020810">
<link rel="icon" type="image/svg+xml" href="../../assets/favicon.svg">
<link rel="stylesheet" href="../../assets/fonts/fonts.css">
<link rel="stylesheet" href="../../assets/cyber.css">
<link rel="stylesheet" href="../mr-network/mn.css">
<style>
.tchip{display:inline-flex;align-items:center;gap:6px;font-size:.78rem;color:rgba(200,223,240,.75);
  border:1px solid rgba(0,229,255,.18);padding:5px 12px;text-decoration:none;background:rgba(0,229,255,.03)}
.lite{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px;margin-top:14px;align-items:start}
.tcard{border:1px solid var(--border);background:rgba(0,229,255,.03);padding:14px 16px;transition:border-color .25s}
.tcard:hover{border-color:rgba(0,229,255,.5)}
.t-head{display:flex;justify-content:space-between;gap:10px;align-items:flex-start}
.tcard h3{font-size:.95rem;color:var(--white);margin:0 0 4px;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.tcard h3 span{font-size:.64rem;color:var(--green);border:1px solid rgba(0,255,136,.35);padding:1px 7px;white-space:nowrap}
.t-one{font-size:.8rem;color:rgba(200,223,240,.6);margin:0;line-height:1.75}
.det{background:transparent;border:1px solid rgba(0,229,255,.3);color:var(--cyan);font-size:.7rem;
  padding:3px 10px;font-family:'Cairo',sans-serif;font-weight:600;white-space:nowrap;cursor:pointer}
.det:hover{background:rgba(0,229,255,.12);box-shadow:none;transform:none}
.t-body{margin-top:10px;border-top:1px solid rgba(0,229,255,.12);padding-top:10px}
.t-body p{font-size:.79rem;color:rgba(200,223,240,.72);margin:0 0 7px;line-height:1.85}
.t-body b{color:var(--cyan);font-weight:600}
.t-open{display:inline-block;margin-top:6px;font-size:.78rem;color:var(--green);text-decoration:none;border-bottom:1px dotted rgba(0,255,136,.5)}
#search{width:100%;background:#04101c;border:1px solid var(--border);color:var(--white);padding:13px 16px;
  font-family:'Cairo',sans-serif;font-size:.92rem;outline:none}
#search:focus{border-color:var(--cyan)}
.count{color:var(--cyan);font-size:.84rem;margin-top:10px}
.chips{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0 0}
.chip{background:transparent;border:1px solid rgba(0,229,255,.25);color:var(--text);font-size:.8rem;
  padding:7px 14px;cursor:pointer;font-family:'Cairo',sans-serif;font-weight:600}
.chip.active{border-color:var(--cyan);color:var(--cyan);background:rgba(0,229,255,.1)}
.empty{border:1px dashed rgba(0,229,255,.25);padding:24px;text-align:center;color:rgba(200,223,240,.6);margin-top:14px}
@media(max-width:640px){.lite{grid-template-columns:1fr}}
</style>
</head>
<body class="inner">
<div class="grid-bg"></div>
<div class="scanline"></div>
<header class="nav">
  <a class="logo" href="../../index.html">
    ''' + LOGO + '''
    <div><div class="logo-text">MR NETWORK</div><div class="logo-sub">CYBERSECURITY</div></div>
  </a>
  <nav><ul>
    <li><a href="index.html">أدوات المهندس</a></li>
    <li><a href="../index.html">كل الأدوات</a></li>
    <li><a href="../../index.html#own">أدواتنا</a></li>
    <li><a href="../../about.html">عن الموقع</a></li>
  </ul></nav>
  <a class="nav-cta" href="../../index.html">الرئيسية</a>
</header>
<main class="tool-shell">
  <div class="tool-head">
    <div class="section-tag">__N__ أداة · كلها في المتصفح · من ابتكار وتطوير المهندس أحمد حمدي</div>
    <h1>أدوات <span style="color:var(--cyan)">المهندس</span></h1>
    <p>__N__ أداة مكتوبة من الصفر بكود المشروع: تشفير وترميز، شبكات، استخبارات مفتوحة، تحليل، مولّدات، وأدوات يومية. كل أداة بتفتح صفحتها وتشتغل في متصفحك — من غير حساب، من غير مفتاح API، ومن غير دفع.</p>
  </div>
  <div class="notebox" style="margin-bottom:18px">
    <b>قاعدة ثابتة:</b> كل أداة هنا متجرَّبة فعليًا بمدخلات حقيقية قبل ما تتنشر. الأداة اللي محتاجة خدمة خارجية بتقول اسم الخدمة اللي بتسألها، ولو الخدمة وقعت الأداة بتقول «مش متاح» بصراحة — مفيش نتيجة وهمية.
  </div>
  <div class="notebox" style="margin-bottom:16px;border-color:rgba(0,255,136,.35);background:rgba(0,255,136,.05)">
    <b>عايز تتعلم تستخدمها؟</b> فيه مسار تدريب عملي في المعمل: ١٢ درس على حالات حقيقية، كل درس بيفتح الأدوات اللي بيستخدمها.
    <a href="../../lab.html#tools-track" style="color:var(--green)">افتح مسار التدريب ←</a>
  </div>
  <input id="search" type="search" placeholder="ابحث بالاسم أو الكلمة المفتاحية… (مثال: IP، ترميز، هاش، لوج)" autocomplete="off">
  <div class="chips">__CHIPS__</div>
  <p class="count" id="count">__N__ أداة</p>
  <div class="lite" id="grid">
__CARDS__
  </div>
  <div class="empty" id="empty" hidden>مفيش أداة بالاسم ده. جرّب كلمة تانية.</div>
</main>
''' + FOOTER + '''
<script>
const CATNAME = __CATJSON__;
const cards=[...document.querySelectorAll('#grid article')];
const search=document.getElementById('search');
const countEl=document.getElementById('count');
const emptyEl=document.getElementById('empty');
let cat='all';
function apply(){
  const q=search.value.trim().toLowerCase();
  let shown=0;
  cards.forEach(c=>{
    const okCat=cat==='all'||c.dataset.cat===cat;
    const okQ=!q||c.dataset.key.toLowerCase().includes(q);
    const vis=okCat&&okQ;
    c.style.display=vis?'':'none';
    if(vis) shown++;
  });
  countEl.textContent=shown+' أداة'+(cat==='all'?'':' في '+CATNAME[cat]);
  emptyEl.hidden=shown!==0;
}
search.addEventListener('input',apply);
document.querySelectorAll('.chip').forEach(ch=>ch.addEventListener('click',()=>{
  document.querySelectorAll('.chip').forEach(x=>x.classList.remove('active'));
  ch.classList.add('active'); cat=ch.dataset.cat; apply();
}));
document.querySelectorAll('.det').forEach(b=>b.addEventListener('click',()=>{
  const body=b.closest('.tcard').querySelector('.t-body');
  const open=body.hidden;
  body.hidden=!open;
  b.textContent=open?'إخفاء':'التفاصيل';
  b.setAttribute('aria-expanded',open?'true':'false');
}));
apply();
</script>
</body>
</html>
'''
    idx = idx.replace('__N__', str(len(tools)))
    idx = idx.replace('__BASE__', BASE)
    idx = idx.replace('__CHIPS__', chips)
    idx = idx.replace('__CARDS__', cards)
    idx = idx.replace('__CATJSON__', json.dumps({k: v for k, v in CATS}, ensure_ascii=False))
    return idx


def main():
    tools = load_tools()
    os.makedirs(OUT, exist_ok=True)
    slugs = set()
    for t in tools:
        if t['slug'] in slugs:
            raise SystemExit('slug مكرر: ' + t['slug'])
        slugs.add(t['slug'])
        with open(os.path.join(OUT, t['slug'] + '.html'), 'w', encoding='utf-8') as f:
            f.write(build_page(t))
    with open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(build_index(tools))
    # specs for the browser test harness
    specs = []
    for t in tools:
        s = {'slug': t['slug'], 'name': t['name']}
        s.update(t.get('test', {}))
        specs.append(s)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'harness', 'specs.json'), 'w', encoding='utf-8') as f:
        json.dump(specs, f, ensure_ascii=False, indent=1)
    print('built', len(tools), 'tools')


if __name__ == '__main__':
    main()
