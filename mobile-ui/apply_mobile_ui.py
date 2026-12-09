#!/usr/bin/env python3
"""Apply the Android wrapper's mobile UI layer to a webcli static/ tree.

The wrapper's ONLY deviation from upstream webcli UI:
  1. copy mobile-ui/mobile.css into static/mobile.css
  2. add viewport-fit=cover to the viewport meta of the 5 HTML pages
  3. link mobile.css last in <head> (after upstream + inline styles)

Idempotent: safe to re-run after every webcli sync. cross_compile.sh runs
this after its static/ sync so local builds keep the layer; CI's build-apk
job uses the committed static/ directly.

Usage: apply_mobile_ui.py [static_dir]   (default: app/src/main/assets/static
relative to the repo root this script lives in)
"""
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGES = ["index.html", "circles.html", "cipher.html", "bridge.html", "swap.html"]
LINK = '<link rel="stylesheet" href="mobile.css?v=1">'


def main() -> int:
    if len(sys.argv) > 1:
        static = Path(sys.argv[1])
    else:
        static = HERE.parent / "app" / "src" / "main" / "assets" / "static"
    if not static.is_dir():
        print(f"ERROR: static dir not found: {static}")
        return 1

    shutil.copyfile(HERE / "mobile.css", static / "mobile.css")
    print("copied mobile.css ->", static / "mobile.css")

    for name in PAGES:
        page = static / name
        if not page.exists():
            print(f"WARNING: {name} missing, skipped")
            continue
        html = page.read_text(encoding="utf-8")
        orig = html

        # 1. viewport-fit=cover (needed for env(safe-area-inset-*) to engage)
        def add_fit(m: re.Match) -> str:
            tag = m.group(0)
            if "viewport-fit" in tag:
                return tag
            return tag[:-2] + ", viewport-fit=cover" + tag[-2:]

        html = re.sub(r'<meta name="viewport" content="[^"]*">', add_fit, html, count=1)

        # 2. link mobile.css last in <head>, once
        if "mobile.css" not in html:
            html = html.replace("</head>", LINK + "\n</head>", 1)

        if html != orig:
            page.write_text(html, encoding="utf-8")
            print(f"patched {name}")
        else:
            print(f"already up to date: {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
