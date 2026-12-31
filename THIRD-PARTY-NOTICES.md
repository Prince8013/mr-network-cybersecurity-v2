# Third-Party Notices

The Mr Network License 1.0 covers only the code written for this project
(the launcher, the interface, the Mr Network tools and the site pages).

The following third-party tools and data are referenced or invoked by the
project as separate, external programs. Their own licenses apply, their code is
**not** included in this repository, and nothing here changes their terms.

| Tool / data | License | Author | Source |
| --- | --- | --- | --- |
| Sherlock | MIT | Sherlock Project | https://github.com/sherlock-project/sherlock |
| Maigret | MIT | Soxoj | https://github.com/soxoj/maigret |
| Holehe | GPL-3.0 | megadose | https://github.com/megadose/holehe |
| PhoneInfoga | GPL-3.0 | sundowndev | https://github.com/sundowndev/phoneinfoga |
| user-scanner | MIT | Kaif (kaifcodec) | https://github.com/kaifcodec/user-scanner |
| OTInstaller | Apache-2.0 | OTInstaller | https://github.com/otinstaller/otinstaller |
| WhatsMyName data | CC BY-SA 4.0 | Micah Hoffman and contributors | https://github.com/WebBreacher/WhatsMyName |
| Nmap | GPL-2.0 (NPSL) | Nmap Project | https://nmap.org |
| Nikto | GPL-2.0 | Chris Sullo / David Lodge | https://github.com/sullo/nikto |
| sqlmap | GPL-2.0 | Bernardo Damele and Miroslav Stampar | https://github.com/sqlmapproject/sqlmap |
| Hydra | AGPL-3.0 | van Hauser / THC | https://github.com/vanhauser-thc/thc-hydra |

DNS lookups in the browser tools use the public DNS-over-HTTPS resolvers of
Cloudflare (https://cloudflare-dns.com/dns-query) and Google
(https://dns.google/resolve) as a free service, with no API key. No user data
is sent to them beyond the domain names the visitor types.

No third-party code is bundled in the browser tools: every calculation there is
written for this project.

## المصدر الأصلي للدليل (Directory source)

The tool directory page (`directory.html`) is an Arabic-language, rewritten and
expanded guide. The list of tools it covers is derived from the curated list
**Awesome Hacker Search Engines**, which is distributed under the MIT License:

| Work | License | Author | Source |
| --- | --- | --- | --- |
| Awesome Hacker Search Engines | MIT | Edoardo Ottavianelli (edoardottt) and contributors | https://github.com/edoardottt/awesome-hacker-search-engines |

MIT License — Copyright (c) Edoardo Ottavianelli and contributors. The MIT
permission notice applies to that list; it is reproduced here in full:

> Permission is hereby granted, free of charge, to any person obtaining a copy
> of this software and associated documentation files (the "Software"), to deal
> in the Software without restriction, including without limitation the rights
> to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
> copies of the Software, and to permit persons to whom the Software is
> furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all
> copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
> IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
> FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
> AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
> LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
> OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
> SOFTWARE.

What this repository adds and owns under the Mr Network License 1.0: the Arabic
interface, the Arabic description written for every single tool, the
categorisation, the search and filter behaviour, the counters, and the 39 Mr
Network tools linked from the directory. No third-party list content is claimed
as original work.

Each tool listed in the directory remains the property of its own owner, under
its own terms. Listing a tool is not a claim of ownership over it.

---

## pdf-lib 1.17.1 — MIT License

Vendored at `assets/vendor/pdf-lib.min.js` and loaded only by the PDF tools
(`pdf-info`, `pdf-merge`, `pdf-split`). It runs entirely in the browser; no
document leaves the device.

Copyright (c) 2019 Andrew Dillon

> Permission is hereby granted, free of charge, to any person obtaining a copy
> of this software and associated documentation files (the "Software"), to deal
> in the Software without restriction, including without limitation the rights
> to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
> copies of the Software, and to permit persons to whom the Software is
> furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all
> copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
> IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
> FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
> AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
> LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
> OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
> SOFTWARE.

## qrcode-generator — MIT License

Vendored in `assets/vendor/` and loaded only by `qr-generator`. QR encoding is
done in the browser.

Copyright (c) 2009 Kazuhiko Arase

Released under the MIT License, with the same permission notice text as above.

---

## What the Mr Network lab tools add

The 80 tools under `tools/ahmed/` are original work by Ahmed Hamdi (المهندس أحمد
حمدي) under the Mr Network License 1.0: the Arabic interface, the logic, the
validation, the Arabic explanations and every tool page. Third-party libraries
above are used unmodified and only for encoding/decoding (PDF structure, QR
symbols). No user data is uploaded by any of them.
