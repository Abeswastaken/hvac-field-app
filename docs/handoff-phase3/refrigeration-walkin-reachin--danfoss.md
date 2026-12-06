# Danfoss add-on: Commercial refrigeration: walk-in / reach-in

Overlay `refrigeration-walkin-reachin--danfoss` v2.0.0, extends `refrigeration-walkin-reachin@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

Danfoss add-on for Commercial refrigeration: walk-in / reach-in: 5 entries read in Danfoss documents (5 verified). Known issues apply only to the models named in their scope. Phase 3: matched on the condensing unit's make.

**Matches make:** Danfoss (also: Danfoss Climate Solutions).

**Unit:** Condensing unit (component `condensing_unit`). Make from condensing_unit.make; model from condensing_unit.model; controller from controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Asset keys read:** make from condensing_unit.make; model from condensing_unit.model.

**Controllers with entries:** ERC 11x / ETC; EET.

**Scope:** Families the research looked at for Danfoss: MP 54 / MP 55 / MP 55A oil differential pressure switches; NTC sensors for ETC/ERC controllers (NTC 5K); NTC 10K sensor for EET controllers. Each entry carries its own model scope; an entry applies only to the models its source covers.

## Coverage

- **sourced:** This overlay: 5 items from 5 document(s): 3 tables, 2 setpoints, specs, parameters and notes.
- **sourced:** All Danfoss research (refrigeration-walkin-reachin): MP 54/55/55A oil differential switch settings (differential, release times, restart delay) from two data sheet editions; NTC 5K (ERC/ETC) and NTC 10K (EET) rated resistances at 0 and 25 C.
- **missing:** All Danfoss research (refrigeration-walkin-reachin): AK-CC 550 / AK-CC55, ERC 111/112/113, EKC 202/204 alarm codes and default parameters; AKS 11/AKS 12 Pt1000 and EKS 211 NTC resistance tables; AKS 32R output; ETS/EEV notes. Not researched: the session's shared web-search budget was exhausted before Danfoss controller manuals could be located, and danfoss.com product pages returned a client error. Full NTC resistance-vs-temperature tables are not in the two NTC data sheets read (only 0 C and 25 C values).
- **blocked:** All Danfoss research (refrigeration-walkin-reachin): https://www.danfoss.com/en/products/dcs/sensors-and-transmitters/temperature-sensors/ (client_error).

Documents read:
- Differential pressure switch, Type MP 54, 55 and 55A (data sheet), AI211986438834en-000901, 000901, 2021.02, assets.danfoss.com <https://assets.danfoss.com/documents/162736/AI211986438834en-001001.pdf>
- Differential pressure switch, MP54 / MP55 / MP55A (data sheet), AI545031222570en-000101, 000101, 2025.12, assets.danfoss.com <https://assets.danfoss.com/documents/latest/561042/AI545031222570en-000101.pdf>
- Assembly instructions, Bock oil pressure safety switch kits (MP54/MP55/MP55A), AN45143978771501-000201, 2023.06, assets.danfoss.com <https://assets.danfoss.com/documents/284691/AN45143978771501-000201.pdf>
- NTC type temperature sensors for ETC & ERC controllers (data sheet), AI201386422506en-000601, September 2020, assets.danfoss.com <https://assets.danfoss.com/documents/151268/AI201386422506en-000601.pdf>
- Temperature sensor, Type NTC 10K (data sheet), AI409938680599en-000201, 2023.09, assets.danfoss.com <https://assets.danfoss.com/documents/latest/317459/AI409938680599en-000201.pdf>

## Tables

### MP 54 fixed oil differential 0.65 bar (one code 0.9 bar); release time 0/45/60/90/120 s by code

Kind specs. Scope: models MP54*; MP 54 oil differential pressure switch. models as printed: MP 54*. Source scope: Danfoss MP 54 per data sheets AI211986438834en (2021.02) and AI545031222570en (2025.12). The required setting for a given compressor comes from the compressor maker.. Status verified. Source P2-REFR-DF-001, Table 3.

| Differential (bar) | LP operating range (bar) | Release time (s) | Code |
|---|---|---|---|
| 0.65 | -1 to 12 | 0 (no timer) | 060B029791 |
| 0.65 | -1 to 12 | 45 | 060B016691 |
| 0.9 | -1 to 12 | 60 | 060B016791 |
| 0.65 | -1 to 12 | 90 | 060B016891 |
| 0.65 | -1 to 12 | 120 | 060B016991 |

Converted: 0.65 bar = 9.4 psi, 0.9 bar = 13.1 psi. Rows from the 2021 sheet; 2025 sheet confirms 0.65 fixed / 0.9 for one code and the same release-time options. Bock kit 097B81139 = MP54 at 0.65 bar. Value as printed: 0.65 bar fixed (060B016791: 0.9 bar); release 45/60/90/120 s, or 0 = no timer.

### Danfoss ERC/ETC NTC 5K sensor: 16,330 ohm at 32 F (0 C), 5,000 ohm at 77 F (25 C)

Kind specs. Scope: NTC 5K sensors for ETC/ERC. Source scope: Danfoss NTC sensors for ETC and ERC controller range (ERC 11x named). Silicone NTC 100K sensors (heating) are 346.9 kohm at 0 C / 100.0 kohm at 25 C - do not mix.. Status verified. Source P2-REFR-DF-004, Technical data.

| Temp (F) | Resistance (ohm) |
|---|---|
| 32 | 16330 |
| 77 | 5000 |

Two points only, not a full table; read twice, consistent. Converted C to F. Value as printed: PVC standard +/-2% at 0 C; TPE precision +/-1% at 0 C.

### Danfoss NTC 10K (EET controllers): 32,654 ohm at 32 F (0 C), 10,000 ohm at 77 F (25 C), B25/100 = 3980 K

Kind specs. Scope: NTC 10K sensor for EET. Source scope: Danfoss NTC 10K sensor for EET controllers only.. Status verified. Source P2-REFR-DF-005, Technical data.

| Temp (F) | Resistance (ohm) |
|---|---|
| 32 | 32654 |
| 77 | 10000 |

Two points only; read twice, consistent. Converted C to F. Value as printed: +/-2% at 0 C; beta 3980 K +/-1.5%; -40 to 80 C.

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| spec | MP 55/55A adjustable oil differential 0.3-4.5 bar; release time 0/45/60/90/120 s; contact differential max 0.2 bar | 0.3-4.5 bar adjustable; Bock kit 097B81140 set at 0.3 bar | models MP55*; MP 55 / MP 55A oil differential pressure switch. models as printed: MP 55*. Source scope: Danfoss MP 55 / MP 55A (MP 55A for R717). Setting per compressor maker; Bock kit value applies to Bock compressors only. | verified | P2-REFR-DF-002, Tables 2-4 |
| note | After an MP oil safety trip, restart only after about 2 minutes; with the operational light out, compressor should not run longer than release time |  | models MP54*, MP55*; MP 54 / MP 55 oil differential pressure switch. Source scope: Danfoss MP 54/55/55A. | verified | P2-REFR-DF-003, Function description |

