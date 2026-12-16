"""检查独立 Sculta 示例、加工图纸共用的轮廓及可选的实体回归。"""

import importlib.util
import itertools
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_hinges import MODES, assembly
from build_example import EXAMPLES, validate_rack
import rack_shop
from frame import sculta
from import_profiles import contour
from model import Design

CONFIGS = ROOT / "configs"
BASICS = EXAMPLES / "basics"
THREE_WAY_JOINT = BASICS / "three-way-joint"
RACK = EXAMPLES / "furniture" / "storage_rack"
DESK = EXAMPLES / "furniture" / "desk"


def parts(script):
    return dict(re.findall(r"^([A-Z]\w*) = (.+)$", script, re.MULTILINE))


def evaluate(source):
    result = subprocess.run(
        sculta() + ["eval", "--strict", "--scene", "--json"],
        input=source,
        capture_output=True,
        text=True,
        check=True,
    )
    report = json.loads(result.stdout)
    if not report["ok"] or report["boolean_approximate"]:
        raise AssertionError("Sculta 严格校验失败")
    return report["parts"]


class ProfileTests(unittest.TestCase):
    @unittest.skipUnless(os.getenv("SCULTA_BIN") or shutil.which("sculta"), "需要本地 Sculta")
    def test_profile_library(self):
        profiles = {"2020": 1, "2040": 3, "3030": 5, "3060": 7, "3090": 9, "4040": 5, "4080": 7}
        definitions = ['units("mm")']
        samples = []
        for code, holes in profiles.items():
            path = ROOT / "assets" / "profiles" / f"{code}.sculta"
            source = path.read_text(encoding="utf8")
            sample = f"P{code} = rail{code}(100)"
            self.assertTrue(source.rstrip().endswith(sample))
            result = evaluate(source)
            self.assertEqual(set(result), {"P" + code})
            part = result["P" + code]
            x, y = int(code[2:]) / 2, int(code[:2]) / 2
            self.assertEqual(part["bbox_min"], [-x, -y, 0])
            self.assertEqual(part["bbox_max"], [x, y, 100])
            self.assertEqual(part["genus"], holes)
            self.assertEqual(part["components"], 1)
            self.assertTrue(part["watertight"])
            self.assertEqual(part["non_manifold_edges"], 0)
            definitions.append(source.split('units("mm")', 1)[1].split(sample)[0])
            samples.append(f"Beam{code} = rail{code}(840) | move({len(samples)*100},0,0)")

        combined = evaluate("\n".join(definitions + samples))
        self.assertEqual(set(combined), {"Beam" + code for code in profiles})
        for part in combined.values():
            self.assertEqual(part["bbox_max"][2], 840)


class HardwareTests(unittest.TestCase):
    @unittest.skipUnless(os.getenv("SCULTA_BIN") or shutil.which("sculta"), "需要本地 Sculta")
    def test_family_parameters(self):
        library = (ROOT / "assets/hardware/families.sculta").read_text().split("# 放置示例")[0]
        calls = ["cube(30)", "straightPlate(6,30,5)", "lPlate(2,3,20,4)",
                 "xPlate(1,3,2,4,30,5)", "button(5,20)", "tBolt(40,8,16)",
                 "tNut(30,6)", "squareNut(20,4)", "springNut(40,6)", "slideNut(8,6,18)",
                 "foot(60,10,60)", "casterF(60,5)", "casterS(80,15)", "gusset(35)"]
        result = evaluate(library + "\n".join(f"Part{i} = {call}" for i, call in enumerate(calls)))
        self.assertEqual(len(result), len(calls))
        for part in result.values():
            self.assertTrue(part["watertight"])
            self.assertGreater(part["volume"], 0)
        self.assertEqual(result["Part0"]["genus"], 5)
        self.assertEqual(result["Part1"]["genus"], 6)
        self.assertEqual(max(result["Part1"]["size"]), 180)
        self.assertAlmostEqual(result["Part4"]["bbox_min"][2], -20)
        self.assertAlmostEqual(result["Part11"]["size"][2], 87)

    @unittest.skipUnless(os.getenv("SCULTA_BIN") or shutil.which("sculta"), "需要本地 Sculta")
    def test_concealed_hinges(self):
        for key, (_, edge, back) in MODES.items():
            src = assembly(key)
            closed = evaluate(src)
            self.assertEqual(len(closed), 108 if key == "Half" else 55)
            self.assertAlmostEqual(closed["RPanel"]["bbox_min"][0], edge)
            self.assertAlmostEqual(closed["RPanel"]["bbox_max"][1], back)
            if key == "Half":
                self.assertAlmostEqual(edge - closed["LPanel"]["bbox_max"][0], 2)
            for angle in (45, 90):
                result = evaluate(src.replace("angle = 0", f"angle = {angle}"))
                self.assertEqual(set(closed), set(result))
                for name, obj in result.items():
                    self.assertTrue(obj["watertight"])
                    self.assertEqual(obj["components"], 1)
                    self.assertAlmostEqual(obj["volume"], closed[name]["volume"], delta=1e-4)
                self.assertEqual(result["R0Adapter"], closed["R0Adapter"])
                if angle == 90:
                    self.assertAlmostEqual(result["RPanel"]["size"][0], 18)

    @unittest.skipUnless(os.getenv("SCULTA_BIN") or shutil.which("sculta"), "需要本地 Sculta")
    def test_socket_cap_family(self):
        path = ROOT / "assets/hardware/screws/SocketM6x20.sculta"
        definitions = path.read_text(encoding="utf8").split("# 放置示例")[0]
        sizes = {3: 5.5, 4: 7, 5: 8.5, 6: 10, 8: 13, 10: 16, 12: 18}
        calls = [f"M{d} = capM{d}(20)" for d in sizes]
        calls += [
            "Full = capM8(40)", "Partial = capM8(40,28)",
            "Custom = socketCap(6,30,1,10.4,6.2,5,3)",
            "Knurled = capM6Knurled(30)", "Legacy = makeSocketM6x20(30,1,5,3)",
        ]
        scene = [f"{call} | move({i*25},0,0)" for i, call in enumerate(calls)]
        parts = evaluate(definitions + "\n".join(scene))
        for d, diameter in sizes.items():
            part = parts[f"M{d}"]
            self.assertAlmostEqual(part["size"][0], diameter)
            self.assertAlmostEqual(part["bbox_min"][2], -20)
            self.assertAlmostEqual(part["bbox_max"][2], d)
        for part in parts.values():
            self.assertTrue(part["watertight"])
            self.assertEqual(part["components"], 1)
            self.assertEqual(part["genus"], 0)
        self.assertAlmostEqual(parts["Custom"]["size"][0], 10.4)
        self.assertAlmostEqual(parts["Custom"]["size"][2], 36.2)
        self.assertAlmostEqual(parts["Knurled"]["size"][0], 10.2)
        self.assertAlmostEqual(parts["Knurled"]["volume"], parts["Legacy"]["volume"])
        self.assertAlmostEqual(parts["Partial"]["size"][2], 48)
        self.assertGreater(parts["Partial"]["volume"], parts["Full"]["volume"])

    @unittest.skipUnless(os.getenv("SCULTA_BIN") or shutil.which("sculta"), "需要本地 Sculta")
    def test_hardware_library(self):
        library = ROOT / "assets" / "hardware"
        files = sorted(library.glob("*/*.sculta"))
        self.assertEqual(len(files), 95)
        expected_holes = {"BeamCube": 5, "PlateT5": 5, "PlateL5": 5}
        for path in files:
            with self.subTest(part=path.stem):
                result = evaluate(path.read_text(encoding="utf8"))
                names = {path.stem}
                if path.parent.name in {"hinges", "tools"}:
                    names = set(parts(path.read_text()))
                    self.assertIn(path.stem, names)
                if path.stem.startswith("Roll20"):
                    names.add("Ball" + path.stem)
                if path.stem.startswith("GD"):
                    components = ["Wheel", "Axle", "Foot", "Shaft", "Dial"]
                    components += ["Plate"] if path.stem.endswith("F") else ["Seat", "Lock", "Stud"]
                    names.update(prefix + path.stem for prefix in components)
                if path.stem == "SlotAngle2020":
                    names.update({"GrubXSlotAngle2020", "GrubZSlotAngle2020"})
                if path.stem == "Hammer40M8":
                    names.add("NutHammer40M8")
                if path.stem == "FootD50M8":
                    names.update({"StemFootD50M8", "LockFootD50M8"})
                self.assertEqual(set(result), names)
                if path.stem.startswith("Cube"):
                    cube = result[path.stem]
                    self.assertEqual(cube["genus"], 5)
                    # 三个开口面没有定位柱，按面到原点的距离核对公称边长。
                    half = int(path.stem[-2:]) / 2
                    self.assertAlmostEqual(cube["bbox_max"][0], half)
                    self.assertAlmostEqual(cube["bbox_min"][1], -half)
                    self.assertAlmostEqual(cube["bbox_max"][2], half)
                for part in result.values():
                    self.assertEqual(part["components"], 1)
                    self.assertTrue(part["watertight"])
                    self.assertEqual(part["non_manifold_edges"], 0)
                    self.assertGreater(part["volume"], 0)
                if path.parent.name == "nuts":
                    self.assertEqual(result[path.stem]["genus"], 1)
                if path.stem in expected_holes:
                    self.assertEqual(result[path.stem]["genus"], expected_holes[path.stem])

    @unittest.skipUnless(os.getenv("SCULTA_BIN") or shutil.which("sculta"), "需要本地 Sculta")
    def test_caster_travel(self):
        supports = ROOT / "assets/hardware/supports"
        for series, height, lift, diameter, width, plate, stud, length in [
            (40, 71, 10, 40, 20, 55, 8, 10),
            (60, 82, 10, 50, 25, 73, 12, 15),
            (80, 102, 15, 63, 30, 92, 12, 15),
        ]:
            for mount in ("F", "S"):
                key = f"GD{series}{mount}"
                with self.subTest(key=key):
                    src = (supports / f"{key}.sculta").read_text(encoding="utf8")
                    ps = evaluate(src.replace(f"lift{key} = 0", f"lift{key} = {lift}"))
                    wheel = ps["Wheel" + key]
                    self.assertAlmostEqual(wheel["bbox_min"][2], 0)
                    for value, target in zip(wheel["size"], [diameter, width, diameter]):
                        self.assertAlmostEqual(value, target)
                    self.assertAlmostEqual(ps["Foot" + key]["bbox_min"][2], -lift)
                    if mount == "F":
                        top = ps["Plate" + key]
                        self.assertEqual(top["genus"], 4)
                        self.assertAlmostEqual(top["size"][0], plate)
                    else:
                        top = ps["Seat" + key]
                        screw = ps["Stud" + key]
                        self.assertAlmostEqual(screw["size"][0], stud)
                        self.assertAlmostEqual(screw["size"][2], length)
                    self.assertAlmostEqual(top["bbox_max"][2], height)

    @unittest.skipUnless(os.getenv("SCULTA_BIN") or shutil.which("sculta"), "需要本地 Sculta")
    def test_photo_hardware_dimensions(self):
        # 螺钉以头下平面为基准。弹片螺母的商品标注高度不含外伸的弹片。
        library = ROOT / "assets" / "hardware"
        sizes = {
            "SocketM6x20": (10.2, 10.2, 26),
            "ButtonM6x10": (10, 10, 13),
            "ButtonM4x8": (7.6, 7.6, 10.2),
            "Turn20M4": (10, 6, 4.5),
            "Turn30M4": (15.5, 8, 6.3),
            "Turn40M4": (19.5, 8, 7.6),
            "Leaf20M4": (8.5, 14, 4.3),
            "Leaf30M4": (12.5, 20, 6.7),
            "Leaf40M4": (13.9, 20, 7.8),
            "Leaf3040M6": (12.5, 20, 6.8),
            "Clip2020": (19, 10.2, 4.7),
            "Clip3030A": (28.6, 15.7, 8.6),
            "Clip3030B": (28.6, 15.7, 8.6),
            "Clip4040": (37.5, 16.8, 8.6),
        }
        sample = []
        for index, name in enumerate(sizes):
            path, = library.glob(f"*/{name}.sculta")
            source = path.read_text(encoding="utf8")
            sample.append(source.rstrip() + f" | move({index * 50},0,0)")
        models = evaluate("\n".join(sample))
        for name, (width, length, height) in sizes.items():
            with self.subTest(part=name):
                x, y, z = models[name]["size"]
                self.assertAlmostEqual(x, width)
                self.assertAlmostEqual(y, length)
                if name.startswith("Leaf"):
                    self.assertGreater(z, height)
                else:
                    self.assertAlmostEqual(z, height)
                if name.startswith("Clip"):
                    self.assertEqual(models[name]["genus"], 1)
        self.assertEqual(models["SocketM6x20"]["bbox_min"][2], -20)
        self.assertEqual(models["ButtonM6x10"]["bbox_min"][2], -10)
        self.assertGreater(models["Clip3030A"]["volume"], models["Clip3030B"]["volume"])


class ExampleTests(unittest.TestCase):
    def test_three_way_joint(self):
        model = THREE_WAY_JOINT / "model.sculta"
        ids = parts(model.read_text(encoding="utf8"))
        self.assertEqual(set(ids), {"Post", "CapX", "ButtonY", "ClipY", "BeamX", "SideY"})
        self.assertEqual(
            contour(model, "outline2020"),
            contour(ROOT / "assets/profiles/2020.sculta", "outline2020"),
        )
        self.assertIn("makeClip2020(16.7,10.2,6.4,6.3)", ids["ClipY"])
        self.assertEqual(set(parts((THREE_WAY_JOINT / "key.sculta").read_text())), {"KeyY"})

    def solids(self, *sources):
        import trimesh
        from manifold3d import Manifold, Mesh64

        meshes = {}
        with tempfile.TemporaryDirectory() as tmp:
            for source in sources:
                out = Path(tmp) / f"{source.stem}.glb"
                subprocess.run(
                    sculta() + ["eval", "--strict", "--scene", "--out", out, source],
                    check=True, capture_output=True,
                )
                scene = trimesh.load_scene(out)
                for name in scene.graph.nodes_geometry:
                    matrix, key = scene.graph[name]
                    mesh = scene.geometry[key].copy().apply_transform(matrix).apply_scale(1000)
                    mesh.merge_vertices(merge_norm=True, merge_tex=True)
                    self.assertTrue(mesh.is_volume, name)
                    solid = Manifold(Mesh64(mesh.vertices, mesh.faces.astype("uint64")))
                    self.assertFalse(solid.is_empty(), name)
                    meshes[name] = solid
        return meshes

    @unittest.skipUnless(
        (os.getenv("SCULTA_BIN") or shutil.which("sculta"))
        and importlib.util.find_spec("trimesh") and importlib.util.find_spec("manifold3d"),
        "需要 Sculta、trimesh 和 manifold3d",
    )
    def test_storage_rack_fit(self):
        meshes = self.solids(RACK / "rack.sculta", THREE_WAY_JOINT / "key.sculta")
        tool = meshes.pop("KeyY")
        for n, z in enumerate(rack_shop.Z, 1):
            for post in ("LF", "LB", "RF", "RB"):
                suffix = f"{n:02d}_{post}"
                cap = meshes[f"CapX_{suffix}"]
                clip = meshes[f"ClipY_{suffix}"]
                button = meshes[f"ButtonY_{suffix}"]
                column = meshes[f"Post_{post}"]
                beam = meshes[f"Beam_{n:02d}_{post[1]}"]
                side = meshes[f"Side_{n:02d}_{post[0]}"]
                for a, b in itertools.combinations((cap, clip, button, column, beam, side), 2):
                    # GLB 的单精度米坐标在接触面有舍入误差。只忽略厚度小于 0.0005 mm 的薄片。
                    common = a ^ b
                    if not common.is_empty():
                        box = common.bounding_box()
                        self.assertLess(min(box[i+3] - box[i] for i in range(3)), 0.0005, suffix)
                front = post[1] == "F"
                key = tool.rotate((0, 0 if front else 180, 0)).translate(
                    (10 if post[0] == "L" else 700, z - 80, -10 if front else -270)
                )
                for part in (column, clip, button):
                    self.assertLess(abs((key ^ part).volume()), 1e-4, suffix)
                self.assertGreater((key ^ cap).volume(), 1, suffix)

    @unittest.skipUnless(
        (os.getenv("SCULTA_BIN") or shutil.which("sculta"))
        and importlib.util.find_spec("trimesh") and importlib.util.find_spec("manifold3d"),
        "需要 Sculta、trimesh 和 manifold3d",
    )
    def test_three_way_joint_fit(self):
        meshes = self.solids(THREE_WAY_JOINT / "model.sculta", THREE_WAY_JOINT / "key.sculta")

        def overlap(a, b):
            return abs((a ^ b).volume())

        for a, b in itertools.combinations(meshes, 2):
            volume = overlap(meshes[a], meshes[b])
            if {a, b} == {"KeyY", "CapX"}:
                self.assertGreater(volume, 1, "杯头装入后应阻挡扳手")
            else:
                self.assertLess(volume, 1e-4, (a, b))

        # GLB 使用米、Y 向上。转换为毫米后，CAD 的 +Y 对应 GLB 的 −Z。
        button = meshes["ButtonY"].translate((0, -80, 0)).rotate((0, 0, 90)).translate((0, 80, 0))
        side = meshes["SideY"].translate((0, 0, -0.2))
        self.assertLess(overlap(button, side), 1e-4)
        self.assertLess(overlap(meshes["ClipY"], side), 1e-4)
        for part in (button, side, meshes["ClipY"]):
            for dz in range(27):
                moving = part.translate((0, dz, 0))
                self.assertLess(overlap(moving, meshes["Post"]), 1e-4, dz)

    def test_hinge_sources(self):
        for key in MODES:
            source = EXAMPLES / "furniture" / "hinges" / (key + ".sculta")
            self.assertEqual(source.read_text(encoding="utf8"), assembly(key))

    def test_frames(self):
        for name in ("bench", "rack", "shelf", "enclosure", "demo-sway"):
            config = json.loads((CONFIGS / f"{name}.json").read_text(encoding="utf8"))
            model = "bench" if name == "demo-sway" else name
            source = (BASICS / model / "model.sculta").read_text(encoding="utf8")
            self.assertEqual(set(parts(source)), {p["id"] for p in Design(config).parts}, name)

    def test_storage_rack(self):
        rack = (RACK / "rack.sculta").read_text(encoding="utf8")
        show = (RACK / "show.sculta").read_text(encoding="utf8")
        self.assertTrue(show.startswith(rack))
        ids = parts(rack)
        self.assertEqual(sum(k.startswith("Seat_") for k in ids), 54)
        self.assertEqual(sum(k.startswith("Deck_") for k in ids), 9)
        self.assertEqual(sum(k.startswith(("Beam_", "Side_", "Post_")) for k in ids), 44)
        self.assertEqual(len(ids), 231)
        self.assertEqual(
            contour(RACK / "rack.sculta", "outline"),
            contour(THREE_WAY_JOINT / "model.sculta", "outline2020"),
        )
        counts = {row[0]: row[3] for row in rack_shop.HARDWARE}
        for prefix in ("ClipY", "ButtonY", "CapX"):
            self.assertEqual(counts[prefix], 40)
            self.assertEqual(sum(uid.startswith(prefix + "_") for uid in ids), counts[prefix])
        self.assertEqual([row[1] for row in rack_shop.HOLE_ROWS], list(range(27, 2386, 262)))
        self.assertEqual(rack_shop.HOLE_ROWS[-1], ["10", 2385, 10, 2390])
        self.assertEqual(sum(k.startswith("Carton_") for k in parts(show)), 18)
        self.assertIn("pitch = 262", rack)
        seat = contour(RACK / "rack.sculta", "seatOutline")
        for name in ("seat", "joint"):
            self.assertEqual(contour(RACK / f"{name}.sculta", "seatOutline"), seat)
        self.assertEqual(
            contour(RACK / "joint.sculta", "outline"), contour(RACK / "rack.sculta", "outline")
        )
        head = [(y, z) for y, z in seat if y < 0]
        a = math.radians(40)
        self.assertLess(max(abs(y * math.sin(a) + z * math.cos(a)) for y, z in head), 3.125)
        self.assertGreater(max(z for y, z in head), 3.125)
        self.assertEqual(max(z for y, z in seat if y > 2), -2)

    @unittest.skipUnless(importlib.util.find_spec("shapely"), "配合检查需要 Shapely")
    def test_clip_fit(self):
        from shapely.affinity import rotate, translate
        from shapely.geometry import Polygon

        model = RACK / "rack.sculta"
        support = Polygon(contour(model, "seatOutline"))
        rail = translate(Polygon(contour(model, "outline")), xoff=-10)
        self.assertTrue(support.is_valid and rail.is_valid)
        for index in range(141):
            tilt = 40 * min(1, (140 - index) / 80)
            distance = 12 * max(0, (60 - index) / 60)
            shape = translate(rotate(support, tilt, origin=(0, 0)), xoff=distance)
            self.assertLessEqual(shape.intersection(rail).area, 1e-8, (distance, tilt))
        board = Polygon([(2, -2), (238, -2), (238, 10), (2, 10)])
        overlap = board.intersection(support)
        self.assertEqual(overlap.area, 0)
        self.assertAlmostEqual(overlap.length, 21)
        self.assertGreater(support.intersection(rail).length, 0)

    def test_storage_sweep_data(self):
        d = json.loads((RACK / "comparison.json").read_text(encoding="utf8"))
        self.assertEqual(d["z_mm"][-1], 2390)
        for key, peak in [("plain", 4.482826), ("back", 1.839967)]:
            for i in range(41):
                nodes = d[key][f"{i / 2:g}"]
                self.assertEqual(len(nodes), 11)
                self.assertTrue(all(len(row) == 4 for row in nodes))
            self.assertAlmostEqual(d[key]["20"][-1][0], peak, places=6)
        self.assertAlmostEqual(
            1 - d["back"]["20"][-1][0] / d["plain"]["20"][-1][0], 0.589552, places=5
        )

    def test_desk_variants(self):
        for key, count, depth in [("angle", 105, 17), ("tap", 37, 18.5)]:
            model = DESK / f"{key}.sculta"
            source = model.read_text(encoding="utf8")
            ids = parts(source)
            for x, y in contour(model, "voids")[0]:
                self.assertAlmostEqual(math.hypot(x, y), 2.5, places=5)
            self.assertIn((-4, -15), contour(model, "outline"))
            self.assertIn((4, -15), contour(model, "outline"))
            self.assertEqual(len(ids), count)
            self.assertEqual(sum(s.startswith("T") for s in ids), 8)
            self.assertEqual(sum(s.startswith(("X", "Y", "P")) for s in ids), 8)
            self.assertEqual(
                sum(s.startswith(("J", "D")) for s in ids), 16 if key == "angle" else 0
            )
            self.assertEqual(sum(s.startswith("F") for s in ids), 0 if key == "angle" else 4)
            self.assertIn(f"cyl(2.25,{depth + 1},z0=-1", source)
            self.assertIn("box(width,depth,thickness,z0=0)", source)
            if key == "tap":
                self.assertIn("cyl(6,14,axis=x", source)
                self.assertIn("cyl(3.3,34,segs=28,axis=x", source)
                self.assertIn("cyl(2.75,34,axis=y", source)
                self.assertFalse(any(uid.startswith("N") for uid in ids))
                self.assertIn("_beamY = rail(depth - 100)\n    | mat(", source)
                self.assertIn("cyl(4.1,4,axis=y", source)
                self.assertIn("_buttonHead = revolve(", source)
                self.assertIn("cyl(2.309401,3,segs=6", source)
                self.assertIn("move(12,15,railZ)", ids["H01"])
                for i in (2, 4, 6, 8):
                    head, clip = ids[f"H{i:02}"], ids[f"F{i:02}"]
                    self.assertTrue(head.startswith("_buttonHead"))
                    self.assertTrue(clip.startswith("_springClip"))
                    self.assertEqual(head.split("move")[1], clip.split("move")[1])
                self.assertIn("move(15,26.5,railZ)", ids["F02"])

    @unittest.skipUnless(os.getenv("SCULTA_BIN") or shutil.which("sculta"), "需要本地 Sculta")
    def test_sculta(self):
        models = {}
        for path in EXAMPLES.rglob("*.sculta"):
            source = path.read_text(encoding="utf8")
            model = models[path] = evaluate(source)
            self.assertEqual(set(model), set(parts(source)), path)
            if path.parent == THREE_WAY_JOINT and path.stem == "model":
                self.assertEqual(model["CapX"]["bbox_min"][0], -8.5)
                self.assertEqual(model["CapX"]["bbox_max"][0], 21.5)
                self.assertEqual(model["ButtonY"]["bbox_max"][1], 17)
                for name in ("BeamX", "SideY"):
                    self.assertEqual(model[name]["bbox_max"][2], 90)
                    self.assertGreater(model[name]["tags"]["thread"], 0)
            elif path.parent.parent == BASICS and path.parent != THREE_WAY_JOINT:
                config_path = CONFIGS / f"{path.parent.name}.json"
                config = json.loads(config_path.read_text(encoding="utf8"))
                expected = evaluate(Design(config).script)
                self.assertEqual(model.keys(), expected.keys())
                for uid, part in model.items():
                    for key in ("bbox_min", "bbox_max", "genus"):
                        self.assertEqual(part[key], expected[uid][key], (path, uid, key))
                    self.assertAlmostEqual(part["volume"], expected[uid]["volume"], places=5)
        validate_rack(models[RACK / "rack.sculta"], models[RACK / "show.sculta"])
