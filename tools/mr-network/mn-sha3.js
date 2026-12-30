/* Mr Network License 1.0 — Copyright (c) 2026 Ahmed Hamdi (المهندس أحمد حمدي).
   ابتكار وتنفيذ المهندس أحمد حمدي — Mr Network Cybersecurity.
   SHA3-256 مكتوب من الصفر جوه الموقع (Keccak-f[1600]) — مفيش أي مكتبة خارجية ولا CDN.
   الحاجة الوحيدة اللي بيستخدمها: التحقق من checksum عناوين Tor v3. */
(function (root) {
  'use strict';
  var MASK = (1n << 64n) - 1n;
  var RC = [
    0x0000000000000001n, 0x0000000000008082n, 0x800000000000808an, 0x8000000080008000n,
    0x000000000000808bn, 0x0000000080000001n, 0x8000000080008081n, 0x8000000000008009n,
    0x000000000000008an, 0x0000000000000088n, 0x0000000080008009n, 0x000000008000000an,
    0x000000008000808bn, 0x800000000000008bn, 0x8000000000008089n, 0x8000000000008003n,
    0x8000000000008002n, 0x8000000000000080n, 0x000000000000800an, 0x800000008000000an,
    0x8000000080008081n, 0x8000000000008080n, 0x0000000080000001n, 0x8000000080008008n
  ];
  /* إزاحات rho مرتبة على i = x + 5y */
  var ROTC = [0, 1, 62, 28, 27, 36, 44, 6, 55, 20, 3, 10, 43, 25, 39, 41, 45, 15, 21, 8, 18, 2, 61, 56, 14];

  function rotl(x, n) {
    if (n === 0) return x;
    var nn = BigInt(n % 64);
    return ((x << nn) | (x >> (64n - nn))) & MASK;
  }

  function keccakF(A) {
    var x, y, i, r, C, D, B;
    for (r = 0; r < 24; r++) {
      C = [];
      for (x = 0; x < 5; x++) C[x] = A[x] ^ A[x + 5] ^ A[x + 10] ^ A[x + 15] ^ A[x + 20];
      D = [];
      for (x = 0; x < 5; x++) D[x] = C[(x + 4) % 5] ^ rotl(C[(x + 1) % 5], 1);
      for (x = 0; x < 5; x++) for (y = 0; y < 5; y++) A[x + 5 * y] = (A[x + 5 * y] ^ D[x]) & MASK;
      B = new Array(25);
      for (x = 0; x < 5; x++) {
        for (y = 0; y < 5; y++) {
          i = x + 5 * y;
          B[y + 5 * ((2 * x + 3 * y) % 5)] = rotl(A[i], ROTC[i]);
        }
      }
      for (x = 0; x < 5; x++) {
        for (y = 0; y < 5; y++) {
          i = x + 5 * y;
          A[i] = (B[i] ^ ((~B[(x + 1) % 5 + 5 * y] & MASK) & B[(x + 2) % 5 + 5 * y])) & MASK;
        }
      }
      A[0] = (A[0] ^ RC[r]) & MASK;
    }
  }

  /* digest: Uint8Array أو مصفوفة بايتات */
  function sha3_256(input) {
    var msg = Array.prototype.slice.call(input);
    var rate = 136; /* 1088 بت */
    msg.push(0x06);
    while (msg.length % rate !== 0) msg.push(0x00);
    msg[msg.length - 1] ^= 0x80;
    var A = new Array(25);
    for (var i = 0; i < 25; i++) A[i] = 0n;
    for (var off = 0; off < msg.length; off += rate) {
      for (var lane = 0; lane < rate / 8; lane++) {
        var v = 0n;
        for (var b = 7; b >= 0; b--) v = (v << 8n) | BigInt(msg[off + lane * 8 + b] & 0xff);
        A[lane] = (A[lane] ^ v) & MASK;
      }
      keccakF(A);
    }
    var out = [];
    for (var k = 0; k < 4; k++) {
      var l = A[k];
      for (var j = 0; j < 8; j++) { out.push(Number(l & 0xffn)); l >>= 8n; }
    }
    return new Uint8Array(out);
  }

  function toHex(buf) {
    return Array.prototype.map.call(buf, function (b) { return b.toString(16).padStart(2, '0'); }).join('');
  }

  /* base32 (RFC 4648، حروف صغيرة) — أسماء onion بتستخدمه */
  var B32 = 'abcdefghijklmnopqrstuvwxyz234567';
  function b32decode(s) {
    s = String(s || '').toLowerCase();
    var bits = 0, value = 0, out = [];
    for (var i = 0; i < s.length; i++) {
      var idx = B32.indexOf(s[i]);
      if (idx < 0) return { ok: false, bad: s[i], at: i, bytes: null };
      value = (value << 5) | idx;
      bits += 5;
      if (bits >= 8) { bits -= 8; out.push((value >>> bits) & 0xff); }
    }
    return { ok: true, bytes: new Uint8Array(out), leftoverBits: bits };
  }

  root.MNSHA3 = { sha3_256: sha3_256, hex: toHex, b32decode: b32decode, alphabet: B32 };
})(typeof window !== 'undefined' ? window : globalThis);
