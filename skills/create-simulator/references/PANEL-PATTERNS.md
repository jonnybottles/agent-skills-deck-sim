# Panel Patterns — the dock

The dock holds **1 to 3 panels**, built by the engine from `PANELS`. Widths come from each panel's
`weight`, used as `fr` units.

```js
const PANELS = [
  { id:'chat', type:'chat', weight:28, title:'Client', sub:'the caller', empty:'' },
  { id:'insp', type:'inspector', weight:37, title:'PAYLOAD INSPECTOR',
    sub:'what the data looks like right now' },
  { id:'log',  type:'log', weight:27, title:'TELEMETRY', sub:'the record being written',
    empty:'No records yet. The trail writes itself as the request moves.' }
];
```

| Key | Notes |
| --- | --- |
| `id` | Unique. Becomes the DOM id `panel-<id>`. |
| `type` | `chat` · `inspector` · `log` · `code` · `metrics`. |
| `weight` | Grid share. The proven trio is `28 / 37 / 27`. |
| `title` | Header text, mono, muted. |
| `sub` | Optional bolded continuation after a `·`. |
| `field` | Which `STEPS` key it reads. Defaults to `type` — set it only if you have two panels of the same type. |
| `empty` | Placeholder shown before anything has happened. |

**Choosing a layout**

| Panels | Use when |
| --- | --- |
| 3 | The default. A voice, a payload, and a record. Almost always right. |
| 2 | The story has no conversational surface — e.g. `code` + `log`. Weights `50 / 50` or `55 / 45`. |
| 1 | A single dense artifact is the whole point. Weight is irrelevant. |

---

## `chat` — the conversational surface *(append, typed)*

The human-facing half. Messages accumulate; each is typed out character by character, then the rich
markup is swapped in so tags never appear mid-type.

```js
chat:[
  {who:'user',  type:true, t:'Place order #4417 for two units.'},
  {who:'agent', type:true, t:'Got it &mdash; validating the request.'},
  {who:'sys',   t:'connection established <span class="ok">&#10003;</span>'}
]
```

| Key | Notes |
| --- | --- |
| `who` | `user` (right, cyan) · `agent` (left, surface) · `sys` (left, small mono, no bubble) |
| `t` | The message. Markup and entities allowed. `.ok` renders green. |
| `type` | `true` to type it out. Omit for an instant line — good for `sys`. |

Use `chatAfter:true` on the step when the message is the *result* of the packet arriving.

---

## `inspector` — the payload, right now *(replace)*

**The panel that carries the argument.** Widest by default, changes every step, mono body.

```js
inspector:{
  tone:'safe', toneLabel:'GATE · REBUILD', title:'Rebuilt from the allow-list, value by value',
  rows:[
    {sec:'On the chart · nothing on the form accepts these'},
    {t:'name · date of birth · record number', strike:true},

    {sec:'Sent · every value picked from a fixed list'},
    {head:true},
    {from:'age 72',   field:'age_band', to:'70-79'},
    {from:'eGFR 46',  field:'renal',    to:'moderate <i>1 of 4</i>'},

    {t:'intent: lookup', k:true},
    {t:'identifiers: <span class="ok">0</span>', html:true}
  ],
  note:'Nothing was detected or removed. There was nowhere to put it.'
}
```

**Header**

| Key | Notes |
| --- | --- |
| `tone` | `note` (neutral) · `safe` (green) · `warn` (yellow) · `info` (cyan) |
| `toneLabel` | The uppercase pill. Short: `INBOUND`, `VALIDATED`, `ON THE WIRE`. |
| `title` | One line, sans-serif, bold. |
| `note` | Optional italic footnote. **Use it for the point of the step.** |

**Row kinds** — mix freely, in order:

| Shape | Renders as |
| --- | --- |
| `{t:'…'}` | A plain mono line. |
| `{t:'…', k:true}` | Same, in cyan. Use for values that matter. |
| `{t:'… <b>…</b>', html:true}` | Markup passes through either way; `html` is documentation for the reader. |
| `{t:'…', strike:true}` | Struck through in red — "this exists but is not going anywhere". |
| `{sec:'…'}` | A small uppercase section heading. |
| `{head:true}` | Column headings for the mapping rows. Override with `h1`/`h2`/`h3`. |
| `{from:'…', field:'…', to:'…'}` | A three-column mapping row: *what was held* → *which field* → *what was picked*. Wrap a count in `<i>…</i>` for the muted "2 of 5" suffix. |

The mapping rows are the strongest device in the whole engine — reading **down** the third column
shows the audience exactly what crossed and nothing else.

---

## `log` — the record being written *(append, timestamped)*

Rows accumulate with a timestamp derived from `CONFIG.clock` and the step number, so the trail
"writes itself" as the run proceeds.

```js
log:[{badge:'RELEASED', tone:'green',
      t:'crossing record @ the choke point &middot; <b>0</b> detector hits'}]
```

| Key | Notes |
| --- | --- |
| `badge` | Short uppercase verdict: `ACCEPTED`, `RELEASED`, `DISPATCH`, `CAPTURED`, `PROTECTED`. |
| `tone` | `green` (a pass) · `az` (informational) · `purple` (stored evidence). |
| `t` | The record. Markup allowed; `<b>` for the number that matters. |

Give a step `log:[]` (or omit it) when nothing is written — the gaps are meaningful.

---

## `code` — a payload or source block *(replace)*

For simulators where the artifact is a document, a config, a query or a diff.

```js
code:{ title:'clinical_question.json', numbers:true, lines:[
  {t:'{'},
  {t:'  "intent": <span class="k">"lookup"</span>,', hl:true},
  {t:'  "age_band": "70-79",', add:true},
  {t:'  "name": "…"', del:true},
  {t:'}'},
  {t:'// nothing else can be expressed here', }
]}
```

| Key | Notes |
| --- | --- |
| `title` | Optional filename/heading. |
| `numbers` | `true` to show line numbers (override per line with `n`). |
| `lines` | Strings, or objects with `t` plus one of `hl` (cyan highlight), `add` (green), `del` (red, struck). |

Inline spans inside `t`: `.k` cyan · `.ok` green · `.warn` yellow · `.bad` red · `.cm` muted italic
(comments).

---

## `metrics` — the numbers *(replace)*

For simulators about throughput, cost, coverage or risk.

```js
metrics:[
  {label:'Requests validated', value:'7 / 7',  delta:'100%', tone:'up'},
  {label:'Identifiers released', value:'0',    tone:'up'},
  {label:'Round trip',          value:'214ms', delta:'-38ms', tone:'az'},
  {label:'Rejected',            value:'1',     delta:'+1', tone:'down'}
]
```

| Key | Notes |
| --- | --- |
| `label` | Left column, light sans. |
| `value` | The number. Mono, bold, large. |
| `delta` | Optional pill on the right. |
| `tone` | `up` (green) · `down` (red) · `warn` (yellow) · `az` (cyan) · omit for neutral. |

---

## Panel discipline

- **Append panels tell the story over time; replace panels tell it right now.** Have at least one
  of each unless you have a strong reason.
- Keep every payload short enough to fit **without scrolling at 1280×720**. If it doesn't fit, it's
  two steps.
- Panel headers are furniture — write them once and leave them.
- A step that changes nothing in any panel is a step that shouldn't exist.
