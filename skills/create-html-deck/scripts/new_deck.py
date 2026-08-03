#!/usr/bin/env python3
"""create-html-deck — scaffold and validate self-contained editorial HTML decks.

Usage:
    python new_deck.py --new   "path/to/My-Deck.html"     # copy the template to a new file
    python new_deck.py --validate "path/to/My-Deck.html"  # structural fidelity checks

The template lives next to this script at ../assets/template.html. The validator confirms a
finished deck is still a single self-contained file that uses the proven engine correctly.
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "template.html"


def cmd_new(dest: str) -> int:
    dst = Path(dest)
    if dst.exists():
        print(f"ERROR: {dst} already exists — refusing to overwrite.")
        return 1
    if not TEMPLATE.exists():
        print(f"ERROR: template not found at {TEMPLATE}")
        return 1
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(TEMPLATE, dst)
    print(f"Created {dst} from template.")
    print("Next: set <title> + brandfoot, fill the hero, replace the starter slides in #deck "
          "with patterns from references/SLIDE-PATTERNS.md, add NOTES, then --validate.")
    return 0


def cmd_validate(target: str) -> int:
    path = Path(target)
    if not path.exists():
        print(f"ERROR: {path} does not exist.")
        return 1
    html = path.read_text(encoding="utf-8", errors="replace")

    errors, warnings = [], []

    # --- self-contained: no external assets ---
    ext = re.findall(r'(?:src|href)\s*=\s*["\']https?://', html, re.I)
    if ext:
        errors.append(f"{len(ext)} external http(s) asset reference(s) — deck must be self-contained "
                      "(use a local path or data: URI).")
    if re.search(r'<link\b', html, re.I):
        errors.append("Found a <link> tag — no external stylesheets/fonts allowed.")
    if re.search(r'<script\b[^>]*\bsrc\s*=', html, re.I):
        errors.append("Found an external <script src=…> — the engine must stay inline.")

    # --- required structural anchors ---
    if not re.search(r'id\s*=\s*["\']stage["\']', html):
        errors.append('Missing #stage container.')
    if not re.search(r'id\s*=\s*["\']deck["\']', html):
        errors.append('Missing #deck container.')
    if not re.search(r'class\s*=\s*["\']chrome-top["\']', html):
        errors.append('Missing the .chrome-top brand slot (delete its contents for an '
                      'unbranded deck, but keep the container).')

    # --- exactly one inline engine ---
    n_open = len(re.findall(r'<script\b', html, re.I))
    n_close = len(re.findall(r'</script>', html, re.I))
    if n_open != 1 or n_close != 1:
        errors.append(f"Expected exactly one inline <script> engine, found {n_open} open / {n_close} close.")
    for needle in ("function go(", "const NOTES", "addEventListener('keydown'"):
        if needle not in html:
            errors.append(f"Engine looks modified/missing — '{needle}' not found.")

    # --- slides ---
    slides = re.findall(r'<section class="slide', html)
    if len(slides) < 2:
        errors.append(f"Only {len(slides)} slide section(s); a deck needs at least 2.")

    # --- balanced section tags ---
    so, sc = len(re.findall(r'<section\b', html)), len(re.findall(r'</section>', html))
    if so != sc:
        errors.append(f"Unbalanced <section> tags: {so} open vs {sc} close.")

    # --- every data-stagger element carries a --i delay index ---
    bad_stagger = 0
    for tag in re.findall(r'<[^>]*\bdata-stagger\b[^>]*>', html):
        if '--i:' not in tag:
            bad_stagger += 1
    if bad_stagger:
        warnings.append(f"{bad_stagger} element(s) have data-stagger but no style=\"--i:N\" — "
                        "entrance animation order may be off.")

    # --- leftover template placeholders ---
    for ph in ("Presentation Title", "Subtitle Goes Here", "Deck Title", "Your Name", "Your Role"):
        if ph in html:
            warnings.append(f"Template placeholder still present: \"{ph}\".")

    # --- report ---
    print(f"Validating {path.name} - {len(slides)} slide(s)")
    for e in errors:
        print(f"  [FAIL] {e}")
    for w in warnings:
        print(f"  [warn] {w}")
    if not errors and not warnings:
        print("  [ok] all checks passed")
    elif not errors:
        print("  [ok] structural checks passed (warnings above are non-blocking)")
    print("RESULT:", "FAIL" if errors else "PASS")
    return 1 if errors else 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Scaffold/validate editorial HTML decks.")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--new", metavar="PATH", help="copy the template to a new deck file")
    g.add_argument("--validate", metavar="PATH", help="run structural fidelity checks on a deck")
    args = ap.parse_args()
    return cmd_new(args.new) if args.new else cmd_validate(args.validate)


if __name__ == "__main__":
    sys.exit(main())
