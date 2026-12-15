"""供装配人员查件的轴测图、逐层节点表与六面展开示意。"""

from model import FACES, JOINTS, num
from sheets import ACC, INK, LINE, MUTED, PAPER, Sheet


# 同色并印方向编码，黑白打印时也能区分各类杆件。
X_TONE = "#006e67"
Y_TONE = "#295b94"
POSTS = ("左前", "右前", "左后", "右后")


def _beam_id(axis, layer, side):
    return f"{axis}{2 * layer + side + 1:02d}"


def _tag(g, x, y, name, tone):
    g.rect(x - 25, y - 13, 50, 26, tone, "white", 1.5)
    g.txt(x, y + 5.7, name, 16, "white", 650, "middle")


def _frame_view(g, m):
    # 为让 2–6 层的前后梁编号错开，按层数选轴测方向。真实定位尺寸来自右栏。
    width = max(430, min(510, 690 * m.w / (m.w + 0.76 * m.d)))
    depth = 690 - width
    rise = (146, 120, 94, 146, 124)[m.levels - 2] - 94 * depth / width
    height = 410
    ox, oy = 117, 731

    def point(a, b, z):
        return ox + a * width + b * depth, oy + 94 * a - rise * b - height * z

    def prism(x, y, z, dx, dy, dz, colors, slot_axis):
        def face(corners, color):
            g.polygon(
                [point(x + a * dx, y + b * dy, z + c * dz) for a, b, c in corners],
                color,
                "#405e6a",
            )

        face([(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], colors[0])
        face([(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], colors[1])
        face([(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], colors[2])
        if slot_axis == "P":
            start, end = point(x + dx / 2, y, z), point(x + dx / 2, y, z + dz)
        elif slot_axis == "X":
            start, end = point(x, y, z + dz / 2), point(x + dx, y, z + dz / 2)
        else:
            start, end = point(x + dx, y, z + dz / 2), point(x + dx, y + dy, z + dz / 2)
        g.line(*start, *end, "#5a737e", 1.2)

    pw, pd, ph = 12 / width, 6.5 / depth, 12 / height
    tags = []

    def post(a, b):
        prism(a - pw / 2, b - pd / 2, -ph / 2, pw, pd, 1 + ph, ("#d9e5e9", "#a3b8bf", "#f1f5f6"), "P")

    def rails(axis, side):
        for i in range(m.levels):
            z = i / (m.levels - 1)
            label = _beam_id(axis, i, side)
            if axis == "X":
                prism(
                    pw / 2,
                    side - pd / 2,
                    z - ph / 2,
                    1 - pw,
                    pd,
                    ph,
                    ("#abd9d3", "#719f9d", "#dcf1ed"),
                    "X",
                )
                frac = (depth + 0.26 * (width - depth)) / width
                tags.append((*point(1 - frac if side else frac, side, z), label, X_TONE))
            else:
                prism(
                    side - pw / 2,
                    pd / 2,
                    z - ph / 2,
                    pw,
                    1 - pd,
                    ph,
                    ("#c2d5e3", "#afcce2", "#e0ebf5"),
                    "Y",
                )
                tags.append((*point(side, 0.63 if side else 0.37, z), label, Y_TONE))

    # 由后到前绘制，近侧构件遮住远侧投影。各层梁的编号最后附上。
    post(0, 1)
    rails("X", 1)
    rails("Y", 0)
    post(1, 1)
    post(0, 0)
    rails("Y", 1)
    rails("X", 0)
    post(1, 0)
    for params in tags:
        _tag(g, *params)
    for i, side in enumerate(POSTS):
        a, b = i % 2, i // 2
        x, y = point(a, b, b)
        sign = 1 if a else -1
        end_y = y + (-20 if b else 36)
        end_x = x + sign * 31
        g.dot(x, y, 3.1, "white", INK)
        g.line(x, y, end_x, end_y, INK, 1.4)
        g.txt(
            end_x + sign * 4 - 40 * (1 - a) * b,
            end_y + 5,
            f"P0{i + 1}",
            17,
            INK,
            700,
            "start" if a else "end",
        )
        g.txt(
            end_x + sign * 4,
            end_y + 26 if not b or a else end_y + 5,
            side,
            15,
            MUTED,
            500,
            "start" if a else "end",
        )
    # 方向标与框架使用相同的投影。
    x, y = 195, 860
    for dx, dy, label, color in [
        (75, 75 * 94 / width, "X 右", X_TONE),
        (60, -60 * rise / depth, "Y 后", Y_TONE),
        (0, -47, "Z 上", INK),
    ]:
        g.line(x, y, x + dx, y + dy, color, 2)
        g.dot(x + dx, y + dy, 2.8, color, color)
        g.txt(x + dx + 10, y + dy + 5, label, 15, color, 600)
    g.dot(x, y, 3.2, INK, INK)


def _skeleton(m):
    g = Sheet(m, "I02", "骨架装配定位图")
    g.label(48, 161, "01   杆件编号轴测图")
    g.txt(844, 161, "示意图   /   省略板件和五金", 16, MUTED, 400, "end")
    _frame_view(g, m)
    g.line(880, 147, 880, 910, LINE)
    g.label(910, 161, "02   各层横梁位置")
    g.note(910, 200, "从柱底向上定位，标高取横梁中心。")
    cols = (950, 1037, 1132, 1204, 1276, 1348)
    g.rect(910, 228, 482, 44, INK, "none")
    for x, t in zip(cols, ["层号", "标高", "前梁", "后梁", "左梁", "右梁"]):
        g.txt(x, 256, t, 16, "white", 600, "middle")
    for row, i in enumerate(reversed(range(m.levels))):
        y = 272 + row * 43
        g.rect(910, y, 482, 42, PAPER if row % 2 == 0 else "#f9fbfb", "none")
        values = [f"{i + 1:02d}", num(m.zs[i])] + [_beam_id(k, i, b) for k in "XY" for b in (0, 1)]
        for j, (x, value) in enumerate(zip(cols, values)):
            g.txt(
                x,
                y + 28,
                value,
                15 if len(value) > 7 else 17,
                (INK, INK, X_TONE, X_TONE, Y_TONE, Y_TONE)[j],
                550,
                "middle",
            )
    y = 313 + 43 * m.levels
    g.label(910, y, "03   辨认方向和端部")
    for i, (k, label, c) in enumerate(
        [("P", "通高立柱", INK), ("X", "前后横梁", X_TONE), ("Y", "左右横梁", Y_TONE)]
    ):
        member = next(item for item in m.members if item["id"].startswith(k))
        txt = "柱底为起点" if k == "P" else ("左端为起点" if k == "X" else "前端为起点")
        yy = y + 44 + i * 44
        _tag(g, 936, yy - 6, k, c)
        g.txt(983, yy, label, 17, INK, 550)
        g.txt(1100, yy, f"长 {num(member['length'])}", 17, MUTED)
        g.txt(1250, yy, txt, 16, MUTED)
    y += 178
    g.line(910, y, 1392, y, LINE)
    g.label(910, y + 48, "04   合框次序")
    a = (m.drill or "x").upper()
    b = "Y" if a == "X" else "X"
    sides = "前后" if a == "X" else "左右"
    for j, line in enumerate(
        [
            "封闭各槽前先按紧固清单装入滑块。",
            f"用 {a} 梁与立柱先拼成{sides}两片，再用 {b} 梁连接。",
            "核对每层梁号、标高与两条对角线后分轮锁紧。",
        ]
    ):
        g.note(910, y + 88 + j * 32, line)
    g.txt(48, 922, "站在框架正前方，前排为 P01、P02。各层两端的紧固件编号见 I03。", 17, MUTED)
    return g


def _nodes(g, m):
    # 连接键来自装配模型，同一梁的两端分别对应两根柱。
    joint = {(j["member"], j["post"]): j["id"] for j in m.brackets}
    for f in m.fasteners:
        if not f["nut"]:
            member, post = f["target"].split("·")
            joint[member, post] = "S" + f["id"]
    g.label(48, 162, "01   逐层核对梁端连接")
    g.txt(
        1392,
        162,
        "    /    ".join(f"{a.upper()} 向用{JOINTS[m.joints[a]]}" for a in "xy"),
        17,
        MUTED,
        500,
        "end",
    )
    g.rect(48, 186, 1344, 45, INK, "none")
    g.txt(124, 215, "层号   /   角件侧", 16, "white", 600, "middle")
    for i, side in enumerate(POSTS):
        g.txt(349 + i * 298, 215, f"P0{i + 1}    {side}柱", 17, "white", 600, "middle")
    pitch = min(66, 260 / m.levels)
    for row, i in enumerate(reversed(range(m.levels))):
        y = 231 + row * pitch
        g.rect(48, y, 1344, pitch - 1, PAPER if row % 2 == 0 else "#f9fbfb", "none")
        g.txt(
            124,
            y + pitch / 2 + 6,
            f"{i + 1:02d}   /   梁{'下' if i else '上'}侧",
            17,
            INK,
            550,
            "middle",
        )
        for k in range(4):
            for a, side, offset, c in (("X", k // 2, -70, X_TONE), ("Y", k % 2, 70, Y_TONE)):
                member = _beam_id(a, i, side)
                uid = joint[member, f"P0{k + 1}"]
                g.txt(
                    349 + 298 * k + offset,
                    y + pitch / 2 + 6,
                    f"{member} · {uid}",
                    16.5,
                    c,
                    600,
                    "middle",
                )
    y = 231 + pitch * m.levels
    for i in range(4):
        x = 200 + 298 * i
        g.line(x, 231, x, y, LINE, 1)
    g.note(
        48,
        y + 34,
        "每格左项为 X 梁端，右项为 Y 梁端。J 是角件编号，安装侧见首列。"
        + ("S 是从柱外侧穿入梁端的螺钉编号。" if m.drill else "每只角件分别固定在梁和柱上。"),
    )
    return y + 62


def _panel_net(g, m, y):
    g.label(48, y + 40, "02   安装面展开示意")
    byface = {p["face"]: p["id"] for p in m.panels}
    positions = {
        "top": (1, 0),
        "bottom": (1, 2),
        "front": (1, 1),
        "back": (3, 1),
        "left": (0, 1),
        "right": (2, 1),
    }
    for face, (a, b) in positions.items():
        uid = byface.get(face)
        x, v = 48 + 107 * a, y + 75 + 77 * b
        g.rect(x, v, 104, 74, "#dcf1ed" if uid else "#f8fafb", ACC if uid else LINE, 1.25)
        g.txt(x + 52, v + 27, FACES[face], 16, INK if uid else MUTED, 500, "middle")
        g.txt(x + 52, v + 56, uid or "空", 19, ACC if uid else MUTED, 650, "middle")
    g.note(
        48,
        y + 340,
        "按正面展开，标为空的位置不装板。"
        if len(m.panels) < 6
        else "按正面展开，本方案六面均装板。",
    )
    g.label(525, y + 40, "03   板件与外侧槽")
    if not m.panels:
        g.txt(525, y + 104, "本方案未设置外贴板。", 21, INK, 600)
        g.note(525, y + 156, "逐层复查每个梁端是否已紧固，确认槽内没有未固定的滑块。")
        g.note(525, y + 195, "核实外露螺钉与设备、支承面之间的净空，检查框架方正与支承稳定。")
        return
    g.rect(525, y + 65, 867, 39, INK, "none")
    cols = (573, 667, 809, 961, 1090, 1270)
    for x, title in zip(cols, ("板号", "位置", "两根承接梁", "槽面朝向", "内缩", "螺钉编号")):
        g.txt(x, y + 91, title, 16, "white", 550, "middle")
    top = m.levels - 1
    for i, p in enumerate(m.panels):
        face = p["face"]
        screws = [s for s in m.fasteners if s["target"] == p["id"]]
        if face in ("top", "bottom"):
            layer = top if face == "top" else 0
            rails = [_beam_id("X", layer, k) for k in (0, 1)]
        else:
            axis = "Y" if face in ("left", "right") else "X"
            rails = [_beam_id(axis, layer, int(face in ("back", "right"))) for layer in (0, top)]
        normal = ("+" if screws[0]["sign"] > 0 else "−") + screws[0]["axis"].upper()
        values = (
            p["id"],
            FACES[face],
            " / ".join(rails),
            normal,
            num(p["inset"]),
            f"S{screws[0]['id']} – S{screws[-1]['id']}",
        )
        v = y + 104 + i * 35
        g.rect(525, v, 867, 34, PAPER if i % 2 == 0 else "#f8fafb", "none")
        for x, t in zip(cols, values):
            g.txt(x, v + 23, t, 16, ACC if x == 573 else INK, 550, "middle")
    g.note(
        525,
        y + 140 + 35 * len(m.panels),
        "沿槽面外法线识别安装侧。各板四边按表中内缩值定位，先松装，再均匀紧固。",
    )


def _map(m):
    g = Sheet(m, "I03", "节点与安装面索引")
    y = _nodes(g, m)
    g.line(48, y, 1392, y, LINE)
    _panel_net(g, m, y)
    return g


def pages(m) -> list[Sheet]:
    """返回未标页码的两张安装图，交由组装图册统一编页。"""
    return [_skeleton(m), _map(m)]
