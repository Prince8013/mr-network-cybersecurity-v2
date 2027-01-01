#!/bin/sh
# يشغّل الهارنس: يفتح كل أداة في Chrome headless ويدخل مدخلات حقيقية ويفحص الناتج.
# الاستخدام:  sh scripts/harness/run.sh            (كل الأدوات)
#             sh scripts/harness/run.sh pdf-merge json-diff   (أدوات محددة)
# المتطلبات: python3 + google-chrome (أو chromium). بيشتغل على localhost فقط، مفيش نت مطلوب
# إلا للأدوات اللي بتنده API خارجي (ip-info, cve-lookup, osv-package, domain-availability).
set -e
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
python3 scripts/harness/harness.py "$@" >/dev/null
python3 scripts/harness/server.py & SRV=$!
sleep 1.2
rm -f /tmp/result.json
BIN="${CHROME:-$(command -v google-chrome || command -v chromium || command -v chromium-browser)}"
timeout 300 "$BIN" --headless=new --no-sandbox --disable-gpu --disable-dev-shm-usage \
  --virtual-time-budget=90000 --user-data-dir="$(mktemp -d)" --dump-dom \
  "http://127.0.0.1:8899/tools/ahmed/_selftest.html" >/dev/null 2>&1 || true
kill $SRV 2>/dev/null || true
python3 - <<'PY'
import json
try:
    t = open('/tmp/result.json').read().split('\n', 1)[1]
except Exception:
    print('مفيش نتيجة — تأكد إن Chrome شغال وإن السيرفر فتح على 8899'); raise SystemExit(1)
rows = json.loads(t)
ok = sum(1 for r in rows if r['ok'])
print('النتيجة: %d/%d' % (ok, len(rows)))
for r in rows:
    print(('PASS ' if r['ok'] else 'FAIL '), r['s'], '|', r['n'][:120], '|', r['snip'][:80])
PY
rm -f "$ROOT/tools/ahmed/_selftest.html"
