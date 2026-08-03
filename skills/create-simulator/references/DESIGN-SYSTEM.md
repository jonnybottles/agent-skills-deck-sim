# Design System — Interactive Simulator (editorial dark)

The engine in `assets/template.html` is complete and proven. **You author the `CONFIG` block, the
`PANELS` array, the `STEPS` array, and the scene JSON. Never edit `:root`, any CSS rule, or the
engine.** Everything below is reference so you know what you are allowed to reach for.

This file is **self-sufficient** — everything you need to author a simulator is here. The tokens
are deliberately identical to the companion `create-html-deck` engine so a deck and its simulator
read as one artifact when the presenter alt-tabs. If you are also building the deck, its layout
patterns are in `../create-html-deck/references/SLIDE-PATTERNS.md`; sections 2–3 below are the same
palette and type scale, so you never need to read the deck's design system to build a simulator.

---

## 1. Architecture

- **One self-contained `.html` file.** No CDN, no web fonts, no libraries, no `fetch`. It must open
  from `file://` and from inside a deck's `<iframe>`.
- **The stage.** Everything lives in `#stage`, a fixed **16:9** surface that scales to any window
  (`width:min(100vw,177.78vh); height:min(56.25vw,100vh)`).
- **Container-query units.** `#stage` declares `container-type:size`, so all layout is in `cqh` /
  `cqw`. **Never use `px`** outside the SVG scene (which has its own viewBox coordinate space).
- **Two regions:** the diagram `#canvas` on top, the `#dock` of panels below, plus `.chrome-bot`.

### Vertical budget (do not fight it)

| Region | Position |
| --- | --- |
| `#canvas` (normal) | `top:1.8cqh`, height computed by the compiler |
| `#dock` | `top:57.4cqh`, `height:37.8cqh` |
| `.chrome-bot` | `bottom:.9cqh` |
| `#canvas` (intro) | `top:3cqh`, `97cqw × 82cqh` |

In **intro** mode the dock and bottom chrome fade out and the diagram takes the page. That is why a
scene can have an **extra band** below its main band: content marked `"band": "extra"` is visible
only during the intro, and the enlarged normal-mode canvas quietly reuses that space.

---

## 2. Colour palette (`:root`)

### Surfaces
| Token | Hex | Use |
| --- | --- | --- |
| `--bg0` | `#06060a` | Page behind the stage |
| `--stage0` / `--stage1` | `#0b0b10` / `#100f17` | Stage radial-gradient stops |
| `--surface` / `--surface2` | `#15151c` / `#1a1a22` | Node shells, panels, panel headers |
| `--line` / `--line-soft` | `#2a2a35` / `#1e1e27` | Borders, row separators |

### Text
| Token | Hex | Use |
| --- | --- | --- |
| `--tx` | `#f4f4f7` | Primary text, node names, emphasised `<b>` |
| `--tx2` | `#abadba` | Body copy, node subtitles |
| `--tx3` | `#73747f` | Captions, timestamps, muted detail |

### Cyan accent
`--accent-bright #7fe9ff` · `--accent #50e6ff` · `--accent-deep #0a84d6` ·
`--accent-grad linear-gradient(100deg,#7fe9ff,#2fa9ee 55%,#0a84d6)`.

### Four-tone accents — used semantically here
`--tone-red #ef4b2b` (rejection / outside) · `--tone-green #86c214` (validated / safe) ·
`--tone-blue #0f9ff0` (systems of record) · `--tone-amber #f7b520` (sensitive) ·
`--violet #bda4ff` (audit / telemetry).

Unlike the deck — where these four are decorative — the simulator uses them as the
**semantic tone system**. Keep the meanings consistent within a scene.

---

## 3. Typography

`--serif` / `--sans` resolve to the platform UI face via `system-ui`, with named desktop
fallbacks after it; `--mono` is `ui-monospace` with the usual fallbacks. Dock type scale:
`--fs-kicker 1.85cqh` · `--fs-body 2.45cqh` · `--fs-sub 2cqh` ·
`--fs-small 1.6cqh`. Inside the SVG, type is in viewBox `px` and already set by the node classes —
don't override it.

---

## 4. Diagram visual language

### Zones — the containers
`.zone` + a tone class. Dim to 55% when a step is active and not in `zones`.

| Scene `tone` | Class | Reads as |
| --- | --- | --- |
| *(omit)* | — | Neutral / default |
| `blue` | `.z-blue` | System of record, trusted infrastructure |
| `green` | `.z-green` | The control, the thing that validates |
| `red` | `.z-red` | Outside the boundary, untrusted |
| `violet` | `.z-purple` | Audit, telemetry, evidence |
| `accent` | `.z-az` | The accent zone — where the interesting work happens (`azure` is an accepted alias) |

### Nodes — the boxes
`.node` shells are HTML inside `<foreignObject>`, so the copy can use `<b>`, `<code>`, `<i>` and
entities. Anatomy top to bottom: `.ntag` (tiny mono pill) → `.nname` (bold, add `mono` for
identifiers) → one or more `.nsub` lines.

Tones: `blue` / `green` / `red` / `violet` (`.n-blue` …), plus modifiers `round` (pill, centred) and
`dashed` (a question or a conditional).

### Edges — the paths
`.edge` base, plus `kind`: `dashed` (an optional/implied hop), `soft` (violet, for audit writes),
`bad` (red, the reject path). The active edge gets `.flowing` — an animated dash with a glow, tinted
by the step's `tone`.

### Boundaries — the vertical rules
`.bline.b1` (green) / `.b2` (red) with an optional `.bchip` label floating above the zone row in the
viewBox headroom. A step can light one with `hot: 'bnd1'`.

### The packet — the travelling label
A single `#packet` group. Each step sets its label (`pkt`) and colour (`tone`), then it flies along
the step's `edge` or pulses in place. **This is the thing the audience follows.** Keep labels to
3–4 characters.

### Step badges
`.snum` circles numbered `1..N`. The current one glows, past ones dim. Clicking one scrubs the run.
The compiler emits exactly one per step.

### Tones — the semantic spine
| `tone` | Colour | Meaning |
| --- | --- | --- |
| `az` *(default)* | Cyan | Ordinary traffic |
| `safe` | Green | Validated / constrained / proven |
| `warn` | Yellow | Sensitive payload — the thing you must not leak |

---

## 5. Panel anatomy

Each panel is `.panel.p-<type>` with a `.phead` (title · **subtitle**) and a scrolling `.pbody`.
Panels are built by the engine from `PANELS`; widths come from each panel's `weight` as `fr` units.
See `PANEL-PATTERNS.md` for the five types and their payloads.

Two behaviours matter:
- **append** panels (`chat`, `log`) accumulate across the run and are replayed on scrub.
- **replace** panels (`inspector`, `code`, `metrics`) show the current step's payload and hold the
  previous one if a step supplies none.

---

## 6. Motion

- **Packet flight** eases along the real SVG path (`getPointAtLength`), duration from `dur`.
- **Node glow** pulses on the active node, tinted by tone.
- **Edge dashflow** animates the active edge.
- **Chat typing** reveals plain text then swaps in the rich HTML, so markup never types out.
- **Row entrance** (`rowin`) for log and metric rows; **panel swap** for replace panels.
- **Beat flash** — the optional `beat` fires a red flash on the failure node, then a green flash on
  the pass node, optionally lighting a boundary.
- **`prefers-reduced-motion`** disables every one of these. The engine already handles it; any copy
  you write must still make sense without motion.

---

## 7. What the engine gives you (do not edit — just use)

1. **Intro state** — diagram only, big *Start simulation* button. Leaving the intro always lands in
   the run view **paused**; nothing is ever sent until the operator asks.
2. **Step runner** — `playStep` handles chat, flight, beat, then commits panels.
3. **Pure scrub** — `renderStateAt(i)` rebuilds every panel from `STEPS[0..i]`, so clicking a badge,
   a node, a progress segment, or pressing ← is always consistent.
4. **Progress bar, counter, autoplay** — all derived from `STEPS.length`.
5. **Deep-linking** — `#4` opens directly at step 4, skipping the intro; the hash stays in sync.
6. **Deck integration** — if `CONFIG.deck` is set, the *Slides* button appears; inside a deck's
   iframe it posts `close-sim` to the parent instead of navigating, so fullscreen survives.
7. **Keyboard** — `Space`/`→` step, `←` back, `S` send from the top, `A` autoplay, `F` fullscreen,
   digits jump, `Home`/`Esc` reset, `End` jump to the last step.

---

## 8. Fidelity checklist

- ✅ Author only: `CONFIG`, `PANELS`, `STEPS`, the page `<title>`, and the scene JSON.
- ❌ Never edit `:root` tokens, any CSS rule, or anything below the `DO NOT EDIT` banner.
- ❌ Never hand-edit the `SCENE:` or `CANVAS:` regions — re-run `--scene`.
- ✅ One self-contained file. No external URL, font, script, or `fetch`.
- ✅ Keep tone meanings consistent; keep packet labels to 3–4 characters.
- ✅ Every step needs exactly one badge in the scene — the validator checks it.
- ✅ Run `python scripts/new_sim.py --validate <file>` before handing off.
- ❌ No customer data, secrets, or real identifiers unless the user explicitly provides them.
