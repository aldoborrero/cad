# ODrive — modular 56 V controller

The current development direction is a single-axis controller for a direct-drive
sim-racing wheel, split into power and control boards. The power-board draft
exists; the custom control board and G4 firmware port do not. Hardware remains
incomplete and unvalidated on a bench. The power schematic has been reorganized
for human review; electrical completion and routing remain pending.

## Start here and maintain one source per topic

| Topic | Primary source |
|---|---|
| Resume work, branch and phase boundary | [Current handoff](docs/HANDOFF.md) |
| Modular architecture, requirements R1–R9 and validation gates V0–V7 | [Architecture study](docs/v4-modular-56v-study.md) |
| Power/control signal behavior, timing and electrical allocations | [Draft interface](docs/v4-modular-56v-interface.md) |
| Component comparisons and qualification rationale | [Components](docs/v4-modular-56v-components.md) |
| Dated stock/price observations | [Procurement JSON](spec/v4-modular-56v-procurement.json); source interpretation in the component study |
| Implemented blocks, evidence limits, open decisions and next implementation step | [Power implementation status](docs/v4-power-implementation.md) |
| Recorded validation results | [Checkpoint JSON](spec/v4-power-checkpoint.json); scope and source-hash caveats in implementation status |
| Engineering history and consolidation inventory | [Chronological log](docs/LOG.md) |

Requirements express intent. KiCad/firmware files establish what is implemented.
A validation result applies only to its stated sources, model and test scope.
Neither a specification nor a passing logic model establishes a working board.
There is no released modular assembly BOM or established current rating.

## Variants and directories

| Files | Role and relationship |
|---|---|
| [kicad/odrive-v3.5](kicad/odrive-v3.5/) | Upstream schematic reconstruction and audit baseline. A blank PCB scaffold exists; it is not a recreated v3.5 layout. See [audit](docs/v3.5-weaknesses.md). |
| [kicad/odrive-v4](kicad/odrive-v4/) | Earlier dual-axis redesign, with PCB placement experiments including `odrive-v4-2side.kicad_pcb`. Historical [design](docs/v4-design.md), [BOM observations](docs/bom-variants.md) and [F405 port survey](docs/firmware-port.md); not the modular board. |
| [kicad/odrive-v4-mono](kicad/odrive-v4-mono/) | Integrated single-axis power/control board, stopped after electrical recovery. [Recovery index](docs/v4-mono-56v-implementation.md) links the retained measurements and remaining defects. |
| [kicad/odrive-v4-power](kicad/odrive-v4-power/) | Current modular power-board draft with local libraries, incomplete protection and partial routing. |
| `kicad/odrive-v4-control/` | Proposed only; no such project exists yet. |
| [firmware/mono56](firmware/mono56/) | F405 components and inhibited diagnostics for mono; reusable reference, not a modular G474 port or complete FOC controller. |
| [spec](spec/) and [tools](tools/) | Contracts, recorded evidence and distinct validation/analysis tools; [roles and consumers](docs/v4-power-implementation.md#specifications-and-tool-boundaries). |
| [workflow/e2e.js](workflow/e2e.js) | Historical v3.5→dual-v4 automation with legacy workspace defaults and mutation/fabrication phases. Not the modular resume procedure; do not replay it. |

Retained `v4-mono-56v-*.md` reports describe their own checkpoints; their counts
and next steps do not override the modular status. The calibration-to-timing
“handoff” describes firmware ownership transfer, not another session handoff.
[Routing experiments](docs/routing-strategy.md) preserve useful failed approaches.
Earlier document versions are in Git; no archive copy is needed.

Shared tools are maintained in [Konnect patches](../../docs/konnect-patches.md),
[KiCad Backplane](../../docs/kicad-backplane.md) and [nix/](../../nix/).
Ignored `.scratch/`, editor histories and `exports/` are local evidence, may be
absent in another worktree, and are not build inputs. Preserve them.

Upstream provenance: [ODriveHardware](https://github.com/madcowswe/ODriveHardware).
The pinned F405 firmware baseline is documented in the
[firmware README](firmware/mono56/README.md).
