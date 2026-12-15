"""锯切排料、DXF 图层与几何回读测试，仅依赖 Python 标准库。"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from shop import dxf, plan

SECTION = {
    "id": "E3030",
    "outer": [[-15, -15], [15, -15], [15, 15], [-15, 15], [-15, -15]],
    "holes": [[[-2, -2], [2, -2], [2, 2], [-2, 2]]],
}
PANEL = {"id": "B01", "width": 896, "height": 516, "holes": [[10.5, 15], [870, 500]], "diameter": 7}


def members(*sizes):
    return [{"id": f"P{i:02}", "length": length, "axis": "x"} for i, length in enumerate(sizes, 1)]


def entities(path):
    values = iter(path.read_text(encoding="ascii").splitlines())
    tags = [(int(code), next(values)) for code in values]
    assert tags[tags.index((9, "$INSUNITS")) + 1] == (70, "4")
    assert tags[-1] == (0, "EOF")
    result = []
    for code, value in tags[tags.index((2, "ENTITIES")) + 1 :]:
        if (code, value) == (0, "ENDSEC"):
            return result
        if code == 0:
            result.append({})
        result[-1].setdefault(code, []).append(value)
    raise AssertionError("未找到 ENTITIES 结束标记")


class CutPlanTests(unittest.TestCase):
    def test_stable_decreasing_first_fit(self):
        cuts = members(300, 450, 650, 520, 300)
        bars = plan(cuts, {"length": 1010, "trim": 5, "kerf": 5})
        self.assertEqual(
            bars,
            [
                {"pieces": ["P03", "P01"], "left": 40},
                {"pieces": ["P04", "P02"], "left": 20},
                {"pieces": ["P05"], "left": 695},
            ],
        )
        self.assertEqual(cuts, members(300, 450, 650, 520, 300))

    def test_exact_and_defaults(self):
        self.assertEqual(plan(members(5987), {}), [{"pieces": ["P01"], "left": 0}])
        self.assertEqual(
            plan(members(0.1, 0.2), {"length": 0.7, "trim": 0.1, "kerf": 0.1}),
            [{"pieces": ["P02", "P01"], "left": 0}],
        )
        self.assertEqual(plan([], {}), [])
        with self.assertRaisesRegex(ValueError, "P01"):
            plan(members(5987.001), {})

    def test_invalid_inputs(self):
        for stock in [
            {"length": 0},
            {"length": 13},
            {"kerf": -1},
            {"trim": -1},
            {"length": True},
            {"kerf": float("nan")},
            {"trimm": 1},
            [],
        ]:
            with self.subTest(stock=stock), self.assertRaises(ValueError):
                plan(members(10), stock)
        for pieces in [members(1) * 2, members(-1), members(0), members(float("inf")), [{}]]:
            with self.subTest(pieces=pieces), self.assertRaises(ValueError):
                plan(pieces, {})


class DxfTests(unittest.TestCase):
    def test_drawing(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "shop"
            dxf(folder, SECTION, [PANEL, {**PANEL, "id": "B02", "holes": []}])
            a, b = entities(folder / "E3030.dxf")
            for ring in (a, b):
                self.assertEqual(ring[0], ["LWPOLYLINE"])
                self.assertEqual(ring[70], ["1"])
                self.assertEqual(ring[90], ["4"])
            self.assertEqual(a[8], ["OUTLINE"])
            self.assertEqual(b[8], ["HOLES"])
            self.assertEqual(a[10], ["-15", "15", "15", "-15"])
            outline, c1, c2 = entities(folder / "B01.dxf")
            self.assertEqual(outline[8], ["OUTLINE"])
            self.assertEqual(outline[10], ["0", "896", "896", "0"])
            self.assertEqual(outline[20], ["0", "0", "516", "516"])
            for circle, (x, y) in zip([c1, c2], PANEL["holes"]):
                self.assertEqual(circle[0], ["CIRCLE"])
                self.assertEqual(circle[8], ["HOLES"])
                self.assertEqual(float(circle[40][0]), 3.5)
                self.assertEqual((float(circle[10][0]), float(circle[20][0])), (x, y))
            self.assertEqual(len(entities(folder / "B02.dxf")), 1)

    def test_invalid_drawings_not_written(self):
        with tempfile.TemporaryDirectory() as tmp:
            for bad in [
                {"holes": [[5, 2]]},
                {"holes": [[12, 10], [14, 10]]},
                {"id": "../B"},
                {"id": "e3030"},
                {"diameter": 0},
            ]:
                with self.subTest(panel=bad), self.assertRaises(ValueError):
                    dxf(Path(tmp), SECTION, [{**PANEL, **bad}])
            self.assertEqual(list(Path(tmp).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
