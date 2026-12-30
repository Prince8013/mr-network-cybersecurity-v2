/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  'use strict';
  var $ = MN.$, out = $('out'), last = null;

  function monthsBetween(a, b) { return (b - a) / (1000 * 60 * 60 * 24 * 30.44); }
  function fmt(d) {
    if (!d || isNaN(d.getTime())) return '—';
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  }
  function humanAge(months) {
    if (months < 0) return '—';
    if (months < 1) return Math.max(1, Math.round(months * 30.44)) + ' يوم';
    if (months < 24) return (months < 12 ? months.toFixed(1) + ' شهر' : Math.floor(months) + ' شهر');
    var y = Math.floor(months / 12), m = Math.round(months - y * 12);
    return y + ' سنة' + (m ? ' و' + m + ' شهر' : '');
  }

  function registrarOf(data) {
    var list = data.entities || [];
    for (var i = 0; i < list.length; i++) {
      var e = list[i];
      if (!e.roles || e.roles.indexOf('registrar') < 0) continue;
      var v = e.vcardArray && e.vcardArray[1];
      if (v) {
        for (var j = 0; j < v.length; j++) {
          if (v[j][0] === 'fn' && v[j][3]) return String(v[j][3]);
        }
      }
      if (e.handle) return e.handle;
    }
    return '';
  }

  async function fetchRdap(domain) {
    var ctl = new AbortController();
    var t = setTimeout(function () { ctl.abort(); }, 14000);
    try {
      var res = await fetch('https://rdap.org/domain/' + encodeURIComponent(domain), {
        headers: { accept: 'application/rdap+json, application/json' },
        signal: ctl.signal, cache: 'no-store', redirect: 'follow'
      });
      var txt = await res.text();
      var data = null;
      try { data = JSON.parse(txt); } catch (e) { data = null; }
      return { status: res.status, data: data };
    } finally { clearTimeout(t); }
  }

  function analyze(domain, resp) {
    var now = new Date();
    var d = resp.data;
    var r = { domain: domain, score: 0, verdict: '', why: '', rows: [], notes: [], data: d };

    if (!d) {
      r.verdict = 'err';
      r.why = 'السجل رجّع رد مش مفهوم (HTTP ' + resp.status + '). جرّب تاني بعد شوية.';
      return r;
    }
    var title = String(d.title || '');
    if (resp.status === 404 && /no rdap service/i.test(title)) {
      r.verdict = 'unsupported';
      r.why = /\.eg$|\.eg\./i.test(domain)
        ? 'النطاقات المصرية (.eg و.com.eg) مش مدعومة في RDAP — سجل النطاقات المصري مش بيوفّر خدمة RDAP رسمية، فمفيش بيانات عمر النطاق من السجل الرسمي.'
        : 'النطاق ده امتداده مش مدعوم في RDAP — مفيش سجل رسمي بيرد على الاستعلامات للامتداد ده.';
      return r;
    }
    if (resp.status === 404) {
      r.verdict = 'notfound';
      r.why = 'النطاق مش مسجّل (السجل الرسمي رجّع «مش موجود»).';
      return r;
    }
    if (resp.status === 429) { r.verdict = 'err'; r.why = 'السجل بيرفض الطلبات الكتير دلوقتي (429). استنى دقيقة وجرّب تاني.'; return r; }
    if (resp.status !== 200) { r.verdict = 'err'; r.why = 'السجل رجّع HTTP ' + resp.status + '. جرّب نطاق تاني أو بعد شوية.'; return r; }

    var ev = {};
    (d.events || []).forEach(function (e) { if (e.eventAction && e.eventDate) ev[e.eventAction] = new Date(e.eventDate); });
    var reg = ev.registration || null;
    var exp = ev.expiration || null;
    var chg = ev['last changed'] || ev['last update of rdap database'] || null;
    var st = (d.status || []).map(function (s) { return String(s); });
    var ns = (d.nameservers || []).map(function (n) { return n.ldhName || n.handle; }).filter(Boolean);
    var signed = d.secureDNS && d.secureDNS.delegationSigned === true;

    var months = reg ? monthsBetween(reg.getTime(), now.getTime()) : null;
    var score, verdict;
    if (months == null) {
      score = 45; verdict = 'مجهول';
    } else if (months < 1) {
      score = 12; verdict = 'خطر عالي';
    } else if (months < 12) {
      score = 38; verdict = 'حذر';
    } else if (months < 60) {
      score = 68; verdict = 'مقبول';
    } else {
      score = 92; verdict = 'مطمئن';
    }

    var risk = [];
    if (months != null && months < 1) risk.push('النطاق عمره أقل من شهر — النطاقات الجديدة جدًا هي الأكثر استخدامًا في التصيّد والاحتيال.');
    else if (months != null && months < 12) risk.push('النطاق عمره أقل من سنة — خد حذرك قبل ما تثق فيه أو تدخل بياناتك عليه.');
    if (st.some(function (s) { return /hold|pendingDelete|redemptionPeriod/i.test(s); })) { score -= 25; risk.push('حالة النطاق فيها تعليق أو حذف (hold / pendingDelete) — النطاق ممكن يقف في أي لحظة.'); }
    if (exp) {
      var daysLeft = Math.round((exp.getTime() - now.getTime()) / 86400000);
      if (daysLeft < 0) { score -= 15; risk.push('تاريخ الانتهاء عدّى — النطاق منتهي أو في فترة السماح.'); }
      else if (daysLeft <= 45) { score -= 8; risk.push('النطاق قريب ينتهي (' + daysLeft + ' يوم) — النطاقات اللي بتقع بتتخطف بسرعة.'); }
    }
    if (!ns.length) { score -= 10; risk.push('مفيش خوادم أسماء مسجّلة — إعداد غير مكتمل.'); }
    if (signed) score += 5;
    score = Math.max(0, Math.min(100, Math.round(score)));

    r.score = score;
    r.verdict = verdict;
    r.reg = reg; r.exp = exp; r.ns = ns; r.status = st;
    r.why = months == null
      ? 'السجل مارجّعش تاريخ تسجيل، فمفيش حكم على العمر.'
      : (months < 1 ? 'النطاق عمره ' + humanAge(months) + ' — ده أقل من شهر، وده أعلى مستوى خطر.'
        : months < 12 ? 'النطاق عمره ' + humanAge(months) + ' — أقل من سنة، يبقى حذر.'
          : months < 60 ? 'النطاق عمره ' + humanAge(months) + ' — عمره معقول، بس لسه تحت ٥ سنين.'
            : 'النطاق عمره ' + humanAge(months) + ' — أقدم من ٥ سنين، وده مؤشر ثقة قوي.');
    r.risks = risk;
    r.rows = [
      ['النطاق', d.ldhName || d.handle || domain],
      ['العمر', months == null ? '—' : humanAge(months)],
      ['تاريخ التسجيل', reg ? fmt(reg) : '—'],
      ['تاريخ الانتهاء', exp ? fmt(exp) + ' (' + Math.round((exp.getTime() - now.getTime()) / 86400000) + ' يوم باقي)' : '—'],
      ['المسجّل', registrarOf(d) || '—'],
      ['حالة النطاق', st.length ? st.join(' · ') : 'active (مفيش تعليق)'],
      ['خوادم الأسماء', ns.length ? ns.join(' · ') : '—'],
      ['DNSSEC', signed ? 'موقّع' : 'مش موقّع'],
      ['آخر تحديث في السجل', chg ? fmt(chg) : '—']
    ];
    return r;
  }

  async function run() {
    var dom = MN.normName($('domain').value);
    if (!dom || !MN.validDomain(dom)) { out.innerHTML = MN.error('اكتب نطاق صحيح زي example.com'); return; }
    MN.busy($('run'), true, 'بيسأل سجل النطاقات…');
    out.innerHTML = '';
    try {
      var resp = await fetchRdap(dom);
      var r = analyze(dom, resp);
      last = r;
      var html = '';
      if (r.verdict === 'err' || r.verdict === 'unsupported' || r.verdict === 'notfound') {
        var cls = r.verdict === 'unsupported' ? 'warnbox' : r.verdict === 'notfound' ? 'warnbox' : 'warnbox';
        html = '<div class="mn-panel"><h3><span>نتيجة الفحص</span><span class="mn-chip ' + (r.verdict === 'notfound' ? 'warn' : 'bad') + '">' +
          (r.verdict === 'unsupported' ? 'مش مدعوم' : r.verdict === 'notfound' ? 'مش مسجّل' : 'تعذّر') + '</span></h3>' +
          '<p style="font-size:.92rem;line-height:1.95;margin:0">' + MN.esc(r.why) + '</p>';
        if (r.verdict === 'unsupported' && /\.eg$/i.test(dom)) {
          html += '<div class="notebox" style="margin-top:12px">إيه البديل؟ اسأل المسجّل اللي اشتريت منه النطاق، أو راجع سجل النطاقات المصري (EG Registry) — أو استخدم أداة «مستعرض سجلات DNS» بتاعتنا للتأكد إن النطاق شغال ومربوط صح.</div>';
        }
        html += '</div>';
        out.innerHTML = html;
        return;
      }
      html += '<div class="mn-panel"><h3><span>الحكم على ' + MN.esc(dom) + '</span><span class="mn-chip ' + (r.score >= 80 ? 'ok' : r.score >= 55 ? 'warn' : 'bad') + '">' + MN.esc(r.verdict) + '</span></h3>';
      html += MN.scoreBar(r.score, 'درجة الثقة في النطاق');
      html += '<p style="font-size:.92rem;line-height:1.95;margin:0 0 14px">' + MN.esc(r.why) + '</p>';
      html += MN.kv(r.rows);
      html += '</div>';
      if (r.risks && r.risks.length) {
        html += '<div class="mn-panel"><h3>ملاحظات لازم تعرفها</h3><ul style="margin:0;padding-inline-start:20px;line-height:2;font-size:.88rem">' +
          r.risks.map(function (x) { return '<li>' + MN.esc(x) + '</li>'; }).join('') + '</ul></div>';
      } else {
        html += '<div class="notebox">مفيش علامات خطر في بيانات السجل — العمر والحالة والانتهاء كلهم في الوضع الطبيعي.</div>';
      }
      html += '<div class="mn-panel"><h3>مين المسجّل</h3><p style="font-size:.88rem;line-height:1.95;margin:0">' +
        MN.esc(registrarOf(r.data) || 'السجل مارجّعش اسم المسجّل') + ' — المسجّل هو الشركة اللي النطاق مسجّل عندها، ومش لازم يكون صاحب الموقع. لو المسجّل غريب ومش معروف، ده مؤشر إضافي للحذر.</p></div>';
      out.innerHTML = html;
    } catch (e) {
      out.innerHTML = MN.error(e && e.name === 'AbortError' ? 'السجل اتأخر في الرد (أكتر من ١٤ ثانية). جرّب تاني.' : ('تعذّر الوصول للسجل: ' + (e && e.message ? e.message : 'خطأ شبكة')));
    } finally { MN.busy($('run'), false); }
  }

  $('run').addEventListener('click', run);
  $('domain').addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); run(); } });
  $('dl').addEventListener('click', function () {
    if (!last) { out.innerHTML = MN.error('افحص نطاق الأول.'); return; }
    MN.download('mr-network-domain-age-' + last.domain + '-' + MN.stamp() + '.json', MN.json({
      domain: last.domain, score: last.score, verdict: last.verdict, age: last.rows, risks: last.risks || [], at: new Date().toISOString()
    }), 'application/json');
  });
})();
