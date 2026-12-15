"""装配数据与投料、机加工、预装明细的一致性。"""

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import lists
import model
import shop


def example(name):
    return json.loads((ROOT / "examples" / f"{name}.json").read_text(encoding="utf-8"))


class ListsTests(unittest.TestCase):
    def generate(self, config):
        m = model.Design(config)
        stock = {**shop.DEFAULT_STOCK, **config.get("stock", {})}
        bars = shop.plan(m.members, stock)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "out"
            steps = lists.write(folder, m, bars, stock)
            text = (folder / "assembly.md").read_text(encoding="utf-8")
            tables = {}
            for path in folder.glob("*.csv"):
                self.assertTrue(path.read_bytes().startswith(b"\xef\xbb\xbf"))
                with path.open(encoding="utf-8-sig", newline="") as fp:
                    tables[path.stem] = list(csv.DictReader(fp))
        self.assertTrue(6 <= len(steps) <= 8)
        for title, body in steps:
            self.assertLessEqual(len(title), 10)
            self.assertLessEqual(len(body), 64)
            self.assertIn(body, text)
        bom = tables["bom"]
        self.assertEqual(sum(int(row["数量"]) for row in bom), len(m.parts))
        self.assertCountEqual(
            (uid for row in bom for uid in row["零件编号"].split()), (p["id"] for p in m.parts)
        )
        self.assertCountEqual((r["杆号"] for r in tables["cuts"]), (p["id"] for p in m.members))
        self.assertEqual(
            [float(r["整根可用余料mm"]) for r in tables["cuts"] if r["整根可用余料mm"]],
            [bar["left"] for bar in bars],
        )
        count = 2 * len(m.brackets) + sum(len(p["holes"]) for p in m.panels)
        self.assertEqual(sum(bool(r["滑块编号"]) for r in tables["fasteners"]), count)
        self.assertEqual(len(tables["machining"]), count + (8 * m.levels if m.drill else 0))
        self.assertEqual(len(tables["fasteners"]), len(m.fasteners))
        return text, tables

    def test_examples(self):
        for name in ("bench", "shelf", "rack"):
            with self.subTest(example=name):
                self.generate(example(name))

    def test_no_panels(self):
        cfg = example("bench")
        cfg["panels"] = []
        text, tables = self.generate(cfg)
        self.assertIn("未设板件", text)
        self.assertNotIn("## 板件定位", text)
        self.assertEqual(tables["cuts"][0]["锯缝起点距原料起端mm"], "845")
        self.assertEqual(tables["cuts"][1]["锯缝起点距原料起端mm"], "1688")
        tap = [r for r in tables["machining"] if r["工序"] == "梁端攻丝"]
        self.assertEqual(tap[0]["螺纹及螺距"], "M8 × 1.25")
        self.assertEqual(tap[0]["有效牙深mm"], "18")
        self.assertEqual(sum(not r["滑块编号"] for r in tables["fasteners"]), len(tap))

    def test_six_panel_faces(self):
        cfg = example("shelf")
        cfg["panels"] = [
            {"face": face, "material": "plywood", "thickness": 4}
            for face in ("top", "bottom", "left", "right", "front", "back")
        ]
        _, tables = self.generate(cfg)
        for i, (normal, rails) in enumerate(
            [
                ("正Z", {"X05", "X06"}),
                ("负Z", {"X01", "X02"}),
                ("负X", {"Y01", "Y05"}),
                ("正X", {"Y02", "Y06"}),
                ("负Y", {"X01", "X05"}),
                ("正Y", {"X02", "X06"}),
            ],
            1,
        ):
            rows = [r for r in tables["fasteners"] if r["安装位置"] == f"B{i:02}"]
            self.assertEqual({r["槽面"] for r in rows}, {normal})
            self.assertEqual({r["滑块所在杆"] for r in rows}, rails)
            self.assertEqual(rows[0]["滑块中心距起端mm"], "20")


if __name__ == "__main__":
    unittest.main()
