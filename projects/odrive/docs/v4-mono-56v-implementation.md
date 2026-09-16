# ODrive v4-mono 56 V — implementation and acceptance

Status: stopped integrated-board variant, recovered through 2026-09-08 and
preserved in the 2026-09-16 repository baseline. This is the mono evidence index,
not the modular work plan or another handoff. The [first review](v4-mono-56v-first-review.md)
explains why earlier readiness claims were withdrawn. Current modular work is
mapped in the [project README](../README.md).

## Required application inputs

Motor and encoder models, source nominal/maximum voltage and reverse-current
behavior, peak/continuous phase current or torque, peak duration, regeneration
energy, ambient temperature and cooling remain unspecified. These inputs were
not closed at the mono checkpoint. Do not infer phase current from supply current,
or assume that
"56 V" is both a nominal voltage and the allowed upper bus voltage.

## Work and release evidence

| Work | Required evidence | Status |
|---|---|---|
| Exact device/pin correspondence | Manufacturer pin tables, schematic export, actual footprint-pad comparison | Initial schematic corrections checked; remaining components and footprints pending |
| 56 V electrical specification | One BOM with exact MPNs, ratings, shunt/gain scaling and package drawings | Pending; original variant fields are not an assembly BOM |
| Bus protection and regeneration | Worst-case voltage/tolerance and energy calculations; transient and fault measurements | Independent OV input and precision reference implemented; reference-compensated conversion module implemented; 58 V coordination still fails expanded screen; physical acquisition and brake/transient qualification pending |
| Supplies | Startup/load budget, DC-bias-adjusted capacitance, brownout behavior and measurements | Dedicated U3 buck supplies VM; U20 12 V timing and Type-3 ripple network corrected and screened; local U20/U21 layout exists; global distribution, exact passive qualification, thermal/startup and full rail qualification pending |
| Hardware stop and fault behavior | Defined responses to encoder loss, stalled MCU, rail loss, overcurrent and external stop | Motor arm latch and fault-priority brake OC capture implemented; startup, independent watchdog, external stop and physical fault qualification pending |
| Schematic review | Complete component audit, readable sheets, classified ERC warnings | In progress |
| PCB | Updated pin mapping, power-cell review, Kelvin/return/thermal review, zero unrouted, DRC/parity review | Synchronized: 360 components / 1214 numbered pads match; no staged parts, 62 components on B.Cu; local OV, driver supply/charge-pump, brake bypasses, arm logic, bus measurement, interlock distribution and both 3.3 V regulator capacitor/return networks and both local logic bucks routed, including the C6-to-12 V input and 12 V-to-5 V feed; 381 connections remain, 415 reported DRC warnings and zero other reported DRC errors (report caps apply); six local GND pours plus an interior logic plane and short returns present; remaining regulator/source feeds, upper GND and AGND/PGND returns, reference distribution, remaining interfaces and physical review pending |
| Firmware | Reproducible mono 56 V build, driver registers, PWM/ADC mapping, current scaling, encoder, limits and fault handling | Bus conversion, acquisition and retained bus-fault supervision host tested; standalone diagnostic ELF links startup and TIM7/DMA service; DRV8353 register session, SPI3 transport and GPIO/wake owner tested/ARM compiled; integrated COAST-only driver and manual current-zero diagnostics link and pass simulated IRQ/SPI/ADC tests; physical wake/current qualification, full controller target and PWM/current-loop integration pending |
| Manufacturing | BOM/positions/Gerbers generated together; assembly polarity and DFM checks; dated availability verification | Pending |
| Bring-up | Current-limited supply tests, gate waveforms, current calibration, motor/encoder operation, fault injection, thermal and regenerative tests | Requires manufactured hardware and bench measurements |

These are recorded checkpoint results, not tests rerun during consolidation.
The saved mono PCB SHA-256 still matches
`0318f695204e05bd717395df5c9b26dcff41d8943abe5f837eaf15bec4e1bc4b`.
DRC warning reports can be truncated; a zero non-connectivity-error count does
not make an incomplete board fabrication-ready. Chronological counts in
[LOG](LOG.md) and the reports below describe different saved states.

## Recovery evidence by topic

The detailed reports retain measurements, manufacturer references, source hashes,
negative tests, limitations and local evidence locations. Earlier repeated
milestone summaries have been removed from this index; Git retains their history.
No test result is promoted to a modular validation result.

| Topic | Reports, in progression where applicable |
|---|---|
| Initial review and pin repairs | [First review](v4-mono-56v-first-review.md); initial repair record below; [pin contract](../spec/v4-mono-56v-pin-contract.json) |
| Driver supply and PCB | [VM design](v4-mono-56v-driver-supply.md), [PCB sync](v4-mono-56v-pcb-sync.md), [placement](v4-mono-56v-driver-layout.md), [initial routes](v4-mono-56v-driver-routing.md), [local power](v4-mono-56v-driver-power.md) |
| OV and arm/brake interlocks | [OV](v4-mono-56v-ov-protection.md), [OV layout](v4-mono-56v-ov-layout.md), [brake memory](v4-mono-56v-brake-interlock.md), [enable](v4-mono-56v-enable-interlock.md), [interlock layout](v4-mono-56v-interlock-layout.md), [arm/divider](v4-mono-56v-arm-divider-routing.md), [distribution](v4-mono-56v-interlock-distribution.md) |
| Auxiliary supplies and returns | [Logic recovery](v4-mono-56v-logic-supply.md), [parts](v4-mono-56v-logic-parts.md), [LDO](v4-mono-56v-ldo-layout.md), [5 V](v4-mono-56v-5v-layout.md), [12 V](v4-mono-56v-12v-layout.md), [ground](v4-mono-56v-logic-ground.md) |
| Shunts, brake load and mounting | [Shunt review](v4-mono-56v-shunt-review.md), [motor space](v4-mono-56v-motor-shunt-space.md), [load](v4-mono-56v-brake-load.md), [OC](v4-mono-56v-brake-oc.md), [mount](v4-mono-56v-brake-mount.md) |
| USB and stackup | [Ground](v4-mono-56v-usb-ground.md), [protection](v4-mono-56v-usb-local.md), [MCU/stackup](v4-mono-56v-usb-mcu.md) |
| F405 firmware, builds and component contracts | [Firmware README](../firmware/mono56/README.md) links acquisition, supervision, SPI/wake, current/PWM ownership and diagnostic evidence; [port survey](firmware-port.md) is historical |
| Earlier layout experiments | [Routing record](routing-strategy.md), before electrical recovery |

The prepared Kelvin shunts and LTO100 brake-resistor footprint remain uninstalled
in mono. The conditional 4.7 Ω external-load and cooled 150 Ω default-load
screens are not qualified selections for either board. R160's value/package,
USB R122/R123's inherited 22 Ω values, remaining global grounds/routing,
stackup, brake/OV coordination and physical control-loop acceptance remain open.

## Initial schematic repairs, 2026-09-07

These historical KiCad changes used patched Konnect 0.11.0 MCP.
Project-local corrected symbols use
`${KIPRJMOD}/odrive-mono.kicad_sym`; the dual-axis project is unchanged.

- Q1, Q10–Q21, Q50–Q51: replaced the three-pin generic symbol with the stock
  SSSGD symbol. Source terminals 1–3, gate 4 and aggregate drain pad 5 now have
  the intended nets. Exact purchased-device land patterns and 56 V MPN selection
  still need review before PCB synchronization and assembly.
- D2: unidirectional symbol, SMDJ58A value, cathode 1 on DCBUS and anode 2 on PGND.
  This corrects polarity; it does not qualify its clamp voltage for the system.
- U50: UCC27517A ground 2 and IN+ 3 corrected.
- U30–U32: TPS2553DBV IN 1, OUT 6, FAULT 4 and ILIM 5 corrected. Existing current
  limit resistors and deliberately unused FAULT outputs retain their topology.
- U11: TMUX1204DGS full pinout corrected. EN 5 and VDD 6 connect to AVCC; EN is
  active high. The legacy M1 thermistor input remains for later mono cleanup.
- U25: non-inverting open-drain 74LVC1G07 replaces the inverter. A low combined
  rail-good input asserts nFAULT; a high input releases it. Startup and brownout
  qualification of the whole fault chain remains open.
- Follow-up finding R13 — U13 TLV431 had its anode and cathode interchanged for
  the three-pin DBZ package (the earlier numbering matched a different package).
  Corrected to REF 1, cathode 2, anode 3; selected the TLV431BIDBZR 0.5% initial
  accuracy grade. The OV tolerance and reference stability analysis remains open.
- Follow-up finding R14 — U28 TPS3840 had VDD/GND/CT misassigned. Corrected to
  RESET 1, VDD 2, GND 3, MR 4, CT 5. CT is a real timing terminal, deliberately
  left open for the device's shortest reset delay, rather than typed as an NC.
  Konnect widened this symbol by 2.54 mm on each side; its three adjacent wires
  and CT no-connect marker were moved accordingly and connectivity rechecked.
- C113: LM5164 BST–SW capacitor changed from 100 nF/25 V to 2.2 nF/50 V X7R, 5%.
- U3: corrected 48-pin SPI RGZ pinout plus thermal pad. **Pin 48 is FB**, not an
  NC or a ground. SDO is open drain. Added R202, 4.7 kΩ, from SDO/SPI3_MISO to VCC;
  SPI edge-rate/loading qualification remains open.
- U3 VM 5 now connects to +12V; VDRAIN 6 remains on DCBUS. C32/C33 follow VM;
  C32 requests 22 µF/50 V X7R, with at least 10 µF effective at 12 V required of
  the eventual MPN. C33 is 100 nF/50 V. This is not yet a qualified BOM choice.
- Restored U3 AGND 27, DGND 41 and DVDD 40. C200 provides 1 µF from DVDD to GND.
  C201 provides 470 nF from the internal buck VCC output to GND. VIN and RT/SD
  remain grounded; SW, BST, RCL and FB are marked unconnected. **Qualification of
  this unused-buck treatment remains open**, as does the physical return path.
  Device GND/AGND/DGND/PAD currently retain system GND, not a new PGND connection.
- C30/C31 specify 1 µF/25 V X7R. The motor sheet is A3 so its third phase fits
  the exported page. Existing text/label overlaps still need cleanup.

The temporary shared-12 V VM and unused-buck treatment above were later
superseded by the [dedicated VM supply](v4-mono-56v-driver-supply.md). The PCB
was subsequently synchronized and locally routed as linked above. These initial
repair notes must not be applied again. Full package, thermal and startup
qualification is still required.
