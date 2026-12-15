"""Two desks with identical cuts, using a slot-8 3030 section and a flush working surface."""

from pathlib import Path
import json
import math
import sys
import subprocess

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "scripts"))
from model import AL, BLACK, TEAL, ZN, loop, vec  # noqa: E402
from frame import sculta  # noqa: E402

CORNERS = [(15, 15), (1145, 15), (15, 545), (1145, 545)]
XPOS = (180, 440, 720, 980)
DIRECTIONS = {
    (1, 0, 0): (0, 90, 0),
    (-1, 0, 0): (0, -90, 0),
    (0, 1, 0): (-90, 0, 0),
    (0, -1, 0): (90, 0, 0),
    (0, 0, -1): (180, 0, 0),
}
WOOD = 'mat("birch",color=(0.84,0.67,0.46),roughness=0.56)'
LEAF = 'mat("spring",color=(0.92,0.50,0.15),metallic=0.5,roughness=0.38)'


def add(p, d, L):
    return tuple(a + b * L for a, b in zip(p, d))


def section():
    """Slot and corner geometry from the library. Require M6-compatible stock for this example."""
    data = json.loads((ROOT / "assets/profiles/E3030.json").read_text(encoding="utf8"))
    data["holes"][0] = [
        (round(2.5 * math.cos(i * math.pi / 24), 6), round(-2.5 * math.sin(i * math.pi / 24), 6))
        for i in range(48)
    ]
    data.update(id="EU3030-M6", name="欧标 3030 槽 8 · M6 芯孔示意", bore_mm=5)
    data["source"]["changes"] = (
        "沿用库中 30 mm 外轮廓与角孔，芯孔按可攻 M6 的采购要求另设 Ø5。原库 Ø6.8 芯孔不能直接攻 M6"
    )
    # The old section properties no longer apply after changing the core.
    return {
        k: data[k]
        for k in (
            "name",
            "id",
            "size",
            "outer",
            "holes",
            "source",
            "bore_mm",
            "slot_mm",
            "lip_mm",
            "slot_depth_mm",
        )
    }


def rail(length):
    data = section()
    voids = "[" + ",".join(loop(r) for r in data["holes"]) + "]"
    return f"extrude2d({loop(data['outer'])},0,{length},holes={voids})"


def spring():
    """Formed spring clip. Installed shape, curls deflected to clear the rail core."""

    # Draw one rolled end in longitudinal (z) / depth (y) coordinates.
    def roll(r):
        return [
            (
                round(10 + r * math.cos(a * math.pi / 180), 6),
                round(4.3 + r * math.sin(a * math.pi / 180), 6),
            )
            for a in range(-90, 136, 9)
        ]

    end = roll(4.3) + [(6.18, 6.4), (7.38, 5.5)] + roll(2.8)[::-1]
    contour = end + [(-a, b) for a, b in end[::-1]]
    # Local XY becomes ZY, material thickness 1.5, tongue width 7.6, installed length 28.6.
    return (
        f"extrude2d({loop(contour)},-3.8,3.8) | rot(0,-90,0)"
        " | add(box(15.7,1.5,23.2,at=(0,0.75,0)))"
        " | cut(cyl(4.1,4,axis=y,segs=40,at=(0,0.75,0)))"
    )


def button():
    """M6 × 10 button head, 10 OD × 3 high, 4 mm across flats. Grip in the M6 pilot shown at root diameter."""
    profile = [
        (2.4, -10),
        (2.4, -3.50),
        (2.92, -3.50),
        (2.92, 0),
        (5, 0),
        (5, 0.36),
        (4.9, 0.92),
        (4.55, 1.6),
        (3.96, 2.18),
        (3.35, 2.64),
        (2.65, 3),
    ]
    return f"revolve({loop(profile)},segs=40) | cut(cyl(2.309401,3,segs=6,z0=1.1))"


class Desk:
    def __init__(self, variant):
        if variant not in ("angle", "tap"):
            raise ValueError(variant)
        self.tapped = variant == "tap"
        self.variant = variant
        self.lines = ['units("mm")']
        self.cache = {}
        self.ids = set()
        self.frame()
        if self.tapped:
            self.bolts()
        else:
            self.angles()
        self.desktop()
        self.script = "\n".join(self.lines) + "\n"

    def part(self, uid, shape, material, origin, rotation=(0, 0, 0), extra=""):
        assert uid not in self.ids
        self.ids.add(uid)
        if shape not in self.cache:
            self.cache[shape] = f"_form{len(self.cache)}"
            self.lines.append(f"{self.cache[shape]} = {shape}")
        self.lines.append(
            f"{uid} = {self.cache[shape]} {extra} | rot{vec(rotation)} | move{vec(origin)} | {material}"
        )

    def frame(self):
        for k, (x, y) in enumerate(CORNERS, 1):
            post = rail(726)
            if self.tapped:
                # The Y hole passes a 4 mm AF hex key. Tighten Y before installing the X bolt.
                outside = -10 if x == 15 else 10
                post += " | cut(cyl(3.3,34,segs=28,axis=x,at=(0,0,711)))"
                post += f" | cut(cyl(6,14,axis=x,segs=32,at=({outside},0,711)))"
                post += " | cut(cyl(2.75,34,axis=y,segs=28,at=(0,0,711)))"
            self.part(f"P{k:02}", post, AL, (x, y, 0))
        for k, y in enumerate((15, 545), 1):
            beam = rail(1100) + " | rot(0,90,0)"
            if self.tapped:
                holes = loop([(x - 30, 0, 0) for x in XPOS])
                beam += f" | cut(cyl(2.5,34,segs=24),at={holes})"
                beam += f" | cut(cyl(8,12,z0=-17,segs=32),at={holes})"
            self.part(f"X{k:02}", beam, AL, (30, y, 711))
        for k, x in enumerate((15, 1145), 1):
            self.part(f"Y{k:02}", rail(500), AL, (x, 30, 711), (-90, 0, 0))

    def screw(self, uid, seat, normal, m, L):
        # ISO thread form is carried in the callout. Keep the root inside the pilot.
        R, shaft, hexagon = {6: (5, 2.9, 2.88675), 4.5: (4.4, 2.13, 1.732)}[m]
        h = m if m != 4.5 else 3.2
        body = f"cyl({R},{h},z0=0,segs=24) | cut(cyl({hexagon},{h},segs=6,z0={h / 2})) | add(cyl({shaft},{L + 0.2},z0=-{L},segs=20))"
        if m == 6 and L == 30:
            body = (
                "cyl(5,6,segs=28,z0=0) | cut(cyl(2.88675,4,segs=6,z0=3))"
                " | add(cyl(2.92,18.2,z0=-18,segs=24)) | add(cyl(2.4,12.2,z0=-30,segs=24))"
            )
        self.part(uid, body, BLACK, seat, DIRECTIONS[normal])

    def nut(self, uid, p, normal, slot):
        axis = normal.index(next(a for a in normal if a))
        size = [12, 12, 12]
        size[axis], size[slot] = 5, 16
        shape = f"box{vec(size)} | cut(cyl(3,8,axis={'xyz'[axis]},segs=24))"
        self.part("N" + uid, shape, ZN, add(p, normal, -4.5))

    def bolts(self):
        for k, (x, y) in enumerate(CORNERS):
            dx, dy = (1 if x == 15 else -1), (1 if y == 15 else -1)
            self.screw(f"H{2 * k + 1:02}", (x - 3 * dx, y, 711), (-dx, 0, 0), 6, 30)
            uid = f"{2 * k + 2:02}"
            seat = (x, y + 11.5 * dy, 711)
            self.part("F" + uid, spring(), LEAF, seat, (0, 0, 0 if dy > 0 else 180))
            self.part("H" + uid, button(), ZN, seat, DIRECTIONS[(0, -dy, 0)])

    def angle_screw(self, idx, p, d, slot):
        uid = f"{idx:03d}"
        self.screw("S" + uid, add(p, d, 4.5), d, 6, 12)
        self.part("W" + uid, "pipe(7,3.25,1.5,segs=24)", ZN, add(p, d, 3.75), DIRECTIONS[d])
        self.nut(uid, p, d, slot)

    def angles(self):
        # The two angle pieces fasten the X rail and the Y rail to different faces of the same post.
        poly = "extrude2d([(0,0),(32,0),(32,3),(3,3),(3,32),(0,32)],-12,12)"
        body = poly + " | cut(cyl(3.3,6,axis=x,at=(2,20,0))) | cut(cyl(3.3,6,axis=y,at=(20,2,0)))"
        for k, (x, y) in enumerate(CORNERS):
            dx, dy = (1 if x == 15 else -1), (1 if y == 15 else -1)
            for j, d in enumerate(((dx, 0, 0), (0, dy, 0))):
                idx = 2 * k + j + 1
                p = add((x, y, 696), d, 15)
                yaw = 90 * dy if j else (0 if dx > 0 else 180)
                self.part(f"J{idx:02}", body, TEAL, p, (0, 0, yaw), "| rot(-90,0,0)")
                self.angle_screw(2 * idx - 1, add(p, d, 20), (0, 0, -1), j)
                self.angle_screw(2 * idx, add(p, (0, 0, -1), 20), d, 2)

    def desktop(self):
        # Both tops are installed from below. Small blind reliefs show the screw envelope, not pilot drill sizes.
        drops = []
        for row, dy in enumerate([1, -1]):
            for k, x in enumerate(XPOS):
                i = 4 * row + k + 1
                if self.tapped:
                    y = 15 if row == 0 else 545
                    seat = 704.5
                    self.part(f"W{i:02}", "pipe(6.5,2.5,1.5,segs=24)", ZN, (x, y, 705.25))
                else:
                    y = 50 if row == 0 else 510
                    seat = 723
                    bracket = "extrude2d([(0,0),(32,0),(32,3),(3,3),(3,32),(0,32)],-12,12) | cut(cyl(3.3,6,axis=x,at=(2,15,0))) | cut(cyl(2.5,6,axis=y,at=(20,2,0)))"
                    p = (x, 30 if row == 0 else 530, 726)
                    self.part(f"D{i:02}", bracket, TEAL, p, (0, 0, 90 * dy), "| rot(-90,0,0)")
                    self.angle_screw(16 + i, (x, p[1], 711), (0, dy, 0), 0)
                L = 40 if self.tapped else 20
                penetration = seat + L - 726
                assert 0 < penetration <= 18.5
                self.screw(f"T{i:02}", (x, y, seat), (0, 0, -1), 4.5, L)
                drops.append((x - 580, y - 280, 0))
        board = (
            f"box(1200,600,24,z0=0) | cut(cyl(2.25,{penetration + 1},z0=-1,segs=24),at={loop(drops)})"
        )
        self.part("B01", board, WOOD, (580, 280, 726))

    def export(self, folder):
        stem = self.variant
        folder.mkdir(parents=True, exist_ok=True)
        (folder / (stem + ".sculta")).write_text(self.script, encoding="utf8")
        proc = subprocess.run(
            sculta()
            + [
                "eval",
                "--strict",
                "--scene",
                "--json",
                "--out",
                stem + ".glb",
                "--out",
                stem + ".step",
                "--render",
                stem + ".png",
                "--view",
                "iso",
                "--size",
                "950",
                stem + ".sculta",
            ],
            cwd=folder,
            text=True,
            capture_output=True,
            timeout=180,
        )
        if proc.returncode:
            raise ValueError(proc.stderr[:1200] + proc.stdout[:400])
        report = json.loads(proc.stdout)
        solids = report["parts"]
        if (
            not report["ok"]
            or report["boolean_approximate"]
            or set(solids) != self.ids
            or any(
                not p["watertight"] or p["components"] != 1 or p["non_manifold_edges"]
                for p in solids.values()
            )
        ):
            raise ValueError("Invalid solids")
        for axis, expected in enumerate((1200, 600, 750)):
            assert (
                abs(
                    max(p["bbox_max"][axis] for p in solids.values())
                    - min(p["bbox_min"][axis] for p in solids.values())
                    - expected
                )
                < 1e-4
            )
        (folder / (stem + ".json")).write_text(json.dumps(solids, indent=1), encoding="utf8")
        print(stem, len(solids), "solids")
