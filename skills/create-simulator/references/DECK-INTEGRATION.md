# Deck Integration — the marker contract

`scripts/new_sim.py --link-deck` wires a simulator into an HTML slide deck as a **fullscreen
overlay**: the deck gets a section-divider slide with an *Open the simulator* button, the simulator
opens in an `<iframe>` on top of the deck, and the simulator's *Slides* button posts a message back
to close it. Because nothing navigates away, fullscreen survives in both directions.

The companion **`create-html-deck`** skill produces decks that satisfy this contract out of the box.
Any other deck can be wired in too, as long as it meets the contract below.

```
python scripts/new_sim.py --link-deck "My-Deck.html" --sim "My-Sim.html" \
       --label "Solution" --word "Simulator"
```

The command **backs the deck up** to `My-Deck.html.bak` first and is **idempotent** — if the deck
already contains `id="simwrap"` it does nothing and exits 0.

---

## 1. Required markers

The deck HTML must contain all three. If any is missing, the command lists exactly which and exits
non-zero; `--force` overrides the check (the result may not work).

| Marker | The literal string checked | Why |
| --- | --- | --- |
| Slide container | `id="deck"` | Where the divider slide is injected. |
| A section divider | `s-divider` | The injected slide reuses the deck's existing divider styling, so the launcher looks native. |
| An IIFE-terminated engine | `})();` | The overlay JS is appended just inside the deck's own script closure so it shares the engine's scope. |

## 2. Symbols the injected JS expects

The overlay JS is spliced in at the **last** `})();` in the file, so it runs inside the deck engine's
closure. It references two names that must exist in that scope:

| Symbol | Shape | Used for |
| --- | --- | --- |
| `slides` | an array-like of slide elements, supporting `.findIndex()` and `.length` | finding the divider slide to return to on close |
| `go(index)` | function, 0-based slide index | navigating back after the overlay closes |

If your deck names these differently, either alias them before the injection point:

```js
const slides = mySlideList, go = myNavigate;
```

…or run with `--force` and hand-edit the injected block afterwards.

## 3. Optional insertion hints

These are not required — the tool falls back cleanly — but they place the injected markup more
neatly if present:

| Hint | Effect |
| --- | --- |
| `@media (prefers-reduced-motion` | overlay CSS goes just before it; otherwise before `</style>` |
| `<!-- /deck -->` | divider slide is injected just before it; otherwise after the last `</section>` |
| `<!-- presenter notes -->` or `<aside class="notes"` | overlay host `<div>` goes just before it; otherwise before `</body>` |

## 4. What gets injected

1. **CSS** — `#simwrap` (a fixed, full-viewport, `hidden` container), its `iframe` rule, and
   `.s-divider .dbtn` button styling.
2. **A divider slide** at the end of `#deck`, carrying the `--label` kicker, the `--word` display
   word, and an `<a class="dbtn" href="…">▶ Open the simulator</a>`.
   **Move this slide to where it belongs in your narrative** — it always lands at the end.
3. **The overlay host** — `<div id="simwrap" hidden><iframe id="simframe"></iframe></div>`.
4. **The wiring JS** — click handlers that lazily set the iframe `src` on first open, reveal the
   overlay, and focus it; plus a `message` listener for `{type:'close-sim'}` that hides the overlay
   and returns to the slide after the divider.

## 5. What happens to the simulator

If the simulator still has the default `deck: null` in its `CONFIG`, `--link-deck` rewrites it to
point back at the deck and the slide number of the injected divider:

```js
deck: {href:'My-Deck.html#14', label:'Slides'}
```

That makes the simulator's *Slides* button appear. Inside the iframe it posts `close-sim` to the
parent instead of navigating, so the overlay closes and fullscreen is preserved. Opened
standalone (not in an iframe), the same button navigates to the deck normally.

## 6. Relative paths

If the deck and simulator sit in the **same folder**, the button `href` is just the simulator's file
name — so the pair can be zipped, emailed, or moved together. If they are in different folders the
full path is used, and the pair is no longer portable. Keep them side by side.
