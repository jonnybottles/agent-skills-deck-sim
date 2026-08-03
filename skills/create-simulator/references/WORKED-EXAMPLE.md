# Worked Example — the reference simulator

The engine in this skill was lifted from a real, presented simulator: a 12-step walkthrough of a
single request moving through a compliance-constrained architecture, launched from the matching
deck. This is that artifact dissected, so you can see what "good" looks like before
you build your own.

> The reference file contains a **fabricated** patient profile used purely as demo content. Nothing
> in this skill reproduces it. Use your own invented values; never put real customer data in a
> simulator.

---

## 1. The scene

Five zones across the main band, left to right — the direction of travel is the argument:

| Zone | Tone | Reads as |
| --- | --- | --- |
| The agent surface | *neutral* | Where the human asks |
| The system of record | `blue` | Where the sensitive data lives |
| The control | `green` | The service that validates — widest zone |
| The outside-facing zone | `accent` | Which never sees the sensitive data |
| The public internet | `red` | Beyond the trust boundary |

Plus an **extra band** below holding the audit sink — visible in the intro, then quietly reused by
the enlarged canvas once the dock comes up.

Two boundary rules with chips in the headroom mark where the trust changes. The step that actually
crosses lights the first one with `hot`.

Nine nodes. Notice the shape vocabulary:
- **`round`** for actors and terminal states (the human, the public internet, the rejection).
- **`mono` names** for anything that is an identifier — service names, agent names.
- **`dashed`** for the one node that is a *question* rather than a thing ("anything off-vocabulary?").
- **`n-red round`** for the fail-closed state, hanging off a `kind:'bad'` edge.

The long return path is hand-routed with an explicit `d` — it threads back across four zones, which
no auto-router will do well. Everything else is auto-routed.

---

## 2. The panels

The proven trio at weights `28 / 37 / 27`:

1. **chat** — the agent playground. Two messages at step 1 (the ask, the acknowledgement), then
   silence for ten steps, then the final answer at step 12 with `chatAfter:true`. The silence is
   deliberate: the middle of the run is machinery, and the chat panel going quiet says so.
2. **inspector** — the widest panel, and the one that carries the argument. It changes on **every**
   step.
3. **log** — writes 4 records across 12 steps. The gaps matter as much as the entries.

---

## 3. The 12-step arc

| Step | Tone | Beat |
| --- | --- | --- |
| 1 | `az` | The ask, in plain language. Chat does the talking. |
| 2 | `az` | The only tool that reaches data. Short hop. |
| 3 | `warn` | **The sensitive payload arrives — and that is expected.** Inspector shows the full record. First log entry. |
| 4 | `safe` | **The key idea.** The longest inspector payload in the run — the mapping rows showing held → field → picked. `dur:900`. |
| 5 | `safe` | The control re-validates every value, server-side. |
| 6 | `safe` | `beat` fires: the reject flashes red, the pass flashes green, the boundary lights. Second log entry. |
| 7 | `safe` | **Only this crosses.** `dur:900`. Inspector shows the entire payload — and it is short. |
| 8 | `az` | The far side composes its work from the handed tokens only. No edge — pulses in place. |
| 9 | `az` | Out to the public internet. Third log entry. |
| 10 | `az` | Results come back — about a profile, not a person. |
| 11 | `warn` | **The long return.** `dur:1300` — the longest flight in the run, over the hand-routed path. |
| 12 | `az` | The answer, `chatAfter:true`, plus the final log entry. |

Read the tone column on its own: `az az warn safe safe safe safe az az az warn az`. That is the
whole story — sensitive, constrained, released, and sensitive again on the inside. The colour is
doing the arguing.

---

## 4. What to steal

- **Put the money step at 4 or 5, not at 1.** The audience needs the setup first.
- **Give the crossing the longest `dur`.** Slow the moment that matters.
- **Let the chat panel go quiet** while the machinery runs, then come back at the end.
- **The `beat` is the "it could have failed" beat.** One per simulator, on the control step.
- **Make the crossing payload visibly small.** The inspector at step 7 fits in five short lines, and
  that is the point — you can see there is nothing else in it.
- **Write the `note` line last.** It is the sentence the presenter will say out loud.

## 5. What not to copy

The reference file carries `kicker`, `title`, `body`, `safe` and `shot` fields on every step. **The
engine never read them.** They are leftovers from an abandoned second view mode. This skill's
schema drops them — see `STEP-SCHEMA.md` §9. If you find yourself wanting them, the content belongs
in a panel where the audience can see it.
