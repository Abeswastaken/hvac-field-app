"""Build the 12 base checklist templates.

Run:  python3 tools/build_templates.py
Reads references.json and schema/template.schema.json, writes checklists/<id>.json,
checklists/<id>.md and checklists/index.json, then validates every template against the
schema and checks every field, asset key and reference id it uses.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from tpl_lib import *  # noqa: E402,F401,F403
import jsonschema  # noqa: E402

REFS = {r["id"]: r for r in json.load(open(os.path.join(ROOT, "references.json")))["references"]}
SCHEMA = json.load(open(os.path.join(ROOT, "schema", "template.schema.json")))
SETTINGS = {"site_elevation_ft"}
LITERALS = {"dew", "bubble", "W", "kW"}
OUT = os.path.join(ROOT, "checklists")


def rs(i):
    return REFS[i]["status"]


def add_show_if(b, sids, c):
    for s in b.t["sections"]:
        if s["id"] in sids:
            s["show_if"] = AND(s["show_if"], c) if s.get("show_if") else c


# =====================================================================
# Known issues used by several templates
# =====================================================================
A2L = isin("asset:refrigerant", ["R-454B", "R-32"])


def ki_compressor(b, scroll=True):
    b.issue("ki_vacuum", "Never megger or start a compressor under vacuum",
            "Copeland: never hipot / megger or start a compressor while the system is under vacuum.", "secondary", ["A7-compressor"])
    b.issue("ki_crankcase", "Crankcase heater time before start",
            "Copeland 7-15 ton ZR/ZP KC: heater energized at least 12 h before starting and during off cycles. Trane Foundation RTU: at least 8 h. Other makers: see the IOM.", "verified", ["A10"])
    if scroll:
        b.issue("ki_zp_windings", "Copeland ZP20K5-ZP31K5 three-phase windings differ by design",
                "These three-phase motors can read up to 30% different leg to leg, so a resistance or some current imbalance is not by itself a fault.", "verified", ["A8", "A4"],
                make="Copeland", models=["ZP20K5*", "ZP21K5*", "ZP24K5*", "ZP25K5*", "ZP26K5*", "ZP29K5*", "ZP31K5*"])


def ki_a2l(b):
    k = {"id": "ki_a2l", "title": "A2L refrigerant (R-454B, R-32) service precautions",
         "text": "Use A2L-rated recovery machine, vacuum pump and leak detector; service ports and piping are marked red. Trane's summary of UL 60335-2-40: ducted systems with more than 3.91 lb of A2L charge need refrigerant detection sensors, and units with detection lock out parts of the unit on a leak. A field test procedure for the mitigation board was not found; use the unit IOM.",
         "status": "secondary", "refs": ["D14"], "applies_to": {"condition": A2L}}
    b.t["known_issues"].append(k)


def ki_trane_rtu(b):
    b.issue("ki_trane_imbalance", "Trane Foundation RTU: 2% voltage imbalance limit",
            "Trane RT-SVX094B: maximum allowable voltage imbalance 2%; Trane notes 2% voltage imbalance can mean up to 20% current imbalance.", "verified", ["A3", "A4"], make="Trane")


def ki_lennox_igniter(b):
    b.issue("ki_lennox_igniter", "Lennox nitride igniter resistance",
            "Lennox EL180UHE nitride igniter: 39-70 ohm cold, which contradicts the common '11-17 ohm for nitride' rule. Use the OEM value for the part.", "conflicting", ["C5"], make="Lennox")


# =====================================================================
# Template-specific sections
# =====================================================================

def sec_hydronic(b):
    cond_ht = eq("asset:heat_type", "condensing")
    f = []
    f.append(b.f("hw_static_height", "Static height, fill point to top of system", "number", "ft", decimals=0, modes=[C], asset_link="static_height_ft"))
    f.append(b.comp("hw_fill_target", "Calculated cold fill pressure", "hydronic_fill_psig", ["hw_static_height"], "psig", decimals=1, modes=[C, T],
                    target=info("B&G: static height / 2.31 ft per psi, plus about 4 psi at the top of the system (example 24 ft -> 10.4 + 4 = 14.4 psi). If the tank is not at the top, the pre-charge differs (see help).", "verified", ["C9a"]),
                    help="Fill pressure at the point the tank connects. B&G: the tank connection is the point of no pressure change."))
    f.append(b.f("hw_cold_psig", "System pressure, cold", "number", "psig", decimals=1, modes=[C, T],
                 target=info("Compare with the calculated fill pressure.", "practice")))
    f.append(b.f("hw_relief_psig", "Relief valve setting", "number", "psig", decimals=0, asset_link="relief_valve_psig",
                 target=tgt("relative", "Not above the boiler / tank maximum working pressure or local code, whichever is less (AMTROL). Typical residential ASME relief 30 psi.", "verified", ["C9b"], max_from="asset:mawp_psig")))
    f.append(b.comp("hw_max_operating", "Highest operating pressure for this relief setting", "max_operating_psig_for_relief", ["hw_relief_psig"], "psig", decimals=1,
                    target=info("Keep operating pressure about 10% (5 psi minimum) below the relief setting; e.g. 25 psi with a 30 psi valve (B&G).", "verified", ["C9b"])))
    f.append(b.f("hw_hot_psig", "System pressure, hot (at maximum water temperature)", "number", "psig", decimals=1, short_label="Hot psig",
                 target=tgt("relative", "At or below the highest operating pressure for the relief setting (B&G).", "verified", ["C9b"], max_from="hw_max_operating")))
    f.append(b.f("hw_tank_precharge", "Expansion tank pre-charge (tank isolated, water side drained)", "number", "psig", decimals=1, modes=[C, T],
                 target=info("Set to the cold static fill pressure at the tank (AMTROL / B&G). Factory pre-charge is typically 12 psig, which is not a rule.", "verified", ["C9a"])))
    f.append(b.f("hw_tank_ok", "Expansion tank not waterlogged; air separator and vents working", "passfail", modes=TC))
    f.append(b.f("hw_supply_temp", "Boiler supply (outlet) water temperature", "number", "F", decimals=0, short_label="Supply",
                 target=tgt("max", "ASME Section IV hot water heating boilers: not above 250 F at or near the outlet (and not above 160 psig).", "secondary", ["C9c"], max=250)))
    f.append(b.f("hw_return_temp", "Boiler return water temperature", "number", "F", decimals=0, short_label="Return",
                 target=[info("Condensing boilers condense only with low return water; the commonly cited ~130 F flue-gas dew point was not verified.", "unverified", ["C9d"], when=cond_ht),
                         info("Non-condensing boilers: the manufacturer's minimum return temperature applies.", "practice")]))
    f.append(b.comp("hw_dt", "Supply - return temperature difference", "difference", ["hw_supply_temp", "hw_return_temp"], "F", decimals=0, short_label="Delta T",
                    target=info("A 20 F design delta T is common but was not sourced. Lochinvar Knight modulates down on high delta T (low-flow protection); the 60 F shutdown figure needs confirming.", "unverified", ["C9e"])))
    f.append(b.f("hw_lwco_type", "Low-water cutoff / flow proving", "choice", modes=[C],
                 choices=CH(("probe", "Probe LWCO"), ("float", "Float LWCO"), ("flow", "Flow switch (coil-type boiler)"), ("none", "None found"))))
    f.append(b.f("hw_lwco_ok", "LWCO / flow switch tested: burner stops", "passfail", modes=TC,
                 target=info("IMC 1007.1: all steam and hot water boilers protected by a low-water cutoff (local adoption governs). Per B&G, ASME Section IV requires one on hot water boilers over 400,000 Btu/h; coil-type boilers may use a flow switch.", "secondary", ["C9f"])))
    f.append(b.f("hw_relief_ok", "Relief valve discharge piped to a safe point, not capped or plugged", "passfail", modes=[C]))
    f.append(b.f("hw_fill_ok", "Fill valve / pressure reducing valve and backflow preventer", "passfail", modes=[C]))
    f.append(b.f("hw_glycol_type", "Glycol", "choice", modes=[C],
                 choices=CH(("none", "None (water)"), ("pg", "Inhibited propylene glycol"), ("eg", "Ethylene glycol"), ("unknown", "Unknown"))))
    f.append(b.f("hw_glycol_pct", "Glycol concentration", "number", "%", decimals=0, modes=[C], show_if=isin("hw_glycol_type", ["pg", "eg", "unknown"]),
                 target=info("Lochinvar: use only inhibited propylene glycol made for hydronic systems; ethylene glycol is toxic and can attack gaskets. Refractometer method and target % not verified.", "unverified", ["C9g"])))
    f.append(b.f("hw_neutralizer_ok", "Condensate trap and neutralizer", "passfail", modes=[C], show_if=cond_ht))
    b.sec("hydronic", "Water side (closed hydronic)", ALL, f)
    b.rule("hw_r_hot_high", "Hot pressure above the safe operating limit for the relief valve", above("hw_hot_psig"), "practice",
           checks=["Isolate and check expansion tank pre-charge against the cold fill pressure", "Check whether the tank is waterlogged", "Check the fill valve for creeping (pressure rising over time)"],
           causes=["Expansion tank waterlogged or low pre-charge", "Fill valve / PRV set too high or creeping", "Undersized expansion tank"], refs=["C9a", "C9b"])
    b.rule("hw_r_supply_250", "Supply water above 250 F", gt("hw_supply_temp", 250), "secondary",
           checks=["Check operating control and high limit settings", "Check flow through the boiler"], causes=["Control / limit failure", "Low flow"], refs=["C9c"])


def sec_steam(b):
    f = []
    f.append(b.f("st_operating_psig", "Operating steam pressure (gauge)", "number", "psig", decimals=1, short_label="Steam psig",
                 target=tgt("max", "ASME Section IV low-pressure steam heating boilers: not above 15 psig. Residential steam generally runs 2 psi or less (practitioner consensus, not a manufacturer spec).", "secondary", ["C9c", "C10a"], max=15,
                            bands=[band("ok", "2 psi or less (common residential practice)", mx=2), band("watch", "Above 2 psi: check the pressuretrol setting", 2, 15),
                                   band("critical", "Above 15 psig: outside ASME Section IV low-pressure steam", 15)])))
    f.append(b.f("st_ptrol_main", "Pressuretrol main scale setting", "number", "psig", decimals=1, modes=[C, T],
                 help="Check whether this control's main scale is cut-in or cut-out (additive vs subtractive differential) on its label.",
                 target=info("Practitioner suggestion: about 2 psi cut-out with 1-1.5 psi differential (subtractive), or 0.5 psi cut-in with 1 psi differential (additive). Forum consensus, not a manufacturer spec.", "secondary", ["C10a"])))
    f.append(b.f("st_ptrol_diff", "Pressuretrol differential", "number", "psi", decimals=1, modes=[C, T]))
    f.append(b.f("st_ptrol_pigtail_ok", "Pressuretrol pigtail / siphon clear", "passfail", modes=[C]))
    f.append(b.f("st_limit_ok", "Manual-reset high limit present and tested", "passfail", modes=[C]))
    f.append(b.f("st_glass_level", "Water level in gauge glass", "choice", short_label="Glass",
                 choices=CH(("normal", "Normal"), ("low", "Low"), ("high", "High / flooded"), ("surging", "Surging / bouncing"), ("not_visible", "Not visible / dirty glass"))))
    f.append(b.f("st_lwco_type", "Primary LWCO type", "choice", modes=[C], choices=CH(("float", "Float (e.g. McDonnell & Miller 67)"), ("probe", "Probe"))))
    f.append(b.f("st_lwco_blowdown_ok", "LWCO blown down with burner firing: burner stopped", "passfail", modes=TC,
                 target=info("McDonnell & Miller Series 67 float LWCO: blow down at least weekly while firing, at normal water level, fully opening the valve and watching the glass; disassemble and inspect annually; replace every 10 years. Probe LWCOs: follow that model's IOM.", "verified", ["C10b"])))
    f.append(b.f("st_lwco_last_service", "LWCO last disassembled / inspected", "date", modes=[C]))
    f.append(b.f("st_lwco2_ok", "Secondary (redundant) LWCO present and tested", "passfail", modes=[C],
                 target=info("McDonnell & Miller recommend a secondary LWCO on all steam boilers (threshold cited: over 400,000 Btu/h input or over 15 psi). ASME CSD-1 requires at least one LWCO on steam boilers.", "verified", ["C10b", "C9f"])))
    f.append(b.f("st_blowdown_line_ok", "LWCO blowdown line open, not plugged or valved, piped near the floor drain", "passfail", modes=[C],
                 target=info("Weil-McLain: do not plug, valve or obstruct the LWCO blowdown line.", "verified", ["C10b"])))
    f.append(b.f("st_feeder_ok", "Automatic water feeder operates (if fitted)", "passfail", modes=TC,
                 target=info("Weil-McLain: water feeders are not recommended as the primary low-water control.", "verified", ["C10b"])))
    f.append(b.f("st_makeup", "How often water is added (feeder counter / owner report)", "text", modes=TC))
    f.append(b.f("st_header_in", "Header height above boiler water line", "number", "in", decimals=0, modes=[C],
                 target=tgt("manufacturer", "Weil-McLain EG Series 7: at least 24 in. above the boiler water line, steam supply on the control end. Other boilers: see their manual.", "verified", ["C10c"], min=24, severity_when_out="watch")))
    f.append(b.f("st_hartford_ok", "Hartford loop / equalizer piping present", "passfail", modes=[C],
                 target=info("Hartford loop purpose and dimensions were not verified in this pass.", "unverified", ["C10c"])))
    f.append(b.f("st_vents_ok", "Main and radiator air vents working", "passfail", modes=TC,
                 target=info("Main vent / trap check method not verified.", "unverified", ["C10c"])))
    f.append(b.f("st_traps_ok", "Steam traps (two-pipe) working", "passfail", modes=TC,
                 target=info("Trap test method not verified.", "unverified", ["C10c"])))
    f.append(b.f("st_water_condition", "Boiler water condition", "choice", modes=TC,
                 choices=CH(("clean", "Clean"), ("oily", "Oily film / surging"), ("rusty", "Rusty / dirty"))))
    f.append(b.f("st_skim_needed", "Skimming needed", "boolean", modes=TC,
                 target=info("Skimming procedure for new boilers was not verified; use the boiler manual.", "unverified", ["C10c"])))
    b.sec("steam", "Steam side (low pressure)", ALL, f)
    b.rule("st_r_surging", "Surging water line or oily water", OR(eq("st_glass_level", "surging"), eq("st_water_condition", "oily")), "unverified",
           checks=["Check for oil on the water surface (needs skimming per the boiler manual)", "Check near-boiler piping against the manual (header height, risers)"],
           causes=["Oil / contaminants in boiler water", "Near-boiler piping not per manual"], refs=["C10c"])
    b.rule("st_r_pressure", "Steam pressure above 2 psi", gt("st_operating_psig", 2), "secondary",
           checks=["Check the pressuretrol scale convention and setting", "Check the pigtail for blockage"], causes=["Pressuretrol set high", "Plugged pigtail"], refs=["C10a"])


def sec_chw(b):
    f = []
    f.append(b.f("chw_ewt", "Chilled water entering (return)", "number", "F", decimals=1, short_label="CHW in"))
    f.append(b.f("chw_lwt", "Chilled water leaving (supply)", "number", "F", decimals=1, short_label="CHW out"))
    f.append(b.f("chw_setpoint", "Leaving chilled water set point", "number", "F", decimals=1))
    f.append(b.comp("chw_dt", "Evaporator water delta T", "difference", ["chw_ewt", "chw_lwt"], "F", decimals=1,
                    target=info("AHRI 550/590 rating point: 54 F in / 44 F out (10 F). Site design is on the equipment schedule; ratings are not site conditions.", "verified", ["D1"])))
    f.append(b.f("chw_p_in", "Evaporator water pressure in", "number", "psig", decimals=1, modes=[C, T]))
    f.append(b.f("chw_p_out", "Evaporator water pressure out", "number", "psig", decimals=1, modes=[C, T]))
    f.append(b.comp("chw_wpd", "Evaporator water pressure drop", "difference", ["chw_p_in", "chw_p_out"], "psi", decimals=1, modes=[C, T],
                    target=info("Compare with the design pressure drop; the manufacturer's pressure-drop curve converts it to flow.", "practice")))
    f.append(b.f("chw_gpm", "Chilled water flow (meter or from pressure drop)", "number", "gpm", decimals=0, modes=[C, T]))
    f.append(b.f("chw_flow_ok", "Chilled water flow switch / proving tested", "passfail", modes=[C]))
    f.append(b.f("chw_glycol_pct", "Glycol in chilled water loop", "number", "%", decimals=0, modes=[C],
                 target=info("Glycol changes expected approach (the Trane 1-2 F figure is for no glycol). Concentration targets not verified.", "unverified", ["D2"])))
    b.sec("chw", "Chilled water (evaporator water side)", ALL, f)


def sec_cond_water(b):
    f = []
    f.append(b.f("cw_ewt", "Condenser water entering (from tower)", "number", "F", decimals=1, short_label="CW in"))
    f.append(b.f("cw_lwt", "Condenser water leaving (to tower)", "number", "F", decimals=1, short_label="CW out"))
    f.append(b.comp("cw_dt", "Condenser water delta T", "difference", ["cw_lwt", "cw_ewt"], "F", decimals=1,
                    target=info("AHRI 550/590 rating point: 85.00 F in / 94.30 F out; site design per schedule.", "verified", ["D1"])))
    f.append(b.f("cw_p_in", "Condenser water pressure in", "number", "psig", decimals=1, modes=[C, T]))
    f.append(b.f("cw_p_out", "Condenser water pressure out", "number", "psig", decimals=1, modes=[C, T]))
    f.append(b.comp("cw_wpd", "Condenser water pressure drop", "difference", ["cw_p_in", "cw_p_out"], "psi", decimals=1, modes=[C, T],
                    target=info("Compare with design; converts to flow on the manufacturer's curve.", "practice")))
    f.append(b.f("cw_gpm", "Condenser water flow", "number", "gpm", decimals=0, modes=[C, T]))
    f.append(b.f("cw_flow_ok", "Condenser water flow switch tested", "passfail", modes=[C]))
    f.append(b.f("cw_eddy_date", "Last eddy current test / tube inspection", "date", modes=[C],
                 target=info("York YK maintenance page: eddy current testing and tube inspection every 2 to 5 years.", "verified", ["D4"])))
    f.append(b.f("cw_tubes_cleaned", "Condenser tubes last cleaned", "date", modes=[C]))
    b.sec("cond_water", "Condenser water side", ALL, f)


def sec_tower(b):
    f = []
    f.append(b.f("ct_oa_wb", "Outdoor wet bulb", "number", "F", decimals=1, modes=[C, T]))
    f.append(b.comp("ct_range", "Tower range (water in - water out)", "difference", ["cw_lwt", "cw_ewt"], "F", decimals=1, modes=[C, T],
                    target=info("Range = entering (hot) water minus leaving (cold) water (BAC). Nominal tower ton: 3 gpm from 95 to 85 F at 78 F wet bulb.", "verified", ["D3"])))
    f.append(b.comp("ct_approach", "Tower approach (cold water - wet bulb)", "difference", ["cw_ewt", "ct_oa_wb"], "F", decimals=1, modes=[C, T],
                    target=info("Approach = leaving water minus entering wet bulb (BAC). Marley: approaches under 5 F are not customarily guaranteed. Compare with the tower's design approach.", "verified", ["D3"])))
    f.append(b.f("ct_fill_ok", "Fill, louvers and drift eliminators clean", "passfail", modes=[C]))
    f.append(b.f("ct_nozzles_ok", "Distribution nozzles / basin even", "passfail", modes=[C]))
    f.append(b.f("ct_sump_ok", "Sump and strainer clean; makeup valve works", "passfail", modes=[C],
                 target=info("ASHRAE 180-2008 Addendum a: sump and strainer quarterly; fill, nozzles, fan blades and motors annually.", "secondary", ["D6"])))
    f.append(b.f("ct_blowdown_ok", "Blowdown (bleed) valve / conductivity controller works", "passfail", modes=[C],
                 target=info("Bleed = evaporation / (cycles - 1). Conductivity-controlled blowdown holds closer to set point than timed (BAC). ASHRAE 180: blowdown valve and chemical injector quarterly.", "verified", ["D3", "D6"])))
    f.append(b.f("ct_conductivity", "Tower water conductivity", "number", "uS/cm", decimals=0, modes=[C],
                 target=info("Water-quality limits are in the tower O&M and the water treater's program; not verified here.", "unverified", ["D3"])))
    f.append(b.f("ct_treatment_ok", "Water treatment program current", "passfail", modes=[C],
                 target=info("ASHRAE 180-2008 Addendum a: chemical testing monthly on open systems.", "secondary", ["D6"])))
    b.sec("tower", "Cooling tower", [C, T], f)


def sec_chiller_circuit(b, condenser="water"):
    rep = {"label": "Circuit", "group": "circuit", "min": 1, "max": 4, "count_from_asset": "circuit_count"}
    f = []
    f.append(b.f("chc_suct_psig", "Evaporator / suction pressure", "number", "psig", decimals=1, short_label="Suct",
                 help="Low-pressure machines run below atmosphere: enter negative psig (1 in. Hg vacuum = 0.491 psi). The app converts with the site barometric pressure."))
    f.append(_sat_wrap(b, "chc_sst", "Saturated evaporator temperature", "chc_suct_psig", "dew", short_label="SST"))
    f.append(b.comp("chc_evap_approach", "Evaporator approach (leaving CHW - saturated evaporator)", "difference", ["chw_lwt", "chc_sst"], "F", decimals=1, short_label="Evap approach",
                    target=tgt("manufacturer", "Manufacturer- and model-specific. Trane water-cooled screw (RTHA/RTHB/RTHD/RTWA/RTWD, no glycol): 1-2 F expected; above 5 F warrants tube cleaning. Rising approach means worse heat transfer: check water flow at design first. Soft flag above 5 F.",
                               "verified", ["D2"], max=5, severity_when_out="watch", examples=[ex("Trane water-cooled screw, no glycol: 1-2 F", "D2", 1, 2)])))
    f.append(b.f("chc_disch_psig", "Condenser / discharge pressure", "number", "psig", decimals=1, short_label="Cond"))
    f.append(_sat_wrap(b, "chc_sct", "Saturated condensing temperature", "chc_disch_psig", "bubble", short_label="SCT",
                       help="Bubble point; the same as dew for single-component refrigerants (R-134a, R-123, R-1233zd)."))
    if condenser == "water":
        f.append(b.comp("chc_cond_approach", "Condenser approach (saturated condensing - leaving CW)", "difference", ["chc_sct", "cw_lwt"], "F", decimals=1, short_label="Cond approach",
                        target=tgt("manufacturer", "Trane water-cooled screw (no glycol): 1-2 F expected; above 5 F warrants tube cleaning. A link between high condenser approach and non-condensables was not verified. Soft flag above 5 F.",
                                   "verified", ["D2"], max=5, severity_when_out="watch", examples=[ex("Trane water-cooled screw: 1-2 F", "D2", 1, 2)])))
    else:
        f.append(b.f("chc_air_in", "Condenser entering air temperature", "number", "F", decimals=1, short_label="Cond air in"))
        f.append(b.comp("chc_cond_split", "Condenser split (SCT - entering air)", "difference", ["chc_sct", "chc_air_in|outdoor_db"], "F", decimals=1, short_label="Cond split",
                        target=tgt("manufacturer", "General air-cooled condenser guidance: about 10-30 F, standard efficiency 20-30 F, higher efficiency lower. The chiller's performance data is the real check. Soft flag 10-30 F.",
                                   "secondary", ["B7"], min=10, max=30, severity_when_out="watch")))
    f.append(b.f("chc_disch_temp", "Compressor discharge temperature", "number", "F", decimals=0, modes=[C, T],
                 target=info("Logged on the York YK sheet; no normal range is printed there. Use the compressor service manual.", "verified", ["D4"])))
    f.append(b.f("chc_liq_temp", "Liquid / subcooler leaving temperature", "number", "F", decimals=1, modes=[C, T]))
    f.append(b.comp("chc_sc", "Subcooling", "subcooling", ["chc_disch_psig", "chc_liq_temp", "asset:refrigerant", "setting:site_elevation_ft"], "F", decimals=1, modes=[C, T],
                    target=info("Manufacturer-specific; compare with the start-up log.", "practice")))
    f.append(b.f("chc_ref_level", "Refrigerant level / sight glass", "text", modes=[C, T], help="York logs 'refrigerant level' on the condenser."))
    f.append(b.f("chc_valve_pos", "Expansion valve / orifice position", "text", modes=[C, T]))
    b.sec("chiller_circuit", "Refrigerant circuit", ALL, f, group="Refrigerant circuit", repeat=rep)
    b.rule("ch_r_evap_approach", "Evaporator approach above 5 F", gt("chc_evap_approach", 5), "verified",
           checks=["Confirm chilled water flow is at design (pressure drop vs design)", "Then plan tube cleaning / inspection", "Check refrigerant level / charge per the manufacturer"],
           causes=["Low chilled water flow", "Fouled evaporator tubes", "Low refrigerant charge (not verified as tied to approach)"], refs=["D2"],
           notes="Threshold from Trane's water-cooled screw note; other models differ.")
    if condenser == "water":
        b.rule("ch_r_cond_approach", "Condenser approach above 5 F", gt("chc_cond_approach", 5), "verified",
               checks=["Confirm condenser water flow is at design", "Plan tube cleaning / inspection; check water treatment", "Check for non-condensables per the manufacturer (link to approach not verified)"],
               causes=["Fouled condenser tubes", "Low condenser water flow", "Non-condensables"], refs=["D2"])
    else:
        b.rule("ch_r_cond_split", "Condenser split above 30 F", gt("chc_cond_split", 30), "secondary",
               checks=["Inspect and clean the condenser coils", "Check condenser fans and rotation; check for recirculation"],
               causes=["Dirty condenser coil", "Condenser fan problem", "Recirculation"], refs=["B7"])


def _sat_wrap(b, fid, label, pfield, curve, **kw):
    return b.comp(fid, label, "sat_temp", [pfield, curve, "asset:refrigerant", "setting:site_elevation_ft"], "F", decimals=1, **kw)


def sec_chiller_compressor(b):
    rep = {"label": "Compressor", "group": "compressor", "min": 1, "max": 6, "count_from_asset": "compressor_count"}
    f = []
    f.append(b.f("chcp_rla", "Compressor RLA (nameplate)", "number", "A", asset_link="compressor_rla", target=info("Rated load amps: a rating, not the expected running current.")))
    f.append(b.f("chcp_a_l1", "Motor amps L1", "number", "A", decimals=1, short_label="Comp A"))
    f.append(b.f("chcp_a_l2", "Motor amps L2", "number", "A", decimals=1, modes=TC))
    f.append(b.f("chcp_a_l3", "Motor amps L3", "number", "A", decimals=1, modes=TC))
    f.append(b.comp("chcp_a_pct", "Motor amps, % of RLA", "ratio_pct", ["chcp_a_l1", "chcp_rla"], "%", decimals=0,
                    target=tgt("max", "At or below RLA.", "practice", max=100, severity_when_out="watch")))
    f.append(b.comp("chcp_a_imb", "Current imbalance", "imbalance_pct", ["chcp_a_l1", "chcp_a_l2", "chcp_a_l3"], "%", decimals=1, modes=TC,
                    target=info("Use the chiller maker's limit. NEMA-based sources: current imbalance typically runs 6-10x the voltage imbalance.", "verified", ["A4"])))
    f.append(b.f("chcp_load", "Capacity: PRV / slide valve / stages (%)", "text", short_label="Load", help="York logs PRV % open."))
    f.append(b.f("chcp_oil_level", "Oil level", "text", modes=[C, T], target=info("Logged on the York YK sheet against the sight-glass marks; no range printed.", "verified", ["D4"])))
    f.append(b.f("chcp_oil_psi", "Oil pressure / net oil differential", "number", "psi", decimals=0, modes=[C, T],
                 target=info("Logged on the York YK sheet; the normal range is in the compressor service manual (not on the sheet).", "verified", ["D4"])))
    f.append(b.f("chcp_oil_temp", "Oil temperature", "number", "F", decimals=0, modes=[C, T], target=info("Logged on the York YK sheet; no range printed.", "verified", ["D4"])))
    f.append(b.f("chcp_hours", "Run hours", "number", "h", decimals=0, modes=[C]))
    f.append(b.f("chcp_starts", "Starts", "number", None, decimals=0, modes=[C]))
    f.append(b.f("chcp_megger", "Motor insulation resistance to ground", "number", "Mohm", decimals=1, modes=[C, T],
                 safety="Copeland: never megger a hermetic compressor while the system is under vacuum (evacuated). Follow the chiller maker's motor insulation procedure and any starter / VFD isolation steps.",
                 target=tgt("manufacturer", "Use the chiller / motor maker's minimum. Refrigerant-cooled hermetic motors legitimately read lower than air-cooled motors (Copeland hermetic scroll: as low as 0.5 Mohm acceptable); IEEE 43 values do not fit them. Trend readings.",
                            "secondary", ["A7-compressor", "A7-IEEE43"])))
    f.append(b.f("chcp_starter_ok", "Starter / contactor / VFD condition and terminations", "passfail", modes=[C],
                 target=info("ASHRAE 180-2008 Addendum a: motor contactor, control box and terminations annually.", "secondary", ["D6"])))
    f.append(b.f("chcp_alarms", "Compressor alarms / safeties tripped", "text", modes=TC))
    b.sec("chiller_compressor", "Compressors", ALL, f, group="Compressors", repeat=rep)


def sec_purge(b):
    f = []
    f.append(b.f("pg_daily_min", "Purge pump-out, last 24 h", "number", "min", decimals=0, short_label="Purge",
                 target=tgt("manufacturer", "Trane EarthWise purge (R-123 CenTraVac): baseline about 7 min/day varies by machine, so set a site baseline over a week or more; Daily Pumpout Limit adjustable 1-50 min, default 10. Exceeding it means air infiltration: leak check. Soft flag above 10 min.",
                            "verified", ["D5"], max=10, severity_when_out="watch")))
    f.append(b.f("pg_7day_avg", "Purge 7-day average daily pump-out", "number", "min", decimals=0, modes=[C, T]))
    f.append(b.f("pg_baseline", "Site baseline daily pump-out", "number", "min", decimals=0, modes=[C]))
    f.append(b.f("pg_moisture", "Purge moisture indicator", "choice", modes=[C, T], choices=CH(("dry", "Dry"), ("wet", "Wet / caution")),
                 target=info("Persistent wet indicator or frequent filter-drier changes point to air or water (tube) leaks (Trane).", "verified", ["D5"])))
    f.append(b.f("pg_alarms", "Purge diagnostics", "text", modes=TC))
    b.sec("purge", "Purge (low-pressure centrifugal)", ALL, f, show_if=eq("asset:chiller_type", "centrifugal_lp"))
    b.rule("pg_r_high", "Purge pump-out above limit", OR(above("pg_daily_min"), eq("pg_moisture", "wet")), "verified",
           checks=["Leak check the low-pressure side and repair", "If the moisture indicator stays wet, check for a tube leak"],
           causes=["Air infiltration (leak)", "Water tube leak"], refs=["D5"], notes="Trane-specific defaults; other purge units differ.")


def sec_chiller_maint(b):
    f = []
    f.append(b.f("cm_refrig_lb_full", "Full charge (for leak-rate rules)", "number", "lb", decimals=0, modes=[C]))
    f.append(b.f("cm_leak_insp_date", "Last leak inspection", "date", modes=[C],
                 target=info("AIM Act 40 CFR 84.106 (15 lb+ HFC): commercial and industrial process refrigeration 500 lb+ quarterly, 15 to under 500 lb annually; comfort cooling annually. Section 608 (50 lb+ ODS) has its own rules.", "verified", ["D13"])))
    f.append(b.f("cm_added_lb", "Refrigerant added this visit", "number", "lb", decimals=1, modes=TC))
    f.append(b.f("cm_leak_found", "Leak found (location) / repaired", "text", modes=TC))
    f.append(b.f("cm_oil_analysis", "Last oil analysis", "date", modes=[C],
                 target=info("York lists oil, refrigerant and vibration analysis but their frequency was not readable; the ASHRAE 180 addendum read has no oil-analysis task.", "secondary", ["D6"])))
    f.append(b.f("cm_vibration", "Last vibration analysis", "date", modes=[C]))
    f.append(b.f("cm_controls_ok", "Safeties and controls checked (per manufacturer)", "passfail", modes=[C],
                 target=info("ASHRAE 180-2008 Addendum a: check controls semiannually; refrigerant pressures/temperatures, heat-exchanger fouling, flow and leaks, oil level/pressure, VFD and bearings annually.", "secondary", ["D6"])))
    b.sec("chiller_maint", "Log, leak and maintenance records", [C, T], f,
          description="EPA leak-repair thresholds: comfort cooling 10%, commercial refrigeration 20%, industrial process 30% annual leak rate; repair within 30 days.")


def sec_crac_room(b):
    f = []
    f.append(b.f("it_inlet_db", "IT equipment inlet temperature (rack front)", "number", "F", decimals=1, short_label="IT inlet",
                 target=tgt("range", "ASHRAE TC 9.9 (5th ed.) recommended: 64.4-80.6 F (18-27 C) at the IT inlet. A1 allowable 59-89.6 F (15-32 C). At about 5,000 ft the allowable upper limit may derate (rule not verified).",
                            "verified", ["B11a"], min=64.4, max=80.6,
                            bands=[band("critical", "Below A1 allowable (59 F)", mx=59), band("watch", "Below recommended, inside A1 allowable", 59, 64.4),
                                   band("ok", "Recommended 64.4-80.6 F", 64.4, 80.6), band("watch", "Above recommended, inside A1 allowable", 80.6, 89.6),
                                   band("critical", "Above A1 allowable (89.6 F)", 89.6)])))
    f.append(b.f("it_inlet_rh", "IT inlet relative humidity", "number", "%", decimals=0,
                 target=tgt("max", "Recommended high end: 70% RH (and 59 F dew point). A1 allowable 8-80% RH.", "verified", ["B11a"], max=70,
                            bands=[band("ok", "70% or less", mx=70), band("watch", "70-80%: above recommended, inside A1 allowable", 70, 80), band("critical", "Above 80% (A1 allowable)", 80)])))
    f.append(b.comp("it_inlet_dp", "IT inlet dew point", "psy_dewpoint", ["it_inlet_db", "it_inlet_rh"], "F", decimals=1,
                    target=tgt("range", "Recommended: 15.8 F (-9 C) to 59 F (15 C) dew point. A1 allowable: 10.4 F (-12 C) to 62.6 F (17 C).", "verified", ["B11a", "B13"], min=15.8, max=59,
                               bands=[band("critical", "Below A1 allowable 10.4 F", mx=10.4), band("watch", "Below recommended", 10.4, 15.8), band("ok", "Recommended", 15.8, 59),
                                      band("watch", "Above recommended", 59, 62.6), band("critical", "Above A1 allowable 62.6 F", 62.6)])))
    f.append(b.f("crac_ra_db", "Unit return air temperature", "number", "F", decimals=1, short_label="Unit RA"))
    f.append(b.f("crac_ra_rh", "Unit return air RH", "number", "%", decimals=0))
    f.append(b.f("crac_sa_db", "Unit supply air temperature", "number", "F", decimals=1, short_label="Unit SA"))
    f.append(b.comp("crac_dt", "Unit air delta T (return - supply)", "difference", ["crac_ra_db", "crac_sa_db"], "F", decimals=1,
                    target=info("Compare with the unit's design delta T; no general value verified.", "practice")))
    f.append(b.f("crac_setpoints", "Temperature / humidity set points and control sensor location", "text", modes=[C, T]))
    f.append(b.f("crac_modes_active", "Active modes", "multichoice", modes=[T],
                 choices=CH(("cool", "Cooling"), ("humidify", "Humidifying"), ("dehumidify", "Dehumidifying"), ("reheat", "Reheat"), ("fan", "Fan only"))))
    f.append(b.f("crac_uf_static", "Underfloor / supply plenum static", "number", "in. w.c.", decimals=3, modes=[C],
                 target=info("No general value verified; compare with the design.", "unverified")))
    f.append(b.f("crac_leak_detect_ok", "Water detection / leak sensor tested", "passfail", modes=[C]))
    b.sec("room", "Room and IT inlet conditions", ALL, f)
    b.rule("crac_r_inlet", "IT inlet outside the recommended envelope", OR(outt("it_inlet_db"), outt("it_inlet_dp"), above("it_inlet_rh")), "verified",
           checks=["Check supply air temperature and unit capacity", "Check airflow path: blanking panels, tile placement, hot/cold aisle separation", "Check humidifier / dehumidification operation and set points"],
           causes=["Insufficient cooling or airflow at the rack", "Hot air recirculation", "Humidity control problem"], refs=["B11a"])


def sec_crac_humid(b):
    f = []
    f.append(b.f("hu_type", "Humidifier type", "choice", choices=CH(("canister", "Steam canister"), ("infrared", "Infrared"), ("ultrasonic", "Ultrasonic"), ("none", "None"))))
    f.append(b.f("hu_ok", "Humidifier clean, no mineral build-up or blockage; operates on call", "passfail",
                 target=info("Vertiv thermal PM scope: inspect humidifiers for mineral deposits or blockage. Unit-specific steps are in the Liebert / Stulz manual.", "secondary", ["B11b"])))
    f.append(b.f("hu_amps", "Humidifier amps", "number", "A", decimals=1, modes=[C, T]))
    f.append(b.f("rh_reheat_ok", "Reheat stages energize; limits closed", "passfail",
                 target=info("Reheat check items from the Liebert manual were not retrieved.", "unverified", ["B11b"])))
    f.append(b.f("cdp_pump_ok", "Condensate pump runs and float / alarm works", "passfail",
                 target=info("Condensate pump checks from the Liebert manual were not retrieved.", "unverified", ["B11b"])))
    b.sec("humid", "Humidifier, reheat and condensate pump", [C, T], f)


def sec_crah_chw(b):
    f = []
    f.append(b.f("crah_chw_ewt", "Chilled water entering", "number", "F", decimals=1))
    f.append(b.f("crah_chw_lwt", "Chilled water leaving", "number", "F", decimals=1))
    f.append(b.comp("crah_chw_dt", "Chilled water delta T", "difference", ["crah_chw_lwt", "crah_chw_ewt"], "F", decimals=1, target=info("Compare with design.", "practice")))
    f.append(b.f("crah_valve_cmd", "Chilled water valve command", "number", "%", decimals=0))
    f.append(b.f("crah_valve_ok", "Valve strokes fully open and closed", "passfail", modes=[C, T]))
    b.sec("crah_chw", "Chilled water coil (CRAH)", ALL, f, show_if=eq("asset:crac_cooling", "chw"))


def sec_crac_fluid(b):
    f = []
    f.append(b.f("gl_pct", "Glycol concentration", "number", "%", decimals=0, modes=[C], target=info("Targets and test method not verified.", "unverified")))
    f.append(b.f("gl_pump_ok", "Glycol pump(s) running, no leaks", "passfail"))
    f.append(b.f("gl_drycooler_ok", "Drycooler / fluid cooler coil clean, fans running", "passfail",
                 target=info("Vertiv PM scope includes water/glycol condenser tubing and condenser coil cleaning.", "secondary", ["B11b"])))
    f.append(b.f("gl_supply_temp", "Glycol supply temperature to unit", "number", "F", decimals=1))
    b.sec("glycol", "Glycol loop / drycooler (water/glycol-cooled DX)", [C, T], f, show_if=eq("asset:crac_cooling", "dx_glycol"))


def sec_ahu_coils(b):
    f = []
    f.append(b.f("ahu_ma_db", "Mixed air temperature (before coils)", "number", "F", decimals=1, short_label="MA"))
    f.append(b.f("ahu_lc_db", "Leaving cooling coil air temperature", "number", "F", decimals=1, short_label="LC"))
    f.append(b.comp("ahu_cc_dt", "Cooling coil air delta T", "difference", ["ahu_ma_db", "ahu_lc_db"], "F", decimals=1, modes=TC, target=info("Compare with coil selection data.", "practice")))
    f.append(b.f("ahu_sa_db", "Supply air temperature", "number", "F", decimals=1, short_label="SA"))
    f.append(b.f("ahu_sa_sp", "Supply air temperature set point", "number", "F", decimals=1))
    f.append(b.f("ahu_ra_db", "Return air temperature", "number", "F", decimals=1, short_label="RA"))
    f.append(b.f("ahu_chw_ewt", "Chilled water entering", "number", "F", decimals=1, modes=TC))
    f.append(b.f("ahu_chw_lwt", "Chilled water leaving", "number", "F", decimals=1, modes=TC))
    f.append(b.comp("ahu_chw_dt", "Chilled water delta T", "difference", ["ahu_chw_lwt", "ahu_chw_ewt"], "F", decimals=1, modes=TC, target=info("Compare with design.", "practice")))
    f.append(b.f("ahu_chw_valve", "Cooling valve command", "number", "%", decimals=0))
    f.append(b.f("ahu_ht_lat", "Leaving heating / preheat coil air temperature", "number", "F", decimals=1, modes=TC))
    f.append(b.f("ahu_hw_ewt", "Heating water entering", "number", "F", decimals=1, modes=TC))
    f.append(b.f("ahu_hw_lwt", "Heating water leaving", "number", "F", decimals=1, modes=TC))
    f.append(b.f("ahu_ht_valve", "Heating valve command", "number", "%", decimals=0))
    f.append(b.f("ahu_valves_ok", "Valves stroke fully; no flow when commanded closed", "passfail", modes=TC))
    f.append(b.f("ahu_coils_clean", "Coil faces clean (both sides where accessible)", "passfail", modes=[C]))
    b.sec("coils", "Coils and air temperatures", ALL, f)


def sec_ahu_controls(b):
    f = []
    f.append(b.f("dsp_sp", "Duct static set point", "number", "in. w.c.", decimals=2))
    f.append(b.f("dsp_actual", "Duct static measured at sensor", "number", "in. w.c.", decimals=2))
    f.append(b.f("fz_setpoint", "Freeze stat (low limit) setting", "number", "F", decimals=0, modes=TC,
                 target=info("The commonly quoted 35-38 F setting was not verified; use the controls submittal or the freezestat maker's instructions.", "unverified", ["B12b"])))
    f.append(b.f("fz_reset", "Freeze stat reset type", "choice", modes=[C], choices=CH(("manual", "Manual reset"), ("auto", "Automatic reset"))))
    f.append(b.f("fz_test_ok", "Freeze stat tested: fan stops / valves and dampers go to safe position", "passfail", modes=TC))
    f.append(b.f("dmp_oa_ok", "Outdoor air damper strokes", "passfail", modes=TC))
    f.append(b.f("dmp_ra_ok", "Return air damper strokes", "passfail", modes=TC))
    f.append(b.f("dmp_ea_ok", "Exhaust / relief damper strokes", "passfail", modes=TC))
    f.append(b.f("ahu_safeties_ok", "Safeties (high static, smoke detector shutdown, fan status) tested", "passfail", modes=[C]))
    b.sec("ahu_controls", "Controls, freeze protection and dampers", [C, T], f)
    f = []
    f.append(b.f("sn_name", "Sensor", "text"))
    f.append(b.f("sn_bas", "BAS reading", "number", None, decimals=1))
    f.append(b.f("sn_ref", "Reference instrument reading", "number", None, decimals=1))
    f.append(b.comp("sn_dev", "BAS - reference", "difference", ["sn_bas", "sn_ref"], None, decimals=1,
                    target=info("No universal tolerance verified; use the sequence of operations / commissioning spec.", "practice")))
    b.sec("sensors", "Sensor checks", [C, T], f, repeat={"label": "Sensor", "group": "sensor", "min": 1, "max": 20})


def sec_box(b):
    cooler = isin("bx_type", ["wi_cooler", "ri_cooler"])
    freezer = isin("bx_type", ["wi_freezer", "ri_freezer"])
    f = []
    f.append(b.f("bx_type", "Box type", "choice", choices=CH(("wi_cooler", "Walk-in cooler"), ("wi_freezer", "Walk-in freezer"), ("ri_cooler", "Reach-in cooler"), ("ri_freezer", "Reach-in freezer"))))
    f.append(b.f("bx_setpoint", "Box design temperature", "number", "F", decimals=0, asset_link="box_setpoint_f",
                 target=info("Heatcraft examples: 35 F cooler, -10 F beef freezer, -20 F ice cream hardening.", "secondary", ["D7"])))
    f.append(b.f("bx_product_temp", "Product temperature (probe)", "number", "F", decimals=1, short_label="Product",
                 target=[tgt("max", "FDA Food Code 3-501.16(A)(2): TCS food cold-held at 41 F (5 C) or less. Number not read on an FDA page; Colorado's adopted edition not checked.", "secondary", ["D7"], max=41, when=cooler),
                         info("Food Code 3-501.11: stored frozen foods shall be maintained frozen. The common 0 F figure was not found in the Food Code text checked.", "secondary", ["D7"], when=freezer),
                         info("Set box type.", "practice")]))
    f.append(b.f("bx_thermo_ok", "Box thermometer agrees with probe", "passfail", modes=[C]))
    f.append(b.f("bx_evap_coil", "Evaporator coil condition", "choice", choices=CH(("clean", "Clean"), ("light_frost", "Light frost"), ("iced", "Heavy frost / iced"), ("dirty", "Dirty"))))
    f.append(b.f("bx_airflow_ok", "Product not blocking evaporator airflow", "passfail", modes=TC))
    f.append(b.f("bx_gaskets_ok", "Door gaskets, hinges and closers seal", "passfail", modes=TC))
    f.append(b.f("bx_heaters_ok", "Door frame / anti-sweat heaters work", "passfail", modes=TC, show_if=freezer))
    f.append(b.f("bx_ice", "Ice on ceiling, door or floor", "boolean", modes=TC))
    f.append(b.f("bx_drain_ok", "Evaporator drain clear", "passfail", modes=TC))
    f.append(b.f("bx_drain_heater_ok", "Drain line heater works", "passfail", modes=TC, show_if=freezer))
    b.sec("box", "Box / case", ALL, f)
    b.rule("bx_r_product_warm", "Product above 41 F in a cooler", AND(cooler, gt("bx_product_temp", 41)), "secondary",
           checks=["Check box temperature, evaporator coil (iced?) and fans", "Check door gaskets and door usage", "Then check refrigerant circuit readings"],
           causes=["Iced evaporator / defrost problem", "Door leakage / infiltration", "Low capacity (charge, compressor)", "Overloaded box"], refs=["D7"])
    b.rule("bx_r_iced", "Evaporator coil iced", eq("bx_evap_coil", "iced"), "practice",
           checks=["Check defrost: clock / control, heaters or hot-gas valve, termination setting", "Check drain heater and drain", "Check evaporator fans and fan delay"],
           causes=["Defrost not initiating or terminating early", "Failed defrost heater", "Fan delay / fan motor fault", "Door infiltration (high humidity)"])


def sec_defrost(b):
    elec = eq("asset:defrost_type", "electric")
    f = []
    f.append(b.f("df_per_day", "Defrosts per day / schedule", "text", modes=TC,
                 target=info("Defrosts per day for coolers vs freezers were not verified.", "unverified", ["D11"])))
    f.append(b.f("df_length", "Programmed defrost length", "number", "min", decimals=0, modes=TC))
    f.append(b.comp("df_failsafe_target", "Expected failsafe (length + 25%)", "scale", ["df_length", 1.25], "min", decimals=0, modes=TC,
                    target=info("Heatcraft: failsafe = defrost length + 25% (20-minute defrost, 25-minute failsafe).", "secondary", ["D11"])))
    f.append(b.f("df_failsafe", "Failsafe setting", "number", "min", decimals=0, modes=TC))
    f.append(b.f("df_term_setting", "Defrost termination setting", "number", "F", decimals=0, modes=TC,
                 target=tgt("manufacturer", "Heatcraft DOE AWEF factory settings by model: LOP 55 F, CM 85 F, LVCM 80 F (a second table in the same manual says 50 F), MP 55 F, LUC 55 F. Use the unit's nameplate / controller setting.", "secondary", ["D11"])))
    f.append(b.f("df_term_observed", "Observed termination (coil temp or time)", "text", modes=TC))
    f.append(b.f("df_coil_clear_ok", "Coil fully clear after defrost", "passfail", modes=TC))
    f.append(b.f("df_fan_delay_ok", "Fan delay works", "passfail", modes=TC,
                 target=info("Heatcraft fan delay: fans stay off after defrost until the coil drops to about 35 F; switch 55 F rising / 35 F falling, not adjustable.", "secondary", ["D11"])))
    f.append(b.f("df_heater_a", "Defrost heater amps", "number", "A", decimals=1, modes=TC, show_if=elec))
    f.append(b.f("df_heater_ok", "All defrost heaters draw current", "passfail", modes=TC, show_if=elec))
    b.sec("defrost", "Defrost", [C, T], f, show_if=ne("asset:defrost_type", "none"))


def sec_head_pressure(b):
    f = []
    f.append(b.f("hpc_type", "Head pressure control", "choice", choices=CH(("none", "None"), ("flood", "Flooding valve (ORI/ORD/OROA/LAC)"), ("fan_cycle", "Fan cycling"), ("fan_speed", "Fan speed / EC / VFD"), ("other", "Other"))))
    f.append(b.f("hpc_setting", "Control setting(s)", "text", target=info("Valve and fan-cycling set points were not verified.", "unverified", ["D12"])))
    f.append(b.f("hpc_receiver", "Receiver level / liquid seal", "text", modes=[C, T]))
    f.append(b.f("hpc_flood_charge_ok", "Winter flooding charge adequate", "passfail", modes=[C], show_if=eq("hpc_type", "flood"),
                 target=info("Sporlan: extra refrigerant for flooding must be calculated, and a liquid seal established in the receiver; targets about 90 F condensing temperature.", "verified", ["D12"])))
    b.sec("head_pressure", "Head pressure control (air-cooled condensing unit)", [C, T], f)


def sec_drive(b):
    f = []
    f.append(b.f("drv_model", "Drive model", "text", asset_link="drive_model", modes=[C]))
    f.append(b.f("drv_rated_a", "Drive rated output current", "number", "A", asset_link="drive_rated_amps"))
    f.append(b.f("drv_motor_data_ok", "Motor nameplate data entered in the drive matches the motor", "passfail", modes=TC,
                 target=info("ABB ACH580: enter motor data exactly as on the motor nameplate, starting with motor type; pre-filled values come from the drive size.", "verified", ["E8"])))
    f.append(b.f("drv_id_run", "Motor ID run", "choice", modes=[C], choices=CH(("none", "Not done"), ("standstill", "Standstill"), ("normal", "Normal"), ("unknown", "Unknown")),
                 target=info("ABB ACH580: a Normal ID run is required when load torque is above 20%, or when the machinery cannot withstand the nominal torque transient of the ID run (wording summarized; check the PDF).", "verified", ["E8"])))
    f.append(b.f("drv_dc_bus", "DC bus voltage (drive display or meter)", "number", "VDC", decimals=0, short_label="DC bus"))
    f.append(b.comp("drv_dc_expected", "Expected DC bus (1.414 x line voltage)", "dc_bus_expected", ["pw_v_l1_l2"], "VDC", decimals=0,
                    target=info("About 1.414 x V line-line (230 VAC -> about 325 VDC; 460 VAC -> about 650 VDC), slightly higher in practice (drive-maker white paper). Lower under load. ABB trip levels not verified.", "secondary", ["E2"])))
    f.append(b.comp("drv_dc_dev", "DC bus vs expected", "deviation_pct", ["drv_dc_bus", "drv_dc_expected"], "%", decimals=1,
                    target=info("No tolerance verified; use the trend and the drive's own warnings.", "practice")))
    f.append(b.f("drv_cmd_hz", "Commanded speed / reference", "number", "Hz", decimals=1))
    f.append(b.f("drv_out_hz", "Output frequency", "number", "Hz", decimals=1, short_label="Hz"))
    f.append(b.f("drv_out_v", "Output voltage", "number", "V", decimals=0))
    f.append(b.f("drv_out_a_l1", "Output current U/T1", "number", "A", decimals=1, short_label="Out A"))
    f.append(b.f("drv_out_a_l2", "Output current V/T2", "number", "A", decimals=1, modes=TC))
    f.append(b.f("drv_out_a_l3", "Output current W/T3", "number", "A", decimals=1, modes=TC))
    f.append(b.comp("drv_out_imb", "Output current imbalance", "imbalance_pct", ["drv_out_a_l1", "drv_out_a_l2", "drv_out_a_l3"], "%", decimals=1, modes=TC,
                    target=info("No output phase-balance tolerance verified.", "unverified", ["E7e"])))
    f.append(b.comp("drv_out_pct_motor", "Output current, % of motor FLA", "ratio_pct", ["drv_out_a_l1", "asset:motor_fla"], "%", decimals=0,
                    target=tgt("max", "At or below motor FLA (service factor amps, if marked, are the limit).", "practice", max=100, severity_when_out="watch")))
    f.append(b.comp("drv_out_pct_drive", "Output current, % of drive rating", "ratio_pct", ["drv_out_a_l1", "drv_rated_a"], "%", decimals=0,
                    target=tgt("manufacturer", "ABB ACS580: derate 1% per 100 m above 1000 m (about 95% at 5,000 ft) and 1% per C (1.8 F) above 104 F ambient. Soft flag above 95% assumes about 5,000 ft and 104 F or less; recompute for other sites. How the two deratings combine was not confirmed.",
                               "verified", ["E7a", "E7b"], max=95, severity_when_out="watch")))
    f.append(b.f("drv_ambient", "Drive ambient temperature", "number", "F", decimals=0,
                 target=tgt("max", "ABB ACS580-01/ACH580-01: -15 to +50 C (5-122 F); derate output current 1% per C (1.8 F) above 40 C (104 F). No condensation or frost.", "verified", ["E7b"], max=104,
                            bands=[band("critical", "Below 5 F (minimum)", mx=5), band("ok", "5-104 F", 5, 104), band("watch", "104-122 F: derate 1% per 1.8 F", 104, 122), band("critical", "Above 122 F: outside rating", 122)])))
    f.append(b.f("drv_heatsink", "Heatsink / module temperature (drive display)", "text", modes=[C, T]))
    f.append(b.f("drv_accel", "Acceleration time", "number", "s", decimals=0, modes=[C, T]))
    f.append(b.f("drv_decel", "Deceleration time", "number", "s", decimals=0, modes=[C, T]))
    f.append(b.f("drv_carrier", "Switching (carrier) frequency", "text", modes=[C], target=info("Default and limits not verified.", "unverified", ["E7e"])))
    f.append(b.f("drv_fault_type", "Fault / warning type", "choice", modes=[T],
                 choices=CH(("none", "None"), ("dc_ov", "DC overvoltage"), ("dc_uv", "DC undervoltage"), ("overcurrent", "Overcurrent"), ("overtemp", "Overtemperature"), ("earth", "Earth / ground fault"), ("sto", "STO / run enable"), ("other", "Other"))))
    f.append(b.f("drv_faults", "Fault / warning log (codes and times)", "longtext", modes=TC,
                 target=info("No ABB fault-code meanings were verified; read them from the firmware manual's fault tracing chapter.", "unverified", ["E6"])))
    f.append(b.f("drv_bypass", "Bypass", "choice", modes=[C], choices=CH(("none", "No bypass"), ("present", "Bypass fitted"))))
    f.append(b.f("drv_bypass_ok", "Bypass transfer tested", "passfail", modes=[C], show_if=eq("drv_bypass", "present"),
                 target=info("Bypass test procedure not verified.", "unverified", ["E7e"])))
    b.sec("drive", "Drive operation", ALL, f)
    b.rule("vfd_r_ambient", "Drive ambient above 104 F", gt("drv_ambient", 104), "verified",
           checks=["Apply the 1% per C derating against the load", "Check enclosure ventilation, fans and filters", "Check heatsink cleanliness"],
           causes=["Poor enclosure ventilation", "Failed cooling fan", "Dirty heatsink"], refs=["E7b"])
    b.rule("vfd_r_ov", "DC overvoltage fault", eq("drv_fault_type", "dc_ov"), "secondary",
           checks=["Check whether it trips on deceleration (regeneration): lengthen decel time", "If longer decel is not acceptable, a brake chopper / resistor is the fix", "If supply voltage runs high, consider a buck-boost transformer set to step down"],
           causes=["Decel too fast (regeneration)", "High supply voltage"], refs=["E9"], notes="Drive-maker white paper (AutomationDirect), not ABB; ABB's overvoltage controller was not checked.")


def sec_drive_maint(b):
    f = []
    f.append(b.f("dm_heatsink_ok", "Heatsink inspected / cleaned", "passfail", target=info("ABB ACS580/ACH580/ACQ580 schedule: heatsink cleaning yearly.", "verified", ["E3b"])))
    f.append(b.f("dm_fans_ok", "Cooling fans run freely", "passfail", target=info("Fan replacement intervals were not verified.", "unverified", ["E3c"])))
    f.append(b.f("dm_terminals_ok", "Power terminal tightness checked", "passfail", target=info("ABB schedule: tightness of terminals yearly.", "verified", ["E3b"])))
    f.append(b.f("dm_environment_ok", "No dust, corrosion or moisture in enclosure", "passfail", target=info("ABB schedule: dustiness, corrosion and temperature yearly.", "verified", ["E3b"])))
    f.append(b.f("dm_stored_1yr", "Drive or spare not powered for 1 year or more", "boolean", modes=[C]))
    f.append(b.f("dm_reformed", "DC capacitors reformed before use", "passfail", modes=[C], show_if=eq("dm_stored_1yr", True),
                 target=info("ABB: reform if not powered for 1 year or more. ACH580-01/ACS580-01, 1-3 years: power on with no load for 30 min (Method 1); over 3 years: external-circuit methods by frame.", "verified", ["E3a"])))
    f.append(b.f("dm_ground", "Supply grounding system", "choice", modes=[C],
                 choices=CH(("wye", "Grounded wye (TN-S)"), ("corner", "Corner-grounded delta"), ("highleg", "High-leg delta"), ("ungrounded", "Ungrounded (IT)"), ("unknown", "Unknown")),
                 target=info("ABB ACS580-01: above 2000 m (6,562 ft) only TN-S, TT and IT grounding are permitted, so the limit does not apply at about 5,000 ft. Corner-grounded delta, common in older US buildings, has its own hardware-manual requirements (not verified here).", "verified", ["E7a"])))
    f.append(b.f("dm_cable_ok", "Motor cable symmetrical shielded, 360-degree shield termination both ends, HF bonding", "passfail", modes=[C],
                 target=info("ABB bearing-current guidance: symmetrical multicore shielded cable, 360-degree termination at both ends, wide braided HF bonding straps.", "verified", ["E7c"])))
    f.append(b.f("dm_bearing_protect", "Motor bearing-current protection", "choice", modes=[C],
                 choices=CH(("none", "None"), ("ring", "Shaft grounding ring / brush"), ("insulated", "Insulated bearing"), ("both", "Both"), ("unknown", "Unknown")),
                 target=info("ABB: insulate the bearing construction to break bearing-current loops; size thresholds and shaft grounding rings not covered in the guide read.", "verified", ["E7c"])))
    f.append(b.f("dm_thd", "Voltage THD at the point of common coupling", "number", "%", decimals=1, modes=[C],
                 help="Measured at the service / PCC, not at the drive terminals.",
                 target=tgt("max", "IEEE 519-2022 Table 1 (as quoted), bus 1.0 kV or less at the PCC: THD 8.0%, individual harmonic 5.0%.", "secondary", ["E10"], max=8, severity_when_out="watch")))
    b.sec("drive_maint", "Drive maintenance and installation", [C], f)


def sec_vfd_motor(b):
    f = []
    f.append(b.f("mt_hp", "Motor horsepower", "number", "hp", asset_link="motor_hp", modes=[C]))
    f.append(b.f("mt_fla", "Motor FLA", "number", "A", asset_link="motor_fla"))
    f.append(b.f("mt_volts", "Motor rated voltage", "number", "V", asset_link="motor_volts", modes=[C]))
    f.append(b.f("mt_rpm", "Motor rated speed", "number", "rpm", asset_link="motor_rpm", modes=[C]))
    f.append(b.f("mt_megger", "Motor + cable insulation resistance at 1000 VDC", "number", "Mohm", decimals=0, modes=TC,
                 safety="Never insulation-test the drive. Disconnect power, wait 5 minutes, verify L1-L3 and UDC+/UDC- to PE are near 0 V (ABB), then disconnect the motor cable from the drive before testing.",
                 source_refs=["E4", "E5"],
                 target=tgt("manufacturer", "ABB: test motor and motor cable at 1000 VDC, phase to phase and phase to PE; a typical / ABB motor must exceed 100 Mohm (reference at 77 F). Other motors: motor maker's value. If moisture is suspected, dry and repeat.",
                            "verified", ["E5"], min=100, severity_when_out="watch")))
    f.append(b.f("mt_bearings_ok", "Motor bearings quiet; no excess vibration", "passfail", modes=TC))
    f.append(b.f("mt_load", "Driven load (fan / pump / compressor) and coupling or belt", "text", modes=[C]))
    b.sec("vfd_motor", "Motor", ALL, f)
    b.rule("vfd_r_megger", "Motor insulation below 100 Mohm at 1000 VDC", lt("mt_megger", 100), "verified",
           checks=["Confirm the motor cable was disconnected from the drive", "If moisture is suspected, dry the motor and repeat", "Use the motor maker's minimum for non-ABB motors before condemning"],
           causes=["Moisture in windings", "Insulation breakdown", "Cable insulation damage"], refs=["E5"])


# =====================================================================
# Templates
# =====================================================================

def common_head(b, phase_note=True):
    sec_job(b)


def t_rtu_gas():
    b = Builder("rtu-gas-electric", "Packaged rooftop unit, gas heat / electric cooling", ["rtu"],
                "Packaged DX rooftop unit with gas heat. One sheet for Troubleshooting, Comprehensive and Operational; a reading entered once fills every mode.")
    sec_job(b)
    sec_power(b)
    sec_control_power(b)
    sec_static(b, layout="packaged")
    sec_airside_cooling(b)
    sec_dx_circuit(b, app="ac")
    sec_compressor(b)
    sec_motor(b, "cfm", "Condenser fan", belt_possible=False, group="Condenser", repeat={"label": "Condenser fan", "group": "cond_fan", "min": 1, "max": 6})
    sec_motor(b, "sfm", "Supply fan")
    sec_gas_heat(b, appliance="rtu")
    sec_economizer(b)
    sec_filters(b)
    sec_drain(b, draw_through=True)
    sec_findings(b)
    ki_compressor(b); ki_a2l(b); ki_trane_rtu(b)
    return b


def t_rtu_hp():
    b = Builder("rtu-heat-pump", "Packaged rooftop heat pump", ["rtu_heat_pump"],
                "Packaged heat pump rooftop unit with optional electric heat. Cooling-mode refrigerant readings use the Emerson layout; heating mode and defrost have their own section.")
    sec_job(b)
    sec_power(b)
    sec_control_power(b)
    sec_static(b, layout="packaged")
    sec_airside_cooling(b)
    sec_dx_circuit(b, app="ac")
    sec_compressor(b)
    sec_motor(b, "cfm", "Outdoor fan", belt_possible=False, group="Outdoor coil", repeat={"label": "Outdoor fan", "group": "cond_fan", "min": 1, "max": 6})
    sec_motor(b, "sfm", "Supply fan")
    sec_heat_pump(b)
    sec_electric_heat(b)
    sec_economizer(b)
    sec_filters(b)
    sec_drain(b, draw_through=True)
    sec_findings(b)
    ki_compressor(b); ki_a2l(b); ki_trane_rtu(b)
    return b


def t_split():
    b = Builder("split-ac-hp", "Split system air conditioner / heat pump", ["split_ac", "split_heat_pump"],
                "Outdoor condensing unit or heat pump with an indoor furnace or air handler. Static pressure follows the training diagram layout (external filter, coil on the furnace / air handler).")
    sec_job(b)
    sec_power(b, prefix="pw", title="Outdoor unit power (at disconnect)")
    sec_power(b, prefix="pi", title="Indoor unit power (furnace / air handler)", phase_field=eq("asset:indoor_phase", "3"), modes=[C, T],
              volt_asset="indoor_volts", mocp_asset="indoor_mocp")
    sec_control_power(b)
    sec_static(b, layout="furnace")
    sec_airside_cooling(b)
    sec_dx_circuit(b, app="ac")
    sec_compressor(b)
    sec_motor(b, "cfm", "Outdoor fan", belt_possible=False, phase_choice=False)
    sec_motor(b, "blw", "Indoor blower", belt_possible=False, phase_choice=False)
    sec_heat_pump(b, show_if=eq("asset:system_type", "heat_pump"))
    sec_electric_heat(b)
    sec_filters(b)
    sec_drain(b, draw_through=True)
    sec_findings(b)
    ki_compressor(b); ki_a2l(b)
    return b


def t_furnace():
    b = Builder("furnace-gas", "Gas furnace", ["furnace"],
                "Residential / light commercial gas furnace (80% or condensing). Coil fields in the static section stay empty when there is no cooling coil.")
    sec_job(b)
    sec_power(b, title="Power at furnace (service switch)")
    sec_control_power(b)
    sec_gas_heat(b, appliance="furnace")
    sec_static(b, layout="furnace")
    sec_motor(b, "blw", "Blower", belt_possible=False, phase_choice=False)
    sec_filters(b)
    sec_findings(b)
    ki_lennox_igniter(b)
    return b


def t_boiler_hw():
    b = Builder("boiler-hot-water", "Hot water boiler (closed loop)", ["boiler_hot_water"],
                "Gas-fired hot water heating boiler, atmospheric or condensing, on a closed hydronic loop.")
    sec_job(b)
    sec_power(b, title="Power at boiler")
    sec_control_power(b)
    sec_gas_heat(b, appliance="boiler")
    sec_hydronic(b)
    sec_motor(b, "pmp", "Circulator", belt_possible=False, group="Pumps", repeat={"label": "Pump", "group": "pump", "min": 1, "max": 6})
    sec_findings(b)
    b.issue("ki_relief_vs_mawp", "Relief valve rating vs boiler MAWP",
            "The relief valve must not exceed local code or the boiler / tank maximum working pressure, whichever is less (AMTROL). Lochinvar Knight ships a 30 psi relief; a higher-rated valve is allowed up to the heat exchanger maximum.", "verified", ["C9b"], make="Lochinvar")
    b.issue("ki_boiler_altitude", "Altitude at 5,000 ft",
            "Manufacturers quote derating above 2,000 ft (often 4% per 1,000 ft) unless their manual says otherwise; boiler-specific altitude rules were not researched. Check the boiler's own manual.", "secondary", ["C2"])
    return b


def t_boiler_steam():
    b = Builder("boiler-steam-low-pressure", "Low-pressure steam boiler", ["boiler_steam"],
                "Gas-fired low-pressure (15 psig or less) steam heating boiler, one- or two-pipe.")
    sec_job(b)
    sec_power(b, title="Power at boiler")
    sec_control_power(b)
    sec_gas_heat(b, appliance="boiler")
    sec_steam(b)
    sec_findings(b)
    b.issue("ki_steam_lwco_life", "McDonnell & Miller Series 67 service life",
            "Disassemble and inspect annually; replace the control every 10 years (M&M IOM).", "verified", ["C10b"], make="McDonnell & Miller")
    return b


def t_chiller_wc():
    b = Builder("chiller-water-cooled", "Water-cooled chiller", ["chiller_water_cooled"],
                "Water-cooled scroll, screw or centrifugal chiller with cooling tower. Readings follow the York YK log sheet fields (which publish no ranges); approach targets use Trane's published screw-chiller values as examples.")
    sec_job(b)
    sec_power(b)
    sec_control_power(b)
    sec_chw(b)
    sec_cond_water(b)
    sec_chiller_circuit(b, condenser="water")
    sec_chiller_compressor(b)
    sec_purge(b)
    sec_tower(b)
    sec_motor(b, "chwp", "Chilled water pump", belt_possible=False, group="Pumps", repeat={"label": "CHW pump", "group": "chw_pump", "min": 1, "max": 4})
    sec_motor(b, "cwp", "Condenser water pump", belt_possible=False, group="Pumps", repeat={"label": "CW pump", "group": "cw_pump", "min": 1, "max": 4})
    sec_motor(b, "tfm", "Tower fan", group="Cooling tower", repeat={"label": "Tower fan", "group": "tower_fan", "min": 1, "max": 4})
    sec_chiller_maint(b)
    sec_findings(b)
    b.t["asset_fields"]  # filled in finish()
    b.issue("ki_lp_purge", "Low-pressure machines: purge run time is the leak indicator",
            "Trane EarthWise purge: Daily Pumpout Limit default 10 min (adjustable 1-50); baseline about 7 min/day varies by machine. R-123 carbon tank counts as saturated after 500 min of pump-out.", "verified", ["D5"], make="Trane")
    b.issue("ki_york_no_ranges", "York YK log sheet has no normal ranges",
            "York's log sheet (Form 160.54-MR1) lists the readings but no normal ranges; York points to the unit service manuals, which were not found publicly.", "verified", ["D4"], make="York")
    return b


def t_chiller_ac():
    b = Builder("chiller-air-cooled", "Air-cooled chiller", ["chiller_air_cooled"],
                "Air-cooled scroll or screw chiller. AHRI rating point 95 F entering air; site conditions differ.")
    sec_job(b)
    sec_power(b)
    sec_control_power(b)
    sec_chw(b)
    sec_chiller_circuit(b, condenser="air")
    sec_chiller_compressor(b)
    sec_motor(b, "cfm", "Condenser fan", belt_possible=False, group="Condenser", repeat={"label": "Condenser fan", "group": "cond_fan", "min": 1, "max": 12})
    f = [b.f("cca_coil_ok", "Condenser coils clean, fins straight, no recirculation", "passfail", modes=TC,
             target=info("AHRI 550/590 air-cooled rating: 95 F entering dry bulb.", "verified", ["D1"])),
         b.f("cca_cleaned", "Coils cleaned this visit", "boolean", modes=[C])]
    b.sec("cond_coil", "Condenser coils", [C, T], f, group="Condenser")
    sec_motor(b, "chwp", "Chilled water pump", belt_possible=False, group="Pumps", repeat={"label": "CHW pump", "group": "chw_pump", "min": 1, "max": 4})
    sec_chiller_maint(b)
    sec_findings(b)
    ki_compressor(b); ki_a2l(b)
    return b


def t_crac():
    b = Builder("crac-crah", "Computer room air conditioner / air handler (CRAC / CRAH)", ["crac", "crah"],
                "Data room cooling: DX CRAC (air- or water/glycol-cooled) or chilled water CRAH. IT inlet envelope per ASHRAE TC 9.9.")
    b.add_asset("crac_cooling", label="Cooling type", type="choice", choices=CH(("dx_air", "DX, air-cooled condenser"), ("dx_glycol", "DX, water / glycol-cooled"), ("chw", "Chilled water (CRAH)")))
    dx = isin("asset:crac_cooling", ["dx_air", "dx_glycol"])
    sec_job(b)
    sec_power(b)
    sec_control_power(b)
    sec_crac_room(b)
    sec_static(b, layout="packaged")
    circ = sec_dx_circuit(b, app="ac")
    add_show_if(b, circ + ["compressor"], dx)
    add_show_if(b, ["circ_condenser"], eq("asset:crac_cooling", "dx_air"))
    sec_compressor(b)
    add_show_if(b, ["compressor"], dx)
    sec_crah_chw(b)
    sec_crac_fluid(b)
    sec_motor(b, "efm", "Evaporator fan", belt_possible=True, group="Fans", repeat={"label": "Fan", "group": "evap_fan", "min": 1, "max": 6})
    sec_crac_humid(b)
    sec_filters(b)
    sec_drain(b, draw_through=False)
    sec_findings(b)
    b.issue("ki_crac_altitude", "ASHRAE allowable envelope at altitude",
            "ASHRAE TC 9.9 derates the allowable upper dry-bulb limit with altitude; at about 5,000 ft it may apply. The derating rule was not verified here; check the Thermal Guidelines book.", "unverified", ["B11a"])
    b.issue("ki_crac_pm", "Use the unit's own PM checklist",
            "Liebert / Stulz user manuals carry a Preventive Maintenance Checklist (e.g. Liebert DataMate guide section 11). Those unit-specific items were not retrieved.", "secondary", ["B11b"], make="Vertiv")
    ki_compressor(b); ki_a2l(b)
    return b


def t_ahu():
    b = Builder("ahu", "Air handling unit (chilled / hot water)", ["ahu"],
                "Central air handler with chilled water and hot water (or preheat) coils, supply and optional return / exhaust fans, economizer dampers. DX air handlers use the split template.")
    sec_job(b)
    sec_power(b)
    sec_control_power(b)
    sec_static(b, layout="packaged")
    sec_motor(b, "sfm", "Supply fan")
    sec_motor(b, "rfm", "Return / exhaust fan", modes=[C, T])
    sec_ahu_coils(b)
    sec_ahu_controls(b)
    sec_economizer(b)
    sec_filters(b)
    sec_drain(b, draw_through=True)
    sec_findings(b)
    return b


def t_refrig():
    b = Builder("refrigeration-walkin-reachin", "Commercial refrigeration: walk-in / reach-in", ["walk_in", "reach_in"],
                "Cooler or freezer with a condensing unit (hermetic, scroll or semi-hermetic). Refrigerant readings follow the Emerson 2018ECT-3 layout including box temperature, TD and sump temperature.")
    sec_job(b)
    sec_power(b)
    sec_control_power(b)
    sec_box(b)
    sec_dx_circuit(b, app="refrig")
    sec_compressor(b, refrig=True, semi_hermetic=True)
    sec_motor(b, "cfm", "Condenser fan", belt_possible=False, group="Condenser", repeat={"label": "Condenser fan", "group": "cond_fan", "min": 1, "max": 4})
    sec_motor(b, "efm", "Evaporator fan", belt_possible=False, group="Evaporator", repeat={"label": "Evaporator fan", "group": "evap_fan", "min": 1, "max": 6})
    sec_defrost(b)
    sec_head_pressure(b)
    sec_findings(b)
    b.issue("ki_lvcm_term", "Heatcraft LVCM defrost termination conflict",
            "Heatcraft H-IM-UC-0626 lists LVCM factory termination as 80 F in one table and 50 F in another. Use the nameplate or the controller setting.", "conflicting", ["D11"], make="Heatcraft", models=["LVCM*"])
    b.issue("ki_min_suction_sh", "Compressor minimum suction superheat",
            "Some systems need at least 20 F suction superheat at the compressor (Heatcraft note); the compressor maker's minimum overrides evaporator superheat targets.", "secondary", ["D9", "D10"])
    b.issue("ki_epa_refrig", "Leak-rate rules for commercial refrigeration",
            "AIM Act 40 CFR 84.106 (15 lb+ HFC, from Jan 1, 2026) and Section 608 (50 lb+ ODS): commercial refrigeration threshold 20% annual leak rate; repair within 30 days.", "verified", ["D13"])
    ki_compressor(b)
    return b


def t_vfd():
    b = Builder("vfd", "Variable frequency drive", ["vfd"],
                "HVAC fan / pump drive and its motor. Values verified against ABB ACH580 / ACS580 documents; other drives: use their manuals.")
    sec_job(b)
    sec_power(b, title="Drive input power", vfd=True)
    sec_control_power(b, vdc=True)
    sec_drive(b)
    sec_vfd_motor(b)
    sec_drive_maint(b)
    sec_findings(b)
    b.issue("ki_abb_wait", "ABB: 5-minute discharge wait",
            "After disconnecting input power wait 5 minutes, then verify with a meter of at least 1 Mohm impedance that L1, L2, L3 and UDC+, UDC- to PE are near 0 V. Treat externally supplied relay-output circuits as live.", "verified", ["E4"], make="ABB")
    b.issue("ki_abb_no_megger", "ABB: never insulation-test the drive",
            "Do not do insulation or voltage withstand tests on the drive; disconnect the motor cable first.", "verified", ["E5"], make="ABB")
    b.issue("ki_abb_imbalance", "ABB input voltage imbalance limit not verified",
            "The expected +/-3% figure was not confirmed; it is in the hardware manual's power network specification.", "unverified", ["E1c"], make="ABB")
    return b


TEMPLATES = [t_rtu_gas, t_rtu_hp, t_split, t_furnace, t_boiler_hw, t_boiler_steam, t_chiller_wc, t_chiller_ac, t_crac, t_ahu, t_refrig, t_vfd]

STATUS_ORDER = ["verified", "secondary", "training_sheet", "practice", "unverified", "conflicting"]


# =====================================================================
# Status summary, integrity checks, Markdown
# =====================================================================

def targets_of(fd):
    t = fd.get("target")
    if t is None:
        return []
    return t if isinstance(t, list) else [t]


def status_counts(t):
    c = {s: 0 for s in STATUS_ORDER}
    for fd in t["fields"]:
        for tg in targets_of(fd):
            c[tg["status"]] += 1
    r = {s: 0 for s in STATUS_ORDER}
    for ru in t["rules"]:
        r[ru["status"]] += 1
    return c, r


def make_status_note(t):
    c, r = status_counts(t)
    parts = ", ".join(f"{k} {v}" for k, v in c.items() if v)
    rparts = ", ".join(f"{k} {v}" for k, v in r.items() if v)
    return (f"Normal values by status: {parts}. Hints by status: {rparts}. "
            "'verified' = read in a manufacturer, standard or code document; 'secondary' = trade or quoted source; 'training_sheet' = Jake's training material; "
            "'practice' = general field practice with no single source; 'unverified' and 'conflicting' are shown with a warning and never raise an alert above 'watch'. "
            "Manufacturer-specific limits are examples only: the nameplate / IOM value governs.")


def check_template(t):
    errs = []
    try:
        jsonschema.validate(t, SCHEMA)
    except jsonschema.ValidationError as e:
        errs.append(f"schema: {e.message} at {list(e.absolute_path)}")
    fids = {f["id"] for f in t["fields"]}
    akeys = {a["key"] for a in t["asset_fields"]}

    def name_ok(n):
        if n.startswith("asset:"):
            return n[6:] in akeys
        if n.startswith("setting:"):
            return n[8:] in SETTINGS
        return n in fids

    def arg_ok(a):
        if isinstance(a, (int, float)):
            return True
        if a in LITERALS:
            return True
        return all(name_ok(p) for alt in a.split("|") for p in alt.split("+"))

    def walk_cond(c, where):
        if c is None:
            return
        if "field" in c:
            if not name_ok(c["field"]):
                errs.append(f"{where}: condition field {c['field']} unknown")
        for k in ("all", "any"):
            for x in c.get(k, []):
                walk_cond(x, where)
        if "not" in c:
            walk_cond(c["not"], where)

    for fd in t["fields"]:
        w = f"field {fd['id']}"
        walk_cond(fd.get("show_if"), w)
        if "compute" in fd:
            for a in fd["compute"]["args"]:
                if not arg_ok(a):
                    errs.append(f"{w}: compute arg {a} unknown")
        if fd.get("auto_from") and any(a not in fids for a in fd["auto_from"].split("|")):
            errs.append(f"{w}: auto_from {fd['auto_from']} unknown")
        if fd.get("asset_link") and fd["asset_link"] not in akeys:
            errs.append(f"{w}: asset_link {fd['asset_link']} missing from asset_fields")
        for tg in targets_of(fd):
            walk_cond(tg.get("when"), w)
            for k in ("relative_to", "min_from", "max_from"):
                if tg.get(k) and not name_ok(tg[k]):
                    errs.append(f"{w}: {k} {tg[k]} unknown")
    for s in t["sections"]:
        walk_cond(s.get("show_if"), f"section {s['id']}")
        if s.get("repeat") and s["repeat"].get("count_from_asset") and s["repeat"]["count_from_asset"] not in akeys:
            errs.append(f"section {s['id']}: count_from_asset unknown")
    for ru in t["rules"]:
        walk_cond(ru["when"], f"rule {ru['id']}")
    for ki in t["known_issues"]:
        walk_cond((ki.get("applies_to") or {}).get("condition"), f"issue {ki['id']}")
    for pt in t["pattern_tables"]:
        for col in pt["columns"]:
            if col["field"] not in fids:
                errs.append(f"pattern {pt['id']}: column {col['field']} unknown")
    for r in t["references"]:
        if r not in REFS:
            errs.append(f"reference {r} not in references.json")
    ids = [x["id"] for x in t["rules"]]
    if len(ids) != len(set(ids)):
        errs.append("duplicate rule ids")
    ids = [x["id"] for x in t["sections"]]
    if len(ids) != len(set(ids)):
        errs.append("duplicate section ids")
    return errs


def md_escape(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


OPS = {"eq": "=", "ne": "!=", "gt": ">", "gte": ">=", "lt": "<", "lte": "<=", "in": "is one of", "not_in": "is not one of",
       "empty": "is empty", "not_empty": "is filled", "out_of_target": "is outside its normal value", "above_target": "is above its normal value",
       "below_target": "is below its normal value", "in_target": "is within its normal value"}


def cond_text(c, labels):
    if c is None:
        return ""
    if "all" in c:
        return "(" + " and ".join(cond_text(x, labels) for x in c["all"]) + ")"
    if "any" in c:
        return "(" + " or ".join(cond_text(x, labels) for x in c["any"]) + ")"
    if "not" in c:
        return "not " + cond_text(c["not"], labels)
    n = c["field"]
    nm = labels.get(n, n.replace("asset:", "asset ").replace("_", " "))
    v = c.get("value")
    if isinstance(v, list):
        v = ", ".join(str(x) for x in v)
    return f"{nm} {OPS[c['op']]}" + (f" {v}" if v is not None and c["op"] not in ("empty", "not_empty") else "")


def target_text(fd, labels):
    out = []
    for tg in targets_of(fd):
        s = ""
        if tg.get("when"):
            s += f"*If {cond_text(tg['when'], labels)}:* "
        s += tg["text"]
        if tg.get("examples"):
            s += " Examples: " + "; ".join(e["text"] for e in tg["examples"]) + "."
        out.append((s, ", ".join(tg.get("refs", [])), tg["status"]))
    return out


def render_md(t):
    labels = {f["id"]: f["label"] for f in t["fields"]}
    labels.update({"asset:" + a["key"]: "asset " + a["label"].lower() for a in t["asset_fields"]})
    fmap = {f["id"]: f for f in t["fields"]}
    mode_title = {m["id"]: m["title"] for m in t["modes"]}
    L = [f"# {t['title']}", "", t.get("description", ""), "",
         f"Template `{t['id']}` v{t['version']} · equipment types: {', '.join(t['equipment_types'])} · generated from `{os.path.basename(t['id'])}.json` (the JSON is the source of truth).", "",
         f"**Status:** {t['status_note']}", "", "## Modes", "", "| Mode | Sections shown |", "|---|---|"]
    for m in t["modes"]:
        L.append(f"| {m['title']} | " + ", ".join(s["title"] for s in t["sections"] if m["id"] in s["modes"]) + " |")
    L += ["", "Field-level modes narrow a section: a field marked T only shows in Troubleshooting. T = Troubleshooting, C = Comprehensive, O = Operational.", ""]
    abbr = {"troubleshooting": "T", "comprehensive": "C", "operational": "O"}
    for s in t["sections"]:
        L.append(f"## {s['title']}")
        meta = ["Modes: " + ", ".join(mode_title[m] for m in s["modes"])]
        if s.get("repeat"):
            meta.append(f"Repeats per {s['repeat']['label'].lower()} (group `{s['repeat']['group']}`)")
        if s.get("show_if"):
            meta.append("Shown if " + cond_text(s["show_if"], labels))
        L += ["", " · ".join(meta), ""]
        if s.get("description"):
            L += [s["description"], ""]
        L += ["| Field | Unit | Modes | Normal value / target | Source | Status |", "|---|---|---|---|---|---|"]
        for fid in s["fields"]:
            fd = fmap[fid]
            name = fd["label"]
            if fd["type"] == "computed":
                name += f" *(calc: {fd['compute']['fn']}({', '.join(str(a) for a in fd['compute']['args'])}))*"
            elif fd["type"] in ("choice", "multichoice"):
                name += " *(" + " / ".join(c["label"] for c in fd["choices"]) + ")*"
            elif fd["type"] in ("passfail", "boolean"):
                name += f" *({'pass/fail' if fd['type'] == 'passfail' else 'yes/no'})*"
            if fd.get("show_if"):
                name += f" — shown if {cond_text(fd['show_if'], labels)}"
            modes = "".join(abbr[m] for m in (fd.get("modes") or s["modes"]))
            tts = target_text(fd, labels)
            extra = []
            if fd.get("help"):
                extra.append("How: " + fd["help"])
            if fd.get("safety"):
                extra.append("**Safety:** " + fd["safety"])
            if not tts:
                tt, src, st = " ".join(extra), ", ".join(fd.get("source_refs", [])), ""
                L.append(f"| {md_escape(name)} | {md_escape(fd.get('unit', ''))} | {modes} | {md_escape(tt)} | {src} | {st} |")
            else:
                for i, (tt, src, st) in enumerate(tts):
                    if i == 0 and extra:
                        tt = tt + " " + " ".join(extra)
                    L.append(f"| {md_escape(name) if i == 0 else '″'} | {md_escape(fd.get('unit', '')) if i == 0 else ''} | {modes if i == 0 else ''} | {md_escape(tt)} | {src} | {st} |")
        L.append("")
    if t["rules"]:
        L += ["## Troubleshooting hints", "", "Shown as 'what to check next', ranked; never a diagnosis.", ""]
        for r in t["rules"]:
            L.append(f"- **{r['title']}** ({r['status']}{'; ' + ', '.join(r['refs']) if r.get('refs') else ''}). When {cond_text(r['when'], labels)}.")
            if r.get("suggest_checks"):
                L.append("  Check: " + "; ".join(r["suggest_checks"]) + ".")
            if r.get("possible_causes"):
                L.append("  Possible causes: " + "; ".join(r["possible_causes"]) + ".")
            if r.get("notes"):
                L.append("  Note: " + r["notes"])
        L.append("")
    for pt in t["pattern_tables"]:
        L += [f"## {pt['title']}", "", pt.get("notes", ""), "", "| Condition | " + " | ".join(c["label"] for c in pt["columns"]) + " | Status | Notes |",
              "|---|" + "---|" * len(pt["columns"]) + "---|---|"]
        for row in pt["rows"]:
            L.append(f"| {row['label']} | " + " | ".join(row["cells"].get(c["field"], "") for c in pt["columns"]) + f" | {row.get('status', '')} | {md_escape(row.get('notes', ''))} |")
        L.append("")
    if t["known_issues"]:
        L += ["## Known issues and manufacturer notes", ""]
        for k in t["known_issues"]:
            ap = k.get("applies_to") or {}
            who = " ".join(x for x in [ap.get("make", ""), ", ".join(ap.get("models", []))] if x)
            if ap.get("condition"):
                who = (who + " " if who else "") + "when " + cond_text(ap["condition"], labels)
            L.append(f"- **{k['title']}**{' (' + who + ')' if who else ''}: {k['text']} *[{k['status']}; {', '.join(k.get('refs', []))}]*")
        L.append("")
    L += ["## Asset (nameplate) fields used", "", "| Key | Label | Unit |", "|---|---|---|"]
    for a in t["asset_fields"]:
        L.append(f"| {a['key']} | {md_escape(a['label'])} | {a.get('unit', '')} |")
    L += ["", "## References", ""]
    for rid in t["references"]:
        r = REFS[rid]
        src = r["sources"][0] if r.get("sources") else {}
        url = src.get("url", "")
        L.append(f"- **{rid}** ({r['status']}): {r['topic']}." + (f" {src.get('title', '')}, {src.get('publisher', '')}." if src else "") + (f" <{url}>" if url else ""))
    L.append("")
    return "\n".join(L)


def main():
    os.makedirs(OUT, exist_ok=True)
    index = []
    all_errs = {}
    for fn in TEMPLATES:
        b = fn()
        t = b.finish("")
        # drop nulls for optional top-level keys
        for k in ("extends", "manufacturer"):
            if t.get(k) is None:
                t.pop(k, None)
        t["status_note"] = make_status_note(t)
        errs = check_template(t)
        if errs:
            all_errs[t["id"]] = errs
        p = os.path.join(OUT, t["id"] + ".json")
        with open(p, "w") as fh:
            json.dump(t, fh, indent=1, ensure_ascii=False)
        with open(os.path.join(OUT, t["id"] + ".md"), "w") as fh:
            fh.write(render_md(t))
        c, r = status_counts(t)
        index.append({"id": t["id"], "version": t["version"], "title": t["title"], "equipment_types": t["equipment_types"],
                      "file": t["id"] + ".json", "readable": t["id"] + ".md", "fields": len(t["fields"]), "sections": len(t["sections"]),
                      "rules": len(t["rules"]), "target_status_counts": c})
    with open(os.path.join(OUT, "index.json"), "w") as fh:
        json.dump({"format": "fieldapp.template_index", "schema_version": "1.0.0", "templates": index}, fh, indent=1)
    for i in index:
        print(f"{i['id']:32s} sections {i['sections']:3d} fields {i['fields']:4d} rules {i['rules']:3d}  {i['target_status_counts']}")
    if all_errs:
        print("\nERRORS")
        for k, v in all_errs.items():
            for e in v:
                print(" ", k, "->", e)
        sys.exit(1)
    print("\nAll templates valid; all fields, asset keys and reference ids resolve.")


if __name__ == "__main__":
    main()
