"""A3 横式图册，可独立查看的 SVG 和浏览器打印版。"""

from html import escape
from collections import Counter
from base64 import b64encode
import re
import os
from pathlib import Path
import subprocess
import shutil
import tempfile
from model import num as n, JOINTS, FACES
from mechanics import LABELS

INK = "#112f40"
MUTED = "#4c6671"
LINE = "#b8cbd0"
PAPER = "#f0f5f6"
ACC = "#00766e"
HOT = "#bf481b"
AL = "#dce6ea"


def mm(values):
    return " × ".join(n(v) for v in values)


class Sheet:
    def __init__(self, m, code, title):
        self.m = m
        self.code = code
        self.body = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 1440 1018">',
            '<style>text{font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",Arial,sans-serif;font-variant-numeric:tabular-nums}</style>',
        ]
        self.rect(0, 0, 1440, 1018, "#fff", "none")
        self.rect(48, 43, 10, 50, ACC, "none")
        role = getattr(m, "recipient", "")
        label = "ALU FRAME     /     " + code
        if role:
            label += f"     /     {role}     /     {m.issue}"
        self.txt(78, 58, label, 16, ACC, 700)
        self.txt(78, 96, title, 31, INK, 700)
        self.txt(1390, 62, m.name, 22, INK, 600, "end")
        self.txt(
            1390,
            94,
            "板材开料与钻孔    /    按成品尺寸交付"
            if role == "板材厂商"
            else (
                f"{m.section['name']}    /    槽喉 {n(m.kit[0])} mm"
                if role == "铝型材厂商"
                else f"{m.profile}    /    {mm([m.w, m.d, m.h])} mm    /    框架尺寸"
            ),
            16,
            MUTED,
            400,
            "end",
        )
        self.line(48, 119, 1392, 119, INK, 2)
        self.line(48, 948, 1392, 948, INK, 2)
        self.txt(48, 982, "设计复核版   /   单位 mm   /   按标注取值，勿量图", 16, MUTED)
        self.txt(
            1390,
            982,
            "外轮廓与孔为成品边界    /    不含刀具补偿"
            if role == "板材厂商"
            else "截面改编自 FreeCAD-library    ·    "
            + m.section["source"]["author"]
            + "    ·    CC BY 3.0",
            15,
            MUTED,
            400,
            "end",
        )

    def txt(self, x, y, t, size=18, c=INK, weight=400, anchor="start", rot=0):
        self.body.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{c}" font-size="{size}" font-weight="{weight}" transform="rotate({rot} {x} {y})">{escape(str(t))}</text>'
        )

    def line(self, x, y, u, v, c=INK, t=1.5, dash=""):
        self.body.append(
            f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{c}" stroke-width="{t}" stroke-dasharray="{dash or "none"}"/>'
        )

    def rect(self, x, y, w, h, fill="none", stroke=INK, t=1.3):
        self.body.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{t}"/>'
        )

    def dot(self, x, y, r, fill="white", stroke=INK, t=1.6):
        self.body.append(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{t}"/>'
        )

    def polygon(self, pts, fill, stroke=INK):
        self.body.append(
            '<polygon points="'
            + " ".join(f"{n(x)},{n(y)}" for x, y in pts)
            + f'" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
        )

    def dim(self, a, b, y, off, label, vertical=False):
        # 局部横轴，可转换为自下向上的竖轴
        if vertical:
            self.body.append('<g transform="rotate(-90)">')
            a, b = -b, -a
        z = y + off
        s = 1 if off > 0 else -1
        for x in (a, b):
            self.line(x, y + 3 * s, x, z + 6 * s, ACC, 1)
            self.line(x - 4, z + 4, x + 4, z - 4, ACC, 1.6)
        self.line(a - 3, z, b + 3, z, ACC, 1)
        self.txt((a + b) / 2, z - 6, label, 17, ACC, 550, "middle")
        if vertical:
            self.body.append("</g>")

    def label(self, x, y, t):
        self.txt(x, y, t, 21, INK, 650)

    def note(self, x, y, t):
        self.txt(x, y, t, 17, MUTED)

    def image(self, x, y, w, data):
        self.body.append(
            f'<image x="{x}" y="{y}" width="{w}" height="{w}" href="data:image/png;base64,{data}"/>'
        )

    def section(self, cx, cy, size):
        m = self.m
        for i, ring in enumerate([m.section["outer"]] + m.section["holes"]):
            self.polygon(
                [(cx + x * size / m.s, cy - y * size / m.s) for x, y in ring], AL if not i else "white"
            )
        self.line(cx - size * 0.56, cy, cx + size * 0.56, cy, ACC, 1, "10 4 2 4")
        self.line(cx, cy - size * 0.56, cx, cy + size * 0.56, ACC, 1, "10 4 2 4")

    def done(self, no, total):
        self.txt(710, 982, f"{no:02d}   /   {total:02d}", 16, INK, 600, "middle")
        return "\n".join(self.body) + "\n</svg>"


def elevation(g, x, y, w, h, axis):
    m = g.m
    a, b = {"X": (m.w, m.h), "Y": (m.d, m.h), "T": (m.w, m.d)}[axis]
    k = min((w - 116) / a, (h - 92) / b)
    left = (w - k * a) / 2 + x
    t = y + (h - k * b) / 2 + 5
    U, V, r = a * k, b * k, m.s * k

    def bar(u, v, ww, hh, vertical=False):
        g.rect(left + u, t + v, ww, hh, AL, INK, 1.35)
        if vertical:
            g.line(left + u + ww / 2, t + v, left + u + ww / 2, t + v + hh, MUTED, 1)
        else:
            g.line(left + u, t + v + hh / 2, left + u + ww, t + v + hh / 2, MUTED, 1)

    if axis == "T":
        for i, u in enumerate([0, U - r]):
            bar(u, r, r, V - 2 * r, True)
            for j, v in enumerate([V - r, 0]):
                g.rect(left + u, t + v, r, r, INK, INK)
                g.txt(
                    left + u + r / 2,
                    t + v + (-8 if j else r + 19),
                    f"P0{1 + i + 2 * j}",
                    15,
                    MUTED,
                    600,
                    "middle",
                )
        for v in [0, V - r]:
            bar(r, v, U - 2 * r, r)
        g.txt(left + U / 2, t + V - 12 - r, "前侧   /   −Y", 15, MUTED, 400, "middle")
    else:
        for u in [0, U - r]:
            bar(u, 0, r, V, True)
        for j, z in enumerate(m.zs):
            v = V - z * k
            bar(r, v - r / 2, U - 2 * r, r)
            if k * a > 140 and V / m.levels > 42:
                g.txt(
                    left + U / 2,
                    t + v + (r / 2 + 18 if j else -r / 2 - 7),
                    f"{axis}{j * 2 + 1 + (axis == 'Y'):02d}",
                    15,
                    INK,
                    600,
                    "middle",
                )
    g.dim(left, left + U, t, -30, n(a))
    g.dim(t, t + V, left, -30, n(b), True)


def overview(m, image, bounds):
    g = Sheet(m, "A01", "总装与定位")
    g.label(48, 160, "01   正视   /   XZ")
    g.label(717, 160, "02   右视   /   YZ")
    g.label(48, 558, "03   俯视   /   XY")
    g.label(717, 558, "04   完整装配")
    g.line(48, 516, 1392, 516, LINE)
    g.line(678, 145, 678, 913, LINE)
    elevation(g, 48, 171, 592, 336, "X")
    elevation(g, 717, 171, 640, 336, "Y")
    elevation(g, 48, 584, 592, 326, "T")
    g.image(709, 578, 345, image)
    g.txt(1078, 628, m.section["name"], 17, ACC, 650)
    g.note(1078, 668, f"{len(m.members)} 根型材    {len(m.panels)} 块板")
    g.note(1078, 709, f"X 向    {JOINTS[m.joints['x']]}")
    g.note(1078, 746, f"Y 向    {JOINTS[m.joints['y']]}")
    g.note(1078, 798, "含板材与螺钉的总外廓")
    g.txt(1078, 835, mm(bounds), 19, INK, 650)
    g.note(1078, 886, "三张投影图仅显示骨架。")
    return g


def members(m):
    g = Sheet(m, "M01", "型材下料与孔位")
    g.label(48, 165, "01   端面截面")
    g.section(244, 367, 272)
    g.dim(108, 380, 503, 35, str(m.s))
    g.note(48, 592, f"槽喉 {m.kit[0]}    /    唇厚 {m.kit[1]}    /    芯孔 Ø{m.tap[2]}")
    g.note(48, 625, f"详见 dxf/{m.profile}.dxf，原点为截面中心。")
    g.line(455, 145, 455, 654, LINE)
    g.label(493, 165, "02   单件加工   /   全部两端直切 90°")
    mt, pitch, pilot, clear, dep, L, tw, od = m.tap
    for i, axis in enumerate("zxy"):
        y = 241 + 157 * i
        subset = [a for a in m.members if a["axis"] == axis]
        length = subset[0]["length"]
        g.txt(493, y + 5, subset[0]["id"] + " – " + subset[-1]["id"], 18, INK, 650)
        g.note(493, y + 37, f"共 {len(subset)} 件")
        x = 686
        w = 646
        g.rect(x, y, w, 38, AL)
        g.line(x - 10, y + 19, x + w + 10, y + 19, ACC, 1, "14 4 2 4")
        g.dim(x, x + w, y, -24, n(length))
        note = "端面去毛刺，保留原槽和中心孔。"
        if axis == "z" and m.drill:
            for z in m.zs:
                u = x + z / length * w
                g.dot(u, y + 19, 5, "white", HOT)
                g.line(u, y + 6, u, y + 32, HOT, 1)
            note = f"从柱底沿 +Z 定位   /   {m.drill.upper()} 向 Ø{clear} 贯通，横向居中 {n(m.s / 2)}"
        if axis == m.drill:
            for u in [x, x + w - 35]:
                g.rect(u, y + 12, 35, 14, "#fae4d8", HOT)
            note = f"两端芯孔攻 M{mt} × {pitch}，每端有效牙深 ≥ {dep}，先验底孔 Ø{pilot}。"
        g.note(686, y + 69, note)
    g.line(48, 670, 1392, 670, LINE)
    g.label(48, 716, "03   柱底为 Z 零点   /   梁中心标高")
    step = 1320 / m.levels
    for i, z in enumerate(m.zs):
        x = 50 + step * i
        g.rect(x, 748, step - 12, 87, PAPER, "none")
        g.note(x + 16, 777, f"第 {i + 1:02d} 层")
        g.txt(x + 16, 814, n(z), 23, ACC, 600)
    if m.drill:
        g.note(
            48,
            881,
            f"四柱各钻 {m.levels} 处。保持钻头与 {m.drill.upper()} 轴平行，逐层从同一基准定位。穿槽处先做样件，核实垫圈支承。",
        )
    else:
        g.note(48, 881, "全框使用预装滑块与角件，无需穿柱或端攻。")
    g.note(
        48,
        915,
        "型材长度为成品长，不含锯缝。侧视图沿长度方向示意，钻孔和攻丝按数值加工。公差、配合等级与表面处理须另行确认。",
    )
    return g


def joints(m):
    g = Sheet(m, "M02", "梁柱连接详图")
    g.line(715, 149, 715, 840, LINE)
    for i, axis in enumerate("xy"):
        x = 48 + i * 700
        typ = m.joints[axis]
        g.label(x, 169, axis.upper() + " 向   /   " + JOINTS[typ])
        if typ == "tap":
            mt, p, pilot, d, h, L, tw, od = m.tap
            k = 6.3
            a, b = x + 155, 353
            w = m.s * k
            g.rect(a, b - w / 2, w, w, AL)
            g.rect(a + w, b - w / 2, 250, w, "#edf2f3")
            g.rect(a, b - d * k / 2, w, d * k, "white")
            g.rect(a + w, b - pilot * k / 2, 250, pilot * k, "white")
            g.rect(a - tw * k, b - od * k / 2, tw * k, od * k, MUTED)
            g.rect(a - tw * k, b - pilot * k / 2, L * k, pilot * k, INK)
            g.rect(a - tw * k - mt * k, b - mt * k * 0.8, mt * k, mt * k * 1.6, INK)
            g.rect(a + w, b - mt * k / 2, h * k, mt * k, "none", HOT, 2)
            g.line(x + 32, b, a + w + 269, b, ACC, 1, "9 3 2 3")
            g.dim(a, a + w, b - w / 2, -26, n(m.s))
            g.dim(a + w, a + w + h * k, b + mt * k / 2, 42, "≥ " + n(h))
            g.txt(a + w / 2, b + w / 2 + 32, "立柱", 16, INK, 600, "middle")
            g.txt(a + w + 130, b + w / 2 + 32, "梁端", 16, INK, 600, "middle")
            lines = [
                f"沿柱孔中心剖切，槽腔省略。通孔 Ø{d}。",
                f"芯孔 Ø{pilot}，两端攻 M{mt} × {p}，有效深 ≥ {h}。",
                f"内六角 M{mt} × {L}，平垫 Ø{od} × {tw}，旋入 {n(L - m.s - tw)}。",
                "先穿平垫，再从柱外侧贯穿，拧入梁端。",
                "三维图保留芯孔和简化光杆，螺纹以本页为准。",
            ]
        else:
            slot, lip, nw, nt, mt, leg, b, t, q, tw, od, reach = m.kit
            k = 259 / leg
            a = x + 130
            z = 478
            g.polygon(
                [
                    (a + u * k, z - v * k)
                    for u, v in [(0, 0), (leg, 0), (leg, t), (t, t), (t, leg), (0, leg)]
                ],
                AL,
            )
            if typ == "gusset":
                g.polygon(
                    [(a + u * k, z - v * k) for u, v in [(t, t), (leg - 1, t), (t, leg - 1)]],
                    "#cae5df",
                    ACC,
                )
            g.rect(a + q * k - (mt + 0.6) * k / 2, z - t * k, (mt + 0.6) * k, t * k, "white", HOT)
            g.rect(a, z - q * k - (mt + 0.6) * k / 2, t * k, (mt + 0.6) * k, "white", HOT)
            g.dim(a, a + 259, z, 66, n(leg))
            g.dim(z - 259, z, a, -62, n(leg), True)
            g.dim(a, a + q * k, z, 30, n(q))
            g.dim(z - q * k, z, a, -26, n(q), True)
            bx = x + 457
            bw = b * k * 0.72
            g.rect(bx, z - 259, bw, 259, PAPER)
            g.dot(bx + bw / 2, z - q * k, (mt + 0.6) * k * 0.36, "white", HOT)
            g.line(bx + bw / 2, z + 6, bx + bw / 2, z - 266, ACC, 1, "8 4")
            g.dim(bx, bx + bw, z, 34, n(b))
            if typ == "gusset":
                rib = min(t, b / 2 - od / 2 - 0.5)
                kind = f"单侧肋厚 {n(rib)}，肋斜边端点距腿端 1。"
            else:
                kind = "双直角平腿，内侧无加强肋。"
            lines = [
                f"两腿 {leg} × {leg}，宽 {b}，厚 {t}。{kind}",
                f"各腿 1 × Ø{n(mt + 0.6)} 贯通，距外角 {q}，宽向居中。",
                f"每件配 2 套 M{mt} × {n(t + tw + reach)} 内六角、Ø{od} × {tw} 平垫。",
                f"预装滑块 {mt * 2 + 4} × {nw} × {nt}，中心 M{mt}，长边沿槽。",
                "底框角件朝上，其余层朝下。一腿接柱，一腿接梁。",
            ]
        for j, t in enumerate(lines):
            g.txt(x, 601 + 46 * j, t, 16.3, MUTED)
    g.line(48, 842, 1392, 842, LINE)
    g.note(
        48,
        880,
        "螺钉长度为头下理论值。非标长度需定制或修短，逐一核实啮合长度、工具空间和槽底余量。角件可按图定制或选配等效件。",
    )
    g.note(
        48,
        915,
        "图示为装配与定位要求。连接强度、角件材料、圆角、工艺公差与扭矩需结合实物和供应商资料确认。",
    )
    return g


def panel(m, p, *, fabrication=False):
    code = p["id"]
    w, h, t = p["width"], p["height"], p["thickness"]
    g = Sheet(m, code, FACES[p["face"]] + "加工图    /    " + p["label"])
    g.label(48, 169, code + "   /   " + mm([w, h, t]) + "    ·    1 件")
    g.txt(1390, 169, f"{len(p['holes'])} × Ø{n(p['diameter'])}   贯通", 21, HOT, 600, "end")
    k = min(1120 / w, 410 / h)
    x = 720 - w * k / 2
    y = 427 - h * k / 2
    g.rect(x, y, w * k, h * k, PAPER)
    g.dim(x, x + w * k, y, -32, n(w))
    g.dim(y, y + h * k, x, -42, n(h), True)
    for u, v in p["holes"]:
        cx = x + u * k
        cy = y + (h - v) * k
        g.dot(cx, cy, max(2, p["diameter"] * k / 2), "white", HOT)
        g.line(cx - 9, cy, cx + 9, cy, HOT, 1)
        g.line(cx, cy - 9, cx, cy + 9, HOT, 1)
    us = sorted(set(pt[0] for pt in p["holes"]))
    vs = sorted(set(pt[1] for pt in p["holes"]))
    if (us[1] - us[0]) * k > 85:
        for u in us:
            g.txt(x + u * k, y + h * k + 26, n(u), 15, ACC, 600, "middle")
    g.line(48, 686, 1392, 686, LINE)
    g.label(48, 728, "孔心坐标    /    板左下角为 (0, 0)")
    u, v = ("U", "V") if fabrication else p["axes"].upper()
    g.note(
        48,
        771,
        f"向右 +{u}    首孔 {n(us[0])}，末孔 {n(us[-1])}，共 {len(us)} 列等距，列距 {n((us[-1] - us[0]) / (len(us) - 1))}。",
    )
    if fabrication:
        g.note(
            48,
            809,
            f"向上 +V    两排孔心分别为 {n(vs[0])}、{n(vs[1])}。每排 {len(us)} 孔，垂直贯穿板厚，不沉孔。",
        )
        g.note(
            48,
            847,
            f"孔位表见清单的“逐孔坐标”页。dxf/{code}.dxf 按 1∶1 输出，左下为基准，轮廓与孔分层。",
        )
        g.note(
            48,
            885,
            "按图号贴签，保护板面。清除毛刺，检查缺口、裂纹和划伤。孔径、孔位及成品公差须在投产前确认。",
        )
        g.txt(
            48,
            922,
            "孔心距按成品取值。开料前复核边距、热胀间隙及饰面方向。更改孔型或材料需重新确认图纸。",
            16,
            HOT,
            500,
        )
        return g
    g.note(
        48,
        809,
        f"向上 +{v}    两排分别为 {n(vs[0])}、{n(vs[1])}。板边相对框架每边内缩 {n(p['inset'])}。",
    )
    g.note(
        48,
        847,
        f"孔坐标见 machining.csv，轮廓与孔见 dxf/{code}.dxf。按全局轴向定位，注意外侧观看时的镜像。",
    )
    f = next(t for t in m.fasteners if t["target"] == code)
    g.note(
        48,
        885,
        f"外贴穿板安装    /    每孔 M{f['m']} × {n(f['length'])}，平垫 {f['washer']}，预装滑块 1 件。",
    )
    g.txt(
        48,
        922,
        "开料前按材料、温差与边距确认孔隙和夹紧力。塑料板需验算热位移和开裂风险，必要时改用长圆孔或浮动安装。",
        16,
        HOT,
        500,
    )
    return g


def stockpage(m, bars, stock, subset, index, *, supplier=False):
    g = Sheet(m, f"C{index:02d}", "锯切排料")
    lengths = {a["id"]: a["length"] for a in m.members}
    g.label(
        48,
        172,
        f"{len(bars)} 根原料   /   每根 {n(stock['length'])}   /   单端修边 {n(stock['trim'])}   /   每刀锯缝 {n(stock['kerf'])}",
    )
    for row, (i, bar) in enumerate(subset):
        y = 222 + row * 116
        scale = 1310 / stock["length"]
        g.txt(48, y, f"原料 {i:02d}", 18, INK, 600)
        g.txt(1390, y, f"余料 {n(bar['left'])}", 17, ACC, 600, "end")
        g.rect(48, y + 15, 1310, 40, PAPER, LINE)
        x = 48 + stock["trim"] * scale
        for j, key in enumerate(bar["pieces"]):
            w = lengths[key] * scale
            g.rect(x, y + 15, w, 40, ACC if j % 2 == 0 else INK, "white")
            if w > 46:
                g.txt(x + w / 2, y + 42, key, 16, "white", 600, "middle")
            x += w + stock["kerf"] * scale
        items = Counter((u[0], lengths[u]) for u in bar["pieces"])
        g.note(
            48, y + 82, "      /      ".join(f"{a}   {n(b)} × {qty}" for (a, b), qty in items.items())
        )
    if len(subset) <= 3 and index == 1 and supplier:
        g.line(48, 565, 1392, 565, LINE)
        g.label(48, 612, "下料核对   /   总数与损耗")
        net = sum(lengths.values())
        kerf = len(m.members) * stock["kerf"]
        trim = len(bars) * 2 * stock["trim"]
        left = sum(b["left"] for b in bars)
        for j, (a, b) in enumerate(
            [("成品净长", net), ("锯缝合计", kerf), ("两端修边合计", trim), ("可用余料", left)]
        ):
            x = 48 + 338 * j
            g.rect(x, 642, 320, 102, PAPER, "none")
            g.note(x + 18, 677, a)
            g.txt(x + 18, 719, n(b) + " mm", 24, ACC, 650)
        g.note(
            48,
            800,
            "先核对实际锯路与端部损伤，修边量须覆盖端部切耗。若原料长度、刀缝或夹持余量不同，应调整排料。",
        )
        g.note(
            48, 844, "原料排程只作备料参考。按清单中的成品长度和数量交付，成品尺寸不另加锯缝或修边量。"
        )
    if len(subset) <= 3 and index == 1 and not supplier:
        g.line(48, 565, 1392, 565, LINE)
        g.label(48, 612, "主材与五金数量   /   详见 bom.csv")
        cuts = Counter((a["axis"].upper(), a["length"]) for a in m.members)
        items = [
            (f"{axis} 向 {m.profile} × {n(length)}", str(qty) + " 根")
            for (axis, length), qty in cuts.items()
        ]
        items.extend(
            [
                (
                    FACES[p["face"]]
                    + " · "
                    + p["label"]
                    + "  "
                    + mm([p["width"], p["height"], p["thickness"]]),
                    "1 块",
                )
                for p in m.panels
            ]
        )
        hardware = Counter()
        for a in m.brackets:
            hardware[JOINTS[a["type"]]] += 1
        for f in m.fasteners:
            hardware[f"内六角螺钉  M{f['m']} × {n(f['length'])}"] += 1
        hardware["加大平垫"] = len(m.fasteners)
        hardware["预装滑块"] = sum(f["nut"] for f in m.fasteners)
        for k, rows in enumerate(
            [items, [(label, str(qty) + " 件") for label, qty in hardware.items()]]
        ):
            x = 48 + 688 * k
            for j, (label, qty) in enumerate(rows[:8]):
                y = 632 + 31 * j
                g.rect(x, y, 651, 30, PAPER if j % 2 == 0 else "#fafcfc", "none")
                g.txt(x + 14, y + 22, label if len(rows) <= 8 or j != 7 else "其余规格见物料表", 16)
                g.txt(x + 632, y + 22, qty if len(rows) <= 8 or j != 7 else "…", 16, ACC, 600, "end")
    g.note(
        48,
        925,
        "按长件优先试排，每件扣一次锯缝。详见加工清单的“锯切顺序”页。"
        if supplier
        else "按长件优先试排，每件扣一次锯缝。先检查原料直线度及两端缺陷，再按 cuts.csv 核对编号和切割次序。",
    )
    return g


def wrapped(text):
    line = ""
    for token in re.findall(r"[A-Za-z0-9]+(?:[.][0-9]+)?|.", text):
        if len(line) + len(token) > 33 and token not in "。，、！；":
            yield line
            line = ""
        line += token
    if line:
        yield line


def assembly(m, steps, *, installation=False):
    g = Sheet(m, "I01", "安装顺序与检查")
    for i, (head, detail) in enumerate(steps):
        x, y = 48 + (i % 2) * 686, 161 + int(i / 2) * 187
        g.rect(x, y, 44, 38, ACC, "none")
        g.txt(x + 22, y + 26, f"{i + 1:02d}", 18, "white", 650, "middle")
        g.label(x + 61, y + 27, head)
        for j, line in enumerate(wrapped(detail)):
            g.txt(x, y + 78 + 31 * j, line, 17, MUTED)
    g.note(
        48,
        924,
        "逐件滑块位置见组装清单的“紧固点”页。按同一版本的安装说明试装，承载与支承复核前禁止加载。"
        if installation
        else "逐件滑块位置见 fasteners.csv，配件总数见 bom.csv。详读 assembly.md 后试装，不得凭静载初算直接投入使用。",
    )
    return g


def loadpage(m):
    r = m.mechanical
    g = Sheet(m, "S01", "竖向静载初算    /    " + LABELS[r["status"]])
    load, sec, weight = r["load"], r["section"], r["mass"]
    c, j = r["column"], r["joint"]
    case = "均布" if load["case"] == "uniform" else "跨中集中"
    g.label(
        48,
        169,
        f"顶层外载 {n(load['payload_kg'])} kg   /   {case}   /   单根主梁分担 {load['share']:.0%}   /   作用放大系数 {n(load['factor'])}",
    )
    g.note(
        48,
        215,
        f"截面面积 {sec['area_mm2']:.2f} mm²    ·    最小惯性矩 {sec['ix_mm4']:.1f} mm⁴    ·    E = {n(load['E_MPa'])} MPa    ·    型材 {weight['profiles_kg']:.2f} kg    ·    板件 {weight['panels_kg']:.2f} kg",
    )
    xs = [66, 224, 405, 624, 801, 1002, 1182]
    g.rect(48, 255, 1344, 58, INK, "none")
    for x, t in zip(
        xs, ["简支梁", "净跨", "端反力 N", "弯矩 N·m", "应力 MPa", "挠度 mm", "挠度限值 mm"]
    ):
        g.txt(x, 291, t, 17, "white", 600)
    for i, (name, b) in enumerate([("X 主梁", r["beam"]), ("Y 边梁", r["edge"])]):
        y = 313 + i * 65
        g.rect(48, y, 1344, 65, PAPER if i == 0 else "#f8fafb", "none")
        for x, t in zip(
            xs,
            [
                name,
                n(b["span_mm"]),
                f"{b['reaction_N']:.2f}",
                f"{b['moment_Nmm'] / 1000:.2f}",
                f"{b['stress_MPa']:.2f}",
                f"{b['deflection_mm']:.3f}",
                f"{b['limit_mm']:.3f}",
            ],
        ):
            g.txt(x, y + 42, t, 20, INK, 550)
    g.note(
        48,
        485,
        f"挠度按使用荷载计算，限值 L/{n(load['deflection_ratio'])}。内力和接头剪力按放大荷载计算。型材自重取理论截面，未计五金。",
    )
    g.label(48, 550, "柱压与节点")
    g.note(
        48,
        595,
        f"最大柱轴力 {c['axial_N']:.1f} N，轴压应力 {c['stress_MPa']:.2f} MPa。K = {n(load['k'])}，理想欧拉临界力 {c['euler_N']:.1f} N，轴力占比 {c['euler_ratio']:.2%}。",
    )
    g.note(
        48,
        633,
        f"单个梁端所需竖向承载力 {j['demand_N']:.1f} N。采用各类接头中最低许用值核对。详见 mechanics.md。",
    )
    g.line(48, 675, 1392, 675, LINE)
    g.label(48, 720, "复核事项")
    items = r["warnings"] or ["所列简化验算满足设定条件，仍需核对下列项目。"]
    for i, t in enumerate(items):
        g.txt(48 + i % 2 * 672, 765 + i // 2 * 32, t, 16.5, HOT, 550)
    g.note(
        48,
        889,
        "假定柱无侧移、中心受压，梁端简支。侧向稳定、抗倾覆、锚固、板件弯曲、开孔、连接滑移和螺纹拔出需另行验算。",
    )
    g.note(48, 922, "本页不构成承载认证。采购前按实物截面、合金状态与连接测试数据复算。")
    return g


def write(folder, m, bounds, steps, bars, stock):
    image = b64encode((folder / "preview.png").read_bytes()).decode()
    pages = [overview(m, image, bounds), members(m), joints(m)]
    pages += [panel(m, p) for p in m.panels]
    for start in range(0, len(bars), 6):
        pages.append(
            stockpage(m, bars, stock, list(enumerate(bars, 1))[start : start + 6], start // 6 + 1)
        )
    pages.extend([assembly(m, steps), loadpage(m)])
    book(folder, pages, "铝型材设计图册", individual=True)


def book(folder, pages, title, *, individual=False):
    out = folder / "drawings"
    if individual:
        out.mkdir()
    html = [
        f'<!doctype html><html lang="zh"><meta charset="utf-8"><title>{escape(title)}</title>',
        "<style>@page{size:420mm 297mm;margin:0}body{margin:0;background:#e4e9ed}svg{display:block;width:100%;height:auto;margin:10px 0;break-after:page}svg:last-child{break-after:auto}@media print{svg{height:296.8mm;width:419.8mm;margin:0}}</style><body>",
    ]
    for i, g in enumerate(pages, 1):
        svg = g.done(i, len(pages))
        if individual:
            (out / (g.code + ".svg")).write_text(svg, encoding="utf8")
        html.append(svg)
    (folder / "book.html").write_text("\n".join(html) + "</body></html>", encoding="utf8")


def print_pdf(folder):
    browser = next(
        (
            str(exe)
            for exe in [
                os.getenv("CHROME_BIN"),
                "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                shutil.which("google-chrome"),
                shutil.which("chromium"),
                shutil.which("chromium-browser"),
            ]
            if exe and Path(exe).is_file()
        ),
        None,
    )
    if not browser:
        return False
    with tempfile.TemporaryDirectory() as cache:
        cmd = [
            browser,
            "--headless",
            "--disable-gpu",
            "--disable-background-networking",
            "--no-first-run",
            "--no-default-browser-check",
            "--no-pdf-header-footer",
            "--user-data-dir=" + cache,
            "--print-to-pdf=" + str(folder.resolve() / "book.pdf"),
            (folder / "book.html").resolve().as_uri(),
        ]
        try:
            r = subprocess.run(cmd, capture_output=True, timeout=60)
            return r.returncode == 0 and (folder / "book.pdf").is_file()
        except (subprocess.TimeoutExpired, OSError):
            return False
