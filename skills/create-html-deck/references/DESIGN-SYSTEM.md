# Design System — Editorial Dark Deck

This is the reference for the look-and-feel baked into `assets/template.html`. The engine is
already complete and proven — **you author slide `<section>`s, the `NOTES` map, and the chrome
text only. Never edit the `:root` tokens, the CSS, or the `<script>` engine.** Changing those
breaks the fidelity that makes every deck look identical to the original.

---

## 1. Architecture

- **Single self-contained `.html` file. No external dependencies** (no CDN, no web fonts, no JS
  libraries). Fonts resolve through the system UI stack. This means a deck works offline and
  travels as one file.
- **The stage.** Everything lives inside `#stage`, a fixed **16:9** surface that scales to fit any
  window and letterboxes (`width:min(100vw,177.78vh); height:min(56.25vw,100vh)`).
- **Container-query typography.** `#stage` declares `container-type:size`, so all type and spacing
  use `cqh` / `cqw` units (percent of stage height/width). Text therefore scales perfectly with the
  stage at any resolution or when projected. **Always size things in `cqh`/`cqw`, never `px`.**

---

## 2. Color palette (`:root`)

### Surfaces (dark)
| Token | Hex | Use |
| --- | --- | --- |
| `--bg0` | `#06060a` | Page behind the stage |
| `--stage0` / `--stage1` | `#0b0b10` / `#100f17` | Stage radial-gradient stops |
| `--surface` / `--surface2` | `#15151c` / `#1a1a22` | Cards, raised panels |
| `--line` / `--line-soft` | `#2a2a35` / `#1e1e27` | Borders, row separators |

### Text (3-level hierarchy)
| Token | Hex | Use |
| --- | --- | --- |
| `--tx` | `#f4f4f7` | Primary text, titles, emphasized `<b>` |
| `--tx2` | `#abadba` | Body copy, secondary text |
| `--tx3` | `#73747f` | Captions, footnotes, muted detail |

### Cyan accent (the deck's signature color)
| Token | Value | Use |
| --- | --- | --- |
| `--accent-bright` | `#7fe9ff` | Brightest cyan — numerals, inline code, highlights |
| `--accent` | `#50e6ff` | Core accent cyan — bullets, borders, rules |
| `--accent-deep` | `#0a84d6` | Deep blue end of gradients |
| `--accent-grad` | `linear-gradient(100deg,#7fe9ff,#2fa9ee 55%,#0a84d6)` | **The** gradient — titles, rules, kicker tick, numerals |

### Four-tone accents (decorative here, semantic in the simulator)
`--tone-red #ef4b2b` · `--tone-green #86c214` · `--tone-blue #0f9ff0` · `--tone-amber #f7b520`.
In the deck they carry the hero motif and the terminal prompt. Don't use them for body content.
The companion `create-simulator` skill reuses the same four tokens as its **semantic** tone
system (rejection / validated / system-of-record / sensitive) — keep the values in sync so a deck
and its simulator read as one artifact.

---

## 3. Typography

- **Fonts:** `--serif` and `--sans` both resolve to the platform UI face via `system-ui`, with
  named desktop fallbacks after it; `--mono` is `ui-monospace` with the usual fallbacks. The
  "serif" token is the display face
  used for titles, hero, dividers, big figures, agenda numerals.
- **Type scale (all in `cqh`):** `--fs-kicker 1.85` · `--fs-title 6.6` · `--fs-title-sm 5.4` ·
  `--fs-hero 9.6` · `--fs-divider 17` · `--fs-lead 3.5` · `--fs-body 2.45` · `--fs-item 2.85` ·
  `--fs-sub 2` · `--fs-small 1.6` · `--fs-figure 11`.
- **Weights:** titles/hero/figures are weight **600**; body/lead is weight **300** (light). This
  light-body / semibold-display contrast is core to the editorial feel.

### Shared utility classes
| Class | Effect |
| --- | --- |
| `.kicker` | Uppercase eyebrow row with a gradient tick + mono slide number `.n`. Start most content slides with one. |
| `.title` / `.title-sm` | Display heading. Wrap secondary words in `<span class="soft">` (light gray) for the two-tone look. |
| `.grad` | Clips `--accent-grad` gradient into the text. Use on 1–2 emphasis words per slide, not whole sentences. |
| `.rule` | Short gradient underline that animates (`scaleX`) on slide entry. Place right after a `.title`. |
| `.lead` | Large light intro paragraph. `.lead.tight` reduces the top gap. |
| `.eyebrow` | Small cyan uppercase label inside panes/columns. |
| `code` / `.mono` | Monospace; inline code reads in `--accent-bright`. |

---

## 4. Atmosphere & depth (already in the engine)

- **Two drifting glows** (`.glow.g1`, `.glow.g2`) — blurred cyan radial blobs that slowly animate.
- **Grain overlay** — an inline SVG `feTurbulence` noise layer at low opacity / `soft-light` blend.
  Kills the flat "AI gradient" look and adds texture.
- **Stage gradient** — soft radial light from the top-left of the stage.
- **Card shadows** — diagrams/terminals sit on deep `box-shadow` + inset hairline for lift.

---

## 5. Chrome

- **Top-left brand slot (`.chrome-top`):** a neutral placeholder mark + "Your Brand" wordmark as
  inline SVG (`.brandmark`). Replace the wordmark with your own text or drop in your own inline
  SVG. You may empty the slot for an unbranded deck, but **keep the `.chrome-top` container** —
  the validator checks for it and the layout reserves the space.
  Never paste in a third party's logo you don't have the right to use.
- **Bottom bar (`.chrome-bot`):** `brandfoot` label (deck title · subtitle) · clickable **progress
  segments** · **counter** (`cur / total`) · prev/next **nav buttons**. All wired by the engine.
- **Hero motif:** an oversized, slowly floating cascade of four accent tiles (`.hero-motif`) on the
  title slide.

---

## 6. Motion system

- **Slide transition:** active slide fades/rises in (`opacity` + `translateY`/`scale`) over ~0.55s.
- **Staggered entrance:** any child marked `data-stagger` with `style="--i:N"` rises in sequence
  (`animation-delay: i*80ms + 120ms`). **Number `--i` in reading order**, starting at 0 on the kicker.
- **Rule grow:** `.rule` / `.hero-rule` scale in from the left on entry.
- **Divider pulse, terminal typewriter, blinking cursor:** built in for those slide types.
- **`prefers-reduced-motion`:** the engine disables all of the above and just cross-fades. Respect it
  — don't add motion that ignores it.

---

## 7. The JS engine (do not edit — just know what it gives you)

Loaded once at the bottom of the file. It automatically:

1. **Numbers slides.** Sets the counter `total` and rewrites every `.kicker .n` that contains a
   `NN / NN` pattern to the real `index / total`. So you can leave kicker numbers as a placeholder
   like `02 / 13`; the engine fixes them. (The total is derived from the number of `.slide`s.)
2. **Builds the progress bar** from the slide count; segments are clickable and show past/current.
3. **Navigation:** `←`/`→`, `PageUp`/`PageDown`, `Space`, `Home`/`End`, number keys **1–9** jump to a
   slide, plus on-screen prev/next and touch swipe.
4. **Speaker notes:** toggled with **N**. Content comes from the `NOTES` object keyed by **1-based
   slide number** — e.g. `NOTES = { 2: "…", 5: "…" }`. Escape closes the panel.
5. **Fullscreen** with **F**.
6. **Deep-linking:** the URL hash (`#3`) selects a slide and stays in sync as you navigate.
7. **Terminal typewriter:** any slide with class `s-terminal` types out the `CMD`/`OUT` strings
   defined near the top of the engine.
8. **Auto-hiding hint toast** showing the key bindings.

> Because numbering, progress, and the counter are all derived from the DOM, **adding or removing a
> `<section class="slide">` is all it takes to change the deck length** — nothing else to update.

---

## 8. Fidelity checklist (the rules the skill must follow)

- ✅ Author only: slide `<section>`s inside `#deck`, the `NOTES` map, and the three chrome strings
  (hero title/byline, `brandfoot`, page `<title>`).
- ❌ Never edit `:root` tokens, any CSS rule, or the `<script>` engine.
- ✅ Keep the `.chrome-top` brand slot container and the hero motif; swap the wordmark, don't
  delete the structure.
- ✅ Size everything in `cqh`/`cqw`; reuse existing classes instead of inline styles where possible.
- ✅ Give every animated element `data-stagger` + `style="--i:N"` in reading order.
- ✅ Use `.grad` / `.soft` for emphasis sparingly (1–2 words per heading).
- ✅ One self-contained file out — no external links, fonts, or scripts. Images go in as a local
  path or a `data:` URI inside the `.diagram` card.
