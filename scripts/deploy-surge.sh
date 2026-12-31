#!/bin/sh
# نشر الموقع على surge.sh — يحتاج SURGE_LOGIN و SURGE_TOKEN في البيئة.
# الاستخدام: SURGE_LOGIN=... SURGE_TOKEN=... sh scripts/deploy-surge.sh
set -e
DOMAIN="mr-network-lab.surge.sh"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
tar --exclude=.git --exclude=_selftest.html -cf - -C "$ROOT" . | tar xf - -C "$TMP"
if [ -z "$SURGE_LOGIN" ] || [ -z "$SURGE_TOKEN" ]; then echo "لازم SURGE_LOGIN و SURGE_TOKEN"; exit 1; fi
surge "$TMP" "$DOMAIN"
