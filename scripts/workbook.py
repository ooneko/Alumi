"""只用标准库写入可筛选、可打印的 XLSX 加工和装配清单。"""

import math
import re
import unicodedata
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement as add, tostring
from zipfile import ZIP_DEFLATED, ZipFile

_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_PACKAGE = "http://schemas.openxmlformats.org/package/2006/relationships"
_CONTENT = "http://schemas.openxmlformats.org/package/2006/content-types"
_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml."
_TEAL = "FF00766E"
_INK = "FF112F40"
_WHITE = "FFFFFFFF"
_PALE = "FFF0F5F6"


def _xml(node):
    return tostring(node, encoding="utf-8", xml_declaration=True)


def _col(i):
    letters = ""
    while i:
        i, r = divmod(i - 1, 26)
        letters = chr(65 + r) + letters
    return letters


def _width(text):
    # 以拉丁数字字符为单位估算列宽，中文全角字符按两个单位计。
    return sum(2 if unicodedata.east_asian_width(c) in "WFA" else 1 for c in str(text))


def _fit(text, width, font=10):
    lines = sum(
        max(1, math.ceil(_width(line) * font / 10 / max(width - 3, 1)))
        for line in str(text).split("\n")
    )
    return min(408, 9 + lines * font * 1.65)


def _styles():
    root = Element("styleSheet", xmlns=_NS)
    fonts = add(root, "fonts", count="5")
    for size, color, bold in [
        (10, _INK, False),
        (16, _WHITE, True),
        (10, _TEAL, True),
        (10, _WHITE, True),
        (10, _INK, True),
    ]:
        f = add(fonts, "font")
        add(f, "name", val="Microsoft YaHei")
        if bold:
            add(f, "b")
        add(f, "color", rgb=color)
        add(f, "sz", val=str(size))
    fills = add(root, "fills", count="6")
    for pattern in ("none", "gray125"):
        add(add(fills, "fill"), "patternFill", patternType=pattern)
    for color in (_INK, _PALE, _TEAL, _WHITE):
        pf = add(add(fills, "fill"), "patternFill", patternType="solid")
        add(pf, "fgColor", rgb=color)
        add(pf, "bgColor", indexed="64")
    borders = add(root, "borders", count="2")
    for line in (False, True):
        b = add(borders, "border")
        for side in ("left", "right", "top", "bottom", "diagonal"):
            if line and side == "bottom":
                add(add(b, side, style="thin"), "color", rgb="FFDCE6EA")
            else:
                add(b, side)
    add(add(root, "cellStyleXfs", count="1"), "xf", numFmtId="0", fontId="0", fillId="0", borderId="0")
    # 样式 1-3 为标题、副标题与字段名，4-9 为奇偶行的标识、文本和数值。
    styles = [(0, 0, "left"), (1, 2, "left"), (2, 3, "left"), (3, 4, "center")]
    for fill in [5, 3]:
        styles.extend([(4, fill, "left"), (0, fill, "left"), (0, fill, "right")])
    xfs = add(root, "cellXfs", count=str(len(styles)))
    for i, (font, fill, align) in enumerate(styles):
        xf = add(
            xfs,
            "xf",
            xfId="0",
            fontId=str(font),
            fillId=str(fill),
            borderId=str(int(i >= 4)),
            numFmtId="0",
            applyFill="1",
            applyFont="1",
            applyBorder="1",
            applyAlignment="1",
        )
        add(
            xf,
            "alignment",
            horizontal=align,
            vertical="center",
            wrapText="1",
            indent="0" if align == "center" else "1",
        )
    add(add(root, "cellStyles", count="1"), "cellStyle", name="Normal", xfId="0", builtinId="0")
    return _xml(root)


def _numeric(value):
    if type(value) in (float, int):
        if not math.isfinite(value):
            raise ValueError("表格数值须为有限数")
        return True
    # 保留 001 等编号及 Excel 不能精确表示的长数字。
    return (
        isinstance(value, str)
        and len(value) <= 15
        and bool(re.fullmatch(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?", value))
    )


def _cell(row, label, value, style, numeric=False):
    cell = add(row, "c", r=label, s=str(style))
    if numeric:
        cell.set("t", "n")
        add(cell, "v").text = str(value)
    elif value is not None and value != "":
        # 所有文本显式写为 inlineStr，不能被项目名或备注中的公式样式内容触发计算。
        text = str(value)
        if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]", text) or len(text) > 32767:
            raise ValueError(f"单元格 {label} 文本无效或过长")
        cell.set("t", "inlineStr")
        add(add(cell, "is"), "t", {"xml:space": "preserve"}).text = text


def _worksheet(title, subtitle, header, rows):
    n = len(header)
    if not 1 <= n <= 16384 or len(rows) > 1048573 or any(len(row) != n for row in rows):
        raise ValueError("清单行列数超出限制或列数与表头不一致")
    lastcol = _col(n)
    area = f"A1:{lastcol}{3 + max(len(rows), 1)}"
    root = Element("worksheet", xmlns=_NS)
    props = add(root, "sheetPr")
    add(props, "tabColor", rgb=_TEAL)
    add(props, "pageSetUpPr", fitToPage="1")
    add(root, "dimension", ref=area)
    view = add(
        add(root, "sheetViews"), "sheetView", workbookViewId="0", showGridLines="0", zoomScale="90"
    )
    active = "bottomRight" if n > 1 else "bottomLeft"
    start = "B4" if n > 1 else "A4"
    add(
        view,
        "pane",
        xSplit="1" if n > 1 else "0",
        ySplit="3",
        topLeftCell=start,
        activePane=active,
        state="frozen",
    )
    add(view, "selection", pane=active, activeCell=start, sqref=start)
    add(root, "sheetFormatPr", defaultRowHeight="20")
    cols = add(root, "cols")
    widths = []
    for i, key in enumerate(header):
        widest = max((_width(row[i]) for row in rows), default=0)
        # 宽度有上限，长备注、成组编号通过增加行高显示。
        minwidth = 29 if key in ("说明", "备注", "加工要求") else 11
        widths.append(max(minwidth, min(24, _width(key) + 6), min(54, widest + 5)))
    pad = max(0, math.ceil((104 - sum(widths)) / n))
    widths = [w + pad for w in widths]
    for i, w in enumerate(widths, 1):
        add(cols, "col", min=str(i), max=str(i), width=str(w), customWidth="1")
    data = add(root, "sheetData")
    merges = []

    def newrow(r, h):
        return add(data, "row", r=str(r), ht=str(h), customHeight="1")

    def banner(r, text, style, font):
        row = newrow(r, max(39 if font == 16 else 29, _fit(text, sum(widths), font)))
        _cell(row, f"A{r}", text, style)
        if n > 1:
            merges.append(f"A{r}:{lastcol}{r}")

    banner(1, title, 1, 16)
    banner(2, subtitle, 2, 10)
    row = newrow(3, max(34, max(_fit(s, w - 4) for s, w in zip(header, widths))))
    for i, key in enumerate(header, 1):
        _cell(row, _col(i) + "3", key, 3)
    for r, values in enumerate(rows, 4):
        row = newrow(r, max(_fit(s, w) for s, w in zip(values, widths)))
        for i, v in enumerate(values, 1):
            numeric = _numeric(v)
            style = 4 + 3 * (r % 2) + (0 if i == 1 else 2 if numeric else 1)
            _cell(row, _col(i) + str(r), v, style, numeric)
    if rows:
        add(root, "autoFilter", ref=f"A3:{lastcol}{3 + len(rows)}")
    else:
        banner(4, "本方案无此项，无需备料或加工。", 4, 10)
    if merges:
        group = add(root, "mergeCells", count=str(len(merges)))
        for ref in merges:
            add(group, "mergeCell", ref=ref)
    add(root, "printOptions", horizontalCentered="1")
    add(
        root,
        "pageMargins",
        left="0.28",
        right="0.28",
        top="0.38",
        bottom="0.5",
        header="0.18",
        footer="0.22",
    )
    add(
        root,
        "pageSetup",
        paperSize="8" if sum(widths) > 174 else "9",
        orientation="landscape",
        fitToWidth="1",
        fitToHeight="0",
    )
    add(add(root, "headerFooter"), "oddFooter").text = "&L&A&R第 &P 页 / 共 &N 页"
    return _xml(root), area


def _rels(links):
    root = Element("Relationships", xmlns=_PACKAGE)
    for i, (kind, target) in enumerate(links, 1):
        add(root, "Relationship", Id=f"rId{i}", Type=_REL + "/" + kind, Target=target)
    return _xml(root)


def write(path, title, subtitle, tabs):
    """写入多个 (表名，列名列表，数据行列表) 工作表。"""
    tabs = list(tabs)
    if not tabs:
        raise ValueError("Excel 清单至少需要一张表")
    content = Element("Types", xmlns=_CONTENT)
    add(
        content,
        "Default",
        Extension="rels",
        ContentType="application/vnd.openxmlformats-package.relationships+xml",
    )
    add(content, "Default", Extension="xml", ContentType="application/xml")
    root = Element("workbook", {"xmlns": _NS, "xmlns:r": _REL})
    add(add(root, "bookViews"), "workbookView", activeTab="0")
    sheets = add(root, "sheets")
    names = add(root, "definedNames")
    links = []
    used = set()
    parts = {"xl/styles.xml": ("styles", _styles())}
    for idx, (name, header, rows) in enumerate(tabs, 1):
        if (
            not name.strip()
            or len(name.encode("utf-16-le")) > 62
            or re.search(r"[\\/?*\[\]:]", name)
            or name.startswith("'")
            or name.endswith("'")
            or name.casefold() in used
        ):
            raise ValueError(f"工作表名称无效或重复，{name}")
        used.add(name.casefold())
        add(sheets, "sheet", {"name": name, "sheetId": str(idx), "r:id": f"rId{idx}"})
        heading = title if name == title else f"{title}    /    {name}"
        xml, area = _worksheet(heading, subtitle, list(header), list(rows))
        file = f"worksheets/sheet{idx}.xml"
        links.append(("worksheet", file))
        parts["xl/" + file] = ("worksheet", xml)
        quoted = "'" + name.replace("'", "''") + "'!"
        for tag, region in [
            ("Print_Titles", "$1:$3"),
            ("Print_Area", re.sub(r"([A-Z]+)(\d+)", r"$\1$\2", area)),
        ]:
            add(names, "definedName", name="_xlnm." + tag, localSheetId=str(idx - 1)).text = (
                quoted + region
            )
    parts["xl/workbook.xml"] = ("sheet.main", _xml(root))
    links.append(("styles", "styles.xml"))
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(path, "w", ZIP_DEFLATED) as z:
        for part, (kind, xml) in parts.items():
            add(content, "Override", PartName="/" + part, ContentType=_MIME + kind + "+xml")
            z.writestr(part, xml)
        z.writestr("[Content_Types].xml", _xml(content))
        z.writestr("_rels/.rels", _rels([("officeDocument", "xl/workbook.xml")]))
        z.writestr("xl/_rels/workbook.xml.rels", _rels(links))
