"""Write CHANGELOG.md: every new or changed value in phase 2 and its source.

Run:  python3 tools/build_changelog.py      (after build_references_p2, ship_bases, build_refrigerants, build_overlays)
Reads phase 1 (next to this folder) and phase 2 build outputs; writes CHANGELOG.md.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P1 = os.path.join(os.path.dirname(ROOT), "field-app-handoff")
sys.path.insert(0, HERE)
from p2_common import ERRATA  # noqa: E402


def J(*p):
    return json.load(open(os.path.join(*p)))


refs2 = {r["id"]: r for r in J(ROOT, "references.json")["references"]}
refchg = J(ROOT, "build", "ref-changes.json")
refrig = J(ROOT, "build", "refrigerant-changes.json")
tcmp = J(ROOT, "build", "template-compare.json")
ovidx = J(ROOT, "overlays", "index.json")
L = []
w = L.append


def one(s):
    return " ".join(str(s).split())


def src_text(r):
    out = []
    for s in r.get("sources", []):
        bits = [s.get("publisher"), s.get("title"), s.get("doc_number"), s.get("revision")]
        t = ", ".join(one(b) for b in bits if b)
        if s.get("page"):
            t += f", {one(s['page'])}"
        if s.get("hosted_by"):
            t += f" (hosted by {one(s['hosted_by'])})"
        out.append(t)
    return "; ".join(out) or "no source listed"


def tgt_text(t):
    if t is None:
        return "none"
    if isinstance(t, list):
        return " | ".join(tgt_text(x) for x in t)
    lim = []
    if "min" in t:
        lim.append(f"min {t['min']}")
    if "max" in t:
        lim.append(f"max {t['max']}")
    w_ = f" when {json.dumps(t['when'])}" if t.get("when") else ""
    ex = ""
    if t.get("examples"):
        ex = " Examples: " + "; ".join(f"{one(e.get('text', ''))} ({', '.join(e.get('refs', [])) or e.get('ref', '')})"
                                     for e in t["examples"])
    return (f"{t.get('kind')}{(' (' + ', '.join(lim) + ')') if lim else ''}{w_}, {t.get('status')}, refs "
            f"{', '.join(t.get('refs', []))}: \"{one(t.get('text', ''))}\"{ex}")


w("# CHANGELOG: field app handoff, phase 2")
w("")
w("Every value that phase 2 added or changed, with its source. Phase 1 files are not edited; changed copies are in this folder. "
  "Full source details (publisher, document number, revision, URL, page, quote) are in `references.json` under each id. "
  "Statuses: verified, secondary, training_sheet, practice, unverified, conflicting (unverified and conflicting never raise more than a watch).")
w("")
w("Contents: 1 Schema · 2 Phase 1 references changed · 3 Refrigerant files · 4 Base templates · 5 Errata · 6 New references · 7 Overlays")
w("")

# 1 schema
w("## 1. Schema 1.0.0 to 1.1.0 (backward compatible)")
w("")
w("Every phase 1 file still validates against the 1.1.0 schema; every addition is optional. Built by `tools/build_schema.py` from phase 1's schema.")
w("")
for line in [
    "`template_kind`: `base` (default) or `overlay`.",
    "`extends`: `<base id>@<x.y.z>`; required on an overlay. Compatible when the base id matches, the major version matches and the base version is equal or newer.",
    "Overlay rules (allOf): an overlay needs `extends` and `manufacturer.make`; a base needs at least one mode and has no `target_overrides`.",
    "`manufacturer`: `make`, `aliases`, `controllers`, `models`, `scope_note`, and `match_asset` {make: [asset keys], model: [asset keys]} (first filled key wins; default `make` / `model`).",
    "Model lists match as prefixes (an implicit trailing `*`).",
    "Condition ops `glob` and `not_glob`: case-insensitive; spaces, hyphens, slashes and dots are removed from pattern and text before matching (`ACH580-01*` matches `ACH58001...`).",
    "`fault_codes`: code, match keys, title, meaning, checks, reset, controller, models, applies_to_text, page, refs, status.",
    "`data_tables`: lookup grids and tables (sensor resistance, setpoints, parameters, specs, fault lists, other).",
    "`target_overrides`: per-field targets with a `when`, placed ahead of the base targets on merge.",
    "`coverage`: sourced / unverified / missing / blocked text per overlay.",
    "`section.after`: where an overlay section goes in the merged template.",
    "Compute `table_lookup_2d(table:<id>, row, col)`: nearest grid point (halves round up); outside the grid or a blank cell gives no value.",
    "Pattern-table cells `normal_or_high` and `normal_or_low`.",
    "Field reference fallback `a|b` (first value present) is phase 1 behaviour, now used by `air_split_dev`.",
]:
    w(f"- {line}")
w("")

# 2 phase 1 references
w(f"## 2. Phase 1 references changed ({len(refchg['changes'])})")
w("")
w("Open item numbers are phase 1 README items 1-7. Notes on these references were rewritten to say what phase 2 found; the old note text is kept at the end of each new note.")
w("")
for c in refchg["changes"]:
    r = refs2.get(c["id"], {})
    w(f"### {c['id']}: {one(c.get('topic', ''))} (open item {c.get('open_item')})")
    f = c["fields"]
    if "status" in f:
        w(f"- Status: {f['status']['old']} to **{f['status']['new']}**")
    else:
        w(f"- Status: {r.get('status')} (unchanged)")
    for k in ("value", "conditions"):
        if k in f:
            w(f"- {k.capitalize()} was: {one(f[k]['old'])}")
            w(f"- {k.capitalize()} now: {one(f[k]['new'])}")
    if "notes" in f and len(f) == 1:
        w("- Notes only (value unchanged).")
    if c.get("sources_added"):
        w(f"- Sources added: {c['sources_added']}. {src_text({'sources': r.get('sources', [])[-c['sources_added']:]})}")
    if c.get("see_also"):
        w(f"- See also: {', '.join(c['see_also'])}")
    w("")

# 3 refrigerants
w(f"## 3. Refrigerant files ({len(refrig['changes'])})")
w("")
w("Safety class values unchanged; status raised from unverified to verified. Not shipped: `refrigerants/index.json` (unchanged).")
w("")
for c in refrig["changes"]:
    w(f"- `{c['file']}` {c['id']}: {c['value']}; status {c['old']['status']} to {c['new']['status']}; source now: {one(c['new']['source'])}")
w("")

# 4 templates
w(f"## 4. Base templates ({len(tcmp['changed'])} changed, {len(tcmp['unchanged'])} unchanged)")
w("")
w(f"Unchanged, phase 1 1.0.0 stays: {', '.join(tcmp['unchanged'])}. Each changed base is 1.1.0 and is listed in `checklists/index.json`.")
w("")
for tid in tcmp["changed"]:
    a = J(P1, "checklists", f"{tid}.json")
    b = J(ROOT, "checklists", f"{tid}.json")
    w(f"### {tid} ({a['version']} to {b['version']})")
    fa = {x["id"]: x for x in a["fields"]}
    fb = {x["id"]: x for x in b["fields"]}
    sa = {x["id"]: x for x in a["sections"]}
    sb = {x["id"]: x for x in b["sections"]}
    for k in sb:
        if k not in sa:
            w(f"- Section added `{k}`: {sb[k].get('title')}")
    for k in sa:
        if k not in sb:
            w(f"- Section removed `{k}`: {sa[k].get('title')}")
    for k in fb:
        if k not in fa:
            x = fb[k]
            extra = f"; compute {json.dumps(x['compute'])}" if x.get("compute") else ""
            w(f"- Field added `{k}` ({x.get('label')}, {x.get('type')}{', ' + x['unit'] if x.get('unit') else ''}){extra}; target: {tgt_text(x.get('target'))}")
    for k in fa:
        if k not in fb:
            w(f"- Field removed `{k}` ({fa[k].get('label')})")
    for k in fb:
        if k in fa and fa[k] != fb[k]:
            ta, tb = fa[k].get("target"), fb[k].get("target")
            if ta != tb:
                w(f"- Target changed `{k}` ({fb[k].get('label')})")
                w(f"  - was: {tgt_text(ta)}")
                w(f"  - now: {tgt_text(tb)}")
            other = [p for p in set(fa[k]) | set(fb[k]) if p != "target" and fa[k].get(p) != fb[k].get(p)]
            if other:
                w(f"- Field `{k}` also changed: {', '.join(sorted(other))}")
    ra = {x["id"]: x for x in a.get("rules", [])}
    rb = {x["id"]: x for x in b.get("rules", [])}
    for k in rb:
        if k not in ra:
            w(f"- Rule added `{k}`: {one(rb[k].get('message') or rb[k].get('title') or '')} ({rb[k].get('status')}, refs {', '.join(rb[k].get('refs', []))})")
        elif ra[k] != rb[k]:
            w(f"- Rule changed `{k}`: {one(rb[k].get('message') or rb[k].get('title') or '')} ({rb[k].get('status')}, refs {', '.join(rb[k].get('refs', []))})")
    for k in ra:
        if k not in rb:
            w(f"- Rule removed `{k}`")
    ka = {x["id"]: x for x in a.get("known_issues", [])}
    kb = {x["id"]: x for x in b.get("known_issues", [])}
    for k in kb:
        if k not in ka or ka[k] != kb[k]:
            x = kb[k]
            w(f"- Known issue {'added' if k not in ka else 'changed'} `{k}`: {one(x.get('title', ''))}. {one(x.get('text') or x.get('body') or '')} ({x.get('status')}, refs {', '.join(x.get('refs', []))})")
    for k in ka:
        if k not in kb:
            w(f"- Known issue removed `{k}`")
    pa = {x["id"]: x for x in a.get("pattern_tables", [])}
    for pt in b.get("pattern_tables", []):
        old = pa.get(pt["id"])
        if old is None:
            w(f"- Pattern table added `{pt['id']}`")
            continue
        orow = {r["label"]: r for r in old["rows"]}
        if old.get("title") != pt.get("title"):
            w(f"- Pattern table `{pt['id']}` title now: {pt.get('title')}")
        for r in pt["rows"]:
            o = orow.get(r["label"])
            if o is None:
                w(f"- Pattern row added `{pt['id']}` / {r['label']}")
                continue
            for col, v in r["cells"].items():
                if o["cells"].get(col) != v:
                    w(f"- Pattern cell `{pt['id']}` / {r['label']} / {col}: {o['cells'].get(col)} to **{v}** ({r.get('status')}): {one(r.get('notes', ''))}")
            if o.get("status") != r.get("status"):
                w(f"- Pattern row `{pt['id']}` / {r['label']}: status {o.get('status')} to {r.get('status')}")
    da = {x["id"] for x in a.get("data_tables", [])}
    for d in b.get("data_tables", []):
        if d["id"] not in da:
            w(f"- Data table added `{d['id']}`: {d.get('title')} ({d.get('status')}, refs {', '.join(d.get('refs', []))}, {d.get('page', '')}). {one(d.get('notes', ''))}")
    aa = {x["key"] if isinstance(x, dict) else x for x in a.get("asset_fields", [])}
    for x in b.get("asset_fields", []):
        key = x["key"] if isinstance(x, dict) else x
        if key not in aa:
            w(f"- Asset field added `{key}`")
    newrefs = [x for x in b.get("references", []) if x not in a.get("references", [])]
    if newrefs:
        w(f"- References now listed: {len(b.get('references', []))} ({len(newrefs)} new)")
    if a.get("status_note") != b.get("status_note"):
        w(f"- Status note now: {one(b.get('status_note', ''))}")
    w("")
w("Builder source diffs against phase 1: `build/base-builder-build_templates.diff`, `build/base-builder-tpl_lib.diff`.")
w("")

# 5 errata
w(f"## 5. Errata applied to the research ({len(ERRATA)})")
w("")
w("From the independent spot check (55 items re-read from the source: 53 match, 2 partial; both partials corrected here) and the audit.")
w("")
for (f, i), e in ERRATA.items():
    w(f"- {f} {i}: {e['note']}")
w("")

# 6 new refs
p2 = [r for r in refs2.values() if r["id"].startswith("P2-")]
w(f"## 6. New references ({len(p2)})")
w("")
counts = {}
for r in p2:
    counts[r["status"]] = counts.get(r["status"], 0) + 1
w("By status: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items(), key=lambda kv: -kv[1])) + ". "
  "Tables are summarised here; the full table is in the data_tables of the template or overlay that cites the reference.")
w("")
groups = {}
for r in p2:
    g = (r.get("origin") or "").split(" item ")[0].replace("phase2 research ", "") or "other"
    groups.setdefault(g, []).append(r)
for g in sorted(groups):
    w(f"### {g} ({len(groups[g])})")
    w("")
    for r in groups[g]:
        v = one(r.get("value", ""))
        if len(v) > 400:
            v = v[:400].rsplit(" ", 1)[0] + " ... (full text in references.json)"
        cond = one(r.get("conditions", ""))
        if len(cond) > 200:
            cond = cond[:200].rsplit(" ", 1)[0] + " ..."
        w(f"- **{r['id']}** ({r['status']}) {one(r['topic'])}: {v}{(' [' + cond + ']') if cond else ''}. Source: {src_text(r)}")
    w("")

# 7 overlays
ov = ovidx["overlays"] if "overlays" in ovidx else ovidx["templates"]
w(f"## 7. Overlays ({len(ov)})")
w("")
w("All new, version 1.0.0, in `overlays/`. A stub has no sourced items and says why.")
w("")
w("| Overlay | Extends | Items | By status |")
w("|---|---|---|---|")
for e in ov:
    st = ", ".join(f"{k} {v}" for k, v in e.get("items_by_status", {}).items()) or "stub"
    w(f"| {e['id']} | {e['extends']} | {e['items']} | {st} |")
w("")
open(os.path.join(ROOT, "CHANGELOG.md"), "w").write("\n".join(L) + "\n")
print(f"CHANGELOG.md: {len(L)} lines")
