#!/usr/bin/env bash
# Build + test. Run from the package root:  bash tools/build.sh
# Optional: PY=/path/to/python bash tools/build.sh   (defaults to python3)
# Publish: copy everything in dist/ to docs/ (index.html, og-*-v3.jpg, gas/ kahraba/ qadaya/ news/, robots.txt, sitemap.xml)
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONUTF8=1
PY=${PY:-python3}
T=$(mktemp -d)
"$PY" tools/make_og.py                                    # 0) preview images (main + 4 sections, JPEG <200KB) + home-screen icon -> src/
"$PY" tools/build.py "$T/page.html"                       # 1) assemble page
"$PY" tools/gen_static.py "$T/page.html" src/static.html  # 2) regenerate no-JS fallback from the page's own templates
"$PY" tools/build.py "$T/page.html"                       # 3) rebuild with fresh fallback
rm -rf dist
"$PY" tools/make_site.py "$T/page.html" dist              # 4) hosted wording + search/preview tags -> dist/ (page, images, section links, robots, sitemap)
D="$PWD/dist/index.html"
"$PY" tools/test_send.py "$D"                             # 5) every send button: Chromium (iPhone 13, Pixel 7) + WebKit (iPhone 13)
"$PY" tools/test_nav.py "$D"                              # 6) section bar -> gas/cases/news/updates/share and back, with and without JS; compact header; nothing fixed
"$PY" tools/test_layout.py "$D"                           # 7) 320-1440px, light/dark, Chromium + WebKit, every section: overflow, 44px targets, 16px fields, contrast AA
"$PY" tools/test_extras.py "$D"                           # 8) charge log, calendar reminder (.ics), QR encoder
"$PY" tools/test_share.py "$D"                            # 9) share section: wa.me link, share sheet, copy, QR, A5 print
"$PY" tools/test_links.py "$D"                            # 10) every link in every section: 44px tap area, nothing on top, opens
"$PY" tools/test_content.py "$D"                          # 11) CONTENT.md texts, gas registration + timeline + screenshot, cases, section share, privacy
"$PY" tools/test_news.py "$D"                             # 12) NEWS2.md: before-you-act card, 20 cards (date/tag/source/link), order, topic filter, no-JS, privacy
"$PY" tools/test_seo.py "$PWD/dist"                       # 13) no noindex, tags, JSON-LD, robots.txt, sitemap.xml, og:image of every page (jpeg <200KB), section links + redirects
"$PY" tools/test_integrity.py "$D"                        # 14) nothing lost vs the previous version except the listed, requested changes
echo "BUILD+TESTS OK -> dist/"
