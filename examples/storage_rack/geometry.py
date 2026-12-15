"""AR-710-F1. Numerical demonstration of a 2020 rack with post-fit shelf supports."""

import json
import math
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
sys.path.append(str(SCRIPTS))
from frame import sculta  # noqa: E402

# Local u points away from the inside face of the front rail. v is vertical.
# The hook fits the rail sketched below only. It is not a drawing of a catalog part.
SEAT = [
    (-4, -0.3),
    (-4, 3.3),
    (-3.35, 4.35),
    (-2.15, 4.35),
    (-2.15, 1.85),
    (1.2, 1.85),
    (1.2, -2),
    (23, -2),
    (24, -3),
    (24, -5),
    (23, -6),
    (4, -6),
    (2, -9),
    (0, -9),
    (0, -0.3),
]
PITCH = 262
PIVOTS = (100, 355, 610)
ANGLE = 40
GAP = 12
MATS = {
    "Aluminium": (0.72, 0.765, 0.79),
    "Pad": (0.16, 0.2, 0.22),
    "SlotSeat": (0.9, 0.36, 0.10),
    "Birch": (0.83, 0.685, 0.495),
    "Kraft": (0.76, 0.55, 0.335),
    "PaperTape": (0.865, 0.69, 0.445),
    "Label": (0.985, 0.974, 0.93),
    "Print": (0.185, 0.285, 0.29),
    "Ivory": (0.91, 0.90, 0.86),
    "Amber": (0.98, 0.45, 0.1),
    "BraceInner": (0.67, 0.33, 0.16),
    "BraceOuter": (0.9, 0.50, 0.22),
    "BracePad": (0.094, 0.289, 0.27),
    "BraceCap": (0.74, 0.79, 0.80),
}


def rail():
    # 6.2 mm opening, 1.8 mm lips, 5.6 mm slot depth. Not the V-slot in the generic catalog.
    edge = [
        (-9.45, -10),
        (-3.1, -10),
        (-3.1, -8.2),
        (-5.6, -8.2),
        (-5.6, -6.9),
        (-3.1, -4.4),
        (3.1, -4.4),
        (5.6, -6.9),
        (5.6, -8.2),
        (3.1, -8.2),
        (3.1, -10),
        (9.45, -10),
    ]
    outer = []
    for _ in range(4):
        outer.extend(edge)
        edge = [(-y, x) for x, y in edge]
    return outer


def box(origin, size):
    return f"box{tuple(size)} | move{tuple(round(c + length / 2, 5) for c, length in zip(origin, size))}"


def piece(name, shape, mat):
    metal = 0.55 if mat in ("Aluminium", "BraceCap", "BraceInner", "BraceOuter") else 0.04
    return f'{name} = {shape} | mat("{mat}",color={MATS[mat]},metallic={metal},roughness=0.47)'


def core():
    circle = [
        (round(2.45 * math.cos(i * math.pi / 8), 5), round(-2.45 * math.sin(i * math.pi / 8), 5))
        for i in range(16)
    ]
    return [
        'units("mm")',
        f"def rail(length) = extrude2d({rail()},0,length,holes={[circle]})",
        f"_seat = extrude2d({SEAT[::-1]},-12,12) | rot(90,0,0) | rot(0,0,90)",
    ]


def frame():
    parts = core()
    for lr, x in [("L", 10), ("R", 700)]:
        for fb, y in [("F", 10), ("B", 270)]:
            parts.append(piece(f"Pad_{lr}{fb}", f"box(20,20,5,at=({x},{y},2.5))", "Pad"))
            parts.append(piece(f"Post_{lr}{fb}", f"rail(2395) | move({x},{y},5)", "Aluminium"))
    for i in range(10):
        tag = f"{i + 1:02}"
        z = 32 + PITCH * i
        for side, x in [("L", 10), ("R", 700)]:
            parts.append(
                piece(f"Side_{tag}_{side}", f"rail(240) | rot(-90,0,0) | move({x},20,{z})", "Aluminium")
            )
        for fb, y in [("F", 10), ("B", 270)]:
            parts.append(
                piece(f"Beam_{tag}_{fb}", f"rail(670) | rot(0,90,0) | move(20,{y},{z})", "Aluminium")
            )
            if i == 9:
                continue
            for c, x in zip("LCR", PIVOTS):
                pose = "_seat" + (" | rot(0,0,180)" if fb == "B" else "")
                face = 20 if fb == "F" else 260
                parts.append(
                    piece(f"Seat_{tag}_{fb}{c}", pose + f" | move({x},{face},{z})", "SlotSeat")
                )
        if i < 9:
            parts.append(piece(f"Deck_{tag}", box((21, 22, z - 2), (668, 236, 12)), "Birch"))
    return parts


def cartons():
    items = []
    for i in range(9):
        for side, x in [("L", 30), ("R", 360)]:
            z = 42 + PITCH * i
            name = f"_{i + 1:02}_{side}"
            for part, material, origin, size in [
                ("Carton", "Kraft", (x, 30.4, z), (320, 219.6, 199.8)),
                ("CartonTapeLid", "PaperTape", (x + 137, 30.2, z + 199.8), (46, 219.8, 0.2)),
                ("CartonTapeFront", "PaperTape", (x + 137, 30.2, z + 151), (46, 0.2, 48.8)),
                ("CartonLabel", "Label", (x + 24, 30.2, z + 91), (88, 0.2, 49)),
            ]:
                items.append(piece(part + name, box(origin, size), material))
            for k, (offset, width, h) in enumerate(
                [(125, 48, 5), (114, 68, 2), (107, 58, 2), (100, 28, 2)]
            ):
                items.append(
                    piece(
                        f"CartonInk{k}" + name, box((x + 33, 30, z + offset), (width, 0.2, h)), "Print"
                    )
                )
    return items


def capsule(a, b, r, steps=14):
    angle = math.atan2(b[1] - a[1], b[0] - a[0]) - math.pi / 2
    ring = []
    for pos, t in [(b, angle), (a, angle + math.pi)]:
        for k in range(steps + 1):
            ring.append(
                (
                    round(pos[0] + r * math.cos(t + k * math.pi / steps), 5),
                    round(pos[1] + r * math.sin(t + k * math.pi / steps), 5),
                )
            )
    return ring


def braces():
    items = []
    for level, lo, hi in [("Low", 32, 1342), ("High", 1342, 2390)]:
        for kind, z1, z2, y in [("Inner", lo, hi, 282), ("Outer", hi, lo, 285)]:
            strap = capsule((10, z1), (700, z2), 10, 28)
            items.append(
                piece(
                    f"Br_Strap_{level}_{kind}",
                    f"extrude2d({strap},0,1.5) | rot(90,0,0) | move(0,{y + 1.5},0)",
                    "Brace" + kind,
                )
            )
    for lr, x in [("L", 10), ("R", 700)]:
        for z in (32, 1342, 2390):
            first = 282 if z == 1342 or (z == 32) == (lr == "L") else 285
            front = 286.5 if z == 1342 else first + 1.5
            for role, r, start, end, material in [
                ("Base", 9.3, 280, first, "BracePad"),
                ("Shim", 8.7, 283.5, 285, "BracePad"),
                ("Washer", 8.5, front, front + 1.5, "BracePad"),
                ("Cap", 5.7, front + 1.5, front + 5.5, "BraceCap"),
            ]:
                if role == "Shim" and z != 1342:
                    continue
                items.append(
                    piece(
                        f"Br_{role}_{lr}_{z}",
                        f"cyl({r},{end - start},axis=y,segs={6 if role == 'Cap' else 32},at=({x},{(start + end) / 2},{z}))",
                        material,
                    )
                )
    return items


def pegboards():
    # Optional side accessories for an open right side. Not part of the cutting order.
    holes = [(20 * a, 20 * b, 0) for a in range(-5, 6) for b in range(-5, 6) if (a + b) % 2 == 0]
    aperture = capsule((0, -5), (0, 5), 2.5)
    panel = [
        (-113, -123),
        (113, -123),
        (119, -117),
        (119, 117),
        (113, 123),
        (-113, 123),
        (-119, 117),
        (-119, -117),
    ]
    items = [
        f"_panel = extrude2d({panel},0,5) | cut(extrude2d({aperture},-1,6),at={holes}) | add(box(16,5,3.2,at=[(-80,-118.5,6.4),(80,-118.5,6.4)]))"
    ]
    for i in range(9):
        items.append(
            piece(
                f"Panel_{i + 1:02}",
                f"_panel | rot(90,0,0) | rot(0,0,-90) | move(702.5,140,{163 + PITCH * i})",
                "Ivory",
            )
        )
    peg = [
        (0, 2),
        (0, -2),
        (-9, -2),
        (-9, -12),
        (-6, -12),
        (-6, -6.5),
        (0, -6.5),
        (0, -42),
        (-9, -42),
        (-9, -52),
        (-6, -52),
        (-6, -46.5),
        (0, -46.5),
        (0, -52),
        (7, -52),
        (32, -48),
        (32, -35),
        (27, -35),
        (27, -42),
        (6, -42),
        (5, 2),
    ]
    for j, (k, y, delta) in enumerate(
        [(5, 80, 60), (5, 160, 60), (5, 200, -20), (6, 100, 0), (4, 180, 80)]
    ):
        items.append(
            piece(
                f"Hook_{k:02}_{j}",
                f"extrude2d({peg},0,3.6) | rot(90,0,0) | move(702.5,{y + 1.8},{163 + PITCH * (k - 1) + delta})",
                "Amber",
            )
        )
    return items


def emit(folder, name, lines, step=False):
    folder.mkdir(parents=True, exist_ok=True)
    file = folder / f"{name}.sculta"
    file.write_text("\n".join(lines) + "\n", encoding="utf8")
    cmd = sculta() + ["eval", "--strict", "--scene", "--json", "--out", name + ".glb"]
    if step:
        cmd += ["--out", name + ".step"]
    result = subprocess.run(cmd + [file.name], cwd=folder, capture_output=True, text=True, timeout=150)
    if result.returncode:
        raise ValueError(result.stderr[:600] + result.stdout[:350])
    report = json.loads(result.stdout)
    if (
        report["boolean_approximate"]
        or not report["ok"]
        or any(
            not x["watertight"] or x["components"] != 1 or x["non_manifold_edges"]
            for x in report["parts"].values()
        )
    ):
        raise ValueError("Sculta geometry validation failed")
    print(name, len(report["parts"]), "solids")
    (folder / f"{name}.json").write_text(json.dumps(report["parts"], indent=1), encoding="utf8")
    return report["parts"]


def build(folder):
    emit(folder, "show", frame() + braces() + cartons() + pegboards())
    emit(folder, "rack", frame(), True)
    emit(
        folder,
        "joint",
        core()
        + [
            piece("Beam", "rail(120) | rot(0,90,0) | move(-108,-10,0)", "Aluminium"),
            piece("Seat", "_seat", "SlotSeat"),
            piece("Deck", box((-108, 2, -2), (120, 56, 12)), "Birch"),
        ],
        True,
    )
    emit(folder, "seat", core() + [piece("Seat", "_seat", "SlotSeat")], True)
