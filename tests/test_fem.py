"""有限元结果与独立静力解、节点坐标、荷载分配及静力平衡相互核验。"""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import fem  # noqa: E402
from model import Design  # noqa: E402

G = 9.80665


def _frame():
    """1000、500 mm 的净跨。默认不含自重，便于分别检查荷载项。"""
    data = {
        "frame": dict(levels=2, width=1040, depth=540, height=600),
        "section": dict(size=20, area_mm2=150, ix_mm4=6000, wx_mm3=600, mass_kg_m=0),
        "load": dict(E_MPa=70000, case="uniform", payload_kg=20, share=0.5, factor=1.5),
        "mass": {"by_face_kg": {}},
        "zs": [10, 590],
        "members": [],
    }
    for name, x, y in [("P01", 10, 10), ("P02", 1030, 10), ("P03", 10, 530), ("P04", 1030, 530)]:
        data["members"].append(dict(id=name, at=[x, y, 0], length=600, axis="z"))
    for z, i in [(10, 1), (590, 3)]:
        for axis, idx, x, y, length in [
            ("x", i, 20, 10, 1000),
            ("x", i + 1, 20, 530, 1000),
            ("y", i, 10, 20, 500),
            ("y", i + 1, 1030, 20, 500),
        ]:
            data["members"].append(
                dict(id=axis.upper() + str(idx).zfill(2), axis=axis, at=[x, y, z], length=length)
            )
    return data


class FrameFEM(unittest.TestCase):
    def test_uniform_analytic_and_constraints(self):
        data = _frame()
        r = fem.solve(data)
        nodes = r["nodes"]
        self.assertEqual(r["dof_count"], 4 * 4 + 8 * 24)
        self.assertEqual(r["free_dof_count"], r["dof_count"] - 4)
        self.assertEqual(len(nodes), 4 * 4 + 8 * 13)
        self.assertEqual(len(r["elements"]), 4 * 3 + 8 * 12)
        for f in r["reactions_N"].values():
            self.assertAlmostEqual(f, 5 * G, places=8)
        post = next(p for p in nodes if p["xyz"] == [10, 10, 590])
        x = next(p for p in nodes if p["xyz"] == [20, 10, 590])
        y = next(p for p in nodes if p["xyz"] == [10, 20, 590])
        self.assertEqual(x["uz_dof"], post["uz_dof"])
        self.assertEqual(y["uz_dof"], post["uz_dof"])
        self.assertEqual(x["uz_mm"], post["uz_mm"])
        self.assertTrue(all(p["uz_mm"] == 0 for p in nodes if p["xyz"][2] == 0))
        axial = 5 * G * 590 / (70000 * 150)
        self.assertAlmostEqual(post["uz_mm"], -axial, places=9)
        relative = 5 * 10 * G * 1000**3 / (384 * 70000 * 6000)
        self.assertAlmostEqual(r["member_results"]["X03"]["midspan_deflection_mm"], relative, places=9)
        self.assertAlmostEqual(r["max_down_mm"], relative + axial, places=9)
        self.assertAlmostEqual(r["max_stress_MPa"], 10 * G * 1000 / 8 / 600, places=8)
        self.assertAlmostEqual(r["member_results"]["P01"]["max_stress_MPa"], 5 * G / 150, places=9)
        # 中点和四分点在该网格上都是节点，验证场分布而非只比摘要值。
        node = next(p for p in nodes if p["xyz"] == [270, 10, 590])
        q = 10 * G / 1000
        ref = q * 250 * (1000**3 - 2 * 1000 * 250**2 + 250**3) / (24 * 70000 * 6000)
        self.assertAlmostEqual(node["uz_mm"], -ref - axial, places=9)
        cells = [c for c in r["elements"] if c["member"] == "X03"]
        self.assertAlmostEqual(cells[2]["stress_MPa"], q * 250 * 750 / 2 / 600, places=8)
        self.assertAlmostEqual(cells[5]["stress_MPa"], r["max_stress_MPa"], places=8)
        json.dumps(r, allow_nan=False)

    def test_point_transfer_and_factor(self):
        data = _frame()
        data["load"].update(case="center", share=1)
        r = fem.solve(data, 6)
        self.assertAlmostEqual(r["reactions_N"]["P01"], 10 * G, places=8)
        self.assertAlmostEqual(r["reactions_N"]["P03"], 0, places=8)
        self.assertAlmostEqual(
            r["member_results"]["X03"]["midspan_deflection_mm"],
            20 * G * 1000**3 / (48 * 70000 * 6000),
            places=8,
        )
        self.assertAlmostEqual(r["max_stress_MPa"], 20 * G * 1000 / 4 / 600, places=8)
        # 两端沉降不同的无载铰接梁不产生附加约束弯矩。
        self.assertAlmostEqual(r["member_results"]["Y03"]["max_stress_MPa"], 0, places=8)
        data["load"]["factor"] = 4
        self.assertEqual(fem.solve(data, 6), r)

    def test_mass_assignment(self):
        data = _frame()
        data["load"]["share"] = 0.7
        data["mass"]["by_face_kg"].update(top=2, bottom=6, front=1, back=4, left=3, right=8)
        data["section"]["mass_kg_m"] = 0.5
        r = fem.solve(data)
        self.assertAlmostEqual(r["applied_N"], (20 + 24 + 8.4 * 0.5) * G, places=8)
        for corner, kg in zip(r["reactions_N"], [7 + 0.5 + 1.5, 7 + 0.5 + 4, 3 + 2 + 1.5, 3 + 2 + 4]):
            self.assertAlmostEqual(r["reactions_N"][corner], (kg + 2 + 1.05) * G, places=7)
        for name, u, p in [
            ("X01", 3.5, 0),
            ("X03", 15.5, 1),
            ("X04", 7.5, 4),
            ("Y03", 0.25, 3),
            ("Y04", 0.25, 8),
        ]:
            v = r["member_results"][name]
            self.assertAlmostEqual(v["uniform_N"], u * G)
            self.assertAlmostEqual(v["point_N"], p * G)
            self.assertAlmostEqual(v["right_reaction_N"], (u + p) * G / 2, places=7)
        self.assertLess(r["balance_error_N"], 1e-8)

    def test_mesh_refinement(self):
        for cfg in (ROOT / "examples").glob("*.json"):
            m = Design(json.loads(cfg.read_text(encoding="utf8")))
            data = dict(m.mechanical, members=m.members, zs=m.zs)
            original = json.dumps(data)
            a = fem.solve(data, 6)
            b = fem.solve(data, 12)
            self.assertEqual(json.dumps(data), original)
            self.assertAlmostEqual(a["applied_N"], data["mass"]["total_kg"] * G, places=6)
            self.assertAlmostEqual(a["max_down_mm"], b["max_down_mm"], places=8)
            self.assertAlmostEqual(a["max_stress_MPa"], b["max_stress_MPa"], places=7)
            self.assertLess(max(b["verification"].values()), 1e-7)
            self.assertGreater(len(b["elements"]), len(a["elements"]))

    def test_stiffness_and_weight(self):
        data = _frame()
        base = fem.solve(data)
        data["section"]["ix_mm4"] *= 2
        data["section"]["wx_mm3"] *= 2
        changed = fem.solve(data)
        self.assertAlmostEqual(changed["max_stress_MPa"] * 2, base["max_stress_MPa"])
        self.assertAlmostEqual(
            changed["member_results"]["X03"]["midspan_deflection_mm"] * 2,
            base["member_results"]["X03"]["midspan_deflection_mm"],
        )
        data["section"]["mass_kg_m"] = 0.5
        heavier = fem.solve(data)
        self.assertAlmostEqual(heavier["applied_N"] - changed["applied_N"], 8.4 * 0.5 * G)
        self.assertGreater(heavier["max_down_mm"], changed["max_down_mm"])

    def test_invalid(self):
        for d in (1, 5, 2.0, True, 50):
            with self.assertRaises(ValueError):
                fem.solve(_frame(), d)
        for key, f, v in [
            ("load", "share", 1.1),
            ("section", "area_mm2", 0),
            ("load", "case", "offset"),
            ("load", "payload_kg", float("nan")),
        ]:
            data = _frame()
            data[key][f] = v
            with self.assertRaises(ValueError):
                fem.solve(data)
        data = _frame()
        data["members"][4]["at"][1] = 25
        with self.assertRaises(ValueError):
            fem.solve(data)
        data = _frame()
        data["members"].pop()
        with self.assertRaises(ValueError):
            fem.solve(data)


if __name__ == "__main__":
    unittest.main()
