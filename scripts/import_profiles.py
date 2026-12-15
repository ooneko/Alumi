#!/usr/bin/env python3
"""从固定版本的 FreeCAD-library 二进制 STL 重建本地截面，仅需 Python 标准库。"""

import argparse
import hashlib
import json
import math
import struct
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
COMMIT = "abe9eaf5243196137c68b25dda740b30dae6a423"
REPO = "FreeCAD/FreeCAD-library"
SOURCE = "Mechanical Parts/Profiles EN/"
CATALOG = [
    dict(
        id="E2020",
        size=20,
        name="OpenBuilds V-Slot 20×20",
        path="OpenBuilds/V-Slot-20x20-100mm.stl",
        sha256="80cc00867d40189a38379b65ac98964e86bcf3147fc5c5cbba6ebccb06989bfb",
        author="Charles Fox (@charles-fox)",
        slot_mm=6.25,
        bore_mm=4.2,
        lip_mm=1.8,
        slot_depth_mm=6.1,
        holes=1,
    ),
    dict(
        id="E3030",
        size=30,
        name="Misumi HFS 6 30×30",
        path="Misumi_profiles/misumi_profile_hfs_serie6_w8_30x30.stl",
        sha256="774456dd069c117d6669bb7048056b628211f5011909e0b6b935527f2bb4f0f8",
        author="Felipe Machado (@felipe-m)",
        slot_mm=8,
        bore_mm=6.8,
        lip_mm=2,
        slot_depth_mm=9,
        holes=5,
    ),
    dict(
        id="E4040",
        size=40,
        name="Generic 40×40L I-Type",
        path="Generic/Profile-40x40L-I-Type_Slot8.stl",
        sha256="0fd3585bbcb4bd3f2ccc8adaadc02358a58c4cd7048d0b82cdcd6b565d6b033e",
        author="mathis (@Int-Circuit)",
        slot_mm=8,
        bore_mm=6.8,
        lip_mm=4.5,
        slot_depth_mm=12.25,
        holes=5,
    ),
]


def read_source(item, local):
    path = SOURCE + item["path"]
    link = f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/{quote(path)}"
    if local is None:
        with urlopen(link, timeout=30) as response:
            data = response.read(1_000_000)
    else:
        file = local / path
        data = (file if file.is_file() else local / file.name).read_bytes()
    if hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise ValueError(f"{item['id']} 的 STL 校验失败，请核对源库版本")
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
    area, qx, qy, ix, iy, ixy = map(math.fsum, zip(*map(moments, rings)))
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
    if len(rings) != item["holes"] + 1:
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
    tolerance = 0.01 if item["id"] == "E4040" else 0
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
    path = SOURCE + item["path"]
    result.update(
        {k: item[k] for k in ("id", "name", "size", "slot_mm", "lip_mm", "slot_depth_mm", "bore_mm")}
    )
    result.update(
        outer=rings[0],
        holes=rings[1:],
        source={
            "repo": REPO,
            "path": path,
            "commit": COMMIT,
            "url": f"https://github.com/{REPO}/blob/{COMMIT}/{quote(path)}",
            "sha256": item["sha256"],
            "author": item["author"],
            "license": "CC-BY-3.0",
            "license_url": "https://creativecommons.org/licenses/by/3.0/",
            "raw_area_mm2": raw["area_mm2"],
            "raw_ix_mm4": raw["ix_mm4"],
            "simplification_mm": tolerance,
            "changes": "提取 STL 端面、统一环方向、坐标取 5 位小数并计算截面特性，E4040 简化外轮廓",
        },
    )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-dir", type=Path, help="本地 FreeCAD-library 仓库或三个 STL 所在目录")
    parser.add_argument("--out", type=Path, default=ROOT / "assets" / "profiles")
    parser.add_argument("--check", action="store_true", help="重建并比对，不修改现有文件")
    opts = parser.parse_args()
    records = [convert(i, read_source(i, opts.from_dir)) for i in CATALOG]
    for record in records:
        dst = opts.out / (record["id"] + ".json")
        content = json.dumps(record, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n"
        if opts.check:
            if dst.read_text(encoding="utf-8") != content:
                raise SystemExit(f"截面与重建结果不一致：{dst}")
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(content, encoding="utf-8")
        print(f"{record['id']}  A = {record['area_mm2']:.3f} mm²  Imin = {record['ix_mm4']:.3f} mm⁴")


if __name__ == "__main__":
    main()
