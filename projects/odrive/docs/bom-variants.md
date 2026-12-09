# Dual-axis v4 — historical BOM and availability observations (2026-09-04)

Historical quantity-30 USD observations via jlcpcb-parts. Lines without LCSC
IDs were group estimates or outside-distributor estimates, marked ~. The original
intent was one dual-axis PCB with two populated BOM variants. This is not a mono
or modular BOM, a purchase recommendation, current stock or an assembly quote.
The 63 V capacitors and cost-driven FET substitution below are historical choices,
not qualified selections for the recovered mono or modular 56 V designs.

The original availability note called its assembly counts live. No retained
source timestamp/raw response here establishes that freshness; treat them as
reported dated observations with unresolved assembly provenance. LCSC retail,
a cached assembly catalog and actual JLCPCB assembly eligibility are different.
The [modular procurement evidence](../spec/v4-modular-56v-procurement.json) records
those distinctions explicitly for its separate 2026-09-09 study.

Historical quantity conflict: availability prose used 26 FETs/board; the variant
table used quantity 28, while its listed reference ranges name 26 devices. The
USD totals are retained observations, not a reconciled assembly BOM. Regenerate
quantities from the selected CAD variant before any future costing.

## Common core (both historical variants)

| Ref(s) | Component | LCSC | Qty | Unit | Total |
|---|---|---|---|---|---|
| U3, U4 | DRV8353RSRGZR gate driver | C506246 | 2 | 4.93 | 9.87 |
| U2 | STM32F405RGT6 | C15742 | 1 | 5.20 | 5.20 |
| U20 | LM5164DDAR buck 100 V | C477928 | 1 | 1.67 | 1.67 |
| U21 | LMR51430 buck 5 V | C5219261 | 1 | 0.60 | 0.60 |
| U22 | TLV75533PDBV LDO 3.3 V | — | 1 | ~0.20 | 0.20 |
| U23 | TPS7A2033PDBVR LDO AVCC | C2862740 | 1 | 0.17 | 0.17 |
| U34 | TCAN1042HGVDR CAN | C124014 | 1 | 1.31 | 1.31 |
| U11 | TMUX1204DGSR mux | C2840022 | 1 | 0.44 | 0.44 |
| U51 | INA181A2IDBVR | C2058784 | 1 | 0.24 | 0.24 |
| U30-U32 | TPS2553DDBVR 5 V limiters | C521201 | 3 | 0.13 | 0.38 |
| U24 | TPS3840DL30DBVR supervisor | C2862542 | 1 | 0.68 | 0.68 |
| U50 | UCC27517A brake driver (UMW clone, historical proposal) | C20623192 | 1 | 0.13 | 0.13 |
| D1 | STPS41H100CG-TR crowbar | C2688543 | 1 | 1.22 | 1.22 |
| J8 | USB4105-GF-A USB-C | C3025063 | 1 | 0.73 | 0.73 |
| U33 | USBLC6-2SC6 | — | 1 | ~0.10 | 0.10 |
| U38-U41 | TPD4E05U06 ESD arrays | — | 4 | ~0.20 | 0.80 |
| U35-U37, U40 | SN74LVC2G17 ×3 + 1G125 | — | 4 | ~0.13 | 0.53 |
| U12-U15 | OV logic (1G04/06/08, TLV7031 ×2, TLV431) | — | 6 | ~0.20 | 1.20 |
| U10 | TLV9062 buffer VBUS | — | 1 | ~0.30 | 0.30 |
| D40 | NUP2105L TVS CAN | — | 1 | ~0.25 | 0.25 |
| various | PESD/BAT54S/BZT52/LED | — | ~8 | — | ~0.60 |
| Y1 | Crystal 8 MHz 5032 | — | 1 | ~0.30 | 0.30 |
| R_BRK | Brake shunt 2 mΩ 2512 | — | 1 | ~0.50 | 0.50 |
| — | Passives (~180 positions 0402-1210; dominated by 26× 2.2 µF X7R) | — | — | — | ~13.00 |
| J9-J11, J7 | JST-GH 6p ×3 + 4p ×2 (clones, historical proposal) | — | 5 | ~0.30 | 1.50 |
| J1, J4, J5 | Power terminals 10.16/7.62 mm | — | 4 | ~1.30 | 5.20 |
| J2 | SWD FTSH-105 (1.27 mm clone, historical proposal) | — | 1 | ~1.50 | 1.50 |
| — | DIP switch, jumpers, header GPIO | — | — | — | ~1.00 |
| **Common subtotal** | | | | | **≈ 48.4** |

## 24 V variant differences

| Ref(s) | Component | LCSC | Qty | Unit | Total |
|---|---|---|---|---|---|
| Q10-Q21, Q30-Q41, Q50-Q51 | **BSC016N06NS** 60 V 1.6 mΩ (historical substitute for NVMFS5C628NL, reported out of stock) | C454269 | 28 | 0.84 | 23.59 |
| R23-R28 | CSS2H-2512R-1L00F 1 mΩ | C4175647 | 6 | 0.40 | 2.41 |
| D2 | SMDJ28A TVS bus | C42371721 | 1 | 0.14 | 0.14 |
| C4-C11 | 470 µF/35 V low-ESR | — | 8 | ~0.15 | 1.20 |
| F1 | Littelfuse MEGA 50 A/32 V (Mouser) | — | 1 | ~3.00 | 3.00 |
| R_BRAKE | 50 Ω TO-263 PWR263S (Mouser) | — | 1 | ~3.90 | 3.90 |
| **Subtotal 24V** | | | | | **≈ 34.2** |
| **TOTAL 24V** | | | | | **≈ 82.6 $/board** |

## 56 V variant differences

| Ref(s) | Component | LCSC | Qty | Unit | Total |
|---|---|---|---|---|---|
| Q10-Q21, Q30-Q41, Q50-Q51 | **BSC060N10NS3G** 100 V 6 mΩ (repick: OptiMOS 3 vs OptiMOS 5, −75 $) | C501504 | 28 | 1.02 | 28.68 |
| R23-R28 | **WSLP2512L5000FEA** 0.5 mΩ (historical substitute for CSS2H-L500F, reported out of stock) | C844296 | 6 | 0.25 | 1.52 |
| D2 | SMDJ58A TVS bus | C5267383 | 1 | 0.14 | 0.14 |
| C4-C11 | 220 µF/63 V low-ESR (SMD KNSCHA or similar; historical estimate) | C7471900 | 8 | 0.13 | 1.06 |
| F1 | Littelfuse MEGA 60 A/70 V (Mouser) | — | 1 | ~3.40 | 3.40 |
| R_BRAKE | 150 Ω TO-263 PWR263S (Mouser; one unit reported at LCSC) | C4270818 | 1 | ~3.90 | 3.90 |
| **Subtotal 56V** | | | | | **≈ 38.7** |
| **TOTAL 56V** | | | | | **≈ 87.1 $/board** |

## Historical assembled-board projection (2026-09, before layout)

| Item | Two boards | Five boards |
|---|---|---|
| Components (56 V) | 87 $ | 87 $ |
| Four-layer PCB, 2 oz (allocated per board) | 25 $ | 12 $ |
| Assembly + Extended fees (~55 refs, per board) | 90-120 $ | 45-60 $ |
| Estimated shipping + VAT | 25 $ | 15 $ |
| **Per assembled board** | **≈ 225-260 $ (~210-240 €)** | **≈ 160-175 $ (~150-165 €)** |

The historical estimate put 24 V about $4–5 below 56 V after the FET repick.
The original note estimated about 19 W/motor at 40 A RMS for the 6 mΩ pair,
versus about 10 W for OptiMOS 5, and called the difference irrelevant below
about 25 A. That relevance claim and footprint interchangeability were not
qualified; retain the figures only as historical estimates. A final quote,
thermal qualification and exact package checks remain necessary.

## Availability observations merged from the former availability note

The original availability note reported a 110-line-group BOM exercise, with
USD prices at quantities 10–30. Its inventory-pool claims are subject to the
provenance limitation above; differing prices from the quantity-30 tables are
retained observations, not refreshed quotations.

### Historical proposed substitutions — compatibility not qualified

| BOM line | Spec'd | Stock | Substitute | Stock | Price |
|---|---|---|---|---|---|
| 24V bridge FETs (26/board) | NVMFS5C628NL (C900447) | **0** | **BSC016N06NS** (C454269, Infineon, 60 V, 1.6 mΩ, TDSON-8FL 5×6) | 3 072 | $0.84 |
| 56V phase shunts 0.5 mΩ (6/board) | CSS2H-2512R-L500F (C2073667) | **1** | **WSLP2512L5000FEA** (C844296, Vishay Power Metal Strip 2512) | 355 | $0.22 |

- BSC016N06NS was named as an alternate in the old design; the note claimed
  matching voltage/resistance assumptions and a fourfold lower list price.
  This was not a complete electrical/package qualification.
- The note identified a WSLP2512/CSS2H Kelvin-geometry difference and required
  checking both the land pattern and power rating (0.8 W at the historical
  40 A screening point) before freezing a BOM.

### Reported limited inventory on 2026-09-04

| Part | Assembly stock | Note |
|---|---|---|
| STM32F405RGT6 (C15742) | 29 (retail 4 058) | Retail depth does not establish JLCPCB assembly availability |
| BSC027N10NS5 (C534315, 56V FETs) | 99 | Historical count; no assembly allocation established |
| TPS3840DL30DBVR (C2862542) | 149 | Historical observation; recheck eligibility |
| UCC27517A | 2 796 — **clones only** (UMW C20623192) | TI original was reported absent; clone was proposed, not qualified or approved; any alternative needs review |

### Other reported counts on 2026-09-04

DRV8353RSRGZR C506246 (1 590, $5.25) · LM5164DDAR C477928 (6 260) · LMR51430
C5219261 (7 890) · TCAN1042HGVDR C124014 (1 405) · STPS41H100CG-TR C2688543 (1 007)
· SMDJ28A C42371721 (7 342) · USB4105-GF-A C3025063/C5184243 (3 241) · TMUX1204DGSR
C2840022 (10 187, VSSOP-10/MSOP-10 match was claimed, not qualified) · INA181A2IDBVR C2058784
(26 695) · TPS7A2033PDBVR C2862740 (52 542) · TPS2553DDBVR C521201 (22 579) ·
CSS2H-2512R-1L00F C4175647 (688, the 24V 1 mΩ shunt)

### Historical hand-assembly assumptions

MEGA bolt-down fuse + holder, Phoenix 10.16 mm power terminal blocks, FTSH-105 SWD
header. These are through-hole/mechanical parts on the hand-assembly side of the
old plan. The note assumed abundant JST-GH-class alternatives without exact
variant qualification. Commodity logic/ESD (74LVC*, USBLC6, TPD4E05U06, NUP2105L, PESD*, BAT54S,
8 MHz crystal) not individually queried — assumed multi-source; no availability evidence recorded.

### Cost snapshot (semiconductors, per 24V board, qty-30 pricing)

2× DRV8353RS ≈ $10.5, STM32F405 ≈ $5.2, 26× FET ≈ $22, remaining ICs ≈ $8-10
→ **≈ $45-50/board in active silicon**, before passives, connectors and the board
itself. Consistent with the design doc's cost expectations.
