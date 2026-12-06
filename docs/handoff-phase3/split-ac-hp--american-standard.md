# American Standard add-on (outdoor unit): Split system air conditioner / heat pump

Overlay `split-ac-hp--american-standard` v2.0.0, extends `split-ac-hp@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

American Standard add-on for Split system air conditioner / heat pump: 1 entries read in American Standard documents (1 verified). Known issues apply only to the models named in their scope. Phase 3: applies when the outdoor unit's make is American Standard; entries scoped by model are compared with the outdoor unit's model.

**Matches make:** American Standard (also: American Standard Heating & Air Conditioning, American Standard Heating and Air Conditioning).

**Unit:** Outdoor unit (component `outdoor`). Make from outdoor.make; model from outdoor.model; controller from outdoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Asset keys read:** make from outdoor.make; model from outdoor.model.

**Controllers with entries:** Defrost coil sensor (CBS).

**Scope:** Families the research looked at for American Standard: Shared Trane/American Standard documents. Each entry carries its own model scope; an entry applies only to the models its source covers. The Trane overlay can be added by hand; its items keep Trane's model scope. Phase 3: this file holds the outdoor unit (condenser / heat pump) entries; gas furnace entries (from furnace-gas--american-standard) are in split-ac-hp--american-standard-furnace.

## Coverage

- **sourced:** This overlay: 1 items from 1 document(s): 1 known issues.
- **sourced:** All American Standard research (split-ac-hp, furnace-gas): Shared-document items copied as AMS-001..004: UD2/DD2 (model first letter A or T) gas pressures/timing and LED codes; S9X1/S9X2/S9B1 pressures, orifices, high-altitude rules; coil sensor relocation kit KIT19795 (names American Standard and RunTru/Tyler (Ameristar)). Furnace derate rule TRN-034 (conflicting) applies to these shared furnace docs too. S9V2 documents reference both brand websites but list only S9V2 model numbers.
- **missing:** All American Standard research (split-ac-hp, furnace-gas): No American Standard-branded heat pump or AC installer guide was found/read (4A6H/4A7A equivalents of 4TWR/4TTR not checked; the Trane 4TWR4/4TWR5/4TWA4 guides do not mention American Standard). Ameristar-specific documents not found. American Standard Silver/Gold/Platinum furnace E-code tables not captured (same truncation as Trane S9V2).
- **blocked:** All American Standard research (split-ac-hp, furnace-gas): Same PDF truncation as Trane entry; search budget exhausted before American Standard-specific documents could be located.

Documents read:
- Defrost Coil Sensor Kit Installer's Guide (KIT19795), 18-HH40D1-1A-EN, 2022-03-28, elibrary.tranetechnologies.com <https://elibrary.tranetechnologies.com/public/residential-hvac/Literature/Installation/18-HH40D1-1A-EN_03282022.pdf>

## Known issues (only on the models named)

### Ice banding or short defrost: relocate coil sensor to coldest circuit (KIT19795, 3/8 in. clip)

- **Applies to:** 18-HH40D1-1A-EN Defrost Coil Sensor Kit KIT19795, 'used on all HP models except Side Discharge models'. Known on the models listed in the source; not documented for other American Standard models in the documents read.
- **What:** Normal variation in feeding of outdoor refrigerant circuits can show as frost banding / short defrost Read twice. Same content as TRN-050 (shared Trane/American Standard document). Models as printed: American Standard and RunTru/Tyler (Ameristar) heat pumps except side discharge.
- **Checks:** 1) First verify refrigerant charge, indoor airflow and air circulation around outdoor unit 2) Measure inlet temperature of each outdoor circuit; move CBS to the coldest circuit with the 3/8 in. clip 3) Run heating and watch each circuit; if banding/short defrost persists, move to another circuit and repeat 4) Side discharge models: contact distributor
- **Status:** verified. **Source:** P2-TRAN-AMS-004, whole document

