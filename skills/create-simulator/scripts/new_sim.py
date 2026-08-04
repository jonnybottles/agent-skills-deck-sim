#!/usr/bin/env python3
"""create-simulator - scaffold, compile, validate and wire up self-contained HTML simulators.

Usage:
    python new_sim.py --new       "path/to/My-Sim.html"
    python new_sim.py --scene     "scene.json" --into "path/to/My-Sim.html"
    python new_sim.py --validate  "path/to/My-Sim.html"
    python new_sim.py --link-deck "My-Deck.html" --sim "My-Sim.html" [--word "Simulator"] [--label "Solution"]

The template lives next to this script at ../assets/template.html.

--scene compiles a JSON scene spec into the SVG diagram and rewrites the #canvas
CSS so the normal-mode region has exactly the viewBox aspect (zero letterbox) and
the scene's main band clears the dock. See references/SCENE-SPEC.md.
"""
import argparse
import json
import math
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "assets" / "template.html"

# ---------------------------------------------------------------- layout constants
# Stage geometry the engine CSS already commits to (all in cq units).
DOCK_TOP = 57.4      # #dock top
CANVAS_TOP = 1.8     # #canvas top in normal mode
MAIN_GAP = 4.2       # breathing room between the main band and the dock
MAX_W = 94.8         # widest the canvas may be (2.6cqw gutters)
INTRO = {"top": 3.0, "left": 1.5, "w": 97.0, "h": 82.0}

# Scene layout defaults, in viewBox units.
Z_MARGIN = 8         # outer gutter either side of the zone row
Z_GAP = 12           # gap between zones
Z_TOP = 14           # zone box top
Z_LABEL_DY = 26      # zone label baseline below the zone top
Z_SUB_DY = 42        # zone sub-label baseline
N_PAD = 12           # node inset from the zone edge
N_HEAD = 52          # space reserved for the zone label block
N_FOOT = 12
N_H = 78             # default node height

ZONE_TONES = {"blue": "z-blue", "green": "z-green", "red": "z-red",
              "violet": "z-purple", "accent": "z-az", "azure": "z-az", "": ""}
NODE_TONES = {"blue": "n-blue", "green": "n-green", "red": "n-red",
              "violet": "n-purple", "": ""}
EDGE_KINDS = {"": "", "dashed": "dashed", "soft": "soft", "bad": "bad"}
EDGE_MARKERS = {"": "arr", "dashed": "arr", "soft": "arr-p", "bad": "arr-r"}
BOUNDARY_TONES = {"green": "b1", "red": "b2"}
BOUNDARY_CHIPS = {"green": "c1", "red": "c2"}


ENTITIES = {"&middot;": "\u00b7", "&rarr;": "\u2192", "&larr;": "\u2190", "&mdash;": "\u2014",
            "&ndash;": "\u2013", "&hellip;": "\u2026", "&ldquo;": "\u201c", "&rdquo;": "\u201d",
            "&nbsp;": " ", "&times;": "\u00d7", "&check;": "\u2713", "&amp;": "&"}


def plain(s):
    """Strip tags and resolve the entities authors actually use, for aria labels."""
    out = re.sub(r"<[^>]+>", "", str(s))
    for ent, ch in ENTITIES.items():
        out = out.replace(ent, ch)
    return re.sub(r"\s+", " ", out).strip()


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;") \
        if s is not None else ""


def keep(s):
    """Author strings may contain deliberate entities/markup - pass them through."""
    return "" if s is None else str(s)


# ---------------------------------------------------------------- geometry helpers
def _rect(o):
    return float(o["x"]), float(o["y"]), float(o["w"]), float(o["h"])


def _center(o):
    x, y, w, h = _rect(o)
    return x + w / 2.0, y + h / 2.0


def _anchor(o, side, t=0.5):
    """Point on a node's border plus the outward normal."""
    x, y, w, h = _rect(o)
    if side == "right":
        return (x + w, y + h * t), (1.0, 0.0)
    if side == "left":
        return (x, y + h * t), (-1.0, 0.0)
    if side == "top":
        return (x + w * t, y), (0.0, -1.0)
    return (x + w * t, y + h), (0.0, 1.0)


def _pick_sides(a, b):
    ax, ay = _center(a)
    bx, by = _center(b)
    dx, dy = bx - ax, by - ay
    if abs(dx) >= abs(dy):
        return ("right", "left") if dx > 0 else ("left", "right")
    return ("bottom", "top") if dy > 0 else ("top", "bottom")


def _cubic(p0, c0, c1, p1, t):
    u = 1 - t
    return (u ** 3 * p0[0] + 3 * u * u * t * c0[0] + 3 * u * t * t * c1[0] + t ** 3 * p1[0],
            u ** 3 * p0[1] + 3 * u * u * t * c0[1] + 3 * u * t * t * c1[1] + t ** 3 * p1[1])


def _fmt(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


def route(a, b, e):
    """Return (path_d, sample(t)) for one edge."""
    fs = e.get("fromSide")
    ts = e.get("toSide")
    if not fs or not ts:
        auto_f, auto_t = _pick_sides(a, b)
        fs = fs or auto_f
        ts = ts or auto_t
    p0, n0 = _anchor(a, fs, float(e.get("fromT", 0.5)))
    p1, n1 = _anchor(b, ts, float(e.get("toT", 0.5)))
    dist = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    straight = (abs(n0[0] + n1[0]) < 1e-6 and abs(n0[1] + n1[1]) < 1e-6
                and ((n0[1] == 0 and abs(p1[1] - p0[1]) < 6)
                     or (n0[0] == 0 and abs(p1[0] - p0[0]) < 6)))
    if straight:
        d = "M %s %s L %s %s" % (_fmt(p0[0]), _fmt(p0[1]), _fmt(p1[0]), _fmt(p1[1]))
        return d, (lambda t: (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t))
    k = max(24.0, dist * float(e.get("bow", 0.38)))
    c0 = (p0[0] + n0[0] * k, p0[1] + n0[1] * k)
    c1 = (p1[0] + n1[0] * k, p1[1] + n1[1] * k)
    d = "M %s %s C %s %s, %s %s, %s %s" % (
        _fmt(p0[0]), _fmt(p0[1]), _fmt(c0[0]), _fmt(c0[1]),
        _fmt(c1[0]), _fmt(c1[1]), _fmt(p1[0]), _fmt(p1[1]))
    return d, (lambda t: _cubic(p0, c0, c1, p1, t))


# ---------------------------------------------------------------- scene -> svg
def layout(scene):
    """Resolve every zone/node into absolute viewBox rectangles. Mutates copies."""
    canvas = dict({"width": 1272, "height": 352, "headroom": 0}, **scene.get("canvas", {}))
    extra_h = float(scene.get("extra", {}).get("height", 0))
    W = float(canvas["width"])
    H = float(canvas["height"])
    head = float(canvas["headroom"])

    zones = [dict(z) for z in scene.get("zones", [])]
    auto = [z for z in zones if "x" not in z]
    if auto:
        total_span = sum(float(z.get("span", 1)) for z in auto)
        avail = W - 2 * Z_MARGIN - Z_GAP * (len(auto) - 1)
        cx = float(Z_MARGIN)
        for z in auto:
            zw = avail * float(z.get("span", 1)) / total_span
            z["x"], z["w"] = round(cx, 1), round(zw, 1)
            cx += zw + Z_GAP
    for z in zones:
        z.setdefault("y", Z_TOP)
        z.setdefault("h", H - Z_TOP)
        for k in ("x", "y", "w", "h"):
            z[k] = float(z[k])
    zmap = {z["id"]: z for z in zones}

    nodes = [dict(n) for n in scene.get("nodes", [])]
    by_zone = {}
    for n in nodes:
        if "x" in n and "y" in n:
            continue
        by_zone.setdefault(n.get("zone"), []).append(n)
    for zid, group in by_zone.items():
        z = zmap.get(zid)
        if not z:
            raise SystemExit("ERROR: node references unknown zone %r" % zid)
        top = z["y"] + N_HEAD
        bot = z["y"] + z["h"] - N_FOOT
        heights = [float(n.get("h", N_H)) for n in group]
        gap = (bot - top - sum(heights)) / (len(group) + 1)
        cy = top + gap
        for n, nh in zip(group, heights):
            nw = float(n.get("w", z["w"] - 2 * N_PAD))
            n["x"] = round(z["x"] + (z["w"] - nw) / 2.0, 1)
            n["y"] = round(cy, 1)
            n["w"], n["h"] = round(nw, 1), nh
            cy += nh + gap
    for n in nodes:
        n.setdefault("w", 140)
        n.setdefault("h", N_H)
        for k in ("x", "y", "w", "h"):
            n[k] = float(n[k])

    view = {"x": 0.0, "y": -head, "w": W, "h": head + H + extra_h,
            "main": head + H, "extra": extra_h}
    return canvas, view, zones, nodes, zmap, {n["id"]: n for n in nodes}


def svg_block(scene):
    canvas, view, zones, nodes, zmap, nmap = layout(scene)
    L = []
    A = L.append
    A('    <svg id="flow" viewBox="%s %s %s %s" preserveAspectRatio="xMidYMid meet" aria-label="%s">'
      % (_fmt(view["x"]), _fmt(view["y"]), _fmt(view["w"]), _fmt(view["h"]),
         esc(scene.get("label", "Flow diagram"))))
    A('      <defs>')
    for mid, fill in (("arr", "rgba(80,230,255,.4)"), ("arr-p", "rgba(189,164,255,.45)"),
                      ("arr-r", "rgba(242,80,34,.55)")):
        A('        <marker id="%s" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" '
          'markerHeight="7" orient="auto-start-reverse">' % mid)
        A('          <path d="M 0 1 L 9 5 L 0 9 z" fill="%s"/>' % fill)
        A('        </marker>')
    A('      </defs>')

    A('')
    A('      <!-- ===== zones ===== -->')
    for z in zones:
        cls = " ".join(x for x in ["zone", ZONE_TONES.get(z.get("tone", ""), ""),
                                   "extra-band" if z.get("band") == "extra" else ""] if x)
        A('      <g class="%s" id="%s">' % (cls, z["id"]))
        A('        <rect class="zbg" x="%s" y="%s" width="%s" height="%s" rx="12"/>'
          % (_fmt(z["x"]), _fmt(z["y"]), _fmt(z["w"]), _fmt(z["h"])))
        if z.get("label"):
            A('        <text class="zlabel" x="%s" y="%s">%s</text>'
              % (_fmt(z["x"] + 16), _fmt(z["y"] + Z_LABEL_DY), keep(z["label"])))
        if z.get("sub"):
            A('        <text class="zsub" x="%s" y="%s">%s</text>'
              % (_fmt(z["x"] + 16), _fmt(z["y"] + Z_SUB_DY), keep(z["sub"])))
        A('      </g>')

    bounds = scene.get("boundaries", [])
    if bounds:
        A('')
        A('      <!-- ===== boundary lines ===== -->')
    for b in bounds:
        tone = b.get("tone", "green")
        y1 = float(b.get("y1", view["y"] + 4))
        y2 = float(b.get("y2", canvas["height"]))
        A('      <path class="bline %s" id="%s" d="M %s %s L %s %s"/>'
          % (BOUNDARY_TONES.get(tone, "b1"), b["id"], _fmt(b["x"]), _fmt(y1),
             _fmt(b["x"]), _fmt(y2)))
        chip = b.get("chip")
        if chip:
            cw = float(b.get("chipW", 80))
            cy = float(b.get("chipY", view["y"] + 4))
            A('      <foreignObject class="bchip %s" x="%s" y="%s" width="%s" height="30">'
              % (BOUNDARY_CHIPS.get(tone, "c1"), _fmt(float(b["x"]) - cw / 2), _fmt(cy), _fmt(cw)))
            A('        <div xmlns="http://www.w3.org/1999/xhtml">%s</div>'
              % "<br/>".join(keep(c) for c in chip))
            A('      </foreignObject>')

    A('')
    A('      <!-- ===== edges (authored in travel direction) ===== -->')
    samplers = {}
    for e in scene.get("edges", []):
        kind = e.get("kind", "")
        cls = " ".join(x for x in ["edge", EDGE_KINDS.get(kind, ""),
                                   "extra-band" if e.get("band") == "extra" else ""] if x)
        if e.get("d"):
            d = e["d"]
            samplers[e["id"]] = None
        else:
            a, b = nmap.get(e.get("from")), nmap.get(e.get("to"))
            if not a or not b:
                raise SystemExit("ERROR: edge %r references an unknown node" % e.get("id"))
            d, samplers[e["id"]] = route(a, b, e)
        A('      <path class="%s" id="%s" d="%s" marker-end="url(#%s)"/>'
          % (cls, e["id"], d, EDGE_MARKERS.get(kind, "arr")))

    badges = list(scene.get("badges", []))
    for e in scene.get("edges", []):
        if e.get("badge"):
            bd = dict(e["badge"])
            bd.setdefault("edge", e["id"])
            badges.append(bd)
    if badges:
        A('')
        A('      <!-- ===== step number badges ===== -->')
    for bd in sorted(badges, key=lambda b: int(b["step"])):
        if "x" in bd and "y" in bd:
            bx, by = float(bd["x"]), float(bd["y"])
        elif bd.get("edge"):
            s = samplers.get(bd["edge"])
            if s is None:
                raise SystemExit("ERROR: badge for step %s targets edge %r which has an "
                                 "explicit d: - give the badge x/y instead"
                                 % (bd["step"], bd["edge"]))
            bx, by = s(float(bd.get("t", 0.5)))
        elif bd.get("node"):
            n = nmap.get(bd["node"])
            if not n:
                raise SystemExit("ERROR: badge for step %s targets unknown node" % bd["step"])
            bx, by = n["x"] + n["w"] / 2, n["y"] - 14
        else:
            raise SystemExit("ERROR: badge for step %s needs x/y, edge or node" % bd["step"])
        bx += float(bd.get("dx", 0))
        by += float(bd.get("dy", 0))
        step = int(bd["step"])
        A('      <g class="snum" data-step="%d" transform="translate(%s,%s)">'
          '<circle r="%d"/><text>%d</text></g>'
          % (step, _fmt(bx), _fmt(by), 11 if step < 10 else 12, step))

    A('')
    A('      <!-- ===== nodes ===== -->')
    for n in nodes:
        cls = " ".join(x for x in [
            "node", NODE_TONES.get(n.get("tone", ""), ""),
            "round" if n.get("round") else "", "dashed" if n.get("dashed") else "",
            "extra-band" if n.get("band") == "extra" else ""] if x)
        label = n.get("aria") or plain(n.get("name", n["id"]))
        A('      <g class="%s" id="%s" data-node tabindex="0" role="button" aria-label="%s">'
          % (cls, n["id"], esc(label)))
        A('        <foreignObject x="%s" y="%s" width="%s" height="%s">'
          % (_fmt(n["x"]), _fmt(n["y"]), _fmt(n["w"]), _fmt(n["h"])))
        A('          <div class="shell" xmlns="http://www.w3.org/1999/xhtml">')
        if n.get("tag"):
            A('            <span class="ntag">%s</span>' % keep(n["tag"]))
        if n.get("name"):
            A('            <span class="nname%s">%s</span>'
              % (" mono" if n.get("mono") else "", keep(n["name"])))
        for sub in ([n["sub"]] if isinstance(n.get("sub"), str) else n.get("sub", [])):
            A('            <span class="nsub">%s</span>' % keep(sub))
        A('          </div>')
        A('        </foreignObject>')
        A('      </g>')

    A('')
    A('      <!-- ===== packet ===== -->')
    A('      <g id="packet"><g id="pkt-inner"><rect x="-22" y="-11" width="44" height="22" rx="7"/>'
      '<text id="pkt-label">REQ</text></g></g>')
    A('    </svg>')
    return "\n".join(L), view


def canvas_css(view):
    w, h, left = canvas_fit(view)
    aspect = view["w"] / view["h"]
    main_frac = view["main"] / view["h"]
    return ("""/* CANVAS:BEGIN — generated by scripts/new_sim.py --scene. Do not hand-edit.
   viewBox aspect %s : normal-mode region has the same aspect (zero letterbox) and
   is sized so the scene's main band (%s%% of the viewBox) clears the dock. */
#canvas{ position:absolute; top:%scqh; left:%scqw; width:%scqw; height:%scqh; z-index:2;
  transition:top .55s cubic-bezier(.22,.61,.36,1), left .55s cubic-bezier(.22,.61,.36,1),
    width .55s cubic-bezier(.22,.61,.36,1), height .55s cubic-bezier(.22,.61,.36,1); }
/* intro: the diagram IS the page */
#stage.intro #canvas{ top:%scqh; left:%scqw; width:%scqw; height:%scqh; }
/* CANVAS:END */""" % (
        ("%.3f" % aspect), ("%.1f" % (main_frac * 100)),
        _fmt(round(CANVAS_TOP, 2)), _fmt(round(left, 2)), _fmt(round(w, 2)), _fmt(round(h, 2)),
        _fmt(INTRO["top"]), _fmt(INTRO["left"]), _fmt(INTRO["w"]), _fmt(INTRO["h"])))


def canvas_fit(view):
    """Normal-mode canvas region (cqw, cqh, left-offset) for this viewBox.

    The visible size depends only on the viewBox width and the MAIN band height:
    a taller main band means the same screen height maps to more viewBox units,
    so the diagram renders smaller. Anything in the extra band is free.
    """
    aspect = view["w"] / view["h"]
    main_frac = view["main"] / view["h"]
    h = (DOCK_TOP - CANVAS_TOP - MAIN_GAP) / main_frac
    w = h * 0.5625 * aspect
    if w > MAX_W:
        w = MAX_W
        h = w / (0.5625 * aspect)
    return w, h, (100.0 - w) / 2.0


def ideal_main(width):
    """Main-band height (headroom + canvas height) that exactly fills the frame."""
    return (DOCK_TOP - CANVAS_TOP - MAIN_GAP) * 0.5625 * float(width) / MAX_W


def splice(html, begin, end, body):
    i = html.find(begin)
    j = html.find(end, i)
    if i < 0 or j < 0:
        raise SystemExit("ERROR: missing %r / %r markers - is this a create-simulator file?"
                         % (begin, end))
    return html[:i] + body + html[j + len(end):]


# ---------------------------------------------------------------- commands
def cmd_new(dest):
    dst = Path(dest)
    if dst.exists():
        print("ERROR: %s already exists - refusing to overwrite." % dst)
        return 1
    if not TEMPLATE.exists():
        print("ERROR: template not found at %s" % TEMPLATE)
        return 1
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(TEMPLATE, dst)
    print("Created %s from template." % dst)
    print("Next: author a scene JSON (references/SCENE-SPEC.md), compile it with --scene, "
          "then write CONFIG / PANELS / STEPS and run --validate.")
    return 0


def cmd_scene(scene_path, target):
    sp, tp = Path(scene_path), Path(target)
    if not sp.exists():
        print("ERROR: %s does not exist." % sp)
        return 1
    if not tp.exists():
        print("ERROR: %s does not exist - run --new first." % tp)
        return 1
    scene = json.loads(sp.read_text(encoding="utf-8"))
    body, view = svg_block(scene)
    html = tp.read_text(encoding="utf-8")
    html = splice(html, "    <svg id=\"flow\"", "</svg>", body[body.index("    <svg id=\"flow\""):])
    html = splice(html, "/* CANVAS:BEGIN", "/* CANVAS:END */", canvas_css(view))
    tp.write_text(html, encoding="utf-8")

    w, h, _ = canvas_fit(view)
    fill = w / MAX_W * 100
    print("Compiled %s into %s" % (sp.name, tp.name))
    print("  viewBox %s %s %s %s  ·  aspect %.3f  ·  main band %.1f%%"
          % (_fmt(view["x"]), _fmt(view["y"]), _fmt(view["w"]), _fmt(view["h"]),
             view["w"] / view["h"], view["main"] / view["h"] * 100))
    print("  on screen: %.1f x %.1f cq  ·  fills %.0f%% of the usable width" % (w, h, fill))

    headroom = float(scene.get("canvas", {}).get("headroom", 0))
    want = ideal_main(view["w"])
    if fill < 90:
        print("  [fit] The diagram under-fills the frame. The visible size is set by the MAIN band")
        print("        (headroom + canvas.height = %s), not by the extra band." % _fmt(view["main"]))
        print("        For canvas.width %s, set canvas.height to about %s (with headroom %s)"
              % (_fmt(view["w"]), _fmt(round(want - headroom)), _fmt(headroom)))
        print("        to fill the frame. Re-run --scene after adjusting node/zone positions.")
    elif fill > 99.5 and view["main"] > want + 2:
        print("  [fit] Clamped to the maximum width; the main band is slightly taller than ideal.")
    else:
        print("  [fit] Good — the diagram fills the frame.")
    return 0


# ---- validation ----
STEP_RE = re.compile(r"\{\s*n\s*:\s*(\d+)\s*,(.*?)(?=\n\s*\{\s*n\s*:|\n\s*\];)", re.S)


def parse_steps(html):
    m = re.search(r"const STEPS\s*=\s*\[(.*?)\n\];", html, re.S)
    if not m:
        return []
    body = m.group(1)
    out = []
    for sm in re.finditer(r"\{\s*n\s*:\s*(\d+)\s*,", body):
        start = sm.start()
        nxt = body.find("{ n:", sm.end())
        chunk = body[start: nxt if nxt > 0 else len(body)]
        out.append((int(sm.group(1)), chunk))
    return out


def cmd_validate(target):
    path = Path(target)
    if not path.exists():
        print("ERROR: %s does not exist." % path)
        return 1
    html = path.read_text(encoding="utf-8", errors="replace")
    errors, warnings = [], []

    # --- self-contained ---
    ext = re.findall(r'(?:src|href)\s*=\s*["\']https?://', html, re.I)
    if ext:
        errors.append("%d external http(s) asset reference(s) - a simulator must be "
                      "self-contained (local path or data: URI)." % len(ext))
    if re.search(r"<link\b", html, re.I):
        errors.append("Found a <link> tag - no external stylesheets/fonts allowed.")
    if re.search(r"<script\b[^>]*\bsrc\s*=", html, re.I):
        errors.append("Found an external script src= - the engine must stay inline.")
    if re.search(r"\bfetch\s*\(|XMLHttpRequest", html):
        warnings.append("Found fetch/XMLHttpRequest - the simulator must work over file://.")

    # --- required anchors ---
    for anchor, why in (("stage", "the 16:9 stage"), ("canvas", "the diagram canvas"),
                        ("flow", "the SVG scene"), ("dock", "the panel dock"),
                        ("sim", "the panel grid"), ("packet", "the animated packet"),
                        ("progress", "the progress bar"), ("startbtn", "the intro button"),
                        ("cur", "the step counter"), ("tot", "the step total")):
        if not re.search(r'id\s*=\s*["\']%s["\']' % anchor, html):
            errors.append("Missing #%s (%s)." % (anchor, why))

    # --- exactly one inline engine ---
    n_open = len(re.findall(r"<script\b", html, re.I))
    n_close = len(re.findall(r"</script>", html, re.I))
    if n_open != 1 or n_close != 1:
        errors.append("Expected exactly one inline script engine, found %d open / %d close."
                      % (n_open, n_close))
    for needle in ("const STEPS", "const PANELS", "const CONFIG",
                   "function playStep(", "function renderStateAt(", "function setActive("):
        if needle not in html:
            errors.append("Engine looks modified/missing - '%s' not found." % needle)
    if not re.search(r"@media\s*\(\s*prefers-reduced-motion", html):
        errors.append("The @media (prefers-reduced-motion) block is missing - keep it.")
    if "SCENE:BEGIN" not in html or "CANVAS:BEGIN" not in html:
        warnings.append("Generated-region markers are gone; --scene can no longer recompile "
                        "this file.")

    # --- scene ids ---
    svg = re.search(r"<svg id=\"flow\".*?</svg>", html, re.S)
    svg = svg.group(0) if svg else ""
    node_ids = set(re.findall(r'<g class="node[^"]*" id="([^"]+)"', svg))
    edge_ids = set(re.findall(r'<path class="edge[^"]*" id="([^"]+)"', svg))
    zone_ids = set(re.findall(r'<g class="zone[^"]*" id="([^"]+)"', svg))
    bnd_ids = set(re.findall(r'<path class="bline[^"]*" id="([^"]+)"', svg))
    badges = [int(s) for s in re.findall(r'class="snum" data-step="(\d+)"', svg)]

    steps = parse_steps(html)
    if not steps:
        errors.append("Could not find a STEPS array.")
    for i, (n, chunk) in enumerate(steps):
        if n != i + 1:
            errors.append("STEPS[%d].n is %d - step numbers must run 1..N in order." % (i, n))
        m = re.search(r"node\s*:\s*'([^']+)'", chunk)
        if not m:
            errors.append("Step %d has no node." % n)
        elif m.group(1) not in node_ids:
            errors.append("Step %d references node '%s' which is not in the scene."
                          % (n, m.group(1)))
        m = re.search(r"edge\s*:\s*'([^']+)'", chunk)
        if m and m.group(1) not in edge_ids:
            errors.append("Step %d references edge '%s' which is not in the scene."
                          % (n, m.group(1)))
        m = re.search(r"zones\s*:\s*\[([^\]]*)\]", chunk)
        if m:
            for z in re.findall(r"'([^']+)'", m.group(1)):
                if z not in zone_ids:
                    errors.append("Step %d references zone '%s' which is not in the scene."
                                  % (n, z))
        m = re.search(r"hot\s*:\s*'([^']+)'", chunk)
        if m and m.group(1) not in bnd_ids:
            errors.append("Step %d references boundary '%s' which is not in the scene."
                          % (n, m.group(1)))
        for ref in re.findall(r"(?:fail|pass)\s*:\s*'([^']+)'", chunk):
            if ref not in node_ids:
                errors.append("Step %d beat references node '%s' which is not in the scene."
                              % (n, ref))

    if steps and sorted(badges) != list(range(1, len(steps) + 1)):
        errors.append("Step badges in the scene are %s but STEPS has %d entries - every step "
                      "needs exactly one badge." % (sorted(badges) or "[]", len(steps)))

    # --- panels ---
    pm = re.search(r"const PANELS\s*=\s*\[(.*?)\n\];", html, re.S)
    if not pm:
        errors.append("Could not find a PANELS array.")
    else:
        types = re.findall(r"type\s*:\s*'([^']+)'", pm.group(1))
        known = {"chat", "inspector", "log", "code", "metrics"}
        for t in types:
            if t not in known:
                errors.append("Unknown panel type '%s' (use: %s)." % (t, ", ".join(sorted(known))))
        if not 1 <= len(types) <= 3:
            errors.append("PANELS has %d entries - the dock holds 1 to 3." % len(types))

    # --- node geometry: inside its zone, and not overlapping ---
    rects = {}
    for gid, fo in re.findall(
            r'<g class="node[^"]*" id="([^"]+)"[^>]*>\s*<foreignObject ([^>]+)>', svg):
        a = dict(re.findall(r'(?<![a-z])(x|y|width|height)="([-\d.]+)"', fo))
        if len(a) == 4:
            rects[gid] = (float(a["x"]), float(a["y"]), float(a["width"]), float(a["height"]))
    zrects = {}
    for gid, r in re.findall(r'<g class="zone[^"]*" id="([^"]+)">\s*<rect class="zbg" ([^/]+)/>', svg):
        a = dict(re.findall(r'(?<![a-z])(x|y|width|height)="([-\d.]+)"', r))
        if len(a) == 4:
            zrects[gid] = (float(a["x"]), float(a["y"]), float(a["width"]), float(a["height"]))
    ids = sorted(rects)
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            ax, ay, aw, ah = rects[ids[i]]
            bx, by, bw, bh = rects[ids[j]]
            ox = min(ax + aw, bx + bw) - max(ax, bx)
            oy = min(ay + ah, by + bh) - max(ay, by)
            if ox > 2 and oy > 2:
                warnings.append("Nodes '%s' and '%s' overlap by %.0f x %.0f units."
                                % (ids[i], ids[j], ox, oy))
    for nid, (nx, ny, nw, nh) in rects.items():
        inside = any(zx - 1 <= nx and zy - 1 <= ny and nx + nw <= zx + zw + 1
                     and ny + nh <= zy + zh + 1 for (zx, zy, zw, zh) in zrects.values())
        if zrects and not inside:
            warnings.append("Node '%s' is not fully inside any zone box." % nid)

    # --- badges must not sit on top of each other ---
    bpos = {}
    for step, bx, by in re.findall(
            r'class="snum" data-step="(\d+)" transform="translate\(([-\d.]+),([-\d.]+)\)"', svg):
        bpos[int(step)] = (float(bx), float(by))
    bids = sorted(bpos)
    for i in range(len(bids)):
        for j in range(i + 1, len(bids)):
            (ax, ay), (bx, by) = bpos[bids[i]], bpos[bids[j]]
            d = math.hypot(ax - bx, ay - by)
            if d < 26:
                errors.append("Step badges %d and %d are %.0f units apart - they overlap and one "
                              "will be invisible. Change a badge's t, dx/dy, or give it explicit "
                              "x/y." % (bids[i], bids[j], d))
            elif d < 40:
                warnings.append("Step badges %d and %d are only %.0f units apart - they will look "
                                "crowded." % (bids[i], bids[j], d))

    # --- zone labels must not run into a node ---
    for zid, zx, zy, ztext in re.findall(
            r'<g class="zone[^"]*" id="([^"]+)">\s*<rect class="zbg" x="([-\d.]+)" y="([-\d.]+)"'
            r'[^/]*/>\s*<text class="zlabel"[^>]*>([^<]*)</text>', svg):
        zx, zy = float(zx), float(zy)
        # 12px uppercase + 2.6px letter-spacing, drawn at zone.x+16, baseline zone.y+26
        label_right = zx + 16 + len(plain(ztext)) * 10.0
        band = (zy + 12, zy + 32)
        for nid, (nx, ny, nw, nh) in rects.items():
            if nx < label_right and ny < band[1] and ny + nh > band[0]:
                warnings.append("Zone label %r (zone '%s') runs into node '%s' - move the node "
                                "right of x=%.0f or down." % (plain(ztext), zid, nid, label_right))

    # --- canvas aspect matches the viewBox ---
    vb = re.search(r'<svg id="flow" viewBox="([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)"', html)
    cm = re.search(r"#canvas\{[^}]*width:([\d.]+)cqw;\s*height:([\d.]+)cqh", html)
    if vb and cm:
        aspect = float(vb.group(3)) / float(vb.group(4))
        got = (float(cm.group(1)) / float(cm.group(2))) / 0.5625
        if abs(got - aspect) / aspect > 0.01:
            errors.append("#canvas region aspect %.3f does not match the viewBox aspect %.3f - "
                          "re-run --scene." % (got, aspect))
        fill = float(cm.group(1)) / MAX_W * 100
        if fill < 85:
            warnings.append("The diagram fills only %.0f%% of the usable width. Reduce the MAIN "
                            "band (canvas.headroom + canvas.height) in the scene spec and re-run "
                            "--scene; the extra band costs nothing." % fill)

    # --- leftover starter content ---
    if "<title>Simulator Title" in html:
        warnings.append("The page <title> is still the template placeholder.")
    if "Place order #4417" in html:
        warnings.append("The starter STEPS scenario is still in place - replace it with yours.")
    if 'id="n-gateway"' in html and 'name="order-worker"' not in html and "order-worker" in html:
        warnings.append("The starter scene (api-gateway / order-worker) is still in place - "
                        "compile your own with --scene.")

    print("Validating %s - %d step(s), %d node(s), %d edge(s), %d zone(s)"
          % (path.name, len(steps), len(node_ids), len(edge_ids), len(zone_ids)))
    for e in errors:
        print("  [FAIL] %s" % e)
    for w in warnings:
        print("  [warn] %s" % w)
    if not errors and not warnings:
        print("  [ok] all checks passed")
    elif not errors:
        print("  [ok] structural checks passed (warnings above are non-blocking)")
    print("RESULT:", "FAIL" if errors else "PASS")
    return 1 if errors else 0


# ---- deck integration ----
# The contract a host deck must satisfy for --link-deck. See references/DECK-INTEGRATION.md.
DECK_MARKERS = [
    ('a #deck slide container (id="deck")', 'id="deck"'),
    ('at least one section-divider slide (class "s-divider")', "s-divider"),
    ("an IIFE-terminated inline engine (the string '})();')", "})();"),
]

DECK_CSS = """#simwrap{ position:fixed; inset:0; z-index:80; background:#06060a; }
#simwrap[hidden]{ display:none; }
#simwrap iframe{ width:100%; height:100%; border:0; display:block; }
.s-divider .dbtn{ margin-top:9.5cqh; font-size:1.55cqh; letter-spacing:.3em; text-transform:uppercase;
  color:var(--accent-bright); text-decoration:none; font-weight:600;
  border:1px solid rgba(80,230,255,.45); border-radius:6cqh; padding:1.7cqh 3.2cqw;
  background:rgba(80,230,255,.06); transition:background .25s ease, border-color .25s ease; }
.s-divider .dbtn:hover{ background:rgba(80,230,255,.14); border-color:var(--accent-bright); }
"""

DECK_JS = """
  // ---- simulator overlay: no navigation, so fullscreen survives both ways ----
  const simwrap = document.getElementById('simwrap');
  const simframe = document.getElementById('simframe');
  document.querySelectorAll('.s-divider .dbtn').forEach(a=>{
    a.addEventListener('click',e=>{
      e.preventDefault();
      if(!simframe.getAttribute('src')) simframe.src = a.getAttribute('href');
      simwrap.hidden = false;
      setTimeout(()=>{ try{ simframe.contentWindow.focus(); }catch(_){ } },60);
    });
  });
  window.addEventListener('message',e=>{
    if(e.data && e.data.type==='close-sim'){
      simwrap.hidden = true;
      const d = slides.findIndex(s=>s.querySelector('.dbtn'));
      go(d>=0 ? Math.min(d+1, slides.length-1) : idx);
      window.focus();
    }
  });
"""


def cmd_link_deck(deck, sim, label, word, force=False):
    dp, sp = Path(deck), Path(sim)
    if not dp.exists():
        print("ERROR: deck %s does not exist." % dp)
        return 1
    if not sp.exists():
        print("ERROR: simulator %s does not exist." % sp)
        return 1
    html = dp.read_text(encoding="utf-8")
    if "id=\"simwrap\"" in html:
        print("Deck already wired for a simulator - nothing to do.")
        return 0

    missing = [name for name, needle in DECK_MARKERS if needle not in html]
    if missing:
        print("ERROR: %s is missing the deck marker(s) needed to wire in a simulator:" % dp.name)
        for name in missing:
            print("         - %s" % name)
        print("       See references/DECK-INTEGRATION.md for the full contract. Decks built with")
        print("       the create-html-deck skill satisfy it out of the box.")
        if not force:
            print("       Re-run with --force to inject anyway (the result may not work).")
            return 1
        print("       --force given; injecting anyway.")

    href = sp.name if sp.parent.resolve() == dp.parent.resolve() else str(sp)
    backup = dp.with_suffix(dp.suffix + ".bak")
    shutil.copyfile(dp, backup)

    # 1. CSS, just before the reduced-motion block or </style>
    marker = "@media (prefers-reduced-motion"
    at = html.find(marker)
    if at < 0:
        at = html.find("</style>")
    html = html[:at] + DECK_CSS + "\n" + html[at:]

    # 2. divider slide with the launch button, at the end of #deck
    slide = ('    <section class="slide s-divider" data-kicker="">\n'
             '      <div class="dglow"></div>\n'
             '      <div class="dlabel" data-stagger style="--i:0">%s</div>\n'
             '      <div class="dword" data-stagger style="--i:1"><span class="grad">%s</span></div>\n'
             '      <a class="dbtn" data-stagger style="--i:2" href="%s">&#9654;&nbsp; Open the '
             'simulator</a>\n'
             '    </section>\n\n' % (esc(label), esc(word), esc(href)))
    end = html.find("<!-- /deck -->")
    if end < 0:
        end = html.rfind("</section>")
        end = html.find("\n", end) + 1
        html = html[:end] + "\n" + slide + html[end:]
    else:
        close = html.rfind("</div>", 0, end)
        line_start = html.rfind("\n", 0, close) + 1
        html = html[:line_start] + slide + html[line_start:]

    # 3. overlay host, just before the notes panel or </body>
    host = '  <div id="simwrap" hidden><iframe id="simframe" title="Simulator"></iframe></div>\n\n'
    at = html.find("<!-- presenter notes -->")
    if at < 0:
        at = html.find('<aside class="notes"')
    if at < 0:
        at = html.rfind("</body>")
    at = html.rfind("\n", 0, at) + 1
    html = html[:at] + host + html[at:]

    # 4. engine wiring, at the end of the deck IIFE
    tail = html.rfind("})();")
    html = html[:tail] + DECK_JS + html[tail:]

    dp.write_text(html, encoding="utf-8")

    # 5. point the simulator's back-link at the deck
    shtml = sp.read_text(encoding="utf-8")
    n_slides = len(re.findall(r'<section class="slide', html))
    if re.search(r"deck:\s*null", shtml):
        shtml = re.sub(r"deck:\s*null",
                       "deck:       {href:'%s#%d', label:'Slides'}" % (dp.name, n_slides),
                       shtml, count=1)
        sp.write_text(shtml, encoding="utf-8")
        print("Pointed %s back at %s#%d" % (sp.name, dp.name, n_slides))

    print("Wired %s -> %s (backup at %s)" % (dp.name, href, backup.name))
    print("Controls: the divider slide's button opens the simulator in a fullscreen overlay; "
          "the simulator's Slides button posts close-sim back.")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Scaffold/compile/validate HTML simulators.")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--new", metavar="PATH", help="copy the template to a new simulator file")
    g.add_argument("--scene", metavar="SCENE.json", help="compile a scene spec into a simulator")
    g.add_argument("--validate", metavar="PATH", help="run structural + geometry checks")
    g.add_argument("--link-deck", metavar="DECK.html",
                   help="wire a compatible HTML deck to a simulator (see DECK-INTEGRATION.md)")
    ap.add_argument("--into", metavar="PATH", help="target simulator file for --scene")
    ap.add_argument("--sim", metavar="PATH", help="simulator file for --link-deck")
    ap.add_argument("--label", default="Solution", help="divider kicker word (--link-deck)")
    ap.add_argument("--word", default="Simulator", help="divider display word (--link-deck)")
    ap.add_argument("--force", action="store_true",
                    help="inject even if the deck is missing markers (--link-deck)")
    a = ap.parse_args()

    if a.new:
        return cmd_new(a.new)
    if a.scene:
        if not a.into:
            ap.error("--scene requires --into")
        return cmd_scene(a.scene, a.into)
    if a.validate:
        return cmd_validate(a.validate)
    if not a.sim:
        ap.error("--link-deck requires --sim")
    return cmd_link_deck(a.link_deck, a.sim, a.label, a.word, a.force)


if __name__ == "__main__":
    sys.exit(main())
