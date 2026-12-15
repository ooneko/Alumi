"""四柱框架静载初算。长度 mm，质量 kg，力 N，应力及模量 MPa。"""

import math
from collections.abc import Mapping

G = 9.80665
DEFAULTS = {
    "case": "uniform",
    "share": 0.5,
    "factor": 1.5,
    "E_MPa": 69000,
    "allowable_MPa": None,
    "joint_allowable_N": None,
    "deflection_ratio": 300,
    "k": 1,
}
FACES = ("top", "bottom", "front", "back", "left", "right")
LABELS = {"pass": "所列项目满足", "review": "待复核", "fail": "有项目超限"}


def _number(key, x, minimum=None):
    if (
        type(x) not in (int, float)
        or not math.isfinite(x)
        or (x <= 0 if minimum is None else x < minimum)
    ):
        rule = "大于 0" if minimum is None else f"不小于 {minimum}"
        raise ValueError(f"{key} 应为{rule}的有限数值")
    return float(x)


def _inputs(frame, section, load, panels):
    if not all(isinstance(x, Mapping) for x in (frame, section, load)):
        raise ValueError("frame、section、load 均应为对象")
    dims = {key: _number(key, frame.get(key)) for key in ("width", "depth", "height")}
    n = dims["levels"] = frame.get("levels", 2)
    s = {key: _number(key, section.get(key)) for key in ("size", "area_mm2", "ix_mm4")}
    b = s["size"]
    if min(dims["width"], dims["depth"]) <= 2 * b:
        raise ValueError("框架宽度、深度均须大于两倍型材边长")
    if type(n) is not int or not 2 <= n <= 6 or n * b > dims["height"]:
        raise ValueError("levels 应为 2 至 6 的整数，框高须容纳各层横梁")
    if (
        s["area_mm2"] > b * b * 1.000001
        or s["ix_mm4"] > min(b**4 / 12, s["area_mm2"] * b * b / 4) * 1.000001
    ):
        raise ValueError("输入的截面积或惯性矩超过该外廓允许的几何上限，请检查单位")
    s["mass_kg_m"] = _number("mass_kg_m", section.get("mass_kg_m", s["area_mm2"] * 0.0027))
    s["wx_mm3"] = _number("wx_mm3", section.get("wx_mm3", s["ix_mm4"] / (b / 2)))

    unknown = set(load) - set(DEFAULTS) - {"payload_kg"}
    if unknown:
        raise ValueError(f"未知载荷字段 {sorted(unknown)}")
    p = {**DEFAULTS, **load}
    if p["case"] not in ("uniform", "center"):
        raise ValueError("case 应为 uniform 或 center")
    for key, lower in (
        ("payload_kg", 0),
        ("share", 0.5),
        ("factor", 1),
        ("k", 0.5),
        ("E_MPa", None),
        ("deflection_ratio", None),
    ):
        p[key] = _number(key, p.get(key), lower)
    if p["share"] > 1:
        raise ValueError("share 不得大于 1")
    for key in ("allowable_MPa", "joint_allowable_N"):
        if p[key] is not None:
            p[key] = _number(key, p[key])

    if not isinstance(panels, Mapping):
        panels = {"top": panels}
    if set(panels) - set(FACES):
        raise ValueError("板材质量键仅允许 top, bottom, front, back, left, right")
    masses = {f: _number(f, panels.get(f, 0), 0) for f in FACES}
    return dims, s, p, masses


def _beam(span, uniform_kg, point_kg, sec, load):
    # U 和 P 为整根梁上的使用荷载合力。刚度按使用荷载，强度及反力按放大荷载。
    U, P = uniform_kg * G, point_kg * G
    factor = load["factor"]
    moment = factor * span * (U / 8 + P / 4)
    deflection = (5 * U / 384 + P / 48) * span**3 / (load["E_MPa"] * sec["ix_mm4"])
    limit = span / load["deflection_ratio"]
    return {
        "span_mm": span,
        "uniform_N": U,
        "point_N": P,
        "reaction_N": factor * (U + P) / 2,
        "moment_Nmm": moment,
        "stress_MPa": moment / sec["wx_mm3"],
        "deflection_mm": deflection,
        "limit_mm": limit,
        "required_ix_mm4": sec["ix_mm4"] * deflection / limit,
        "required_wx_mm3": moment / load["allowable_MPa"] if load["allowable_MPa"] else None,
    }


def check(frame, section, load, panel_mass_kg=0.0):
    """计算最不利单根 X 梁、Y 梁及柱。panel_mass_kg 可为顶板质量或按面的质量映射。"""
    f, s, p, m = _inputs(frame, section, load, panel_mass_kg)
    Lx, Ly, H = f["width"] - 2 * s["size"], f["depth"] - 2 * s["size"], f["height"]
    mu = s["mass_kg_m"] / 1000
    payload = p["payload_kg"] * p["share"]
    horizontal = m["top"] + m["bottom"]
    side_x, side_y = max(m["front"], m["back"]), max(m["left"], m["right"])
    # 梁按最不利同侧、同层叠加取包络。柱单独按实际各层上载总重平衡。
    x_uniform = mu * Lx + max(m["top"], m["bottom"]) / 2
    beam = _beam(
        Lx,
        x_uniform + (payload if p["case"] == "uniform" else 0),
        side_x + (payload if p["case"] == "center" else 0),
        s,
        p,
    )
    edge = _beam(Ly, mu * Ly, side_y, s, p)
    profiles = mu * (4 * H + 2 * f["levels"] * (Lx + Ly))
    corner_kg = (profiles + horizontal) / 4 + (payload + side_x + side_y) / 2
    axial = corner_kg * G * p["factor"]
    effective = p["k"] * H
    critical = math.pi**2 * p["E_MPa"] * s["ix_mm4"] / effective**2
    column = {
        "effective_mm": effective,
        "slenderness": effective * math.sqrt(s["area_mm2"] / s["ix_mm4"]),
        "axial_N": axial,
        "stress_MPa": axial / s["area_mm2"],
        "euler_N": critical,
        "euler_ratio": axial / critical,
        "required_ix_mm4": axial * effective**2 / (math.pi**2 * p["E_MPa"]),
    }
    joint = {
        "demand_N": max(beam["reaction_N"], edge["reaction_N"]),
        "allowable_N": p["joint_allowable_N"],
    }

    failures, missing = [], []
    for name, b in (("X 主梁", beam), ("Y 边梁", edge)):
        if b["deflection_mm"] > b["limit_mm"]:
            failures.append(f"{name} 挠度超限")
    if axial >= critical:
        failures.append("立柱轴力达到或超过理想欧拉临界力")
    if p["allowable_MPa"] is None:
        missing.append("缺少材料许用正应力，梁弯曲与柱轴压强度待核")
    else:
        for name, obj in (("X 梁弯曲", beam), ("Y 梁弯曲", edge), ("立柱轴压", column)):
            if obj["stress_MPa"] > p["allowable_MPa"]:
                failures.append(f"{name}应力超限")
    if joint["allowable_N"] is None:
        missing.append("缺少单个梁端连接的竖向许用剪力，连接承载待核")
    elif joint["demand_N"] > joint["allowable_N"]:
        failures.append("单端连接竖向剪力需求超过许用值")
    return {
        "status": "fail" if failures else "review" if missing else "pass",
        "warnings": failures + missing,
        "frame": f,
        "section": s,
        "load": p,
        "mass": {
            "profiles_kg": profiles,
            "panels_kg": sum(m.values()),
            "by_face_kg": m,
            "total_kg": profiles + sum(m.values()) + p["payload_kg"],
        },
        "beam": beam,
        "edge": edge,
        "column": column,
        "joint": joint,
    }


def markdown(result):
    """从 check() 结果生成中文报告。"""
    r = result
    f, s, p, m = (r[k] for k in ("frame", "section", "load", "mass"))
    x, y, c, j = (r[k] for k in ("beam", "edge", "column", "joint"))
    kind = "全跨均布" if p["case"] == "uniform" else "跨中集中"
    stress = f"取 {p['allowable_MPa']:g} MPa" if p["allowable_MPa"] else "未提供"
    shear = f"取 {p['joint_allowable_N']:g} N" if p["joint_allowable_N"] else "未提供"
    remarks = "\n".join(f"- {warning}" for warning in r["warnings"])
    lines = [
        "# 四柱框架 · 竖向静载初算",
        "",
        f"**{LABELS[r['status']]}**。结论仅覆盖下列简化模型，不能作为额定载荷或验收依据。",
        "",
        *([remarks, ""] if remarks else []),
        "## 输入与载荷路径",
        "",
        f"- 外廓 {f['width']:g} × {f['depth']:g} × {f['height']:g} mm，{f['levels']} 层水平框，四根通高立柱。",
        f"- 截面边长 {s['size']:g} mm，A = {s['area_mm2']:.2f} mm²，I = {s['ix_mm4']:.2f} mm⁴，W = {s['wx_mm3']:.2f} mm³，线质量 {s['mass_kg_m']:.3f} kg/m。",
        f"- 型材 {m['profiles_kg']:.2f} kg，板材 {m['panels_kg']:.2f} kg，有效载荷 {p['payload_kg']:g} kg，总计 {m['total_kg']:.2f} kg。未计连接件及附件。",
        f"- 有效载荷按{kind}作用于顶层 X 梁，较重一根分担 {p['share']:.1%}。顶、底板各自均分给两根 X 梁，侧板按对应方向梁的跨中重力估算。",
        "- 梁取同向最不利包络，按较重水平板及较重同向侧板与有效载荷叠加。柱按最重角点汇总各层反力及柱自重。",
        f"- g = {G} m/s²，E = {p['E_MPa']:g} MPa，挠度限值 L/{p['deflection_ratio']:g}。自重与有效载荷均乘 {p['factor']:g} 计算内力，挠度使用未放大荷载。",
        "",
        "## 简支梁",
        "",
        "| 方向 | 净跨 mm | 均布合力 N | 跨中力 N | 端反力 N | 弯矩 N·m | 弯应力 MPa | 挠度 / 限值 mm | 刚度所需 I mm⁴ |",
        "|:---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for label, b in (("X 主梁", x), ("Y 边梁", y)):
        lines.append(
            f"| {label} | {b['span_mm']:g} | {b['uniform_N']:.2f} | {b['point_N']:.2f} | "
            f"{b['reaction_N']:.2f} | {b['moment_Nmm'] / 1000:.3f} | {b['stress_MPa']:.3f} | "
            f"{b['deflection_mm']:.4f} / {b['limit_mm']:.4f} | {b['required_ix_mm4']:.1f} |"
        )
    lines.extend(
        [
            "",
            "U 为均布合力，P 为跨中力，γ 为荷载放大系数。R = γ(U + P)/2，M = γL(U/8 + P/4)，σ = M/W，δ = (5U/384 + P/48)L³/(EI)。表中所需 I 按当前自重和跨度估算，换型后须重算。",
            "",
            "## 立柱与节点",
            "",
            f"- 最大柱轴力 {c['axial_N']:.2f} N，轴压应力 {c['stress_MPa']:.3f} MPa。梁柱许用正应力{stress}。",
            f"- K = {p['k']:g}，计算长度 KH = {c['effective_mm']:.1f} mm，长细比 {c['slenderness']:.1f}。理想临界力 π²EI/(KH)² = {c['euler_N']:.2f} N，轴力占比 {c['euler_ratio']:.2%}。",
            f"- 单个梁端连接最大竖向剪力需求 {j['demand_N']:.2f} N，许用值{shear}。混用接头时按各方向与各端的最低许用值核对，不能把单颗螺钉指标直接当作接头承载力。",
            "",
            "## 适用边界",
            "",
            "假定支承无侧移，梁端简支，立柱中心受压。须另核侧向稳定、抗倾覆、锚固、冲击、偏心、板件跨中弯曲、局部失稳、开孔削弱、螺纹拔出及连接滑移。欧拉力仅适用于理想弹性柱。须以采购截面、材质与实际连接试验资料复核。",
        ]
    )
    return "\n".join(lines).strip() + "\n"
