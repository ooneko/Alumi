"""在无 Sculta 的环境中回读装配脚本，核对几何基准、紧固件和加工数据。"""

import ast
import json
import math
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from model import Design, FACES, KITS


def config(name="bench"):
    return json.loads((ROOT / "examples" / (name + ".json")).read_text(encoding="utf-8"))


def commands(design):
    return dict(row.split(" = ", 1) for row in design.script.splitlines() if " = " in row)


def vector(expr, op):
    return ast.literal_eval(re.search(r"\b" + op + r"(\([^)]+\))", expr)[1])


def along(p, k, delta):
    return tuple(x + delta if i == k else x for i, x in enumerate(p))


def signed_area(ring):
    return sum(x * b - y * a for (x, y), (a, b) in zip(ring, ring[1:] + ring[:1])) / 2


class ModelTests(unittest.TestCase):
    def test_overall(self):
        c = config()
        c["frame"].update(reference="overall", width=920, depth=531.5, height=745.5)
        d = Design(c)
        self.assertEqual((d.w, d.d, d.h), (900, 520, 720))
        self.assertEqual(d.script, Design(config()).script)
        self.assertEqual(c["frame"]["width"], 920)
        c["frame"]["reference"] = "unknown"
        with self.assertRaises(ValueError):
            Design(c)

    def test_examples(self):
        for name in ("bench", "shelf", "rack"):
            with self.subTest(name=name):
                d = Design(config(name))
                cmd = commands(d)
                ids = [item["id"] for item in d.parts]
                self.assertCountEqual(ids, [key for key in cmd if not key.startswith("_")])
                self.assertEqual(len(d.members), 4 + 4 * d.levels)
                self.assertEqual(len(d.brackets), d.levels * (4 if d.drill else 8))
                self.assertEqual(
                    len(d.fasteners),
                    2 * len(d.brackets)
                    + (4 * d.levels if d.drill else 0)
                    + sum(len(p["holes"]) for p in d.panels),
                )
                for part in d.members:
                    a = "xyz".index(part["axis"])
                    self.assertEqual(vector(cmd[part["id"]], "move"), part["at"])
                    self.assertEqual(part["length"], (d.w - 2 * d.s, d.d - 2 * d.s, d.h)[a])
                    self.assertEqual(part["at"][a], 0 if a == 2 else d.s)
                self.assertEqual((d.zs[0], d.zs[-1]), (d.s / 2, d.h - d.s / 2))
                mass = sum(part["length"] for part in d.members) * d.section["mass_kg_m"] / 1000
                self.assertAlmostEqual(d.mechanical["mass"]["profiles_kg"], mass)
                self.assertAlmostEqual(
                    d.mechanical["mass"]["panels_kg"], sum(p["mass"] for p in d.panels)
                )

    def test_section_and_sliding_nut_clearance(self):
        for profile in KITS:
            with self.subTest(profile=profile):
                d = Design({**config(), "profile": profile})
                s = d.section
                outer = s["outer"]
                self.assertGreater(signed_area(outer), 0)
                self.assertTrue(all(signed_area(h) < 0 for h in s["holes"]))
                area = signed_area(outer) + sum(map(signed_area, s["holes"]))
                self.assertAlmostEqual(area, s["area_mm2"], places=5)
                slot, lip, width, thickness, m = d.kit[:5]
                self.assertEqual((s["slot_mm"], s["lip_mm"], s["bore_mm"]), (slot, lip, d.tap[2]))
                self.assertLess(m, slot)
                self.assertGreater(width, slot)
                self.assertLessEqual(lip + thickness, d.kit[-1])
                self.assertLess(d.kit[-1], s["slot_depth_mm"])
                # 扫描螺母占用深度内各折线顶点及上下边界，检查四面槽腔的有效宽度。
                lower, upper = d.s / 2 - lip - thickness, d.s / 2 - lip
                for _ in range(4):
                    levels = {lower, upper - 1e-6} | {y for _, y in outer if lower < y < upper}
                    for y in levels:
                        xs = [
                            x + (a - x) * (y - v) / (b - v)
                            for (x, v), (a, b) in zip(outer, outer[1:] + outer[:1])
                            if min(v, b) <= y < max(v, b)
                        ]
                        self.assertGreaterEqual(min(map(abs, xs)), width / 2)
                    outer = [(-y, x) for x, y in outer]

    def test_through_post_screws(self):
        # 回归检查：螺钉头下表面紧贴垫圈，不能多外移一个柱宽。
        for profile in KITS:
            for axis in "xy":
                with self.subTest(profile=profile, axis=axis):
                    joints = {"x": "angle", "y": "gusset", axis: "tap"}
                    d = Design({**config(), "profile": profile, "joints": joints, "panels": []})
                    cmd = commands(d)
                    k = "xy".index(axis)
                    m, _, _, clearance, depth, length, tw, _ = d.tap
                    span = (d.w, d.d)[k]
                    posts = {p["id"]: p["at"] for p in d.members if p["axis"] == "z"}
                    post_shape = cmd[cmd["P01"].split()[0]]
                    cutter = re.search(r"cut\(cyl\(([^,]+),([^,]+),axis=(.),at=(\[.*?\])", post_shape)
                    self.assertAlmostEqual(float(cutter[1]) * 2, clearance)
                    self.assertGreater(float(cutter[2]), d.s)
                    self.assertEqual(cutter[3], axis)
                    self.assertEqual(ast.literal_eval(cutter[4]), [(0, 0, z) for z in d.zs])
                    seen = set()
                    for bolt in (b for b in d.fasteners if not b["nut"]):
                        beam, post = bolt["target"].split("·")
                        self.assertTrue(beam.startswith(axis.upper()))
                        z = bolt["at"][2]
                        seen.add((post, z))
                        out = -1 if posts[post][k] < span / 2 else 1
                        self.assertEqual((bolt["axis"], bolt["sign"], bolt["m"]), (axis, out, m))
                        ref = (*posts[post][:2], z)
                        at_face = along(ref, k, out * d.s / 2)
                        head = vector(cmd["S" + bolt["id"]], "move")
                        washer = vector(cmd["W" + bolt["id"]], "move")
                        self.assertEqual(head, along(at_face, k, out * tw))
                        self.assertEqual(washer, along(at_face, k, out * tw / 2))
                        self.assertEqual(bolt["length"], length)
                        self.assertGreater(length - tw - d.s, 0)
                        self.assertLessEqual(length - tw - d.s, depth)
                    self.assertEqual(seen, {(post, z) for post in posts for z in d.zs})

    def test_bracket_fasteners(self):
        for profile in KITS:
            d = Design({**config("shelf"), "profile": profile, "panels": []})
            cmd = commands(d)
            parts = {p["id"]: p for p in d.members}
            bolts = {b["target"]: b for b in d.fasteners}
            _, lip, _, thickness, _, _, _, t, q, tw, _, reach = d.kit
            for joint in d.brackets:
                uid = joint["id"]
                member, post = joint["member"], joint["post"]
                axis = parts[member]["axis"]
                k = "xy".index(axis)
                side = 1 if parts[post]["at"][k] < (d.w, d.d)[k] / 2 else -1
                vertical = 1 if joint["up"] else -1
                beam = parts[member]
                end = along(beam["at"], k, beam["length"] if side < 0 else 0)
                corner = along(end, 2, vertical * d.s / 2)
                self.assertEqual(vector(cmd[uid], "move"), corner)
                for target, direction, sign, hole in [
                    (member, 2, vertical, along(corner, k, side * q)),
                    (post, k, side, along(corner, 2, vertical * q)),
                ]:
                    bolt = bolts[uid + "·" + target]
                    idx = bolt["id"]
                    self.assertEqual((bolt["axis"], bolt["sign"]), ("xyz"[direction], sign))
                    self.assertEqual(bolt["at"], hole)
                    self.assertEqual(bolt["length"], t + tw + reach)
                    self.assertEqual(
                        vector(cmd["S" + idx], "move"), along(hole, direction, sign * (t + tw))
                    )
                    self.assertEqual(
                        vector(cmd["N" + idx], "move"),
                        along(hole, direction, -sign * (lip + thickness / 2)),
                    )

    def test_six_panel_faces(self):
        panels = [
            dict(face=face, material="polycarbonate", thickness=4, inset=2, pitch=170) for face in FACES
        ]
        d = Design({**config("shelf"), "panels": panels})
        cmd = commands(d)
        for panel in d.panels:
            face = panel["face"]
            k = {"top": 2, "bottom": 2, "left": 0, "right": 0, "front": 1, "back": 1}[face]
            sign = 1 if face in ("top", "back", "right") else -1
            a, b = [i for i in range(3) if i != k]
            size = (d.w, d.d, d.h)
            edge = size[k] if sign > 0 else 0
            self.assertEqual(panel["axes"], "xyz"[a] + "xyz"[b])
            self.assertEqual((panel["width"], panel["height"]), (size[a] - 4, size[b] - 4))
            self.assertEqual(panel["diameter"], d.kit[4] + 2)
            self.assertEqual(vector(cmd[panel["id"]], "move")[k], edge + sign * 2)
            bolts = [x for x in d.fasteners if x["target"] == panel["id"]]
            self.assertEqual(len(bolts), len(panel["holes"]))
            xs = sorted(set(u for u, _ in panel["holes"]))
            self.assertLessEqual(max(v - u for u, v in zip(xs, xs[1:])), 170.0001)
            for (u, v), bolt in zip(panel["holes"], bolts):
                self.assertIn(v + 2, [d.s / 2, size[b] - d.s / 2])
                self.assertEqual((bolt["axis"], bolt["sign"]), ("xyz"[k], sign))
                self.assertEqual((bolt["at"][a], bolt["at"][b], bolt["at"][k]), (u + 2, v + 2, edge))
                self.assertEqual(vector(cmd["S" + bolt["id"]], "move")[k], edge + sign * (4 + d.kit[9]))
            area = (
                panel["width"] * panel["height"] - len(bolts) * math.pi * (panel["diameter"] / 2) ** 2
            )
            self.assertAlmostEqual(panel["mass"], area * 4 * 1200 / 1e9)

    def test_input_limits(self):
        base = config()
        for key, bad in (
            ("width", math.nan),
            ("depth", False),
            ("height", 12001),
            ("levels", 2.5),
            ("levels", 1),
            ("levels", 7),
            ("size", 300),
        ):
            with self.subTest(key=key, bad=bad), self.assertRaises(ValueError):
                Design({**base, "frame": {**base["frame"], key: bad}})
        p = base["panels"][0]
        for bad in (
            {"joints": {"x": "tap", "y": "tap"}},
            {"joints": {"x": "angle"}},
            {"panels": [p, p]},
            {"profile": "../E3030"},
            {"name": "超长" * 17},
            {"panels": [{**p, "material": "unknown"}]},
            {"panels": [{**p, "thickness": 0}]},
            {"frame": {**base["frame"], "height": 180, "levels": 6}},
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                Design({**base, **bad})
        for face in ("left", "right", "front", "back"):
            axis = "x" if face in ("left", "right") else "y"
            with self.subTest(face=face), self.assertRaises(ValueError):
                Design(
                    {
                        **base,
                        "panels": [{**p, "face": face}],
                        "joints": {"x": "angle", "y": "angle", axis: "tap"},
                    }
                )

    def test_washer_fully_supported(self):
        for profile, limit in (("E2020", 3), ("E3030", 7), ("E4040", 11)):
            c = config()
            c["profile"] = profile
            c["panels"][0]["inset"] = limit
            d = Design(c)
            self.assertGreaterEqual(min(y for _, y in d.panels[0]["holes"]), d.kit[10] / 2)
            c["panels"][0]["inset"] += 0.1
            with self.subTest(profile=profile), self.assertRaises(ValueError):
                Design(c)


if __name__ == "__main__":
    unittest.main()
