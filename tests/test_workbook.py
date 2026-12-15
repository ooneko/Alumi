"""不依赖 Excel 的交付清单结构和数据回归测试。"""

import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import workbook  # noqa: E402


class WorkbookTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.file = Path(temp.name) / "加工清单.xlsx"

    def test_contents(self):
        tabs = [
            (
                "下料表",
                ["杆号", "成品长", "数量", "说明"],
                [["001", "820.5", 4, "=1+1"], ["P02", 860, 2, " +<>"]],
            ),
            ("板'件", ["编号", "规格"], []),
        ]
        workbook.write(self.file, "铝型材清单", "样机 & 试装", tabs)
        with ZipFile(self.file) as z:
            self.assertIsNone(z.testzip())
            parsed = {f: ET.fromstring(z.read(f)) for f in z.namelist()}
        sheet = parsed["xl/worksheets/sheet1.xml"]
        self.assertEqual(sheet.find(".//{*}pane").get("topLeftCell"), "B4")
        self.assertEqual(sheet.find("{*}autoFilter").get("ref"), "A3:D5")
        self.assertEqual(sheet.find("{*}pageSetup").get("fitToWidth"), "1")
        self.assertFalse(sheet.findall(".//{*}f"))
        cells = {c.get("r"): "".join(c.itertext()) for c in sheet.findall(".//{*}c")}
        self.assertEqual([cells[k + "4"] for k in "ABCD"], ["001", "820.5", "4", "=1+1"])
        self.assertEqual(cells["A2"], "样机 & 试装")
        self.assertEqual(sheet.find(".//{*}c[@r='B4']").get("t"), "n")
        self.assertEqual(sheet.find(".//{*}c[@r='D4']").get("t"), "inlineStr")
        self.assertIn("无此项", "".join(parsed["xl/worksheets/sheet2.xml"].itertext()))
        names = [e.text for e in parsed["xl/workbook.xml"].findall(".//{*}definedName")]
        self.assertIn("'下料表'!$1:$3", names)
        self.assertIn("'板''件'!$A$1:$B$4", names)

    def test_reject_invalid_tables(self):
        invalid = [
            [],
            [("空", [], [])],
            [("空", ["列"], [[1, 2]])],
            [("A", ["列"], []), ("a", ["列"], [])],
            [("名称非法?", ["列"], [])],
            [("A", ["列"], [[float("nan")]])],
        ]
        for tabs in invalid:
            with self.subTest(tabs=tabs), self.assertRaises(ValueError):
                workbook.write(self.file, "清单", "试产", tabs)
        self.assertFalse(self.file.exists())


if __name__ == "__main__":
    unittest.main()
