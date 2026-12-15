"""供应商与实测型材数据的优先级、单位、追溯和兼容性测试。"""

import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import materials  # noqa: E402
import mechanics  # noqa: E402
from import_profiles import load_profile, metadata  # noqa: E402


def profile(key="E3030"):
    return load_profile(key)


class MaterialTests(unittest.TestCase):
    def test_sculta_sections_match_metadata(self):
        for key, record in metadata().items():
            with self.subTest(key=key):
                self.assertNotIn("outer", record)
                self.assertNotIn("holes", record)
                section = load_profile(key)
                self.assertEqual(len(section["holes"]), record["hole_count"])
                for field in ("area_mm2", "ix_mm4", "iy_mm4", "mass_kg_m", "centroid_mm"):
                    self.assertEqual(section[field], record[field])
                for axis in zip(*section["outer"]):
                    self.assertEqual(
                        (min(axis), max(axis)), (-record["size"] / 2, record["size"] / 2)
                    )

    def test_default_unchanged(self):
        for key in ("E2020", "E3030", "E4040"):
            with self.subTest(key=key):
                raw = profile(key)
                s, p, notes = materials.resolve(raw, {"payload_kg": 10}, {})
                self.assertEqual(p["E_MPa"], 69000)
                self.assertIsNone(p["allowable_MPa"])
                self.assertEqual(s["mass_kg_m"], raw["mass_kg_m"])
                self.assertAlmostEqual(s["mass_kg_m"] * s["m_per_kg"], 1)
                self.assertAlmostEqual(s["wx_mm3"], 2 * raw["ix_mm4"] / raw["size"])
                self.assertEqual(s["density_kg_m3"], 2700)
                self.assertFalse(any(x.startswith("请复核") for x in notes))

    def test_measured_weight_changes_self_weight_only(self):
        raw = profile()
        load = {"payload_kg": 10}
        frame = {"width": 900, "depth": 520, "height": 720}
        baseline = mechanics.check(frame, raw, load)
        for prop in [{"kg_per_m": 0.8}, {"m_per_kg": 1.25}]:
            with self.subTest(prop=prop):
                s, p, notes = materials.resolve(raw, load, prop)
                self.assertAlmostEqual(s["mass_kg_m"], 0.8)
                self.assertAlmostEqual(s["m_per_kg"], 1.25)
                self.assertEqual(s["ix_mm4"], raw["ix_mm4"])
                self.assertEqual(s["area_mm2"], raw["area_mm2"])
                self.assertTrue(any(x.startswith("请复核") and "米重" in x for x in notes))
                result = mechanics.check(frame, s, p)
                self.assertAlmostEqual(result["mass"]["profiles_kg"], 8.08 * 0.8)
                self.assertLess(result["beam"]["deflection_mm"], baseline["beam"]["deflection_mm"])
                self.assertAlmostEqual(result["column"]["euler_N"], baseline["column"]["euler_N"])

    def test_section_derived_values_and_provenance(self):
        raw = profile()
        props = {
            "source": "测试数据单",
            "alloy": "示例状态",
            "area_mm2": 330,
            "density_kg_m3": 2710,
            "iy_mm4": 26700,
            "E_MPa": 70500,
            "allowable_MPa": 80,
        }
        load = {"payload_kg": 20, "allowable_MPa": None}
        before = copy.deepcopy((raw, load, props))
        s, p, notes = materials.resolve(raw, load, props)
        self.assertEqual((raw, load, props), before)
        self.assertEqual(s["source"], raw["source"])
        self.assertEqual(s["properties_source"], "测试数据单")
        self.assertEqual(s["alloy"], "示例状态")
        self.assertAlmostEqual(s["mass_kg_m"], 0.8943)
        self.assertEqual(s["ix_mm4"], 26700)
        self.assertEqual(s["axis_ix_mm4"], s["axis_iy_mm4"])
        self.assertEqual(s["wx_mm3"], 1780)
        self.assertEqual(p["E_MPa"], 70500)
        self.assertEqual(p["allowable_MPa"], 80)
        self.assertIn("双轴等值", " ".join(notes))

    def test_axes_use_smaller_values_independently(self):
        s, _, notes = materials.resolve(
            profile(), {}, {"ix_mm4": 31000, "iy_mm4": 29000, "wx_mm3": 1830, "wy_mm3": 1900}
        )
        self.assertEqual((s["axis_ix_mm4"], s["axis_iy_mm4"]), (31000, 29000))
        self.assertEqual((s["axis_wx_mm3"], s["axis_wy_mm3"]), (1830, 1900))
        self.assertEqual((s["ix_mm4"], s["wx_mm3"]), (29000, 1830))
        self.assertIn("2Ix/b", " ".join(notes))

    def test_stress_uses_provided_modulus(self):
        s, p, _ = materials.resolve(profile(), {"payload_kg": 30}, {"wx_mm3": 1790})
        r = mechanics.check({"width": 900, "depth": 520, "height": 720}, s, p)
        self.assertAlmostEqual(r["beam"]["stress_MPa"], r["beam"]["moment_Nmm"] / 1790)
        self.assertNotEqual(r["section"]["wx_mm3"], s["ix_mm4"] / 15)

    def test_invalid_or_conflicting_data(self):
        for props in [
            None,
            {"source": ""},
            {"alloy": "含\n换行"},
            {"kg_per_m": 1, "m_per_kg": 1},
            {"m_per_kg": 0},
            {"kg_per_m": -1},
            {"wy_mm3": 5000},
            {"area_mm2": 901},
            {"iy_mm4": 70000},
            {"foo": 1},
            {"ix_mm4": True},
            {"kg_per_m": float("nan")},
            {"E_MPa": float("inf")},
            {"density_kg_m3": "2700"},
        ]:
            with self.subTest(props=props), self.assertRaises(ValueError):
                materials.resolve(profile(), {}, props)
        for key in ["E_MPa", "allowable_MPa"]:
            with self.assertRaisesRegex(ValueError, "不一致"):
                materials.resolve(profile(), {key: 10}, {key: 20})
            self.assertEqual(materials.resolve(profile(), {key: 10}, {key: 10})[1][key], 10)


if __name__ == "__main__":
    unittest.main()
