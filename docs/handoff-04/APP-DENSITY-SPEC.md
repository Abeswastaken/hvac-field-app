# App density spec: check screen and asset screen

Layout only. No data, ids, conditions, compute functions or engine behaviour change. Every field that shows today still shows, once, in template order, with its label as written. What changes is how much room each one takes.

Target: portrait phones 360 to 412 dp wide. All sizes are dp unless marked sp. "Content width" means screen width minus 24 (12 each side): 336 at 360 dp, 388 at 412 dp.

Files this touches (as supplied): `CheckScreen.kt` (FieldRow, AssetCard, the LazyColumn), `FieldInputs.kt` (NumberInput, ChipChoice, MultiChoice, FieldInfo dialog), `Common.kt` (CollapsibleHeader, SeverityChip, LabelValue). The asset editor screen and `StaticPressureStrip` were not in the files supplied; section 7.2 is a design for the asset screen, and the strip is left as it is.

Mock: `docs/app-density/` (section 12). Every value below is the value the mock is built from.

---

## 1. Result

Split system, Troubleshooting mode, single-phase condensing unit with gas furnace and TXV (191 visible fields, 115 of them readings). Readings fully visible in the list area with the list scrolled to each position:

| Scroll position | 412 × 915 before | after | 360 × 780 before | after |
|---|---|---|---|---|
| Top of list | 1 | 4 | 1 | 2 |
| Outdoor unit power (at disconnect) | 4 | 9 | 3 | 5 |
| Readings at compressor discharge | 5 | 11 | 4 | 10 |
| Compressor electrical | 4 | 12 | 3 | 9 |
| Average of the four | 3.5 | 9.0 | 2.75 | 6.5 |
| Whole list, in screens | 35.4 | 15.0 | 44.3 | 19.2 |

All inputs (readings plus choices, pass/fail, text and so on) at 412 × 915: 2, 4, 5, 5 before; 9, 11, 12, 16 after.

"Before" is an emulation of the supplied Kotlin sizes, not a device measurement (UNVERIFIED against a real phone). How the counts were made is in section 12.

---

## 2. Rules that hold everywhere

1. One field, one row (or one cell in a group, section 4). No field is hidden, merged into another or relabelled. Order is template order.
2. Label left, input right, on one row whenever the label fits in 3 lines beside the input. Otherwise the label goes on its own line(s) above the input.
3. Units are a suffix inside the input, never a separate column or label text.
4. Help, sources and long notes move into the info sheet (section 5.1). Safety text and flags stay on screen.
5. Every tap target is 48 dp or more, except the three listed in section 10.

---

## 3. Field rows

### 3.1 Common row

| Item | Value |
|---|---|
| Row horizontal padding | 12 |
| Row vertical padding | 4 top, 4 bottom |
| Row minimum height | 48 (4 + 40 slot + 4) |
| Divider | 1 dp hairline, colour #E4E2E6, full width under each row |
| Label | 14 sp Regular, line height 18 sp, colour onSurface, wraps |
| Gap label to input | 8 |
| Input slot | visual height 40, vertically centred in the row |
| Input touch area | the full row height (48 or more): a tap anywhere in the slot column focuses or toggles the input |
| Label width (side by side) | content width − slot width − 8 |
| Stacking rule | measure the label at that width with its trailing glyphs (info 16 dp, auto pill 40 dp, severity pill its width); more than 3 lines → stacked |
| Row height (side by side) | max(48, lines × 18 + 8) |
| Stacked row | padding 6 top, label full width (lines × 18), gap 8, input (right-aligned unless the type says full width), padding 4 bottom |

Measure with `rememberTextMeasurer()` inside `BoxWithConstraints`, using the label style and the width above, so the row picks side-by-side or stacked in one pass.

The label is a tap target for the info sheet on every row (section 5.1); the input is not affected by that tap.

### 3.2 Number and integer

| Item | Value |
|---|---|
| Component | `BasicTextField` with `OutlinedTextFieldDefaults.DecorationBox` (not `OutlinedTextField`, whose minimum height is 56 dp) |
| Visual height | 40 |
| Content padding | 8 horizontal, 0 vertical |
| Outline | 1 dp, colour outline (#79747E); 2 dp primary when focused; radius 4 |
| Value | 16 sp, right-aligned, single line, scrolls when longer than the box |
| Unit suffix | `suffix` slot, 12 sp, onSurfaceVariant, 4 dp gap after the value |
| Width by unit length | unit ≤ 3 characters: 104; 4 to 5: 120; 6 or more: 144. No unit: 104 |
| Keyboard | as today: `KeyboardType.Number`, same character filter (digits, `.`, `-`) |
| Minus sign | moved from the per-row ± button to the keyboard bar (3.13). The row no longer has a ± button |
| Empty | empty box, no placeholder text |

Width examples: F, V, A, psig → 104; in. w.c. → 144; ohm, uF → 104; Mohm → 120.

Integer uses the same row; only the keyboard filter differs, as today.

### 3.3 Computed

| Item | Value |
|---|---|
| Row minimum height | 40 (4 + 32 + 4). Trade-off, section 10 |
| Value box | same width as a number field with that unit; height 32; fill #EEF0F5; no outline; radius 4; padding 8 horizontal |
| Value | 16 sp Medium, right-aligned; unit 12 sp onSurfaceVariant after it |
| Empty | "—" in the box. The hint line "Calculated when its inputs are filled…" is removed from the row and becomes the first line of the info sheet |
| Sea-level chart value (saturation functions only, when shown today) | an 11 sp / 14 sp line "sea level 00.0" right-aligned directly under the box, onSurfaceVariant; row height becomes 54 |
| Tap | anywhere on the row opens the info sheet (it is not editable) |

The filled box and the outlined input look different on purpose: a tech sees at a glance what to type and what the app works out.

### 3.4 Pass / fail

| Item | Value |
|---|---|
| Control | segmented row of 3: Pass, Fail, N/A |
| Size | 3 × 52 = 156 wide, 40 visual, 48 touch (each segment is a 52 × 48 target) |
| Shape | 1 dp outline, outer radius 20, 1 dp separators |
| Text | 13 sp Medium, centred |
| Selected Pass | fill #2E7D32, white text |
| Selected Fail | fill #C62828, white text |
| Selected N/A | fill secondaryContainer (#D3E3FD) |
| Clear | tap the selected segment again → value null (as ChipChoice does today) |
| Fail note | only when value is fail and `f.failNote` is true (unchanged). A single-line text field, full content width, 40 visual inside a 48 tall box (4 above, 4 below), 1 dp outline #C62828, radius 4, placeholder `f.failNoteHint ?: "What failed? (optional)"`. It sits directly under the row, before the divider. The note is kept if the value changes back, as today |

### 3.5 Choice

Option widths are measured at 13 sp. Segment width = max(48, widest option text + 24).

1. Rule 1, beside the label: up to 3 options and segment width × n ≤ content width − 140 (so the label keeps at least 132 dp). Segmented control as in 3.4, every segment that width, selected fill secondaryContainer.
2. Rule 2, full width under the label: up to 3 options and segment width ≤ content width ÷ n. Label on its own line, segments share the full content width equally.
3. Rule 3, dropdown beside the label: everything else. Box 40 visual / 48 touch, 1 dp outline, radius 4, 14 sp value, ▾ at the right, width = min(0.6 × content width, max(160, widest option at 14 sp + 40)). Empty shows "Select" in onSurfaceVariant. Menu items 48 tall, 14 sp. When a value is set, the menu's first item is "Clear", which sets null (the chip version cleared on a second tap; a dropdown needs it spelled out).

Auto-filled choices: section 3.11.

### 3.6 Yes / no (boolean)

| Item | Value |
|---|---|
| Control | M3 `Switch`, as today; checked → true, unchecked → null (unchanged) |
| Visual | 52 × 32 (M3 default, UNVERIFIED), 48 touch |
| Word | "Yes" / "No" at 12 sp onSurfaceVariant, 24 wide, right-aligned, 8 dp left of the switch |
| Slot | 84 (24 + 8 + 52) |

### 3.7 Multichoice

| Item | Value |
|---|---|
| Layout | always stacked: label line(s), then a FlowRow of chips |
| Chip | `FilterChip`, 32 visual, 48 layout height (M3 default, see 11), minimum width 48, label 13 sp, horizontal padding 12 |
| Spacing | 4 horizontal, 0 vertical (the 48 layout height already gives 16 between chip rows) |

### 3.8 Text and date

| Item | Value |
|---|---|
| Label width | min(natural label width including the info glyph, 45 % of content width) |
| Field | fills the rest: content width − label width − 8; 40 visual, 48 touch; 14 sp; padding 8; outline as 3.2 |
| Stacked | when the label needs more than 3 lines at that width: label on its own line(s), field full width below |
| Date | same row, `KeyboardType.Text`, as today |

### 3.9 Long text

Always stacked. Label, then a field full content width, minimum height 64, 14 sp / 20 sp line, padding 8, grows with its text (minLines 2).

### 3.10 Photo

Label left; slot 112 holds an outlined "+ Add photo" button, 40 visual / 48 touch, 13 sp Medium, radius 20. Once there are photos, the existing PhotoStrip shows below the row, full width (its code was not supplied; unchanged).

### 3.11 Auto-filled fields (`auto_from`)

| State | What shows |
|---|---|
| Filled from readings (`eng.isAuto`) | pill "auto" after the label |
| Set by the tech | pill "manual" after the label |
| Empty | no pill |

Pill: 16 tall, 10 sp, 1 dp outline #79747E, radius 8, padding 0/5, 6 dp after the label text. It is not a tap target. The three hint sentences that sit under the row today move into the info sheet, word for word. Clearing works as today (second tap on the selected segment, or "Clear" in a dropdown) and returns the field to auto.

### 3.12 Fields linked to the asset (`asset_link`)

| State | What shows |
|---|---|
| Value comes from the asset | dashed 1 dp outline and a 12 sp link glyph at the start of the box |
| Typed value equals the asset value | normal outline |
| Typed value differs (and the field is not in a repeat, as today) | 2 dp outline #B8860B, and under the row a 48 tall text action "This check only · Also fix the asset (now X)", 13 sp Medium, primary. Tapping it does what the current TextButton does |

The hint "From the asset nameplate (rN). Type a value…" moves into the info sheet, with the revision number.

### 3.13 Keyboard bar (replaces the per-row ± button)

A bar docked on top of the soft keyboard while any number or integer field has focus: 48 tall, surface colour, 1 dp top divider. Keys, each 48 × 48 or wider:

| Key | Action |
|---|---|
| ± | same code as today's ± button; enabled only when the focused field's `negativeOk()` is true |
| ‹ | focus the previous visible input |
| › | focus the next visible input |
| Done | clear focus, hide the keyboard |

Place it in the Scaffold's bottom slot with `Modifier.imePadding()` so it rides on the keyboard. The bar is not in the static mock (no keyboard is drawn).

---

## 4. Number groups (phase sets, pairs such as in/out)

### 4.1 What it is

Two to four consecutive number fields that share the start of their label and their unit show as one row of compact cells under one caption. "Voltage L1-ground" and "Voltage L2-ground" become caption "Voltage" with cells "L1-ground" and "L2-ground". Each cell is still its own field: same id, same value, same flags, same info.

### 4.2 Rule

Run the rule on the visible fields of one section and one repeat instance, after conditions are applied, every time the visible list changes. Do not precompute it from the template: conditions decide which fields exist.

1. Candidates: starting at each field in turn, try runs of 4, then 3, then 2 consecutive visible fields. The first run that passes wins; carry on after the run (and its read-out, rule 7).
2. Every field in the run is type number or integer, and all have the same unit.
3. Split each label on spaces. Let P be the number of leading words that are identical in every label; P ≥ 1. Tails = the remaining words. Pass if every tail is 1 to 14 characters and the tails are all different. Caption = the P leading words.
4. Otherwise, on the remaining words, let S be the number of trailing words identical in every label; S ≥ 1. Middles = the words between. Pass if every middle is 1 to 14 characters, at most 2 words, and all different. Caption = the P leading words + the S trailing words. Example: "Voltage L1-L2 (running)", "Voltage L2-L3 (running)", "Voltage L1-L3 (running)" → caption "Voltage (running)", cells L1-L2, L2-L3, L1-L3.
5. Never cut a bracket: the caption and every tail must have balanced parentheses. Otherwise no group. (Stops "Condenser water entering (from tower)" / "… leaving (to tower)" from becoming caption "Condenser water tower)".)
6. Never split a phase set: if every tail is one capital letter and one digit (L1, T2), and the visible field just before the run or just after it is a number or integer with the same unit whose label starts with the caption, a space, a capital letter and a digit, no group. (In three-phase, "Compressor amps L1 (common on single phase)" cannot join L2 and L3, so all three stay as plain rows rather than one row plus a pair.)
7. Read-out: if the next visible field after the run is computed, and its compute arguments name at least 2 field ids, all of them in the run, it joins the group as its read-out (4.4). Argument ids: string arguments that do not start with `asset:`, `setting:` or `table:`, split on `+ - * /` and spaces.
8. Display only. Ids, order, values, conditions, severity and info are those of the member fields. Each cell's accessibility label is the member's full label and unit, for example "Voltage L1-ground, volts".

### 4.3 Layout

| Item | Value |
|---|---|
| Group padding | 2 top, 4 bottom, 12 sides; divider below |
| Cell | 54 tall: tail label 11 sp / 14 sp, onSurfaceVariant, one line, ellipsis, 2 dp inset; then the 40 visual input (3.2) at cell width |
| Cell touch | the whole 54 tall cell focuses its field |
| Gap between cells | 8 |
| Beside layout | 2 members, no read-out, and caption width = content width − (2 × number width + 8) − 8 is at least 96 and the caption fits in 2 lines there: caption left, two cells at the normal number width (3.2) right |
| Stacked layout | otherwise: caption line (minimum 24 tall: 14 sp / 18 sp text, 3 padding top and bottom), then the cells in one row, each (content width − 8 × (n − 1)) ÷ n wide |
| Caption | 14 sp; info glyph if any member has info; tapping it opens one info sheet with each member's details in order. Trade-off: 24 tall target, section 10 |
| Heights | beside 60; stacked 84; stacked with the read-out on its own line 102 |

Flags in a group:

* A member out of range: 2 dp outline in its severity colour on that cell; the worst severity pill after the caption; one band line per flagged member under the group, prefixed with its tail ("L2-ground: …").
* Safety text on a member: its strip goes above the group, members in order.
* Linked or auto members keep their own look (3.11, 3.12).

### 4.4 Read-out

The computed field from rule 7, shown on the caption line, right-aligned: its label at 12 sp onSurfaceVariant, then its value at 14 sp Medium with the unit. "—" when empty.

If caption width + 16 + 8 + read-out width is more than content width, the read-out goes on its own 18 tall line under the caption, right-aligned.

Out of range: the value turns the severity text colour (section 9) and the pill shows on the caption line. Tapping the read-out opens its info sheet.

### 4.5 Groups found

In the mock scenario (8 groups):

| Section | Caption | Cells | Read-out |
|---|---|---|---|
| Outdoor unit power (at disconnect) | Voltage | L1-ground, L2-ground | |
| Indoor unit power (furnace / air handler / fan coil) | Voltage | L1-ground, L2-ground | |
| Indoor air temperatures | Return air | dry bulb, wet bulb | |
| Indoor air temperatures | Supply air | dry bulb, wet bulb | |
| Readings at condenser (air-cooled) | Condenser air temperature | entering, leaving | |
| Readings at liquid line / expansion valve inlet | Temperature at drier | inlet, outlet | Temperature drop across drier |
| Refrigerant added / recovered | Refrigerant this visit | added, recovered | |
| Compressor electrical | Winding resistance | C-R, C-S, S-R | S-R minus (C-S + C-R) |

Across all 12 templates, with every field visible: 87 groups, listed in `docs/app-density/groups-static.txt` (three-phase voltage, motor amps L1/L2/L3, water in/out, coil entering/leaving, VFD output current U/T1 V/T2 W/T3 and the rest).

---

## 5. Help, safety, flags and conditions

### 5.1 Info glyph and sheet

* Glyph: a 12 dp outlined circle with "i", 4 dp after the label text, primary colour, shown when the field has any of help, target, compute, safety, asset_link, auto_from or source_refs.
* Tap target: the label text area on every row, glyph or not (so nothing that today's ⓘ button reached is lost). Semantics: `onClickLabel = "Details"`.
* Opens the existing FieldInfo content in a `ModalBottomSheet` instead of a dialog. Content unchanged, plus the lines moved off the row: the computed hint (3.3), the auto hint (3.11), the asset hint with revision (3.12) and the full band text (5.3).
* The ⓘ IconButton (36 wide) on every row is removed.

### 5.2 Safety strip

| Item | Value |
|---|---|
| Place | directly above the field's row (above the group for a group member) |
| Text | the safety text in full, never cut; prefixed "⚠ " |
| Type | 12 sp SemiBold, line height 16 sp, colour #B3261E |
| Box | fill #FDECEA, left bar 3 dp #C62828, padding 4 top/bottom, 9 left (after the bar), 12 right |

No consecutive fields in the templates share the same safety text (checked: 43 safety fields, 0 repeats), so no de-duplication rule is needed.

### 5.3 Out of range

| Item | Value |
|---|---|
| Severity pill | after the label (after the glyph): 20 tall, 11 sp Bold, white text, fill = severityColor, radius 10, padding 0/6. "⚠ " prefix when capped, as today |
| Input | 2 dp outline in the severity colour |
| Band line | under the row, before the divider: the band text (or target text), 12 sp / 16 sp, severity text colour (section 9), maxLines 2 with ellipsis (today's Hint is also 2 lines), padding 0 12 6. Full text in the sheet |

Shown only when the severity is not OK, as today.

### 5.4 Unverified or conflicting target

The orange "⚠" (#EF6C00, 12 sp) after the label stays as today, after the severity pill.

### 5.5 Section description

A one-line strip under an expanded section header: 20 tall, 12 sp / 16 sp, onSurfaceVariant, padding 2 top/bottom, 44 left (lines up with the title), 12 right, one line with ellipsis, 1 dp divider under it. Tapping the strip, or the header's info button (8.1), opens the full text in a sheet. Hidden when the section is collapsed, as today. (Today it shows as a 2-line hint, so long descriptions are already cut.)

### 5.6 Hidden-mode note

The paragraph "Readings are shared across the three modes…" becomes a Snackbar, same words, shown once per opened check, with action "OK". It no longer takes a list row.

### 5.7 Conditions

The engine evaluates `show_if`; hidden fields are not drawn. No condition text appears on the check screen (that is a print-only need).

---

## 6. Repeats

### 6.1 Instance tabs (circuits, compressors, evaporators, pumps, fans, sensors)

When a repeat group has 2 or more instances:

| Item | Value |
|---|---|
| Tab row | 48 tall, above the first visible section of the group; if the group's sections are not consecutive, the row repeats above each run of them and shares one selection |
| Tabs | "{repeat.label} {n}", 14 sp Medium. Fixed equal widths when every label fits in (screen width − 96) ÷ n, otherwise `ScrollableTabRow` with 16 dp edge padding |
| Selected | primary text, 3 dp indicator |
| Severity dot | 8 dp, 6 dp after the label, worst severity of that instance across the group's sections; none when OK or empty |
| Trailing | "+" IconButton 48 (add an instance; same max rule as today) and "⋮" IconButton 48 with "Remove {label} {last}" (same min rule as today) and "Compare in a grid" / "Show tabs" |
| Content | every section of the group shows the selected instance only. Section titles drop the "{label} {n} ·" prefix (the tab names the instance) |
| Selection | remembered per check and group (`rememberSaveable`) |

With one instance: no tab row, no prefix in the section title. The first section of the group keeps "+" and "−" IconButtons (48) in its header, as today, inside the 48 tall header.

### 6.2 Compare grid (optional view)

Turned on from the tab row's ⋮ menu. Each section of the group draws its number, integer and computed fields as a table; its other fields stay below the table, for the selected tab, as normal rows.

| Item | Value |
|---|---|
| Header row | 32 tall; instance titles 12 sp SemiBold, right-aligned; first cell "Grid view" |
| Label column | width = screen width − 80 × min(n, 3) (172 at 412, 120 at 360); `short_label` when the field has one, else the label; 12 sp / 16 sp, up to 3 lines; 12 left padding |
| Instance column | 80 wide, holding a 70 × 40 input (value 14 sp, unit 11 sp, padding 4) or a 70 × 32 computed box |
| Row | 48 tall, or 16 × lines + 16 when the label wraps; 1 dp divider |
| More than 3 instances | instance columns scroll sideways; the label column stays put |

### 6.3 Steps (repeat group "step")

| Item | Value |
|---|---|
| Header line | the two field labels at 11 sp / 14 sp, onSurfaceVariant, padding 6 top, 44 left |
| Step row | 48 tall: index 24 wide, 14 sp, right-aligned; 8 gap; the two text fields side by side, each (content width − 24 − 16) ÷ 2, 40 visual |
| Narrow screens | below 400 dp screen width the two fields stack (row height 4 + 40 + 8 + 40 + 4 = 96) |
| Add | "+ Add step" button 48 under the last row (same max rule); remove the last step from the section header's ⋮ (same min rule) |

### 6.4 Phase sets

L1/L2/L3 (and L1-L2/L2-L3/L1-L3, T1/T2/T3, U/T1 V/T2 W/T3) are handled by number groups (section 4). On a 360 dp phone a three-cell group gives each cell (336 − 16) ÷ 3 = 106 dp, which holds "000.0 V" at 16 sp with room to spare.

---

## 7. Asset

### 7.1 Asset card on the check screen

| Item | Value |
|---|---|
| Default | collapsed (today it starts open) |
| Header | 48 tall: chevron in a 40 slot, "Asset" 15 sp SemiBold primary, "Edit" TextButton 48 at the right |
| Collapsed body | one summary line per unit (the existing `unitHeaderText`: label · make model · serial), then "Refrigerant … · Location …"; 13 sp / 20 sp, onSurfaceVariant, 40 left padding, one line each with ellipsis, 8 bottom padding |
| Expanded body | the LabelValue rows in two columns per 7.2's cell rules |
| Revision notice | when the check's asset revision is not the current one, the existing sentence (12 sp) and the "Use the current nameplate for this check" TextButton (48) show even when collapsed |

### 7.2 Asset screen

The asset editor's code was not supplied; this is the layout to apply to it.

| Item | Value |
|---|---|
| Grouping | one card per component (unit), then "System data" for fields with no component |
| Card | margin 8 top/bottom, 12 sides; 1 dp outline #C4C6D0; radius 12 |
| Card header | 48 tall, fill #F3F4F9: title 15 sp SemiBold primary, one line; count "filled/total" 12 sp onSurfaceVariant; edit IconButton 48 |
| Body | padding 4 top, 12 sides, 8 bottom; cells flow in two columns, 12 gap |
| Cell | width (card width − 2 − 24 − 12) ÷ 2; a field whose label is over 30 characters takes the full inner width. Minimum height 40, padding 4/0, 1 dp divider #EEEEEE |
| Cell text | label 12 sp / 16 sp onSurfaceVariant (wraps); value 14 sp / 20 sp, one line, ellipsis, with unit; empty "—" in #9AA0A6 |
| Long cards | first 8 fields, then "Show all N fields" TextButton 48 |
| Editing | the edit button turns each cell into the matching compact input from section 3 at cell width (40 visual); the cell grows to 16 + 4 + 40 + 4 = 64 |
| Repeat units (evaporators) | a `HorizontalPager` of cards, page width content width − 28 (the next card peeks in), 8 between pages, page dots under it (6 dp, 6 gap, active primary, others #C4C6D0) |
| Order | template order of `asset_fields`, unchanged |

---

## 8. Section and unit headers

### 8.1 Section header

| Item | Value |
|---|---|
| Height | 48, whatever controls it holds (today 40, or 64 with the repeat buttons) |
| Background | primary at 12 % (#E3E9F1 in the mock) |
| Sticky | yes (`stickyHeader` in the LazyColumn); the static mock cannot show this |
| Whole header | clickable, toggles collapse |
| Chevron | 24 icon in a 40 slot; expanded ▼ (ExpandMore), collapsed ▶ (KeyboardArrowRight) |
| Title | 15 sp SemiBold, line height 20 sp, primary, one line, ellipsis; width = what the right cluster leaves |
| Right cluster, in order | severity chip (worst shown severity, same rule as today; 20 tall, 11 sp Bold, radius 10, padding 6); count "filled/total" 12 sp onSurfaceVariant with " ✓" when complete; info IconButton 48 when the section has a description; repeat "+" / "−" IconButtons 48 when 6.1 puts them here |
| Progress | 2 dp bar along the bottom edge: filled fraction in primary, the rest #C4C6D0 |

### 8.2 Collapsed section header

Same 48 dp header with ▶, same chip, count and progress bar. The description strip and the rows are hidden.

### 8.3 Unit header

| Item | Value |
|---|---|
| Height | 48; no top padding (today 6) |
| Background | #E1E2E8 |
| Content | chevron (40 slot), label 13 sp Medium, uppercase, letter spacing 0.5 sp, onSurfaceVariant, one line, ellipsis; " · make model · serial" after it for component roles (not for "System (both units)"); count "filled/total" of that unit's visible fields, 12 sp |
| Behaviour | collapsing it hides that unit's sections, as today |

---

## 9. Tokens

| Token | Value |
|---|---|
| Screen padding | 12 |
| Row min height | 48 (computed 40) |
| Input visual height | 40 (computed box 32) |
| Section / unit / tab / asset header height | 48 |
| Label | 14 sp / 18 sp |
| Input value | 16 sp (compare grid 14 sp) |
| Unit suffix | 12 sp (compare grid 11 sp) |
| Section title | 15 sp SemiBold / 20 sp |
| Unit title | 13 sp Medium uppercase, 0.5 sp tracking |
| Group tail, read-out label | 11 sp / 14 sp; 12 sp |
| Safety, band, description, counts | 12 sp |
| Pills | severity 11 sp Bold, 20 tall; auto 10 sp, 16 tall |
| Segments | 52 wide (pass/fail), 40 visual, 48 touch, 13 sp Medium |
| Chips | 32 visual, 48 layout, 13 sp |
| Severity fill (from `severityColor`) | OK #2E7D32, WATCH #F9A825, ALERT #EF6C00, CRITICAL #C62828 |
| Severity text colour on white (band lines, read-out values) | CRITICAL #C62828 (5.6:1), ALERT #B05300 (5.1:1), WATCH #8A6D00 (4.9:1). EF6C00 and F9A825 as text on white are 3.1:1 and 2.0:1, too faint for 12 sp |
| Safety | text #B3261E on #FDECEA (5.7:1), bar #C62828 |
| Linked value differs | #B8860B |
| Computed box fill | #EEF0F5 |
| Header fill | primary 12 % (#E3E9F1); unit header #E1E2E8; asset card header #F3F4F9 |
| Divider | #E4E2E6 |

Contrast ratios were computed with the WCAG relative-luminance formula for this spec.

Recommendation outside this brief (not applied in the mock): the existing severity chip puts white text on WATCH #F9A825 (2.0:1) and ALERT #EF6C00 (3.1:1). Dark text #1B1B1F on those fills reads at 8.7:1 on WATCH.

---

## 10. Touch targets and trade-offs

Everything a tech taps to enter or change a value is 48 dp or more. The exceptions open the info sheet only:

| Target | Size | Why it is accepted | Where the 48 dp route is |
|---|---|---|---|
| Computed row | 40 tall, full row width | read-only; the row only opens the info sheet | none; 40 dp is above the 24 dp WCAG 2.2 minimum (UNVERIFIED, see 11) |
| Group caption and read-out | 24 tall (18 for a read-out on its own line) | read-only taps that open info | each member cell is 54 tall and its field's info is in the caption sheet |
| Section description strip | 20 tall | duplicate of the header's info button | the 48 dp info IconButton in the header |

The segments (52 × 48), compare grid cells (80 × 48), dropdown items (48), chips (48 layout), tabs (48), keyboard bar keys (48) and fail-note box (40 visual in a 48 box) all meet 48.

---

## 11. Sources and what was checked

Checked in this session:

* Material 3 `OutlinedTextField` minimum height 56 dp and minimum width 280 dp, and `OutlinedTextFieldDefaults.DecorationBox` with `contentPadding`: composables.com, OutlinedTextFieldDefaults API page. This is why the number field is a `BasicTextField` with the decoration box rather than an `OutlinedTextField`.
* 48 dp minimum interactive size applied by `Modifier.minimumInteractiveComponentSize()`: kotlinlang.org API reference for that modifier.
* Clickable M3 surfaces (chips included) get that 48 dp layout size through `Surface(onClick)`: Kotlin Slack, Compose channel thread on Surface(onClick) sizing.
* Current sizes: read from the supplied `CheckScreen.kt`, `FieldInputs.kt` and `Common.kt`.

UNVERIFIED (from memory, not checked this session; confirm before relying on them):

* Chip visual height 32 dp; IconButton 48 dp; Switch 52 × 32 dp; M3 `SegmentedButton` default height. If `SingleChoiceSegmentedButtonRow` matches 40 visual / 48 touch it can replace the custom segmented row; otherwise build the row from `Surface(onClick)` segments.
* The label line height in today's FieldRow (taken as 24 sp from the theme) and therefore the exact "before" row heights. Confirm with Layout Inspector.
* WCAG 2.2 success criterion 2.5.8 minimum target of 24 × 24 CSS px, quoted in section 10.
* Text widths: the mock measures with DejaVu Sans because Roboto was not available; DejaVu is wider, so real wrapping will be the same or better.

---

## 12. Mock and measurement

Files in `docs/app-density/`:

| File | What it is |
|---|---|
| `check-after.html`, `check-before.html` | the whole split-system check screen at 412 dp, after and before. Add `#empty` or `#filled` to the address to switch states (filled shows "00.0" and "Text" placeholders, not readings) |
| `check-after-*-412.png`, `check-before-*-412.png` | 412 × 915 phone renders at the top, outdoor power and circuit discharge positions |
| `states-after.html`, `states-after-412.png` | header with severity, collapsed header, flagged reading with band line, Fail with note box, linked and differing value, auto pill, three-phase group with read-out, circuit tabs and compare grid |
| `asset-after.html`, `asset-after-412.png` | asset screen cards, including the evaporator pager |
| `counts.json` | every count, both screen sizes, empty and filled |
| `mock-plan.json` | the scenario and the groups formed |
| `groups-static.txt` | the groups the rule forms in all 12 templates |

Generators in `tools/app-mock/` (README there): `mockgen.py` builds the HTML from the templates; `count.py` lays the pages out with WeasyPrint, counts and renders the PNGs.

How the counts were made:

* App chrome assumed the same in both: status bar 24 + app bar 64 + mode row 48 + gesture bar 24 = 160, so the list area is 755 at 412 × 915 and 620 at 360 × 780.
* A reading is a number, integer or computed field (a group cell or read-out counts as one each). An input is any field.
* The list is laid out once at full height; for each scroll position (top, and each named section's header at the top of the list area) a field counts when its whole box is inside the list area.
* Filled and empty gave the same "after" counts; "before" differs by one row in places because empty computed fields carry a hint line. The table in section 1 is the filled state.
* "Before" follows the supplied Kotlin: 12/6 row padding, 15 sp label row with a 36 dp info button (48 tall), 56 dp text field with a ± button for negative-capable units, 12 sp hints up to 2 lines, 40 dp headers (64 with repeat buttons), "Circuit 1 ·" prefixes, the hidden-mode paragraph and an open asset card.
* `StaticPressureStrip` is a 96 dp placeholder in both mocks; its code was not supplied.

---

## 13. Not changed

Templates, field ids, labels, units, conditions, compute functions, targets, severity rules, the engine, saved data, the report, field order, the info sheet's content, the hints panel and pattern cards after the list, the mode row and the app bar.
