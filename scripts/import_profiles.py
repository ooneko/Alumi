#!/usr/bin/env python3
"""离线读取 Sculta 截面及配套参数，也可从固定版本的 FreeCAD-library STL 重建。"""

import argparse
import ast
import hashlib
import json
import math
import re
import struct
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

ASSETS = Path(__file__).resolve().parents[1] / "assets"
METADATA = "profile_metadata.json"


def metadata(assets=ASSETS):
    return json.loads((assets / METADATA).read_text(encoding="utf8"))


def contour_pattern(name):
    # 外层右括号顶格书写，以便区分内孔的嵌套点列。
    return re.compile(rf"^{re.escape(name)}\s*=\s*(\[.*?^\])", re.MULTILINE | re.DOTALL)


def contour(source, name):
    """仅读取独立声明的多行点列常量，不执行模型中的表达式。"""
    match = contour_pattern(name).search(source.read_text(encoding="utf8"))
    if not match:
        raise ValueError(f"{source} 缺少轮廓常量 {name}")
    try:
        return ast.literal_eval(match[1])
    except (SyntaxError, ValueError) as error:
        raise ValueError(f"{source} 的 {name} 必须是点列常量") from error


def load_profile(key, assets=ASSETS):
    """方形型材的装配、图纸和力学计算使用同一组 Sculta 轮廓。"""
    item = metadata(assets)[key]
    code = key.removeprefix("E")
    path = assets / "profiles" / f"{code}.sculta"
    outer = contour(path, "outline" + code)
    holes = contour(path, "holes" + code)
    if len(holes) != item.pop("hole_count"):
        raise ValueError(f"{key} 的内孔数与截面资料不一致")
    # 直接编辑轮廓后，计算采用当前点列的截面特性，不沿用历史值。
    item.update(properties([outer, *holes]))
    return dict(item, id=key, outer=outer, holes=holes)


def read_source(source, local):
    path = source["path"]
    link = f"https://raw.githubusercontent.com/{source['repo']}/{source['commit']}/{quote(path)}"
    if local is None:
        with urlopen(link, timeout=30) as response:
            data = response.read(1_000_000)
    else:
        file = local / path
        data = (file if file.is_file() else local / file.name).read_bytes()
    if hashlib.sha256(data).hexdigest() != source["sha256"]:
        raise ValueError(f"{path} 校验失败，请核对源库版本")
    return data


def cap_paths(data):
    # 仅接受两端面等截面的直拉伸件。侧面三角形在每个端面留下的边组成轮廓。
    (count,) = struct.unpack_from("<I", data, 80)
    if len(data) != 84 + 50 * count:
        raise ValueError("需要二进制 STL")
    faces = [
        [tuple(round(v, 5) or 0.0 for v in tri[k : k + 3]) for k in (3, 6, 9)]
        for tri in struct.iter_unpack("<12fH", data[84:])
    ]
    axes = [set(values) for values in zip(*(point for face in faces for point in face))]
    (axis,) = [i for i, values in enumerate(axes) if len(values) == 2]
    u, v = (axis + 1) % 3, (axis + 2) % 3
    ends = [set(), set()]
    for face in faces:
        for edges, z in zip(ends, sorted(axes[axis])):
            line = sorted((point[u], point[v]) for point in face if point[axis] == z)
            if len(line) == 2:
                edges.add(tuple(line))
    if not ends[0] or ends[0] != ends[1]:
        raise ValueError("STL 两端轮廓不同，无法直接拉伸")
    graph = defaultdict(set)
    for a, b in ends[0]:
        graph[a].add(b)
        graph[b].add(a)
    if any(len(v) != 2 for v in graph.values()):
        raise ValueError("轮廓未闭合或有分支")
    paths = []
    while graph:
        start = point = min(graph)
        path = []
        while True:
            path.append(point)
            neighbors = graph.pop(point)
            if len(path) == 1:
                point = min(neighbors)
            else:
                (point,) = neighbors - {path[-2]}
            if point == start:
                break
        paths.append(path)
    return paths


def simplify(path, tolerance):
    """Ramer–Douglas–Peucker，输入为带重复端点的折线段。"""
    if len(path) <= 2:
        return path
    (x, y), (s, t) = path[0], path[-1]
    dx, dy = s - x, t - y
    denom = dx * dx + dy * dy

    def dist(pair):
        a, b = pair[0] - x, pair[1] - y
        k = min(1, max(0, (a * dx + b * dy) / denom)) if denom else 0
        return math.hypot(a - k * dx, b - k * dy)

    error, i = max((dist(p), i) for i, p in enumerate(path))
    if error <= tolerance:
        return [path[0], path[-1]]
    return simplify(path[: i + 1], tolerance)[:-1] + simplify(path[i:], tolerance)


def moments(ring):
    """有向面积、关于原点的面积一阶矩与二次矩。"""
    rows = []
    for (x, y), (a, b) in zip(ring, ring[1:] + ring[:1]):
        w = x * b - a * y
        rows.append(
            (
                w / 2,
                w * (x + a) / 6,
                w * (y + b) / 6,
                w * (y * y + y * b + b * b) / 12,
                w * (x * x + x * a + a * a) / 12,
                w * (2 * x * y + x * b + a * y + 2 * a * b) / 24,
            )
        )
    return tuple(map(math.fsum, zip(*rows)))


def properties(rings):
    values = [moments(ring) for ring in rings]
    if values[0][0] <= 0 or any(row[0] >= 0 for row in values[1:]):
        raise ValueError("截面外轮廓应逆时针，内孔应顺时针")
    area, qx, qy, ix, iy, ixy = map(math.fsum, zip(*values))
    if area <= 0:
        raise ValueError("扣除内孔后的截面积必须为正")
    x, y = qx / area, qy / area
    ix -= area * y * y
    iy -= area * x * x
    ixy -= area * x * y
    im = (ix + iy - math.hypot(ix - iy, 2 * ixy)) / 2
    return dict(
        area_mm2=round(area, 6),
        ix_mm4=round(im, 6),
        iy_mm4=round(iy, 6),
        centroid_ix_mm4=round(ix, 6),
        centroid_iy_mm4=round(iy, 6),
        centroid_mm=[round(x, 6), round(y, 6)],
        mass_kg_m=round(area * 0.0027, 8),
    )


def convert(item, data):
    rings = sorted(cap_paths(data), key=lambda r: -abs(moments(r)[0]))
    rings[1:] = sorted(rings[1:], key=lambda r: min(math.hypot(*p) for p in r))
    if len(rings) != item["hole_count"] + 1:
        raise ValueError("孔数与资料不符")
    for i, ring in enumerate(rings):
        if (moments(ring)[0] > 0) != (i == 0):
            ring.reverse()
    if any((min(a), max(a)) != (-item["size"] / 2, item["size"] / 2) for a in zip(*rings[0])):
        raise ValueError("截面外廓与资料不符")
    if any(abs(math.hypot(*p) * 2 - item["bore_mm"]) > 0.001 for p in rings[1]):
        raise ValueError("中心孔径与资料不符")
    raw = properties(rings)
    # 40 系列外轮廓稠密，降低圆角面片数。保留所有内孔原折线。
    tolerance = item["source"]["simplification_mm"]
    if tolerance:
        # 在直边两端保留锚点，以免简化改变槽口、受力面和边缘的精确坐标。
        ring = rings[0]
        anchors = sorted(
            {
                j % len(ring)
                for i, p in enumerate(ring)
                if math.dist(p, ring[i - 1]) > 0.8
                for j in (i - 1, i)
            }
        )
        loop = ring + ring
        segments = zip(anchors, anchors[1:] + [anchors[0] + len(ring)])
        rings[0] = [p for i, j in segments for p in simplify(loop[i : j + 1], tolerance)[:-1]]
    result = properties(rings)
    if any(abs(result[k] / raw[k] - 1) > 0.005 for k in ("area_mm2", "ix_mm4")):
        raise ValueError("简化引起截面特性变化超过 0.5%")
    item.update(result)
    item["source"].update(raw_area_mm2=raw["area_mm2"], raw_ix_mm4=raw["ix_mm4"])
    return rings


def format_ring(ring):
    def fmt(v):
        return f"{v:.5f}".rstrip("0").rstrip(".")

    pairs = [f"({fmt(x)},{fmt(y)})" for x, y in ring]
    lines = [", ".join(pairs[i : i + 5]) for i in range(0, len(pairs), 5)]
    return "[\n    " + ",\n    ".join(lines) + "\n]"


def rebuild(code, rings):
    """保留现有的 Sculta 函数、材质、说明和示例长度，只替换两组截面坐标。"""
    template = (ASSETS / "profiles" / f"{code}.sculta").read_text(encoding="utf8")
    holes = [format_ring(ring).replace("\n", "\n    ") for ring in rings[1:]]
    voids = "[\n    " + ",\n    ".join(holes) + "\n]"
    for prefix, value in (("outline", format_ring(rings[0])), ("holes", voids)):
        name = prefix + code
        template, count = contour_pattern(name).subn(f"{name} = {value}", template)
        if count != 1:
            raise ValueError(f"需要唯一的轮廓常量 {name}")
    return template


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--from-dir", type=Path, help="本地 FreeCAD-library 仓库或三个 STL 所在目录"
    )
    parser.add_argument("--out", type=Path, default=ASSETS, help="输出资源目录，默认 assets")
    parser.add_argument("--check", action="store_true", help="重建并比对，不修改现有文件")
    opts = parser.parse_args()
    catalog = metadata()
    outputs = {}
    for key, item in catalog.items():
        code = key.removeprefix("E")
        rings = convert(item, read_source(item["source"], opts.from_dir))
        outputs[opts.out / "profiles" / f"{code}.sculta"] = rebuild(code, rings)
        print(f"{key}  A = {item['area_mm2']:.3f} mm²  Imin = {item['ix_mm4']:.3f} mm⁴")
    outputs[opts.out / METADATA] = (
        json.dumps(catalog, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    )
    for dst, content in outputs.items():
        if opts.check:
            if not dst.is_file() or dst.read_text(encoding="utf8") != content:
                raise SystemExit(f"截面与重建结果不一致：{dst}")
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(content, encoding="utf8")


if __name__ == "__main__":
    main()
