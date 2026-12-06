# European CR-V e:HEV 12-pin camera harness — proposed Honda Bosch D

I would like to request review of a harness for a reported 2024 European Honda CR-V e:HEV, with a 12-way camera connector and the camera/five-radar ADAS configuration. The camera assembly label is reported as **8S100-3E8-GA2**; this is an assembly part number, not a captured UDS firmware response.

The existing Bosch A PCB and harness-box v3 drawings allow a candidate remap. I have attached an editable KiCad schematic, PDF/PNG, wire list and review BOM. **No vehicle-control testing has been performed. “Bosch D” is only a suggested name.**

## Connector mismatch

Honda SIP document **E003909** assigns the 12-way camera connector as follows:

| Pin | Function | Vehicle wire colour |
|---|---|---|
| 1 | IG1_OPTION supply | Red |
| 3 / 9 | ACC-CAN H / L | Blue / Pink |
| 4 / 10 | AF-CAN A H / L | Brown / Light green |
| 5 / 6 | Camera heater ground / power | Grey / Brown |
| 7 | Ground | Black |

Pins 2, 8, 11 and 12 are unused. E003909 explicitly describes the camera/five-radar variant; E003783 describes a separate 16-way variant. The owner confirms the supplied PDFs were extracted from Honda SIP with his vehicle selected by VIN. Physical cavity identification remains pending.

**An unmodified Bosch A routes camera-connector pin 1 to CAN0_L. On the E003909 pinout, that pin is the camera supply.** Stock A must therefore not be used unchanged. Stock B also has incompatible assignments, although its pin 1 is a pass-through rather than CAN0_L.

## Proposal

- Reuse Bosch A's **MX34M12NF1 → 501876-1240** adapter PCB, with a repinned **501646-1200** cable plug. The PCB net mapping was checked in both its `.sch` and `.brd`.
- Use **MX34M12SF1** at the camera and **501646-1800** at the harness box.
- Assign AF-CAN A to CAN0/car and CAN2/camera; keep ACC-CAN through CAN1. This matches the existing Bosch CAN-FD interface layout, but the EU command path still requires confirmation.
- Keep heater pins 5/6 as separate direct conductors. Preserve camera supply and ground through the designated box pins.
- Leave termination selection explicitly unresolved: either the 3–5 or 13–15 loop after establishing the camera and vehicle termination topology, never both.

The KiCad ERC reports zero violations. An independent check of its exported netlist confirms all conductor endpoints, unused cavities and eight separate end-to-end circuits under an ideal powered-bypass model. These are documentary/electrical-connectivity checks, not physical or vehicle validation.

## Review requested

1. Is this assignment and reuse of the Bosch A adapter suitable for a new harness, or should a dedicated adapter PCB be used?
2. Can you confirm the interception point and required termination for this EU camera/five-radar configuration?
3. What wire/contact specification should be used once heater current and total IGN load are established? The donor's 26 AWG specification is not assumed sufficient for those loads.
4. Would you accept this as a new harness variant, and what name and additional evidence would you prefer?

`HONDA_CRV_6G` exists in opendbc, with stock longitudinal control for Bosch CAN-FD. That does not yet establish compatibility of this European camera/EPS. UDS firmware capture and CAN validation are separate outstanding work.

Sources: Honda E003909/E003783 factual pin data, JAE SJ115557 rev.3, and [comma hardware `530b7da`](https://github.com/commaai/hardware/tree/530b7da136b6a6d4b0d37b95bdb3472c59f672f4/harness/v3). The supplied assistance-system PDF is clipped, so I am not claiming a fully verified EU network diagram. Honda documents and VIN are not included in the attachments.
