"""静载计算的手算对照、边界和异常输入。所有数值均为测试数据。"""

import json
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import mechanics

FRAME = {"width": 1040, "depth": 540, "height": 500}
SEC = {"size": 20, "area_mm2": 150, "ix_mm4": 6000, "mass_kg_m": 0.4}
LOAD = {"payload_kg": 4, "allowable_MPa": 60, "joint_allowable_N": 100}
G = 9.80665


class StaticChecks(unittest.TestCase):
    def test_uniform(self):
        r = mechanics.check(FRAME, SEC, LOAD, 2.0)
        x = r["beam"]
        self.assertEqual(r["status"], "pass")
        # 1 m 梁自重 0.4 kg，顶板 1 kg，有效载荷 2 kg。
        u = 3.4 * G
        self.assertEqual(x["span_mm"], 1000)
        self.assertAlmostEqual(x["reaction_N"], 1.5 * u / 2)
        self.assertAlmostEqual(x["stress_MPa"], 1.5 * u * 1000 / 8 / 600)
        self.assertAlmostEqual(x["deflection_mm"], 5 * u * 1000**3 / (384 * 69000 * 6000))
        self.assertAlmostEqual(x["required_ix_mm4"], 6000 * x["deflection_mm"] / (1000 / 300))
        self.assertAlmostEqual(x["required_wx_mm3"], x["moment_Nmm"] / 60)
        self.assertAlmostEqual(r["mass"]["profiles_kg"], 3.2)
        self.assertAlmostEqual(r["column"]["axial_N"], 9.2 * G * 1.5 / 4)
        self.assertAlmostEqual(r["column"]["euler_N"], math.pi**2 * 69000 * 6000 / 500**2)
        self.assertAlmostEqual(r["joint"]["demand_N"], x["reaction_N"])

    def test_center(self):
        r = mechanics.check(FRAME, SEC, {**LOAD, "case": "center", "share": 1})
        x = r["beam"]
        # 跨中点力叠加型材均布自重。
        self.assertAlmostEqual(x["point_N"], 4 * G)
        self.assertAlmostEqual(x["moment_Nmm"], 1.5 * G * (4 * 250 + 0.4 * 125))
        self.assertAlmostEqual(
            x["deflection_mm"], (4 / 48 + 5 * 0.4 / 384) * G * 1000**3 / (69000 * 6000)
        )
        self.assertAlmostEqual(r["column"]["axial_N"], (3.2 / 4 + 4 / 2) * 1.5 * G)

    def test_side_panels_and_levels(self):
        panels = dict(top=2, bottom=4, front=1, back=3, left=10, right=2)
        r = mechanics.check({**FRAME, "levels": 3}, SEC, LOAD, panels)
        self.assertAlmostEqual(r["mass"]["profiles_kg"], 4.4)
        self.assertAlmostEqual(r["mass"]["panels_kg"], 22)
        self.assertAlmostEqual(r["beam"]["uniform_N"], (0.4 + 2 + 2) * G)
        self.assertAlmostEqual(r["beam"]["point_N"], 3 * G)
        self.assertAlmostEqual(r["edge"]["point_N"], 10 * G)
        self.assertAlmostEqual(r["column"]["axial_N"], ((4.4 + 6) / 4 + (2 + 3 + 10) / 2) * 1.5 * G)
        self.assertEqual(r["joint"]["demand_N"], r["edge"]["reaction_N"])

    def test_k_and_factor(self):
        r0 = mechanics.check(FRAME, SEC, LOAD)
        r1 = mechanics.check(FRAME, SEC, {**LOAD, "factor": 3, "k": 2})
        self.assertEqual(r1["column"]["euler_N"], r0["column"]["euler_N"] / 4)
        self.assertEqual(r1["column"]["axial_N"], 2 * r0["column"]["axial_N"])
        self.assertEqual(r1["beam"]["stress_MPa"], 2 * r0["beam"]["stress_MPa"])
        self.assertEqual(r1["beam"]["deflection_mm"], r0["beam"]["deflection_mm"])

    def test_incomplete(self):
        r = mechanics.check(FRAME, {"size": 20, "area_mm2": 150, "ix_mm4": 6000}, {"payload_kg": 0})
        self.assertAlmostEqual(r["section"]["mass_kg_m"], 0.405)
        self.assertEqual(r["status"], "review")
        self.assertEqual(len(r["warnings"]), 2)
        self.assertIn("缺少单个梁端", mechanics.markdown(r))
        self.assertIn("适用边界", mechanics.markdown(r))
        json.dumps(r, allow_nan=False)

    def test_failures(self):
        for frame, load, expected in [
            (FRAME, {"payload_kg": 500}, "挠度超限"),
            (FRAME, {**LOAD, "joint_allowable_N": 1}, "许用值"),
            (FRAME, {**LOAD, "allowable_MPa": 0.001}, "应力超限"),
            ({**FRAME, "height": 10000}, LOAD, "欧拉临界力"),
        ]:
            with self.subTest(reason=expected):
                r = mechanics.check(frame, SEC, load)
                self.assertEqual(r["status"], "fail")
                self.assertIn(expected, " ".join(r["warnings"]))

    def test_invalid_inputs(self):
        for key, val in (
            ("case", "tip"),
            ("share", 0.4),
            ("share", 1.001),
            ("payload_kg", -1),
            ("payload_kg", True),
            ("factor", 0.9),
            ("k", 0),
            ("E_MPa", float("nan")),
            ("allowable_MPa", float("inf")),
            ("joint_allowable_N", "50"),
            ("deflect_ratio", 300),
        ):
            with self.subTest(key=key, val=val), self.assertRaises(ValueError):
                mechanics.check(FRAME, SEC, {**LOAD, key: val})
        for f, s, p in (
            ({"width": 40}, {}, 0),
            ({"levels": 2.0}, {}, 0),
            ({}, {"ix_mm4": 0}, 0),
            ({}, {"ix_mm4": 20000}, 0),
            ({}, {}, -0.1),
            ({}, {}, {"bootom": 0}),
        ):
            with self.subTest(f=f, s=s, p=p), self.assertRaises(ValueError):
                mechanics.check({**FRAME, **f}, {**SEC, **s}, LOAD, p)


if __name__ == "__main__":
    unittest.main()
