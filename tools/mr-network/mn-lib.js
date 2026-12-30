/* Mr Network License 1.0 — Copyright (c) 2026 Ahmed Hamdi (المهندس أحمد حمدي).
   ابتكار وتنفيذ المهندس أحمد حمدي — Mr Network Cybersecurity.
   منطق تحليل خالص (بدون DOM): DNS وSPF وDMARC وDKIM والهيدرات والإيميل. */
(function (root) {
  'use strict';
  var L = {};

  L.unquote = function (s) {
    s = String(s || '').trim();
    if (s.length > 1 && s[0] === '"' && s[s.length - 1] === '"') return s.slice(1, -1).replace(/\\"/g, '"');
    return s;
  };
  L.cleanTxt = function (data) { return L.unquote(String(data || '').replace(/"\s+"/g, '')); };

  /* ---------- SPF ---------- */
  var SPF_LOOKUP = { include: 1, a: 1, mx: 1, ptr: 1, exists: 1, redirect: 1 };
  L.spfParse = function (record) {
    var out = { record: record, mechanisms: [], issues: [], terms: [] };
    if (!record) { out.issues.push({ sev: 'high', msg: 'مفيش سجل SPF خالص' }); return out; }
    if (!/^v=spf1(\s|$)/i.test(record.trim())) out.issues.push({ sev: 'high', msg: 'السجل مش بيبدأ بـ v=spf1' });
    var tokens = record.trim().split(/\s+/).slice(1);
    tokens.forEach(function (t) {
      if (!t) return;
      var m = t.match(/^([+\-~?]?)([a-zA-Z0-9]+)(.*)$/);
      if (!m) { out.issues.push({ sev: 'low', msg: 'جزء غير مفهوم: ' + t }); return; }
      var q = m[1] || '+', type = m[2].toLowerCase(), rest = m[3] || '';
      var mech = { qualifier: q, type: type, value: rest, raw: t };
      out.mechanisms.push(mech);
      out.terms.push(t);
      if (type === 'all') out.all = q === '+' ? 'pass' : q === '-' ? 'fail' : q === '~' ? 'softfail' : 'neutral';
      if (type === 'ptr') out.issues.push({ sev: 'med', msg: 'الـ ptr ميكانيزم مهجور وبطيء — الأفضل تشيله' });
      if (type === 'include' && !m[1]) out.issues.push({ sev: 'info', msg: 'الميكانيزم ' + t + ' بمؤهل pass ضمني (طبيعي في أغلب السجلات)' });
    });
    var lookups = out.mechanisms.filter(function (m) { return SPF_LOOKUP[m.type]; }).length;
    if (out.mechanisms.some(function (m) { return m.type === 'redirect'; })) lookups++;
    out.localLookups = lookups;
    if (!out.all) out.issues.push({ sev: 'med', msg: 'مفيش all في آخر السجل — الرسائل غير المعروفة هتترفض أو تعدّي حسب إعداد المستقبِل' });
    if (out.all === 'neutral' || out.all === '?all') out.issues.push({ sev: 'med', msg: '?all معناها إن أي سيرفر يقدر يبعت باسم الدومين' });
    if (out.all === 'pass' || out.all === '+all') out.issues.push({ sev: 'crit', msg: '+all بتخلي أي حد يبعت باسم الدومين — خطر انتحال كامل' });
    if (record.length > 450) out.issues.push({ sev: 'low', msg: 'السجل طويل (' + record.length + ' حرف) وممكن يتقطع في DNS' });
    return out;
  };

  L.spfResolve = async function (domain, doh, budget) {
    budget = budget || { left: 10, seen: {}, includes: [], depth: 0 };
    var res = await doh(domain, 'TXT');
    var txts = (res.records || []).map(function (r) { return L.cleanTxt(r.data); });
    var spf = txts.filter(function (t) { return /^v=spf1/i.test(t); });
    var result = { domain: domain, record: spf[0] || '', count: spf.length, txt: txts, includes: [], lookups: 0, nested: [], problems: [] };
    if (spf.length > 1) result.problems.push({ sev: 'high', msg: domain + ': فيه ' + spf.length + ' سجلات SPF — لازم واحد بس (RFC 7208)' });
    if (!spf.length) { result.problems.push({ sev: 'high', msg: domain + ': مفيش سجل SPF' }); return result; }
    var parsed = L.spfParse(spf[0]);
    result.parsed = parsed;
    parsed.issues.forEach(function (i) { result.problems.push({ sev: i.sev, msg: domain + ': ' + i.msg }); });
    result.lookups = parsed.localLookups;
    budget.left -= parsed.localLookups;
    var targets = parsed.mechanisms.filter(function (m) { return m.type === 'include' || m.type === 'redirect'; })
      .map(function (m) { return { domain: m.value.replace(/^[:=]/, '').replace(/\/.*$/, '').trim(), kind: m.type }; });
    result.includes = targets.map(function (t) { return t.domain; });
    if (budget.depth < 4) {
      for (var i = 0; i < targets.length; i++) {
        var t = targets[i];
        if (!t.domain || budget.seen[t.domain]) continue;
        budget.seen[t.domain] = 1;
        try {
          var sub = await L.spfResolve(t.domain, doh, {
            left: budget.left, seen: budget.seen, depth: budget.depth + 1, includes: budget.includes
          });
          budget.left -= sub.lookups || 0;
          result.nested.push(sub);
        } catch (e) {
          result.problems.push({ sev: 'med', msg: t.domain + ': فشل قراءة سجل include (' + e.message + ')' });
        }
      }
    }
    return result;
  };
  L.spfFlatten = function (node, acc, depth) {
    acc = acc || [];
    depth = depth || 0;
    (node.nested || []).forEach(function (n) { L.spfFlatten(n, acc, depth + 1); });
    if (node.record) acc.push({ domain: node.domain, record: node.record, depth: depth });
    return acc;
  };

  /* ---------- DMARC ---------- */
  L.dmarcParse = function (record, domain) {
    var out = { record: record || '', tags: {}, issues: [], score: 0, grade: 'F' };
    if (!record) {
      out.issues.push({ sev: 'high', msg: 'مفيش سجل DMARC (_dmarc.' + domain + ')' });
      return out;
    }
    if (!/^v=DMARC1/i.test(record.trim())) out.issues.push({ sev: 'high', msg: 'السجل مش بيبدأ بـ v=DMARC1' });
    record.trim().split(';').forEach(function (part) {
      var kv = part.trim().split('=');
      if (kv.length >= 2) out.tags[kv[0].trim().toLowerCase()] = kv.slice(1).join('=').trim();
    });
    var t = out.tags, p = (t.p || '').toLowerCase();
    var s = 0;
    if (p === 'reject') { s += 50; }
    else if (p === 'quarantine') { s += 35; }
    else if (p === 'none') { s += 10; out.issues.push({ sev: 'high', msg: 'p=none: السجل بيسجّل بس ومش بيمنع الانتحال' }); }
    else out.issues.push({ sev: 'high', msg: 'الـ p مش موجود أو غير صالح' });
    if (t.pct && parseInt(t.pct, 10) < 100) { s -= 10; out.issues.push({ sev: 'med', msg: 'pct=' + t.pct + ': السياسة مش مطبقة على كل الرسائل' }); }
    else s += 6;
    if (t.rua) s += 12; else out.issues.push({ sev: 'med', msg: 'مفيش rua: مش هيوصلك تقارير عن محاولات الانتحال' });
    s += 5;
    if (t.adkim === 's') s += 5; else if (t.adkim === 'r') out.issues.push({ sev: 'info', msg: 'adkim=r: محاذاة DKIM مرنة (الافتراضي)' });
    s += 5;
    if (t.aspf === 's') s += 5; else if (t.aspf === 'r') out.issues.push({ sev: 'info', msg: 'aspf=r: محاذاة SPF مرنة (الافتراضي)' });
    if (t.sp) { s += 5; if (['none', 'quarantine', 'reject'].indexOf(t.sp.toLowerCase()) < 0) out.issues.push({ sev: 'med', msg: 'sp غير صالح' }); }
    else s += 4;
    if (t.np) s += 2;
    if (!t.ruf) out.issues.push({ sev: 'info', msg: 'مفيش ruf: مش هيوصلك عيّنات الرسائل اللي فشلت' });
    if (t.fo) out.issues.push({ sev: 'info', msg: 'fo=' + t.fo });
    if (!t.np && p === 'none') out.issues.push({ sev: 'low', msg: 'مفيش np: الدومينات الفرعية غير الموجودة مش محمية' });
    out.score = Math.max(0, Math.min(100, s));
    out.grade = out.score >= 80 ? 'A' : out.score >= 65 ? 'B' : out.score >= 50 ? 'C' : out.score >= 35 ? 'D' : 'F';
    return out;
  };

  /* ---------- DKIM ---------- */
  function derNode(b, o) {
    if (o + 2 > b.length) return null;
    var tag = b[o], len = b[o + 1], hl = 2;
    if (len & 0x80) { var n = len & 0x7f; len = 0; for (var i = 0; i < n; i++) len = (len << 8) | b[o + 2 + i]; hl = 2 + n; }
    return { tag: tag, start: o + hl, end: o + hl + len, len: len };
  }
  function b64bytes(s) {
    try {
      var raw = atob(String(s).replace(/[^A-Za-z0-9+/=]/g, ''));
      var out = new Uint8Array(raw.length);
      for (var i = 0; i < raw.length; i++) out[i] = raw.charCodeAt(i);
      return out;
    } catch (e) { return null; }
  }
  function rsaModulusBits(keyB64) {
    var der = b64bytes(keyB64);
    if (!der || !der.length) return null;
    var spki = derNode(der, 0);
    if (!spki || spki.tag !== 0x30) return null;
    var alg = derNode(der, spki.start);
    if (!alg) return null;
    var bit = derNode(der, alg.end);
    if (!bit) return null;
    var rsa = derNode(der, bit.start + 1);
    if (!rsa) return null;
    var mod = derNode(der, rsa.start);
    if (!mod) return null;
    var i0 = mod.start;
    while (i0 < mod.end && der[i0] === 0) i0++;
    var top = der[i0];
    var bits = (mod.end - i0) * 8;
    var mask = 0x80;
    while (!(top & mask) && mask) { bits--; mask >>= 1; }
    return bits;
  }

  L.dkimParse = function (record, selector, domain) {
    var out = { selector: selector, domain: domain, record: record || '', tags: {}, issues: [], bits: null, key: '' };
    if (!record) { out.issues.push({ sev: 'high', msg: 'مفيش سجل TXT على ' + selector + '._domainkey.' + domain }); return out; }
    var flat = String(record).replace(/\s+/g, '');
    flat.split(';').forEach(function (part) {
      var kv = part.split('=');
      if (kv.length >= 2) out.tags[kv[0].trim().toLowerCase()] = kv.slice(1).join('=').trim();
    });
    var t = out.tags;
    if (!t.v) out.issues.push({ sev: 'med', msg: 'مفيش v=DKIM1' });
    if (t.k && t.k !== 'rsa' && t.k !== 'ed25519') out.issues.push({ sev: 'low', msg: 'نوع مفتاح غير معروف: ' + t.k });
    out.key = t.p || '';
    if (!out.key) {
      out.issues.push({ sev: 'high', msg: 'p= فاضي: المفتاح ملغي (revoked) — التوقيع هيفشل' });
    } else if (t.k === 'ed25519') {
      out.bits = 256; out.algo = 'Ed25519';
    } else {
      out.algo = 'RSA';
      var realBits = rsaModulusBits(out.key);
      out.bits = realBits;
      if (realBits) {
        if (realBits < 1024) out.issues.push({ sev: 'crit', msg: 'مفتاح RSA ' + realBits + ' بت — أقل من 1024 ومرفوض عند معظم المستقبلين' });
        else if (realBits < 2048) out.issues.push({ sev: 'high', msg: 'مفتاح RSA ' + realBits + ' بت — أقل من 2048' });
        else out.issues.push({ sev: 'info', msg: 'مفتاح RSA ' + realBits + ' بت ✓ (محسوب من بنية المفتاح نفسه)' });
      } else {
        out.issues.push({ sev: 'low', msg: 'مقدرتش أفك بنية المفتاح — طول base64 ' + out.key.length + ' حرف' });
      }
    }
    if (t.t === 'y') out.issues.push({ sev: 'med', msg: 't=y: النطاق في وضع الاختبار — بعض المستقبلين هيتجاهلوا التوقيع' });
    if (t.s === '*') out.issues.push({ sev: 'med', msg: 's=*: النطاق بيسمح بأي خدمة توقّع' });
    if (t.h && t.h.split(':').length < 5) out.issues.push({ sev: 'low', msg: 'h= بيحدد هيدرات قليلة (' + t.h + ') — بعضها ممكن يتعدل في الطريق' });
    if (t.n) out.issues.push({ sev: 'info', msg: 'ملاحظة: ' + t.n });
    return out;
  };

  /* ---------- الهيدرات ---------- */
  L.parseHeaders = function (text) {
    var lines = String(text || '').replace(/\r\n/g, '\n').split('\n');
    var out = [], last = null;
    lines.forEach(function (ln) {
      if (/^[ \t]/.test(ln) && last) { last.value += ' ' + ln.trim(); return; }
      var i = ln.indexOf(':');
      if (i <= 0) return;
      var h = { name: ln.slice(0, i).trim(), value: ln.slice(i + 1).trim(), lower: ln.slice(0, i).trim().toLowerCase() };
      out.push(h); last = h;
    });
    var map = {};
    out.forEach(function (h) { if (!map[h.lower]) map[h.lower] = []; map[h.lower].push(h.value); });
    return { list: out, map: map, get: function (n) { return (map[String(n).toLowerCase()] || [])[0] || ''; }, all: function (n) { return map[String(n).toLowerCase()] || []; } };
  };

  var SEC_HEADERS = [
    { key: 'strict-transport-security', name: 'HSTS', weight: 16, why: 'بيجبر المتصفح على HTTPS ويحمي من التنزيل للـ HTTP' },
    { key: 'content-security-policy', name: 'CSP', weight: 20, why: 'أهم هيدر ضد XSS وحقن السكربت' },
    { key: 'x-content-type-options', name: 'X-Content-Type-Options', weight: 10, why: 'يمنع المتصفح يخمّن نوع المحتوى (nosniff)' },
    { key: 'x-frame-options', name: 'X-Frame-Options', weight: 8, why: 'يمنع التأطير — بديل قديم لـ frame-ancestors' },
    { key: 'referrer-policy', name: 'Referrer-Policy', weight: 8, why: 'بيمنع تسريب الروابط في الـ Referer' },
    { key: 'permissions-policy', name: 'Permissions-Policy', weight: 8, why: 'بيحدد مين يقدر يستخدم الكاميرا والميكروفون والموقع' },
    { key: 'cross-origin-opener-policy', name: 'COOP', weight: 6, why: 'بيعزل نافذة الصفحة — حماية من هجمات cross-window' },
    { key: 'cross-origin-resource-policy', name: 'CORP', weight: 6, why: 'بيمنع تحميل مواردك من مواقع تانية' },
    { key: 'x-xss-protection', name: 'X-XSS-Protection', weight: 0, why: 'مهجور — قيمته 0 هي الصح' }
  ];
  L.auditHeaders = function (hdrs) {
    var findings = [], score = 0, max = 0;
    SEC_HEADERS.forEach(function (def) {
      if (def.weight === 0) return;
      max += def.weight;
      var v = hdrs.get(def.key);
      if (!v) { findings.push({ name: def.name, key: def.key, value: '', status: 'bad', weight: def.weight, msg: 'ناقص — ' + def.why }); return; }
      var note = '', status = 'ok';
      var lv = v.toLowerCase();
      if (def.key === 'strict-transport-security') {
        var age = (lv.match(/max-age=(\d+)/) || [])[1];
        if (!age) { status = 'warn'; note = 'max-age مش موجود'; }
        else if (parseInt(age, 10) < 15552000) { status = 'warn'; note = 'max-age=' + age + ' أقل من 180 يوم'; }
        else note = 'max-age=' + age + (lv.indexOf('includesubdomains') >= 0 ? ' + includeSubDomains' : '');
        if (lv.indexOf('preload') >= 0) note += ' + preload';
      } else if (def.key === 'content-security-policy') {
        var csp = L.cspParse(v);
        if (csp.crit) { status = 'warn'; note = csp.crit + ' ملاحظة خطيرة'; } else note = 'موجود ب' + csp.count + ' توجيه';
      } else if (def.key === 'x-frame-options') {
        if (!/deny|sameorigin/i.test(v)) { status = 'warn'; note = 'قيمة غير فعّالة: ' + v; }
        else note = v;
      } else if (def.key === 'x-content-type-options') {
        if (lv !== 'nosniff') { status = 'warn'; note = 'القيمة المفروضة nosniff'; } else note = 'nosniff';
      } else if (def.key === 'referrer-policy') {
        if (/unsafe-url|no-referrer-when-downgrade/.test(lv)) { status = 'warn'; note = v + ' — بيسرّب الرابط'; } else note = v;
      } else if (def.key === 'x-xss-protection') {
        note = v;
      } else note = v.length > 70 ? v.slice(0, 70) + '…' : v;
      if (status === 'ok') score += def.weight;
      else if (status === 'warn') score += Math.round(def.weight * 0.4);
      findings.push({ name: def.name, key: def.key, value: v, status: status, weight: def.weight, msg: note });
    });
    var xss = hdrs.get('x-xss-protection');
    if (xss && !/0/.test(xss)) findings.push({ name: 'X-XSS-Protection', key: 'x-xss-protection', value: xss, status: 'warn', weight: 0, msg: 'الهيدر مهجور — القيمة الصح 0' });
    var srv = hdrs.get('server');
    if (srv) findings.push({ name: 'Server', key: 'server', value: srv, status: /^[\d.]*$/.test(srv) ? 'bad' : 'info', weight: 0, msg: 'بيكشف السيرفر — يفضّل تخفيه' });
    var pow = hdrs.get('x-powered-by');
    if (pow) findings.push({ name: 'X-Powered-By', key: 'x-powered-by', value: pow, status: 'bad', weight: 0, msg: 'بيكشف التقنية — الأفضل تشيله' });
    return { findings: findings, score: Math.round(score / max * 100), max: 100 };
  };

  /* ---------- CSP ---------- */
  var CSP_KEY = ['default-src', 'script-src', 'object-src', 'base-uri', 'frame-ancestors', 'form-action'];
  L.cspParse = function (policy) {
    var out = { policy: policy || '', directives: {}, count: 0, issues: [], crit: 0, score: 100 };
    String(policy || '').split(';').forEach(function (d) {
      var parts = d.trim().split(/\s+/).filter(Boolean);
      if (!parts.length) return;
      out.directives[parts[0].toLowerCase()] = parts.slice(1);
      out.count++;
    });
    var d = out.directives;
    function add(sev, msg, pts) { out.issues.push({ sev: sev, msg: msg }); out.score -= pts; if (sev === 'crit' || sev === 'high') out.crit++; }
    if (!out.count) { add('crit', 'السياسة فاضية', 100); }
    CSP_KEY.forEach(function (k) {
      if (!d[k] && !(k === 'default-src' && Object.keys(d).length)) add('med', 'التوجيه ' + k + ' مش موجود', 6);
      else if (!d[k]) add('med', 'التوجيه ' + k + ' مش موجود', 6);
    });
    var scriptSrc = d['script-src'] || d['default-src'] || [];
    if (scriptSrc.indexOf("'unsafe-inline'") >= 0) add('high', "script-src فيها 'unsafe-inline' — بيفتح باب XSS", 25);
    if (scriptSrc.indexOf("'unsafe-eval'") >= 0) add('high', "script-src فيها 'unsafe-eval'", 18);
    if (scriptSrc.indexOf('*') >= 0) add('high', 'script-src بتسمح بأي مصدر (*)', 25);
    if (scriptSrc.some(function (s) { return /^https?:$/.test(s) || /^\*\./.test(s); })) add('med', 'مصادر مفتوحة بوايلد كارد في script-src', 10);
    if (scriptSrc.indexOf("'strict-dynamic'") >= 0) out.issues.push({ sev: 'info', msg: "'strict-dynamic' موجود — بيقلل خطورة unsafe-inline في المتصفحات الحديثة" });
    if (scriptSrc.some(function (s) { return /^'nonce-/.test(s) || /^'sha(256|384|512)-/.test(s); })) out.issues.push({ sev: 'info', msg: 'السياسة بتستخدم nonce/hash — ده الأسلوب القوي' });
    if (d['object-src'] && d['object-src'].indexOf("'none'") >= 0) out.issues.push({ sev: 'info', msg: "object-src 'none' ✓" });
    if (d['base-uri'] && d['base-uri'].indexOf("'none'") >= 0) out.issues.push({ sev: 'info', msg: "base-uri 'none' ✓" });
    if (d['frame-ancestors']) out.issues.push({ sev: 'info', msg: 'frame-ancestors: ' + d['frame-ancestors'].join(' ') });
    if (/report-uri|report-to/.test(policy || '')) out.issues.push({ sev: 'info', msg: 'التقارير متظبطة (report-uri/report-to)' });
    if (d['upgrade-insecure-requests']) out.issues.push({ sev: 'info', msg: 'upgrade-insecure-requests موجود ✓' });
    out.score = Math.max(0, Math.min(100, Math.round(out.score)));
    return out;
  };

  /* ---------- CORS ---------- */
  L.corsAudit = function (hdrs) {
    var acao = hdrs.get('access-control-allow-origin');
    var acac = hdrs.get('access-control-allow-credentials');
    var acam = hdrs.get('access-control-allow-methods');
    var acah = hdrs.get('access-control-allow-headers');
    var aceh = hdrs.get('access-control-expose-headers');
    var maxAge = hdrs.get('access-control-max-age');
    var out = { present: !!(acao || acac || acam), issues: [], score: 100, acao: acao, acac: acac };
    function add(sev, msg, pts) { out.issues.push({ sev: sev, msg: msg }); out.score -= pts; }
    if (!out.present) {
      out.notApplicable = true; out.score = null;
      add('info', 'مفيش هيدرات CORS في الرد — الطلب من دومين تاني هيفشل إلا لو الرد من نفس الأصل', 0);
      return out;
    }
    if (acao === '*') {
      if (/true/i.test(acac || '')) add('crit', 'allow-origin=* مع allow-credentials=true: المتصفح بيرفضها أصلًا، ولو اشتغلت فهي ثغرة كاملة', 45);
      else add('low', 'allow-origin=*: أي موقع يقدر يقرأ الرد — مقبول للمحتوى العام بس مش للبيانات', 12);
    }
    if (acao && acao !== '*' && /true/i.test(acac || '')) add('med', 'أصل واحد صريح مع credentials: اتأكد إن الأصل ده مقصود ومحمي', 6);
    if (acam && /\*/.test(acam)) add('med', 'allow-methods=*', 8);
    if (acah && /\*/.test(acah)) add('med', 'allow-headers=* — بيسمح بأي هيدر مخصص', 6);
    if (/true/i.test(acac || '') && !acao) add('high', 'credentials=true من غير allow-origin محدد', 15);
    if (!maxAge) add('info', 'مفيش max-age: المتصفح هيعمل preflight كل مرة', 0);
    if (aceh && /authorization|x-token|api-key/i.test(aceh)) add('info', 'بيسمح للكود يقرأ هيدرات حساسة: ' + aceh, 0);
    if (out.score < 0) out.score = 0;
    return out;
  };

  /* ---------- الكوكيز ---------- */
  L.cookieAudit = function (lines) {
    var out = { cookies: [], issues: [], score: 100 };
    var raw = String(lines || '').split(/\n+/).map(function (s) { return s.trim(); })
      .filter(function (s) { return s && /^set-cookie:/i.test(s) || (s.indexOf('=') > 0 && s.indexOf(';') > -1); });
    raw.forEach(function (line) {
      line = line.replace(/^set-cookie:\s*/i, '');
      var parts = line.split(';').map(function (p) { return p.trim(); });
      var nv = parts.shift() || '';
      var i = nv.indexOf('=');
      if (i < 1) return;
      var c = { name: nv.slice(0, i), value: nv.slice(i + 1), attrs: {}, flags: [], issues: [] };
      parts.forEach(function (p) {
        var j = p.indexOf('=');
        if (j > 0) c.attrs[p.slice(0, j).toLowerCase()] = p.slice(j + 1);
        else c.attrs[p.toLowerCase()] = true;
      });
      var hasSecure = !!c.attrs.secure, hasHttp = !!c.attrs.httponly;
      var ss = (c.attrs.samesite || '').toString().toLowerCase();
      if (!hasSecure) c.issues.push({ sev: 'high', msg: 'مفيش Secure — الكوكي ممكن تتبعت على HTTP' });
      if (!hasHttp) c.issues.push({ sev: 'high', msg: 'مفيش HttpOnly — جافاسكربت تقدر تقراها (XSS بيسرقها)' });
      if (!ss) c.issues.push({ sev: 'med', msg: 'مفيش SameSite — حماية CSRF أضعف' });
      else if (ss === 'none' && !hasSecure) c.issues.push({ sev: 'crit', msg: 'SameSite=None من غير Secure — المتصفح بيرفضها' });
      if (/^__host-/i.test(c.name) && (c.attrs.domain || (c.attrs.path && c.attrs.path !== '/')))
        c.issues.push({ sev: 'high', msg: '__Host- لازم تكون من غير Domain وPath=/' });
      if (/^__secure-/i.test(c.name) && !hasSecure) c.issues.push({ sev: 'high', msg: '__Secure- لازم Secure' });
      if (c.attrs.expires || c.attrs['max-age']) {
        var ma = parseInt(c.attrs['max-age'], 10);
        if (!isNaN(ma) && ma > 31536000) c.issues.push({ sev: 'low', msg: 'عمر الكوكي سنة أو أكثر (' + ma + ' ثانية)' });
        c.persistent = true;
      } else c.session = true;
      if (/^(sess|session|sid|auth|token|jwt|connect\.sid|phpsessid)/i.test(c.name) && c.session === false)
        c.issues.push({ sev: 'low', msg: 'كوكي جلسة بعمر طويل' });
      out.cookies.push(c);
      out.issues = out.issues.concat(c.issues.map(function (x) { return { sev: x.sev, msg: c.name + ': ' + x.msg }; }));
      out.score -= (c.issues.filter(function (x) { return x.sev === 'crit'; }).length * 25 +
        c.issues.filter(function (x) { return x.sev === 'high'; }).length * 15 +
        c.issues.filter(function (x) { return x.sev === 'med'; }).length * 8 +
        c.issues.filter(function (x) { return x.sev === 'low'; }).length * 3);
    });
    if (!out.cookies.length) { out.issues.push({ sev: 'info', msg: 'مفيش سطور Set-Cookie في اللي اتلصق' }); }
    out.score = Math.max(0, Math.min(100, out.score));
    return out;
  };

  /* ---------- سلسلة إعادة التوجيه ---------- */
  L.redirectParse = function (text) {
    var t = String(text || '');
    var hops = [];
    var blocks = t.split(/\n(?=HTTP\/)/);
    blocks.forEach(function (b) {
      var m = b.match(/^HTTP\/[\d.]+\s+(\d{3})[ \t]*([^\r\n]*)/);
      if (!m) return;
      var loc = (b.match(/^location:[ \t]*(\S+)/im) || [])[1] || '';
      var srv = (b.match(/^server:[ \t]*([^\r\n]+)/im) || [])[1] || '';
      hops.push({ code: parseInt(m[1], 10), reason: m[2].trim(), location: loc, server: srv.trim() });
    });
    if (!hops.length) {
      var codes = t.match(/\b(30[1-8])\b/g) || [];
      codes.forEach(function (c) { hops.push({ code: parseInt(c, 10), reason: '', location: '' }); });
    }
    var issues = [];
    hops.forEach(function (h, i) {
      if ([301, 302, 303, 307, 308].indexOf(h.code) < 0) return;
      if (!h.location) issues.push({ sev: 'med', msg: 'الخطوة ' + (i + 1) + ' رد ' + h.code + ' من غير Location' });
      if (h.location && /^http:/i.test(h.location)) issues.push({ sev: 'high', msg: 'الخطوة ' + (i + 1) + ' بتحوّل لـ HTTP غير مشفّر: ' + h.location });
      if (h.code === 302 || h.code === 307) issues.push({ sev: 'low', msg: 'الخطوة ' + (i + 1) + ' رد مؤقت (' + h.code + ') — مش مناسب لتحويل دائم' });
    });
    if (hops.length > 5) issues.push({ sev: 'med', msg: 'السلسلة طويلة (' + hops.length + ' خطوة) — بتضيع وقت وبتزود احتمال الحلقات' });
    var seen = {}, loop = false;
    hops.forEach(function (h) { if (h.location) { if (seen[h.location]) loop = true; seen[h.location] = 1; } });
    if (loop) issues.push({ sev: 'crit', msg: 'فيه تكرار في الوجهات — احتمال حلقة تحويل' });
    return { hops: hops, issues: issues };
  };

  /* ---------- كشف التقنيات ---------- */
  L.techDetect = function (hdrs, extra) {
    var hits = [];
    var srv = hdrs.get('server'), pow = hdrs.get('x-powered-by'), via = hdrs.get('via');
    function hit(name, why, conf) { hits.push({ name: name, why: why, conf: conf || 'مؤكد' }); }
    if (srv) {
      if (/cloudflare/i.test(srv)) hit('Cloudflare', 'Server: ' + srv);
      else if (/nginx/i.test(srv)) hit('Nginx', 'Server: ' + srv);
      else if (/apache/i.test(srv)) hit('Apache', 'Server: ' + srv);
      else if (/iis|microsoft-httpapi/i.test(srv)) hit('Microsoft IIS', 'Server: ' + srv);
      else if (/litespeed/i.test(srv)) hit('LiteSpeed', 'Server: ' + srv);
      else if (/envoy/i.test(srv)) hit('Envoy', 'Server: ' + srv);
      else if (/caddy/i.test(srv)) hit('Caddy', 'Server: ' + srv);
      else if (/openresty/i.test(srv)) hit('OpenResty', 'Server: ' + srv);
      else if (/gws|gse/i.test(srv)) hit('Google Web Server', 'Server: ' + srv);
      else hit('سيرفر: ' + srv, 'Server header');
    }
    if (pow) {
      if (/php/i.test(pow)) hit('PHP', 'X-Powered-By: ' + pow);
      if (/asp\.net/i.test(pow)) hit('ASP.NET', 'X-Powered-By: ' + pow);
      if (/express/i.test(pow)) hit('Node/Express', 'X-Powered-By: ' + pow);
      if (/next\.js/i.test(pow)) hit('Next.js', 'X-Powered-By: ' + pow);
      if (/servlet|jsp/i.test(pow)) hit('Java Servlet', 'X-Powered-By: ' + pow);
    }
    var xg = hdrs.get('x-generator'); if (xg) hit('X-Generator: ' + xg, 'x-generator');
    var xv = hdrs.get('x-vercel-id') || hdrs.get('x-vercel-cache'); if (xv) hit('Vercel', 'x-vercel-*');
    var nf = hdrs.get('x-nf-request-id'); if (nf) hit('Netlify', 'x-nf-request-id');
    var gh = hdrs.get('x-github-request-id'); if (gh) hit('GitHub', 'x-github-request-id');
    var amz = hdrs.get('x-amz-cf-id') || hdrs.get('x-amz-request-id'); if (amz) hit('Amazon CloudFront/S3', 'x-amz-*');
    var ak = hdrs.get('x-akamai-transformed') || hdrs.get('akamai-grn'); if (ak) hit('Akamai', 'x-akamai/akamai-grn');
    var fs = hdrs.get('x-fastly-request-id') || hdrs.get('fastly-debug-digest'); if (fs) hit('Fastly', 'x-fastly-*');
    var cf = hdrs.get('cf-ray') || hdrs.get('cf-cache-status'); if (cf) hit('Cloudflare', 'cf-ray/cf-cache-status');
    if (via && /varnish/i.test(via)) hit('Varnish', 'Via: ' + via);
    var setc = hdrs.all('set-cookie').join(' ');
    if (/PHPSESSID/i.test(setc)) hit('PHP', 'كوكي PHPSESSID');
    if (/JSESSIONID/i.test(setc)) hit('Java (Tomcat/Spring)', 'كوكي JSESSIONID');
    if (/ASP\.NET_SessionId/i.test(setc)) hit('ASP.NET', 'كوكي ASP.NET_SessionId');
    if (/laravel_session/i.test(setc)) hit('Laravel', 'كوكي laravel_session');
    if (/connect\.sid/i.test(setc)) hit('Node/Express', 'كوكي connect.sid');
    if (/_rails|_session_id/i.test(setc)) hit('Ruby on Rails', 'كوكي _rails/_session_id');
    if (/wp-|wordpress/i.test(setc)) hit('WordPress', 'كوكي WordPress');
    var csp = hdrs.get('content-security-policy');
    if (csp && /google-analytics|googletagmanager/i.test(csp)) hit('Google Analytics/Tag Manager', 'مصدر في CSP');
    if (csp && /fonts\.gstatic\.com|fonts\.googleapis\.com/i.test(csp)) hit('Google Fonts', 'مصدر في CSP');
    if (/shopify/i.test(setc) || hdrs.get('x-shopid')) hit('Shopify', 'كوكي/هيدر Shopify');
    if (hdrs.get('x-drupal-cache') || hdrs.get('x-drupal-dynamic-cache')) hit('Drupal', 'x-drupal-*');
    if (hdrs.get('x-pingback') && /wp-json|xmlrpc/i.test(hdrs.get('x-pingback'))) hit('WordPress', 'x-pingback');
    if (hdrs.get('x-hosted-by')) hit('X-Hosted-By: ' + hdrs.get('x-hosted-by'), 'x-hosted-by');
    if (hdrs.get('x-powered-by') === '' ) {}
    if (!hits.length) hits.push({ name: 'مفيش بصمة واضحة', why: 'الهيدرات مخفية أو السيرفر مخصص — ده في حد ذاته مؤشر على إعداد أمني جيد', conf: 'لا شيء' });
    var seen = {}, uniq = [];
    hits.forEach(function (h) { if (!seen[h.name]) { seen[h.name] = 1; uniq.push(h); } });
    return uniq;
  };
  L.techFromBody = function (html) {
    var hits = [];
    var h = String(html || '');
    function hit(n, w) { hits.push({ name: n, why: w, conf: 'محتمل (من المحتوى)' }); }
    var gen = h.match(/<meta[^>]+name=["']generator["'][^>]+content=["']([^"']+)/i);
    if (gen) {
      var gname = gen[1].trim().split(/[\s/]/)[0] || gen[1];
      hit(gname, 'meta generator: ' + gen[1].trim());
    }
    if (/__NEXT_DATA__/.test(h)) hit('Next.js', '__NEXT_DATA__');
    if (/data-reactroot|react(-dom)?[.@]/i.test(h)) hit('React', 'أثر React في HTML');
    if (/ng-version=|ng-app/i.test(h)) hit('Angular', 'ng-version');
    if (/vue(\.runtime)?(\.min)?\.js|data-v-[0-9a-f]{8}/i.test(h)) hit('Vue', 'أثر Vue');
    if (/wp-content|wp-includes/i.test(h)) hit('WordPress', 'wp-content');
    if (/svelte-[a-z0-9]{6}/i.test(h)) hit('Svelte', 'كلاسات svelte');
    if (/jquery/i.test(h)) hit('jQuery', 'jquery');
    if (/bootstrap(\.min)?\.css/i.test(h)) hit('Bootstrap', 'bootstrap css');
    if (/cdn\.shopify|Shopify\.theme/i.test(h)) hit('Shopify', 'Shopify.theme');
    return hits;
  };

  /* ---------- تحليل إيميل مشبوه ---------- */
  L.emailAuthParse = function (raw) {
    var H = L.parseHeaders(raw);
    var out = { from: H.get('from'), returnPath: H.get('return-path'), replyTo: H.get('reply-to'), subject: H.get('subject'),
      date: H.get('date'), messageId: H.get('message-id'), received: H.all('received'), auth: {}, issues: [], hops: [] };
    var ar = H.all('authentication-results').join(' ; ');
    ['spf', 'dkim', 'dmarc', 'arc'].forEach(function (k) {
      var m = ar.match(new RegExp(k + '\\s*=\\s*([a-z]+)', 'i'));
      out.auth[k] = m ? m[1].toLowerCase() : '';
    });
    var rcvd = H.all('received');
    rcvd.forEach(function (r) {
      var fromM = r.match(/from\s+([^\s;()]+)/i);
      var byM = r.match(/by\s+([^\s;()]+)/i);
      var ipM = r.match(/\[((?:\d{1,3}\.){3}\d{1,3}|[0-9a-f:]{4,})\]/i) || r.match(/\b((?:\d{1,3}\.){3}\d{1,3})\b/);
      var ipVal = ipM ? ipM[1] : '';
      if (/^\d{1,2}:\d{2}:\d{2}$/.test(ipVal)) ipVal = '';
      out.hops.push({ from: fromM ? fromM[1] : '', by: byM ? byM[1] : '', ip: ipVal, raw: r.length > 160 ? r.slice(0, 160) + '…' : r });
    });
    function domOf(s) { var m = String(s || '').match(/@([a-z0-9.-]+\.[a-z]{2,})/i); return m ? m[1].toLowerCase() : ''; }
    var fromDom = domOf(out.from), rpDom = domOf(out.returnPath), rtDom = domOf(out.replyTo);
    out.fromDom = fromDom; out.rpDom = rpDom; out.rtDom = rtDom;
    if (out.auth.spf === 'fail') out.issues.push({ sev: 'crit', msg: 'SPF فشل: السيرفر اللي بعت مش مصرّح له بالدومين' });
    else if (out.auth.spf === 'softfail') out.issues.push({ sev: 'high', msg: 'SPF softfail: مرسل مش مصرّح (غير مؤكد)' });
    else if (out.auth.spf === 'none') out.issues.push({ sev: 'med', msg: 'SPF=none: مفيش سياسة SPF على دومين المرسل' });
    if (out.auth.dkim === 'fail') out.issues.push({ sev: 'crit', msg: 'DKIM فشل: التوقيع مش سليم أو الرسالة اتعدلت' });
    else if (out.auth.dkim === 'none') out.issues.push({ sev: 'med', msg: 'DKIM=none: مفيش توقيع' });
    if (out.auth.dmarc === 'fail') out.issues.push({ sev: 'crit', msg: 'DMARC فشل: الرسالة بتنتحل الدومين (أو محاذاة غلط)' });
    else if (out.auth.dmarc === 'none') out.issues.push({ sev: 'med', msg: 'DMARC=none' });
    if (out.auth.spf === 'pass' && out.auth.dkim === 'pass' && out.auth.dmarc === 'pass')
      out.issues.push({ sev: 'info', msg: 'SPF وDKIM وDMARC كلهم pass — الرسالة متوافقة من ناحية المصادقة' });
    if (rpDom && fromDom && rpDom !== fromDom)
      out.issues.push({ sev: 'high', msg: 'Return-Path (' + rpDom + ') مختلف عن From (' + fromDom + ') — مؤشر انتحال أو إرسال بالنيابة' });
    if (rtDom && fromDom && rtDom !== fromDom)
      out.issues.push({ sev: 'high', msg: 'Reply-To (' + rtDom + ') مختلف عن From (' + fromDom + ') — الرد هيروح لدومين تاني' });
    if (!out.replyTo) out.issues.push({ sev: 'info', msg: 'مفيش Reply-To — الرد هيروح لنفس المرسل' });
    if (out.hops.length > 6) out.issues.push({ sev: 'med', msg: 'سلسلة استلام طويلة (' + out.hops.length + ' قفزة) — راجع المسار' });
    var dn = (out.from || '').split('@')[0].replace(/[<>"]/g, '');
    if (/[أ-ي]/.test(dn) && !/[أ-ي]/.test(fromDom)) out.issues.push({ sev: 'low', msg: 'اسم العرض عربي والدومين أجنبي — شائع في التصيّد' });
    if (/paypal|microsoft|apple|google|amazon|bank|بنك|فودافون|etisalat|orange/i.test(out.from || '') && /[0-9]{4,}|-secure|verify/i.test(fromDom || ''))
      out.issues.push({ sev: 'high', msg: 'اسم براند في العنوان مع دومين غريب — نمط تصيّد شائع' });
    out.subjectRisk = /urgent|عاجل|verify|تأكيد|suspend|إيقاف|prize|جائزة|password|كلمة السر|invoice|فاتورة|refund/i.test(out.subject || '') ? 'عالية' : 'عادية';
    if (out.subjectRisk === 'عالية') out.issues.push({ sev: 'med', msg: 'الموضوع فيه كلمات إلحاح/تحفيز — نمط تصيّد شائع' });
    if (!out.messageId) out.issues.push({ sev: 'low', msg: 'مفيش Message-ID — رسالة غير قياسية' });
    return out;
  };

  root.MNL = L;
})(typeof window !== 'undefined' ? window : globalThis);
