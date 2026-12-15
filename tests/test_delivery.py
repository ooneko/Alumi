"""分包隔离、参数门槛和独立复算的回归验证。"""

from pathlib import Path
import json
import sys
import subprocess
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import delivery, lists, model, shop
import frame


def sample():
    return json.loads((ROOT / "examples/bench.json").read_text(encoding="utf8"))


class DeliveryTests(unittest.TestCase):
    def prepare(self, c):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        p = Path(temp.name)
        m = model.Design(c)
        stock = {**shop.DEFAULT_STOCK, **c.get("stock", {})}
        bars = shop.plan(m.members, stock)
        steps = lists.write(p, m, bars, stock)
        shop.dxf(p / "dxf", m.section, m.panels)
        for name in ("preview.png", "model.glb", "mechanics.md"):
            (p / name).write_bytes(b"dummy")
        delivery.write(p, m, [m.w, m.d, m.h], steps, bars, stock, False)
        return p / delivery.BASE, m

    def test_three_packages_with_isolated_content(self):
        p, m = self.prepare(sample())
        self.assertEqual(len(list(p.glob("*.zip"))), 3)
        for key, (name, book, title) in list(delivery.ROLES.items())[:3]:
            with self.subTest(key=key), ZipFile(p / (name + ".zip")) as z:
                self.assertIsNone(z.testzip())
                files = [Path(f).name for f in z.namelist()]
                self.assertIn(book + ".xlsx", files)
                text = z.read(name + "/" + title + ".html").decode()
                self.assertIn(delivery.version(m), text)
                if key == "aluminum":
                    self.assertIn("E3030.dxf", files)
                    self.assertNotIn("B01.dxf", files)
                    self.assertIn("M8 × 1.25", text)
                    self.assertNotIn("聚碳酸酯", text)
                if key == "panels":
                    self.assertNotIn("E3030", text)
                    self.assertNotIn("E3030.dxf", files)
                    self.assertIn("B02.dxf", files)
                    self.assertNotIn("攻丝", text)
                    self.assertNotIn("螺钉", text)
                if key == "assembly":
                    self.assertIn("三维装配.html", files)
                    self.assertIn("安装说明.md", files)
                    self.assertNotIn(".csv", z.read(name + "/安装说明.md").decode())
                    self.assertIn("I03", text)

    def test_pre_rename_project_preserves_edits(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in ("model.glb", "index.html", "design.json"):
                (folder / name).write_bytes(b"file")
            (folder / frame.LEGACY_STAMP).write_text(json.dumps(frame.stamp(folder)), encoding="utf8")
            frame.verify_target(folder)
            (folder / "index.html").write_bytes(b"local edit")
            with self.assertRaises(ValueError):
                frame.verify_target(folder)

    def test_empty_panels(self):
        p, m = self.prepare({**sample(), "panels": []})
        f = p / "02-板材厂商"
        self.assertFalse(list(f.rglob("*.dxf")))
        self.assertIn("无需板材报价", (f / "板材加工图.html").read_text(encoding="utf8"))

    def test_analysis_requires_data_or_explicit_estimate(self):
        data = {**sample(), "simulation": True}
        with self.assertRaisesRegex(ValueError, "商家参数"):
            model.Design(data)
        with self.assertRaisesRegex(ValueError, "不匹配"):
            model.Design({**data, "allow_estimates": True, "properties": {"profile": "E4040"}})
        with self.assertRaises(ValueError):
            model.Design({**data, "allow_estimates": "false"})
        props = {
            "profile": "E3030",
            "alloy": "测试",
            "source": "单测",
            "kg_per_m": 0.91,
            "area_mm2": 336,
            "ix_mm4": 29045,
            "wx_mm3": 1936,
            "E_MPa": 69000,
            "allowable_MPa": 70,
        }
        data["load"]["joint_allowable_N"] = 400
        data["lateral"] = dict(
            force_x_N=45,
            force_y_N=35,
            base="fixed",
            joint_Nm_rad=900,
            torsion_mm4=6000,
            poisson=0.32,
            frequency_hz=1.5,
            cycles=6,
            damping_ratio=0.05,
            moving_mass_kg=40,
        )
        design = model.Design({**data, "properties": props})
        self.assertEqual(design.missing, [])
        self.assertEqual(design.mechanical["section"]["mass_kg_m"], 0.91)

    def test_simulation_standalone(self):
        p, m = self.prepare(
            {**sample(), "simulation": True, "allow_estimates": True, "properties": {"m_per_kg": 1.25}}
        )
        self.assertEqual(len(list(p.glob("*.zip"))), 4)
        with ZipFile(p / "04-力学仿真.zip") as z:
            z.extractall(p / "roundtrip")
        folder = p / "roundtrip" / "04-力学仿真"
        subprocess.run(
            [sys.executable, "-B", "solve_case.py"], cwd=folder, capture_output=True, check=True
        )
        for ext in ["json", "vtk"]:
            self.assertEqual(
                (folder / f"recomputed.{ext}").read_bytes(), (folder / f"result.{ext}").read_bytes()
            )
        for suffix in ("-sway.json", "-lateral.vtk", "-x.csv", "-y.csv"):
            self.assertEqual(
                (folder / ("result" + suffix)).read_bytes(),
                (folder / ("recomputed" + suffix)).read_bytes(),
            )
        h = json.loads((folder / "result-sway.json").read_text(encoding="utf8"))
        self.assertEqual(set(h["cases"]), {"left", "right", "front", "back"})
        for pos, neg in [("left", "right"), ("back", "front")]:
            self.assertAlmostEqual(
                h["cases"][pos]["displacement_mm"], -h["cases"][neg]["displacement_mm"]
            )
        self.assertTrue((folder / "晃动回放.html").is_file())
        data = json.loads((folder / "input.json").read_text(encoding="utf8"))
        self.assertEqual(data["section"]["mass_kg_m"], 0.8)
        self.assertTrue(data["missing"])
        self.assertIn("估算预览", (folder / "力学仿真报告.html").read_text(encoding="utf8"))
