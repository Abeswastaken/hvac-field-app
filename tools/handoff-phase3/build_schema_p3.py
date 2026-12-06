"""Build schema/template.schema.json 1.2.0 from the phase 2 schema (1.1.0).

Every change is additive, so any file valid under 1.0.0 or 1.1.0 stays valid under 1.2.0:
- components[]: the physical units of one system asset (indoor + outdoor, condensing unit +
  evaporators, CRAC + remote condenser). Each has a role id, label, optional 'primary' and an
  optional 'repeat' when there can be several (evaporators).
- asset keys may be namespaced by component role: 'outdoor.model', 'evaporator.nameplate_volts_min'
  ($defs/asset_key). asset_field.component says which unit's data tag the key is printed on.
- section.component: the unit a section checks (no component = system-level: refrigerant circuit,
  line set, thermostat, airflow).
- asset_key_migrations[]: how an asset saved under an older major version maps onto the new keys.
- manufacturer.component, manufacturer.applies_when, manufacturer.match_asset.controller
- scope_keys on fault codes, data tables, manufacturer notes, known issues: asset keys an item's
  'models' list is compared with, when that differs from the overlay's model keys (e.g. a
  controller or thermostat model).
- known_issue.applies_to.component, manufacturer_note.component
- passfail fields: fail_note (default true) and fail_note_hint (Jake's request R6).
Run: python3 tools/build_schema_p3.py <phase2_schema> <out_schema>
"""
import copy
import json
import sys

src, out = sys.argv[1], sys.argv[2]
s = json.load(open(src))
n = copy.deepcopy(s)
P = n["properties"]
D = n["$defs"]

n["title"] = "Field app checklist / document template (schema 1.2)"
n["description"] = s["description"] + (" Schema 1.2 adds components: one asset can hold several physical units (a split system's indoor and "
                                       "outdoor units, a walk-in's condensing unit and evaporators), each with its own data tag, asset keys and sections. "
                                       "All 1.2 additions are optional, so every 1.0 and 1.1 file is still valid.")

ROLE = {"type": "string", "pattern": "^[a-z][a-z0-9_]*$"}
D["asset_key"] = {"type": "string", "pattern": "^[a-z0-9][a-z0-9_\\-]*(\\.[a-z0-9][a-z0-9_\\-]*)?$",
                  "description": ("Asset key. Plain ('refrigerant', 'nominal_tons') for system-level data, or '<component role>.<key>' "
                                  "('outdoor.model', 'indoor.phase', 'evaporator.nameplate_volts_min') for data printed on one unit's tag (1.2).")}
D["component"] = {
    "type": "object", "additionalProperties": False, "required": ["role", "label"],
    "description": ("One physical unit of the asset (1.2). Identity keys '<role>.tag', '<role>.make', '<role>.model', '<role>.serial' and, "
                    "when the unit can be of several kinds, '<role>.type' are listed in asset_fields with component = role. "
                    "A data-tag photo is attached to one component; OCR offers only that component's keys (APP-SPEC-phase3 C4)."),
    "properties": {
        "role": {**ROLE, "description": "Role id, used as the asset key prefix and in section.component."},
        "label": {"type": "string", "description": "Shown on the asset screen, section headers and reports, e.g. 'Outdoor unit'."},
        "description": {"type": "string"},
        "primary": {"type": "boolean", "default": False,
                    "description": ("At most one per template. Its make / model / serial are mirrored into the asset's core make / model / serial "
                                    "so site lists, search and older code keep working.")},
        "optional": {"type": "boolean", "default": False,
                     "description": "The unit may not exist on every system (e.g. a CRAC with no remote condenser). Blank identity is normal."},
        "repeat": {"type": "object", "additionalProperties": False, "required": ["group"],
                   "description": ("Several units of this role (e.g. evaporators). Their asset keys are stored as arrays (per_instance_of = group); "
                                   "sections of this component must repeat with the same group so instance n of a section is unit n."),
                   "properties": {"label": {"type": "string"}, "group": {"$ref": "#/$defs/id"},
                                  "min": {"type": "integer", "minimum": 0}, "max": {"type": "integer", "minimum": 1},
                                  "count_from_asset": {"$ref": "#/$defs/asset_key"}}},
    },
}
P["components"] = {"type": "array", "items": {"$ref": "#/$defs/component"},
                   "description": "Physical units of one asset (1.2). Missing = the asset is one unit (every 1.0 / 1.1 template)."}
P["asset_key_migrations"] = {
    "type": "array",
    "description": ("How an asset saved under an older major version of this template maps onto this version's keys (1.2). The app applies the "
                    "matching entry once, as a new asset revision with reason 'migrated to <id> <version>'; earlier revisions and earlier checks are untouched."),
    "items": {"type": "object", "additionalProperties": False, "required": ["from_major", "map"],
              "properties": {
                  "from_major": {"type": "integer", "minimum": 0},
                  "note": {"type": "string"},
                  "map": {"type": "array", "items": {
                      "type": "object", "additionalProperties": False, "required": ["from", "to"],
                      "properties": {"from": {"$ref": "#/$defs/asset_key"}, "to": {"$ref": "#/$defs/asset_key"},
                                     "values": {"type": "object", "additionalProperties": {"type": ["string", "number", "boolean"]},
                                                "description": "Value translation for choice keys (old value -> new value). Values not listed are copied."},
                                     "inferred": {"type": "boolean", "default": False,
                                                  "description": "True when the mapping is a best guess (e.g. which unit an old 'model' belonged to). The app shows it for the tech to confirm."}}}},
              }},
}

# asset fields: dotted keys + component
af = D["asset_field"]["properties"]
af["key"] = {"$ref": "#/$defs/asset_key"}
af["component"] = {**ROLE, "description": "Role of the component whose data tag carries this key (1.2). Missing = system-level."}
af["per_instance_of"]["description"] = (af["per_instance_of"].get("description", "") +
                                        " For a key of a repeating component this is the component's repeat group (1.2).").strip()

# sections
D["section"]["properties"]["component"] = {**ROLE, "description": ("Role of the unit this section checks (1.2). Missing = system-level. "
                                                                   "For a repeating component the section must carry repeat with the component's group.")}

# fields: fail note on passfail
fp = D["field"]["properties"]
fp["fail_note"] = {"type": "boolean", "default": True,
                   "description": ("passfail only (1.2): when the value is 'fail', show a text box for what failed. Stored as '<field_id>__note' "
                                   "(or '<field_id>[n]__note'). Blank = handled as before. Reports print 'label: FAIL (note)'. False turns the box off.")}
fp["fail_note_hint"] = {"type": "string", "description": "passfail only (1.2): placeholder text for the fail note, e.g. 'which leg, what reading'."}

# manufacturer block
mf = P["manufacturer"]["properties"]
mf["component"] = {**ROLE, "description": ("Overlay only (1.2): the base component this overlay is about. Its sections are drawn under that unit; "
                                           "with match_asset left out, make / model / controller are read from '<role>.make' / '<role>.model' / '<role>.controller'.")}
mf["applies_when"] = {"$ref": "#/$defs/condition",
                      "description": ("Overlay only (1.2): a condition over asset keys only. When it is false the overlay is neither applied nor offered "
                                      "(e.g. a furnace add-on only when the indoor unit type is a gas furnace). A tech can still add it by hand.")}
mf["match_asset"]["properties"]["make"]["items"] = {"$ref": "#/$defs/asset_key"}
mf["match_asset"]["properties"]["model"]["items"] = {"$ref": "#/$defs/asset_key"}
mf["match_asset"]["properties"]["controller"] = {"type": "array", "minItems": 1, "items": {"$ref": "#/$defs/asset_key"},
                                                 "description": "Asset keys holding the controller name for 'offer' matching (1.2). Default ['controller']."}
mf["match_asset"]["description"] = (mf["match_asset"]["description"] +
                                    " 1.2: keys may be component keys ('outdoor.make'). When a key holds an array (a repeating component, or a "
                                    "per-instance key such as compressor_model), the overlay matches when any instance matches.")

# item scope keys
SCOPE = {"type": "array", "minItems": 1, "items": {"$ref": "#/$defs/asset_key"},
         "description": ("Asset keys this item's 'models' list is compared with, first filled wins (1.2). Missing = the overlay's model keys. "
                         "Used when an item is scoped by a controller or thermostat model rather than the unit model.")}
for k in ("fault_code", "data_table", "manufacturer_note", "known_issue"):
    D[k]["properties"]["scope_keys"] = copy.deepcopy(SCOPE)
D["manufacturer_note"]["properties"]["component"] = {**ROLE, "description": "Unit the note is about (1.2); its make / model are read from that component."}
D["known_issue"]["properties"]["applies_to"]["properties"]["component"] = {
    **ROLE, "description": "Unit the issue is about (1.2): make and models are compared with '<role>.make' / '<role>.model'. Missing = the asset's core make / model."}

# schema_version wording (the pattern 1.x.y already accepts 1.2.z)
P["schema_version"]["description"] = ("Version of this schema the file conforms to (1.0.x, 1.1.x or 1.2.x). The app accepts any 1.x it knows "
                                      "and ignores unknown x_ properties.")

json.dump(n, open(out, "w"), indent=1)
print("schema 1.2.0 written:", out)
