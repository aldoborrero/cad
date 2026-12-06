# Honda Bosch D — harness review proposal

Editable KiCad cable schematic for a reported 2024 European Honda CR-V e:HEV with a 12-way camera connector, using the existing comma Bosch A adapter PCB and harness box v3. **“Bosch D” is a proposed name, not an approved comma product.**

The Honda E003909 pin table, the Bosch A adapter connectivity and the harness-box connector assignments have been checked against their source documents. Vehicle cavity identification, termination, current ratings and CAN/control compatibility remain unvalidated. This package requests an engineering review; it is not a released manufacturing specification.

## Files

- `kicad/honda-bosch-d.kicad_pro`: open this project in KiCad 10.
- `kicad/honda-bosch-d.kicad_sch`: native, editable schematic with embedded symbols.
- `kicad/HarnessD.kicad_sym` and `kicad/sym-lib-table`: local symbol library; no external library required.
- `kicad/exports/honda-bosch-d.pdf` and `.png`: review exports, when generated.
- `wire-list.csv`: the 14 fixed conductors plus two mutually exclusive termination options.
- `bom-review.csv`: candidate components and unresolved specification items.
- `ISSUE.md`: ready-to-edit issue text, not posted.
- `CERTEZA.md`: Spanish explanation of what is and is not established.
- `tools/verify_netlist.py`: checks the actual KiCad export, independently of the drawing generator.

This is a **cable assembly**. There is no new PCB layout or fabricated board in this project. The Bosch A PCB is reused; its complete MX34-to-iGrid mapping appears on the sheet. The harness-box internals are referenced in notes and are deliberately outside the cable netlist.

## Connector and wire conventions

| Ref | Part | Connection | Fixed populated contacts |
|---|---|---|---|
| J1 | Molex 501646-1200, iGrid | Reused Bosch A PCB 501876-1240 header | 8 |
| J2 | JAE MX34M12SF1 | Vehicle camera | 8 |
| J3 | Molex 501646-1800, iGrid | comma harness box v3 | 12, plus 2 for the selected link |

J1 **does not** mate directly to the Honda connector. The vehicle connector mates to the existing PCB's MX34M12NF1 header. That PCB remaps its cavities to J1; its silkscreen signal names no longer describe the proposed use.

The schematic's connector symbols show logical pin numbers. Separate original line drawings show **wire-entry views with the latch up**. Honda's connector illustration shows the opposite numbering direction. Confirm molded cavity numbers on the actual parts. Use cavity numbers, not donor-wire colours.

Every conductor is drawn as a continuous wire between connector pins; signal names are graphical annotations, not electrical net labels. Vehicle-side and camera-side conductors enter separate J3 pins. The two heater wires run directly from J1 to J2; they must not be joined to IGN, chassis ground or the box by assumption. In the intended mapping, AF-CAN A is assigned to CAN0/car and CAN2/camera; ACC-CAN to the box's through-connected CAN1.

The proposed intercept pair is based on the existing Bosch CAN-FD interface. The full EU camera-to-EPS topology and command source still need validation. A correct connector netlist does not establish that this is the correct interception point for the vehicle.

## Termination and power

JP1 and JP2 represent **alternative crimped wire loops**, not components to solder onto a new PCB. Both are marked DNP because the choice is unresolved. This state is for review and must not be mistaken for a complete production harness.

- JP1 connects J3 **3–5**, enabling the box's switched CAN0 termination when the split removes a camera terminator from the vehicle segment.
- JP2 connects J3 **13–15**, selecting the alternative camera-side termination for an unterminated camera tap while the vehicle segment remains terminated.
- Establish resistance/topology on the isolated camera and vehicle sides before selecting. Do not install both options. The quoted 100/124 ohm readings lack enough measurement context to select one.
- The box's DG419LE switches require appropriate supply conditions. “Comma unplugged” is not the same as “box unpowered”. The end-to-end check here models **powered bypass**, not unpowered ohmmeter continuity through the box.

Neither heater current nor IGN load capacity has been established. In the box, IGN can supply VIN through a diode, so added device load must be considered. The donor Bosch A drawing specifies UL1007 26 AWG, but that does not validate the EU heater load or a repurposed adapter trace. Wire gauge, insulation, current/temperature rating, length, fusing and retention checks remain production-review items.

JAE lists M34S75C4F5 for CHFUS 0.13 mm² and M34S75C4F1 for CHFUS 0.22/0.35 mm² or AVSS 0.3 mm². Do not substitute F1 for F5 on recovered 26 AWG wire without an approved crimp specification. Molex 501648-1000 and 501647-1000 cover different wire/insulation ranges; select per final wire choice. Retain CAN-pair geometry consistent with the validated harness design.

## Evidence and confidence

1. **Honda E003909**, supplied local SIP print: confirms 12P camera/five-radar variant and pin functions/colours. The owner confirms these PDFs were extracted from SIP with his vehicle selected by VIN, establishing their vehicle-selection provenance. The printed `723C2D30_2026` content path is not treated as an applicability discrepancy. It contains no measured current, bitrate or termination values.
2. **Honda E003783**: a different 16P variant. Do not apply its pin assignments to the 12P connector. It supports the AF-CAN A/F-CAN naming equivalence, but is not a complete network diagram for the 12P variant.
3. **JAE SJ115557 rev.3, 2016-02-25**: MX34M12SF1 geometry, cavity markings and compatible terminal families.
4. **commaai/hardware commit `530b7da136b6a6d4b0d37b95bdb3472c59f672f4`**: [Bosch A schematic](https://github.com/commaai/hardware/blob/530b7da136b6a6d4b0d37b95bdb3472c59f672f4/harness/v3/boards/honda_bosch_a/honda_bosch_a.sch), matching `.brd`, [cable drawing](https://github.com/commaai/hardware/blob/530b7da136b6a6d4b0d37b95bdb3472c59f672f4/harness/v3/Honda_Bosch_A_Harness.pdf), [box schematic](https://github.com/commaai/hardware/blob/530b7da136b6a6d4b0d37b95bdb3472c59f672f4/harness/v3/Harness_Box.pdf) and [open pinout](https://github.com/commaai/hardware/blob/530b7da136b6a6d4b0d37b95bdb3472c59f672f4/harness/v3/open_pinout.pdf).
5. **opendbc**: `HONDA_CRV_6G` provides an existing Bosch CAN-FD lateral/stock-ACC implementation, but the European hardware has not been demonstrated to match it. Hardware harness review is separate from firmware fingerprinting and vehicle-control validation.

The supplied Honda assistance diagram is horizontally clipped; the missing camera/heater circuitry could not be recovered. This is why full topology and electrical loading are not asserted. Honda PDF originals, private renders and a full VIN are excluded from the project files shared through Git. The schematic contains factual pin data and new drawings only.

## Validation and regeneration

Run from this project directory with KiCad 10 and Python 3 available:

```sh
mkdir -p kicad/exports
kicad-cli sch export netlist --format kicadxml -o kicad/exports/honda-bosch-d.net.xml kicad/honda-bosch-d.kicad_sch
kicad-cli sch erc --exit-code-violations --format json -o kicad/exports/erc.json kicad/honda-bosch-d.kicad_sch
python tools/verify_netlist.py
kicad-cli sch export pdf --no-background-color -o kicad/exports/honda-bosch-d.pdf kicad/honda-bosch-d.kicad_sch
kicad-cli sch export svg -o kicad/exports/ kicad/honda-bosch-d.kicad_sch
```

The verifier checks all 18 populated wire nets and 10 unpopulated pins, confirms both options are DNP, and checks eight independent Honda end-to-end paths under an ideal model of the documented powered bypass. It rejects crossed H/L, power or heater paths. ERC cannot certify wire ampacity, mechanical fit, resistance or CAN compatibility.

`tools/generate_schematic.py` reproduces the initial sheet from data within this project; it requires no `.scratch/` material. It overwrites the native schematic, so preserve manual edits before rerunning. Exports are generated and ignored by Git.

Share the native KiCad files, documentation and verification tools directly through Git. PDF, PNG and other exports remain generated artifacts under the ignored `kicad/exports/` directory.
