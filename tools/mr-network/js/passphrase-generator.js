/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  var WORDS = ('apple anchor bridge bottle butter cabin candle carpet castle circle cloud copper cotton cradle cricket desert doctor dragon engine fabric feather finger forest garden guitar hammer harbor helmet island jacket jungle kettle ladder lantern lemon library magnet marble meadow mirror monkey mountain needle noble ocean olive orange orbit paddle palace paper pepper planet pocket powder puzzle rabbit racket rainbow rocket saddle sailor shadow silver simple sister socket spider spring stone sugar summer sunset table thunder ticket timber tomato tower travel tunnel velvet village violet wagon wallet walnut window winter wisdom wonder yellow zephyr zebra ample baker bronze camera canyon cedar cherry cider clover comet coral crayon cricket crystal daisy dolphin eagle ember falcon fern flint glacier granite grove hazel heron honey indigo ivory jasmine juniper kelp lagoon larch lilac linen lotus maple melon mint nectar nickel oasis onyx opal pebble pine plum quartz quill reef ripple robin ruby saffron sage sapphire sequoia shade spruce star steel summit swift thistle tulip umber valley vapor vine willow willow wolf yarn').split(' ');
  function rnd(n) {
    var max = Math.floor(65536 / n) * n, v;
    var buf = new Uint16Array(1);
    do { crypto.getRandomValues(buf); v = buf[0]; } while (v >= max);
    return v % n;
  }
  function run() {
    var n = parseInt($('words').value, 10), sep = $('sep').value, extra = $('extra').value;
    var picked = [], seen = {};
    for (var i = 0; i < n; i++) {
      var w, guard = 0;
      do { w = WORDS[rnd(WORDS.length)]; guard++; } while (seen[w] && guard < 50);
      seen[w] = 1; picked.push(w);
    }
    if (extra === 'caps' || extra === 'both') picked[0] = picked[0].charAt(0).toUpperCase() + picked[0].slice(1);
    var phrase = picked.join(sep);
    if (extra === 'num' || extra === 'both') phrase += sep + String(rnd(90) + 10);
    var entropy = Math.round(n * Math.log2(WORDS.length) * 10) / 10;
    var a = MNL2.pwAnalyze(phrase);
    last = { at: new Date().toISOString(), words: n, phrase: phrase, entropy: entropy, analysis: a };
    var html = '<div class="mn-panel"><h3><span>عبارة المرور</span><span class="mn-chip ok">' + entropy + ' بت</span></h3>';
    html += '<div style="direction:ltr;text-align:center;font-family:Orbitron,monospace;font-size:1.5rem;letter-spacing:.06em;color:var(--cyan);padding:14px;word-break:break-all">' + MN.esc(phrase) + '</div>';
    html += MN.kv([['عدد الكلمات', String(n)], ['حجم القايمة', String(WORDS.length) + ' كلمة'],
      ['الإنتروبيا', entropy + ' بت'], ['الطول', phrase.length + ' حرف'],
      ['تقييم الأداة', a.score + '/100 (' + a.strength + ')'],
      ['زمن الكسر على مليار تخمين/ث', MNL2.humanDur(Math.pow(2, entropy) / 2 / 1e9)]]) + '</div>';
    html += '<div class="mn-panel"><h3>ليه دي أقوى</h3><p class="mn-note">كل كلمة بتضيف ' + Math.round(Math.log2(WORDS.length) * 10) / 10 +
      ' بت من العشوائية. كلمات = ' + entropy + ' بت، يعني ' + Math.round(Math.pow(2, entropy)).toLocaleString('en-US') +
      ' احتمال — ولسه سهلة الحفظ. الحساب هنا مش بيعتمد على تعقيد الحروف، عشان كده الأرقام والرموز مش بتزود الأمان قوي.</p></div>';
    if (entropy < 60) html += '<div class="warnbox">القايمة هنا فيها ' + WORDS.length + ' كلمة، يعني كل كلمة بتضيف 7.4 بت بس. عشان توصل 60 بت أو أكتر (المستوى الموصى به) استخدم ' + (Math.ceil(60 / Math.log2(WORDS.length))) + ' كلمات على الأقل — أو استخدم مولّد كلمات المرور العشوائي لو محتاج كلمة قصيرة.</div>';
    else html += '<div class="notebox">الإنتروبيا ' + entropy + ' بت — فوق المستوى الموصى به (60 بت) بمسافة مريحة.</div>';
    out.innerHTML = html;
  }
  $('run').onclick = run;
  $('cp').onclick = function (e) { if (last) MN.copy(last.phrase, e.target); };
  if (!window.__MN_NO_AUTORUN) run();
})();
