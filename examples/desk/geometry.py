"""Two desks with identical cuts, using the E4040 section and a flush working surface."""

from pathlib import Path
import json
import math
import sys
import subprocess

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "scripts"))
from model import AL, BLACK, TEAL, ZN, loop, vec  # noqa: E402
from frame import sculta  # noqa: E402

CORNERS = [(20, 20), (1140, 20), (20, 540), (1140, 540)]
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


def rail(length):
    data = json.loads((ROOT / "assets/profiles/E4040.json").read_text(encoding="utf8"))
    voids = "[" + ",".join(loop(r) for r in data["holes"]) + "]"
    return f"extrude2d({loop(data['outer'])},0,{length},holes={voids})"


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
                outside = -13.5 if x == 20 else 13.5
                post += " | cut(cyl(4.5,44,segs=24,axis=x,at=(0,0,706)))"
                post += f" | cut(cyl(7.5,17,axis=x,segs=32,at=({outside},0,706)))"
            self.part(f"P{k:02}", post, AL, (x, y, 0))
        for k, y in enumerate((20, 540), 1):
            beam = rail(1080) + " | rot(0,90,0)"
            if self.tapped:
                # Drill from the underside, +Z. Full shank clearance plus one flat-bottomed recess.
                holes = loop([(x - 40, 0, 0) for x in XPOS])
                beam += f" | cut(cyl(2.5,44,segs=24),at={holes})"
                beam += f" | cut(cyl(8,17,z0=-22,segs=32),at={holes})"
            self.part(f"X{k:02}", beam, AL, (40, y, 706))
        for k, x in enumerate((20, 1140), 1):
            side = rail(480) + " | rot(-90,0,0)"
            if self.tapped:
                # Screw insertion and tool access before fitting the top. R2 corners.
                window = []
                for j, (cx, cy) in enumerate(((6, 16), (-6, 16), (-6, -16), (6, -16))):
                    for k2 in range(7):
                        rad = (j + k2 / 6) * math.pi / 2
                        window.append(
                            [round(cx + 2 * math.cos(rad), 6), round(cy + 2 * math.sin(rad), 6)]
                        )
                side += f" | cut(extrude2d({loop(window)},-22,22),at=[(0,33,0),(0,447,0)])"
            self.part(f"Y{k:02}", side, AL, (x, 40, 706))

    def screw(self, uid, seat, normal, m, L):
        # Model a clearance envelope at the thread root. M8 uses the original Ø6.8 core.
        R, shaft, hexagon = {8: (6.5, 3.3, 3.4641), 6: (5, 2.9, 2.88675), 4.5: (4.4, 2.13, 1.732)}[m]
        h = m if m != 4.5 else 3.2
        body = f"cyl({R},{h},z0=0,segs=24) | cut(cyl({hexagon},{h},segs=6,z0={h / 2})) | add(cyl({shaft},{L + 0.2},z0=-{L},segs=20))"
        self.part(uid, body, BLACK, seat, DIRECTIONS[normal])

    def nut(self, uid, p, normal, slot, clip=False):
        axis = normal.index(next(a for a in normal if a))
        size = [12, 12, 12]
        size[axis], size[slot] = 5.5, 16
        shape = f"box{vec(size)} | cut(cyl(3,8,axis={'xyz'[axis]},segs=24))"
        self.part("N" + uid, shape, ZN, add(p, normal, -7.25))
        if clip:
            # A preloaded leaf behind the nut. Its travel is schematic and does not set the clamping force.
            leaf = "extrude2d([(10,-7),(11.9,-4),(11.9,4),(10,7),(10,6.35),(11.58,3.85),(11.58,-3.85),(10,-6.35)],-2,2) | rot(90,0,0)"
            self.part("F" + uid, leaf, LEAF, p, (0, 0, -90 * normal[1]))

    def bolts(self):
        for k, (x, y) in enumerate(CORNERS):
            dx, dy = (1 if x == 20 else -1), (1 if y == 20 else -1)
            self.screw(f"H{2 * k + 1:02}", (x - 5 * dx, y, 706), (-dx, 0, 0), 8, 40)
            uid = f"{2 * k + 2:02}"
            self.screw("H" + uid, (x, y + 35 * dy, 706), (0, dy, 0), 6, 25)
            self.nut(uid, (x, y + 20 * dy, 706), (0, dy, 0), 2, True)

    def angle_screw(self, idx, p, d, slot):
        uid = f"{idx:03d}"
        self.screw("S" + uid, add(p, d, 5.5), d, 6, 16)
        self.part("W" + uid, "pipe(7,3.25,1.5,segs=24)", ZN, add(p, d, 4.75), DIRECTIONS[d])
        self.nut(uid, p, d, slot)

    def angles(self):
        # The two angle pieces fasten the X rail and the Y rail to different faces of the same post.
        poly = "extrude2d([(0,0),(32,0),(32,4),(4,4),(4,32),(0,32)],-15,15)"
        body = poly + " | cut(cyl(3.3,6,axis=x,at=(2,20,0))) | cut(cyl(3.3,6,axis=y,at=(20,2,0)))"
        for k, (x, y) in enumerate(CORNERS):
            dx, dy = (1 if x == 20 else -1), (1 if y == 20 else -1)
            for j, d in enumerate(((dx, 0, 0), (0, dy, 0))):
                idx = 2 * k + j + 1
                p = add((x, y, 686), d, 20)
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
                    y = 20 if row == 0 else 540
                    seat = 699.5
                    self.part(f"W{i:02}", "pipe(6.5,2.5,1.5,segs=24)", ZN, (x, y, 700.25))
                else:
                    y = 60 if row == 0 else 500
                    seat = 722
                    bracket = "extrude2d([(0,0),(32,0),(32,4),(4,4),(4,32),(0,32)],-15,15) | cut(cyl(3.3,6,axis=x,at=(2,20,0))) | cut(cyl(2.5,6,axis=y,at=(20,2,0)))"
                    p = (x, 40 if row == 0 else 520, 726)
                    self.part(f"D{i:02}", bracket, TEAL, p, (0, 0, 90 * dy), "| rot(-90,0,0)")
                    self.angle_screw(16 + i, (x, p[1], 706), (0, dy, 0), 0)
                L = 45 if self.tapped else 20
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
