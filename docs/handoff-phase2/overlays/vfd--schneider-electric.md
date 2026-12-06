# Schneider Electric add-on: Variable frequency drive

Overlay `vfd--schneider-electric` v1.0.0, extends `vfd@1.1.0`. Generated from tools/research by tools/build_overlays.py.

Schneider Electric add-on for Variable frequency drive: 13 entries read in Schneider Electric documents (12 verified, 1 secondary). Known issues apply only to the models named in their scope.

**Matches make:** Schneider Electric (also: Square D, Schneider, Altivar).

**Asset keys read:** make from drive_make then make; model from drive_model then model.

**Scope:** Families the research looked at for Schneider Electric: Altivar 212; Altivar Process ATV630/650; Altivar 320. Each entry carries its own model scope; an entry applies only to the models its source covers.

## Coverage

- **sourced:** This overlay: 13 items from 3 document(s): 1 manufacturer checks, 12 setpoints, specs, parameters and notes.
- **sourced:** All Schneider Electric research (vfd): ATV212: supply voltage, nominal switching frequency by rating and 6-16 kHz range, 50 m (164 ft) motor cable output-filter rule, 40 C ambient rating, charging LED caution, Quick Menu parameters ACC/dEC/LL/UL with factory settings. ATV630/650: supply voltage tolerance, switching frequency ranges and rated values by frame, ambient and altitude derating.
- **missing:** All Schneider Electric research (vfd): All ATV212 and ATV630 fault codes (ATV212 programming manual chapter 15 starts p. 179, beyond the extraction cut; ATV600 programming manual not reached); ATV212 motor nameplate/thermal parameters (uL, uLu, F415, tHr1 etc.); maintenance intervals (ATV212 chapter 6 p. 75 and ATV630 p. 237 beyond the cut); imbalance and frequency tolerance; ATV630 cable length (p. 158 beyond cut); ATV320 entirely.
- **blocked:** All Schneider Electric research (vfd): download.se.com PDFs are cut at about 90k extracted characters; web search budget for the session ran out before smaller Schneider fault-code documents could be located.

Documents read:
- Altivar 212 Variable speed drives, Installation manual, S1A53832, 02/2026, 2026-02, download.se.com <https://download.se.com/files?p_Doc_Ref=S1A53832>
- Altivar 212 Variable speed drives, Programming Manual, S1A53838, 06/2025, 2025-06, download.se.com <https://download.se.com/files?p_Doc_Ref=S1A53838>
- Altivar Process ATV630 ATV650 Installation Manual, EAV64301.13, 06/2025, 2025-06, download.se.com <https://download.se.com/files?p_Doc_Ref=EAV64301>

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| spec | Supply voltage (ATV212) | 3-phase 200...240 V or 380...480 V, 50/60 Hz | models ATV212*; Altivar 212 (ATV212H IP21 / ATV212W IP55, 0.75-75 kW). Source scope: Installation manual S1A53832 (02/2026); other ATV212 revisions not checked. | verified | P2-VFD-SE-001, p. 37, Electrical data |
| setpoint | Nominal switching frequency by rating (ATV212) | 12 kHz up to HD15M3X / HD15N4 (and WD15M3X); 8 kHz HD18M3X-HD30M3X and HD18N4-HD75N4; 6 kHz HD22N4S; settable 6-16 kHz for all ratings | models ATV212*; Altivar 212 (ATV212H IP21 / ATV212W IP55, 0.75-75 kW). Source scope: Installation manual S1A53832 (02/2026); other ATV212 revisions not checked. | verified | P2-VFD-SE-002, pp. 37-38 |
| spec | Ambient rating (ATV212) | Ratings for continuous operation at 104 F (40 C) ambient; derating curves for 40/50/60 C above nominal switching frequency | models ATV212*; Altivar 212 (ATV212H IP21 / ATV212W IP55, 0.75-75 kW). Source scope: Installation manual S1A53832 (02/2026); other ATV212 revisions not checked. | verified | P2-VFD-SE-004, pp. 37, 43 |
| note | Charging LED does not prove absence of DC bus voltage (ATV212) | Do not use the charging LED as a dead test; verify absence of voltage per the manual's safety chapter. | models ATV212*; Altivar 212 (ATV212H IP21 / ATV212W IP55, 0.75-75 kW). Source scope: Installation manual S1A53832 (02/2026); other ATV212 revisions not checked. | verified | P2-VFD-SE-005, p. 52 |
| parameter | [Acceleration time 1] (parameter ACC) | Factory setting: According to drive rating; range 0.0 to 3200 s | models ATV212*; Altivar 212 (ATV212H IP21 / ATV212W IP55, 0.75-75 kW). Source scope: Programming manual S1A53838 (06/2025); ATV212 only. | verified | P2-VFD-SE-006, p. 60, Quick Menu |
| parameter | [Deceleration time 1] (parameter dEC) | Factory setting: According to drive rating; range 0.0 to 3200 s | models ATV212*; Altivar 212 (ATV212H IP21 / ATV212W IP55, 0.75-75 kW). Source scope: Programming manual S1A53838 (06/2025); ATV212 only. | verified | P2-VFD-SE-007, p. 60, Quick Menu |
| parameter | [Low limit frequency] (parameter LL) | Factory setting: 0.0 Hz; range 0.0 to [Upper limit freq] (UL) Hz | models ATV212*; Altivar 212 (ATV212H IP21 / ATV212W IP55, 0.75-75 kW). Source scope: Programming manual S1A53838 (06/2025); ATV212 only. | verified | P2-VFD-SE-008, p. 60, Quick Menu |
| parameter | [Upper limit freq] (parameter UL) | Factory setting: 50.0 Hz; range 0.5 to [Max frequency] (FH) Hz | models ATV212*; Altivar 212 (ATV212H IP21 / ATV212W IP55, 0.75-75 kW). Source scope: Programming manual S1A53838 (06/2025); ATV212 only. | verified | P2-VFD-SE-009, p. 60, Quick Menu |
| parameter | [Auto ramp] (parameter AU1) | Factory setting: 1 (layout ambiguous in extraction); range 0 Disabled / 1 Enable / 2 ACC only | models ATV212*; Altivar 212 (ATV212H IP21 / ATV212W IP55, 0.75-75 kW). Source scope: Programming manual S1A53838 (06/2025); ATV212 only. | secondary | P2-VFD-SE-010, p. 60, Quick Menu |
| spec | Supply voltage and tolerance (ATV630/650) | 200 (-15%)...240 V (+10%) or 380 (-15%)...480 V (+10%), 50/60 Hz | models ATV630*, ATV650*; Altivar Process ATV630 / ATV650. Source scope: Installation manual EAV64301.13 (06/2025); validity note also lists ATV660/680/6A0/6B0/6L0, not checked separately. | verified | P2-VFD-SE-011, pp. 41, 73-74 |
| setpoint | Switching frequency range and rated value (ATV630/650) | Frames 1-4: 2-12 kHz, rated 4 kHz; frames 5-6 (200-240 V) / 5-7 (380-480 V): 1-8 kHz, rated 2.5 kHz; IP55 A-B: 2-12 kHz rated 4 kHz, C: 1-8 kHz rated 2.5 kHz; floor-standing: 2-8 kHz rated 2.5 kHz | models ATV630*, ATV650*; Altivar Process ATV630 / ATV650. Source scope: Installation manual EAV64301.13 (06/2025); validity note also lists ATV660/680/6A0/6B0/6L0, not checked separately. | verified | P2-VFD-SE-012, pp. 73-79 |
| spec | Ambient and altitude (ATV630/650) | Wall-mount frames 1-6 (incl. 3S/3Y/5S/5Y): 5-122 F (-15 to 50 C) without derating, to 140 F (60 C) with derating; IP55 A-C: to 104 F (40 C) without derating; no derating to 1000 m (3300 ft), then 1% per 100 m | models ATV630*, ATV650*; Altivar Process ATV630 / ATV650. Source scope: Installation manual EAV64301.13 (06/2025); validity note also lists ATV660/680/6A0/6B0/6L0, not checked separately. | verified | P2-VFD-SE-013, pp. 40-41 |

## Checklist items added

### Schneider Electric: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **Motor cable over 50 m (164 ft): output filter required (ATV212)** (verified; P2-VFD-SE-003). Value: > 164 ft (50 m) motor cable: add output filters. Applies to: Altivar 212 (ATV212H IP21 / ATV212W IP55, 0.75-75 kW). Source scope: Installation manual S1A53832 (02/2026); other ATV212 revisions not checked. Source: p. 55.

