# Data Aire add-on: Computer room air conditioner / air handler (CRAC / CRAH)

Overlay `crac-crah--data-aire` v2.0.0, extends `crac-crah@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

Data Aire add-on for Computer room air conditioner / air handler (CRAC / CRAH): 1 entries read in Data Aire documents (1 secondary). Known issues apply only to the models named in their scope. Phase 3: matched on the room unit's make and model (indoor.make / indoor.model).

**Matches make:** Data Aire (also: DataAire, Data Aire Inc.).

**Unit:** CRAC / CRAH unit (component `indoor`). Make from indoor.make; model from indoor.model; controller from indoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Asset keys read:** make from indoor.make; model from indoor.model.

**Controllers with entries:** Mini dap4.

**Scope:** Families the research looked at for Data Aire: Mini dap4 controller units; gForce (DX/CW/GT/Ultra). Each entry carries its own model scope; an entry applies only to the models its source covers.

## Coverage

- **sourced:** This overlay: 1 items from 1 document(s): 1 tables.
- **sourced:** All Data Aire research (crac-crah): Mini dap4 factory setpoints (secondary).
- **missing:** All Data Aire research (crac-crah): dap4 / dap4 touch alarm list with meanings and checks; gForce maintenance intervals; pressure switch settings; sensor tables; service bulletins.
- **blocked:** All Data Aire research (crac-crah): dap4 IOM and gForce DX IOM found only on scribd (scribd.com/document/606406256/DAP4-IOM, /606406631/G-Force-DX-IOM; not manufacturer-hosted, not opened). manualshive (bot check), manualslib (IP blocked). manuals.online and manualmachine copies of dap4 touch / gForce GT show only TOC or navigation pages. Expanded dap4 Conversion Kit instructions (manualmachine) have no alarm/setpoint content.

Documents read:
- Data Aire Mini dap4 Installation, Operation & Maintenance Manual, not shown, not shown, manualmachine.com (manufacturer manual reproduced as text) <https://manualmachine.com/dataaire/minidap4/21610579-installation>

## Tables

### Mini dap4 factory setpoints (Menu B)

Kind setpoints. Scope: Data Aire (Mini dap4 controller). models as printed: Units with Mini dap4 controller. Source scope: Document covers the Mini dap4 controller only; full dap4 / dap4 touch (gForce, larger units) defaults not checked.. Status secondary. Source P2-CRAC-DA-001, p. 11, Menu B.

| Setting | Factory | Range |
|---|---|---|
| Temperature setpoint | 72.0 F | 65-85 F |
| Temperature deadband | 2.0 F | 1-5 F |
| Stage-to-stage | 0.3 F | 0.3-3.0 F |
| Humidity setpoint | 50% | 25-70% |
| Humidity deadband | 3% | 1-15% |
| Energy Saver setpoint | 50.0 F | 40.0-60.0 F |
| Energy Saver deadband | 1.0 F | 1.0-5.0 F |
| Energy Saver changeover | 2.0 F | 2.0-5.0 F |

Two reads agree on all values, but the fetch tool would not give a verbatim quote and the hosted copy has no revision/date, so marked secondary. Ranges from the second read only (first read gave the temperature range 65-85 F only). Value as printed: Temp 72.0 F, humidity 50% (factory).

