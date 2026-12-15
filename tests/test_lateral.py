"""空间刚度、梁端弹簧、静平衡和无效约束的独立核对。"""

import json
from math import isclose
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import lateral  # noqa: E402
from model import Design  # noqa: E402


def _input(n=2, base="fixed", joint=500):
    config = json.loads((ROOT / "examples" / "bench.json").read_text(encoding="utf8"))
    config["frame"]["levels"] = n
    model = Design(config)
    return dict(
        model.mechanical,
        members=model.members,
        zs=model.zs,
        lateral={
            "force_x_N": 100,
            "force_y_N": 150,
            "base": base,
            "joint_Nm_rad": joint,
            "torsion_mm4": 10000,
            "poisson": 0.33,
        },
    )


class SpatialFrame(unittest.TestCase):
    def test_cantilevers(self):
        # 全铰梁端、固定柱脚、对称顶推时，四根柱等效为四个并联的悬臂。
        data = _input(joint=0)
        e = data["load"]["E_MPa"]
        h = data["zs"][-1]
        sec = data["section"]
        ref_k = 12 * e * sec["ix_mm4"] / h**3
        for axis, r in lateral.solve(data).items():
            f = r["force_N"]
            self.assertAlmostEqual(r["stiffness_N_mm"], ref_k, places=7)
            self.assertAlmostEqual(r["mean_displacement_mm"], f / ref_k, places=8)
            self.assertAlmostEqual(r["max_displacement_mm"], f / ref_k, places=8)
            for key, column in r["posts"].items():
                for node in column:
                    z = node["xyz"][2]
                    expected = f / 4 * z**2 * (3 * h - z) / (6 * e * sec["ix_mm4"])
                    self.assertAlmostEqual(node["u" + axis + "_mm"], expected, places=8)
                reaction = r["reactions"][key]
                self.assertAlmostEqual(reaction["f" + axis + "_N"], -f / 4, places=7)
                self.assertAlmostEqual(reaction["fz_N"], 0, places=7)
                if axis == "x":
                    self.assertAlmostEqual(reaction["my_Nmm"], -f * h / 4, places=4)
                else:
                    self.assertAlmostEqual(reaction["mx_Nmm"], f * h / 4, places=4)
                self.assertAlmostEqual(
                    r["member_results"][key]["max_stress_MPa"], f * h / 4 / sec["wx_mm3"], places=7
                )

    def test_pinned_reactions_and_local_equilibrium(self):
        data = _input(n=3, base="pinned")
        results = lateral.solve(data)
        json.dumps(results, allow_nan=False)
        for axis, r in results.items():
            self.assertEqual(r["free_dof_count"], 6 * 4 * 4 - 12)
            self.assertEqual(len(r["drift_ratios"]), 3)
            self.assertAlmostEqual(r["max_drift_ratio"], max(r["drift_ratios"]))
            self.assertLess(r["balance_error_N"], 1e-6)
            self.assertLess(r["moment_balance_error_Nmm"], 1e-4)
            h = data["zs"][-1]
            span = data["frame"]["width" if axis == "x" else "depth"] - data["section"]["size"]
            for i, reaction in enumerate(r["reactions"].values()):
                for key in ("mx_Nmm", "my_Nmm", "mz_Nmm"):
                    self.assertEqual(reaction[key], 0)
                side = i % 2 if axis == "x" else i // 2
                uplift = (2 * side - 1) * h * r["force_N"] / (2 * span)
                self.assertAlmostEqual(reaction["fz_N"], uplift, places=6)
            for member in r["member_results"].values():
                for seg in member["segments"]:
                    a, b, L = seg["start"], seg["end"], seg["length_mm"]
                    for k in ("fx_N", "fy_N", "fz_N", "mx_Nmm"):
                        self.assertAlmostEqual(a[k] + b[k], 0)
                    self.assertAlmostEqual(a["my_Nmm"] + b["my_Nmm"] - b["fz_N"] * L, 0)
                    self.assertAlmostEqual(a["mz_Nmm"] + b["mz_Nmm"] + b["fy_N"] * L, 0)

    def test_linearity_and_fixity(self):
        data = _input(n=6)
        first = lateral.solve(data)
        data["lateral"].update(force_x_N=200, force_y_N=0)
        second = lateral.solve(data)
        self.assertAlmostEqual(second["x"]["max_drift_ratio"], 2 * first["x"]["max_drift_ratio"])
        self.assertAlmostEqual(
            second["x"]["max_displacement_mm"], 2 * first["x"]["max_displacement_mm"]
        )
        self.assertEqual(second["y"]["mean_displacement_mm"], 0)
        self.assertEqual(second["y"]["stiffness_N_mm"], first["y"]["stiffness_N_mm"])
        data["lateral"]["joint_Nm_rad"] = 1e6
        stiff = lateral.solve(data)
        pinned = lateral.solve(_input(n=6, base="pinned"))
        for k in ("x", "y"):
            self.assertGreater(stiff[k]["stiffness_N_mm"], first[k]["stiffness_N_mm"])
            self.assertLess(pinned[k]["stiffness_N_mm"], first[k]["stiffness_N_mm"])

    def test_rotational_spring_energy(self):
        # 独立保留两个梁面转角解 2×2 线性方程，再与凝聚后的模态能量比较。
        L, offset, ea, ei, gj, k = 650, 15, 2e7, 1.6e9, 3e8, 5e5
        u = [0.01, 0.04, 0.022, 0.02, -0.01, 0.003, -0.01, 0.01, 0.03, 0.012, 0.003, -0.002]
        modes = lateral._modes(L, offset, ea, ei, gj, k)
        energy = sum(0.5 * coeff * sum(u[j] * a for j, a in vector) ** 2 for coeff, vector in modes)
        ref = ea * (u[6] - u[0]) ** 2 / (2 * L)
        ref += 0.5 * (u[9] - u[3]) ** 2 / (L / gj + 2 / k)
        for v, r, sign in [(1, 5, 1), (2, 4, -1)]:
            theta1, theta2 = sign * u[r], sign * u[r + 6]
            chord = (u[v + 6] - u[v] - offset * (theta1 + theta2)) / L
            a, b = 4 * ei / L + k, 2 * ei / L
            rhs1 = 6 * ei / L * chord + k * theta1
            rhs2 = 6 * ei / L * chord + k * theta2
            f1 = (a * rhs1 - b * rhs2) / (a * a - b * b)
            f2 = (a * rhs2 - b * rhs1) / (a * a - b * b)
            ref += k * ((theta1 - f1) ** 2 + (theta2 - f2) ** 2) / 2
            ref += 2 * ei / L * ((f1 - chord) ** 2 + (f1 - chord) * (f2 - chord) + (f2 - chord) ** 2)
        self.assertTrue(isclose(energy, ref, rel_tol=1e-12))

    def test_unstable_or_invalid(self):
        with self.assertRaisesRegex(ValueError, "机构"):
            lateral.solve(_input(base="pinned", joint=0))
        for key, value in [
            ("base", "loose"),
            ("force_x_N", -1),
            ("force_y_N", True),
            ("torsion_mm4", 0),
            ("joint_Nm_rad", float("inf")),
            ("joint_Nm_rad", -1),
            ("poisson", 0.5),
        ]:
            data = _input()
            data["lateral"][key] = value
            with self.assertRaises(ValueError):
                lateral.solve(data)
        data = _input()
        data["members"][0]["length"] += 100
        with self.assertRaises(ValueError):
            lateral.solve(data)


if __name__ == "__main__":
    unittest.main()
