#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يحسب كل الأرقام المعروضة في الموقع من البيانات الفعلية ويحدّثها.
المصادر: directory.html (كل أداة في الدليل) · tools/index.html (معمل الأدوات) · tools/ahmed/ (أدوات المهندس)
شغّله قبل أي نشر:  python3 scripts/build-counts.py
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')

def ar(n):
    return str(n).translate(AR)

def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()

def write(p, s):
    with open(os.path.join(ROOT, p), 'w', encoding='utf-8') as f:
        f.write(s)

def count_directory():
    h = read('directory.html')
    arts = re.findall(r'<article class="dc([^"]*)"([^>]*)>', h)
    total = len(re.findall(r'<article', h))
    free = 0
    own = 0
    for cls, attrs in arts:
        f = re.search(r'data-f="([^"]*)"', attrs)
        o = re.search(r'data-o="([^"]*)"', attrs)
        if f and f.group(1) == '1':
            free += 1
        if o and o.group(1) == '1':
            own += 1
    return {'total': total, 'free': free, 'own': own}

def count_lab():
    h = read('tools/index.html')
    cards = re.findall(r'<article class="tcard([^"]*)" data-cat="([^"]+)"', h)
    own = sum(1 for c, _ in cards if 'own' in c)
    per = {}
    for _, cat in cards:
        per[cat] = per.get(cat, 0) + 1
    return {'total': len(cards), 'own': own, 'per': per}

def count_eng():
    d = os.path.join(ROOT, 'tools', 'ahmed')
    return len([f for f in os.listdir(d) if f.endswith('.html') and f not in ('index.html', '_selftest.html')])

def main():
    d = count_directory()
    lab = count_lab()
    eng = count_eng()
    own_total = lab['own'] + eng
    # d['free'] بيعدّ أدوات الدليل المجانية (وفيها الـ39 أداة بتاعتنا المسجّلة في الدليل)،
    # فبنضيف بس أدوات المهندس الجديدة اللي مش في الدليل.
    free_total = d['free'] + eng
    print('الدليل:', d['total'], '| مجاني بالكامل في الدليل:', d['free'], '| معمل:', lab['total'], '| كود Mr Network في المعمل:', lab['own'], '| أدوات المهندس:', eng)
    print('=> عدّاد كود Mr Network:', own_total, '| عدّاد المجاني بالكامل:', free_total)

    # ---------- index.html
    h = read('index.html')
    h = re.sub(r'data-count="\d+"', lambda m: m.group(0), h)  # noop, replaced individually below
    h = re.sub(r'(<div class="stat-num" data-count=")\d+(">0</div><div class="stat-label">أداة في الدليل الشامل)',
               lambda m: m.group(1) + str(d['total']) + m.group(2), h)
    h = re.sub(r'(<div class="stat-num" data-count=")\d+(">0</div><div class="stat-label">أداة كود Mr Network)',
               lambda m: m.group(1) + str(own_total) + m.group(2), h)
    h = re.sub(r'(<div class="stat-num" data-count=")\d+(">0</div><div class="stat-label">أداة مجانية)',
               lambda m: m.group(1) + str(free_total) + m.group(2), h)
    h = h.replace('<div class="stat-label">أداة مجانية بالكامل</div>', '<div class="stat-label">أداة مجانية</div>')
    # أرقام مكتوبة في النص
    h = re.sub(r'[٠-٩]+ أداة بتشتغل جوه المتصفح', ar(own_total) + ' أداة بتشتغل جوه المتصفح', h)
    h = re.sub(r'[٠-٩]+ أداة جوه المتصفح:', ar(own_total) + ' أداة جوه المتصفح:', h)
    h = re.sub(r'[٠-٩]+ أداة جديدة في قسم «أدوات المهندس»', ar(eng) + ' أداة جديدة في قسم «أدوات المهندس»', h)
    h = re.sub(r'افتح أدوات المهندس \([٠-٩]+\)', 'افتح أدوات المهندس (' + ar(eng) + ')', h)
    h = re.sub(r'([٠-٩]+) أداة جديدة في قسم', ar(eng) + ' أداة جديدة في قسم', h)
    write('index.html', h)

    # ---------- tools/index.html
    t = read('tools/index.html')
    t = re.sub(r'الكل \(\d+\)', 'الكل (' + str(lab['total']) + ')', t)
    names = {'dns': 'DNS والنطاقات', 'mail': 'البريد الإلكتروني', 'web': 'الويب', 'crypto': 'التشفير والهوية', 'network': 'الشبكات', 'governance': 'الحوكمة والتحقيقات'}
    for k, v in lab['per'].items():
        if k in names:
            t = re.sub(r'(' + re.escape(names[k]) + r') \(\d+\)', r'\1 (' + str(v) + ')', t)
    t = re.sub(r'معمل الأدوات · \d+ أداة', 'معمل الأدوات · ' + str(lab['total']) + ' أداة', t)
    t = re.sub(r'\d+ أداة أمن سيبراني تعمل بالكامل', str(lab['total']) + ' أداة أمن سيبراني تعمل بالكامل', t)
    t = re.sub(r'<title>معمل الأدوات[^<]*</title>', '<title>معمل الأدوات — ' + str(lab['total']) + ' أداة — Mr Network Cybersecurity</title>', t)
    t = re.sub(r'جديد: [٠-٩]+ أداة في قسم «أدوات المهندس»', 'جديد: ' + ar(eng) + ' أداة في قسم «أدوات المهندس»', t)
    write('tools/index.html', t)

    # ---------- about.html
    a = read('about.html')
    a = re.sub(r'أدوات المهندس — [٠-٩]+ أداة جديدة', 'أدوات المهندس — ' + ar(eng) + ' أداة جديدة', a)
    a = re.sub(r'معمل الأدوات — [٠-٩]+ أداة', 'معمل الأدوات — ' + ar(lab['total']) + ' أداة', a)
    a = re.sub(r'دليل عربي بـ[٠-٩]+ أداة', 'دليل عربي بـ' + ar(d['total']) + ' أداة', a)
    a = re.sub(r'[٠-٩]+ أداة جديدة \+ [٠-٩]+ أداة \+ دليل [٠-٩]+ أداة', ar(eng) + ' أداة جديدة + ' + ar(lab['total']) + ' أداة + دليل ' + ar(d['total']) + ' أداة', a)
    a = re.sub(r'nav-cta" href="tools/ahmed/index.html">[٠-٩]+ أداة جديدة', 'nav-cta" href="tools/ahmed/index.html">' + ar(eng) + ' أداة جديدة', a)
    a = re.sub(r'أدوات المهندس — \d+ أداة جديدة', 'أدوات المهندس — ' + str(eng) + ' أداة جديدة', a)
    a = re.sub(r'\d+ أداة جديدة \+ \d+ أداة \+ دليل \d+ أداة', str(eng) + ' أداة جديدة + ' + str(lab['total']) + ' أداة + دليل ' + str(d['total']) + ' أداة', a)
    a = re.sub(r'معمل الأدوات — \d+ أداة', 'معمل الأدوات — ' + str(lab['total']) + ' أداة', a)
    a = re.sub(r'دليل عربي بـ\d+ أداة', 'دليل عربي بـ' + str(d['total']) + ' أداة', a)
    write('about.html', a)

    # ---------- privacy.html (زر الناف بار فقط)
    p = read('privacy.html')
    p = re.sub(r'nav-cta" href="tools/ahmed/index.html">[٠-٩]+ أداة جديدة', 'nav-cta" href="tools/ahmed/index.html">' + ar(eng) + ' أداة جديدة', p)
    write('privacy.html', p)


    # ---------- tools.html (صفحة الدليل التشغيلي)
    g = read('tools.html')
    g = re.sub(r'\d+ أداة مكتوبة بكود المشروع — 5 أدوات سطر أوامر و\d+ أداة بتشتغل جوه المتصفح',
               str(5 + own_total) + ' أداة مكتوبة بكود المشروع — 5 أدوات سطر أوامر و' + str(own_total) + ' أداة بتشتغل جوه المتصفح', g)
    g = re.sub(r'\b39 أداة بتشتغل جوه المتصفح', str(own_total) + ' أداة بتشتغل جوه المتصفح', g)
    g = re.sub(r'\b44 أداة مكتوبة', str(5 + own_total) + ' أداة مكتوبة', g)
    write('tools.html', g)

    print('تم تحديث الأرقام في index.html و tools/index.html و about.html و privacy.html و tools.html')

if __name__ == '__main__':
    main()
