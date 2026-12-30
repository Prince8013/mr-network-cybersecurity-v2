/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  'use strict';
  var $ = MN.$, src = $('src'), dst = $('dst'), stats = $('stats');

  var RE = new RegExp([
    '(?:hxxps?|https?):\\/\\/[^\\s<>"\'`]+',
    '[a-z0-9._%+-]+@[a-z0-9.-]+\\.[a-z]{2,}',
    '\\b\\d{1,3}(?:\\.\\d{1,3}){3}(?::\\d{1,5})?\\b',
    '(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\\.)+[a-z]{2,}(?::\\d{1,5})?'
  ].join('|'), 'gi');

  function refang(s) {
    return String(s)
      .replace(/hxxp(s?):\/\//gi, 'http$1://')
      .replace(/\[\/\/\]|\[\:\/\/\]/g, '://')
      .replace(/\[\.\]|\(\.\)|\{\.\}|\[dot\]|\(dot\)/gi, '.')
      .replace(/\[:\]|\(:\)/g, ':')
      .replace(/\[@\]|\(@\)|\[at\]/gi, '@');
  }

  function defangToken(t, withAt) {
    var out = t
      .replace(/^http/i, function (m) { return m[0] === 'H' ? 'HXXP' : 'hxxp'; })
      .replace(/\./g, '[.]')
      .replace(/:/g, '[:]');
    if (withAt) out = out.replace(/@/g, '[@]');
    return out;
  }

  function mapTokens(text, fn) {
    var out = '', last = 0, m, re = new RegExp(RE.source, 'gi');
    while ((m = re.exec(text)) !== null) {
      out += text.slice(last, m.index) + fn(m[0]);
      last = m.index + m[0].length;
      if (m.index === re.lastIndex) re.lastIndex++;
    }
    return out + text.slice(last);
  }

  function classify(t) {
    if (/@/.test(t) && !/:\/\//.test(t)) return 'email';
    if (/^h?ttps?:\/\//i.test(t) || /:\/\//.test(t)) return 'url';
    if (/^\d{1,3}(\.\d{1,3}){3}(:\d+)?$/.test(t)) return 'ip';
    return 'domain';
  }

  function report(text, list) {
    var c = { url: 0, ip: 0, domain: 0, email: 0 };
    list.forEach(function (t) { c[classify(t)]++; });
    stats.className = 'mn-chip ' + (list.length ? 'ok' : '');
    stats.textContent = list.length
      ? (list.length + ' مؤشر: ' + c.url + ' لينك · ' + c.domain + ' نطاق · ' + c.ip + ' آيبي · ' + c.email + ' إيميل')
      : 'مفيش مؤشرات في النص';
    return c;
  }

  function doDefang() {
    var text = refang(src.value);
    var found = [];
    dst.value = mapTokens(text, function (t) { found.push(t); return defangToken(t, $('at').checked); });
    src.value = text;
    report(text, found);
  }

  function doRefang() {
    var text = refang(src.value);
    var found = [];
    mapTokens(text, function (t) { found.push(t); return t; });
    src.value = text;
    dst.value = text;
    report(text, found);
  }

  $('run').addEventListener('click', doDefang);
  $('refang').addEventListener('click', doRefang);
  $('cp').addEventListener('click', function () {
    if (!dst.value) { doDefang(); }
    MN.copy(dst.value, this);
  });
  $('clr').addEventListener('click', function () { src.value = ''; dst.value = ''; stats.className = 'mn-chip'; stats.textContent = 'جاهز'; });
  $('at').addEventListener('change', function () { if (dst.value) doDefang(); });
  dst.addEventListener('click', function () { dst.select(); });
  doDefang();
})();
