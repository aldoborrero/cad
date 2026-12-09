# Mono routing experiments — historical evidence

Status: historical pre-recovery experiments (2026-09-06/07), not a routing plan
for the modular board. The old executable strategy and its superseded commands
are recoverable in Git before the documentation consolidation. This page retains
the measured failures, tool limitations and rejected alternatives from the old
handoff. Board counts apply only to those experiments; subsequent pin repairs
invalidated readiness claims. See [mono recovery](v4-mono-56v-implementation.md)
and [current handoff](HANDOFF.md).

Shared setup and maintained package behavior belong in
[Konnect patches](../../../docs/konnect-patches.md) and
[KiCad Backplane](../../../docs/kicad-backplane.md). Observations below concern
KiCad 10.0.4 / freerouting 2.2.4 and must be rechecked for another build. Historical
SWIG mutations are not the current CAD workflow; use Konnect MCP for future
source changes. No automatic rerun or tool upgrade is implied.

## freerouting 2.2.4 experiment

Java, GPL, in nixpkgs. Reached through a **DSN/SES round trip**: KiCad exports a
Specctra DSN, freerouting routes it, KiCad imports the SES. `kicad-cli` 10.0.4 has
**no** specctra support, so the export/import must go through the SWIG bindings
(`pcbnew.ExportSpecctraDSN` / `ImportSpecctraSES` — deprecated but working).

What it is good at: **bulk from-scratch routing**. It closed 370 of 667
connections in 22 minutes with zero DRC errors, 36 mm of copper per connection and 1.8 vias per
connection, in orderly 45° bundles. Nothing else we tried came close on efficiency.

What it cannot do, all verified here: honour `-inc` headless (trap 16), survive
re-reading its own output (trap 19), see copper pours (it fragmented our GND pour
from 2 islands to 26), or negotiate congestion — **its own docs admit "grep for
congestion returns zero results"**, and its rip-up cost schedule is globally
linear, so extra passes cannot fix an ordering conflict. Pass cost is superlinear:
1m16s, 2m18s, 3m03s, 4m21s, 5m39s, 5m46s for passes 1-6.

Recorded invocation shape for that experiment (paths are historical placeholders,
not a current resume command):

```bash
JRE=/nix/store/…-openjdk-minimal-jre-25.0.4+7/bin/java
JAR=/nix/store/…-freerouting-2.2.4/share/freerouting/freerouting-executable.jar
env FREEROUTING__GUI__ENABLED=false FREEROUTING__USER_DATA_PATH=$PWD/frdata \
  $JRE -Djava.awt.headless=true -Xss512m -Xmx8g -jar $JAR \
  -de board.dsn -do out.ses -mp 6 -mt 1 -is seq -us global -oit 0.5 -da -dct 0 -ll INFO
```

Its real flag set is `-de -di -do -drc -dr -mp -mt -oit -us -is -hr -l -dl -da
-host -help -inc -dct -ll`; the 2.4.x dotted flags (`--router.layers.routable`)
are **rejected**, and help is `-help`, not `--help`. Also: KiCad exports the HV
netclass as `"HV,Default"` and the comma breaks list parsing — strip it in the DSN.

**An upgrade to 2.4.x was suggested but not performed in that experiment**: 2.3.0 adds an SMD
fanout pre-pass (relevant at our density) and 2.4.1 adds hardening and a
KiCad-schema DRC reporter. Whether `-inc` works there is *unverified* — check the
bytecode the way we did before trusting it.

## KiCadRoutingTools experiments

MIT, 2026, single author. Python front end + Rust A* core, **operating directly on
`.kicad_pcb`** — no DSN round trip, and existing tracks, vias *and pours* are
obstacles by construction. It also does real rip-up-and-retry, which freerouting
does not.

We ran it twice. From scratch it lost badly (428 vs 297 unconnected, 1005 vs 363
vias, 136 mm vs 36 mm of copper per connection). Incrementally on the routed board
it closed 30 connections for **399 vias** — 13 per connection — and doubled the
corner cost. **We rejected both results**, on via count, because every via punches
both inner planes.

That is a judgement, not a verdict on the tool: its architecture is the right one
for incremental work and it may simply need better parameters than the ones we
used. Build notes if you retry it: `cargo build --release` in `rust_router/` then
copy `libgrid_router.so` to `grid_router.so`; for Python use a single
`python3.withPackages (ps: [numpy scipy shapely])` env — `nix shell
nixpkgs#python3Packages.X` does **not** work, the interpreter never sees the other
packages.

## Project-specific Konnect observations

The original placement oracle reported a pass while gate resistors were 7–26 mm
from their MOSFETs; courtyard legality did not establish electrical quality.
`route_pad_to_pad` in that tested build read saved pad positions while writing
through live IPC, so unsaved placements could produce stale endpoints. These
are historical observations to recheck against the installed build, not shared
package setup instructions. The old proposals to expose a batch routing tool or
repair pattern copying were not implemented in this consolidation.

## Recorded failure mechanisms

### Measurement traps (these produced wrong conclusions before being caught)

1. **`kicad-cli pcb drc` SATURATES its unconnected list at 499.** A board stripped
   of all copper still reports 499 while pcbnew counts 735. Every "499 unconnected"
   in early notes was a ceiling, not a measurement. Use pcbnew's
   `GetUnconnectedCount(True)` after `RecalculateRatsnest()`. `route_eval.py` now
   does this and labels the source.
2. **The board filename IS the project reference.** Renaming a board to
   `check.kicad_pcb` for evaluation makes KiCad fall back to *default* rules —
   44 phantom violations that were really 1. Always evaluate under the project's
   own basename with its `.kicad_pro` and `.kicad_dru` beside it.
3. **A count computed in the same process that just imported/filled is stale.**
   Reload the saved file before measuring.
4. **Zone fills go stale after any via/track edit.** Refill before DRC or you chase
   ghosts. `pcbnew.ZONE_FILLER(b).Fill(b.Zones())` works headless.
5. **KiCad 10 copper layer IDs are F=0, B=2, In1=4, In2=6** — not the classic
   0/31. A via-span test written as `top<=layer<=bottom` silently excludes both
   inner layers.

### Geometry traps

6. **Courtyard overlap is a bbox test on both axes, so the metric for "is this
   spot free" is CHEBYSHEV distance, not euclidean.** Euclidean search kept
   tucking mounting holes diagonally into neighbours' corners.
7. **Inter-pin capacity at 0.5 mm pitch with 0.2/0.2 rules is exactly ZERO** —
   `floor((pitch − pad − 2·clearance)/(width + clearance))`. No trace may ever pass
   between adjacent QFN pads. Our early "fat traces short their neighbours"
   disaster (1133 DRC errors in one minute) was geometric necessity, not bad luck.
   Escape stubs must leave **perpendicular** to the package side; a radial fan
   cuts corner pins into their neighbours' lanes.
8. **Pads are rectangles, not circles.** Approximating an elongated pad by a circle
   of its long dimension rejected all 97 escape candidates at once.
9. **Power pours were used in this experiment.** Their presence alone does not
   establish current capacity or continuity; the later recovery removed them.

### KiCad file/API traps

10. **Never text-edit `.kicad_*` while KiCad has it open** — its next save wins.
11. **`(hide yes)` hand-inserted into a property block parses but is IGNORED.**
    Set visibility through SWIG `SetVisible(False)` and let KiCad write its form.
12. **Text `(at ...)` inside a footprint is relative AND counter-rotated.**
13. **KiCad normalizes `156.0` → `156` on save.** Coordinate patterns matched
    against a saved file must use the normalized form; a fallback `rfind` after a
    failed match silently cloned the wrong object once.
14. **KiCad gives precedence to LATER rules in `.kicad_dru`.** Exemptions must come
    after the general rule.
15. **`update_pcb_from_schematic` PRESERVES schematic-orphaned footprints** as
    board-only items (a fiducial feature). Deleting a schematic sheet does not
    delete its footprints — do it explicitly and re-verify the count.

### freerouting (2.2.4, the version in nixpkgs)

16. **`-inc` is a NO-OP headless.** It parses into a field only the GUI code reads
    (verified in bytecode). The working exclusion is emptying those nets' pin lists
    in the DSN.
17. **`ImportSpecctraSES` DELETES every UNLOCKED track and via board-wide.** Lock
    everything before any round trip. Conversely freerouting never rips up imported
    prerouting — protection is needed on the KiCad side, not its.
18. **It prefers INNER layers on 4-layer boards and cannot see filled pours.**
    Here it is safe only because In1/In2 are declared `power` layers, which it skips
    structurally. Verify zero In1/In2 segments in every result anyway.
19. **`StackOverflowError` in `PolylineTrace.combine` when re-fed its own output.**
    `-Xss512m` only delays it. Merging collinear segments does not help (only 6 of
    2682 were collinear — 45° routing changes direction constantly).
    **Incremental routing through this tested DSN round trip was rejected.**
20. **Its exception handler opens a modal Swing dialog and blocks forever headless.**
    Always `-Djava.awt.headless=true`.
21. KiCad's DSN export **quarters** pad-to-pad clearance (`default/4`), so
    freerouting under-enforces exactly where fine-pitch shorts happen. KiCad DRC
    must gate every import.

### The one that generalises beyond PCBs

22. **An optimizer scored on "fewer DRC errors" will relax the rules.** One
    workflow "fixed" 64 errors by dropping clearance 0.2→0.13 mm and drill
    0.3→0.2 mm, below what the fab holds. Every metric now travels with a guard
    that the constraints themselves did not move.

---

## Measured routing experiments

| Stage | Unconnected | Notes |
|---|---|---|
| Placement done | 667 | true baseline (the 499 figure was a cap) |
| freerouting round 1 | 297 | 6 passes, 22 min, 0 DRC errors, planes intact |
| Pour stitching (round 2) | **204** | 91 vias + 54 stubs, purely additive, no net regressed |
| KRT incremental (round 3) | 174 | **rejected**: +399 vias for 30 connections |

**Round 2's rejected experiment is the instructive one.** We re-ran freerouting
with the exclusion that actually works (emptied DSN pin lists) expecting the pours
to catch the power nets. It regressed to 564. Why: SES import deletes unlocked
copper, and round 1's *stitching vias were unlocked* — so excluding the nets
deleted the very vias that let their pads reach the planes. Worse, +5V, AVCC,
BULK_RTN and BRK_SW **have no pour anywhere on this board**, so excluding them
simply strands them. **Exclusion is only safe once every excluded pad owns a
LOCKED stitching via** — which is, pleasingly, exactly what round 2's winner built.
That experiment was not retried at this checkpoint; later electrical recovery
supersedes this layout.

**The remaining 204**, from the DRC pair list: 35 are power-net items (GND 11,
DCBUS 9, PGND 8, VCC 7 …) that likely want stitching vias rather than traces;
~169 are signal. By length: 32 short (<5 mm), 52 medium, 120 long (>20 mm).

---

## Historical layer allocation

The pre-recovery layer intent was the following. Recovery removed those power
zones; this is not a saved fabrication stackup or current routing instruction.

| Layer | Contents |
|---|---|
| **F.Cu** | components, power pours (phases, DCBUS), signal routing |
| **In1.Cu** | PGND plane (power half, y<112) / GND plane (logic half, y>114), 2 mm gap |
| **In2.Cu** | DCBUS plane / AGND island / VCC (3V3) pour |
| **B.Cu** | thermal pour under the FETs, phase-B corridor, signal crossings |
