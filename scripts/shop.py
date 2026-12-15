"""型材降序首次适应排料，板件与型材截面 1:1 毫米 DXF。"""

import math
import re
from fractions import Fraction
from pathlib import Path

DEFAULT_STOCK = {"length": 6000, "kerf": 3, "trim": 5}


def _finite(value, name):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"{name} 必须为有限数值")
    return value


def _positive(value, name):
    if _finite(value, name) <= 0:
        raise ValueError(f"{name} 必须大于零")
    return value


def _part_id(part, used):
    name = part.get("id") if isinstance(part, dict) else None
    if not isinstance(name, str) or not re.fullmatch("[A-Za-z0-9_-]+", name):
        raise ValueError("零件编号只允许英文字母、数字、下划线和连字符")
    if name.lower() in used:
        raise ValueError(f"零件编号重复 {name}")
    used.add(name.lower())
    return name


def plan(members, stock):
    """每根原料扣除两个修边量，每件含一道锯缝。降序首次适应不保证全局最优。"""
    if not isinstance(stock, dict) or set(stock) - set(DEFAULT_STOCK):
        raise ValueError("stock 应为对象，仅支持 length、kerf、trim")
    if not isinstance(members, list):
        raise ValueError("型材清单应为列表")
    # 按输入的十进制值精确累加，刚好用尽的余料不会被浮点误差拆到新料。
    length, kerf, trim = (
        Fraction(str(_finite(stock.get(k, v), f"stock.{k}"))) for k, v in DEFAULT_STOCK.items()
    )
    if length <= 0 or kerf < 0 or trim < 0 or length <= kerf + 2 * trim:
        raise ValueError("原料长度须大于两端修边量与一道锯缝之和，修边和锯缝均不得为负")
    capacity = length - 2 * trim
    cuts, used = [], set()
    for member in members:
        name = _part_id(member, used)
        size = Fraction(str(_positive(member.get("length"), f"{name} 成品长")))
        if size + kerf > capacity:
            raise ValueError(
                f"{name} 长 {float(size):g} mm，超过扣除两端修边及锯缝后的"
                f"单件上限 {float(capacity - kerf):g} mm"
            )
        cuts.append((name, size + kerf))

    bars = []
    for name, cost in sorted(cuts, key=lambda pair: -pair[1]):
        for bar in bars:
            if bar["left"] >= cost:
                break
        else:
            bar = {"pieces": [], "left": capacity}
            bars.append(bar)
        bar["pieces"].append(name)
        bar["left"] -= cost
    for bar in bars:
        bar["left"] = float(bar["left"])
    return bars


def _point(point):
    if not isinstance(point, (list, tuple)) or len(point) != 2:
        raise ValueError("DXF 坐标须为二维点 [x, y]")
    return tuple(_finite(value, "DXF 坐标") for value in point)


def _ring(points):
    if not isinstance(points, (list, tuple)):
        raise ValueError("DXF 轮廓须为点序列")
    xy = [_point(p) for p in points]
    if xy and xy[-1] == xy[0]:
        xy.pop()
    if len(set(xy)) < 3 or not sum(x * v - y * u for (x, y), (u, v) in zip(xy, xy[1:] + xy[:1])):
        raise ValueError("DXF 轮廓须有至少三个不共线顶点")
    return xy


def _drawing(outer, holes=(), circles=()):
    """ASCII DXF R2000。外轮廓和内环使用闭合多段线，圆孔使用精确圆。"""
    buf = []

    def tags(*pairs):
        for code, value in pairs:
            buf.extend((str(code), f"{value:.14g}" if isinstance(value, float) else str(value)))

    outer = _ring(outer)
    xs, ys = zip(*outer)
    tags(
        (0, "SECTION"),
        (2, "HEADER"),
        (9, "$ACADVER"),
        (1, "AC1015"),
        (9, "$INSUNITS"),
        (70, 4),
        (9, "$MEASUREMENT"),
        (70, 1),
        (9, "$EXTMIN"),
        (10, min(xs)),
        (20, min(ys)),
        (30, 0),
        (9, "$EXTMAX"),
        (10, max(xs)),
        (20, max(ys)),
        (30, 0),
        (0, "ENDSEC"),
    )
    tags(
        (0, "SECTION"),
        (2, "TABLES"),
        (0, "TABLE"),
        (2, "LTYPE"),
        (5, "1"),
        (100, "AcDbSymbolTable"),
        (70, 1),
        (0, "LTYPE"),
        (5, "2"),
        (330, "1"),
        (100, "AcDbSymbolTableRecord"),
        (100, "AcDbLinetypeTableRecord"),
        (2, "CONTINUOUS"),
        (70, 0),
        (3, "Solid line"),
        (72, 65),
        (73, 0),
        (40, 0),
        (0, "ENDTAB"),
        (0, "TABLE"),
        (2, "LAYER"),
        (5, "3"),
        (100, "AcDbSymbolTable"),
        (70, 3),
    )
    for handle, layer, color in (("4", "0", 7), ("5", "OUTLINE", 7), ("6", "HOLES", 1)):
        tags(
            (0, "LAYER"),
            (5, handle),
            (330, "3"),
            (100, "AcDbSymbolTableRecord"),
            (100, "AcDbLayerTableRecord"),
            (2, layer),
            (70, 0),
            (62, color),
            (6, "CONTINUOUS"),
        )
    tags((0, "ENDTAB"), (0, "ENDSEC"), (0, "SECTION"), (2, "ENTITIES"))
    handle = 16
    for i, ring in enumerate([outer] + [_ring(h) for h in holes]):
        tags(
            (0, "LWPOLYLINE"),
            (5, f"{handle:X}"),
            (100, "AcDbEntity"),
            (8, "HOLES" if i else "OUTLINE"),
            (100, "AcDbPolyline"),
            (90, len(ring)),
            (70, 1),
        )
        for x, y in ring:
            tags((10, x), (20, y))
        handle += 1
    for x, y, radius in circles:
        tags(
            (0, "CIRCLE"),
            (5, f"{handle:X}"),
            (100, "AcDbEntity"),
            (8, "HOLES"),
            (100, "AcDbCircle"),
            (10, x),
            (20, y),
            (30, 0),
            (40, radius),
        )
        handle += 1
    tags((0, "ENDSEC"), (0, "EOF"))
    return "\r\n".join(buf) + "\r\n"


def dxf(folder, section, panels):
    """保留原截面坐标。板件外廓原点在左下角，孔坐标沿右、上为正。"""
    used = set()
    key = _part_id(section, used)
    drawings = {key: _drawing(section["outer"], section["holes"])}
    for panel in panels:
        key = _part_id(panel, used)
        w = _positive(panel["width"], f"{key} 板宽")
        h = _positive(panel["height"], f"{key} 板高")
        circles = []
        for xy in panel["holes"]:
            x, y = _point(xy)
            r = _positive(panel.get("diameter"), f"{key} 孔径") / 2
            if min(x, y, w - x, h - y) <= r:
                raise ValueError(f"{key} 孔心 ({x}, {y}) 距板边不足或超出板面")
            if any(math.hypot(x - u, y - v) <= r + radius for u, v, radius in circles):
                raise ValueError(f"{key} 孔心 ({x}, {y}) 与其他孔重叠或相切")
            circles.append((x, y, r))
        drawings[key] = _drawing([(0, 0), (w, 0), (w, h), (0, h)], circles=circles)
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for name, data in drawings.items():
        (folder / f"{name}.dxf").write_bytes(data.encode("ascii"))
