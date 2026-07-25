# EpOps Failure-Modes Reference Card

Single-page landscape infographic: eight failure modes of AI-augmented knowledge work.
Share it, print it, or load it into an agent's context.

**v1.2 (July 2026).** Design: *"The Field Ledger"*.

![The EpOps failure-modes reference card](EpOps-Failure-Modes_How-Knowledge-Systems-Rot_SalixAustral.png)

## Get the card

| File | Spec | Use |
|------|------|-----|
| [PDF](EpOps-Failure-Modes_How-Knowledge-Systems-Rot_SalixAustral.pdf) | landscape A4, text layer intact | print, attach, agent context |
| [PNG](EpOps-Failure-Modes_How-Knowledge-Systems-Rot_SalixAustral.png) | 2246×1588 (192 dpi) | screen, social |
| [PNG @3x](EpOps-Failure-Modes_How-Knowledge-Systems-Rot_SalixAustral@3x.png) | 3369×2382 (288 dpi) | print-grade, retina |

## What's on it

**The problem isn't that AI makes mistakes.** It's that knowledge systems rot —
structurally, predictably. Each mode attacks a stage of the pipeline that turns sources
into judgment; unchecked, they compound into *epistemic collapse*.

| # | Mode | Stage |
|---|------|-------|
| 1 | Epistemic monoculture | **Sources** — what enters |
| 2 | Temporal decay | **Sources** |
| 3 | Confidence laundering | **Transformation** — what gets rewritten |
| 4 | Degradation through transformation | **Transformation** |
| 5 | Provenance collapse | **Accumulation** — what persists |
| 6 | Compounding drift | **Accumulation** |
| 7 | Confidence theater | **Judgment** — what you decide on |
| 8 | Epistemic learned helplessness | **Judgment** |

Each entry: number, leaf-glyph, one-sentence description, `COUNTER` line.

The card names eight modes without presenting that as an upper bound — an open catalog,
not a closed list. It expands the taxonomy introduced in
[We Have DevOps, DataOps, MLOps. We Need EpOps.](https://epistemicengineering.substack.com/p/we-have-devops-dataops-mlops-we-need)

## Licence

| What | Licence | File |
|------|---------|------|
| The card — HTML, PDF, PNGs | **CC BY 4.0**, © Valentin Kotov | [LICENSE-CARD](LICENSE-CARD) |
| The build/QA scripts | **Apache-2.0** | [LICENSE](LICENSE) |

The card is © Valentin Kotov personally; Salix Austral publishes it and does not own it.
Share, translate, adapt — with credit:

> "How Knowledge Systems Rot — Eight failure modes of AI-augmented knowledge work"
> © Valentin Kotov, CC BY 4.0. Published by Salix Austral.

## Rebuilding

`epops-failure-modes-card.html` is the source of truth; everything else is generated.

```bash
pip install playwright pillow
playwright install chromium
python3 build_card.py
python3 check_card.py
```

`check_card.py` runs two gates: **geometric** (token-exact background at the corners,
nothing in the edge ring, ≥12mm ink margin on all sides) and **semantic** (banned vocab,
all 8 modes exactly once, ownership and licence lines, links, essay attribution,
open-catalog line, PDF text layer). Passing gates is necessary, not sufficient — look at
the PNG; pixel math can't see bad kerning or an ugly line break.

Editing notes:

- Don't fix a vertical overflow by shaving padding — widen the rail or cut copy. The
  12mm margin gate measures actual ink, not just spill.
- Don't replace the element-handle screenshot in `build_card.py` with a `clip=` capture:
  at `device_scale_factor` 2–3 the clip shears off the artboard. Gate 1's corner test
  catches the regression.

Design tokens (never approximate, never invent):

```css
--charcoal:  #2C2C2A   /* ink */
--evergreen: #174033   /* headings, numerals, glyphs, spine, links */
--cream:     #F5F1E8   /* warmer bg, used elsewhere in the system */
--soft:      #F8F6F1   /* THE card background — must match exactly */
--muted:     #888780   /* tracked-caps labels, kicker */
--body:      #5F5E5A   /* body text */
--divider:   #C5C0B0   /* hairlines */
```

Type: **Source Serif 4** + **Inter** (Google Fonts). The product mark is an inline SVG
path, never an SVG `<text>` element. Banned words: *leverage, transformative,
world-class, best-in-class, unleash, synergy* (Gate 2 greps). North star: simple, not a
poster.

## Files

```
epops-failure-modes-card.html    the source of truth — edit this
build_card.py                    render pipeline (PDF + PNG@2x + PNG@3x)
check_card.py                    two-gate QA
LICENSE                          Apache-2.0 — the two scripts
LICENSE-CARD                     CC BY 4.0 — the card, © Valentin Kotov
EpOps-Failure-Modes_….pdf/.png   built artifacts
```
