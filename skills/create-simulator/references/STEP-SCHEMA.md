# Step Schema — the `STEPS` array

`STEPS` is the **single source of truth for the run**. Every panel, the packet, the lit nodes and
zones, the progress bar, the counter and the audit clock all render from it. Never hard-code step
content anywhere else.

```js
const STEPS = [
  { n:1, node:'n-client', edge:'e1', zones:['z-client','z-edge'], tone:'az', pkt:'REQ', dur:600,
    chat:[ ... ], inspector:{ ... }, log:[ ... ] },
  ...
];
```

---

## 1. Required fields

| Field | Type | Meaning |
| --- | --- | --- |
| `n` | number | 1-based step number. Must run `1..N` in array order — the validator checks it, and it drives the log clock. |
| `node` | string | The node the step **lands on**. Gets the active glow; the packet parks here. |
| `zones` | string[] | Zone ids to hold lit. Everything else dims to 55%. May be `[]`. |

## 2. Movement

| Field | Default | Meaning |
| --- | --- | --- |
| `edge` | `null` | Edge id the packet flies along. `null` = the packet pulses in place on `node`. |
| `dur` | `700` | Flight time in ms. Long, meaningful crossings deserve 900–1300; short hops 400–600. |
| `pkt` | `''` | The packet's label. **3–4 characters.** `REQ` `PHI` `JOB` `ANS` `OK` `CQ`. |
| `tone` | `az` | `az` (cyan, ordinary) · `safe` (green, validated) · `warn` (yellow, sensitive). Colours the packet, the edge and the node together. |

## 3. Emphasis beats

| Field | Meaning |
| --- | --- |
| `hot` | Boundary id to light for the whole step. Use it on the step that actually crosses. |
| `beat` | `{ fail, pass, boundary }` — after the flight, flash `fail` red, then `pass` green (and light `boundary`). All three keys optional. This is the "it could have been dropped, but it wasn't" moment. |
| `chatAfter` | `true` plays the chat messages **after** the flight instead of before. Use it when the message is the *result* of the step. |

## 4. Panel payloads

One key per panel, named by the panel's `field` (which defaults to its `type`). A step may supply
any subset. Append panels accumulate; replace panels hold their last payload if a step gives none.

See `PANEL-PATTERNS.md` for the full shape of each payload.

| Key | Panel type | Behaviour |
| --- | --- | --- |
| `chat` | `chat` | append, typed |
| `log` | `log` | append, timestamped |
| `inspector` | `inspector` | replace |
| `code` | `code` | replace |
| `metrics` | `metrics` | replace |

---

## 5. Full example

```js
{ n:6, node:'n-check', edge:'e6', zones:['z-gate','z-audit'],
  tone:'safe', pkt:'CQ', dur:400,
  hot:'bnd1',
  beat:{ fail:'n-drop', pass:'n-check', boundary:'bnd1' },
  inspector:{ tone:'safe', toneLabel:'TYPED REQUEST', title:'Closed vocabulary · released',
    rows:[{t:'intent: lookup', k:true},
          {t:'identifiers: <span class="ok">0</span>', html:true}] },
  log:[{badge:'RELEASED', tone:'green',
        t:'crossing record @ the choke point &middot; <b>0</b> hits'}] },
```

---

## 6. Writing the run

**Aim for 8–14 steps.** Fewer and the walkthrough has no narrative; more and the audience loses the
thread. The reference simulator uses 12.

Shape the run as a round trip:

1. **The ask** — the human/caller acts. Chat panel does the talking.
2. **Reach for data** — the first hop. Ordinary tone.
3. **The sensitive moment** — `tone:'warn'`. Show in the inspector exactly what is now in play.
4. **The control** — the step where the interesting constraint applies. Give it your longest
   inspector payload; this is the slide people photograph.
5. **The crossing** — `hot` on the boundary, `beat` for the fail-closed alternative. Longest `dur`.
6. **Outside** — what the far side actually sees. Keep it deliberately small.
7. **The return** — long flight back, tone shifts.
8. **The answer** — `chatAfter:true` so the reply lands after the packet arrives.

### Copy rules

- **The inspector carries the argument.** It is the widest panel and the one that changes every
  step. If a step has nothing new to show there, ask whether it should be a step at all.
- **Show, don't assert.** `metformin ✓ on-list` beats "the drug was validated".
- **One idea per step.** If you are writing two sentences of `sub` copy, you have two steps.
- Keep every payload short enough to fit without scrolling at 1280×720.
- Entities and inline markup (`<b>`, `<code>`, `<i>`, `<span class="k">`) work everywhere; the chat
  typewriter types the plain text and swaps in the markup at the end.

---

## 7. `CONFIG`

```js
const CONFIG = {
  runLabel:   'Run it',                       // bottom-bar send button
  startLabel: 'Start simulation',             // intro button
  deck:       null,                           // {href:'My-Deck.html#12', label:'Slides'}
  clock:      { start:'09:41:10', step:4 },   // log timestamps: start, +N seconds per step
  autoplayMs: 5000,
  readyText:  'Ready. Press <b>Run it</b> to send …'
};
```

`--link-deck` fills in `deck` for you. When `deck` is set the *Slides* button appears; inside a
deck's iframe it posts `close-sim` to the parent rather than navigating, so fullscreen survives.

---

## 8. Extra node clicks

Every node that a step lands on is clickable automatically. For nodes that are never a landing node
but should still be clickable — a rejection state, a vocabulary list, an audit sink — add them:

```js
const NODE_STEPS_EXTRA = { 'n-reject':[1] };   // 0-based step indexes
```

---

## 9. Fields that do **not** exist

The reference simulator this engine was lifted from carries `kicker`, `title`, `body`, `safe` and
`shot` fields on each step. **The engine never read any of them** — they were left over from an
earlier design. They are not in this schema. Narrative belongs in the panels, where the audience
can actually see it. Per-step screenshots are out of scope: a simulator is a simulation, and mixing
in real screenshots undermines that.
