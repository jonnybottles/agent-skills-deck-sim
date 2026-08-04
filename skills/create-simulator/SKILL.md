---
name: create-simulator
description: >-
  Create a polished, self-contained, interactive HTML simulator — a step-through walkthrough
  that animates one request, transaction or workflow moving through an architecture diagram,
  in the create-html-deck skill's dark editorial style. Use whenever the user
  wants to "build a simulator", "make an interactive walkthrough", "an animated architecture
  diagram", "a step-by-step flow demo", "a live demo page", "show the request end to end", "a
  walkthrough like the flow one", or wants a companion piece their deck can launch. The user
  describes an architecture and a flow in chat; this skill compiles the SVG diagram from a JSON
  scene spec, authors the step script, and assembles ONE browser-ready .html file with an
  animated packet, live panels (chat, payload inspector, log, code, metrics), autoplay and
  keyboard control. It can also wire the simulator into an existing create-html-deck deck as a
  fullscreen overlay. Output is one self-contained HTML file — NOT a slide deck (use
  create-html-deck) and NOT a static diagram.
---

# Create an Interactive Simulator (`create-simulator`)

Build a **simulator**: a single self-contained `.html` file that walks an audience through one
request moving across an architecture, one step at a time. An SVG diagram on top, a dock of live
panels below, and an animated packet that carries the story between them.

This is the companion to `create-html-deck`. It shares the same design tokens on purpose — a deck
and its simulator must read as one artifact when the presenter alt-tabs, and `--link-deck` makes
the deck launch it in a fullscreen overlay.

> **Output:** ONE self-contained HTML file. No CDN, web fonts, libraries or `fetch` — it must work
> from `file://` and inside an `<iframe>`.

## When to use something else
| Want | Use |
| --- | --- |
| Slides | `create-html-deck` (in this repo) |
| An editable PowerPoint file | a PowerPoint-generating skill |
| A static, hand-drawn-style diagram | a diagramming skill |
| A React web app | a web-app scaffolding skill |

## Files in this skill
| File | Read it for |
| --- | --- |
| `assets/template.html` | The complete, proven engine — **copy this to start every simulator** (`--new` does it for you). Ships with a working 4-step starter. |
| `assets/scene.example.json` | The scene spec the starter is compiled from — copy and edit it. |
| `references/DESIGN-SYSTEM.md` | Palette, diagram visual language, tones, motion, and the **never-edit** rules. Read before authoring. |
| `references/SCENE-SPEC.md` | The JSON schema for zones / nodes / edges / badges / boundaries, plus layout and aspect rules. |
| `references/STEP-SCHEMA.md` | Every `STEPS` field, `CONFIG`, and how to shape the run. |
| `references/PANEL-PATTERNS.md` | The five panel types and copy-paste payloads for each. |
| `references/WORKED-EXAMPLE.md` | The reference 12-step simulator dissected — read this for pacing. |
| `references/DECK-INTEGRATION.md` | The marker contract a deck must satisfy for `--link-deck`. |
| `scripts/new_sim.py` | Scaffold · compile a scene · validate · wire into a deck. |

---

## Required workflow

All `scripts/`, `assets/` and `references/` paths below are relative to **this skill's folder**
(the directory containing this SKILL.md), not the project you are working in. Use `python3` where
`python` is not on the path.

### 1. Gather the brief
Confirm with the user (ask only for what's missing):
- **The architecture** — the components, and which trust/ownership zones they sit in. Left-to-right
  order is the direction of travel.
- **The one flow to simulate** — a single request end to end. Not a feature tour.
- **The point.** Every good simulator argues one thing ("the sensitive data never crosses",
  "the retry is idempotent"). Ask for it explicitly; it decides the tone colours and the pacing.
- **Who will see it.** A simulator shown to customers, partners or a public audience must not carry
  internal operational detail — throttle limits, quotas, internal hostnames, cost figures, security
  control specifics. **When in doubt, leave it out and say so.** "It's in a public repo" is not the
  same as "the user wants it on a slide."
- **Whether it pairs with a deck**, and if so which file.
- **Output path + file name** (default: the working directory, e.g. `Flow-Walkthrough.html`).

If they don't give a step list, **draft an 8–14 step outline and confirm it before building.**

### 2. Author the scene
Read `SCENE-SPEC.md`. Copy `assets/scene.example.json` and rewrite it: zones left to right, nodes
inside them, edges in travel direction, one badge per step. Let the compiler auto-place and
auto-route; only reach for explicit `x`/`y`/`d` when the auto result is wrong (long return paths
usually need an explicit `d`).

**Start from the default canvas** (`width 1272`, `height 352`, `headroom 36`). That geometry fills
the frame exactly. Growing `canvas.height` to "make room" makes the whole diagram *smaller* — size
nodes down instead. See *Sizing* in `SCENE-SPEC.md`.

### 3. Scaffold and compile
```
python scripts/new_sim.py --new   "path/to/My-Sim.html"
python scripts/new_sim.py --scene "my-scene.json" --into "path/to/My-Sim.html"
```
`--scene` rewrites only the marked `SCENE:` and `CANVAS:` regions and computes the canvas geometry.
It is idempotent — recompile as often as you like; your `CONFIG`/`PANELS`/`STEPS` are untouched.

Every compile reports the fit. Aim for this:
```
  on screen: 94.8 x 62.8 cq  ·  fills 100% of the usable width
  [fit] Good — the diagram fills the frame.
```
If it under-fills, the tool prints the exact `canvas.height` to use. **Compile and look at it in a
browser early** — scene geometry is far easier to judge by eye than by arithmetic.

### 4. Write the run
In the file, edit **only** these, all near the top of the engine script:
1. The page `<title>`.
2. **`CONFIG`** — run/start button labels, log clock, autoplay delay.
3. **`PANELS`** — 1 to 3 panels. Read `PANEL-PATTERNS.md`; the default chat / inspector / log trio
   at weights `28 / 37 / 27` is right for most simulators.
4. **`STEPS`** — one entry per step. Read `STEP-SCHEMA.md` and the pacing notes in
   `WORKED-EXAMPLE.md`. Also update `NODE_STEPS_EXTRA` for nodes that are never a landing node but
   should still be clickable.

### 5. Validate
```
python scripts/new_sim.py --validate "path/to/My-Sim.html"
```
It checks the file is self-contained and single-engine, that every `STEPS` reference resolves to a
real node / edge / zone / boundary, that badges match the step count **and don't overlap each
other**, that nodes sit inside their zones and don't collide with each other or a zone label, that
panel types are known, and that the canvas aspect and frame fill are right. Fix everything it flags.

### 6. Wire it into the deck (if there is one)
```
python scripts/new_sim.py --link-deck "My-Deck.html" --sim "My-Sim.html" --word "Simulator"
```
This injects the overlay CSS, a section-divider slide with an **Open the simulator** button, the
`<iframe>` host and the `close-sim` listener into the deck, backs the deck up first, is idempotent,
and points the simulator's *Slides* button back at the deck. **Move the injected divider slide to
where it belongs in the narrative** — it lands at the end of the deck.

The deck must satisfy the marker contract in `references/DECK-INTEGRATION.md`; decks built with
`create-html-deck` satisfy it out of the box. `--force` skips the check for a hand-rolled deck.

### 7. Hand off for review
Open it in the default browser (`Start-Process "<output>.html"` on Windows, `open`/`xdg-open`
elsewhere). Tell them the controls:
**Space / →** step, **←** back, **S** send from the top, **A** autoplay, **F** fullscreen, digits
jump, **Esc** reset, and that clicking any node or badge scrubs the run.

---

## Fidelity rules (do not break these)
- ✅ Author **only**: the scene JSON, `CONFIG`, `PANELS`, `STEPS`, `NODE_STEPS_EXTRA`, and the page
  `<title>`.
- ❌ **Never** edit `:root` tokens, any CSS rule, or anything below the `DO NOT EDIT` banner in the
  engine. They are what guarantee the look.
- ❌ **Never** hand-edit the `SCENE:` or `CANVAS:` regions — re-run `--scene`.
- ✅ It opens **paused**. Leaving the intro never auto-sends; only the run button or `S` sends.
  Don't change that — presenters need to talk over the intro.
- ✅ Keep tone meanings consistent (`az` ordinary, `safe` validated, `warn` sensitive) and packet
  labels to 3–4 characters.
- ✅ One self-contained file. Images as a local path or `data:` URI, never an external URL.
- ✅ Respect `prefers-reduced-motion` — the engine does; your copy must still make sense without
  motion.
- ❌ No customer data, secrets, real identifiers or credentials. Invent demo values.
- ❌ **No internal operational detail in an audience-facing simulator** — throttle limits, quotas,
  internal hostnames, cost figures, security control specifics. A simulator is a story about a
  request, not a runbook. If a node only exists to show infrastructure plumbing, cut it: the
  diagram should match what the audience is allowed to see.

## Quick start
```
python scripts/new_sim.py --new "path/to/My-Sim.html"
```
Open it — the starter runs out of the box. Then replace the scene, `PANELS` and `STEPS`, and
validate.
