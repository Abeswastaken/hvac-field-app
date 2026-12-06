# Stulz add-on: Computer room air conditioner / air handler (CRAC / CRAH)

Overlay `crac-crah--stulz` v2.0.0, extends `crac-crah@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

Stulz add-on for Computer room air conditioner / air handler (CRAC / CRAH): 4 entries read in Stulz documents (4 verified). Known issues apply only to the models named in their scope. Phase 3: matched on the room unit's make and model (indoor.make / indoor.model).

**Matches make:** Stulz (also: STULZ Air Technology Systems).

**Unit:** CRAC / CRAH unit (component `indoor`). Make from indoor.make; model from indoor.model; controller from indoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Asset keys read:** make from indoor.make; model from indoor.model.

**Controllers with entries:** E2.

**Scope:** Families the research looked at for Stulz: CyberRow CW; CyberAir 3 / CyberAir 3PRO. Each entry carries its own model scope; an entry applies only to the models its source covers.

## Coverage

- **sourced:** This overlay: 4 items from 1 document(s): 4 setpoints, specs, parameters and notes.
- **sourced:** All Stulz research (crac-crah): CyberRow CW E2 start-up delays, alarm masking, dehum low-temp cut-out, alarm clear.
- **missing:** All Stulz research (crac-crah): E2 alarm list with meanings; E2 factory default temp/humidity setpoints and alarm limits; CyberAir 3/3PRO maintenance intervals; pressure switch settings; special checks; sensor tables; service bulletins.
- **blocked:** All Stulz research (crac-crah): stulz.com document links go to dam.stulz.com (robots_disallowed): E2 Series Microprocessor Controller IOM (pinCode=9YXGQsrXxdvR), CyberAir DX IOM (pinCode=jmVeaWZMAmiF), CyberAir CW IOM, CyberRow DX IOM. manualslib (IP blocked), manualshive (bot check), scribd copies not tried (not manufacturer-hosted, usually gated). manuals.online shows only single excerpt pages (TOC / sec. 1-2), no alarm or maintenance text. globalpwr.com CyberRow CW IOM truncated at p. 4-13 by the fetch tool.

Documents read:
- STULZ CyberRow Chilled Water Series Installation, Operation & Maintenance Manual (CRS-090-C, CRS-180-C), not shown, Dec. 2013 ((c)2012), globalpwr.com (distributor copy of Stulz IOM) <https://www.globalpwr.com/wp-content/uploads/cut-sheets/gps-stulz-cyberrow-cw-installation-op-maintenance.pdf>

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | E2 start-up sequence delays (CyberRow CW) | CW valve opens, 45 s before fans start; fans stage on 5 s apart; air proving switch polled 45 s after first fan starts | models CRS-090-C, CRS-180-C; CyberRow CW (in-row chilled water). Source scope: Document covers STULZ CyberRow CW CRS-090-C/CRS-180-C with E2 (Dec. 2013); other Stulz models and E2 versions not checked. | verified | P2-CRAC-STZ-001, p. 4-8 |
| setpoint | E2 temperature/humidity alarm masking after start-up (CyberRow CW) | 30 minutes | models CRS-090-C, CRS-180-C; CyberRow CW (in-row chilled water). Source scope: Document covers STULZ CyberRow CW CRS-090-C/CRS-180-C with E2 (Dec. 2013); other Stulz models and E2 versions not checked. | verified | P2-CRAC-STZ-002, p. 4-8 |
| setpoint | E2 dehumidification low temperature cut-out (CyberRow CW) | Temperature setpoint minus 4 F (default); cooling stops below it in dehum mode | models CRS-090-C, CRS-180-C; CyberRow CW (in-row chilled water). Source scope: Document covers STULZ CyberRow CW CRS-090-C/CRS-180-C with E2 (Dec. 2013); other Stulz models and E2 versions not checked. | verified | P2-CRAC-STZ-003, p. 4-13 |
| note | E2 alarm acknowledge/clear: press the alarm key (CyberRow CW) |  | models CRS-090-C, CRS-180-C; CyberRow CW (in-row chilled water). Source scope: Document covers STULZ CyberRow CW CRS-090-C/CRS-180-C with E2 (Dec. 2013); other Stulz models and E2 versions not checked. | verified | P2-CRAC-STZ-004, p. 4-9 |

