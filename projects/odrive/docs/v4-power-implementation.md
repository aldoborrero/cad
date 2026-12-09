# Modular power PCB — implementation checkpoint

Status: **incomplete engineering draft**. Sources and recorded checks are from
2026-09-09, with a connectivity-preserving schematic presentation review on
2026-09-21, followed by the bounded corrections below. Documentation was reconciled
against `dbed43c` on 2026-09-16. This is the primary implementation/evidence/open-work
index; [HANDOFF](HANDOFF.md) owns
session instructions. No custom control-board project or G474 firmware port exists.

Project: [`odrive-v4-power.kicad_pro`](../kicad/odrive-v4-power/odrive-v4-power.kicad_pro).
The [architecture study](v4-modular-56v-study.md) owns intent and application
requirements; the [ICD](v4-modular-56v-interface.md) owns interface behavior.

## Implemented sources

The independent project contains a root schematic, nine child sheets, a PCB,
project-local symbol/footprint libraries and relative library-table entries.
The preliminary outline is 120 × 100 mm with four copper layers. There is no
fabricator-selected dielectric/copper stackup, cooling solution or current rating.

| Block | Current implementation |
|---|---|
| Bridge | Twelve BSC027N10NS5 MOSFETs, two per switching position; one 2.2 Ω gate resistor and 10 kΩ gate-source resistor per device; local DC-link ceramics |
| Driver | DRV8353RSRGZR with dedicated nominal 16.55 V integrated-buck VM supply, charge-pump and bypass parts, SPI pull-ups and input pull-downs |
| Acquisition | Three in-phase CSS4J-4026R-1L00F four-terminal shunts and INA241A2IDR amplifiers, shared OPA320 midpoint buffer, provisional filters and test pads |
| DC input/link | Eight UHW2A221MHD bulk capacitors, two series 10 kΩ / 1 W parked-bus bleed resistors and test pads; input protection, connectors and precharge remain to implement |
| Brake | Empty child sheet; load interface, autonomous voltage control and protection remain to implement |
| Auxiliary rails | LM5164 12 V, LMR51430XF 5 V, separate TLV75533 digital and TPS7A2033 analog 3.3 V rails, TPS3840 digital and two TPS3808 rail monitors powered from digital 3.3 V, combined rail qualification, fan connector and test pads |
| Interface/interlocks | Six PWM masks, edge-triggered arm memory, separate qualified driver wake and buffered arm feedback; local stop/presence/CTRL_ALIVE receivers; window watchdog and parallel driver inhibition; retained acknowledgement and open-drain fault output; 50-contact main connector and two insulating supports; protected controller supply and P_ALIVE; signal protection and analog fault qualifiers remain to implement |

The driver retains local VDS monitoring. Its unused current-amplifier SP/SN
inputs connect to the low-side source common point; SOA/SOB/SOC are explicitly
unconnected. This follows the unused-CSA guidance in the
[DRV8353 datasheet, section 8.3.1.4.4](https://www.ti.com/lit/ds/symlink/drv8353.pdf).
Driver configuration and the independent shutdown circuitry are still required.

Positive measured phase current flows from bridge to motor. The nominal transfer
is `Vout = I_MID + Iphase × 0.001 Ω × 20`. Both INA reference inputs use the
shared midpoint, and the reserved pin 4 is grounded as required by the
[INA241 datasheet](https://www.ti.com/lit/ds/symlink/ina241a.pdf).
The [OPA320](https://www.ti.com/lit/ds/symlink/opa320.pdf) buffers an equal-resistor
divider from the local analog rail. Its connector output has separate series
isolation from the local midpoint. Settling, loading and reference accuracy remain
to be qualified with the controller ADC.

The draft retains the studied twelve-device bridge as a placement starting point;
that is not a verified requirement for parallel MOSFETs. Gate drive, switching
losses, current sharing, copper and cooling must justify the final device count.
The component choices and procurement limitations remain in the
[component study](v4-modular-56v-components.md).

The auxiliary source is separate from the driver's VM converter. U500 uses
Type-3 ripple injection, nominally 12.108 V before ripple offset; U501 is the
500 kHz FPWM LMR51430XF variant with 6.8 µH and two 22 µF output capacitors.
U502 and U503 create distinct digital and analog 3.3 V rails. U504 supervises
the digital rail; U505/U506 now independently monitor 5 V and analog 3.3 V.
Their combined status qualifies driver wake through U616. See
[rail supervision and tolerance budget](v4-power-rail-supervision.md).
Stop/presence/CTRL_ALIVE receivers now qualify wake; their electrical
protection and analog fault qualification remain to implement. The
[window watchdog](v4-power-watchdog.md) now qualifies arm and driver wake. The fan connector is provisionally allocated 150 mA.
The LM5164 exposed-pad thermal vias also remain to design.

C100–C107 form a **provisional** 1.76 mF / 100 V bank. The
[Nichicon part data](https://www.nichicon.com/en-us/part/uhw2a221mhd/6250/)
specifies 220 µF ±20%, 12.5 × 25 mm body and 5 mm lead pitch. Ripple sharing,
frequency/temperature derating, enclosure vent clearance and lifetime are open.
The two 10 kΩ series bleed resistors dissipate 0.157 W total at 56 V. With the
source removed, the nominal 56-to-5 V decay is 85.1 s, excluding tolerances,
leakage and continued motor generation. This is a parked-bus bleed, not a
regenerative brake or a guaranteed discharge time.

The detailed circuit rationale and increment-specific evidence are maintained in
[arm/PWM](v4-power-arm.md), [rail supervision](v4-power-rail-supervision.md),
[stop/link](v4-power-stop-link.md), [watchdog](v4-power-watchdog.md),
[retained acknowledgement](v4-power-fault-memory.md),
[connector](v4-power-connector.md) and [controller supply](v4-power-control-supply.md).
Their historical whole-board counts are not competing current status reports.

## Placement and routing

All 382 footprints have an initial placement. Three switching cells occupy the
upper-right area, with their driver below. The current amplifiers are on the
underside near the shunts. Space remains for the unfinished power-management
and interface blocks; the outline is provisional.

The saved PCB contains 740 segments and 113 vias. Local transistor-side gate
connections, LDO bypasses, controller-supply subnets and watchdog distribution,
timers, memories and supervisor/wake links have partial routing. Driver-to-gate
resistor paths, switching-current copper, Kelvin acquisition, upstream converters,
global interface paths and reference distribution remain incomplete. In1.Cu
contains ground traces, not a completed ground plane.

The [watchdog routing record](v4-power-watchdog.md) preserves the incremental
placement changes, rejected routes and measured continuity groups. The native
checkpoint reports 637 unconnected graph edges: outstanding work, not accepted
exceptions. Local copper continuity is not powered-circuit qualification.

The initial QFN footprint contained twenty-five 0.2 mm drilled thermal pads,
below the project's 0.3 mm minimum drill. It was replaced with the corresponding
footprint without drilled thermal pads. **The driver's thermal-via pattern is
now absent and must be designed**, including paste, via filling/capping and
fabricator capability. Removing those holes is not thermal qualification.

## Recorded validation and evidence limits

The historical machine-readable result is [v4-power-checkpoint.json](../spec/v4-power-checkpoint.json).
On 2026-09-16 all 24 entries in its `source_sha256` map matched the saved files,
including the PCB; its `native_connectivity_check.source_sha256` also matched.
This established source correspondence on that date, not an independent rerun
of the checks. The September 21 presentation changes invalidate the old schematic
and symbol-library hashes. The subsequent corrections also change PCB metadata;
executable specifications remain unchanged.
Do not rewrite that historical checkpoint to imply a fresh hardware-validation run.
The nested connector/controller-supply geometry records carry earlier PCB hashes;
they are incremental evidence, not fresh whole-board geometry passes. Keep each
record's scope and hash; do not silently update timestamps or historical results.

- Recorded native KiCad XML netlist: 382 components and 216 nets; the local
  saved-source audit reported no mismatches against the
  [circuit contract](../spec/v4-power-circuits.json). Its scratch-only consumer
  and reproducibility limitation are documented below.
- PCB/netlist parity: all 1,175 numbered copper pads match, including repeated
  MOSFET source/drain lands and the driver's exposed pad. Reference sets, missing
  pads, values and library IDs are checked as well. All saved UUIDs are unique.
  Saved-source parity is checked independently of the live editor.
- Native connectivity graph: **637 unconnected edges**, independently rebuilt
  from the saved PCB without saving any changes. The DRC report lists only 499.
- Native PCB DRC: **585 reported warnings, zero other reported errors**.
  Warnings comprise 199 library-footprint mismatches, 187 silkscreen-over-copper
  warnings and 199 silkscreen overlaps. These are capped report counts, not
  complete warning totals. Their causes remain unresolved.
- KiCad 10.0.4 caps most DRC categories at 199, and clearance/unconnected
  categories at 499 in its [DRC engine source](https://gitlab.com/kicad/code/kicad/-/raw/10.0.4/pcbnew/drc/drc_engine.cpp).
  Earlier checkpoint warning totals were therefore lower bounds. The
  [native audit](../tools/check_pcb_native.py) supplies the uncapped connection
  count and a second pad-parity check. Missing-courtyard, track-centering on
  vias, tuning geometry, footprint-filter and footprint-type checks are
  configured as ignored; no pass is claimed for them.
- ERC: 15 findings (7 errors and 8 warnings) in this unfinished hierarchy,
  concerning missing external signals and undriven supplies. No complete
  electrical pass is claimed.
- Native schematic PDF, front/back/inner-layer SVG/PNG and board-only STEP exports were
  generated under the project's ignored `exports/` directory. The STEP contains
  the board body, not a verified populated assembly; no component 3D models are
  currently attached to the PCB.
- Arm/PWM model: 42,752 observations and 31 rejected bypass mutations.
  Watchdog: 512 cases / 6,400 observations and nine rejected mutations. These
  use powered Boolean logic and ideal bounded-width timers. Analog supervisors,
  eFuse behavior, protection-source generation, supply ramps, propagation,
  setup/hold, metastability, component faults and physical shutdown are excluded.
  They do not validate regenerative-energy management or a complete fault chain.
- Mono PCB still hashes to
  `0318f695204e05bd717395df5c9b26dcff41d8943abe5f837eaf15bec4e1bc4b`.

## Schematic presentation review

On 2026-09-21 the ten-sheet power schematic was redrawn for human review, preserving
its electrical connectivity. The root now has 42 hierarchical ports and visible
power, phase and permission paths. Open a child sheet to follow its local circuit:
capacitor/bleed bank, parallel half-bridges, Kelvin inputs and analog filters,
converters, watchdog, arm logic and retained acknowledgement. Named links still
carry common supplies and signals between functional groups; the overview is not
a complete list of cross-sheet connections. The empty brake sheet explicitly says
that its circuit is not implemented.

U200 is drawn as three units of **one physical DRV8353**: A for digital/gate
connections, B for the VM buck and C for supplies/unused CSA. Its 49 pin numbers,
functions and electrical types are unchanged. Values, footprints, datasheets,
original component UUIDs, sheet identities and native population flags are retained.
U200's MPN/LCSC fields were copied from the existing circuit contract; this is not
a new component selection or availability observation. Original construction
coordinates in that JSON were not rewritten; the KiCad files own the drawing.

Independent native KiCad 10.0.4 checks of the saved presentation found:

- 382 components and 216 nets, with identical pin memberships and functional net
  names compared with the preserved starting files and committed baseline
  `3d18afe`. The circuit-contract audit also passes.
- All 1,175 numbered PCB pads were compared read-only. Literal name parity reports
  **three differences**, limited to U200 pads 23/24/25: KiCad names the same isolated
  NC outputs `unconnected-(U200C-...)` after the unit split, where the unchanged PCB
  retains `unconnected-(U200-...)`. Connected nets match. This is not an unconditional
  pass of the strict parity checker; reconcile those names at the next authorized
  PCB synchronization without inventing connections to the unused outputs.
- ERC retains the same seven undriven-power errors. Warnings increase from eight
  to eleven: MOTOR_A/B/C now each appear at both the child and overview level;
  the five other unfinished external signals remain. There are no new error
  categories. ERC is **not clean**, and no exclusions were added to conceal findings.
- The tracked arm/PWM model passes 42,752 observations and 31 bypass mutations;
  watchdog passes 512 cases / 6,400 observations and nine mutations. Their analog,
  startup, physical-timing and shutdown exclusions above still apply.
- Native schematic PDF pages were reviewed for circuit flow and text placement.
  PCB, footprints, firmware, executable specifications and the other CAD variants
  are byte-for-byte unchanged. No PCB DRC, routing or powered test was rerun.

Local before/after exports, ERC results, source audits, source hashes and the
mutation journal are preserved in `.scratch/schematic-legibility-20260921/`.
The readable PDF is in the project's ignored
`exports/odrive-v4-power-readable-20260921.pdf`. These local artifacts are not build
inputs and may be absent in a fresh checkout. The committed schematic remains
exportable with standard KiCad; the one-off field-placement tool extension and
its limits are recorded in [LOG](LOG.md).

## Review corrections — 2026-09-21

After the presentation review, the user authorized correcting confirmed findings.
Starting from `a87b245`, this pass changes assembly/ERC metadata and reconciles
three isolated net names; it does not implement the missing protection circuits.

- C300–C302 now have native DNP flags in both schematic and PCB. Footprints remain
  available for qualification. Native `kicad-cli sch export bom --exclude-dnp`
  emits 379 components, excluding exactly those three from the 382-component
  design. A DNP note in a value field alone is not an assembly exclusion.
- Five PWR_FLAG declarations identify VIN12 after R500, P12V after L500,
  P5V after L501, A5V_IN after FB500 and VM after L200. These let ERC recognize
  supplies through passive elements; they do not establish converter performance,
  startup behavior or protection. No external DC input source was invented.
- Full native ERC now reports **2 errors and 11 warnings**. The errors are the
  external DCBUS/GND power-source declarations at U200 pins 43/1. Warnings cover
  MOTOR_A/B/C at both child and overview levels, plus C_BRAKE_REQ, VBUS_A,
  TEMP_PWR, BRK_OK and TEMP_BRK. Resolve their missing circuitry/interfaces before
  calling the hierarchy complete. The four pre-existing ignored categories are
  unchanged; no new exclusions were added.
- Native XML exports preserve all 382 components, 216 nets and pin memberships;
  reference/value/footprint/net checks against the circuit contract pass. Strict
  saved PCB parity now passes all 1,175 numbered pads: the three U200 NC names
  reflect drawing unit C, without connecting those unused outputs.
- PCB changes are limited to the three DNP attributes and those three NC names.
  All 740 segments, 113 vias, placements, pad geometry and footprint artwork are
  unchanged. No routing, DRC rerun, physical test or new logic-model run is claimed.
  Firmware, libraries, executable specifications and other variants are unchanged.

Evidence: `.scratch/schematic-corrections-20260921/` contains the verified initial
bundle, source hashes, native exports/ERC, population check, semantic comparisons
and MCP journal. The updated native PDF is
`exports/odrive-v4-power-corrections-20260921.pdf`. These are local ignored evidence,
not build dependencies. Tool limitations and the isolated MCP extensions used for
these changes are recorded in [LOG](LOG.md).

## Outstanding work

The next implementation milestone, once implementation resumes, is a complete
power protection schematic with explicitly bounded inputs and acceptance tests.
First obtain or bound R1–R6 in the [requirements register](v4-modular-56v-study.md#2-requirements-register)
(source, phase current, motor, encoder, regeneration and cooling). Resolve the
fault/threshold and interface decisions below; then implement input protection,
precharge/connectors, autonomous braking and the real OC/OV/thermal/brake
qualifiers before final placement and routing. Do not bypass the pulled-low
CORE_PROTECTIONS_OK or WAKE_PROTECTIONS_OK inputs to demonstrate arming.

Follow validation gates V1–V7 in the architecture study: netlist/physical-pin
review and worst-case budgets, controller fixture, limited-energy rail/fault and
switching tests, then control loops and full-envelope physical qualification.
The presentation review did not implement those missing circuits or perform
physical tests.

C300–C302 remain intentionally unpopulated pending analog qualification; their
native assembly flags are now set as described above. The nominal 0 Ω input
links and 47 Ω/470 pF output filters are still provisional.

CORE_PROTECTIONS_OK and WAKE_PROTECTIONS_OK currently have pull-downs and logic
consumers but no implemented protective qualifiers that drive them high. The
logic models inject these conditions; they do not prove a real shutdown path.
VBUS_A, TEMP_PWR, TEMP_BRK, C_BRAKE_REQ and BRK_OK still terminate only at J601.
The controller-supply PG threshold conflict below also remains open. None of
these conditions is resolved by the corrected ERC declarations or assembly flags.

Other remaining gates include exact passive MPNs and voltage-bias derating,
procurement, force/Kelvin land qualification, board mounting, creepage/clearance,
stackup, thermal vias, fault-threshold coordination,
library parity and silkscreen. No Gerber/assembly release, fabrication order,
motor test or 56 V energization is authorized by this checkpoint.

## Open decisions and unresolved technical conflicts

| Issue and sources | What is established / evidence needed to close |
|---|---|
| [ICD](v4-modular-56v-interface.md) ≤50 mm total signal path vs [connector placement](v4-power-connector.md) | Existing P-side distances already exceed the assumption. Establish the actual combined PCB/cable path budget and measured analog/digital margins; do not label the current link qualified. |
| ICD VIH ≥2.0 V allocation vs [Schmitt receivers](v4-power-stop-link.md) | Exact transmitter/receiver supply and temperature corners are not closed. Resolve with guaranteed limits and injection/loading review. |
| ICD 200 mA illustrative fan allowance vs this draft's 150 mA fan allocation | Different assumptions, neither measured or approved. Reconcile the auxiliary supply budget against the actual fan and transient loads. |
| [CSS4J rating](v4-modular-56v-components.md#2-sensing-and-torque-accuracy): manufacturer 8 W vs cached 4 W description | Supplied revision/terminal-temperature derating remains unconfirmed; retain the conservative study screen without declaring a board rating. |
| [Controller supply](v4-power-control-supply.md) vs ICD 4.75 V minimum | PG falling thresholds do not guarantee 4.75 V at C; OV recovery can require power removal. Qualify voltage drop, transients, thresholds and restart policy. |
| Application/protection choices | R1–R9, sensor/ADC/isolation choice, parallel FET count, current rating, source/brake/TVS/fuse coordination and passive backup energy are still open. Draft implementation does not approve them. |

No conflict is resolved by choosing the newest prose. The U616 wake equation
was resolved from the circuit contract and saved netlist: it uses
POWER_INTERFACE_OK, including controller-branch status, as documented in the
controller-supply report. The earlier RAILS_OK-only equation is superseded.

## Specifications and tool boundaries

Keep these formats and files intact. An intended-net contract can agree with a
schematic while both miss a physical failure mode. Source fields/MPNs describe
the draft; a production BOM still requires native population flags, exact passive
parts, qualification and fresh assembly eligibility.

| JSON | Role and identified consumer |
|---|---|
| [v4-power-circuits.json](../spec/v4-power-circuits.json) | Intended modular component **list**, including `reference`, `sheet`, `lib_id`, `value`, `footprint`, `nets` (`null` for NC), original construction placement and optional fields. Live schematic positions are now authoritative for presentation. Local `.scratch/modular-implementation/build_*.py` scripts used it for construction; `audit_saved_power.py` compares refs/values/footprints/nets with exported XML. Do not replay builders. No tracked standalone consumer of this format was found. |
| [v4-power-checkpoint.json](../spec/v4-power-checkpoint.json) | Recorded results and source hashes, produced by local `save_checkpoint.py`; older `update_checkpoint.py` also rewrites it and contains obsolete prose updates. Neither is a current resume command. `base_commit` is pre-rebase provenance; nested hashes identify individual runs. |
| [v4-mono-56v-pin-contract.json](../spec/v4-mono-56v-pin-contract.json) | Mono `scope` plus component **map** keyed by reference; functions/types/fields/nets/NC assertions consumed by `check_pin_contract.py`. Its `--contract` option does **not** make the differently shaped modular JSON compatible. |
| [v4-mono-56v-brake-load.json](../spec/v4-mono-56v-brake-load.json) | Conditional loads, OC and mounting assumptions consumed by `analyze_brake_load.py --spec`; preserves screening/release boundaries. |
| [v4-mono-56v-shunts.json](../spec/v4-mono-56v-shunts.json) | Structured Kelvin-shunt candidate and land-pattern evidence; no tracked runtime consumer found. Its uninstalled status applies to mono. The modular PCB contains three `Bourns_CSS4J-4026_Kelvin` footprints; land and physical qualification remain open. |
| [v4-mono-56v-brake-footprint.json](../spec/v4-mono-56v-brake-footprint.json) | Structured LTO100 candidate/package evidence; no tracked runtime consumer found. The library footprint is prepared but incorporated into neither the mono nor modular PCB. Load selection, mounting and physical qualification remain open. |
| [pg-tson-8-3-land-pattern.json](../spec/pg-tson-8-3-land-pattern.json) | Structured MOSFET package/land-pattern evidence; no tracked runtime consumer found. `Infineon_PG-TSON-8-3` is incorporated into the saved PCBs for 15 mono MOSFETs and 12 modular MOSFETs, using each project's local library. Mask, assembly, thermal and physical qualification remain open; CAD incorporation is not qualification. |
| [v4-modular-56v-procurement.json](../spec/v4-modular-56v-procurement.json) | Dated retail/catalog evidence, not a generator input or approved BOM. Its source dates, arguments, categories, tiers and raw-response hash are preserved. |

The circuit-contract audit still depends on local scratch helpers, so its
reported pass is not yet reproducible from a fresh checkout using tracked tools
alone. Promoting a reviewed read-only consumer is a separate tooling task;
changing schemas or copying all scratch scripts is not this consolidation.

| Tools | Consumer / difference; disposition |
|---|---|
| `check_modular_arm.py`, `check_modular_watchdog.py` | Both consume native XML. Watchdog imports arm's `Circuit`; it adds timer interpretation and window sequences. Keep both; a logic pass excludes the physical behaviors listed above. |
| `check_pcb_native.py`, `check_pcb_parity.py` | Native wrapper reads saved PCB with matching `pcbnew`, rebuilds connectivity without saving and calls parity's `compare`. Parity consumes XML plus footprint/pad metadata. Shared functionality is already factored, not duplicate checks to delete. |
| `check_pin_contract.py`, `check_enable_interlock.py`, `check_brake_interlock.py` | Mono assertions/logic; enable imports brake's `Circuit`. These differ from modular arm/fault semantics and reference sets. Keep separate. |
| `analyze_driver_supply.py`, `analyze_logic_supply.py`, `analyze_ov_threshold.py`, `analyze_brake_load.py` | Distinct mono netlist-based engineering screens; references and assumptions are variant-specific. Do not apply to modular without review. |
| `check_mono_firmware.py`, `build_mono_monitor.py` | Host/component/ARM compilation versus linked diagnostic-image generation; see the [firmware README](../firmware/mono56/README.md). No complete G4 controller is built. |
| `route_eval.py`, `power_eval.py`, `cell_eval.py` | Historical mono routing/placement metrics with different scopes and hard-coded net/layout assumptions. `power_eval` is not ampacity proof. `cell_eval` expects absent `tools/cellnet.json`; preserved `cellnet-m0-mono.json` and `cell-layout-winner.json` are historical inputs, not an automatically compatible repair. |
| `workflow/e2e.js` | Legacy multi-phase v3.5/dual-v4 automation with obsolete workspace defaults and mutation steps. Preserved, excluded from the current handoff. |

Possible parser/test-helper overlap across mono and modular checkers requires
variant fixtures and consumer review before refactoring. No validation script,
executable JSON, workflow or firmware source was removed or changed here.

## Tool continuity and repair provenance

Maintained setup, patches and package checks belong in
[Konnect patches](../../../docs/konnect-patches.md) and
[KiCad Backplane](../../../docs/kicad-backplane.md); do not copy their instructions
into project handoffs. All recorded CAD mutations used Konnect MCP. Native CLI
exports and saved-source inspection supplied independent read-only checks.

The initial pad-net-only audit missed an absent R211 pad and stale R302 value.
The expanded audit found both plus duplicated Datasheet/Description UUIDs.
Metadata repair preserved all other file bytes; MCP removal/resync restored
R211 after library refresh rejected `KiLib_Generator`. A later capacitor import
reproduced duplicate child IDs; explicit fresh IDs in the importer and a live
two-capacitor reimport passed uniqueness, parity and no-op synchronization.
These project observations are retained here; the shared package owns the fix.

Local journals and helpers remain in `.scratch/modular-implementation/`.
Some mutations were already applied against specific hashes. `flip_component`
needed closed-editor file mode in that tested build, and a footprint-ID change
required MCP removal/reimport. Recheck current tool/editor state before any future
mutation; never replay a script or reuse an old PID/socket as a resume procedure.
