"""把侧推工况与时程数据对应到日常使用场景。"""

import math
import json
from model import ROOT, num
from sheets import MUTED, ACC, HOT, INK, PAPER, LINE, Sheet
from delivery import table
from conditions import LABELS

DIRECTIONS = {"right": "向右 +X", "left": "向左 −X", "back": "向后 +Y", "front": "向前 −Y"}
AXES = {"x": "左右", "y": "前后"}
TONES = {"x": "#1767a8", "y": "#008275"}


def fmt(x):
    return f"{x:.3g}" if abs(x) < 0.01 or abs(x) > 9999 else f"{x:.2f}"


def data(m, res):
    settings = m.lateral
    axes = res["axes"]
    dynamic = res["dynamic"]
    a, b = (axes[k]["stiffness_N_mm"] for k in "xy")
    weaker = "x" if a < b else "y"
    ratio = max(a, b) / min(a, b)
    higher = max(dynamic, key=lambda k: dynamic[k]["peak_mm"])
    headline = (
        "同样用力，左右和前后的位移相差不到 5%"
        if ratio < 1.05
        else f"同样用力，{AXES[weaker]}方向更容易晃，位移约为另一方向的 {ratio:.2f} 倍"
    )
    worst = dynamic[higher]["peak_mm"]

    def decay(d):
        rate = 2 * math.pi * d["natural_hz"] * d["damping_ratio"]
        return math.log(10) / rate if rate > 0 else None

    warnings = []
    if min(c["min_support_N"] for c in res["cases"].values()) < 0:
        warnings.append("有柱脚需要锚栓向下拉住。无可靠锚固时可能翘起，不能沿用这里的位移值。")
    if max(max(row["max_displacement_mm"] for row in axes.values()), worst) > 0.02 * m.h:
        warnings.append("计算位移超过框架高度的 2%，应检查小变形假设并进一步分析。")
    if any(abs(d["frequency_hz"] / d["natural_hz"] - 1) < 0.2 for d in dynamic.values()):
        warnings.append("推拉节奏接近模型的固有频率，反复推可能比静推晃得更厉害。")
    if any(d.get("resolution_limited") for d in dynamic.values()):
        warnings.append("曲线为抽样显示。极端频率下请结合计算说明复核峰值。")
    if not warnings:
        warnings.append("结果假设脚底不会滑动。放在地上、带脚轮或地脚松动时，实物可能更晃。")
    axes_ui = {}
    for key, d in dynamic.items():
        a = axes[key]
        axes_ui[key] = dict(
            direction=AXES[key],
            k=a["stiffness_N_mm"],
            push=a["mean_displacement_mm"],
            force=d["force_N"],
            peak=d["peak_mm"],
            min=d["min_mm"],
            max=d["max_mm"],
            peakTime=d["peak_time_s"],
            natural=d["natural_hz"],
            decay=decay(d),
            stop=d["forced_duration_s"],
            duration=d["duration_s"],
            points=d["samples"],
            posts=a["posts"],
        )
    return dict(
        name=m.name,
        issue=m.issue,
        headline=headline,
        highest=higher,
        warning=warnings,
        axes=axes_ui,
        width=m.w,
        height=m.h,
        depth=m.d,
        levels=m.levels,
        limit=settings.get("sway_limit_mm", 2),
        customLimit="sway_limit_mm" in settings,
        estimated=bool(m.missing or m.lateral_missing),
        frequency=settings["frequency_hz"],
        cycles=settings["cycles"],
        base="地脚固接" if settings["base"] == "fixed" else "地脚铰支",
        vertical=m.mechanical["load"]["payload_kg"],
        moving=settings["moving_mass_kg"],
        section=m.s,
    )


def first(m, ui):
    g = Sheet(m, "R01", "推一推，框架会晃多少？" + ("    /    估算演示" if ui["estimated"] else ""))
    g.txt(48, 175, ui["headline"], 27, INK, 650)
    g.note(
        48,
        217,
        f"顶部放 {num(ui['vertical'])} kg，{ui['base']}。从顶部水平推，每秒往复 {num(ui['frequency'])} 次，连续 {ui['cycles']} 次后松手。以下均为顶部相对原位的距离。",
    )
    limit = ui["limit"]
    maxval = max(limit, *[max(row["push"], row["peak"]) for row in ui["axes"].values()]) * 1.13
    for idx, (key, axis) in enumerate(ui["axes"].items()):
        x = 48 + idx * 688
        tone = TONES[key]
        g.rect(x, 258, 656, 408, PAPER, "none")
        g.rect(x, 258, 656, 5, tone, "none")
        g.txt(x + 24, 308, f"{axis['direction']}推    /    {num(axis['force'])} N", 22, tone, 650)
        g.txt(x + 24, 367, fmt(axis["peak"]) + " mm", 42, INK, 700)
        g.note(x + 257, 363, "反复推拉时，离原位最远")
        a = x + 143
        for j, (desc, d) in enumerate([("持续推住", axis["push"]), ("反复推拉", axis["peak"])]):
            y = 412 + j * 61
            g.txt(x + 25, y + 15, desc, 17, INK, 500)
            g.rect(a, y, 361, 17, "#dce6ea", "none")
            g.rect(a, y, 361 * d / maxval, 17, tone if j else "#83a6b9", "none")
            g.txt(x + 625, y + 16, fmt(d) + " mm", 18, INK, 600, "end")
        z = a + 361 * limit / maxval
        g.line(z, 398, z, 512, HOT, 2, "4 3")
        g.txt(z, 538, numeric_limit(limit), 16, HOT, 600, "middle")
        g.line(x + 25, 561, x + 626, 561, LINE)
        d = axis["decay"]
        g.note(
            x + 25,
            600,
            ("松手后约 " + fmt(d) + " 秒，振幅降到刚松手时的 1/10。")
            if d is not None
            else "未设置阻尼，模型中松手后仍会继续晃动。",
        )
        g.note(x + 25, 636, "从最左到最右" if key == "x" else "从最前到最后")
        g.txt(x + 626, 636, "全程相差 " + fmt(axis["max"] - axis["min"]) + " mm", 18, INK, 600, "end")
    peak = ui["axes"][ui["highest"]]["peak"]
    count = sum(r["peak"] > limit for r in ui["axes"].values())
    comparison = [
        "两个方向都在参考范围内",
        f"{AXES[ui['highest']]}晃动超过参考线",
        "两个方向的晃动都超过参考线",
    ][count]
    g.txt(
        48,
        723,
        f"以单侧 {num(limit)} mm 为{'你的使用偏好' if ui['customLimit'] else '示例参考线'}，{comparison}。",
        22,
        HOT if peak > limit else ACC,
        650,
    )
    g.note(
        48,
        767,
        "这条线用来比较使用感受，不代表安全标准。打开“晃动回放.html”可自己调节，查看推拉过程和松手后的变化。",
    )
    g.note(48, 816, ui["warning"][0])
    g.note(
        48,
        860,
        "采用简化模型，两个方向分别推，未同时施力。接头越松、脚底越容易移动，实物与计算差异就可能越大。",
    )
    g.txt(
        48,
        908,
        "资料不全，使用了示例或估算参数。请先核实数据，再判断实物表现。"
        if ui["estimated"]
        else "请按实际接头、支承和推力复核。感受比较不能证明结构安全。",
        17,
        HOT,
        600,
    )
    return g


def numeric_limit(value):
    return num(value) + " mm"


def forces(m, ui, res):
    g = Sheet(m, "R02", "从四个方向推    /    顶部持续施力")
    g.label(48, 173, "01   各方向独立测试")
    g.note(
        48,
        216,
        "站在正前方，向右为 +X，向后为 +Y。每次只推一个方向，力均分到最高一层的四角。正负号表示移动方向。",
    )
    headers = [
        "推向",
        "力 N",
        "平均侧移 mm",
        "最远侧移 mm",
        "层间位移角 ‰",
        "刚度 N/mm",
        "最小脚反力 N",
    ]
    rows = []
    for k, v in res["cases"].items():
        a = res["axes"][v["axis"]]
        rows.append(
            [
                DIRECTIONS[k],
                fmt(v["force_N"]),
                fmt(v["displacement_mm"]),
                fmt(a["max_displacement_mm"]),
                fmt(a["max_drift_ratio"] * 1000),
                fmt(a["stiffness_N_mm"]),
                fmt(v["min_support_N"]),
            ]
        )
    table(g, 250, headers, [157, 126, 202, 200, 222, 196, 241], rows, 50)
    g.note(
        48,
        541,
        "刚度表示把顶部平均推开 1 mm 需要多少力。刚度越低越容易晃。线弹性模型中反向推的位移大小相同、方向相反。",
    )
    g.note(
        48,
        581,
        "最小脚反力为竖向使用荷载支反力与水平力的竖向反力增量叠加估计。负值表示该处需要锚固抗拔。",
    )
    g.line(48, 622, 1392, 622, LINE)
    g.label(48, 670, "02   侧推计算条件")
    c = m.lateral
    g.note(
        48,
        714,
        f"{ui['base']}，四脚不平移。梁端转动刚度 {c['joint_Nm_rad']:.5g} N·m/rad，扭转常数 J = {c['torsion_mm4']:.6g} mm⁴，泊松比 {c['poisson']:.4g}。",
    )
    g.note(
        48,
        759,
        f"左右、前后求解的力平衡差分别为 {res['axes']['x']['balance_error_N']:.3g} N、{res['axes']['y']['balance_error_N']:.3g} N，节点与杆端力见计算数据。",
    )
    g.note(
        48,
        807,
        "侧推采用空间杆系，竖向另用铰接梁柱模型。仅做一阶分项估计，未考虑侧板加劲、二阶效应、地脚滑移与脱离。",
    )
    g.note(
        48, 855, "自由放置、万向轮、摩擦滑动或接头间隙会改变结果。只在实际具备相应约束时参考这些数值。"
    )
    g.txt(48, 904, "此处的支座反力估计不能替代抗倾覆、地脚和锚固强度校核。", 17, HOT, 600)
    return g


def traces(m, res):
    g = Sheet(m, "R03", "反复推拉和松手后的变化")
    c = m.lateral
    g.note(
        48,
        170,
        f"水平力按正弦变化，每秒 {c['frequency_hz']:g} 次，持续 {c['cycles']} 次后卸载。等效水平振动质量 {c['moving_mass_kg']:.4g} kg，阻尼比 {c['damping_ratio']:.2%}。",
    )
    ymax = max(v["peak_mm"] for v in res["dynamic"].values()) or 1
    for i, (key, d) in enumerate(res["dynamic"].items()):
        y = 217 + i * 324
        color = TONES[key]
        g.txt(48, y + 9, f"{AXES[key]}方向    /    峰值 {fmt(d['peak_mm'])} mm", 22, color, 650)
        g.txt(
            1390,
            y + 9,
            f"固有频率 {fmt(d['natural_hz'])} Hz   ·   加速度峰值 {fmt(d['peak_accel_m_s2'])} m/s²",
            17,
            MUTED,
            500,
            "end",
        )
        x = 152
        width = 1210
        t = d["duration_s"]
        zero = y + 145
        stop = x + width * d["forced_duration_s"] / t
        g.rect(x, zero - 86, width, 172, PAPER, "none")
        g.rect(stop, zero - 86, x + width - stop, 172, "#ffede4", "none")
        g.line(x, zero, x + width, zero, LINE)
        g.line(stop, zero - 86, stop, zero + 86, HOT, 1.4, "6 4")
        g.txt(
            min(1290, max(236, stop)),
            zero - 94,
            "松手 " + fmt(d["forced_duration_s"]) + " s",
            16,
            HOT,
            600,
            "middle",
        )
        for a in [-1, 0, 1]:
            g.txt(x - 16, zero - a * 80 + 6, fmt(a * ymax), 15, MUTED, 550, "end")
        pts = " ".join(
            f"{x + sec * width / t:.2f},{zero - value * 80 / ymax:.2f}"
            for sec, value, *_ in d["samples"]
        )
        g.body.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="1.9"/>')
        for a in range(6):
            g.txt(x + width * a / 5, zero + 112, f"{a * t / 5:.3g} s", 15, MUTED, 500, "middle")
    g.note(
        48,
        862,
        "纵轴为顶部相对原位的距离，单位 mm。正值向右或向后，负值向左或向前。浅橙色为撤去推力后的自由振动。",
    )
    g.note(
        48,
        906,
        "按各方向的静态刚度和等效质量分别计算一阶响应。曲线为采样显示，未模拟冲击、模态耦合或五金松动。",
    )
    return g


def generate(m, res, folder):
    ui = data(m, res)
    template = (ROOT / "assets" / "sway.html").read_text(encoding="utf8")
    payload = json.dumps(ui, ensure_ascii=False, allow_nan=False, separators=(",", ":")).replace(
        "<", "\\u003c"
    )
    (folder / "晃动回放.html").write_text(template.replace("/*DATA*/", payload), encoding="utf8")
    force_rows = []
    foot_rows = []
    for code, c in res["cases"].items():
        a = res["axes"][c["axis"]]
        force_rows.append(
            [
                DIRECTIONS[code],
                c["force_N"],
                c["displacement_mm"],
                a["max_displacement_mm"],
                a["stiffness_N_mm"],
                c["max_drift_ratio"],
                c["min_support_N"],
            ]
        )
        for name, v in c["reactions"].items():
            foot_rows.append(
                [
                    DIRECTIONS[code],
                    name,
                    *[
                        v[k]
                        for k in ("fx_N", "fy_N", "fz_N", "mx_Nmm", "my_Nmm", "mz_Nmm", "combined_fz_N")
                    ],
                ]
            )
    moving = []
    for k, v in res["dynamic"].items():
        moving.append(
            [
                AXES[k],
                v["natural_hz"],
                v["min_mm"],
                v["max_mm"],
                v["peak_mm"],
                v["peak_accel_m_s2"],
                ui["axes"][k]["decay"] or "不衰减",
            ]
        )
    tabs = [
        (
            "四向侧推",
            ["方向", "力 N", "平均位移 mm", "最大侧移 mm", "刚度 N/mm", "层间位移角", "最小脚反力 N"],
            force_rows,
        ),
        (
            "往复摇晃",
            [
                "方向",
                "固有频率 Hz",
                "最小位移 mm",
                "最大位移 mm",
                "单侧峰值 mm",
                "峰值加速度 m/s²",
                "振幅降至一成 s",
            ],
            moving,
        ),
        (
            "侧推支反力",
            [
                "推向",
                "柱脚",
                "ΔFx N",
                "ΔFy N",
                "ΔFz N",
                "ΔMx N·mm",
                "ΔMy N·mm",
                "ΔMz N·mm",
                "叠加 Fz N",
            ],
            foot_rows,
        ),
        (
            "水平工况",
            ["参数", "取值", "依据"],
            [
                [LABELS[k], v, "演示假设" if k in m.lateral_missing else "输入"]
                for k, v in m.lateral.items()
            ]
            + [["提醒", w, ""] for w in ui["warning"]],
        ),
    ]
    return [first(m, ui), forces(m, ui, res), traces(m, res)], tabs
