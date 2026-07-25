#!/usr/bin/env python3
#
# Copyright 2026 Valentin Kotov
# Licensed under the Apache License, Version 2.0. See LICENSE.
# (The card this script checks is licensed separately — see LICENSE-CARD.)
"""
check_card.py — EpOps card: the two-gate check.

GATE 1 — VISUAL/GEOMETRIC (runs against the rendered PNG)
  - background is token-exact (#F8F6F1) at all four artboard corners
  - nothing spills: zero content in the 6-16px edge ring
  - content is actually present (per-quadrant density), i.e. we didn't verify an
    empty crop
  - NOTE: passing Gate 1 programmatically is NECESSARY, NOT SUFFICIENT. You must
    still LOOK at the PNG. Pixel math cannot see bad kerning, a broken glyph, or
    an ugly line break.

GATE 2 — SEMANTIC (runs against the HTML source + PDF text)
  - banned vocabulary absent
  - all 8 failure modes present, exactly once each
  - licence + OWNERSHIP correct: card is (c) Valentin Kotov personally, CC BY 4.0.
    Salix Austral is the publishing practice, NOT the licensor.
  - both links present and clickable; version chip present
  - essay attribution: the card EXPANDS the essay's taxonomy, never reproduces
    or completes it; open-catalog line present (no completeness claim)

USAGE
  python3 check_card.py --src epops-failure-modes-card.html --dist .

  Gate 1 needs pillow. The PDF text-layer check uses pdftotext (poppler) if
  present, else pypdf; if neither is installed that one sub-check is skipped.
"""
import argparse, os, re, sys

BG = (0xF8, 0xF6, 0xF1)          # --soft : THE card background
TOL = 12

BANNED = ["leverage", "transformative", "world-class", "best-in-class",
          "unleash", "synergy"]

MODES = ["Epistemic monoculture", "Temporal decay", "Confidence laundering",
         "Degradation through transformation", "Provenance collapse",
         "Compounding drift", "Confidence theater",
         "Epistemic learned helplessness"]

STAGES = ["Sources", "Transformation", "Accumulation", "Judgment"]

TOKENS = {"--charcoal": "#2C2C2A", "--evergreen": "#174033", "--soft": "#F8F6F1",
          "--muted": "#888780", "--body": "#5F5E5A", "--divider": "#C5C0B0"}

ok = lambda m: print(f"  PASS  {m}")
bad = []
def fail(m):
    bad.append(m); print(f"  FAIL  {m}")


def gate1(png):
    print(f"\nGATE 1 — visual/geometric  [{os.path.basename(png)}]")
    try:
        from PIL import Image
    except ImportError:
        sys.exit("pillow not installed: pip install pillow --break-system-packages")
    im = Image.open(png).convert("RGB"); w, h = im.size
    isbg = lambda p: all(abs(p[i] - BG[i]) < TOL for i in range(3))

    corners = {"TL": (3, 3), "TR": (w - 4, 3), "BL": (3, h - 4), "BR": (w - 4, h - 4)}
    cut = [k for k, xy in corners.items() if not isbg(im.getpixel(xy))]
    if cut:
        fail(f"corner(s) not token-exact bg: {cut} "
             f"(#DDD9CE here == the clip-shear bug; use element-handle capture)")
    else:
        ok(f"all 4 corners == #F8F6F1  ({w}x{h})")

    ring = sum(1 for x in range(6, w - 6, 4) for y in (10, h - 11)
               if not isbg(im.getpixel((x, y)))) \
         + sum(1 for y in range(6, h - 6, 4) for x in (10, w - 11)
               if not isbg(im.getpixel((x, y))))
    (ok if ring <= 4 else fail)(f"edge-ring violations: {ring} (<=4 = antialias noise)")

    def dens(xa, xb, ya, yb):
        d = t = 0
        for y in range(ya, yb, 5):
            for x in range(xa, xb, 5):
                t += 1; d += not isbg(im.getpixel((x, y)))
        return round(100 * d / t, 1)
    rail   = dens(int(w*.05), int(w*.25), int(h*.05), int(h*.65))
    ledger = dens(int(w*.30), int(w*.95), int(h*.05), int(h*.95))
    (ok if rail > 3 else fail)(f"rail content density: {rail}% (>3% = present)")
    (ok if ledger > 3 else fail)(f"ledger content density: {ledger}% (>3% = present)")
    # --- minimum content inset (margin adequacy, not just spill) ---
    # A "no spill" pass is not the same as "has breathing room". A4 landscape is
    # 297mm/1123px, so 1px == 0.2645mm at 1x. Require >=12mm on the outer edges.
    scale = w / 1123.0
    MIN_MM = 12.0
    min_px = MIN_MM / 0.2645 * scale
    def first_content(axis, rng, other_rng):
        for i in rng:
            pts = ((i, j) if axis == "x" else (j, i) for j in other_rng)
            if any(not isbg(im.getpixel(p_)) for p_ in pts):
                return i
        return None
    left   = first_content("x", range(0, w // 2, 2), range(20, h - 20, 6))
    right  = w - 1 - (first_content("x", range(w - 1, w // 2, -2), range(20, h - 20, 6)) or 0)
    top    = first_content("y", range(0, h // 2, 2), range(20, w - 20, 6))
    bottom = h - 1 - (first_content("y", range(h - 1, h // 2, -2), range(20, w - 20, 6)) or 0)
    for name, px in (("left", left), ("right", right), ("top", top), ("bottom", bottom)):
        mm = (px / scale) * 0.2645
        (ok if px >= min_px else fail)(
            f"{name} margin: {mm:.1f}mm (min {MIN_MM}mm) — content inset {int(px/scale)}px @1x")

    # --- rail inner-balance: text->divider gap vs outer-left margin ---
    # A rail can clear the 12mm outer minimum while its text crowds the internal
    # divider. Require the two to be within ~4mm of each other so the pane reads
    # balanced rather than shoved against the rule.
    def _isdiv(p_): return all(abs(p_[i] - (0xC5,0xC0,0xB0)[i]) < 22 for i in range(3))
    def _isink(p_): return sum(p_) / 3 < 150
    divx = None
    for x in range(int(280*scale), int(360*scale)):
        if sum(1 for y in range(int(100*scale), int(700*scale), 3)
               if _isdiv(im.getpixel((x, y)))) > 120:
            divx = x; break
    if divx:
        rr = 0
        for y in range(int(120*scale), int(680*scale), 2):
            for x in range(divx - 2, int(40*scale), -1):
                if _isink(im.getpixel((x, y))): rr = max(rr, x); break
        inner_mm = ((divx - rr) / scale) * 0.2645
        outer_mm = (left / scale) * 0.2645      # 'left' computed in the margin block above
        gap = abs(inner_mm - outer_mm)
        (ok if gap <= 4 else fail)(
            f"rail balance: inner {inner_mm:.1f}mm vs outer {outer_mm:.1f}mm (delta {gap:.1f}mm, max 4)")
    print("  ----  now LOOK at the PNG. Gate 1 cannot see ugly.")


def _pdf_text(pdf):
    """Text layer of `pdf`, or None if no extractor is available.

    Tries poppler's pdftotext, then pypdf. Neither is a hard dependency — a
    missing extractor must skip this sub-check, never crash the whole run.
    """
    import subprocess
    try:
        return subprocess.run(["pdftotext", pdf, "-"],
                              capture_output=True, text=True).stdout
    except (FileNotFoundError, OSError):
        pass
    try:
        import pypdf
        return "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(pdf).pages)
    except Exception:
        return None


def gate2(html, pdf=None):
    print(f"\nGATE 2 — semantic  [{os.path.basename(html)}]")
    s = open(html, encoding="utf-8").read()
    body = re.sub(r"<!--.*?-->", "", s, flags=re.S)      # ignore source comments
    low = body.lower()

    hits = [b for b in BANNED if b in low]
    (ok if not hits else fail)(f"banned vocabulary: {hits or 'none'}")

    for m in MODES:
        n = body.count(m)
        if n != 1: fail(f"mode '{m}' appears {n}x (want exactly 1)")
    if not any(f"mode '{m}'" in b for b in bad for m in MODES):
        ok(f"all {len(MODES)} failure modes present exactly once")

    missing_stage = [st for st in STAGES if f">{st}<" not in body]
    (ok if not missing_stage else fail)(f"pipeline stages: {missing_stage or 'all 4 present'}")

    # --- ownership / licence ---
    if "© Valentin Kotov" in body or "&copy; Valentin Kotov" in body:
        ok("copyright holder = Valentin Kotov (personal)")
    else:
        fail("copyright holder is NOT Valentin Kotov — Salix Austral publishes "
             "the card, it does not own it")
    if re.search(r"Salix Austral\s*·\s*<a[^>]*creativecommons", body):
        fail("Salix Austral appears AS LICENSOR — must be publisher only, never owner")
    else:
        ok("Salix Austral not positioned as licensor")
    (ok if "CC BY 4.0" in body else fail)("licence: CC BY 4.0 stated")
    (ok if "creativecommons.org/licenses/by/4.0" in body else fail)("licence deed linked")
    (ok if re.search(r'class="v">v\d+\.\d+', body) else fail)("version chip present")

    for link in ["salixaustral.com", "epistemicengineering.substack.com"]:
        (ok if f'href="https://{link}' in body else fail)(f"clickable link: {link}")
    (ok if "Expands the taxonomy introduced in" in body else fail)(
        "essay attribution present (expands the essay's taxonomy, does not reproduce it)")
    (ok if "open catalog, not a closed list" in body else fail)(
        "open-catalog completeness guard present (no completeness overclaim)")

    if pdf and os.path.exists(pdf):
        txt = _pdf_text(pdf)
        if txt is None:
            print("  SKIP  PDF text layer — install poppler (pdftotext) or pypdf to check")
        else:
            # Flatten whitespace: a heading that legitimately WRAPS gets a newline injected
            # by the extractor, which would otherwise fail an exact-string match. Wrapping
            # is fine.
            flat = re.sub(r"\s+", " ", txt)
            n = sum(1 for m in MODES if m in flat)
            (ok if n == 8 else fail)(f"PDF text layer carries {n}/8 modes")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--src",  default="epops-failure-modes-card.html")
    ap.add_argument("--dist", default=".")
    ap.add_argument("--stem", default="EpOps-Failure-Modes_How-Knowledge-Systems-Rot_SalixAustral")
    a = ap.parse_args()

    png = os.path.join(a.dist, f"{a.stem}.png")
    pdf = os.path.join(a.dist, f"{a.stem}.pdf")
    if os.path.exists(png): gate1(png)
    else: fail(f"no PNG at {png} — run build_card.py first")
    gate2(a.src, pdf)

    print("\n" + ("BOTH GATES PASS (still: look at it)" if not bad
                  else f"{len(bad)} FAILURE(S) — fix before shipping"))
    sys.exit(1 if bad else 0)
