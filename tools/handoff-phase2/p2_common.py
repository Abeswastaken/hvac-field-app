"""Shared loading and normalisation of the phase 2 research files.

Every overlay entry and every new reference is generated from tools/research/*.json.
Nothing here adds a value: it only reshapes, namespaces ids, caps statuses where the
evidence is thinner than the label, and applies the logged errata from the spot check.
"""
import copy
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
P2 = os.path.dirname(HERE)
P1 = os.path.join(os.path.dirname(P2), "field-app-handoff")
RESEARCH = os.path.join(HERE, "research")

FILE_TAG = {
    "F-boilers.json": "BOIL", "F-carrier.json": "CARR", "F-chillers.json": "CHIL", "F-crac.json": "CRAC",
    "F-daikin-goodman.json": "DKGD", "F-lennox.json": "LENN", "F-refrigeration.json": "REFR", "F-rheem.json": "RHEE",
    "F-trane.json": "TRAN", "F-vfd.json": "VFD", "F-york.json": "YORK", "O1-open-items.json": "O1", "O2-open-items.json": "O2",
}

# research brand name -> overlay make
MAKE_OF_BRAND = {"YORK / Johnson Controls": "York", "Daikin Applied": "Daikin"}

STATUS_ORDER = ["verified", "secondary", "training_sheet", "practice", "unverified", "conflicting"]
RANK = {s: i for i, s in enumerate(STATUS_ORDER)}

# ---------------------------------------------------------------------------
# Errata found by the independent spot check (tools/research/spotcheck-results.json)
# and by the audit. Each entry: (file, item id) -> {field: new value}, plus a log line.
# ---------------------------------------------------------------------------
ERRATA = {
    ("F-chillers.json", "TRN-004"): {
        "set": {"value": "Trip after 15 s. Acceptable (PC-Po)/(PC-PE) ratio: above 0.50 or 0.60 for the first 2.5 min, then above 0.40 or 0.50; the higher ratio applies if system differential pressure is below 23 psid."},
        "note": "Spot check: the source gives one ratio or the other depending on system DP (higher ratios below 23 psid); the research text had turned this into a range and dropped the 23 psid condition. Value rewritten from the source text quoted by the spot check.",
    },
    ("F-trane.json", "TRN-002"): {
        "strip": ["not applicable to 12.5-25 ton", "Not applicable to 12.5-25 ton", "not applicable to 12.5 - 25 ton"],
        "append_meaning": " The source also lists the case where the switch opened while the unit was heating.",
        "note": "Spot check: the cited support article does not state that this code is not applicable to 12.5-25 ton units; that clause was removed. Values 0.15 +/- 0.07 in. w.c. trip and ~0 in. w.c. open, Precedent-only switch, confirmed.",
    },
    ("F-crac.json", "VRT-011"): {
        "append_notes": " Source: the Loss of Water Flow alarm is available only with 3-way valves and needs the optional flow switch.",
        "note": "Spot check: added the source's condition (3-way valves, optional flow switch).",
    },
    ("F-york.json", "YK-001"): {
        "append_notes": " Source: LIMIT 2 is only on the Millennium / Series 40 RTUs.",
        "note": "Spot check: added the source's scope note for LIMIT 2.",
    },
    ("F-vfd.json", "ABB-028"): {
        "append_notes": " Spot check: the frame ranges printed in the source look internally inconsistent (R4...R9 at 40 C, R0...R9 at 50 C); confirm in the drive's hardware manual.",
        "cap": "secondary",
        "note": "Spot check: source's own frame ranges look inconsistent; status capped at secondary.",
    },
}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def norm_make(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


GLOB_OK = re.compile(r"^[A-Za-z0-9*?][A-Za-z0-9*?\-/_.]*$")


def norm_models(models):
    """Split research 'models' strings into clean globs and free text.

    Returns (globs, text_parts, inferred_flag). '(-)' (Rheem's brand-letter placeholder) becomes '?'.
    Strings with spaces, '..' ranges or parentheses are kept as text, never turned into globs.
    """
    globs, text, inferred = [], [], False
    for m in models or []:
        m = (m or "").strip()
        if not m:
            continue
        if "inferred" in m.lower():
            inferred = True
            text.append(m)
            m = re.sub(r"\s*\(.*?inferred.*?\)\s*", "", m, flags=re.I).strip()
            if not m:
                continue
        mm = m.replace("(-)", "?")
        if GLOB_OK.match(mm) and ".." not in mm:
            globs.append(mm.upper() if not any(c.islower() for c in mm[1:]) or True else mm)
        else:
            text.append(m)
    # de-duplicate, keep order
    seen, g2 = set(), []
    for g in globs:
        if g not in seen:
            seen.add(g)
            g2.append(g)
    return g2, text, inferred


def load_research():
    """Return list of (file, brand_dict, file_dict). Items get _file, _brand, _make, _src_index."""
    out = []
    files = sorted(glob.glob(os.path.join(RESEARCH, "F-*.json"))) + [os.path.join(RESEARCH, "O1-open-items.json"), os.path.join(RESEARCH, "O2-open-items.json")]
    for fp in files:
        fn = os.path.basename(fp)
        d = json.load(open(fp))
        srcs = {}
        for b in d["brands"]:
            for s in b.get("sources_read", []):
                srcs.setdefault(s["key"], s)
        for b in d["brands"]:
            out.append((fn, b, d, srcs))
    return out


def ref_id(fn, item_id):
    return f"P2-{FILE_TAG[fn]}-{item_id}"


def resolve_sources(item, srcs):
    keys = [k.strip() for k in re.split(r"[;,]", item.get("source") or "") if k.strip()]
    found, missing = [], []
    for k in keys:
        # research sometimes wrote 'KEY KEY p. 12' style; take first token that is a key
        if k in srcs:
            found.append(srcs[k])
            continue
        tok = k.split()[0] if k.split() else k
        if tok in srcs:
            found.append(srcs[tok])
        else:
            missing.append(k)
    return found, missing


def prepare_items():
    """Normalised item list with final status, audit notes and errata applied."""
    items = []
    for fn, b, d, srcs in load_research():
        make = MAKE_OF_BRAND.get(b["make"], b["make"])
        for it0 in b["items"]:
            it = copy.deepcopy(it0)
            audit = []
            key = (fn, it["id"])
            if key in ERRATA:
                e = ERRATA[key]
                for k, v in e.get("set", {}).items():
                    it[k] = v
                for s in e.get("strip", []):
                    for fld in ("title", "meaning", "value", "notes", "scope_note"):
                        if isinstance(it.get(fld), str) and s in it[fld]:
                            it[fld] = it[fld].replace(s, "").replace(" ;", ";").replace("; .", ".").strip(" ;,")
                if e.get("append_meaning"):
                    it["meaning"] = (it.get("meaning") or "") + e["append_meaning"]
                if e.get("append_notes"):
                    it["notes"] = (it.get("notes") or "") + e["append_notes"]
                audit.append("Erratum: " + e["note"])
            status = it["status"]
            globs, mtext, inferred = norm_models(it.get("models"))
            if inferred and RANK[status] < RANK["secondary"]:
                status = "secondary"
                audit.append("Model scope was inferred from where the document was hosted, not printed in it: status capped at secondary.")
            if not (it.get("quote") or "").strip() and status == "verified":
                status = "secondary"
                audit.append("No verbatim quote was captured: status capped at secondary.")
            cap = ERRATA.get(key, {}).get("cap")
            if cap and RANK[status] < RANK[cap]:
                status = cap
            found, missing = resolve_sources(it, srcs)
            if not found and status in ("verified", "secondary"):
                status = "unverified"
                audit.append("No source document could be attached: status set to unverified.")
            it["_file"], it["_brand"], it["_make"] = fn, b["make"], make
            it["_status"], it["_audit"] = status, audit
            it["_globs"], it["_mtext"] = globs, mtext
            it["_sources"], it["_missing_src"] = found, missing
            it["_ref"] = ref_id(fn, it["id"])
            items.append(it)
    return items


def brand_records():
    """(make, base) -> list of research brand dicts (for coverage text)."""
    recs = {}
    for fn, b, d, srcs in load_research():
        make = MAKE_OF_BRAND.get(b["make"], b["make"])
        recs.setdefault(make, []).append((fn, b))
    return recs


def item_value_text(it):
    v = it.get("value")
    if v in (None, "") and it.get("meaning"):
        v = it["meaning"]
    if v in (None, ""):
        v = it.get("title", "")
    return str(v)


def make_reference(it):
    srcs = []
    for s in it["_sources"]:
        srcs.append({k: v for k, v in {
            "title": s.get("title"), "publisher": s.get("publisher"), "url": s.get("url"),
            "doc_number": s.get("doc_number"), "revision": s.get("revision"), "date": s.get("date"),
            "hosted_by": s.get("hosted_by"), "page": it.get("page"), "quote": it.get("quote") or ""}.items() if v not in (None, "")})
    cond = []
    if it["_globs"]:
        cond.append("Models: " + ", ".join(it["_globs"]))
    if it["_mtext"]:
        cond.append("Applies to (as printed): " + "; ".join(it["_mtext"]))
    if it.get("controller"):
        cond.append("Controller: " + it["controller"])
    if it.get("scope_note"):
        cond.append(it["scope_note"])
    notes = " ".join(x for x in [it.get("notes") or "", " ".join(it["_audit"])] if x).strip()
    if it.get("table"):
        notes = (notes + " The full table is in data_tables of the template or overlay that cites this reference.").strip()
    vn = it.get("value_num") or {}
    return {
        "id": it["_ref"],
        "topic": f"{it['_make']}: {it['title']}",
        "value": item_value_text(it),
        "unit": vn.get("unit") if isinstance(vn, dict) else None,
        "conditions": " ".join(cond),
        "status": it["_status"],
        "notes": notes,
        "sources": srcs,
        "origin": f"phase2 research {it['_file']} item {it['id']} ({it['_brand']})",
    }
