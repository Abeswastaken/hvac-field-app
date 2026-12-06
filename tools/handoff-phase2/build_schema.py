"""Build schema/template.schema.json 1.1.0 from the phase 1 schema (1.0.0).

Every change is additive, so any file valid under 1.0.0 stays valid under 1.1.0:
- template_kind (base | overlay, default base). Overlays must carry extends + manufacturer
  and may leave modes / sections / fields empty (they inherit the base's).
- manufacturer.aliases, manufacturer.controllers, manufacturer.scope_note, manufacturer.match_asset
- fault_codes[], data_tables[], target_overrides[], coverage{}
- section.after (overlay sections: place after this base section id)
- known_issue.applies_to.controllers / scope_note, known_issue.checks
- manufacturer_note.id / kind / title / value / controller / applies_to_text / checks / page
- condition ops glob / not_glob (asset model or controller against glob patterns)
- pattern table cell values normal_or_high / normal_or_low
- compute fn table_lookup_2d (data_tables grid lookup)
Run: python3 tools/build_schema.py <phase1_schema> <out_schema>
"""
import copy
import json
import sys

src, out = sys.argv[1], sys.argv[2]
s = json.load(open(src))
n = copy.deepcopy(s)
P = n["properties"]
D = n["$defs"]

n["title"] = "Field app checklist / document template (schema 1.1)"
n["description"] = s["description"] + (" Schema 1.1 adds manufacturer overlays (template_kind 'overlay'): a small template that extends a base by id and adds "
                                       "fault codes, data tables, known issues, notes, target overrides and extra check sections for one make. "
                                       "All 1.1 additions are optional, so every 1.0 file is still valid.")

# --- overlays may have empty modes/sections/fields; base templates keep minItems 1
for k in ("modes", "sections", "fields"):
    P[k].pop("minItems", None)
P["template_kind"] = {"enum": ["base", "overlay"], "default": "base",
                      "description": "base = a full checklist. overlay = manufacturer add-on that extends a base (see APP-SPEC-phase2 'Overlays'). Missing = base."}
P["extends"]["description"] = ("'base-id@version'. For an overlay: the base template id and the lowest base version it was checked against; "
                               "it applies to any base with that id, the same major version and an equal or higher version. "
                               "Overlay entries with the same id as a base entry replace it; everything else is added.")
mf = P["manufacturer"]["properties"]
mf["aliases"] = {"type": "array", "items": {"type": "string"},
                 "description": "Other names the asset 'make' may carry for the same manufacturer (e.g. Liebert for Vertiv). Matching ignores case, spaces and punctuation."}
mf["controllers"] = {"type": "array", "items": {"type": "string"},
                     "description": "Controller / board names this overlay has codes for. The overlay is also offered when the asset 'controller' value matches one of them."}
mf["scope_note"] = {"type": "string", "description": "Which model families the overlay's sources cover."}
mf["models"]["description"] = ("Model numbers or glob patterns the overlay applies to ('*' = any model of the make). Individual items narrow this with their own models. "
                               "Model lists match as prefixes (an implicit '*' at the end), with the glob normalisation described under condition.")
mf["match_asset"] = {"type": "object", "additionalProperties": False,
                     "description": ("Which asset keys hold this overlay's make and model, in order; the first filled key is used. "
                                     "Default make ['make'], model ['model']. Example: a drive overlay reads drive_make / drive_model "
                                     "before the host unit's make / model, so an ABB drive on a Trane air handler still matches ABB (1.1)."),
                     "properties": {"make": {"type": "array", "minItems": 1, "items": {"$ref": "#/$defs/id"}},
                                    "model": {"type": "array", "minItems": 1, "items": {"$ref": "#/$defs/id"}}}}

P["fault_codes"] = {"type": "array", "items": {"$ref": "#/$defs/fault_code"},
                    "description": "Controller / board fault, alarm and flash codes. Meanings come only from manufacturer documents."}
P["data_tables"] = {"type": "array", "items": {"$ref": "#/$defs/data_table"},
                    "description": "Sensor resistance tables, factory setpoint / parameter tables, switch settings, lookup grids."}
P["target_overrides"] = {"type": "array", "items": {"$ref": "#/$defs/target_override"},
                         "description": "Overlay only: targets placed in front of a base field's own target list when the overlay applies (first matching 'when' wins)."}
P["coverage"] = {"$ref": "#/$defs/coverage"}

n.setdefault("allOf", [])
n["allOf"].append({
    "if": {"properties": {"template_kind": {"const": "overlay"}}, "required": ["template_kind"]},
    "then": {"required": ["extends", "manufacturer"],
             "properties": {"extends": {"type": "string", "pattern": "^[a-z0-9][a-z0-9_\\-]*@[0-9]+\\.[0-9]+\\.[0-9]+$"},
                            "manufacturer": {"type": "object", "required": ["make"]}}},
    "else": {"properties": {"modes": {"minItems": 1}, "sections": {"minItems": 1}, "fields": {"minItems": 1}},
             "not": {"required": ["target_overrides"]}}})

# --- section.after
D["section"]["properties"]["after"] = {"$ref": "#/$defs/id",
                                       "description": "Overlay sections only: show this section right after the base section with this id (else before the last base section)."}

# --- condition ops
leaf = D["condition"]["oneOf"][0]
leaf["properties"]["op"]["enum"] += ["glob", "not_glob"]
leaf["properties"]["field"]["description"] += (" glob / not_glob: value is a pattern or list of patterns ('*' any run of characters, '?' one character), "
                                               "matched case-insensitively against the field's text, e.g. asset:model. Before matching, spaces, hyphens, slashes and dots are removed "
                                               "from both the pattern and the text, so 'ACH580-01*' matches 'ACH58001...' and 'ACH580-01-...' alike.")

# --- compute fn
D["compute"]["properties"]["fn"]["enum"].append("table_lookup_2d")
D["compute"]["description"] += (" table_lookup_2d(table_id, row_value, col_value): reads a data_tables grid; each input is rounded to the nearest grid step "
                                "(halves round up) and the cell returned; outside the grid or a blank cell = empty. 'table:<id>' names the table.")

# --- known_issue additions
ka = D["known_issue"]["properties"]["applies_to"]["properties"]
ka["controllers"] = {"type": "array", "items": {"type": "string"}}
ka["scope_note"] = {"type": "string", "description": "Plain statement of which models the issue is known on and that it is not known on others."}
D["known_issue"]["properties"]["checks"] = {"type": "array", "items": {"type": "string"}}
D["known_issue"]["properties"]["page"] = {"type": "string"}

# --- manufacturer_note additions
mn = D["manufacturer_note"]["properties"]
mn["id"] = {"$ref": "#/$defs/id"}
mn["kind"] = {"enum": ["setpoint", "spec", "maintenance", "parameter", "special_check", "note"]}
mn["title"] = {"type": "string"}
mn["value"] = {"type": "string", "description": "The value as printed in the source, with units."}
mn["controller"] = {"type": "string"}
mn["applies_to_text"] = {"type": "string", "description": "Model scope as the source states it, when it is not a clean glob list."}
mn["checks"] = {"type": "array", "items": {"type": "string"}}
mn["page"] = {"type": "string"}

status_ref = {"$ref": "#/$defs/status"}
D["fault_code"] = {
    "type": "object", "additionalProperties": False,
    "required": ["id", "code", "title", "status", "refs"],
    "description": "One code. Lookup: the tech types or picks the code; the app shows meaning, checks, model scope, status and source.",
    "properties": {
        "id": {"$ref": "#/$defs/id"},
        "code": {"type": "string", "description": "As shown on the display or LED (e.g. 'E227', '3 flashes', 'A2B1 / 2310')."},
        "match": {"type": "array", "items": {"type": "string"}, "description": "Normalised search keys (upper case, no spaces) the lookup also accepts."},
        "title": {"type": "string"},
        "meaning": {"type": "string"},
        "checks": {"type": "array", "items": {"type": "string"}},
        "controller": {"type": "string"},
        "models": {"type": "array", "items": {"type": "string"}},
        "applies_to_text": {"type": "string"},
        "table": {"$ref": "#/$defs/plain_table"},
        "page": {"type": "string"},
        "refs": {"type": "array", "minItems": 1, "items": {"type": "string"}},
        "status": status_ref,
        "notes": {"type": "string"}}}
D["plain_table"] = {
    "type": "object", "additionalProperties": False, "required": ["columns", "rows"],
    "properties": {"columns": {"type": "array", "items": {"type": "string"}},
                   "rows": {"type": "array", "items": {"type": "array", "items": {"type": ["string", "number", "null"]}}}}}
D["data_table"] = {
    "type": "object", "additionalProperties": False,
    "required": ["id", "title", "kind", "status", "refs"],
    "properties": {
        "id": {"$ref": "#/$defs/id"},
        "title": {"type": "string"},
        "kind": {"enum": ["sensor_resistance", "setpoints", "parameters", "fault_list", "specs", "lookup_grid", "other"]},
        "controller": {"type": "string"},
        "models": {"type": "array", "items": {"type": "string"}},
        "applies_to_text": {"type": "string"},
        "columns": {"type": "array", "items": {"type": "string"}},
        "rows": {"type": "array", "items": {"type": "array", "items": {"type": ["string", "number", "null"]}}},
        "grid": {"type": "object", "additionalProperties": False,
                 "required": ["row_label", "col_label", "row_values", "col_values", "cells"],
                 "description": "Numeric 2-D lookup (e.g. target split by return DB x return WB). cells[i][j] belongs to row_values[i], col_values[j]; null = no value.",
                 "properties": {"row_label": {"type": "string"}, "row_unit": {"type": "string"},
                                "col_label": {"type": "string"}, "col_unit": {"type": "string"},
                                "cell_unit": {"type": "string"},
                                "row_values": {"type": "array", "items": {"type": "number"}},
                                "col_values": {"type": "array", "items": {"type": "number"}},
                                "cells": {"type": "array", "items": {"type": "array", "items": {"type": ["number", "null"]}}},
                                "blank_means": {"type": "string"}}},
        "page": {"type": "string"},
        "refs": {"type": "array", "minItems": 1, "items": {"type": "string"}},
        "status": status_ref,
        "notes": {"type": "string"}},
    "anyOf": [{"required": ["columns", "rows"]}, {"required": ["grid"]}]}
D["target_override"] = {
    "type": "object", "additionalProperties": False, "required": ["field", "targets"],
    "properties": {"field": {"$ref": "#/$defs/id", "description": "Base field id."},
                   "targets": {"type": "array", "minItems": 1, "items": {"$ref": "#/$defs/target"},
                               "description": "Each should carry a 'when' (normally a glob on asset:model) so it applies only to the models its source covers."}}}
D["coverage"] = {
    "type": "object", "additionalProperties": False,
    "description": "Honest summary of what this overlay's sources covered.",
    "properties": {
        "items_by_status": {"type": "object", "additionalProperties": {"type": "integer"}},
        "documents_read": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                                                       "properties": {"title": {"type": "string"}, "doc_number": {"type": "string"},
                                                                      "revision": {"type": "string"}, "date": {"type": "string"},
                                                                      "publisher": {"type": "string"}, "url": {"type": "string"},
                                                                      "hosted_by": {"type": "string"}}}},
        "sourced": {"type": "array", "items": {"type": "string"}},
        "unverified": {"type": "array", "items": {"type": "string"}},
        "missing": {"type": "array", "items": {"type": "string"}},
        "blocked": {"type": "array", "items": {"type": "string"}}}}

# pattern table cells: two "either" values, so a row can say what a manufacturer says ("normal to high")
cell = D["pattern_table"]["properties"]["rows"]["items"]["properties"]["cells"]["additionalProperties"]
cell["enum"] = ["high", "normal", "low", "any", "normal_or_high", "normal_or_low"]
cell["description"] = "Expected trend. 'any' = not scored. 'normal_or_high' matches a trend of normal or high; 'normal_or_low' matches normal or low (1.1)."

P["schema_version"]["description"] = "Version of this schema the file conforms to (1.0.x or 1.1.x). The app accepts any 1.x it knows and ignores unknown x_ properties."
json.dump(n, open(out, "w"), indent=1, ensure_ascii=False)
print("wrote", out)
