# agent-skills-deck-sim

Two agent skills that turn a chat description into **one self-contained HTML file** you can present
from: a dark editorial slide deck, and an interactive **simulator** that walks an audience through a
single request moving across an architecture, one step at a time.

They share a design system on purpose, so a deck and its simulator read as one artifact — and the
simulator can be launched from the deck as a fullscreen overlay.

| Skill | Builds |
| --- | --- |
| [`create-html-deck`](skills/create-html-deck) | A 16:9 browser slide deck — ~14 layouts, staggered entrance animations, progress bar, speaker notes, deep-linking. |
| [`create-simulator`](skills/create-simulator) | A step-through walkthrough — an SVG architecture diagram with an animated packet flying node to node, above a dock of live panels (chat, payload inspector, log, code, metrics). |

Everything is **one HTML file**. No CDN, no web fonts, no libraries, no `fetch`. They open from
`file://`, work offline, and travel as a single attachment.

---

## Why a simulator

A static architecture diagram shows you the boxes. It cannot show you the interesting part — *what
moves between them*. A simulator answers the questions a diagram provokes:

- What exactly is in the payload at this hop?
- What crosses this trust boundary, and what doesn't?
- What gets written to the logs at each step?
- What would the user actually see while all this happens?

The audience follows **one request** instead of reading a topology, and colour carries the argument:
ordinary traffic is cyan, validated is green, sensitive is amber. Read a run's tone sequence on its
own and you have the whole story.

It opens **paused** — presenters need to talk over the intro before anything moves.

## Install

Copy either folder into your agent's skills directory:

| Agent | Path |
| --- | --- |
| GitHub Copilot CLI | `~/.copilot/skills/` |
| Claude Code | `~/.claude/skills/` |

```bash
git clone https://github.com/jonnybottles/agent-skills-deck-sim.git

# GitHub Copilot CLI
mkdir -p ~/.copilot/skills
cp -r agent-skills-deck-sim/skills/create-html-deck   ~/.copilot/skills/
cp -r agent-skills-deck-sim/skills/create-simulator   ~/.copilot/skills/

# Claude Code
mkdir -p ~/.claude/skills
cp -r agent-skills-deck-sim/skills/create-html-deck   ~/.claude/skills/
cp -r agent-skills-deck-sim/skills/create-simulator   ~/.claude/skills/
```

PowerShell:

```powershell
git clone https://github.com/jonnybottles/agent-skills-deck-sim.git

# GitHub Copilot CLI
New-Item -ItemType Directory -Force "$env:USERPROFILE\.copilot\skills" | Out-Null
Copy-Item -Recurse .\agent-skills-deck-sim\skills\create-html-deck  "$env:USERPROFILE\.copilot\skills\"
Copy-Item -Recurse .\agent-skills-deck-sim\skills\create-simulator  "$env:USERPROFILE\.copilot\skills\"

# Claude Code
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills" | Out-Null
Copy-Item -Recurse .\agent-skills-deck-sim\skills\create-html-deck  "$env:USERPROFILE\.claude\skills\"
Copy-Item -Recurse .\agent-skills-deck-sim\skills\create-simulator  "$env:USERPROFILE\.claude\skills\"
```

Install **both skills side by side** in the same skills directory — the deck skill's `--link-deck`
pairing step reaches into `../create-simulator/`. Claude Code also loads project-scoped skills:
copy the two folders into `.claude/skills/` inside a repo to share them with that project.

Then just ask: *"build me a deck about X"* or *"build me a simulator showing how a request flows
through this architecture."* The skill asks for what it's missing, drafts the content, and assembles
the file.

Requires **Python 3.8+** for the scaffold/compile/validate scripts. No packages to install.

## Quick start (without an agent)

```bash
# a deck
python skills/create-html-deck/scripts/new_deck.py --new      My-Deck.html
python skills/create-html-deck/scripts/new_deck.py --validate My-Deck.html

# a simulator — the starter runs out of the box
python skills/create-simulator/scripts/new_sim.py --new      My-Sim.html
python skills/create-simulator/scripts/new_sim.py --scene    skills/create-simulator/assets/scene.example.json --into My-Sim.html
python skills/create-simulator/scripts/new_sim.py --validate My-Sim.html

# wire the simulator into the deck as a fullscreen overlay
python skills/create-simulator/scripts/new_sim.py --link-deck My-Deck.html --sim My-Sim.html
```

Open either file in a browser.

**Deck controls:** `←`/`→` navigate · `N` notes · `F` fullscreen · digits jump · click the progress bar.
**Simulator controls:** `Space`/`→` step · `←` back · `S` send from the top · `A` autoplay ·
`F` fullscreen · digits jump · `Esc` reset · click any node or badge to scrub.

## How it works

Each skill ships a **complete, proven engine** in `assets/template.html`. The agent never writes CSS
or JavaScript — it authors content only, into a few clearly marked regions. That is what makes the
output consistent instead of a fresh improvisation every time.

For the simulator, the diagram itself is **compiled**, not hand-drawn. You describe the scene in
JSON — zones, nodes, edges, boundaries, step badges — and `--scene` auto-places nodes, auto-routes
edges, computes the canvas geometry so the diagram exactly fills the frame, and reports the fit:

```json
{
  "zones": [
    { "id": "z-edge", "label": "Edge", "tone": "green", "span": 2 },
    { "id": "z-core", "label": "Core", "tone": "blue" }
  ],
  "nodes": [
    { "id": "n-gateway", "zone": "z-edge", "tone": "green",
      "tag": "SERVICE", "name": "api-gateway", "mono": true,
      "sub": ["re-validates <b>every</b> field, server-side"] }
  ],
  "edges": [
    { "id": "e2", "from": "n-gateway", "to": "n-worker",
      "badge": { "step": 3, "t": 0.5, "dy": -16 } }
  ]
}
```

It is idempotent — recompile as often as you like; your run script is untouched.

Both skills ship a **validator**. It checks the file is still self-contained and single-engine, that
every step reference resolves to a real node/edge/zone, that badges match the step count and don't
overlap, that nodes sit inside their zones and don't collide, and that the canvas aspect and frame
fill are right.

## Pairing a deck with a simulator

`--link-deck` injects a section-divider slide with an **Open the simulator** button, an `<iframe>`
host, and a `close-sim` listener. Nothing navigates away, so fullscreen survives in both directions.
It backs the deck up first and is idempotent.

The three markers a deck needs are documented in
[`DECK-INTEGRATION.md`](skills/create-simulator/references/DECK-INTEGRATION.md) — decks from
`create-html-deck` satisfy them out of the box, and any hand-rolled deck can be made compatible.

## Design system

Deep charcoal surfaces, a cyan accent gradient, and four semantic tone accents. Everything is sized
in container-query units against a fixed 16:9 stage, so type and layout scale perfectly at any
resolution or on any projector. Fonts resolve through `system-ui` — nothing is downloaded.

The tone colours mean the same thing in both skills, which is what lets a deck and its simulator sit
next to each other without a seam. Full reference:
[deck](skills/create-html-deck/references/DESIGN-SYSTEM.md) ·
[simulator](skills/create-simulator/references/DESIGN-SYSTEM.md).

## License

MIT — see [LICENSE](LICENSE).

This is a personal project. It is not affiliated with, endorsed by, or a product of any employer,
and contains no proprietary content or branding.
