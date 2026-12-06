"""Check KiCad's exported connectivity against the reviewed wiring specification.

This does not import the drawing generator. The adapter mapping and end-to-end
requirements below are independent of symbol placement and net label spelling.
No hardware is accessed. This is not vehicle validation.
"""

import csv
import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPORTS = ROOT / "kicad/exports"
tree = ET.parse(EXPORTS / "honda-bosch-d.net.xml")
expected = {
    frozenset({("J1", "4"), ("J3", "2")}),
    frozenset({("J1", "10"), ("J3", "8")}),
    frozenset({("J1", "8"), ("J3", "4")}),
    frozenset({("J1", "6"), ("J3", "1")}),
    frozenset({("J1", "11"), ("J3", "7")}),
    frozenset({("J1", "9"), ("J3", "6")}),
    frozenset({("J2", "1"), ("J3", "14")}),
    frozenset({("J2", "3"), ("J3", "9")}),
    frozenset({("J2", "4"), ("J3", "16")}),
    frozenset({("J2", "7"), ("J3", "17")}),
    frozenset({("J2", "9"), ("J3", "11")}),
    frozenset({("J2", "10"), ("J3", "18")}),
    frozenset({("J1", "1"), ("J2", "5")}),
    frozenset({("J1", "2"), ("J2", "6")}),
    frozenset({("J3", "3"), ("JP1", "1")}),
    frozenset({("J3", "5"), ("JP1", "2")}),
    frozenset({("J3", "13"), ("JP2", "1")}),
    frozenset({("J3", "15"), ("JP2", "2")}),
}
expected_nc = (
    {("J1", str(p)) for p in (3, 5, 7, 12)}
    | {("J2", str(p)) for p in (2, 8, 11, 12)}
    | {("J3", "10"), ("J3", "12")}
)
nets = []
for net in tree.findall(".//nets/net"):
    nets.append(
        frozenset(
            (node.attrib["ref"], node.attrib["pin"]) for node in net.findall("node")
        )
    )
assert len(nets) == 28, "Unexpected additional or missing nets"
assert {net for net in nets if len(net) > 1} == expected, "Wire connectivity mismatch"
assert {next(iter(net)) for net in nets if len(net) == 1} == expected_nc, (
    "Unused pin mismatch"
)
assert sum(map(len, nets)) == 46, "Missing or duplicated pin"
with (ROOT / "wire-list.csv").open(newline="") as handle:
    rows = list(csv.DictReader(handle))
fixed_rows = [row for row in rows if row["population"] == "FIXED"]
assert len(fixed_rows) == 14
fixed_endpoints = {
    frozenset({(row["from_ref"], row["from_pin"]), (row["to_ref"], row["to_pin"])})
    for row in fixed_rows
}
assert fixed_endpoints == {
    net for net in expected if not any(ref.startswith("JP") for ref, _ in net)
}, "CSV fixed conductors differ from KiCad"
assert {
    (row["from_pin"], row["to_pin"])
    for row in rows
    if row["population"].startswith("DNP")
} == {("3", "5"), ("13", "15")}
for ref in ("JP1", "JP2"):
    component = tree.find(f'.//components/comp[@ref="{ref}"]')
    assert component is not None
    assert component.find('property[@name="dnp"]') is not None, (
        f"{ref}: review option must be DNP"
    )

# Model only the DOCUMENTED powered bypass connections of the external v3 box.
# An unpowered DG419LE is not assumed to behave as a closed contact.
adapter = {1: 4, 2: 3, 3: 10, 4: 8, 5: 1, 6: 2, 7: 6, 8: 5, 9: 11, 10: 9, 11: 7, 12: 12}
graph = {}


def connect(a, b):
    graph.setdefault(a, set()).add(b)
    graph.setdefault(b, set()).add(a)


for net in expected:
    a, b = tuple(net)
    connect(a, b)
for a, b in [(1, 17), (2, 14), (4, 16), (6, 18), (7, 11), (8, 9), (3, 4), (13, 18)]:
    connect(("J3", str(a)), ("J3", str(b)))
for pin, molex in adapter.items():
    if ("J1", str(molex)) not in expected_nc:
        connect(("VEHICLE_MX34", str(pin)), ("J1", str(molex)))


def reachable(start):
    visited, pending = set(), [start]
    while pending:
        node = pending.pop()
        if node not in visited:
            visited.add(node)
            pending.extend(graph.get(node, set()) - visited)
    return visited


active = (1, 3, 4, 5, 6, 7, 9, 10)
for pin in active:
    connected = reachable(("VEHICLE_MX34", str(pin)))
    assert ("J2", str(pin)) in connected, f"Bypass path missing: Honda pin {pin}"
    assert not any(
        ("J2", str(other)) in connected for other in active if other != pin
    ), f"Crossed Honda circuits: {pin}"

erc = json.loads((EXPORTS / "erc.json").read_text())
assert not any(sheet.get("violations") for sheet in erc["sheets"]), "ERC violations"
result = {
    "status": "PASS",
    "kicad_erc_violations": 0,
    "exact_wire_nets": 18,
    "unpopulated_pins": 10,
    "pins_accounted_for": 46,
    "wire_list_matches_exported_netlist": True,
    "physical_wires_with_one_selected_link": 15,
    "powered_bypass_end_to_end_paths": list(active),
    "termination_options": "JP1 and JP2 DNP; selection remains pending measurements",
    "scope": "KiCad netlist plus ideal documentary bypass model; no physical harness or vehicle testing",
    "source_sha256": {
        str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in [
            ROOT / "kicad/honda-bosch-d.kicad_sch",
            ROOT / "kicad/HarnessD.kicad_sym",
            ROOT / "wire-list.csv",
        ]
    },
}
(EXPORTS / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
