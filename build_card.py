#!/usr/bin/env python3
#
# Copyright 2026 Valentin Kotov
# Licensed under the Apache License, Version 2.0. See LICENSE.
# (The card this script renders is licensed separately — see LICENSE-CARD.)
"""
build_card.py — EpOps Failure-Modes Reference Card: render pipeline.

Renders the landscape-A4 HTML card to:
  - PDF        (print / attach / agent-context)
  - PNG @2x    (192 dpi, 2246x1588) — screen, social
  - PNG @3x    (288 dpi, 3369x2382) — print-grade, retina

USAGE
  pip install playwright --break-system-packages && playwright install chromium
  python3 build_card.py [--src PATH_TO_HTML] [--outdir DIR] [--stem NAME]

WHY ELEMENT-HANDLE SCREENSHOTS (do not "simplify" this)
  page.screenshot(clip={'x':0,'y':0,...}) SHEARS the artboard off-axis at
  device_scale_factor 2-3: the body's `place-items:center` offset compounds with
  the scale factor, so a clip pinned to (0,0) no longer lands on the card. The
  symptom is a diagonally-shifted card with #DDD9CE backdrop bleeding into three
  corners. Fix: neutralize the centering + backdrop with injected CSS, then
  screenshot the `.page` ELEMENT by its handle — that captures its exact bounding
  box regardless of scale or centering.

The PDF path is unaffected by that bug (it goes through Chromium's print
pipeline, not the screenshot pipeline), but is kept here for one-command builds.
"""
import argparse, os, sys

# Injected before capture: kill the page-centering + backdrop so nothing bleeds
# into the raster, and drop the drop-shadow (a screen affordance, not print).
NEUTRALIZE = """
  html,body{
    background:#F8F6F1 !important; display:block !important;
    padding:0 !important; margin:0 !important;
    min-height:0 !important; place-items:initial !important;
  }
  .page{ box-shadow:none !important; margin:0 !important; }
"""

CARD_W, CARD_H = 1123, 794      # px artboard = landscape A4 at 96dpi
FONT_WAIT_MS   = 2800           # Google Fonts must load before capture
DEFAULT_SRC    = "epops-failure-modes-card.html"
DEFAULT_STEM   = "EpOps-Failure-Modes_How-Knowledge-Systems-Rot_SalixAustral"


def build(src, outdir, stem):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("playwright not installed. Run:\n"
                 "  pip install playwright --break-system-packages\n"
                 "  playwright install chromium")

    src = os.path.abspath(src)
    if not os.path.exists(src):
        sys.exit(f"source not found: {src}")
    os.makedirs(outdir, exist_ok=True)
    url = "file://" + src
    made = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch()

        # ---- PDF (print path; print_background required or the cream bg drops out)
        pg = browser.new_page()
        pg.goto(url); pg.wait_for_timeout(FONT_WAIT_MS)
        pdf_path = os.path.join(outdir, f"{stem}.pdf")
        pg.pdf(path=pdf_path, width="297mm", height="210mm", print_background=True,
               margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
        made.append(pdf_path)

        # ---- PNGs (element-handle capture; see docstring)
        for scale, suffix in ((2, ""), (3, "@3x")):
            p = browser.new_page(viewport={"width": CARD_W, "height": CARD_H},
                                 device_scale_factor=scale)
            p.goto(url); p.wait_for_timeout(FONT_WAIT_MS)
            p.add_style_tag(content=NEUTRALIZE)
            p.wait_for_timeout(300)          # let the injected CSS settle
            el = p.query_selector(".page")
            if el is None:
                sys.exit("no .page element found — is this the right HTML?")
            png_path = os.path.join(outdir, f"{stem}{suffix}.png")
            el.screenshot(path=png_path)
            made.append(png_path)

        browser.close()

    for m in made:
        print(f"  wrote {m}  ({os.path.getsize(m):,} bytes)")
    return made


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--src",    default=DEFAULT_SRC)
    ap.add_argument("--outdir", default=".")
    ap.add_argument("--stem",   default=DEFAULT_STEM)
    a = ap.parse_args()
    print(f"building {a.src} -> {a.outdir}/")
    build(a.src, a.outdir, a.stem)
    print("done. Now run: python3 check_card.py --src", a.src, "--dist", a.outdir)
