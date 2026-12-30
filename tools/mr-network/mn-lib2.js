/* Mr Network License 1.0 — Copyright (c) 2026 Ahmed Hamdi (المهندس أحمد حمدي).
   ابتكار وتنفيذ المهندس أحمد حمدي — Mr Network Cybersecurity.
   منطق خالص ٢: شهادات X.509، JWT، الهاشات، TOTP، IPv6، كلمات المرور، المؤشرات. */
(function (root) {
  'use strict';
  var C = {};

  /* ---------- ASN.1 DER ---------- */
  function Reader(b, o) { this.b = b; this.o = o || 0; }
  Reader.prototype.tlv = function () {
    var b = this.b, o = this.o;
    if (o + 2 > b.length) throw new Error('DER قصير');
    var tag = b[o], len = b[o + 1], hl = 2;
    if (len & 0x80) {
      var n = len & 0x7f; len = 0;
      for (var i = 0; i < n; i++) len = (len << 8) | b[o + 2 + i];
      hl = 2 + n;
    }
    var start = o + hl, end = start + len;
    if (end > b.length) throw new Error('طول DER غير صحيح');
    this.o = end;
    return { tag: tag, cls: tag >> 6, cons: !!(tag & 0x20), num: tag & 0x1f, start: start, end: end, raw: b.subarray(start, end), head: o };
  };
  C.reader = function (bytes) { return new Reader(bytes); };
  function oidStr(bytes) {
    if (!bytes.length) return '';
    var first = bytes[0], out = [Math.floor(first / 40), first % 40], v = 0;
    for (var i = 1; i < bytes.length; i++) {
      v = (v << 7) | (bytes[i] & 0x7f);
      if (!(bytes[i] & 0x80)) { out.push(v); v = 0; }
    }
    return out.join('.');
  }
  function decodeStr(node) {
    var b = node.raw;
    switch (node.num) {
      case 12: case 19: case 20: case 22: case 26: return new TextDecoder('utf-8').decode(b);
      case 30: { var s = ''; for (var i = 0; i + 1 < b.length; i += 2) s += String.fromCharCode((b[i] << 8) | b[i + 1]); return s; }
      case 28: { var u = ''; for (var j = 0; j + 3 < b.length; j += 4) u += String.fromCharCode(((b[j] << 24) | (b[j + 1] << 16) | (b[j + 2] << 8) | b[j + 3]) >>> 0); return u; }
      default: return new TextDecoder('utf-8').decode(b);
    }
  }
  var NAME_OID = { '2.5.4.3': 'CN', '2.5.4.6': 'C', '2.5.4.7': 'L', '2.5.4.8': 'ST', '2.5.4.9': 'Street', '2.5.4.10': 'O', '2.5.4.11': 'OU', '1.2.840.113549.1.9.1': 'emailAddress', '2.5.4.5': 'serialNumber', '2.5.4.15': 'businessCategory', '1.3.6.1.4.1.311.60.2.1.3': 'jurisdictionC' };
  function parseName(node) {
    var out = [], r = new Reader(node.raw);
    while (r.o + 2 <= node.raw.length) {
      var set = r.tlv();
      var rs = new Reader(set.raw);
      while (rs.o + 2 <= set.raw.length) {
        var seq = rs.tlv(), q = new Reader(seq.raw);
        var oid = q.tlv(), val = q.tlv();
        out.push({ key: NAME_OID[oidStr(oid.raw)] || oidStr(oid.raw), value: decodeStr(val) });
      }
    }
    return out;
  }
  function parseTime(node) {
    var s = new TextDecoder('ascii').decode(node.raw);
    var y, mo, d, h, mi, se, rest;
    if (node.num === 23) {
      y = parseInt(s.slice(0, 2), 10); y = y < 50 ? 2000 + y : 1900 + y;
      mo = s.slice(2, 4); d = s.slice(4, 6); h = s.slice(6, 8); mi = s.slice(8, 10); se = s.slice(10, 12); rest = s.slice(12);
    } else {
      y = parseInt(s.slice(0, 4), 10); mo = s.slice(4, 6); d = s.slice(6, 8); h = s.slice(8, 10); mi = s.slice(10, 12); se = s.slice(12, 14); rest = s.slice(14);
    }
    var iso = y + '-' + mo + '-' + d + 'T' + h + ':' + mi + ':' + se + (rest.indexOf('Z') >= 0 ? 'Z' : '');
    var t = Date.parse(iso);
    return { iso: iso, date: new Date(isNaN(t) ? 0 : t), raw: s };
  }
  var SIG_OID = {
    '1.2.840.113549.1.1.5': 'SHA-1 مع RSA', '1.2.840.113549.1.1.11': 'SHA-256 مع RSA', '1.2.840.113549.1.1.12': 'SHA-384 مع RSA',
    '1.2.840.113549.1.1.13': 'SHA-512 مع RSA', '1.2.840.113549.1.1.10': 'RSASSA-PSS', '1.2.840.10045.4.3.2': 'ECDSA P-256 مع SHA-256',
    '1.2.840.10045.4.3.3': 'ECDSA P-384 مع SHA-384', '1.2.840.10045.4.3.4': 'ECDSA P-521 مع SHA-512',
    '1.3.101.112': 'Ed25519', '1.3.101.113': 'Ed448', '1.2.840.113549.1.1.4': 'MD5 مع RSA'
  };
  var KEY_OID = { '1.2.840.113549.1.1.1': 'RSA', '1.2.840.10045.2.1': 'EC', '1.3.101.112': 'Ed25519', '1.3.101.113': 'Ed448', '1.2.840.113549.1.1.10': 'RSASSA-PSS' };
  var EC_CURVE = { '1.2.840.10045.3.1.7': 'P-256 (prime256v1)', '1.3.132.0.34': 'P-384', '1.3.132.0.35': 'P-521', '1.3.132.0.10': 'secp256k1' };

  C.parseCert = function (der) {
    var b = der instanceof Uint8Array ? der : new Uint8Array(der);
    var cert = new Reader(b).tlv();
    if (cert.num !== 16) throw new Error('الملف مش شهادة X.509');
    var top = new Reader(cert.raw);
    var tbs = top.tlv();
    var sigAlg = top.tlv();
    var sigVal = top.tlv();
    var out = { version: 1, serial: '', issuer: [], subject: [], sans: [], sigAlg: '', sigBits: sigVal.raw.length * 8,
      keyType: '', keyBits: null, curve: '', isCA: false, keyUsage: [], extKeyUsage: [], der: b };
    var t = new Reader(tbs.raw);
    var first = t.tlv();
    if (first.cls === 2 && first.num === 0) { // [0] version
      out.version = first.raw[0] + 1;
      first = t.tlv();
    }
    out.serial = Array.prototype.map.call(first.raw, function (x) { return x.toString(16).padStart(2, '0'); }).join('');
    var alg2 = t.tlv();
    out.sigAlgOid = oidStr(new Reader(alg2.raw).tlv().raw);
    out.sigAlg = SIG_OID[out.sigAlgOid] || out.sigAlgOid;
    out.issuer = parseName(t.tlv());
    var validity = t.tlv();
    var vr = new Reader(validity.raw);
    out.notBefore = parseTime(vr.tlv());
    out.notAfter = parseTime(vr.tlv());
    out.subject = parseName(t.tlv());
    var spki = t.tlv();
    var sr = new Reader(spki.raw);
    var kAlg = sr.tlv();
    var kOid = oidStr(new Reader(kAlg.raw).tlv().raw);
    out.keyType = KEY_OID[kOid] || kOid;
    var kAlgR = new Reader(kAlg.raw); kAlgR.tlv();
    if (kAlgR.o < kAlg.raw.length) {
      var curveNode = kAlgR.tlv();
      if (curveNode.num === 6) out.curve = EC_CURVE[oidStr(curveNode.raw)] || oidStr(curveNode.raw);
    }
    var bitStr = sr.tlv();
    out.keyBytes = bitStr.raw.length;
    if (out.keyType === 'RSA') {
      try {
        var rsa = new Reader(bitStr.raw.subarray(1)).tlv();
        var rr = new Reader(rsa.raw);
        var mod = rr.tlv();
        var bits = (mod.raw.length - 1) * 8;
        var lead = mod.raw[0]; while (lead) { bits++; lead = lead << 1 & 0xff; }
        out.keyBits = bits;
      } catch (e) { out.keyBits = null; }
    } else if (out.keyType === 'EC') {
      out.keyBits = out.curve.indexOf('P-256') >= 0 ? 256 : out.curve.indexOf('P-384') >= 0 ? 384 : out.curve.indexOf('P-521') >= 0 ? 521 : null;
    } else if (out.keyType === 'Ed25519') out.keyBits = 256;
    // extensions
    if (t.o < tbs.raw.length) {
      var extWrap = t.tlv();
      if (extWrap.cls === 2 && extWrap.num === 3) {
        var list = new Reader(extWrap.raw).tlv();
        var er = new Reader(list.raw);
        while (er.o + 2 <= list.raw.length) {
          try {
            var ext = er.tlv();
            var xr = new Reader(ext.raw);
            var nodes = [];
            while (xr.o + 2 <= ext.raw.length) nodes.push(xr.tlv());
            if (nodes.length < 2) continue;
            var oid = oidStr(nodes[0].raw);
            var valNode = nodes[nodes.length - 1];
            if (oid === '2.5.29.17') {
              var names = new Reader(valNode.raw).tlv();
              var nr = new Reader(names.raw);
              while (nr.o + 2 <= names.raw.length) {
                var gn = nr.tlv();
                if (gn.num === 2) out.sans.push({ type: 'DNS', value: new TextDecoder('ascii').decode(gn.raw) });
                else if (gn.num === 7) out.sans.push({ type: 'IP', value: Array.prototype.join.call(gn.raw, '.') });
                else if (gn.num === 1) out.sans.push({ type: 'email', value: new TextDecoder('ascii').decode(gn.raw) });
                else if (gn.num === 6) out.sans.push({ type: 'URI', value: new TextDecoder('ascii').decode(gn.raw) });
              }
            } else if (oid === '2.5.29.19') {
              var bc = new Reader(valNode.raw).tlv();
              var br = new Reader(bc.raw);
              if (br.o + 2 <= bc.raw.length) { var ca = br.tlv(); out.isCA = !!(ca.raw[0] & 0x80); }
            } else if (oid === '2.5.29.15') {
              var ku = new Reader(valNode.raw).tlv();
              var bit = ku.raw.length > 1 ? ku.raw[1] : 0;
              var names2 = ['digitalSignature', 'nonRepudiation', 'keyEncipherment', 'dataEncipherment', 'keyAgreement', 'keyCertSign', 'cRLSign', 'encipherOnly', 'decipherOnly'];
              for (var i2 = 0; i2 < 9; i2++) if (bit & (0x80 >> i2)) out.keyUsage.push(names2[i2]);
            } else if (oid === '2.5.29.37') {
              var eku = new Reader(valNode.raw).tlv();
              var e2 = new Reader(eku.raw);
              while (e2.o + 2 <= eku.raw.length) {
                var o2 = oidStr(e2.tlv().raw);
                out.extKeyUsage.push(o2 === '1.3.6.1.5.5.7.3.1' ? 'serverAuth' : o2 === '1.3.6.1.5.5.7.3.2' ? 'clientAuth' : o2 === '1.3.6.1.5.5.7.3.3' ? 'codeSigning' : o2 === '1.3.6.1.5.5.7.3.8' ? 'timeStamping' : o2);
              }
            } else if (oid === '1.3.6.1.4.1.11129.2.4.2') out.hasSCT = true;
          } catch (e) {}
        }
      }
    }
    var cn = (out.subject.filter(function (p) { return p.key === 'CN'; })[0] || {}).value || '';
    out.cn = cn;
    out.issuerCN = (out.issuer.filter(function (p) { return p.key === 'CN'; })[0] || {}).value || '';
    out.issuerO = (out.issuer.filter(function (p) { return p.key === 'O'; })[0] || {}).value || '';
    var days = Math.floor((out.notAfter.date - Date.now()) / 86400000);
    out.daysLeft = days;
    out.expired = days < 0;
    return out;
  };

  C.parsePEM = function (text) {
    var out = [], re = /-----BEGIN ([A-Z0-9 ]+)-----([\s\S]*?)-----END \1-----/g, m;
    while ((m = re.exec(String(text || '')))) {
      var label = m[1].trim();
      var body = m[2].replace(/[^A-Za-z0-9+/=]/g, '');
      var raw;
      try { raw = atob(body); } catch (e) { continue; }
      var bytes = new Uint8Array(raw.length);
      for (var i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
      out.push({ label: label, der: bytes });
    }
    return out;
  };
  C.certFindings = function (c) {
    var f = [];
    if (c.expired) f.push({ sev: 'crit', msg: 'الشهادة منتهية من ' + Math.abs(c.daysLeft) + ' يوم' });
    else if (c.daysLeft < 15) f.push({ sev: 'high', msg: 'باقي ' + c.daysLeft + ' يوم على الانتهاء — جددها' });
    else if (c.daysLeft < 30) f.push({ sev: 'med', msg: 'باقي ' + c.daysLeft + ' يوم على الانتهاء' });
    if (/SHA-1|MD5/i.test(c.sigAlg)) f.push({ sev: 'crit', msg: 'التوقيع بـ ' + c.sigAlg + ' — خوارزمية مكسورة ومرفوضة' });
    if (c.keyType === 'RSA' && c.keyBits && c.keyBits < 2048) f.push({ sev: 'high', msg: 'مفتاح RSA ' + c.keyBits + ' بت — أقل من 2048' });
    if (c.keyType === 'EC' && c.curve && /secp256k1/.test(c.curve)) f.push({ sev: 'low', msg: 'منحنى secp256k1 مش شائع في TLS العام' });
    if (c.version < 3) f.push({ sev: 'high', msg: 'إصدار الشهادة v' + c.version + ' — لازم v3' });
    if (!c.sans.length && c.cn) f.push({ sev: 'med', msg: 'مفيش Subject Alternative Name — المتصفحات بتعتمد على SAN' });
    if (c.sans.length > 100) f.push({ sev: 'info', msg: 'عدد أسماء كبير (' + c.sans.length + ') — شهادة متعددة النطاقات' });
    if (!c.hasSCT) f.push({ sev: 'info', msg: 'مفيش Signed Certificate Timestamp (SCT) — الشهادة مش مسجّلة في Certificate Transparency' });
    if (c.keyUsage.length && c.keyUsage.indexOf('digitalSignature') < 0 && c.keyUsage.indexOf('keyEncipherment') < 0)
      f.push({ sev: 'med', msg: 'KeyUsage مش بيتضمن استخدام مناسب لـ TLS: ' + c.keyUsage.join(', ') });
    return f;
  };
  C.fingerprints = async function (der) {
    var algos = ['SHA-256', 'SHA-1', 'SHA-512'];
    var out = {};
    for (var i = 0; i < algos.length; i++) {
      try {
        var d = await crypto.subtle.digest(algos[i], der);
        out[algos[i]] = Array.prototype.map.call(new Uint8Array(d), function (x) { return x.toString(16).padStart(2, '0'); }).join('');
      } catch (e) { out[algos[i]] = ''; }
    }
    return out;
  };

  /* ---------- JWT ---------- */
  C.jwtDecode = function (token) {
    var parts = String(token || '').trim().split('.');
    if (parts.length < 2) throw new Error('التوكن مش JWT (لازم نقطتين على الأقل)');
    function dec(seg) {
      var s = seg.replace(/-/g, '+').replace(/_/g, '/');
      while (s.length % 4) s += '=';
      var raw = atob(s);
      var bytes = new Uint8Array(raw.length);
      for (var i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
      return JSON.parse(new TextDecoder('utf-8').decode(bytes));
    }
    var head = dec(parts[0]), body = dec(parts[1]);
    return { header: head, payload: body, signature: parts[2] || '', parts: parts };
  };
  C.jwtFindings = function (j) {
    var f = [], now = Math.floor(Date.now() / 1000), p = j.payload || {}, h = j.header || {};
    if (/^none$/i.test(h.alg || '')) f.push({ sev: 'crit', msg: 'alg=none: التوكن غير موقّع — أي حد يقدر يزوّره' });
    if (/^HS/i.test(h.alg || '')) f.push({ sev: 'info', msg: 'توقيع HMAC (' + h.alg + ') — المفتاح السري لازم يكون قوي ومخفي' });
    if (p.exp == null) f.push({ sev: 'high', msg: 'مفيش exp: التوكن مش بينتهي' });
    else if (p.exp < now) f.push({ sev: 'high', msg: 'التوكن منتهي من ' + C.humanDur(now - p.exp) });
    else f.push({ sev: 'ok', msg: 'صالح لسه ' + C.humanDur(p.exp - now) });
    if (p.nbf && p.nbf > now + 60) f.push({ sev: 'med', msg: 'nbf في المستقبل — التوكن مش نشط قبل ' + new Date(p.nbf * 1000).toISOString() });
    if (p.iat && p.iat > now + 300) f.push({ sev: 'med', msg: 'iat في المستقبل — ساعة المُصدر مش مضبوطة' });
    if (p.exp && p.iat && p.exp - p.iat > 86400 * 30) f.push({ sev: 'med', msg: 'مدة صلاحية طويلة جدًا (' + Math.round((p.exp - p.iat) / 86400) + ' يوم)' });
    if (p.aud == null) f.push({ sev: 'med', msg: 'مفيش aud: أي خدمة تقدر تقبل التوكن' });
    if (p.iss == null) f.push({ sev: 'low', msg: 'مفيش iss' });
    if (p.jti == null) f.push({ sev: 'info', msg: 'مفيش jti: صعب إلغاء التوكن قبل انتهائه' });
    if (h.typ && h.typ !== 'JWT') f.push({ sev: 'low', msg: 'typ=' + h.typ });
    if (h.jku || h.jwk) f.push({ sev: 'high', msg: 'التوكن بيحدد مصدر المفتاح (jku/jwk) — خطر توجيه المفتاح' });
    return f;
  };
  C.humanDur = function (sec) {
    sec = Math.abs(Math.round(sec));
    if (sec < 60) return sec + ' ثانية';
    if (sec < 3600) return Math.round(sec / 60) + ' دقيقة';
    if (sec < 86400) return (sec / 3600).toFixed(1) + ' ساعة';
    return (sec / 86400).toFixed(1) + ' يوم';
  };
  C.jwtVerifyHMAC = async function (token, secret, alg) {
    var parts = token.split('.');
    var data = new TextEncoder().encode(parts[0] + '.' + parts[1]);
    var map = { HS256: 'SHA-256', HS384: 'SHA-384', HS512: 'SHA-512' };
    var hash = map[alg] || 'SHA-256';
    var key = await crypto.subtle.importKey('raw', new TextEncoder().encode(secret), { name: 'HMAC', hash: hash }, false, ['sign']);
    var sig = new Uint8Array(await crypto.subtle.sign('HMAC', key, data));
    var b64 = btoa(String.fromCharCode.apply(null, sig)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
    var given = (parts[2] || '').replace(/=+$/, '');
    var same = given.length === b64.length && given.split('').every(function (c, i) { return c === b64[i]; });
    return { ok: same, expected: b64, given: given, alg: alg, hash: hash };
  };

  /* ---------- الهاشات ---------- */
  C.hashIdentify = function (h) {
    var s = String(h || '').trim();
    if (/^[a-f0-9]{32}$/i.test(s)) return { name: 'MD5 / NTLM / LM', bits: 128, note: '32 حرف هيكس — غالبًا MD5 أو NTLM' };
    if (/^[a-f0-9]{40}$/i.test(s)) return { name: 'SHA-1 / MySQL5 / RIPEMD-160', bits: 160, note: '40 حرف — غالبًا SHA-1' };
    if (/^[a-f0-9]{56}$/i.test(s)) return { name: 'SHA-224 / SHA3-224', bits: 224, note: '56 حرف' };
    if (/^[a-f0-9]{64}$/i.test(s)) return { name: 'SHA-256 / SHA3-256', bits: 256, note: '64 حرف — الأشهر في التحقق من الملفات' };
    if (/^[a-f0-9]{96}$/i.test(s)) return { name: 'SHA-384 / SHA3-384', bits: 384, note: '96 حرف' };
    if (/^[a-f0-9]{128}$/i.test(s)) return { name: 'SHA-512 / SHA3-512 / Whirlpool', bits: 512, note: '128 حرف' };
    if (/^\$2[aby]\$/.test(s)) return { name: 'bcrypt', bits: null, note: 'بادئة $2a/$2b/$2y — كلمة سر مجزّأة' };
    if (/^\$argon2/.test(s)) return { name: 'Argon2', bits: null, note: 'تجزئة كلمات مرور حديثة' };
    if (/^\$6\$/.test(s)) return { name: 'SHA-512 crypt', bits: null, note: 'صيغة لينكس /etc/shadow' };
    if (/^\$5\$/.test(s)) return { name: 'SHA-256 crypt', bits: null, note: 'صيغة لينكس /etc/shadow' };
    if (/^\$1\$/.test(s)) return { name: 'MD5 crypt', bits: null, note: 'قديمة وضعيفة' };
    if (/^[A-Za-z0-9+/]{27}=$/.test(s)) return { name: 'bcrypt-like base64 (22 حرف)', bits: null, note: 'ممكن bcrypt أو salt' };
    if (/^[a-f0-9]{16}$/i.test(s)) return { name: 'CRC-64 / نصف MD5', bits: 64, note: '16 حرف — مش هاش تشفيري' };
    return { name: 'غير معروف', bits: null, note: 'الطول ' + s.length + ' — مش مطابق لأي صيغة معروفة' };
  };
  C.digest = async function (algo, bytes) {
    var d = await crypto.subtle.digest(algo, bytes);
    return Array.prototype.map.call(new Uint8Array(d), function (x) { return x.toString(16).padStart(2, '0'); }).join('');
  };
  C.hmac = async function (algo, keyText, bytes) {
    var key = await crypto.subtle.importKey('raw', new TextEncoder().encode(keyText), { name: 'HMAC', hash: algo }, false, ['sign']);
    var s = await crypto.subtle.sign('HMAC', key, bytes);
    return Array.prototype.map.call(new Uint8Array(s), function (x) { return x.toString(16).padStart(2, '0'); }).join('');
  };

  /* ---------- TOTP ---------- */
  C.b32decode = function (s) {
    var map = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';
    s = String(s || '').toUpperCase().replace(/[^A-Z2-7]/g, '').replace(/=+$/, '');
    var bits = 0, val = 0, out = [];
    for (var i = 0; i < s.length; i++) {
      val = (val << 5) | map.indexOf(s[i]); bits += 5;
      if (bits >= 8) { out.push((val >>> (bits - 8)) & 0xff); bits -= 8; }
    }
    return new Uint8Array(out);
  };
  C.totp = async function (secret, opts) {
    opts = opts || {};
    var period = opts.period || 30, digits = opts.digits || 6, algo = opts.algo || 'SHA-1';
    var counter = Math.floor((opts.at || Date.now()) / 1000 / period);
    var buf = new ArrayBuffer(8), view = new DataView(buf);
    view.setUint32(0, Math.floor(counter / 4294967296));
    view.setUint32(4, counter % 4294967296);
    var key = await crypto.subtle.importKey('raw', C.b32decode(secret), { name: 'HMAC', hash: algo }, false, ['sign']);
    var sig = new Uint8Array(await crypto.subtle.sign('HMAC', key, buf));
    var off = sig[sig.length - 1] & 0x0f;
    var code = ((sig[off] & 0x7f) << 24) | (sig[off + 1] << 16) | (sig[off + 2] << 8) | sig[off + 3];
    var str = String(code % Math.pow(10, digits)).padStart(digits, '0');
    var remain = period - Math.floor((opts.at || Date.now()) / 1000) % period;
    return { code: str, remain: remain, counter: counter, digits: digits, period: period, algo: algo };
  };
  C.hotp = async function (secret, counter, opts) {
    opts = opts || {};
    var digits = opts.digits || 6, algo = opts.algo || 'SHA-1';
    var buf = new ArrayBuffer(8), view = new DataView(buf);
    view.setUint32(0, Math.floor(counter / 4294967296));
    view.setUint32(4, counter % 4294967296);
    var key = await crypto.subtle.importKey('raw', C.b32decode(secret), { name: 'HMAC', hash: algo }, false, ['sign']);
    var sig = new Uint8Array(await crypto.subtle.sign('HMAC', key, buf));
    var off = sig[sig.length - 1] & 0x0f;
    var code = ((sig[off] & 0x7f) << 24) | (sig[off + 1] << 16) | (sig[off + 2] << 8) | sig[off + 3];
    return String(code % Math.pow(10, digits)).padStart(digits, '0');
  };

  /* ---------- IPv6 ---------- */
  C.ipv6Parse = function (addr) {
    var a = String(addr || '').trim().replace(/^\[|\]$/g, '').split('/')[0];
    if (!/^[0-9a-f:.]+$/i.test(a) || a.indexOf(':') < 0) throw new Error('مش عنوان IPv6 صالح');
    var parts = a.split('::');
    if (parts.length > 2) throw new Error('فيه أكثر من :: واحدة');
    function groups(seg) { return seg ? seg.split(':') : []; }
    var head = groups(parts[0]), tail = parts.length === 2 ? groups(parts[1]) : [];
    var out = [];
    var expandLast = function (arr) {
      var last = arr[arr.length - 1];
      if (last && last.indexOf('.') > 0) {
        var v4 = last.split('.').map(Number);
        arr = arr.slice(0, -1).concat([((v4[0] << 8) | v4[1]).toString(16), ((v4[2] << 8) | v4[3]).toString(16)]);
      }
      return arr;
    };
    head = expandLast(head); tail = expandLast(tail);
    var fill = 8 - head.length - tail.length;
    if (parts.length === 2 && fill < 0) throw new Error('عدد المجموعات أكبر من 8');
    out = head.concat(parts.length === 2 ? new Array(fill).fill('0') : [], tail);
    if (out.length !== 8) throw new Error('عدد المجموعات ' + out.length + ' مش 8');
    var words = out.map(function (g) { return parseInt(g || '0', 16); });
    words.forEach(function (w, i) { if (isNaN(w) || w < 0 || w > 0xffff) throw new Error('مجموعة غير صالحة في الموضع ' + i); });
    var full = words.map(function (w) { return w.toString(16).padStart(4, '0'); }).join(':');
    // compress
    var best = { i: -1, len: 0 }, cur = { i: -1, len: 0 };
    words.forEach(function (w, i) {
      if (w === 0) { if (cur.i < 0) cur = { i: i, len: 0 }; cur.len++; if (cur.len > best.len) best = { i: cur.i, len: cur.len }; }
      else cur = { i: -1, len: 0 };
    });
    var compressed;
    if (best.len > 1) {
      var h = words.slice(0, best.i).map(function (w) { return w.toString(16); }).join(':');
      var t2 = words.slice(best.i + best.len).map(function (w) { return w.toString(16); }).join(':');
      compressed = h + '::' + t2;
      if (!h && !t2) compressed = '::';
    } else compressed = words.map(function (w) { return w.toString(16); }).join(':');
    var first = words[0], type;
    if (full === '0000:0000:0000:0000:0000:0000:0000:0001') type = 'loopback (::1)';
    else if (full === '0000:0000:0000:0000:0000:0000:0000:0000') type = 'unspecified (::)';
    else if ((first & 0xfe00) === 0xfc00) type = 'Unique Local (fc00::/7) — داخلي فقط';
    else if ((first & 0xffc0) === 0xfe80) type = 'Link-Local (fe80::/10) — الشبكة المحلية';
    else if ((first & 0xff00) === 0xff00) type = 'Multicast (ff00::/8)';
    else if ((first & 0xe000) === 0x2000) type = 'Global Unicast (2000::/3) — عنوان إنترنت عام';
    else if (first === 0x0064 && words[1] === 0xff9b) type = 'IPv4-mapped/translated (64:ff9b::/96)';
    else type = 'نطاق خاص/محجوز';
    var mapped = null;
    if (full.indexOf('0000:0000:0000:0000:0000:ffff:') === 0) {
      mapped = [words[6] >> 8, words[6] & 0xff, words[7] >> 8, words[7] & 0xff].join('.');
    }
    var prefix = parseInt(String(addr).split('/')[1] || '64', 10);
    var bits = full.replace(/:/g, '').split('').map(function (c) { return parseInt(c, 16).toString(2).padStart(4, '0'); }).join('');
    var netBits = bits.slice(0, prefix).padEnd(128, '0');
    var netWords = [];
    for (var i3 = 0; i3 < 8; i3++) netWords.push(parseInt(netBits.slice(i3 * 16, i3 * 16 + 16), 2));
    var network = netWords.map(function (w) { return w.toString(16); }).join(':');
    var hostBits = 128 - prefix;
    return { input: a, full: full, compressed: compressed, type: type, prefix: prefix, network: network + '/' + prefix,
      hostBits: hostBits, hosts: hostBits >= 64 ? (BigInt(2) ** BigInt(hostBits)).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',') : Math.pow(2, hostBits).toLocaleString('en-US'),
      reverse: full.replace(/:/g, '').split('').reverse().join('') + '.ip6.arpa', mapped: mapped,
      groups: words.map(function (w) { return w.toString(16); }), isPrivate: /Link-Local|Unique Local|loopback|unspecified/.test(type) };
  };

  /* ---------- كلمات المرور ---------- */
  var COMMON = ['password', '123456', '12345678', 'qwerty', '111111', '123123', 'abc123', 'password1', 'iloveyou', 'admin', 'welcome', 'monkey', 'dragon', 'football', 'letmein', 'master', 'sunshine', 'princess', 'qwerty123', '123456789', '1234567890', 'passw0rd', 'p@ssw0rd', 'ahmed', 'egypt', 'cairo', 'محمد', 'احمد', 'الله'];
  C.pwAnalyze = function (pw) {
    pw = String(pw || '');
    var n = pw.length, pools = 0, notes = [];
    var hasLower = /[a-z]/.test(pw), hasUpper = /[A-Z]/.test(pw), hasDigit = /[0-9]/.test(pw),
      hasSym = /[^A-Za-z0-9]/.test(pw), hasArabic = /[\u0600-\u06FF]/.test(pw), hasSpace = /\s/.test(pw);
    if (hasLower) pools += 26;
    if (hasUpper) pools += 26;
    if (hasDigit) pools += 10;
    if (hasSym) pools += 33;
    if (hasArabic) pools += 40;
    if (hasSpace) pools += 1;
    var entropy = n * Math.log2(Math.max(pools, 2));
    var issues = [];
    if (COMMON.indexOf(pw.toLowerCase()) >= 0) { issues.push({ sev: 'crit', msg: 'كلمة سر من قايمة الأشهر — بتتكسر في ثواني' }); entropy = Math.min(entropy, 12); }
    if (n < 8) issues.push({ sev: 'crit', msg: 'أقل من 8 حروف' });
    else if (n < 12) issues.push({ sev: 'med', msg: 'أقل من 12 حرف' });
    if (!hasUpper || !hasLower || !hasDigit) issues.push({ sev: 'low', msg: 'ناقص تنويع (حروف كبيرة/صغيرة/أرقام)' });
    if (!hasSym) issues.push({ sev: 'low', msg: 'مفيش رموز' });
    if (/^(.)\1+$/.test(pw)) issues.push({ sev: 'crit', msg: 'كلها حرف واحد متكرر' });
    if (/(.)\1{2,}/.test(pw)) issues.push({ sev: 'med', msg: 'فيه تكرار 3 مرات أو أكثر لنفس الحرف' });
    if (/(0123|1234|2345|3456|4567|5678|6789|abcd|bcde|cdef|qwert|asdf|zxcv|9876|5432)/i.test(pw)) issues.push({ sev: 'high', msg: 'فيه تتابع معروف (1234/qwert/asdf)' });
    if (/(19|20)\d{2}/.test(pw)) issues.push({ sev: 'med', msg: 'فيه سنة — نمط شائع جدًا' });
    if (/^[A-Z][a-z]+\d{1,4}[!@#.]?$/.test(pw)) issues.push({ sev: 'med', msg: 'نمط "اسم + أرقام + رمز" — بيتوقع بسهولة' });
    if (/\b(ahmed|mohamed|allah|egypt|cairo)\b/i.test(pw)) issues.push({ sev: 'high', msg: 'فيه اسم/كلمة شائعة عربية' });
    var guessesPerSec = [1e3, 1e6, 1e9, 1e12, 1e14];
    var labels = ['مهاجم عادي (1000/ث)', 'كراك GPU (مليون/ث)', 'مزرعة GPUs (مليار/ث)', 'عنقود ضخم (ترليون/ث)', 'نظريًا (100 ترليون/ث)'];
    var combos = Math.pow(pools || 2, n);
    var crack = guessesPerSec.map(function (g, i) {
      var sec = combos / 2 / g;
      return { label: labels[i], time: C.humanDur(Math.max(1, sec)), sec: sec };
    });
    var critN = issues.filter(function (x) { return x.sev === 'crit'; }).length;
    var highN = issues.filter(function (x) { return x.sev === 'high'; }).length;
    var medN = issues.filter(function (x) { return x.sev === 'med'; }).length;
    var lowN = issues.filter(function (x) { return x.sev === 'low'; }).length;
    var score = Math.round(entropy * 2.2) - critN * 30 - highN * 15 - medN * 8 - lowN * 3;
    if (highN) score = Math.min(score, 55);
    if (critN) score = Math.min(score, 20);
    if (n < 8) score = Math.min(score, 15);
    score = Math.max(0, Math.min(100, score));
    var strength = score >= 80 ? 'قوية جدًا' : score >= 60 ? 'قوية' : score >= 40 ? 'متوسطة' : score >= 20 ? 'ضعيفة' : 'ضعيفة جدًا';
    return { length: n, pools: pools, entropy: Math.round(entropy * 10) / 10, score: score, strength: strength,
      crack: crack, issues: issues, hasArabic: hasArabic, classes: { lower: hasLower, upper: hasUpper, digit: hasDigit, symbol: hasSym } };
  };

  /* ---------- مؤشرات الاختراق ---------- */
  C.extractIOCs = function (text) {
    var t = String(text || '');
    var found = { ipv4: [], ipv6: [], url: [], domain: [], email: [], hash: [], cve: [], path: [] };
    function push(k, v) { if (found[k].indexOf(v) < 0) found[k].push(v); }
    var reUrl = /\b(?:https?|ftp):\/\/[^\s<>"'`\)\]}]+/gi, m;
    while ((m = reUrl.exec(t))) push('url', m[0].replace(/[.,;:]+$/, ''));
    var reEmail = /\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b/g;
    while ((m = reEmail.exec(t))) push('email', m[0]);
    var reIp = /\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b/g;
    while ((m = reIp.exec(t))) push('ipv4', m[0]);
    var reIp6 = /\b(?:[0-9a-f]{1,4}:){2,7}[0-9a-f]{0,4}\b/gi;
    while ((m = reIp6.exec(t))) { if (m[0].indexOf('::') >= 0 || (m[0].match(/:/g) || []).length >= 4) push('ipv6', m[0]); }
    var reHash = /\b[a-f0-9]{64}\b|\b[a-f0-9]{40}\b|\b[a-f0-9]{32}\b/gi;
    while ((m = reHash.exec(t))) push('hash', m[0].toLowerCase());
    var reCve = /CVE-\d{4}-\d{4,7}/gi;
    while ((m = reCve.exec(t))) push('cve', m[0].toUpperCase());
    var reDom = /\b(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+(?:com|net|org|io|dev|app|info|biz|me|co|eg|sa|ae|uk|de|fr|ru|cn|xyz|top|site|online|shop|live|cloud|tech|store|link|click|support)\b/gi;
    while ((m = reDom.exec(t))) {
      var d = m[0].toLowerCase();
      if (found.url.some(function (u) { return u.toLowerCase().indexOf(d) >= 0; })) continue;
      push('domain', d);
    }
    var rePath = /(?:^|\s)(\/(?:[\w.-]+\/)*[\w.-]+\.(?:php|aspx?|jsp|cgi|html?))/g;
    while ((m = rePath.exec(t))) push('path', m[1]);
    var total = Object.keys(found).reduce(function (a, k) { return a + found[k].length; }, 0);
    return { found: found, total: total };
  };
  C.defang = function (s) {
    return String(s).replace(/\./g, '[.]').replace(/^http/i, 'hxxp').replace(/@/g, '[@]');
  };
  C.refang = function (s) {
    return String(s).replace(/\[\.\]/g, '.').replace(/hxxp/gi, 'http').replace(/\[@\]/g, '@');
  };
  C.iocVerdict = function (ioc, kind) {
    var t = String(ioc).toLowerCase(), v = [];
    if (kind === 'ipv4') {
      if (/^(10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|127\.|169\.254\.)/.test(t)) v.push('عنوان داخلي/محجوز — مش عنوان إنترنت عام');
      if (/^0\./.test(t)) v.push('شبكة 0.0.0.0/8');
      if (/^(2[2-5]\d)\./.test(t)) v.push('ضمن نطاق multicast/reserved');
    }
    if (kind === 'domain') {
      if (/\.(xyz|top|click|support|zip|mov|country|gq|tk|ml|cf|ga)$/.test(t)) v.push('امتداد معروف بكثرة إساءة الاستخدام');
      if (t.split('.').length > 4) v.push('عدد نقاط كبير — نطاق فرعي عميق مشبوه');
      if (/\d{4,}/.test(t)) v.push('أرقام في اسم النطاق — نمط نطاقات مؤقتة');
      if (/-{2,}/.test(t)) v.push('شرطتين متتاليتين');
      if (/^(xn--)/.test(t)) v.push('نطاق Punycode — راجع الحروف');
    }
    if (kind === 'url') {
      if (/@/.test(t.split('/')[2] || '')) v.push('فيه @ في الجزء الأول — خدعة إخفاء النطاق الحقيقي');
      if (t.length > 90) v.push('رابط طويل جدًا');
      if (/[%]{1}[0-9a-f]{2}/i.test(t)) v.push('فيه ترميز URL — ممكن يخفي محتوى');
      if (/(login|verify|secure|update|account|wallet|confirm|signin|password)/i.test(t)) v.push('كلمات تحفيز على تسجيل الدخول');
    }
    if (kind === 'hash' && /^[a-f0-9]{32}$/.test(t)) v.push('طول MD5 — ضعيف كإثبات سلامة');
    return v;
  };

  /* ---------- التشابه/الانتحال ---------- */
  C.typoVariants = function (domain) {
    domain = String(domain || '').trim().toLowerCase();
    var dot = domain.lastIndexOf('.');
    var name = dot > 0 ? domain.slice(0, dot) : domain, tld = dot > 0 ? domain.slice(dot + 1) : 'com';
    var out = [];
    function add(v, kind) { v = v.replace(/\s+/g, ''); if (v && v !== domain && out.indexOf(v) < 0) out.push(v); }
    var maps = { a: ['4', '@', 'e'], e: ['3', 'a'], i: ['1', 'l'], l: ['1', 'i'], o: ['0'], s: ['5', '$'], g: ['q', '9'], b: ['6'], t: ['7'], z: ['2'], m: ['rn', 'nn'], w: ['vv'], u: ['v'], n: ['m'], r: ['n'] };
    var letters = name.split('');
    letters.forEach(function (c, i) {
      if (maps[c]) maps[c].forEach(function (r) { add(name.slice(0, i) + r + name.slice(i + 1) + '.' + tld); });
    });
    for (var i = 0; i < letters.length - 1; i++) add(name.slice(0, i) + letters[i + 1] + letters[i] + name.slice(i + 2) + '.' + tld);
    if (letters.length > 4) for (var j = 1; j < letters.length - 1; j++) add(name.slice(0, j) + name.slice(j + 1) + '.' + tld);
    var kb = { q: 'wa', w: 'qe', e: 'wr', r: 'et', t: 'ry', y: 'tu', a: 'sz', s: 'ad', d: 'sf', f: 'dg', g: 'fh', h: 'gj', j: 'hk', k: 'jl', l: 'k' };
    letters.forEach(function (c, i) {
      if (kb[c]) kb[c].split('').forEach(function (r) { add(name.slice(0, i) + r + name.slice(i + 1) + '.' + tld); });
    });
    ['com', 'net', 'org', 'co', 'info', 'xyz', 'site', 'online', 'shop', 'live', 'app', 'top'].forEach(function (t2) { if (t2 !== tld) add(name + '.' + t2); });
    add(name + '-' + tld.replace('.', '') + '.' + tld);
    add(name + tld + '.' + tld);
    add('www-' + name + '.' + tld);
    add(name + '-login.' + tld);
    add(name + '-secure.' + tld);
    return out.slice(0, 64);
  };

  root.MNL2 = C;
})(typeof window !== 'undefined' ? window : globalThis);
