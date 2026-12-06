"""Write CHANGELOG.md: every phase 3 change, with the lists and tables generated from the files themselves.

Run after the templates, overlays and tests are built:  python3 tools/build_changelog_p3.py
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P2 = os.path.join(os.path.dirname(ROOT), "field-app-phase2")
BASES = ["split-ac-hp", "refrigeration-walkin-reachin", "crac-crah"]


def load(p):
    return json.load(open(p))


def cond_text(t, c):
    """Short plain text for a section condition (enough for a changelog line)."""
    if not c:
        return "always"
    if "all" in c:
        return " and ".join(cond_text(t, x) for x in c["all"])
    if "any" in c:
        xs = c["any"]
        if len(xs) == 2 and {x.get("op") for x in xs} >= {"empty"} and xs[0].get("field") == xs[1].get("field"):
            hit = [x for x in xs if x.get("op") != "empty"][0]
            return f"{cond_text(t, hit)} (or not entered)"
        return "(" + " or ".join(cond_text(t, x) for x in xs) + ")"
    f, op, v = c.get("field", ""), c.get("op"), c.get("value")
    f = f.replace("asset:", "")
    if op == "empty":
        return f"{f} empty"
    if op in ("eq", "in"):
        return f"{f} = {' / '.join(map(str, v)) if isinstance(v, list) else v}"
    if op in ("ne", "not_in"):
        return f"{f} not {' / '.join(map(str, v)) if isinstance(v, list) else v}"
    return f"{f} {op} {v}"


def strip_scope(c):
    if not c:
        return None
    if c.get("field") == "jb_scope":
        return None
    for k in ("all", "any"):
        if k in c:
            xs = [strip_scope(x) for x in c[k]]
            xs = [x for x in xs if x]
            if k == "any" and len(xs) != len(c[k]):
                return None          # an 'any' that held the scope test is the scope test
            if not xs:
                return None
            return xs[0] if len(xs) == 1 else {k: xs}
    return c


def renamed(t, obj):
    """JSON text of a phase 2 object with its old asset keys replaced by the 2.0.0 keys (migration map)."""
    mp = {e["from"]: e["to"] for m in t.get("asset_key_migrations", []) for e in m["map"]}
    txt = json.dumps(obj, sort_keys=True)
    txt = re.sub(r'(asset:)([A-Za-z0-9_]+)', lambda m: m.group(1) + mp.get(m.group(2), m.group(2)), txt)
    txt = re.sub(r'("asset_link": ")([A-Za-z0-9_]+)', lambda m: m.group(1) + mp.get(m.group(2), m.group(2)), txt)
    txt = re.sub(r'("count_from_asset": ")([A-Za-z0-9_]+)', lambda m: m.group(1) + mp.get(m.group(2), m.group(2)), txt)
    return txt


def other_changes(tid, t, p):
    L = []
    # sections: titles, moved fields, repeats
    P = {x["id"]: x for x in p["sections"]}
    where = {f: x["id"] for x in t["sections"] for f in x["fields"]}
    sec = []
    for x in t["sections"]:
        a = P.get(x["id"])
        if not a:
            continue
        if a.get("title") != x.get("title"):
            sec.append(f"`{x['id']}` title \"{a['title']}\" -> \"{x['title']}\"")
        moved = [f for f in a["fields"] if where.get(f) != x["id"]]
        if moved:
            sec.append(f"`{x['id']}`: " + ", ".join(f"`{f}`" for f in moved) + f" moved to `{where[moved[0]]}`"
                       + (" (now per evaporator)" if (next(y for y in t["sections"] if y["id"] == where[moved[0]]).get("repeat") or {}).get("group") == "evaporator" else ""))
        ra, rb = a.get("repeat"), x.get("repeat")
        if ra != rb:
            if not ra:
                sec.append(f"`{x['id']}` now repeats per {rb['group']} (count from `{rb.get('count_from_asset')}`)")
            elif renamed(t, ra) == json.dumps(rb, sort_keys=True):
                sec.append(f"`{x['id']}` repeat count read from `{rb.get('count_from_asset')}` (was `{ra.get('count_from_asset')}`)")
            else:
                sec.append(f"`{x['id']}` repeat {json.dumps(ra)} -> {json.dumps(rb)}")
        if a.get("group") != x.get("group"):
            sec.append(f"`{x['id']}` drawn under \"{x.get('group')}\"")
    if sec:
        L.append("- Other section changes: " + "; ".join(sec) + ".")
    # fields
    fa = {f["id"]: f for f in p["fields"]}
    fb = {f["id"]: f for f in t["fields"]}
    only, other = [], []
    for i, f in fa.items():
        if json.dumps(f, sort_keys=True) == json.dumps(fb[i], sort_keys=True):
            continue
        (only if renamed(t, f) == json.dumps(fb[i], sort_keys=True) else other).append(i)
    if only:
        L.append(f"- Fields whose only change is the asset key rename ({len(only)}): " + ", ".join(f"`{x}`" for x in only) + ".")
    if other:
        L.append(f"- Fields changed beyond the rename ({len(other)}): " + ", ".join(f"`{x}`" for x in other) + " (section 5).")
    # rules
    ra = {r["id"]: r for r in p.get("rules", [])}
    rb = {r["id"]: r for r in t.get("rules", [])}
    rch = [i for i in ra if json.dumps(ra[i], sort_keys=True) != json.dumps(rb[i], sort_keys=True)]
    rbeyond = [i for i in rch if renamed(t, ra[i]) != json.dumps(rb[i], sort_keys=True)]
    if rch:
        L.append(f"- Rules whose only change is the asset key rename ({len(rch) - len(rbeyond)}): "
                 + ", ".join(f"`{x}`" for x in rch if x not in rbeyond) + "." if len(rch) > len(rbeyond) else "")
    if rbeyond:
        L.append("- Rules changed beyond the rename: " + ", ".join(f"`{x}`" for x in rbeyond) + ".")
    # known issues
    ka = {k["id"]: k for k in p.get("known_issues", [])}
    kb = {k["id"]: k for k in t.get("known_issues", [])}
    fg = {k["id"]: k for k in load(os.path.join(P2, "checklists", "furnace-gas.json")).get("known_issues", [])}
    added = [i for i in kb if i not in ka]
    if added:
        parts = []
        for i in added:
            src = "from phase 2 `furnace-gas`" if i in fg else "new"
            same = i in fg and json.dumps(fg[i], sort_keys=True) == json.dumps(kb[i], sort_keys=True)
            parts.append(f"`{i}` ({src}{', unchanged' if same else ', limited to the indoor unit' + (' when it is a gas furnace or not entered' if (kb[i].get('applies_to') or {}).get('condition') else '')})")
        L.append("- Known issues added: " + "; ".join(parts) + ".")
    kch = []
    for i in ka:
        a, b = ka[i], kb[i]
        if json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True):
            continue
        bits = []
        comp = (b.get("applies_to") or {}).get("component")
        if comp and not (a.get("applies_to") or {}).get("component"):
            bits.append(f"unit `{comp}`")
        if b.get("scope_keys") and not a.get("scope_keys"):
            bits.append("models compared with " + ", ".join(f"`{k}`" for k in b["scope_keys"]) + ", make not compared")
        rest = {k for k in set(a) | set(b) if a.get(k) != b.get(k)} - {"applies_to", "scope_keys"}
        at = {k for k in set(a.get("applies_to") or {}) | set(b.get("applies_to") or {})
              if (a.get("applies_to") or {}).get(k) != (b.get("applies_to") or {}).get(k)} - {"component"}
        if rest or at:
            bits.append("other: " + ", ".join(sorted(rest | at)))
        kch.append(f"`{i}` ({'; '.join(bits)})")
    if kch:
        L.append("- Known issues changed: " + "; ".join(kch) + ".")
    # references, description, status note
    refa, refb = p.get("references", []), t.get("references", [])
    if refa != refb:
        add = [r for r in refb if r not in refa]
        rem = [r for r in refa if r not in refb]
        L.append(f"- Reference list: {len(add)} added ({', '.join(add)}), {len(rem)} removed; all were already in phase 2 "
                 "`references.json` and in the phase 2 templates the content was copied from.")
    if p.get("description") != t.get("description") or p.get("status_note") != t.get("status_note"):
        L.append("- `description` rewritten to describe the units; `status_note` counts recomputed for the added fields, whose statuses "
                 "are those of the phase 2 fields they copy.")
    return [x for x in L if x]


def template_part(tid):
    t = load(os.path.join(ROOT, "checklists", tid + ".json"))
    p = load(os.path.join(P2, "checklists", tid + ".json"))
    P = {s["id"]: s for s in p["sections"]}
    pf, tf = {f["id"] for f in p["fields"]}, {f["id"]: f for f in t["fields"]}
    pr, tr = {r["id"] for r in p.get("rules", [])}, [r["id"] for r in t.get("rules", [])]
    comps = {c["role"]: c for c in t["components"]}
    L = [f"### {tid} {p['version']} -> {t['version']}", ""]
    if p["title"] != t["title"]:
        L.append(f"- Title: \"{p['title']}\" -> \"{t['title']}\".")
    L.append(f"- Sections {len(p['sections'])} -> {len(t['sections'])}, fields {len(p['fields'])} -> {len(t['fields'])}, "
             f"rules {len(p.get('rules', []))} -> {len(t.get('rules', []))}, asset keys {len(p['asset_fields'])} -> {len(t['asset_fields'])}. "
             "No phase 2 section, field or rule was removed or renumbered.")
    L.append("- Components:")
    for c in t["components"]:
        typ = next((a for a in t["asset_fields"] if a["key"] == f"{c['role']}.type"), None)
        types = " / ".join(ch["label"] for ch in (typ or {}).get("choices", [])) if typ else "no type choice"
        extra = []
        if c.get("primary"):
            extra.append("primary (core make / model / serial mirror it)")
        if c.get("optional"):
            extra.append("optional")
        if c.get("repeat"):
            r = c["repeat"]
            extra.append(f"repeats as '{r['group']}' ({r.get('min', 1)}-{r.get('max')}, count from asset key {r.get('count_from_asset')})")
        L.append(f"  - `{c['role']}` \"{c['label']}\": {types}" + (f"; {', '.join(extra)}" if extra else "") + ".")
    L.append("- Sections by unit (no unit = whole system):")
    by = {}
    for s in t["sections"]:
        by.setdefault(s.get("component") or "", []).append(s["id"])
    for r in [c["role"] for c in t["components"]] + [""]:
        if by.get(r):
            L.append(f"  - {comps[r]['label'] if r else 'System'}: " + ", ".join(f"`{x}`" for x in by[r]))
    new_secs = [s for s in t["sections"] if s["id"] not in P]
    if new_secs:
        L.append("- New sections: " + "; ".join(f"`{s['id']}` \"{s['title']}\" ({len(s['fields'])} fields)" for s in new_secs) + ".")
    newf = [x for x in tf if x not in pf]
    if newf:
        L.append(f"- New fields ({len(newf)}): " + ", ".join(f"`{x}`" for x in newf) + ".")
    newr = [x for x in tr if x not in pr]
    if newr:
        L.append(f"- New rules ({len(newr)}): " + ", ".join(f"`{x}`" for x in newr) + ".")
    changed = []
    for s in t["sections"]:
        if s["id"] in P:
            a, b = strip_scope(P[s["id"]].get("show_if")), strip_scope(s.get("show_if"))
            a2 = json.dumps(a, sort_keys=True).replace("asset:", "")
            if a != b and not (a and b):
                changed.append((s["id"], cond_text(p, a), cond_text(t, b)))
            elif a != b:
                changed.append((s["id"], cond_text(p, a), cond_text(t, b)))
    if changed:
        L.append("- Section conditions that changed (besides the units-worked-on filter, which every unit section has):")
        for sid, a, b in changed:
            L.append(f"  - `{sid}`: {a} -> {b}")
    L += other_changes(tid, t, p)
    L.append("- Asset key migration (an asset saved under 1.x is mapped on load; `inferred` = assigned by inference, the app asks the tech to confirm):")
    L.append("")
    L.append("  | Old key (1.1.0) | New key (2.0.0) | Values | Inferred |")
    L.append("  |---|---|---|---|")
    for m in t.get("asset_key_migrations", []):
        for e in m["map"]:
            vals = ", ".join(f"{k} -> {v}" for k, v in (e.get("values") or {}).items())
            L.append(f"  | `{e['from']}` | `{e['to']}` | {vals} | {'yes' if e.get('inferred') else ''} |")
    L.append("")
    for m in t.get("asset_key_migrations", []):
        L.append(f"  Migration note in the file: {m['note']}")
    L.append("")
    return L


def overlay_part():
    idx = load(os.path.join(ROOT, "overlays", "index.json"))
    L = ["Items = fault codes + data tables + manufacturer notes + known issues + fields, counted as phase 2's index counts them.", "",
         "| Overlay | Version | Unit | Change | Items |", "|---|---|---|---|---|"]
    for o in idx["overlays"]:
        if o.get("shipped_in") != "phase3":
            continue
        if o.get("replaces"):
            ch = f"re-targeted (replaces {o['replaces']})"
        elif (o.get("derived_from") or "").startswith("furnace-gas--"):
            ch = f"new: entries of {o['derived_from']} on the indoor unit; applies only to a gas furnace (or type not entered)"
        elif o.get("component") == "evaporator":
            ch = (f"new: evaporator (unit cooler) entries moved out of {o['derived_from']}, plus the controller entries and hc-006 "
                  "it shares with the condensing unit file")
        else:
            ch = f"new: indoor-unit entries moved out of {o['derived_from']}"
        L.append(f"| `{o['id']}` | {o['version']} | {o.get('component')} | {ch} | {o['items']} |")
    return L


def moved_entries():
    out = []
    for oid in ("carrier", "goodman", "lennox", "trane"):
        o = load(os.path.join(ROOT, "overlays", f"split-ac-hp--{oid}-indoor.json"))
        for k in ("manufacturer_notes", "fault_codes", "known_issues", "data_tables"):
            for e in o.get(k, []):
                out.append(f"`{e['id']}` ({e.get('title', '')[:70].rstrip()}...; models {', '.join(e.get('models') or ['all'])})")
    return out


def main():
    cases = load(os.path.join(ROOT, "tests", "golden-cases-phase3.json"))["cases"]
    L = ["# Phase 3 changelog: split systems and other two-unit systems", "",
         "Every change in this folder against phase 2. No new numeric value, target, band or source was added: references.json is "
         "phase 2's, unchanged. Readings keep their phase 2 id, label, target, status and source; what moved is which unit an "
         "asset key and a section belong to. Section 5 lists the changes that alter a result, each with the reason.", "",
         "## 1. Schema 1.2.0 (`schema/template.schema.json`)", "",
         "All additions are optional; every phase 1 (12) and phase 2 (10 bases, 64 overlays) file validates unchanged "
         "(`tools/validate_all_p3.py`).", "",
         "- `components[]`: the units of one system asset. Each has `role`, `label`, optional `description`, `primary` (the unit whose "
         "make / model / serial the core keys mirror), `optional`, and `repeat` {`label`, `group`, `min`, `max`, `count_from_asset`} "
         "for a unit there can be several of (evaporators).",
         "- Asset keys may carry a role prefix: `outdoor.make`, `evaporator.nameplate_volts_min` (`$defs/asset_key`). "
         "`asset_field.component` names the unit whose data tag prints the key.",
         "- `section.component`: the unit a section checks. No component = whole system (refrigerant circuit, line set, airflow, job, steps).",
         "- `asset_key_migrations[]` {`from_major`, `note`, `map[{from, to, values, inferred}]`}: how an asset saved under an older "
         "major version maps onto the new keys.",
         "- Overlay `manufacturer.component`, `manufacturer.applies_when` (condition over asset keys; false = neither applied nor offered), "
         "`manufacturer.match_asset.controller` (default `controller`, or `<role>.controller` with a component).",
         "- `scope_keys` on fault codes, data tables, manufacturer notes and known issues: the asset keys an item's `models` list is "
         "compared with, when that is not the unit model (a controller or thermostat model, a compressor model).",
         "- `manufacturer_note.component`, `known_issue.applies_to.component`.",
         "- Pass/fail fields: `fail_note` (default true) and `fail_note_hint` (Jake's request R6). The note is stored as "
         "`<field>__note` or `<field>[n]__note`; no template has to change to get it.",
         "- `schema_version` description now reads 1.0.x, 1.1.x or 1.2.x (the pattern already allowed it).", "",
         "## 2. Base templates (`checklists/`)", "",
         "Three bases are re-built at 2.0.0 (major bump: asset keys moved). The other nine are unchanged; `checklists/index.json` "
         "lists all twelve and points at the phase 2 or phase 1 file where that is still current.", ""]
    for tid in BASES:
        L += template_part(tid)
    split = load(os.path.join(ROOT, "checklists", "split-ac-hp.json"))
    gh_ids = next(x for x in split["sections"] if x["id"] == "gas_heat")["fields"]
    gh_fields = len(gh_ids)
    gh_rules = sum(1 for r in split["rules"] if r["id"].startswith(("gh_", "cb_")))
    L += ["Where the new split-ac-hp content comes from:", "",
          f"- `gas_heat` (gas heat and combustion, {gh_fields} fields, {gh_rules} rules): copied from phase 2 `furnace-gas` 1.1.0 with the same ids, labels, "
          "targets, bands, statuses and sources. Only the asset links were renamed to the indoor unit's keys (`fuel` -> `indoor.fuel`, "
          "`flame_control` -> `indoor.flame_control`, `heat_type` -> `indoor.heat_type`, manifold / inlet / rise keys likewise).",
          "- Blower phase, L2 / L3 amps, drive and belt fields: from the phase 2 blower factory used by the RTU and AHU templates, same "
          "targets and sources (Gates belt deflection and alignment, B12a).",
          "- `lineset` (line set length, lift, indoor position, line sizes, insulation, thermostat model / type / calls reach the right "
          "unit): record and pass/fail fields with no numeric target, so nothing to source.",
          "- `jb_scope` \"Units worked on this visit\" (Whole system / <unit> only): blank = whole system.",
          "- Refrigeration `pe_power` and CRAC `pc_power` are the phase 2 supply-power factory applied to the second unit, with that "
          "unit's nameplate keys; CRAC `rcf_motor` is the phase 2 fan-motor factory for the remote condenser / drycooler fan.", "",
          "## 3. Overlays (`overlays/`)", "",
          "Phase 2 overlays for the three re-built bases extend `@1.1.0` and are not compatible with 2.0.0 (major differs), so phase 3 "
          "replaces them; `overlays/index.json` lists all 76 overlays and says which folder holds each. Overlays for the other nine bases "
          "are phase 2's, unchanged. Entry text, models, values, statuses and sources are unchanged in every re-targeted or derived file; "
          "only asset keys, the unit, scope keys and the file an entry lives in changed. `tools/build_overlays_p3.py` checks that every "
          "phase 2 entry of the re-built bases is carried (none lost, no unexpected duplicates).", ""]
    L += overlay_part()
    L += ["", "Details:", "",
          "- Split brand files read `outdoor.make` / `outdoor.model` / `outdoor.controller`. Entries about the indoor unit moved to "
          "`<brand>-indoor` files that read `indoor.*`: " + "; ".join(moved_entries()) + ".",
          "- `carrier-o2-010` (Infinity UI airflow selections) is scoped by `thermostat_model`, because its model list is the "
          "thermostat's (SYSTXCCITC01*).",
          "- Furnace files: phase 2 `furnace-gas--<brand>` entries placed on the split's indoor unit, with `applies_when` indoor type "
          "gas furnace or not entered, and their check section drawn right after `gas_heat` as `<brand>_furnace_mfg_checks`. "
          "`furnace-gas--carrier` and `furnace-gas--bryant` have no entries (phase 2 stubs), so no split furnace file is made for them. "
          "`furnace-gas` itself and its overlays are unchanged for furnace-only jobs.",
          "- Copeland (refrigeration) reads the condensing unit's compressor make first, then its unit make; models likewise. The 22 Dixell "
          "XR06CX / XR70CX entries are scoped by the system `controller` key (section 5, item 1).",
          "- Heatcraft is split into the condensing unit file and `heatcraft-evaporator` (unit cooler entries; its check section repeats "
          "per evaporator). Beacon II / intelliGen controller entries and hc-006 are in both files, identical, and are listed once after "
          "merging (case fault-2).",
          "- Danfoss (refrigeration) and the four CRAC brands are re-targeted onto one unit with no entry moved.", "",
          "## 4. Engine and tests", "",
          f"- `tools/component_impl.py`: phase 3 reference engine on top of the phase 2 engine (imported, unchanged). "
          f"`tests/golden-cases-phase3.json`: {len(cases)} cases, each with its reason; the expected values were checked by hand.",
          "- The same run executes all 44 phase 2 golden cases with the phase 3 engine and files (assets of the re-built bases migrated "
          "first): 44 pass with their phase 2 expectations unchanged.",
          "- `tools/p1_cases_on_p3.py` runs phase 1's golden cases on the phase 3 bases: 0 failures (2 CoolProp cross-checks skip, as in "
          "phase 1 and 2, because CoolProp is not installed here).",
          "- `tools/validate_all_p3.py`: every phase 1, 2 and 3 template and overlay validates against 1.2.0.",
          "- Printables: `tools/build_pdfs_p3.py` (wraps phase 2's builder without editing it): split-ac-hp, refrigeration-walkin-reachin "
          "and crac-crah PDFs with one nameplate block per unit, a system tag header and the unit named on each section; the master "
          "rebuilt with all twelve (104 pages, was 98).", "",
          "## 5. Changes that alter a result", "",
          "1. **Dixell fault codes were hidden in phase 2.** The 22 Dixell XR06CX / XR70CX entries in the Copeland refrigeration overlay "
          "list controller models, but phase 2 compared them with the compressor or unit model, so with a compressor model entered a "
          "Dixell P1 (room probe failure) came back \"out\" and was hidden. Phase 3 compares them with the `controller` key (cases "
          "scope-4, fault-1; phase 2's engine gives \"out\" for the same input).",
          "2. **Indoor-unit notes were compared with the outdoor model.** Carrier FE4 fan coil, Lennox CBK45/CBK43, Goodman AVPTC and "
          "Trane 5TEM4 entries were scoped against the single (outdoor) model in phase 2 and hid once a condenser model was entered. "
          "They now read `indoor.model` (cases scope-1 to scope-3, sel-3).",
          "3. **Electric heat expected amps used the outdoor unit's phase.** `eh_a_expected` read `asset:phase` (the outdoor unit's) in "
          "phase 2; the heater is in the air handler, so it now reads `indoor.phase` (case ev-4: 15 kW at 480 V 3-phase = 18.04 A). "
          "The label said \"single phase\" though the calculation already used the phase; it now reads \"kW x 1000 / V; three-phase: / "
          "(V x 1.732)\". The same old label remains in phase 2 `rtu-heat-pump` (one unit, calculation correct); not shipped here.",
          "4. **Copeland ZP K5 winding note never showed on another make's unit** (review H5). `ki_zp_windings` lists compressor "
          "models, but phase 2 also required the unit make to be Copeland. It is now compared with the compressor model only: "
          "`outdoor.compressor_model` (split), `condensing_unit.compressor_model` (walk-in), `compressor_model` (CRAC) (cases ki-1, ki-2). "
          "The RTU bases still carry the old form (not re-built here).",
          "5. **CRAC compressor phase.** Compressor fields that show only on 1-phase or 3-phase now follow the phase of the unit that holds "
          "the compressor: the remote condensing unit when the condenser type says so, otherwise the room unit as before (cases vis-8 "
          "to vis-10).",
          "6. **Electric heat section on a gas furnace.** Phase 2 showed `elec_heat` on every split; it now shows for an air handler or "
          "fan coil, or when the indoor type is not entered (case vis-2, vis-3). Gas heat shows for a gas furnace or when not entered.",
          "7. **Evaporator coil, airflow and drain checks per evaporator.** `bx_evap_coil`, `bx_airflow_ok`, `bx_drain_ok` and "
          "`bx_drain_heater_ok` moved from the box section to each evaporator, so the iced-coil rule now fires for the evaporator "
          "that is iced (case rule-2).",
          ""]
    open(os.path.join(ROOT, "CHANGELOG.md"), "w").write("\n".join(L) + "\n")
    print("CHANGELOG.md written,", len(L), "lines")


if __name__ == "__main__":
    main()
