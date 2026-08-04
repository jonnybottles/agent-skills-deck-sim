---
name: create-html-deck
description: >-
  Create a polished, self-contained HTML slide deck in a dark "editorial" style — deep charcoal
  surfaces, a cyan accent gradient, container-query 16:9 scaling, staggered entrance animations,
  speaker notes and deep-linking. Use whenever the user wants to build a presentation / slides /
  deck / slideshow that runs in the browser, or says "make slides", "create a deck", "build a
  presentation", "an HTML deck", or "dark editorial slides". The user describes a topic or outline
  in chat and this skill drafts the content and assembles a single browser-ready .html file
  (16:9, keyboard + touch navigation, progress bar, speaker notes, a replaceable brand slot) from
  a proven CSS+JS engine plus a library of ~14 slide layouts (hero, agenda, columns, capability
  map, split, pipeline, sizing, table, timeline, section divider, diagram, terminal, pricing).
  Output is one self-contained HTML file with no external dependencies — NOT a .pptx. Pairs with
  the create-simulator skill, embeddable in a deck as a fullscreen overlay.
---

# Create an Editorial HTML Deck (`create-html-deck`)

Build a presentation as a single self-contained `.html` file in a dark editorial style: a cyan
accent gradient, container-query 16:9 scaling, staggered entrance animations, a progress bar,
keyboard/touch navigation, speaker notes, and deep-linking. The user describes the topic/outline in
chat; **you draft the content and assemble the deck.**

> **Output:** ONE self-contained HTML file (open in any browser, present full-screen with **F**).
> No CDN, web fonts, or libraries. This is **not** a `.pptx` — if the user explicitly wants editable
> PowerPoint, use a PowerPoint-generating skill instead.

## Trigger phrases
Use this skill when the user asks for any of the following or equivalent phrasing:
- "make slides" / "create a deck" / "build a presentation" / "a slideshow"
- "an HTML deck" / "browser slides" / "same style as that presentation"
- "dark editorial slides" / "a deck I can present from a single file"

## Files in this skill
| File | Read it for |
| --- | --- |
| `assets/template.html` | The complete, proven engine — **copy this to start every deck.** CSS tokens + JS + chrome + a 4-slide starter (hero / content / divider / terminal). |
| `references/DESIGN-SYSTEM.md` | Palette, typography, motion, the brand slot, and the **never-edit** fidelity rules. Read before authoring. |
| `references/SLIDE-PATTERNS.md` | Copy-paste snippet for each of the ~14 slide layouts + when to use each. Read before authoring. |
| `scripts/new_deck.py` | Scaffold a new deck from the template and/or **validate** a finished deck's structure. |

## Required workflow

All `scripts/`, `assets/` and `references/` paths below are relative to **this skill's folder**
(the directory containing this SKILL.md), not the project you are working in. Use `python3` where
`python` is not on the path.

### 1. Gather the brief
Confirm with the user (ask only for what's missing):
- **Topic / purpose** and **audience** (technical session, exec briefing, etc.).
- **Presenter name + role + org** for the hero byline, and the **brand slot** wordmark.
- **Outline** — the sections/slides they want. If they don't give one, **draft a 6–12 slide outline
  and confirm it before building.**
- **Output path + file name** (default: the current working directory, kebab-or-Title-case name like
  `My-Topic.html`).

### 2. Draft slide content
For each slide, write tight, presentation-grade copy (short headings, light body, 1–2 emphasis
words). Don't dump paragraphs — this style favors scannable lines. Read `DESIGN-SYSTEM.md` first so
emphasis (`.grad` / `.soft` / bold) and hierarchy match the house style.

### 3. Map each slide to a layout
Pick the best pattern per slide from `SLIDE-PATTERNS.md`. A typical deck:
`hero → agenda → a few content layouts (list / cols / split / aimap / timeline / pipe / tbl / sizing)
→ section divider(s) → diagram → pricing → terminal (Q&A)`.

### 4. Assemble the file
1. **Copy** `assets/template.html` to the chosen output path/name (use the file tools; do not relink
   anything — it must stay one self-contained file).
2. Set the page `<title>` and the bottom-left `brandfoot` text to the deck name.
3. Set the **brand slot** wordmark in `.chrome-top` (or empty it — but keep the container).
4. Fill in the **hero** slide (title, gradient subtitle, byline).
5. **Replace the starter slides** inside `<div id="deck"> … </div><!-- /deck -->` with your authored
   `<section class="slide">` blocks, copied from `SLIDE-PATTERNS.md` and filled with content.
   - Keep a `.kicker` → `.title` → `.rule` at the top of most content slides.
   - Number every animated element with `data-stagger style="--i:N"` in reading order.
   - Leave kicker numbers as `NN / NN` placeholders — the engine rewrites them.
6. Add **speaker notes** to the `NOTES` object near the top of the `<script>` engine, keyed by the
   1-based slide number.
7. If you used the terminal slide, edit the `CMD` / `OUT` strings in the engine to fit the topic.

### 5. Validate
Run the validator and fix anything it flags:
```
python scripts/new_deck.py --validate "<output>.html"
```
It confirms the file is self-contained (no external `http(s)` assets), has `#stage`/`#deck` and the
brand slot, exactly one engine `<script>`, at least 2 `.slide` sections, and balanced
`data-stagger` markup.

### 6. Hand off for review
Open the finished deck in the default browser so the user can review it
(`Start-Process "<output>.html"` on Windows, `open`/`xdg-open` elsewhere). Tell them the controls:
**← / →** navigate, **N** notes, **F** fullscreen, number keys jump, click the progress bar.

### 7. Pair it with a simulator (optional)
If the deck explains an architecture or a flow, the companion `create-simulator` skill builds an
interactive step-through walkthrough that this deck can launch as a fullscreen overlay:
```
python ../create-simulator/scripts/new_sim.py --link-deck "My-Topic.html" --sim "My-Sim.html"
```
The markers that make a deck linkable are documented in
`../create-simulator/references/DECK-INTEGRATION.md`; decks from this template satisfy them.
The `../create-simulator/` paths assume both skills are installed side by side in the same skills
directory (as the README instructs); if not, skip this step or point at the script directly.

## Fidelity rules (do not break these)
- ✅ Author **only**: slide `<section>`s, the `NOTES` map, the hero title/byline, the brand slot
  wordmark, the `brandfoot`, the page `<title>`, and (if used) the terminal `CMD`/`OUT`.
- ❌ **Never** edit the `:root` tokens, any CSS rule, or the JS engine. They are what guarantee the
  look — changing them defeats the purpose of the skill.
- ✅ Keep the `.chrome-top` brand slot container and the hero motif. Swap the wordmark for the
  user's own; **never paste in a third party's logo without the right to use it.**
- ✅ Size in `cqh`/`cqw`, reuse existing classes, keep it one self-contained file.
- ✅ Images: local file path or `data:` URI inside the `.diagram` card — never an external URL.
- ❌ No customer data, secrets, or private content unless the user explicitly provides it.

## Quick start (scaffold an empty deck)
```
python scripts/new_deck.py --new "path/to/My-Topic.html"
```
Then open it, replace the starter slides with patterns from `SLIDE-PATTERNS.md`, and validate.
