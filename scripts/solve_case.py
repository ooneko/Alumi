"""单独运行 python3 solve_case.py 即可用本目录的 input.json 重算 JSON 与 VTK。"""

import json
from pathlib import Path

import fem


def vtk(result):
    nodes = result["nodes"]
    elements = result["elements"]
    out = [
        "# vtk DataFile Version 3.0",
        "ALU FRAME / vertical beams and columns / mm MPa",
        "ASCII",
        "DATASET UNSTRUCTURED_GRID",
    ]
    out.append(f"POINTS {len(nodes)} double")
    out.extend(" ".join(map(str, node["xyz"])) for node in nodes)
    out.append(f"CELLS {len(elements)} {3 * len(elements)}")
    out.extend(f"2 {e['i']} {e['j']}" for e in elements)
    out.append(f"CELL_TYPES {len(elements)}")
    out.extend("3" for e in elements)
    out.extend([f"POINT_DATA {len(nodes)}", "VECTORS displacement_mm double"])
    out.extend(f"0 0 {node['uz_mm']:.12g}" for node in nodes)
    out.extend(["SCALARS down_mm double 1", "LOOKUP_TABLE default"])
    out.extend(f"{-node['uz_mm']:.12g}" for node in nodes)
    out.extend(
        [f"CELL_DATA {len(elements)}", "SCALARS nominal_stress_MPa double 1", "LOOKUP_TABLE default"]
    )
    out.extend(f"{e['stress_MPa']:.12g}" for e in elements)
    return "\n".join(out) + "\n"


def write(folder, result, prefix):
    (folder / (prefix + ".json")).write_text(
        json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2) + "\n", encoding="utf8"
    )
    (folder / (prefix + ".vtk")).write_text(vtk(result), encoding="ascii")


def horizontal(case, vertical):
    import lateral
    import sway

    cfg = case["lateral"]
    axes = lateral.solve(case)
    cases = {}
    for axis, label, sign in (
        ("x", "right", 1),
        ("x", "left", -1),
        ("y", "back", 1),
        ("y", "front", -1),
    ):
        row = axes[axis]
        # 反向使用同一线性方程 K u = -F 的精确反号解。竖向反力按独立的重力模型叠加。
        reactions = {}
        for post, vector in row["reactions"].items():
            reactions[post] = {k: sign * v for k, v in vector.items()}
            reactions[post]["combined_fz_N"] = vertical["reactions_N"][post] + sign * vector["fz_N"]
        cases[label] = dict(
            axis=axis,
            sign=sign,
            force_N=sign * row["force_N"],
            displacement_mm=sign * row["mean_displacement_mm"],
            max_drift_ratio=row["max_drift_ratio"],
            reactions=reactions,
            min_support_N=min(d["combined_fz_N"] for d in reactions.values()),
        )
    dynamic = {}
    for axis, row in axes.items():
        dynamic[axis] = sway.solve(
            force_N=row["force_N"],
            k_N_mm=row["stiffness_N_mm"],
            moving_mass_kg=cfg["moving_mass_kg"],
            frequency_hz=cfg["frequency_hz"],
            cycles=cfg["cycles"],
            damping_ratio=cfg["damping_ratio"],
        )
    return {"axes": axes, "cases": cases, "dynamic": dynamic}


def lateral_vtk(axes, cases):
    pts = axes["x"]["posts"]
    height = len(pts["P01"])
    post_ids = ["P01", "P02", "P03", "P04"]
    nodes = [v for key in post_ids for v in pts[key]]
    connections = [(a * height + i, a * height + i + 1) for a in range(4) for i in range(height - 1)]
    connections.extend(
        (a * height + i, b * height + i)
        for i in range(1, height)
        for a, b in [(0, 1), (2, 3), (0, 2), (1, 3)]
    )
    out = [
        "# vtk DataFile Version 3.0",
        "ALU FRAME / joint displacement increments / mm",
        "ASCII",
        "DATASET UNSTRUCTURED_GRID",
        f"POINTS {len(nodes)} double",
    ]
    out.extend(" ".join(map(str, v["xyz"])) for v in nodes)
    out.append(f"CELLS {len(connections)} {3 * len(connections)}")
    out.extend(f"2 {a} {b}" for a, b in connections)
    out.append(f"CELL_TYPES {len(connections)}")
    out.extend("3" for _ in connections)
    out.append(f"POINT_DATA {len(nodes)}")
    for name, c in cases.items():
        out.append(f"VECTORS {name}_mm double")
        out.extend(
            " ".join(f"{c['sign'] * v['u' + d + '_mm']:.12g}" for d in "xyz")
            for key in post_ids
            for v in axes[c["axis"]]["posts"][key]
        )
    return "\n".join(out) + "\n"


def write_horizontal(folder, res, prefix):
    import csv

    (folder / (prefix + "-sway.json")).write_text(
        json.dumps(res, ensure_ascii=False, allow_nan=False, indent=1) + "\n", encoding="utf8"
    )
    (folder / (prefix + "-lateral.vtk")).write_text(
        lateral_vtk(res["axes"], res["cases"]), encoding="ascii"
    )
    for key, v in res["dynamic"].items():
        with (folder / (prefix + "-" + key + ".csv")).open(
            "w", encoding="utf-8-sig", newline=""
        ) as stream:
            writer = csv.writer(stream)
            writer.writerow(["时间 s", "位移 mm", "速度 mm/s", "加速度 m/s²", "推力 N"])
            writer.writerows(v["samples"])


if __name__ == "__main__":
    base = Path(__file__).resolve().parent
    data = json.loads((base / "input.json").read_text(encoding="utf8"))
    computed = fem.solve(data, divisions=data["divisions"])
    write(base, computed, "recomputed")
    if "lateral" in data:
        sides = horizontal(data, computed)
        write_horizontal(base, sides, "recomputed")
        print(
            "摇晃单侧峰值    "
            + "    ".join(
                f"{label} {sides['dynamic'][axis]['peak_mm']:.5g} mm"
                for axis, label in [("x", "左右"), ("y", "前后")]
            )
        )
    print(
        f"最大节点下沉 {computed['max_down_mm']:.6g} mm，最大名义应力 {computed['max_stress_MPa']:.6g} MPa，平衡差 {computed['balance_error_N']:.3g} N。"
    )
