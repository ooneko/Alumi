"""将竖向梁柱有限元结果变成可复现的工程交付包。"""

import json
import shutil
import fem
import experience
import solve_case
from delivery import table, source_note
from mechanics import LABELS
from sheets import ACC, HOT, MUTED, INK, LINE, Sheet
from model import ROOT, num as n

COLORS = ["#294c96", "#1178b6", "#00a399", "#80c59a", "#eed359", "#f28735", "#c83f36"]


def color(t):
    p = max(0, min(1, t)) * (len(COLORS) - 1)
    i = min(len(COLORS) - 2, int(p))
    return "#" + "".join(
        "%02x"
        % round(
            int(COLORS[i][j : j + 2], 16) * (1 - (p - i)) + int(COLORS[i + 1][j : j + 2], 16) * (p - i)
        )
        for j in (1, 3, 5)
    )


def stage(m):
    return "估算预览" if m.missing or m.lateral_missing else "输入参数工况"


def field(m, r, stress=False):
    nodes = r["nodes"]
    elements = r["elements"]
    key = "max_stress_MPa" if stress else "max_down_mm"
    label, unit = ("名义正应力绝对值", "MPa") if stress else ("节点竖向下沉", "mm")
    largest = r[key]
    g = Sheet(m, "F03" if stress else "F02", label + "云图    /    " + stage(m))
    g.rect(48, 152, 932, 655, "#f4f8fb", "none")
    g.txt(75, 193, "+Z 向上    ·    轴测视图    ·    使用荷载", 17, MUTED, 550)
    factor = 0 if stress else min(m.h * 0.075, m.w * 0.09) / max(largest, 1e-15)

    def project(node, f):
        x, y, z = node["xyz"]
        return 0.85 * x + 0.65 * y, 0.34 * x - 0.47 * y - z - f * node["uz_mm"]

    raw = [project(node, f) for node in nodes for f in (0, factor)]
    xs, ys = zip(*raw)
    scale = min(775 / (max(xs) - min(xs)), 487 / (max(ys) - min(ys)))

    def xy(node, f=0):
        u, v = project(node, f)
        return 515 + scale * (u - (min(xs) + max(xs)) / 2), 480 + scale * (v - (min(ys) + max(ys)) / 2)

    def segment(e, f):
        return (*xy(nodes[e["i"]], f), *xy(nodes[e["j"]], f))

    if not stress:
        for e in elements:
            g.line(*segment(e, 0), "#80919c", 2, "5 3")
    for e in sorted(
        elements, key=lambda e: sum(nodes[i]["xyz"][0] - nodes[i]["xyz"][1] for i in (e["i"], e["j"]))
    ):
        u, v = nodes[e["i"]], nodes[e["j"]]
        if stress:
            g.line(*segment(e, 0), color(e["stress_MPa"] / max(largest, 1e-15)), 8)
        else:
            # 短分段沿节点值线性插色，端点坐标是求解结果的放大显示。
            a, b, c, d = segment(e, factor)
            for i in range(5):
                t = (i + 0.5) / 5
                value = -((1 - t) * u["uz_mm"] + t * v["uz_mm"])
                g.line(
                    a + i * (c - a) / 5,
                    b + i * (d - b) / 5,
                    a + (i + 1) * (c - a) / 5,
                    b + (i + 1) * (d - b) / 5,
                    color(value / max(largest, 1e-15)),
                    7,
                )
    for e in elements:
        if e["member"].startswith("P") and nodes[e["i"]]["xyz"][2] == 0:
            x, y = xy(nodes[e["i"]])
            g.polygon([(x, y), (x - 8, y + 14), (x + 8, y + 14)], "white", INK)
            g.txt(x, y + 37, e["member"], 16, INK, 600, "middle")
    g.txt(1008, 191, "峰值    /    " + unit, 17, MUTED, 600)
    g.txt(1008, 246, f"{largest:.5g}", 42, INK, 650)
    g.txt(
        1008,
        285,
        "所在构件    " + max(r["member_results"], key=lambda k: r["member_results"][k][key]),
        18,
        ACC,
        600,
    )
    for i in range(150):
        g.rect(1010, 333 + i * 2, 30, 2.4, color(1 - i / 149), "none")
    for j in range(6):
        g.line(1042, 333 + j * 60, 1054, 333 + j * 60, INK, 1)
        g.txt(1066, 340 + j * 60, f"{largest * (1 - j / 5):.5g}", 17, INK, 550)
    g.txt(1009, 705, "原形显示" if stress else f"位移放大 {factor:.3g} 倍", 21, ACC, 650)
    g.note(1009, 748, "单元内最大绝对值" if stress else "灰色虚线为原始轴线")
    g.note(
        48,
        856,
        "梁按弯曲正应力、柱按轴压正应力着色，使用荷载未放大。未建模槽口、接头、螺钉和板的局部应力。"
        if stress
        else "节点位移包含梁弯曲和柱轴向压缩。跨中挠度按相对两端连线计，在结果表中单列。三角形表示柱脚竖向约束。",
    )
    g.note(
        48,
        898,
        "各杆仅显示计算轴线。梁端按净跨建模，与柱轴间的半个截面宽通过竖向位移约束连接。颜色不代表是否合格。",
    )
    return g


def overview(m, r, coarse):
    p = m.mechanical["load"]
    s = m.section
    g = Sheet(m, "F01", "竖向静载有限元    /    " + stage(m))
    g.label(48, 169, "01   分析条件与参数")
    case = "均布" if p["case"] == "uniform" else "跨中集中"
    g.note(
        48,
        214,
        f"顶层外载 {n(p['payload_kg'])} kg，按{case}传给 X 梁。前梁分担 {p['share']:.1%}，后梁分担 {1 - p['share']:.1%}。计入杆件与板自重，未计五金。",
    )
    g.note(
        48,
        249,
        f"米重 {s['mass_kg_m']:.5g} kg/m    ·    每公斤 {s['m_per_kg']:.5g} m    ·    A = {s['area_mm2']:.6g} mm²    ·    I = {s['ix_mm4']:.6g} mm⁴    ·    W = {s['wx_mm3']:.6g} mm³    ·    E = {p['E_MPa']:.6g} MPa",
    )
    g.note(
        48,
        284,
        "梁端铰接、各柱脚竖向固定、水平侧移受限。板件仅折算自重，不提供刚度。该模型不分析抗侧移、抗倾覆或连接局部受力。",
    )
    g.note(
        48,
        319,
        f"梁采用 Euler–Bernoulli 弯曲单元，柱采用轴杆。共 {len(r['nodes'])} 个物理节点，{len(r['elements'])} 个单元，{r['free_dof_count']} 个自由度参与求解。",
    )
    g.line(48, 352, 1392, 352, LINE)
    g.label(48, 393, "02   使用荷载结果与数值检查")
    data = [
        [
            a["divisions"],
            len(a["elements"]),
            f"{a['max_down_mm']:.6f}",
            f"{a['max_stress_MPa']:.5f}",
            f"{a['applied_N']:.4f}",
            f"{a['balance_error_N']:.2e}",
        ]
        for a in [coarse, r]
    ]
    table(
        g,
        419,
        ["每梁等分", "总单元数", "最大下沉 mm", "最大应力 MPa", "总荷载 N", "平衡差 N"],
        [174, 189, 240, 252, 238, 251],
        data,
        48,
    )
    g.note(
        48,
        607,
        "柱脚竖向反力    /    "
        + "      ".join(f"{k}   {v:.3f} N" for k, v in sorted(r["reactions_N"].items())),
    )
    g.note(
        48,
        645,
        f"与相同工况简支解析解相比，梁相对跨中挠度最大误差 {r['verification']['max_beam_error_mm']:.3g} mm。平衡与解析对照只校验数值计算。",
    )
    g.line(48, 677, 1392, 677, LINE)
    g.label(48, 720, "03   校核与边界    /    " + LABELS[m.mechanical["status"]])
    g.note(
        48,
        763,
        f"以上为使用荷载响应。后附手算按 {p['factor']:g} 倍作用校核内力并取不利包络，可能与本工况不同。参数出处与假设见结果表。",
    )
    if m.missing:
        missing = "、".join(m.missing).replace("米重 kg/m、每公斤长度 m/kg 或密度 kg/m³", "米重或密度")
        g.txt(48, 808, "资料未齐    /    " + missing, 16, HOT, 550)
    else:
        g.note(
            48, 808, "请核实资料与实际型材和接头的一致性。各输入值及差异提示见结果表的“依据与假设”页。"
        )
    if any(t.startswith("请复核") for t in m.property_notes):
        g.txt(
            48,
            847,
            "部分输入与库几何或估算值存在差异，必须按“依据与假设”中的提示重新核实。",
            17,
            HOT,
            600,
        )
    g.txt(48, 900, "本结果仅适用于所述竖向工况，不能作为额定承载、投产或人员安全的证明。", 18, HOT, 650)
    return g


def generate(m, folder, root):
    r = m.mechanical
    case = {k: r[k] for k in ("frame", "section", "load", "mass")}
    case.update(
        members=m.members,
        zs=m.zs,
        divisions=12,
        issue=m.issue,
        assumptions=m.property_notes,
        missing=m.missing,
        lateral=m.lateral,
        lateral_missing=m.lateral_missing,
    )
    result = fem.solve(case, 12)
    coarse = fem.solve(case, 6)
    (folder / "input.json").write_text(
        json.dumps(case, indent=2, allow_nan=False, ensure_ascii=False), encoding="utf8"
    )
    solve_case.write(folder, result, "result")
    (folder / "coarse.json").write_text(
        json.dumps(coarse, indent=2, allow_nan=False, ensure_ascii=False), encoding="utf8"
    )
    horizontal = solve_case.horizontal(case, result)
    solve_case.write_horizontal(folder, horizontal, "result")
    shake_pages, shake_tabs = experience.generate(m, horizontal, folder)
    shutil.copyfile(ROOT / "LICENSE", folder / "LICENSE")
    shutil.copyfile(ROOT / "references" / "sway.md", folder / "摇晃计算.md")
    shutil.copyfile(ROOT / "references" / "lateral.md", folder / "侧推模型.md")
    for name in ("fem.py", "solve_case.py", "sway.py", "lateral.py"):
        shutil.copyfile(ROOT / "scripts" / name, folder / name)
    shutil.copyfile(ROOT / "references" / "fem.md", folder / "求解方法.md")
    shutil.copyfile(root / "mechanics.md", folder / "手算复核.md")
    source_note(m, folder)
    (folder / "复算说明.txt").write_text(
        f"""{m.name}   ·   {m.issue}   ·   {stage(m)}

先打开“晃动回放.html”，切换左右与前后方向，用“最晃时”和“松手后”观察位移。
在解压后的目录中执行 python3 solve_case.py，使用 Python 3.10+ 标准库。
input.json 是本次有限元输入，result.json 为每梁 12 等分结果，coarse.json 为 6 等分复核。
重新计算写入 recomputed.json 和 recomputed.vtk，不覆盖原结果。改变工况后请重新生成完整图册。
ParaView 打开 result.vtk，按 Apply，选 nominal_stress_MPa 查看单元峰值，或用 Warp By Vector 选择 displacement_mm 查看变形。
down_mm 取向下为正。长度单位 mm，应力 MPa，力 N。VTK 为计算轴线，梁端与柱中心的偏移通过共用竖向自由度处理。
result-lateral.vtk 提供四向静推节点位移向量，result-sway.json 保存空间杆系结果和时程。
result-x.csv 为左右推拉，result-y.csv 为前后推拉。重算时文件名前缀为 recomputed。
竖向静力、水平侧推与等效振动为分项模型。请结合求解方法和手算复核理解边界条件。本包中板件仅以重力传给相应梁，不提供承载认证。
""",
        encoding="utf8",
    )
    members = []
    for name, v in result["member_results"].items():
        members.append(
            [
                name,
                v["max_down_mm"],
                v["max_stress_MPa"],
                *[
                    v.get(k, "")
                    for k in (
                        "midspan_deflection_mm",
                        "left_reaction_N",
                        "right_reaction_N",
                        "uniform_N",
                        "point_N",
                    )
                ],
            ]
        )
    notes = [
        ["模型", stage(m)],
        ["缺项", "、".join(m.missing) or "无"],
        *[[i, s] for i, s in enumerate(m.property_notes, 1)],
    ]
    tabs = [
        (
            "构件响应",
            [
                "件号",
                "最大下沉 mm",
                "名义应力绝对值 MPa",
                "相对跨中挠度 mm",
                "小坐标端反力 N",
                "大坐标端反力 N",
                "均布合力 N",
                "跨中力 N",
            ],
            members,
        ),
        ("柱脚反力", ["件号", "竖向反力 N"], list(result["reactions_N"].items())),
        (
            "节点位移",
            ["节点号", "X mm", "Y mm", "Z mm", "向上位移 mm", "竖向自由度"],
            [[i, *v["xyz"], v["uz_mm"], v.get("uz_dof", "")] for i, v in enumerate(result["nodes"])],
        ),
        (
            "单元应力",
            ["单元号", "件号", "首节点", "尾节点", "绝对值 MPa"],
            [
                [i, v["member"], v["i"], v["j"], v["stress_MPa"]]
                for i, v in enumerate(result["elements"])
            ],
        ),
        ("依据与假设", ["项目", "说明"], notes),
    ]
    pages = [overview(m, result, coarse), field(m, result), field(m, result, True)]
    import sheets

    page = sheets.loadpage(m)
    page.body = [line.replace("mechanics.md", "手算复核.md") for line in page.body]
    pages.append(page)
    return shake_pages + pages, shake_tabs + tabs
