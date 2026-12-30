/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  'use strict';
  var $ = MN.$, out = $('out'), last = null;
  var KEY = 'mn-pw-last', WAIT = 60000, timer = null;

  function lastAt() { try { return parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) { return 0; } }
  function mark() { try { localStorage.setItem(KEY, String(Date.now())); } catch (e) {} }
  function left() { return Math.max(0, WAIT - (Date.now() - lastAt())); }

  function tick() {
    var ms = left(), btn = $('run');
    if (ms > 0) {
      btn.disabled = true;
      btn.innerHTML = 'استنى ' + Math.ceil(ms / 1000) + ' ثانية';
    } else if (!btn.dataset.busy) {
      btn.disabled = false;
      btn.textContent = 'افحص الكلمة';
      if (timer) { clearInterval(timer); timer = null; }
    }
  }

  async function sha1Hex(text) {
    var buf = new TextEncoder().encode(text);
    var d = await crypto.subtle.digest('SHA-1', buf);
    return Array.prototype.map.call(new Uint8Array(d), function (b) { return b.toString(16).padStart(2, '0'); }).join('').toUpperCase();
  }

  function verdictOf(n) {
    if (n === 0) return { label: 'مش ظاهرة', cls: 'ok', score: 95, txt: 'الكلمة دي مش موجودة في قوايم التسريبات اللي الخدمة عارفةها. ده مش ضمان إنها قوية — بس معناه إنها مش من الكلمات اللي اتسرقت وانتشرت.' };
    if (n < 10) return { label: 'ظهرت قليلة', cls: 'warn', score: 55, txt: 'الكلمة ظهرت ' + n + ' مرة في التسريبات. حتى الظهور القليل معناه إن ناس تانية استخدمتها واتسرقت — غيّرها لو بتستخدمها في أي حساب مهم.' };
    if (n < 1000) return { label: 'متكررة', cls: 'bad', score: 25, txt: 'الكلمة ظهرت ' + n + ' مرة. دي كلمة من قوايم الكلمات الشائعة اللي أي هجوم بيجرّبها الأول — غيّرها فورًا في كل مكان.' };
    return { label: 'كارثة', cls: 'bad', score: 5, txt: 'الكلمة ظهرت ' + n + ' مرة في التسريبات. مفيش أي مستوى تعقيد بينجّي كلمة زي دي — هي أول حاجة بتتجرّب. غيّرها في كل حساب حالًا وشغّل المصادقة الثنائية.' };
  }

  async function run() {
    var pw = $('pw').value;
    if (!pw) { out.innerHTML = MN.error('اكتب كلمة المرور الأول.'); return; }
    if (pw.length < 4) { out.innerHTML = MN.error('كلمة المرور قصيرة جدًا — مش هتفيد الفحص.'); return; }
    if (!window.crypto || !crypto.subtle) { out.innerHTML = MN.error('المتصفح مش بيسمح بحساب SHA-1 من غير اتصال آمن (https). افتح الصفحة على https.'); return; }
    if (left() > 0) { out.innerHTML = MN.error('استنى ' + Math.ceil(left() / 1000) + ' ثانية — الأداة بتسمح بطلب واحد كل دقيقة عشان تفضل في حدود الاستخدام العادل للخدمة.'); return; }

    var btn = $('run');
    btn.dataset.busy = '1';
    MN.busy(btn, true, 'بيحسب البصمة…');
    out.innerHTML = '';
    var prefix = '', suffix = '', returned = 0, count = null, found = false;
    try {
      var hash = await sha1Hex(pw);
      prefix = hash.slice(0, 5);
      suffix = hash.slice(5);
      mark();
      if (timer) clearInterval(timer);
      timer = setInterval(tick, 1000);
      tick();

      var ctl = new AbortController();
      var to = setTimeout(function () { ctl.abort(); }, 12000);
      var res = await fetch('https://api.pwnedpasswords.com/range/' + prefix, {
        signal: ctl.signal, cache: 'no-store', headers: { accept: 'text/plain' }
      });
      clearTimeout(to);
      if (res.status === 429) throw new Error('الخدمة بتحدّ الطلبات دلوقتي (429). استنى دقيقة وجرّب تاني.');
      if (!res.ok) throw new Error('الخدمة رجّعت HTTP ' + res.status);
      var body = await res.text();
      var lines = body.split('\n');
      returned = lines.length;
      for (var i = 0; i < lines.length; i++) {
        var parts = lines[i].trim().split(':');
        if (parts.length < 2) continue;
        if (parts[0].toUpperCase() === suffix) { count = parseInt(parts[1], 10) || 0; found = true; break; }
      }
      if (!found) count = 0;

      var v = verdictOf(count);
      last = { prefix: prefix, count: count, verdict: v.label, at: new Date().toISOString(), suffixes: returned };
      var html = '<div class="mn-panel"><h3><span>نتيجة الفحص</span><span class="mn-chip ' + v.cls + '">' + v.label + '</span></h3>';
      html += MN.scoreBar(v.score, 'تقدير الخطورة');
      html += '<p style="font-size:.95rem;line-height:1.95;margin:0 0 14px">' + MN.esc(v.txt) + '</p>';
      html += MN.kv([
        ['مرات الظهور في التسريبات', count === 0 ? 'صفر (مش موجودة)' : String(count)],
        ['البادئة اللي اتبعتت', prefix + ' (٥ حروف من SHA-1)'],
        ['اللاحقة اللي اتقارنت محليًا', suffix.slice(0, 8) + '… (' + suffix.length + ' حرف فضلوا في متصفحك)'],
        ['عدد البصمات اللي رجعت من الخدمة', String(returned)],
        ['الحكم', v.label]
      ]);
      html += '</div>';
      html += '<div class="mn-panel"><h3>إيه اللي اتبعت بالظبط</h3><p style="font-size:.88rem;line-height:1.95;margin:0">' +
        'اتبعت للخدمة <b>٥ حروف بس</b> من بصمة SHA-1 بتاعت الكلمة (<span dir="ltr">' + MN.esc(prefix) + '</span>). الخدمة رجّعت ' + returned +
        ' بصمة بتبدأ بنفس الحروف، والأداة قارنت الـ' + suffix.length + ' حرف الباقيين جوه متصفحك. يعني الخدمة مستحيل تعرف كلمة المرور نفسها، ومفيش أي حاجة عن الكلمة اتخزنت هنا.</p></div>';
      if (count > 0) {
        html += '<div class="warnbox">لو الكلمة دي مستخدمة في أي حساب (حتى لو حساب قديم أو منتدى)، غيّرها فيه. نفس الكلمة في مكانين = الحسابين في خطر لو واحد اتسرق.</div>';
      } else {
        html += '<div class="notebox">عدم ظهورها في التسريبات مش معناه إنها قوية — كلمة قصيرة أو بنمط معروف ممكن تتكسر بالتخمين. استخدم ١٦ حرف عشوائي أو عبارة طويلة، وكلمة مختلفة لكل موقع.</div>';
      }
      out.innerHTML = html;
    } catch (e) {
      out.innerHTML = MN.error(e && e.name === 'AbortError' ? 'الخدمة اتأخرت في الرد. جرّب بعد شوية.' : (e && e.message ? e.message : 'تعذّر الاتصال بالخدمة.'));
    } finally {
      btn.dataset.busy = '';
      MN.busy(btn, false);
      tick();
    }
  }

  $('run').addEventListener('click', run);
  $('pw').addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); run(); } });
  $('show').addEventListener('click', function () {
    var p = $('pw');
    if (p.type === 'password') { p.type = 'text'; this.textContent = 'إخفاء'; }
    else { p.type = 'password'; this.textContent = 'إظهار'; }
  });
  tick();
})();
