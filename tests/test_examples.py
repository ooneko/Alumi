"""Regression tests for the two independent designs. No browser or CLI required."""

import importlib.util
import json
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def example(name):
    file = ROOT / "examples" / name / "geometry.py"
    spec = importlib.util.spec_from_file_location(name + "_geometry", file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ExampleTests(unittest.TestCase):
    def test_storage_rack(self):
        g = example("storage_rack")
        core = g.frame()
        self.assertEqual(sum(r.startswith("Seat_") for r in core), 54)
        self.assertEqual(sum(r.startswith("Deck_") for r in core), 9)
        self.assertEqual(sum(r.startswith(("Beam_", "Side_", "Post_")) for r in core), 44)
        self.assertFalse(any("Screw" in r or "cut(" in r for r in core))
        self.assertEqual(sum(r.startswith("Carton_") for r in g.cartons()), 18)
        self.assertEqual(g.PITCH - 20, 242)
        self.assertEqual(4 * 2395 + 20 * (670 + 240), 27780)
        # The hook fits through the 6.2 mm opening while tilted, then catches the top lip.
        head = [(y, z) for y, z in g.SEAT if y < 0]
        a = math.radians(g.ANGLE)
        self.assertLess(max(abs(y * math.sin(a) + z * math.cos(a)) for y, z in head), 3.1)
        self.assertGreater(max(z for y, z in head), 3.1)
        self.assertEqual(max(z for y, z in g.SEAT if y > 2), -2)

    def test_storage_sweep_data(self):
        d = json.loads((ROOT / "examples/storage_rack/comparison.json").read_text(encoding="utf8"))
        self.assertEqual(d["z_mm"][-1], 2390)
        for key, peak in [("plain", 4.482826), ("back", 1.839967)]:
            for i in range(41):
                nodes = d[key][f"{i / 2:g}"]
                self.assertEqual(len(nodes), 11)
                self.assertTrue(all(len(row) == 4 for row in nodes))
            self.assertAlmostEqual(d[key]["20"][-1][0], peak, places=6)
        self.assertAlmostEqual(1 - d["back"]["20"][-1][0] / d["plain"]["20"][-1][0], 0.589552, places=5)

    def test_desk_variants(self):
        g = example("desk")
        for key, count, depth in [("angle", 105, 16), ("tap", 41, 18.5)]:
            m = g.Desk(key)
            self.assertEqual(len(m.ids), count)
            self.assertEqual(sum(s.startswith("T") for s in m.ids), 8)
            self.assertEqual(sum(s.startswith(("X", "Y", "P")) for s in m.ids), 8)
            self.assertEqual(sum(s.startswith(("J", "D")) for s in m.ids), 16 if key == "angle" else 0)
            self.assertEqual(sum(s.startswith("F") for s in m.ids), 0 if key == "angle" else 4)
            self.assertIn(f"cyl(2.25,{depth + 1},z0=-1", m.script)
            self.assertIn("box(1200,600,24,z0=0)", m.script)
            if key == "tap":
                self.assertIn("cyl(7.5,17,axis=x", m.script)
                self.assertIn("at=[(0,33,0),(0,447,0)]", m.script)
                self.assertIn("move(20,55,706)", m.script)
                self.assertIn("move(15,20,706)", m.script)
                self.assertIn("cyl(4.5,44", m.script)
                self.assertIn("H01 =", m.script)
                self.assertIn("H02 =", m.script)
