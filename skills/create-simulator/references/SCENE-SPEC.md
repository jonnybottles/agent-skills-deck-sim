# Scene Spec — the JSON that compiles to the diagram

`scripts/new_sim.py --scene scene.json --into sim.html` compiles this file into the SVG and
rewrites the `#canvas` CSS. **The generated regions are marked `SCENE:` and `CANVAS:` — never edit
them by hand; change the JSON and recompile.**

A worked file ships at `assets/scene.example.json` (it is the scene the template is built from).

---

## 1. Top level

```jsonc
{
  "label": "Order request flow",              // SVG aria-label
  "canvas": { "width": 1272, "height": 352, "headroom": 36 },
  "extra":  { "height": 88 },                 // optional intro-only band, default 0
  "zones":      [ ... ],
  "boundaries": [ ... ],                      // optional
  "nodes":      [ ... ],
  "edges":      [ ... ],
  "badges":     [ ... ]                       // optional; edges can carry their own
}
```

### `canvas`
Defines the **main band** — the part of the diagram that stays visible once the dock is up.

| Key | Default | Meaning |
| --- | --- | --- |
| `width` | `1272` | viewBox width. Keep 1272 unless you have a reason; the type sizes are tuned to it. |
| `height` | `352` | Bottom of the main band. Zone boxes run `y=14` to `y=height`. **Keep `headroom + height` ≈ `0.305 × width`** (388 for width 1272) or the diagram shrinks — see *Sizing* below. |
| `headroom` | `0` | Space **above** `y=0`, for boundary chips. Use `36` if you have chips. |

With the default 352 you get **338 units of zone height**, of which ~274 is usable for stacked
nodes after the zone label block. That comfortably fits four nodes at ~54 units each. This is the
proven geometry — start here and only change it if the layout genuinely cannot fit.

### `extra`
An optional band below the main band, for content that is **intro-only** — an audit sink, a
"meanwhile" side-note. Anything in it must carry `"band": "extra"`. Set `height: 0` (or omit) if you
don't want one.

The compiler emits `viewBox = "0 -headroom width (headroom + height + extra.height)"` and sizes
`#canvas` so the **main band** clears the dock while the region keeps the viewBox aspect exactly
(zero letterbox). You never compute this yourself.

### Sizing: the one rule that matters

**The on-screen size of the diagram is set by the MAIN band height alone.** Screen height above the
dock is fixed (~51.4cqh). The taller your main band in viewBox units, the more units get squeezed
into that fixed height — so the diagram renders *smaller*.

> **main band (`headroom + canvas.height`) should be ≈ `0.305 × canvas.width`.**
> For the default width 1272 that is **388** — e.g. `headroom 36` + `height 352`.

Two consequences that are easy to get backwards:

- **The extra band is free.** It does not change the visible size at all. Both `main_frac` and the
  aspect scale with it and the effect cancels. Use it freely for intro-only content.
- **A taller main band does not give you "more room" — it shrinks everything.** If your layout does
  not fit in ~338 units of zone height, reduce node heights rather than growing the canvas.

You do not have to do this arithmetic: **`--scene` reports the fit on every compile** and, when the
diagram under-fills, prints the exact `canvas.height` to use:

```
  on screen: 94.8 x 62.8 cq  ·  fills 100% of the usable width
  [fit] Good — the diagram fills the frame.
```

`--validate` warns if a finished file fills less than 85%.

---

## 2. Zones

Laid out left to right automatically. Give each a `span` (a flex weight); the compiler divides the
width, leaving an 8-unit outer gutter and 12-unit gaps.

```jsonc
{ "id": "z-edge", "label": "Edge", "sub": "a service, not an agent",
  "tone": "green", "span": 2 }
```

| Key | Notes |
| --- | --- |
| `id` | Referenced by `STEPS[].zones`. Convention: `z-*`. |
| `label` / `sub` | Uppercase label + small subtitle. Entities and markup pass through. |
| `tone` | `blue` · `green` · `red` · `violet` · `accent` (alias `azure`) · omit for neutral. See DESIGN-SYSTEM §4. |
| `span` | Relative width. Default `1`. |
| `band` | `"extra"` to put the zone in the intro-only band. |
| `x` `y` `w` `h` | Explicit override in viewBox units — skips auto-layout entirely. |

---

## 3. Nodes

Nodes auto-stack **vertically inside their zone**, evenly spaced below the zone label block.
Declaration order is top-to-bottom order.

```jsonc
{ "id": "n-gateway", "zone": "z-edge", "tone": "green", "h": 92,
  "tag": "SERVICE", "name": "api-gateway", "mono": true,
  "sub": ["re-validates <b>every</b> field, server-side"] }
```

| Key | Notes |
| --- | --- |
| `id` | Referenced by `STEPS[].node` and `beat`. Convention: `n-*`. |
| `zone` | Which zone it lives in (required unless you give `x`/`y`). |
| `tag` | Optional tiny mono pill: `AGENT`, `SERVICE`, `MCP`, `WORKER`… |
| `name` | The bold headline. Markup and entities pass through. |
| `mono` | `true` renders `name` in Cascadia — use it for anything that is an identifier. |
| `sub` | A string or an array of strings, one `.nsub` line each. |
| `tone` | `blue` · `green` · `red` · `violet` · omit for neutral. |
| `round` | Pill shape, centred text. Use for actors and terminal states. |
| `dashed` | Dashed border. Use for a question or a conditional. |
| `w` `h` | Size. `w` defaults to the zone width minus padding; `h` defaults to 78. |
| `x` `y` | Explicit position — skips auto-layout. Required for `band: "extra"` nodes. |
| `band` | `"extra"` for the intro-only band. |
| `aria` | Override the accessible label (otherwise derived from `name`). |

**Sizing tip.** The zone gives roughly `zone.h − 64` units of usable height. If you stack three
nodes into 338, keep the total node height under ~250 or the connecting edges become stubs.

---

## 4. Edges

Authored **in travel direction** — `from` is where the packet starts.

```jsonc
{ "id": "e2", "from": "n-gateway", "to": "n-worker",
  "badge": { "step": 3, "t": 0.5, "dy": -16 } }
```

| Key | Notes |
| --- | --- |
| `id` | Referenced by `STEPS[].edge`. Convention: `e*`. |
| `from` / `to` | Node ids. |
| `kind` | `""` (default cyan) · `dashed` · `soft` (violet, audit writes) · `bad` (red, reject path). Also picks the arrowhead. |
| `fromSide` / `toSide` | `left` · `right` · `top` · `bottom`. Omit and the compiler picks by relative position. |
| `fromT` / `toT` | `0..1` along that side, default `0.5`. Use to fan several edges off one node. |
| `bow` | Curve strength, default `0.38` of the span. Lower = flatter. |
| `d` | **Explicit SVG path**, wins over everything. For hand-tuned long return routes. |
| `band` | `"extra"`. |
| `badge` | Inline badge for the step this edge carries — see below. |

**Routing.** The compiler anchors at the border midpoint of the chosen sides and emits a cubic whose
control points extend along the outward normals. Facing sides with a small perpendicular offset
collapse to a straight line. A right-to-left return over a long distance produces an S — for those,
give an explicit `d` (the example scene's `e3` shows the pattern).

---

## 5. Badges

Every step needs **exactly one** badge; the validator enforces it. Put a badge inline on the edge
that carries the step, or in the top-level `badges` array for steps with no edge.

```jsonc
// inline: at the midpoint of e2, nudged up
{ "badge": { "step": 3, "t": 0.5, "dy": -16 } }

// top-level: above a node (a step that pulses in place)
{ "step": 2, "node": "n-gateway", "dy": -2 }

// top-level: absolute, for an edge with an explicit d
{ "step": 4, "x": 608, "y": 334 }
```

| Key | Notes |
| --- | --- |
| `step` | 1-based step number. Required. |
| `edge` + `t` | Fraction along the edge. Not available for edges with an explicit `d`. |
| `node` | Places it centred above the node. |
| `x` / `y` | Absolute viewBox coordinates. |
| `dx` / `dy` | Nudge, applied after any of the above. |

Badges are drawn **before** nodes, so a badge that lands on a node sits behind it — nudge it clear.

**Short inter-zone edges are the usual trap.** An edge between two adjacent zones may only be ~35
units long, so its midpoint badge lands on the zone border or on top of the next badge. Leave a
real channel: keep nodes ~90–120 units back from the zone edge they fire across, then badges have
somewhere to sit. `--validate` fails the build if two badges are within 26 units (one would be
invisible) and warns under 40.

---

## 6. Boundaries

Vertical dashed rules with an optional two-line chip in the headroom.

```jsonc
{ "id": "bnd1", "x": 866, "tone": "green",
  "chip": ["The", "boundary"], "chipW": 76 }
```

| Key | Notes |
| --- | --- |
| `id` | Referenced by `STEPS[].hot` and `beat.boundary`. |
| `x` | viewBox x. |
| `tone` | `green` or `red`. |
| `chip` | Array of lines; omit for a bare rule. Needs `canvas.headroom` ≥ 36. |
| `chipW` | Chip width, default 80. |
| `y1` / `y2` | Line extent; defaults span the headroom to the main-band bottom. |

---

## 7. Workflow

```
python scripts/new_sim.py --new   "My-Sim.html"
python scripts/new_sim.py --scene "my-scene.json" --into "My-Sim.html"
python scripts/new_sim.py --validate "My-Sim.html"
```

Recompiling is safe and idempotent: it only rewrites the two marked regions, leaving your `CONFIG`,
`PANELS` and `STEPS` untouched. Iterate — compile, look at it in a browser, nudge the JSON, compile
again.

The validator will tell you if a node escaped its zone, if two nodes overlap, if a step points at an
id that isn't in the scene, if badge count doesn't match `STEPS.length`, or if the `#canvas` aspect
has drifted from the viewBox.
