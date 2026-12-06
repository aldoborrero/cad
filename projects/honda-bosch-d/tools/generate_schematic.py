"""Create the review schematic. Uses factual pin data, not Honda artwork.

The native KiCad schematic is the editable deliverable. Rerunning this script
replaces its layout; preserve any manual changes before regenerating.
"""

import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "kicad"
NAME = "honda-bosch-d"
LIB = "HarnessD"


def uid(key):
    return str(uuid5(NAMESPACE_URL, f"honda-bosch-d/review-a/{key}"))


def q(value):
    return json.dumps(str(value), ensure_ascii=False)


def n(value):
    return f"{value:.4f}".rstrip("0").rstrip(".")


def effect(size=1.27, left=False, hide=False, bold=False):
    return (
        f"(effects (font (size {size} {size}){' (bold yes)' if bold else ''})"
        + (" (justify left)" if left else "")
        + (" (hide yes)" if hide else "")
        + ")"
    )


def prop(key, value, x=0, y=0, hide=False):
    return f"(property {q(key)} {q(value)} (at {n(x)} {n(y)} 0) {effect(hide=hide)})"


# Logical pin placement follows the physical wires; cavity views below give
# the actual housing geometry. Coordinates are relative to each symbol origin.
ROWS = [0, 10.16, 20.32, 30.48, 40.64, 50.8]
PIN_LAYOUT = {}
for name, side, active, unused in [
    ("Molex12", 1, [4, 6, 8, 9, 10, 11, 1, 2], [3, 5, 7, 12]),
    ("MX34M12", -1, [1, 7, 4, 10, 3, 9, 5, 6], [2, 8, 11, 12]),
]:
    layout = {
        pin: (side * 7.62, dy, 180 if side == 1 else 0)
        for pin, dy in zip(active, ROWS + [99.06, 109.22])
    }
    layout.update(
        {
            pin: (side * 7.62, 63.5 + i * 7.62, 180 if side == 1 else 0)
            for i, pin in enumerate(unused)
        }
    )
    PIN_LAYOUT[name] = layout
PIN_LAYOUT["Molex18"] = {
    **{pin: (-33.02, dy, 0) for pin, dy in zip([2, 1, 4, 6, 8, 7], ROWS)},
    **{pin: (33.02, dy, 180) for pin, dy in zip([14, 17, 16, 18, 9, 11], ROWS)},
    3: (-33.02, 63.5, 0),
    5: (-33.02, 76.2, 0),
    13: (33.02, 63.5, 180),
    15: (33.02, 76.2, 180),
    10: (-10.16, 88.9, 90),
    12: (10.16, 88.9, 90),
}


def library_symbol(name, count=0):
    items = [
        f"(symbol {q(name)} (pin_names (offset 0) (hide yes))",
        "(exclude_from_sim no) (in_bom yes) (on_board yes)",
        prop("Reference", "J" if count else "JP", y=5.08),
        prop("Value", name, y=2.54),
        prop("Footprint", "", hide=True),
        prop("Datasheet", "", hide=True),
        prop(
            "Description",
            "Logical pin order; see wire-entry cavity view. No PCB footprint.",
            hide=True,
        ),
    ]
    if count:
        half_width, bottom = (25.4, -81.28) if name == "Molex18" else (2.54, -111.76)
        items += [
            f"(symbol {q(name + '_0_1')} (rectangle (start {n(-half_width)} 2.54) "
            f"(end {n(half_width)} {n(bottom)}) "
            "(stroke (width 0.254) (type default)) (fill (type background))))",
            f"(symbol {q(name + '_1_1')}",
        ]
        for pin, (x, dy, angle) in PIN_LAYOUT[name].items():
            length = 7.62 if name == "Molex18" else 5.08
            items.append(
                f"(pin passive line (at {n(x)} {n(-dy)} {angle}) (length {n(length)}) "
                f"(name {q('P' + str(pin))} {effect()}) (number {q(pin)} {effect()}))"
            )
        items.append(")")
    else:
        items.append(f"(symbol {q(name + '_0_1')}")
        for x in (-2.54, 2.54):
            items.append(
                f"(circle (center {x} 0) (radius 0.5) (stroke (width 0.254) (type default)) (fill (type none)))"
            )
        items += [")", f"(symbol {q(name + '_1_1')}"]
        for pin, x, angle in [(1, -7.62, 0), (2, 7.62, 180)]:
            items.append(
                f"(pin passive line (at {x} 0 {angle}) (length 4.58) "
                f"(name {q(pin)} {effect()}) (number {q(pin)} {effect()}))"
            )
        items.append(")")
    items.append(")")
    return "\n".join(items)


SYMBOLS = {"Molex12": 12, "MX34M12": 12, "Molex18": 18, "WireLinkOption": 0}
symbols = {name: library_symbol(name, count) for name, count in SYMBOLS.items()}
root_id = uid("root")
parts = [
    f'(kicad_sch (version 20250610) (generator "eeschema") (generator_version "10.0") '
    f'(uuid {q(root_id)}) (paper "A3")',
    '(title_block (title "Honda Bosch D - cable assembly proposal") (date "2026-09-22") '
    '(rev "A - REVIEW") (company "CR-V e:HEV Europe / comma hardware review") '
    '(comment 1 "Document-checked wiring; vehicle validation pending"))',
    "(lib_symbols "
    + "\n".join(
        s.replace(f"(symbol {q(name)}", f"(symbol {q(LIB + ':' + name)}", 1)
        for name, s in symbols.items()
    )
    + ")",
]
counter = 0


def next_uid(kind):
    global counter
    counter += 1
    return uid(f"{kind}-{counter}")


def text(value, x, y, size=1.27, bold=False):
    parts.append(
        f"(text {q(value)} (at {n(x)} {n(y)} 0) {effect(size, left=True, bold=bold)} (uuid {q(next_uid('text'))}))"
    )


def line(x1, y1, x2, y2):
    parts.append(
        f"(polyline (pts (xy {n(x1)} {n(y1)}) (xy {n(x2)} {n(y2)})) "
        f"(stroke (width 0.254) (type default)) (fill (type none)) (uuid {q(next_uid('line'))}))"
    )


def wire(x1, y1, x2, y2):
    parts.append(
        f"(wire (pts (xy {n(x1)} {n(y1)}) (xy {n(x2)} {n(y2)})) "
        f"(stroke (width 0) (type default)) (uuid {q(next_uid('wire'))}))"
    )


def instance(ref, name, value, x, y, dnp=False, angle=0):
    parts.append(
        f"(symbol (lib_id {q(LIB + ':' + name)}) (at {n(x)} {n(y)} {angle}) (unit 1) "
        f"(exclude_from_sim no) (in_bom yes) (on_board yes) (dnp {'yes' if dnp else 'no'}) "
        f"(uuid {q(uid(ref))})"
    )
    parts.extend(
        [
            prop("Reference", ref, x, y + 7.62 if dnp else y - 10.16),
            prop("Value", value, x, y + 12.7 if dnp else y - 5.08),
            prop("Footprint", "", x, y, True),
            prop("Datasheet", "", x, y, True),
        ]
    )
    for pin in range(1, (SYMBOLS[name] or 2) + 1):
        parts.append(f"(pin {q(pin)} (uuid {q(uid(ref + '-pin-' + str(pin)))}))")
    parts.append(
        f"(instances (project {q(NAME)} (path {q('/' + root_id)} "
        f"(reference {q(ref)}) (unit 1)))) )"
    )


NETS = {
    "J1": {
        1: "HTR_GND",
        2: "HTR_PWR",
        4: "CAR_IGN",
        6: "CAR_GND",
        8: "CAR_FCAN_H",
        9: "CAR_FCAN_L",
        10: "CAR_ACC_H",
        11: "CAR_ACC_L",
    },
    "J2": {
        1: "CAM_IGN",
        3: "CAM_ACC_H",
        4: "CAM_FCAN_H",
        5: "HTR_GND",
        6: "HTR_PWR",
        7: "CAM_GND",
        9: "CAM_ACC_L",
        10: "CAM_FCAN_L",
    },
    "J3": {
        1: "CAR_GND",
        2: "CAR_IGN",
        3: "TERM0_H",
        4: "CAR_FCAN_H",
        5: "TERM0_R",
        6: "CAR_FCAN_L",
        7: "CAR_ACC_L",
        8: "CAR_ACC_H",
        9: "CAM_ACC_H",
        11: "CAM_ACC_L",
        13: "TERM2_L",
        14: "CAM_IGN",
        15: "TERM2_R",
        16: "CAM_FCAN_H",
        17: "CAM_GND",
        18: "CAM_FCAN_L",
    },
}

text("HONDA BOSCH D  |  CR-V e:HEV / 12-way camera", 20, 18, 2.4, True)
text(
    "REVIEW PROPOSAL - E003909 pin data + comma harness v3. Not vehicle-tested. Name subject to comma approval.",
    20,
    25,
    1.4,
)
line(20, 30, 400, 30)
POSITIONS = {
    "J1": ("Molex12", 40.64),
    "J3": ("Molex18", 213.36),
    "J2": ("MX34M12", 365.76),
}
for ref, name, value, x, title in [
    ("J1", "Molex12", "501646-1200", 40.64, "VEHICLE / BOSCH A ADAPTER"),
    ("J3", "Molex18", "501646-1800", 213.36, "COMMA HARNESS BOX v3"),
    ("J2", "MX34M12", "MX34M12SF1", 365.76, "CAMERA / 12P FEMALE"),
]:
    text(title, x - (35 if ref != "J1" else 20), 38, 1.4, True)
    instance(ref, name, value, x, 60.96)
    for pin, (dx, dy, _) in PIN_LAYOUT[name].items():
        if pin not in NETS[ref]:
            parts.append(
                f"(no_connect (at {n(x + dx)} {n(60.96 + dy)}) "
                f"(uuid {q(uid(ref + '-nc-' + str(pin)))}))"
            )


def endpoint(ref, pin):
    name, x = POSITIONS[ref]
    dx, dy, _ = PIN_LAYOUT[name][pin]
    return x + dx, 60.96 + dy


# Continuous KiCad wires, with graphical annotations (no electrical labels).
for ref, pins, box_pins, names in [
    (
        "J1",
        [4, 6, 8, 9, 10, 11],
        [2, 1, 4, 6, 8, 7],
        [
            "IG1 / 12V",
            "GND",
            "F-CAN H / CAN0 H",
            "F-CAN L / CAN0 L",
            "ACC-CAN H / CAN1 H",
            "ACC-CAN L / CAN1 L",
        ],
    ),
    (
        "J2",
        [1, 7, 4, 10, 3, 9],
        [14, 17, 16, 18, 9, 11],
        [
            "IG1 / 12V",
            "GND",
            "F-CAN H / CAN2 H",
            "F-CAN L / CAN2 L",
            "ACC-CAN H / CAN1 H",
            "ACC-CAN L / CAN1 L",
        ],
    ),
]:
    for pin, box_pin, name in zip(pins, box_pins, names):
        x1, y1 = endpoint(ref, pin)
        x2, y2 = endpoint("J3", box_pin)
        assert abs(y1 - y2) < 0.001
        wire(x1, y1, x2, y2)
        text(name, min(x1, x2) + 8, y1 - 2.2, 1.3)

for left, right, name in [
    (1, 5, "C_HTR_GND / direct vehicle-to-camera conductor"),
    (2, 6, "C_HTR_PWR / direct vehicle-to-camera conductor"),
]:
    x1, y1 = endpoint("J1", left)
    x2, y2 = endpoint("J2", right)
    wire(x1, y1, x2, y2)
    text(name, 105, y1 - 2.2, 1.3)

for ref, x, pin1, pin2, angle, value in [
    ("JP1", 132.08, 3, 5, 0, "3-5 / DNP"),
    ("JP2", 294.64, 13, 15, 180, "13-15 / DNP"),
]:
    instance(ref, "WireLinkOption", value, x, 137.16, True, angle)
    outer = x - 7.62 if angle == 0 else x + 7.62
    inner = x + 7.62 if angle == 0 else x - 7.62
    px, py = endpoint("J3", pin1)
    wire(px, py, outer, py)
    wire(outer, py, outer, 137.16)
    px, py = endpoint("J3", pin2)
    wire(px, py, inner, 137.16)

text(
    "ONE PHYSICAL\n18-WAY PLUG\n\nBox circuits are\nexternal to this\ncable schematic.",
    191,
    88,
    1.2,
)
text(
    "Symbol pin order follows wires. X = no terminal fitted. JP1 / JP2: alternative links, both DNP pending termination measurements.",
    20,
    181,
    1.2,
)


def cavity_view(x, y, upper, lower):
    text("WIRE ENTRY VIEW / LATCH UP", x, y - 5, 1.1, True)
    width = len(upper) * 7.2
    line(x, y, x + width, y)
    line(x, y + 14, x + width, y + 14)
    line(x, y, x, y + 14)
    line(x + width, y, x + width, y + 14)
    line(x + width / 2 - 5, y, x + width / 2 - 5, y - 2)
    line(x + width / 2 + 5, y, x + width / 2 + 5, y - 2)
    line(x + width / 2 - 5, y - 2, x + width / 2 + 5, y - 2)
    for row, pins in enumerate((upper, lower)):
        for i, pin in enumerate(pins):
            text(str(pin), x + i * 7.2 + 1.6, y + 4 + row * 6, 1.27)


cavity_view(23, 195, [12, 10, 8, 6, 4, 2], [11, 9, 7, 5, 3, 1])
cavity_view(182, 195, [18, 16, 14, 12, 10, 8, 6, 4, 2], [17, 15, 13, 11, 9, 7, 5, 3, 1])
cavity_view(327, 195, [1, 2, 3, 4, 5, 6], [7, 8, 9, 10, 11, 12])
text("J1 / to reused Bosch A PCB", 23, 215, 1.2)
text("J3 / to existing harness box v3", 182, 215, 1.2)
text("J2 / to camera", 327, 215, 1.2)
line(20, 221, 400, 221)

text("BOSCH A ADAPTER / MX34 -> J1", 23, 228, 1.25, True)
text(
    "1->4    2->3    3->10    4->8\n5->1    6->2    7->6     8->5\n9->11  10->9   11->7   12->12",
    23,
    240,
    1.2,
)
text(
    "Stock Bosch A pin 1 reaches CAN0_L.\nRemap before connecting vehicle power.",
    23,
    255,
    1.15,
    True,
)

text("TERMINATION / MEASURE BEFORE SELECTING", 147, 228, 1.15, True)
text(
    "Camera terminates split pair: consider JP1 (3-5).\nCamera is unterminated tap: consider JP2 (13-15).\nMeasure isolated camera AND vehicle segments.\nDo not fit both. Box supplies the resistors.\nBoth DNP here is not a validated build state.",
    147,
    245,
    1.15,
)

text("EXISTING BOX / REFERENCE ONLY", 285, 228, 1.2, True)
text(
    "Direct: 1-17, 2-14, 7-11, 8-9.\nPowered bypass: 4-16, 6-18. Internal: 3-4, 13-18.\nIntercept separates CAN0 from CAN2; CAN1 passes.\nCAN2: switched 120R (60R with JP2).\nJP1 enables switched CAN0 termination.",
    285,
    245,
    1.1,
)

text(
    "BUILD REVIEW: heater current, IGN load, wire/contact ratings, termination and vehicle cavity orientation remain to be verified.",
    20,
    267,
    1.05,
)
text(
    "Sources: Honda E003909 (factual pin data only); JAE SJ115557 rev.3; commaai/hardware 530b7da (harness/v3).",
    20,
    273,
    1.05,
)
text(
    "Reused adapter is not a new PCB design. No Honda artwork or vehicle VIN included. See README and issue draft for evidence and limitations.",
    20,
    279,
    1.0,
)
parts += ['(sheet_instances (path "/" (page "1")))', "(embedded_fonts no)", ")"]
OUT.mkdir(parents=True, exist_ok=True)
(OUT / f"{NAME}.kicad_sch").write_text("\n".join(parts) + "\n")
(OUT / "HarnessD.kicad_sym").write_text(
    '(kicad_symbol_lib (version 20241209) (generator "kicad_symbol_editor")\n'
    + "\n".join(symbols.values())
    + "\n)\n"
)
(OUT / "sym-lib-table").write_text(
    '(sym_lib_table (version 7) (lib (name "HarnessD") (type "KiCad") (uri "${KIPRJMOD}/HarnessD.kicad_sym") (options "") (descr "Harness proposal symbols")))\n'
)
project_path = OUT / f"{NAME}.kicad_pro"
if not project_path.exists():
    project_path.write_text(
        json.dumps(
            {
                "meta": {"filename": project_path.name, "version": 1},
                "sheets": [[root_id, ""]],
                "text_variables": {},
            },
            indent=2,
        )
        + "\n"
    )
print(OUT / f"{NAME}.kicad_sch")
