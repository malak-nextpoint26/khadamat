#!/usr/bin/env bash
# Build + test. Run from the package root:  bash tools/build.sh
# Optional: PY=/path/to/python bash tools/build.sh   (defaults to python3)
# Publish: copy dist/index.html and dist/og.png to docs/
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONUTF8=1
PY=${PY:-python3}
T=$(mktemp -d)
"$PY" tools/make_og.py                                    # 0) link-preview image src/og.png + home-screen icon src/icon.png
"$PY" tools/build.py "$T/page.html"                       # 1) assemble page
"$PY" tools/gen_static.py "$T/page.html" src/static.html  # 2) regenerate no-JS fallback from the page's own templates
"$PY" tools/build.py "$T/page.html"                       # 3) rebuild with fresh fallback
"$PY" tools/make_site.py "$T/page.html" dist              # 4) hosted wording + og tags -> dist/index.html, dist/og.png
"$PY" tools/test_send.py "$PWD/dist/index.html"           # 5) every send button: Chromium (iPhone 13, Pixel 7) + WebKit (iPhone 13)
"$PY" tools/test_nav.py "$PWD/dist/index.html"            # 6) news + updates views and back, with and without JS, Chromium + WebKit
"$PY" tools/test_layout.py "$PWD/dist/index.html"         # 7) 320-1440px, light/dark, Chromium + WebKit: overflow, 44px targets, 16px fields, contrast
"$PY" tools/test_extras.py "$PWD/dist/index.html"         # 8) charge log, calendar reminder (.ics), QR encoder
"$PY" tools/test_share.py "$PWD/dist/index.html"          # 9) share section: wa.me link, share sheet, copy, QR, A5 print
"$PY" tools/test_links.py "$PWD/dist/index.html"          # 10) every news/inline link: 44px tap area, nothing on top, opens
"$PY" tools/test_meta.py "$PWD/dist"                      # 11) og/twitter tags, og.png 1200x630, icons inline
echo "BUILD+TESTS OK -> dist/index.html"
