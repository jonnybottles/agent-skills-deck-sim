# Slide Pattern Library

Copy a `<section class="slide">…</section>` block into `#deck` for each slide you need. The engine
auto-numbers kickers/counter and builds the progress bar, so you don't manage slide numbers — just
keep the `NN / NN` placeholder inside `.kicker .n` and the engine rewrites it.

**Universal rules**
- Start most content slides with a `.kicker`, then a `.title`, then a `.rule`.
- Mark every element that should animate in with `data-stagger` and `style="--i:N"`, numbered in
  reading order starting at `0` (the kicker is usually `--i:0`).
- Emphasize 1–2 words with `<span class="grad">…</span>` (gradient) or `<span class="soft">…</span>`
  (light gray). Bold inline emphasis: `<b style="color:var(--tx);font-weight:600">…</b>`.
- Speaker notes are **not** in the slide — add them to the `NOTES` map in the engine, keyed by the
  1-based slide number (see bottom of this file).

---

## 1. Title / Hero — `s-hero`
Opening slide. Big two-tone title, gradient subtitle, byline, floating four-square motif.

```html
<section class="slide s-hero" data-kicker="">
  <div class="hero-motif"><span class="sq"></span><span class="sq"></span><span class="sq"></span><span class="sq"></span></div>
  <div class="kicker" data-stagger style="--i:0">Your Org &nbsp;·&nbsp; Technical Session</div>
  <h1 class="hero-title" data-stagger style="--i:1">Presentation Title
    <b><span class="grad">Subtitle Goes Here</span></b></h1>
  <div class="hero-rule"></div>
  <div class="byline" data-stagger style="--i:3"><b>Your Name</b><span class="dot"></span>Your Role<span class="dot"></span>Your Org</div>
</section>
```

## 2. Agenda — `s-agenda`
Numbered list of sections with a short description each. Gradient numerals.

```html
<section class="slide s-agenda" data-kicker="Agenda">
  <div class="kicker" data-stagger style="--i:0"><span class="n">02 / 14</span> &nbsp;·&nbsp; What we'll cover</div>
  <h2 class="title title-sm" data-stagger style="--i:1">Agenda</h2>
  <div class="rule"></div>
  <div class="agenda">
    <div class="ag-row" data-stagger style="--i:2"><span class="ag-num">01</span><div class="ag-title">First topic</div><div class="ag-desc">One-line description of the topic</div></div>
    <div class="ag-row" data-stagger style="--i:3"><span class="ag-num">02</span><div class="ag-title">Second topic</div><div class="ag-desc">One-line description of the topic</div></div>
    <div class="ag-row" data-stagger style="--i:4"><span class="ag-num">03</span><div class="ag-title">Third topic</div><div class="ag-desc">One-line description of the topic</div></div>
  </div>
</section>
```

## 3. Numbered list (2-column) — `.list`
Overview-style slide: a lead sentence plus 4–6 numbered points that flow into two columns.

```html
<section class="slide" data-kicker="Overview">
  <div class="kicker" data-stagger style="--i:0"><span class="n">03 / 13</span> &nbsp;·&nbsp; Overview</div>
  <h2 class="title" data-stagger style="--i:1">What is <span class="soft">this</span> thing?</h2>
  <div class="rule"></div>
  <p class="lead" data-stagger style="--i:2">A single-sentence definition with the key phrase in <b style="color:var(--tx);font-weight:600">bold</b>.</p>
  <div class="list">
    <div class="row" data-stagger style="--i:3"><span class="idx">01</span><span class="txt">First point</span></div>
    <div class="row" data-stagger style="--i:4"><span class="idx">02</span><span class="txt">Second point</span></div>
    <div class="row" data-stagger style="--i:5"><span class="idx">03</span><span class="txt">Third point</span></div>
    <div class="row" data-stagger style="--i:6"><span class="idx">04</span><span class="txt">Fourth point</span></div>
    <div class="row" data-stagger style="--i:7"><span class="idx">05</span><span class="txt">Fifth point</span></div>
  </div>
</section>
```

## 4. Three columns — `.cols`
Three parallel categories, each with an index, heading, and bullet list.

```html
<section class="slide" data-kicker="Architecture">
  <div class="kicker" data-stagger style="--i:0"><span class="n">04 / 13</span> &nbsp;·&nbsp; Architecture</div>
  <h2 class="title" data-stagger style="--i:1">Core <span class="soft">Components</span></h2>
  <div class="rule"></div>
  <div class="cols">
    <div class="col" data-stagger style="--i:2">
      <div class="cidx">01</div><h3>First Column</h3>
      <ul><li>Point one</li><li>Point two</li><li>Point three</li><li>Point four</li></ul>
    </div>
    <div class="col" data-stagger style="--i:3">
      <div class="cidx">02</div><h3>Second Column</h3>
      <ul><li>Point one</li><li>Point two</li><li>Point three</li><li>Point four</li></ul>
    </div>
    <div class="col" data-stagger style="--i:4">
      <div class="cidx">03</div><h3>Third Column</h3>
      <ul><li>Point one</li><li>Point two</li><li>Point three</li><li>Point four</li></ul>
    </div>
  </div>
</section>
```

## 5. Capability map — `.aimap`
Dense "everything at a glance" slide: a top band of 3 categories, a centered middle band, and a
bottom band of 3 categories. Great for feature/capability overviews.

```html
<section class="slide" data-kicker="Capabilities">
  <div class="kicker" data-stagger style="--i:0"><span class="n">05 / 13</span> &nbsp;·&nbsp; Platform</div>
  <h2 class="title title-sm" data-stagger style="--i:1">Capability <span class="soft">Map</span></h2>
  <div class="rule"></div>
  <div class="aimap">
    <div class="band band-3">
      <div class="cat" data-stagger style="--i:2"><h3>Security &amp; safety</h3><ul><li>Item</li><li>Item</li><li>Item</li></ul></div>
      <div class="cat" data-stagger style="--i:3"><h3>Resiliency</h3><ul><li>Item</li><li>Item</li><li>Item</li></ul></div>
      <div class="cat" data-stagger style="--i:4"><h3>Scalability</h3><ul><li>Item</li><li>Item</li><li>Item</li></ul></div>
    </div>
    <div class="band band-mid" data-stagger style="--i:5">
      <h3 class="midhead">Central theme / mediation layer</h3>
      <div class="midcols">
        <ul><li>Item</li><li>Item</li></ul>
        <ul><li>Item</li><li>Item</li></ul>
        <ul><li>Item</li><li>Item</li></ul>
      </div>
    </div>
    <div class="band band-3">
      <div class="cat" data-stagger style="--i:6"><h3>Developer velocity</h3><ul><li>Item</li><li>Item</li></ul></div>
      <div class="cat" data-stagger style="--i:7"><h3>Observability</h3><ul><li>Item</li><li>Item</li></ul></div>
      <div class="cat" data-stagger style="--i:8"><h3>Governance</h3><ul><li>Item</li><li>Item</li></ul></div>
    </div>
  </div>
</section>
```

## 6. Split panes — `.split`
Two side-by-side panes, e.g. Benefits vs. Use cases. Each item has a bold lead-in.

```html
<section class="slide" data-kicker="Concept">
  <div class="kicker" data-stagger style="--i:0"><span class="n">06 / 13</span> &nbsp;·&nbsp; Concept</div>
  <h2 class="title title-sm" data-stagger style="--i:1">The <span class="grad">Idea</span> in Two Halves</h2>
  <div class="rule"></div>
  <p class="lead tight" data-stagger style="--i:2">One sentence that sets up both columns.</p>
  <div class="split">
    <div class="pane" data-stagger style="--i:3">
      <div class="eyebrow">Key Benefits</div>
      <div class="it"><b>First benefit</b> with a short explanation</div>
      <div class="it"><b>Second benefit</b> with a short explanation</div>
      <div class="it"><b>Third benefit</b> with a short explanation</div>
    </div>
    <div class="pane" data-stagger style="--i:4">
      <div class="eyebrow">Common Use Cases</div>
      <div class="it"><b>First use case</b> with a short explanation</div>
      <div class="it"><b>Second use case</b> with a short explanation</div>
      <div class="it"><b>Third use case</b> with a short explanation</div>
    </div>
  </div>
</section>
```

## 7. Horizontal pipeline — `.pipe`
A left-to-right sequence of numbered nodes joined by a connector line. Good for steps/requirements.

```html
<section class="slide" data-kicker="Deployment">
  <div class="kicker" data-stagger style="--i:0"><span class="n">07 / 13</span> &nbsp;·&nbsp; Deployment</div>
  <h2 class="title" data-stagger style="--i:1">What It <span class="soft">Involves</span></h2>
  <div class="rule"></div>
  <div class="pipe">
    <div class="pnode" data-stagger style="--i:2"><div class="circle">1</div><div class="plabel">First step <small style="color:var(--tx3)">(detail)</small></div></div>
    <div class="pnode" data-stagger style="--i:3"><div class="circle">2</div><div class="plabel">Second step</div></div>
    <div class="pnode" data-stagger style="--i:4"><div class="circle">3</div><div class="plabel">Third step</div></div>
    <div class="pnode" data-stagger style="--i:5"><div class="circle">4</div><div class="plabel">Fourth step</div></div>
    <div class="pnode" data-stagger style="--i:6"><div class="circle">5</div><div class="plabel">Fifth step</div></div>
  </div>
</section>
```

## 8. Sizing / big figures — `.sizing`
Rows pairing a large gradient figure with a description. Good for specs, stats, recommendations.

```html
<section class="slide" data-kicker="Sizing">
  <div class="kicker" data-stagger style="--i:0"><span class="n">08 / 13</span> &nbsp;·&nbsp; Sizing</div>
  <h2 class="title" data-stagger style="--i:1">Recommended <span class="soft">Sizing</span></h2>
  <div class="rule"></div>
  <div class="sizing">
    <div class="srow" data-stagger style="--i:2">
      <div class="fig grad">2 vCPU · 2 GiB<small>per replica</small></div>
      <div class="desc"><b>Per replica</b> — start here, then scale based on load-test results.</div>
    </div>
    <div class="srow" data-stagger style="--i:3">
      <div class="fig grad">3+<small>replicas (prod)</small></div>
      <div class="desc"><b>Replica count</b> — minimum 3 for production high availability.</div>
    </div>
  </div>
</section>
```

## 9. Comparison table — `.tbl`
Two-column table (option vs. considerations). The considerations cell holds a bulleted `<ul>`.

```html
<section class="slide" data-kicker="Options">
  <div class="kicker" data-stagger style="--i:0"><span class="n">09 / 13</span> &nbsp;·&nbsp; Options</div>
  <h2 class="title title-sm" data-stagger style="--i:1">Choose an <span class="soft">Approach</span></h2>
  <div class="rule"></div>
  <table class="tbl">
    <thead><tr><th class="opt">Option</th><th>Considerations</th></tr></thead>
    <tbody>
      <tr data-stagger style="--i:2">
        <td class="opt"><b>First option</b></td>
        <td class="cons"><ul><li>Consideration one</li><li>Consideration two</li><li>Consideration three</li></ul></td>
      </tr>
      <tr data-stagger style="--i:3">
        <td class="opt"><b>Second option</b></td>
        <td class="cons"><ul><li>Consideration one</li><li>Consideration two</li></ul></td>
      </tr>
      <tr data-stagger style="--i:4">
        <td class="opt"><b>Third option</b></td>
        <td class="cons"><ul><li>Consideration one</li><li>Consideration two</li></ul></td>
      </tr>
    </tbody>
  </table>
</section>
```

## 10. Vertical timeline — `.timeline`
Numbered steps down a vertical line. Good for flows/sequences. Inline `<code>` renders in cyan.

```html
<section class="slide" data-kicker="Flow">
  <div class="kicker" data-stagger style="--i:0"><span class="n">10 / 13</span> &nbsp;·&nbsp; How it works</div>
  <h2 class="title title-sm" data-stagger style="--i:1">Request <span class="soft">Flow</span></h2>
  <div class="rule"></div>
  <div class="timeline">
    <div class="tstep" data-stagger style="--i:2"><div class="tnode">1</div><div class="ttxt">The client gets an <b style="color:var(--tx);font-weight:600">OAuth token</b>.</div></div>
    <div class="tstep" data-stagger style="--i:3"><div class="tnode">2</div><div class="ttxt">The client calls the <b style="color:var(--tx);font-weight:600">runtime URL</b>.</div></div>
    <div class="tstep" data-stagger style="--i:4"><div class="tnode">3</div><div class="ttxt">The token is sent in <code>Authorization: Bearer &lt;token&gt;</code>.</div></div>
    <div class="tstep" data-stagger style="--i:5"><div class="tnode">4</div><div class="ttxt">The service <b style="color:var(--tx);font-weight:600">validates</b> it.</div></div>
    <div class="tstep" data-stagger style="--i:6"><div class="tnode">5</div><div class="ttxt">If valid, it <b style="color:var(--tx);font-weight:600">forwards</b> the request.</div></div>
  </div>
</section>
```

## 11. Section divider — `s-divider`
Full-bleed transition slide: a small label over one giant gradient word with a glow.

```html
<section class="slide s-divider" data-kicker="">
  <div class="dglow"></div>
  <div class="dlabel" data-stagger style="--i:0">Live</div>
  <div class="dword" data-stagger style="--i:1"><span class="grad">Demo</span></div>
</section>
```

## 12. Image / diagram — `s-diagram`
Drops an image into a light, elevated card with a caption. **Use a local file path or a `data:`
URI** for the `src` so the deck stays self-contained. Don't paste huge base64 into chat — reference
a file the user provides.

```html
<section class="slide s-diagram" data-kicker="Architecture">
  <div class="kicker" data-stagger style="--i:0"><span class="n">11 / 13</span> &nbsp;·&nbsp; Architecture</div>
  <h2 class="title title-sm" data-stagger style="--i:1">Demo <span class="soft">Architecture</span></h2>
  <div class="rule"></div>
  <div class="diagram" data-stagger style="--i:2">
    <img src="diagram.png" alt="Architecture diagram" />
  </div>
  <div class="diagram-cap" data-stagger style="--i:3">One-sentence caption explaining what the diagram shows.</div>
</section>
```

## 13. Terminal — `s-terminal`
A mock terminal that types out a command then prints output (animated by the engine). Often the
closing / Q&A slide. Edit the `CMD` and `OUT` strings near the top of the `<script>` engine to
change what it types.

```html
<section class="slide s-terminal" data-kicker="Questions">
  <div class="kicker" data-stagger style="--i:0"><span class="n">12 / 13</span> &nbsp;·&nbsp; Q &amp; A</div>
  <h2 class="title title-sm" data-stagger style="--i:1"><span class="grad">Questions</span></h2>
  <div class="rule"></div>
  <div class="term" data-stagger style="--i:2">
    <div class="bar"><span class="d r"></span><span class="d y"></span><span class="d g"></span><span class="t">bash — thank-you</span></div>
    <div class="body">
      <div class="ln"><span class="prompt">user@host<span class="path"> ~ </span>$</span> <span class="cmd" id="termcmd"></span><span class="cursor" id="termcur"></span></div>
      <div class="ln out" id="termout"></div>
    </div>
  </div>
  <div class="term-cap" data-stagger style="--i:3">Thanks for joining — let's open it up for discussion.</div>
</section>
```

> The terminal uses fixed element IDs (`termcmd`, `termcur`, `termout`). Use **at most one** terminal
> slide per deck.

## 14. Pricing tiers — `.tiers`
Three priced columns plus an optional highlighted keynote and a source footnote.

```html
<section class="slide" data-kicker="Pricing">
  <div class="kicker" data-stagger style="--i:0"><span class="n">13 / 13</span> &nbsp;·&nbsp; Pricing</div>
  <h2 class="title title-sm" data-stagger style="--i:1">Plan <span class="soft">Pricing</span></h2>
  <div class="rule"></div>
  <div class="tiers">
    <div class="tier" data-stagger style="--i:2">
      <div class="tname">Developer</div>
      <div class="tprice">$48<span> / mo</span></div>
      <div class="tmeta">≈ $0.066 / hour · single unit<br><b>Dev &amp; eval</b> — no SLA</div>
    </div>
    <div class="tier" data-stagger style="--i:3">
      <div class="tname">Premium</div>
      <div class="tprice">$2,795<span> / mo</span></div>
      <div class="tmeta">per unit<br><b>Production HA</b> · multi-region</div>
    </div>
    <div class="tier" data-stagger style="--i:4">
      <div class="tname">Add-on</div>
      <div class="tprice">$250<span> / mo</span></div>
      <div class="tmeta">per resource<br><b>Optional</b> — separate from base SKU</div>
    </div>
  </div>
  <div class="price-foot" data-stagger style="--i:5">
    <p class="keynote"><b>Key note:</b> a highlighted callout with the most important caveat or takeaway.</p>
    <p class="src">Source / disclaimer in small muted text.</p>
  </div>
</section>
```

---

## Adding speaker notes
Notes live in the `NOTES` object near the top of the `<script>` engine, keyed by **1-based slide
number**:

```js
const NOTES = {
  2: "Open by framing the problem in one sentence.",
  5: "Spend the most time here — this is the core of the talk.",
  12: "Wrap up and invite questions.",
};
```

Slides without an entry show "No speaker notes for this slide." Press **N** in the deck to view them.

## Slide-count housekeeping
- The counter, kicker numbers, and progress bar are all derived from the number of `.slide`
  sections — **don't hand-edit them**; just add/remove sections.
- The `brandfoot` text (bottom-left) and the page `<title>` are the only two places you set the deck
  name. Update both to match the talk.
