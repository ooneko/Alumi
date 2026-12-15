"""Manufacturing and assembly documents for the angle and tapped versions of the Alumi desk."""

from concurrent.futures import ThreadPoolExecutor
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "scripts"))
import workbook  # noqa: E402
from sheets import ACC, INK, HOT, MUTED, AL, LINE, Sheet, book, print_pdf  # noqa: E402
from delivery import table  # noqa: E402

VERSIONS = {"angle": ("AD-1200-A2", "角码版"), "tap": ("AD-1200-T2", "攻丝版")}
PROFILE = json.loads((ROOT / "assets" / "profiles" / "E4040.json").read_text(encoding="utf8"))
WOOD = "#f4d5a8"
STEEL = "#48667a"
POSTS = [
    ("P01", "左前", 20, 20, "X01", "Y01"),
    ("P02", "右前", 1140, 20, "X01", "Y02"),
    ("P03", "左后", 20, 540, "X02", "Y01"),
    ("P04", "右后", 1140, 540, "X02", "Y02"),
]
CUT_HEAD = ["编号", "部位", "截面", "长度 mm", "根数", "净长 mm", "加工要求"]
BOM_HEAD = ["部位", "品名", "规格 mm", "数量", "单位", "装配说明"]
BOARD_HEAD = ["编号", "材质", "长 mm", "宽 mm", "厚 mm", "件数", "加工要求"]
WIDTH, DEPTH, THICK = 1200, 600, 24


def cuts(variant):
    return [
        [
            "P01 – P04",
            "四根立柱",
            "E4040",
            726,
            4,
            2904,
            "X 向钻孔，外侧沉孔" if variant == "tap" else "直切、端面去毛刺",
        ],
        [
            "X01、X02",
            "前、后梁",
            "E4040",
            1080,
            2,
            2160,
            "端攻及桌面横孔，详见 E02" if variant == "tap" else "直切、端面去毛刺",
        ],
        [
            "Y01、Y02",
            "左、右梁",
            "E4040",
            480,
            2,
            960,
            "两端开工具窗，详见 E03" if variant == "tap" else "直切、端面去毛刺",
        ],
    ]


class Page(Sheet):
    def __init__(self, v, role, code, title):
        self.code = code
        issue, label = VERSIONS[v]
        self.body = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 1440 1018">',
            '<style>text{font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",Arial,sans-serif;font-variant-numeric:tabular-nums}</style>',
        ]
        self.rect(0, 0, 1440, 1018, "white", "none")
        self.rect(48, 42, 10, 53, ACC, "none")
        self.txt(
            78,
            59,
            f"Alumi     /     书桌    ·    {label}     /     {role}      /      {code}",
            16,
            ACC,
            650,
        )
        self.txt(78, 96, title, 30, INK, 700)
        self.txt(1392, 61, issue, 22, INK, 700, "end")
        self.txt(
            1392,
            95,
            {
                "组装": "1200 × 600 × 750    /    成品外廓",
                "型材厂商": "E4040    /    轻型 I 槽 8",
                "板材厂商": "桦木多层板    /    封边后成品尺寸",
            }[role],
            17,
            MUTED,
            500,
            "end",
        )
        for y in (119, 948):
            self.line(48, y, 1392, y, INK, 2)
        self.txt(48, 982, "试装复核稿    /    单位 mm    /    按标注取值，勿量图", 16, MUTED)
        self.txt(1392, 982, "加工前确认材料、公差与实购五金，先做首件试配", 16, MUTED, 400, "end")

    def warn(self, txt):
        self.rect(48, 875, 1344, 52, "#fff4eb", "none")
        self.txt(63, 908, txt, 17, HOT, 600)

    def lines(self, x, y, lines, dy=37):
        for i, t in enumerate(lines):
            self.note(x, y + i * dy, t)


def stock(v):
    g = Page(v, "型材厂商", "E01", "铝型材成品清单")
    g.label(48, 169, "40 × 40    /    8 根    /    成品净长 6024 mm")
    g.note(48, 213, "采用同一 4040 轻型 I 槽 8 截面。两端垂直切断，表内不含锯缝和原料修边。")
    table(g, 242, CUT_HEAD, [200, 168, 170, 160, 120, 175, 351], cuts(v), 48)
    g.label(48, 490, "截面核对")
    size = 261
    for j, loop in enumerate([PROFILE["outer"]] + PROFILE["holes"]):
        g.polygon(
            [(253 + x * size / 40, 656 - y * size / 40) for x, y in loop], AL if not j else "white", INK
        )
    g.dim(253 - size / 2, 253 + size / 2, 656 + size / 2, 36, "40")
    g.line(454, 476, 454, 843, LINE)
    g.label(487, 490, "首件与交付")
    g.lines(
        487,
        544,
        [
            "按实际截面核对槽喉 8、中心孔 Ø6.8、壁厚及紧固件配合，几何轮廓见随附 DXF。",
            "截面图用于确认采购型号，来源及许可见随包说明。请确认合金、表面处理和公差。",
            "立柱和梁端切口修平并去毛刺，清屑后按编号分组，保护槽口和端面。",
            "同一标高有两个连接面，先试拼一角，核对垂直度、紧固工具和槽内配件净空。",
            "五金按单独清单询价，实际规格及套数以首件匹配为准。",
        ],
        56,
    )
    g.warn(
        "每柱仅钻一处 X 向通孔。Y 梁端工具窗为本例自选设计，须先核实五金及开窗削弱，试切通过后再加工。"
        if v == "tap"
        else "本版全部型材保持原槽和原芯孔，不钻孔、不攻丝。角码按图核配，切勿混入攻丝版零件。"
    )
    return g


def general(v):
    g = Page(v, "组装", "A01", "总装定位与杆件编号")
    g.label(48, 164, "01   俯视    /    桌板以虚线示意")
    k = 0.596
    x, y = 113, 598

    def point(a, b):
        return x + k * a, y - k * b

    def rect(a, b, w, h, fill):
        g.rect(*point(a, b + h), k * w, k * h, fill)

    g.body.append(
        f'<rect x="{x - 20 * k}" y="{y - 580 * k}" width="{1200 * k}" height="{600 * k}" fill="#fff9f0" stroke="{HOT}" stroke-width="1.6" stroke-dasharray="8 4"/>'
    )
    for a, uid in ((0, "Y01"), (1120, "Y02")):
        rect(a, 40, 40, 480, AL)
        g.txt(*point(a + 28, 280), uid, 15, INK, 650, "middle", -90)
    for b, uid in ((0, "X01"), (520, "X02")):
        rect(40, b, 1080, 40, AL)
        g.txt(*point(580, b + 10), uid, 15, INK, 650, "middle")
    for uid, label, a, b, _, _ in POSTS:
        rect(a - 20, b - 20, 40, 40, ACC)
        g.txt(
            *point(a + (44 if a == 20 else -44), b + (48 if b == 20 else -62)),
            uid + "  " + label,
            15,
            ACC,
            600,
            "start" if a == 20 else "end",
        )
    g.dim(x, x + 1160 * k, y - 560 * k, -38, "1160")
    g.dim(y - 560 * k, y, x, -38, "560", True)
    g.txt(*point(580, 300), "骨架   1160 × 560", 20, INK, 600, "middle")
    g.txt(*point(580, 237), "桌板四边各外伸 20", 17, HOT, 550, "middle")
    g.txt(*point(580, -72), "正前方   /   X 向右   ·   Y 向后   ·   Z 向上", 17, MUTED, 550, "middle")
    g.label(866, 164, "02   正视    /    桌面离地 750")
    k2 = 0.371
    x2 = 928
    g.rect(x2, y - 750 * k2, 1200 * k2, 24 * k2, WOOD)
    g.rect(x2 + 60 * k2, y - 726 * k2, 1080 * k2, 40 * k2, AL)
    for left in (20, 1140):
        g.rect(x2 + left * k2, y - 726 * k2, 40 * k2, 726 * k2, AL)
        g.line(x2 + (left + 20) * k2, y - 726 * k2, x2 + (left + 20) * k2, y, MUTED, 1)
        if v == "angle":
            px = x2 + (60 if left == 20 else 1108) * k2
            g.rect(px, y - 686 * k2, 32 * k2, 4 * k2, "#e6945d")
            g.rect(px + (0 if left == 20 else 28 * k2), y - 682 * k2, 4 * k2, 28 * k2, "#e6945d")
    g.dim(x2, x2 + 1200 * k2, y - 750 * k2, -38, "1200")
    g.dim(y - 750 * k2, y, x2, -40, "750", True)
    g.note(931, 638, "梁顶与柱顶齐平，骨架高 726。")
    g.line(48, 681, 1392, 681, LINE)
    g.label(48, 722, "装配基准    /    原点在骨架左前下角")
    g.lines(
        48,
        765,
        [
            "立柱占四个外角，柱心 X 为 20、1140，Y 为 20、540。X 与 Y 梁分别顶在柱的相邻面，梁中心标高 706。",
            "桌板范围 X = −20 至 1180，Y = −20 至 580，Z = 726 至 750。板底安装点须换算为桌板坐标。",
        ],
    )
    g.warn("立柱通高 726，X 梁长 1080，Y 梁长 480。先松装找方，核对桌面四周外伸量，再分轮锁紧。")
    return g


# Dimensions here are finished dimensions. Keep frame and panel coordinates separate.
DESK_X = (180, 440, 720, 980)
DESK_Y = {"angle": (60, 500), "tap": (20, 540)}
MACHINE_HEAD = [
    "件号",
    "加工面",
    "起点",
    "轴向位置 mm",
    "截面定位",
    "孔径或窗口 mm",
    "入口沉孔 mm",
    "螺纹或用途",
]
BOARD = ["B01", "桦木多层板", WIDTH, DEPTH, THICK, 1, "双面无预制孔，封边后交付"]
LOC_HEAD = ["位置", "前后排", "板左起 U mm", "板前起 V mm", "参考入木 mm", "底面试配要求"]


def board_points(v):
    return [
        [
            f"T{i * 4 + j + 1:02d}",
            "前" if not i else "后",
            x + 20,
            y + 20,
            16 if v == "angle" else 18.5,
            "仅供安装方试配，板厂不预钻",
        ]
        for i, y in enumerate(DESK_Y[v])
        for j, x in enumerate(DESK_X)
    ]


def hardware(v):
    if v == "angle":
        return [
            ["骨架", "梁柱直角码", "32 × 32，宽 30，厚 4", 8, "只", "两肢均为 Ø6.6，孔心距外角 20"],
            ["桌面", "台面角码", "32 × 32，宽 30，厚 4", 8, "只", "竖肢 Ø6.6，水平肢 Ø5，不可混用"],
            ["梁柱和桌面", "内六角杯头螺钉", "M6 × 16", 24, "只", "骨架 16，台面角码 8"],
            ["梁柱和桌面", "平垫", "Ø14 × 1.5，配 M6", 24, "片", "每颗 M6 配一片"],
            ["梁柱和桌面", "槽 8 滑块螺母", "M6，16 × 12 × 5.5", 24, "只", "每颗 M6 配一只，长边沿槽"],
            ["桌面", "盘头木螺钉", "Ø4.5 × 20", 8, "只", "穿过水平肢 4，入板 16，无垫圈"],
        ]
    return [
        ["穿柱", "内六角杯头螺钉", "M8 × 40", 4, "只", "不加垫圈，拧入 X 梁端 15"],
        ["Y 梁端", "内六角杯头螺钉", "M6 × 25", 4, "只", "不加垫圈，进入柱槽 10"],
        ["梁柱", "槽 8 弹片螺母", "M6，16 × 12 × 5.5", 4, "只", "柱内侧面槽安装，长边沿 Z"],
        ["桌面", "盘头木螺钉", "Ø4.5 × 45", 8, "只", "垫片厚 1.5，穿梁 25，入板 18.5"],
        ["桌面", "平垫", "Ø13 × 1.5，配 Ø4.5", 8, "片", "置于下侧沉孔底，逐颗试装"],
    ]


def machining():
    rows = []
    for post, _, x, _, _, _ in POSTS:
        rows.append(
            [
                post,
                "左外面，沿 +X" if x == 20 else "右外面，沿 −X",
                "柱顶向下",
                20,
                "宽向居中 20，离地 706",
                9,
                "Ø15，深 15",
                "穿柱 M8，禁止 Y 向横钻",
            ]
        )
    for yb in ["Y01", "Y02"]:
        for end in ["前端", "后端"]:
            rows.append(
                [
                    yb,
                    "沿 Z 贯穿",
                    end + "向内",
                    "15 至 51",
                    "沿 X 居中，距两侧各 12",
                    "16 × 36，四角 R2",
                    "无",
                    "自选工具窗，保留端部 15，原芯 Ø6.8 作 M6 通道",
                ]
            )
    for beam in ["X01", "X02"]:
        for face in ["左端面，沿 +X", "右端面，沿 −X"]:
            rows.append(
                [beam, face, "端面中心", 0, "双向居中", "原芯 Ø6.8", "无", "M8 × 1.25 有效深 20"]
            )
        for x in DESK_X:
            rows.append(
                [beam, "下表面，沿 +Z", "左端", x - 40, "宽向居中 20", 5, "Ø16，深 15", "桌面木螺钉"]
            )
    return rows


def contact_table(v):
    rows = []
    for i, (key, side, x, y, xb, yb) in enumerate(POSTS):
        start = 2 * i + 1
        if v == "angle":
            for k, beam in enumerate([xb, yb]):
                rows.append(
                    [
                        key,
                        side,
                        f"J{start + k:02d}   {beam} 梁底 → 柱内面",
                        "梁端起 20，柱槽离地 666",
                        "32 直角码，2 套 M6 × 16",
                    ]
                )
        else:
            rows.append(
                [
                    key,
                    side,
                    f"H{start:02d}   {key} → {xb}",
                    "柱顶下 20，沿 X 穿柱",
                    "M8 × 40，入 X 梁端 15",
                ]
            )
            rows.append(
                [
                    key,
                    side,
                    f"H{start + 1:02d}   {yb} → {key}",
                    "从工具窗穿梁端芯孔",
                    "M6 × 25，入柱内侧槽 10",
                ]
            )
    return rows


def parts_index(v):
    """Match the part IDs in the companion GLB. A spring is part of its purchased nut."""
    rows = []
    for i, (post, loc, x, y, xb, yb) in enumerate(POSTS):
        if v == "angle":
            for j, beam in enumerate([xb, yb]):
                k = i * 2 + j + 1
                for a in range(2):
                    t = 2 * k - 1 + a
                    host = beam if a == 0 else post
                    rows.append([loc, f"J{k:02}", host, f"S{t:03}", f"W{t:03}", f"N{t:03}", "M6 × 16"])
        else:
            end = 2 * i + 1
            col = end + 1
            rows.extend(
                [
                    [loc, post, xb, f"H{end:02}", "无", "端攻", "M8 × 40"],
                    [
                        loc,
                        yb,
                        post,
                        f"H{col:02}",
                        "无",
                        f"N{col:02} + F{col:02}",
                        "M6 × 25，弹片随螺母成套供货",
                    ],
                ]
            )
    for i in range(1, 9):
        beam = "X01" if i <= 4 else "X02"
        if v == "angle":
            k = 16 + i
            rows.append(["桌面", f"D{i:02}", beam, f"S{k:03}", f"W{k:03}", f"N{k:03}", "M6 × 16"])
            rows.append(["桌面", f"D{i:02}", "B01", f"T{i:02}", "无", "无", "Ø4.5 × 20"])
        else:
            rows.append(["桌面", beam, "B01", f"T{i:02}", f"W{i:02}", "无", "Ø4.5 × 45"])
    return (
        "逐件紧固索引",
        ["部位", "穿过", "固定至", "螺钉", "平垫", "螺母组件", "规格与说明"],
        rows,
    )


def _hole(g, x, y, r, rr=0):
    if rr:
        g.dot(x, y, rr, "#ffe2d4", HOT)
    g.dot(x, y, r, "white", INK)
    g.line(x - rr - 7, y, x + rr + 7, y, HOT, 1)
    g.line(x, y - rr - 7, x, y + rr + 7, HOT, 1)


def rail_machining():
    g = Page("tap", "型材厂商", "E02", "立柱钻孔与 X 梁端面攻丝")
    g.label(48, 168, "01   P01–P04    /    每柱仅 1 个 X 向通孔，外侧平底沉孔")
    g.note(
        48,
        210,
        "外侧面展开，左端代表柱顶，右端为柱底。P01、P03 从左向右沿 +X 钻，P02、P04 从右向左沿 −X 钻。",
    )
    x, y, k = 128, 278, 1182 / 726
    g.rect(x, y, 726 * k, 40 * k, AL)
    g.dim(x, x + 726 * k, y, -25, "726")
    _hole(g, x + 20 * k, y + 20 * k, 4.5 * k, 7.5 * k)
    g.dim(y, y + 40 * k, x, -32, "40", True)
    g.line(x + 20 * k, y + 40 * k, x + 20 * k, 366, ACC, 1)
    g.txt(x + 20 * k, 390, "20", 17, ACC, 600, "middle")
    g.txt(x - 7, 390, "0", 17, MUTED, 500, "end")
    g.note(230, 389, "从柱顶向下量 20，孔心离地 706，沿柱宽居中，距两边各 20。")
    g.note(
        48,
        445,
        "沿 X 钻 Ø9 通孔，外侧入口加工 Ø15 平底沉孔，深 15。不得沿 Y 交叉钻孔，另一向采用柱内侧槽螺母。",
    )
    g.line(48, 476, 1392, 476, LINE)
    g.label(48, 521, "02   X01、X02    /    仰视展开，每根 4 个桌面孔，另有两端攻丝")
    g.note(
        48, 562, "均从左端定位，沿梁宽居中。从梁底沿 +Z 加工 Ø5 通孔及同轴 Ø16 圆柱沉孔，平底深 15。"
    )
    y, k = 638, 1182 / 1080
    g.rect(x, y, 1080 * k, 40 * k, AL)
    g.dim(x, x + 1080 * k, y, -29, "1080")
    for distance in [a - 40 for a in DESK_X]:
        cx = x + k * distance
        _hole(g, cx, y + 20 * k, 2.5 * k, 8 * k)
        g.line(cx, y + 40 * k, cx, 698, ACC, 1)
        g.txt(cx, 721, str(distance), 17, ACC, 650, "middle")
    for xx in (x, x + 1060 * k):
        g.rect(xx, y + 16 * k, 20 * k, 8 * k, "#ffe1cc", HOT)
    g.txt(x - 9, 721, "0", 17, MUTED, 500, "end")
    g.dim(y, y + 40 * k, x, -32, "40", True)
    g.lines(
        48,
        775,
        [
            "两端实测原芯孔 Ø6.8，沿梁轴攻 M8 × 1.25，每端有效牙深 20，另留引牙余量。不得把芯孔与桌面横孔混淆。",
            "所有孔深从加工面外轮廓量起。图中孔位按净成品长标注，先核对端面方向再批量加工。柱孔不攻丝。",
        ],
        42,
    )
    g.warn(
        "槽口与型腔会中断切削。先用同截面余料试切，实测沉孔底剩余承压面、孔壁厚度及垫圈支承，确认可行再开料。"
    )
    return g


def tool_window():
    g = Page("tap", "型材厂商", "E03", "Y 梁工具窗    /    本例自选设计")
    g.label(48, 166, "01   Y01、Y02    /    每根 480，两端镜像开窗，共 4 窗")
    g.note(
        48,
        208,
        "俯视展开，由左至右对应 +Y，从前端到后端。沿 Z 贯穿，窗口沿 X 居中。仅加工梁体，柱上不钻 Y 向孔。",
    )

    def window(x, y, k):
        g.body.append(
            f'<rect x="{x}" y="{y}" width="{36 * k}" height="{16 * k}" rx="{2 * k}" fill="#fff4e9" stroke="{HOT}" stroke-width="2"/>'
        )

    x, y, k = 126, 277, 2.5
    g.rect(x, y, 480 * k, 40 * k, AL)
    g.dim(x, x + 480 * k, y, -27, "480")
    g.dim(y, y + 40 * k, x, -35, "40", True)
    for u in [15, 429]:
        window(x + u * k, y + 12 * k, k)
    g.line(x - 8, y + 20 * k, x + 480 * k + 8, y + 20 * k, ACC, 1, "9 4 2 4")
    for u in (0, 15, 51, 429, 465, 480):
        g.line(x + u * k, y + 40 * k, x + u * k, 398, ACC, 1)
        g.txt(x + u * k, 423, str(u), 16, ACC, 550, "middle")
    g.line(48, 459, 1392, 459, LINE)
    g.label(48, 511, "02   单端放大    /    各端向内 15 至 51")
    x, y, k = 117, 592, 5.3
    g.rect(x, y, 90 * k, 40 * k, AL)
    window(x + 15 * k, y + 12 * k, k)
    g.dim(x, x + 15 * k, y, -27, "15")
    g.dim(x + 15 * k, x + 51 * k, y, -27, "36")
    g.dim(y, y + 12 * k, x + 90 * k, 36, "12", True)
    g.dim(y + 12 * k, y + 28 * k, x + 90 * k, 36, "16", True)
    g.dim(y + 28 * k, y + 40 * k, x + 90 * k, 36, "12", True)
    g.line(x - 8, y + 20 * k, x + 90 * k + 8, y + 20 * k, ACC, 1, "10 4")
    g.txt(x + 65 * k, y + 17 * k, "4 × R2", 18, HOT, 600)
    g.line(x + 64 * k, y + 16 * k, x + 50 * k, y + 13 * k, HOT)
    g.label(712, 509, "03   加工与首件验证")
    g.lines(
        712,
        563,
        [
            "窗口沿梁长 36，宽 16，贯通上下表面，四角 R2。",
            "距两端各保留 15 的端部，保留原芯孔 Ø6.8 供 M6 穿过。",
            "近端窗壁须平整，作为 M6 杯头承压面。不得倒圆该承压面。",
            "从窗中放入 M6 × 25，用短柄内六角试拧入柱槽螺母。",
            "先用同截面余料试切，核对刀具、杯头与扳手的活动空间。",
            "按实购件确认螺钉长度、槽内啮合与承压面连续性。",
        ],
        47,
    )
    g.warn(
        "工具窗为本例自选设计，开窗会削弱梁端。先核实五金、截面削弱与实际受力，试切试装通过后再加工成品。"
    )
    return g


def joint(v, role, code):
    g = Page(v, role, code, "梁柱连接    /    左前外角与连接剖面")
    g.label(48, 164, "01   左前角俯视    /    向上为后方")
    g.label(
        775,
        164,
        "02   "
        + (
            "梁下直角码    /    X01 正视剖面" if v == "angle" else "柱外沉孔及侧梁端部    /    剖面示意"
        ),
    )
    x, y, k = 129, 721, 3.65

    def rect(a, b, w, h, fill):
        g.rect(x + k * a, y - k * (b + h), k * w, k * h, fill)

    rect(0, 0, 40, 40, "#d2e4f4")
    rect(0, 40, 40, 96, AL)
    rect(40, 0, 112, 40, "#c0e2de")
    g.txt(x + 20 * k, y - 119 * k, "Y01", 18, INK, 650, "middle")
    g.txt(x + 125 * k, y - 18 * k, "X01", 18, INK, 650, "middle")
    g.txt(x + 19 * k, y - (18 if v == "angle" else 6) * k, "P01", 17, INK, 650, "middle")
    g.dim(x, x + 40 * k, y, 38, "40")
    g.dim(y - 40 * k, y, x, -31, "40", True)
    if v == "angle":
        for a, b, w, h in [(40, 5, 32, 30), (5, 40, 30, 32)]:
            g.body.append(
                f'<rect x="{x + a * k}" y="{y - k * (b + h)}" width="{w * k}" height="{h * k}" fill="#ffe6d4" stroke="{HOT}" stroke-width="1.8" stroke-dasharray="6 3"/>'
            )
        g.txt(x + 56 * k, y - 18 * k, "J01", 18, HOT, 650, "middle")
        g.txt(x + 20 * k, y - 54 * k, "J02", 18, HOT, 650, "middle")
        g.lines(
            350,
            331,
            [
                "J01 在 X01 下方，宽向沿 Y。",
                "J02 在 Y01 下方，宽向沿 X。",
                "虚线为梁底角码投影，各宽 30。",
                "两梁分别抵住立柱的相邻面。",
            ],
            48,
        )
        a, b, r = 1035, 485, 4.75

        def side(u, v, w, h, color):
            g.rect(a + u * r, b + v * r, w * r, h * r, color)

        side(-40, -40, 40, 95, "#d2e4f4")
        side(0, -40, 67, 40, "#c0e2de")
        side(0, 0, 32, 4, "#ed9a57")
        side(0, 4, 4, 28, "#ed9a57")
        side(12, -10, 16, 5.5, "#e5aa5a")
        side(-10, 12, 5.5, 16, "#e5aa5a")
        side(13, 4, 14, 1.5, AL)
        side(4, 13, 1.5, 14, AL)
        side(17, -10.5, 6, 16, STEEL)
        side(-10.5, 17, 16, 6, STEEL)
        side(15, 5.5, 10, 6, INK)
        side(5.5, 15, 6, 10, INK)
        g.txt(a - 20 * r, b - 18 * r, "P01", 17, INK, 650, "middle")
        g.txt(a + 35 * r, b - 18 * r, "X01", 17, INK, 650, "middle")
        g.dim(a, a + 32 * r, b - 40 * r, -46, "32")
        g.dim(a, a + 20 * r, b - 40 * r, -19, "20")
        g.dim(b, b + 32 * r, a - 40 * r, -47, "32", True)
        g.dim(b, b + 20 * r, a - 40 * r, -20, "20", True)
        g.txt(1233, b + 29, "梁底 686", 17, ACC, 600)
        g.txt(1180, b + 24 * r, "S002 侧入柱槽", 16, INK, 550)
        g.txt(1180, b + 16 * r, "S001 向上入梁底槽", 16, INK, 550)
        g.note(783, 799, "两肢 32，宽 30，厚 4，各 1 个 Ø6.6 孔。距外角 20，宽向居中。")
        g.note(783, 835, "每肢配 M6 × 16、Ø14 × 1.5 平垫及槽 8 螺母。型腔省略。")
        g.note(48, 816, "每柱 2 只角码。其余三个角镜像布置，角码竖肢均向下。")
        g.warn(
            "先装槽螺母。梁底孔心距端 20，柱侧螺钉中心离地 666。各梁与柱保持原截面，不钻孔、不攻丝。"
        )
    else:
        rect(0, 12.5, 15, 15, "white")
        rect(15, 15.5, 25, 9, "white")
        rect(7, 13.5, 8, 13, INK)
        rect(15, 16, 40, 8, STEEL)
        rect(14, 30, 12, 5.5, "#e2a054")
        g.body.append(
            f'<rect x="{x + 12 * k}" y="{y - 91 * k}" width="{16 * k}" height="{36 * k}" rx="{2 * k}" fill="white" stroke="{HOT}" stroke-width="2"/>'
        )
        rect(16.6, 40, 6.8, 15, "white")
        rect(17, 30, 6, 25, STEEL)
        rect(15, 55, 10, 6, INK)
        g.txt(x + 48 * k, y - 80 * k, "Y01 工具窗", 18, HOT, 600)
        g.line(x + 28 * k, y - 78 * k, x + 45 * k, y - 82 * k, HOT, 1.4)
        g.txt(x + 48 * k, y - 54 * k, "H02 从窗内向柱槽拧入", 17, INK, 550)
        g.txt(x + 70 * k, y - 17 * k, "H01 →", 17, INK, 550)
        g.note(48, 816, "H01 从 P01 左外侧穿柱，H02 从 Y01 窗内穿梁端，均无垫圈。")
        a = 787
        for i, (label, description, length, diam) in enumerate(
            [
                ("H01   /   穿柱 M8 × 40", "Ø9 贯通，入口 Ø15 平底沉孔深 15，入 X 梁端 15。", 40, 9),
                ("H02   /   侧梁 M6 × 25", "窗壁承托杯头。穿端部原芯孔 15，入柱槽 10。", 15, 6.8),
            ]
        ):
            yy = 278 + i * 300
            g.label(a, yy - 55, label)
            if not i:
                g.rect(a, yy, 264, 108, AL)
                g.rect(a, yy + 4.5, 99, 99, "white")
                g.rect(a + 99, yy + 54 - 3.3 * diam, 165, 6.6 * diam, "white")
                g.dim(a, a + 99, yy + 108, 33, "15")
                g.dim(a + 99, a + 264, yy + 108, 33, "25")
                g.lines(1094, yy + 23, ["沉孔位于柱外侧。", "P01、P03 沿 +X。", "P02、P04 沿 −X。"], 36)
            else:
                g.rect(a, yy, 140, 111, "#d2e4f4")
                g.rect(a + 140, yy, 99, 111, AL)
                g.rect(a + 140, yy + 33, 99, 45, "white")
                g.rect(a + 239, yy, 237.6, 111, "#fff2e9")
                g.rect(a + 74, yy + 15, 36.3, 81, "#e2a054")
                g.rect(a + 74, yy + 36, 165, 39.6, STEEL)
                g.rect(a + 239, yy + 22.5, 39.6, 66, INK)
                g.txt(a + 369, yy + 62, "工具窗", 17, HOT, 650, "middle")
                g.dim(a + 140, a + 239, yy + 111, 33, "15")
                g.dim(a + 239, a + 476.6, yy + 111, 33, "36")
            g.note(a, yy + 190, description)
        g.note(787, 819, "同高异面连接。立柱沿 Y 不钻孔，M6 使用内侧弹片螺母。")
        g.warn(
            "先合 Y 梁，再合 X 梁。从窗口置入 M6，短柄内六角试拧。开窗会削弱梁端，先试切并核实配件、承压面和工具净空。"
        )
    return g


def panel(v):
    g = Page(v, "板材厂商", "B01", "桌板成品图    /    仅加工外轮廓")
    table(g, 157, BOARD_HEAD, [125, 205, 160, 150, 140, 115, 449], [BOARD], 42)
    x, y, k = 124, 335, 0.655
    w, h = k * 1200, k * 600
    g.rect(x, y, w, h, WOOD)
    g.dim(x, x + w, y, -36, "1200")
    g.dim(y, y + h, x, -45, "600", True)
    for i, (_, _, u, t, _, _) in enumerate(board_points(v)):
        px = x + u * k
        py = y + h - t * k
        g.line(px - 7, py, px + 7, py, HOT, 1.6)
        g.line(px, py - 7, px, py + 7, HOT, 1.6)
        g.txt(px, py + (30 if i >= 4 else -16), f"T{i + 1:02d}", 15, INK, 600, "middle")
    g.txt(x + w / 2, y + h / 2 - 13, "B01    /    桦木多层板厚 24", 23, INK, 650, "middle")
    g.txt(
        x + w / 2, y + h / 2 + 33, "橙色十字仅表示安装方试装位置，板厂不加工孔", 17, HOT, 600, "middle"
    )
    g.txt(
        x + w / 2, y + h + 38, "板前边    /    从桌面俯视，底面位置投影到图中", 17, MUTED, 500, "middle"
    )
    g.label(970, 314, "底面试配    /    仅供核对")
    g.lines(
        970,
        368,
        [
            "原点取板左前角，右为 U，后为 V。",
            "按装配方向标记前边，翻面时注意镜像。",
            "U    200、460、740、1000",
            f"V    {DESK_Y[v][0] + 20}、{DESK_Y[v][1] + 20}",
            "T01–04 为前排，T05–08 为后排。",
            "安装时螺钉自下向上，按材质试配导孔。",
            f"预计入板 {'16' if v == 'angle' else '18.5'}，距桌面尚余 {'8' if v == 'angle' else '5.5'}。",
            "工艺尺寸以现场样件核定为准。",
        ],
        47,
    )
    g.note(
        48,
        825,
        "桌板按成品尺寸验收，开料前确认封边、纹向、平整度和成品公差。DXF 仅含毫米制 1∶1 成品外轮廓。",
    )
    g.warn("板材厂不得预钻。安装方以实物放样，采用限深工装控制底面导孔与实际旋入深度，严禁贯穿桌面。")
    return g


def desktop(v, role, code):
    g = Page(v, role, code, "桌面固定    /    梁侧剖面与定位")
    g.label(48, 173, "01   前梁剖面    /    从右侧看，后梁镜像安装")
    angle = v == "angle"
    x, y, k = 270 if angle else 374, 394, 6.4

    # 前梁外侧为 Y=0，z=726 为截面图竖向基准。
    def rect(a, z, w, h, fill, stroke=INK):
        g.rect(x + k * a, y - k * (z + h), k * w, k * h, fill, stroke)

    def poly(pts, clr):
        g.polygon([(x + k * a, y - k * h) for a, h in pts], clr)

    rect(-20, 0, 98 if angle else 76, 24, WOOD)
    rect(0, -40, 40, 40, AL)
    g.dim(y - k * 24, y, x - k * 20, -37, "24", True)
    g.dim(y, y + k * 40, x, -44, "40", True)
    g.txt(x - 95, y - 72, "桌板", 17, INK, 600)
    if angle:
        poly([(40, 0), (72, 0), (72, -4), (44, -4), (44, -32), (40, -32)], "#e6945d")
        rect(40, -23.3, 4, 6.6, "white")
        rect(30, -26, 5.5, 12, STEEL)
        rect(29.5, -23, 16, 6, INK)
        rect(44, -27, 1.5, 14, STEEL)
        rect(45.5, -25, 6, 10, INK)
        rect(57.5, -4, 5, 4, "white")
        g.dim(x + 40 * k, x + 60 * k, y + 32 * k, 67, "20")
        g.txt(x + 20 * k, y + 33 * k, "X01", 16, INK, 600, "middle")
        g.txt(x + 71 * k, y + 18 * k, "台面角码", 16, HOT, 600, "middle")
        u, entry, bottom = 60, 16, -4
    else:
        rect(12, -40, 16, 15, "white")
        rect(17.5, -25, 5, 25, "white")
        rect(13.5, -26.5, 13, 1.5, STEEL)
        g.dim(y + 25 * k, y + 40 * k, x + 40 * k, 35, "15", True)
        g.dim(y, y + 25 * k, x + 40 * k, 35, "25", True)
        g.dim(x, x + 20 * k, y + 40 * k, 31, "20")
        g.txt(x + 9 * k, y + 15 * k, "X01", 16, INK, 600, "middle")
        u, entry, bottom = 20, 18.5, -26.5
    poly(
        [
            (u - 2.25, bottom),
            (u - 2.25, entry - 2),
            (u, entry),
            (u + 2.25, entry - 2),
            (u + 2.25, bottom),
        ],
        STEEL,
    )
    poly(
        [
            (u - 4.6, bottom),
            (u + 4.6, bottom),
            (u + 4.6, bottom - 1.8),
            (u + 3, bottom - 3.2),
            (u - 3, bottom - 3.2),
            (u - 4.6, bottom - 1.8),
        ],
        INK,
    )
    g.dim(y - k * entry, y, x + u * k, 50, str(entry), True)
    g.dim(y - k * 24, y - k * entry, x + u * k, 50, str(24 - entry), True)
    g.label(848, 173, "02   五金及配合")
    lines = (
        [
            "使用 8 只台面角码，分设于前后 X 梁内侧各 4 只。",
            "角码两肢 32、宽 30、厚 4，顶面与梁顶齐平。",
            "竖肢 Ø6.6，孔心距顶 20，以 M6 × 16、平垫及槽螺母固定。",
            "水平肢 Ø5，孔心距梁内面 20，两孔均沿宽度居中。",
            "盘头木螺钉 Ø4.5 × 20，穿肢厚 4，入木 16，余厚 8。",
            "核对角码顶面与桌板贴合，不得用紧固力强拉错位件。",
        ]
        if angle
        else [
            "X 梁下表面加工，孔心在宽度中线，沿 +Z 向上。",
            "Ø5 贯通，入口为同轴 Ø16 平底沉孔，深 15。",
            "每孔用 Ø4.5 × 45 盘头木螺钉及 Ø13 × 1.5 平垫。",
            "头下长 45，扣除平垫 1.5 和梁内 25，入木 18.5。",
            "桌面余厚 5.5，须核对板厚、沉孔深度和螺钉实长。",
            "沉孔位置跨槽，必须试切确认平垫承压及工具净空。",
        ]
    )
    g.lines(848, 245, lines, 64)
    g.note(
        48,
        749,
        "剖面仅示意连接层次，省略型材槽腔与螺纹。所有木螺钉从下方装入，导孔直径及深度由安装方按实物试配。",
    )
    g.note(
        48,
        806,
        f"骨架左前下角为原点。X = 180、440、720、980，Y = {DESK_Y[v][0]}、{DESK_Y[v][1]}。从每根 X 梁左端量起分别为 140、400、680、940。",
    )
    g.warn(
        "安装方翻面时保持前后标识。相对桌板左前角的两向坐标均须加 20。先用同材余板试配并控制深度，严禁贯穿。"
    )
    return g


def assembly(v):
    g = Page(v, "组装", "A04", "紧固件点收与安装顺序")
    table(g, 149, BOM_HEAD, [167, 234, 288, 98, 90, 467], hardware(v), 40)
    g.note(
        48,
        466,
        "另点收 4 根立柱 726、2 根 X 梁 1080、2 根 Y 梁 480 和 1 块 1200 × 600 × 24 桦木桌板。按版号核对，避免重复采购。",
    )
    lines = [
        "对照装配方向给每根梁和柱贴号。准备平整支撑、夹具、角尺及同材试件，梁柱先松装。",
        "封端前先装梁柱和桌面的槽螺母。每柱装两只梁下角码，分别接 X、Y 梁底槽，保持梁顶和柱顶齐平。"
        if v == "angle"
        else "先预置柱槽弹片螺母，按 A05 从工具窗装 M6 × 25 合 Y 梁，再由柱外装 M8 × 40 合 X 梁。均不加垫圈。",
        "检查四边、两条对角线、立柱垂直度和各接触面。按所购接头与型材的扭矩要求分轮对称紧固，复测方正。",
        "将 8 只台面角码锁到两根 X 梁内侧，检查各角码上面齐平。"
        if v == "angle"
        else "从 X 梁底侧逐孔核对沉孔深度和承压面。平垫必须贴平，木螺钉应能自由通过梁孔。",
        "桌板校准至四周各外伸 20，夹牢后试配导孔。按 A03 控制入木深度，先松装 8 点，再从中间向两端均匀锁紧。",
        "复核有无裂纹、松动、变形和干涉。检查地面接触、侧向稳定、倾覆风险及实际受力，未确认前禁止加载。",
    ]
    for i, line in enumerate(lines):
        y = 535 + i * 54
        g.txt(48, y, f"{i + 1:02d}", 19, ACC, 700)
        g.txt(116, y, line, 17, INK)
    g.warn(
        "槽 8 滑块螺母按 16 × 12 × 5.5 示意，长边沿槽，封端前逐槽复核数量与方向。图册不提供额定承载结论。"
        if v == "angle"
        else "槽 8 弹片螺母按 16 × 12 × 5.5 示意，弹片负责安装定位，须按实物确认适配与啮合。图册不提供额定承载结论。"
    )
    return g


WINDOW_STEPS = [
    [
        "加工核对",
        "本例自选工具窗为 16 × 36，四角 R2，沿 Z 贯穿。开窗会削弱梁端，须以实物先验证五金和工具空间，试切复核后再加工。",
    ],
    [
        "先装 Y 梁",
        "未装桌板时，从上方将 M6 × 25 整颗水平放入工具窗。螺纹端朝柱，头下长 25、头高 6，总长 31。距该梁端 18 至 49。",
    ],
    [
        "推进",
        "沿梁轴向柱推进 28，穿过端部原芯孔 15，拧入柱槽弹片螺母。螺钉进入槽内 10。短柄内六角操作，核对杯头平贴窗壁。",
    ],
    ["再装 X 梁", "合好左右两片 Y 梁与立柱后，用 M8 从柱外侧连接 X 梁。桌板最后安装。"],
    [
        "拆卸",
        "可靠支撑并拆除桌板，按装配反序卸下 X 梁。将 M6 旋出并退回，总计退 28 至完全进入窗口，再从上方取出。",
    ],
]


def insertion():
    g = Page("tap", "组装", "A05", "Y 梁工具窗    /    M6 螺钉装拆行程")
    g.label(48, 169, "01   放入位置    /    螺纹端朝柱，杯头朝向梁中部")
    g.label(48, 505, "02   就位位置    /    杯头承压面贴紧窗壁，不加垫圈")
    x, k = 275, 8
    for i, y in enumerate((294, 620)):
        g.rect(x - 185, y - 59, 185, 118, "#d2e4f4")
        g.rect(x, y - 59, 15 * k, 118, AL)
        g.rect(x, y - 3.4 * k, 15 * k, 6.8 * k, "white")
        g.rect(x + 15 * k, y - 59, 36 * k, 118, "#fff3e6")
        g.rect(x + 51 * k, y - 59, 100, 118, AL)
        g.rect(x - 10 * k, y - 6 * k, 5.5 * k, 12 * k, "#efb465")
        start = 18 if not i else -10
        g.rect(x + start * k, y - 3 * k, 25 * k, 6 * k, STEEL)
        g.rect(x + (start + 25) * k, y - 5 * k, 6 * k, 10 * k, INK)
        g.txt(x - 134, y + 6, "柱", 18, INK, 600, "middle")
        g.txt(x + 51 * k + 50, y + 6, "梁", 18, INK, 600, "middle")
        g.dim(x + 15 * k, x + 51 * k, y - 59, -23, "36")
        g.dim(x, x + 15 * k, y - 59, -23, "15")
        for station in (0, start, start + 25, start + 31):
            xx = x + k * station
            g.line(xx, y + 59, xx, y + 73, ACC, 1)
            g.txt(xx, y + 93, str(station), 16, ACC, 550, "middle")
    g.lines(
        829,
        221,
        [
            "以下各位置从当前梁端向梁中部量取。",
            "先将弹片螺母装入柱内侧槽，中心离地 706。",
            "M6 × 25 头下长 25，杯头高 6，总长 31。",
            "整颗从上方水平放入，范围 18 至 49。",
            "工具窗从 15 至 51，两端各余 3 和 2。",
        ],
        44,
    )
    g.lines(
        829,
        556,
        [
            "用短柄内六角，沿梁轴向柱推进共 28。",
            "杆部穿过端部芯孔 15，进入柱槽 10。",
            "左图 −10 表示进入柱槽，杯头占 15 至 21。",
            "先合 Y 梁，再装 X 梁，最后安装桌板。",
            "拆卸时先支稳，依次拆下桌板和 X 梁。",
            "M6 旋出并退回共 28，再从上方取出。",
        ],
        43,
    )
    g.note(
        48,
        819,
        "图中仅示意各阶段轴向位置。不得在未对正螺纹时强行顶推。整颗螺钉须能从窗上方装入和取出。",
    )
    g.warn(
        "工具窗为本例自选设计，开窗会削弱梁端。以同截面余料、实际五金和扳手试切试装，复核承载后再加工。"
    )
    return g


def _dxf():
    spec = importlib.util.spec_from_file_location("desk_dxf", ROOT / "scripts" / "shop.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod._drawing


def _pack(folder, v, key, title, tabs, pages):
    issue = VERSIONS[v][0]
    prefix = f"{issue}-{title}"
    with tempfile.TemporaryDirectory() as td:
        dst = Path(td)
        workbook.write(
            dst / "list.xlsx",
            f"{title}清单    /    {issue}",
            f"书桌    /    {VERSIONS[v][1]}    /    单位 mm    /    询价与试装复核稿",
            tabs,
        )
        book(dst, pages, prefix + "图")
        ready = print_pdf(dst)
        with ZipFile(dst / "package.zip", "w", ZIP_DEFLATED) as z:
            z.write(dst / "list.xlsx", prefix + "清单.xlsx")
            z.write(dst / "book.html", prefix + "图.html")
            if ready:
                z.write(dst / "book.pdf", prefix + "图.pdf")
            if key == "panels":
                z.writestr(
                    f"{issue}-B01-outline.dxf",
                    _dxf()([(0, 0), (WIDTH, 0), (WIDTH, DEPTH), (0, DEPTH)]).encode("ascii"),
                )
            elif key == "extrusions":
                z.writestr(
                    f"{issue}-E4040.dxf", _dxf()(PROFILE["outer"], PROFILE["holes"]).encode("ascii")
                )
                src = PROFILE["source"]
                z.writestr(
                    "截面来源.txt",
                    f"{PROFILE['name']}   {src['author']}\n{src['url']}\n{src['license']}   {src['license_url']}\n{src['changes']}。用于桌架选型，已按端面提取并换算为毫米 DXF。\n",
                )
        (folder / (key + ".zip")).write_bytes((dst / "package.zip").read_bytes())
    return ready


def write(folder: Path, variant: str, spec: dict):
    """Write extrusions.zip, panels.zip and assembly.zip for one revision."""
    if variant not in VERSIONS or spec.get("id") != VERSIONS[variant][0]:
        raise ValueError("书桌版本与图号不匹配")
    v = variant
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    stock_tab = ("型材下料", CUT_HEAD, cuts(v))
    hw = ("五金单独报价", BOM_HEAD, hardware(v))
    board_tab = ("桌板成品", BOARD_HEAD, [BOARD])
    trial = ("底面试配参考", LOC_HEAD, board_points(v))
    if v == "tap":
        processing = ("逐孔加工", MACHINE_HEAD, machining())
    else:
        processing = (
            "配件核对",
            ["部位", "配孔及要求"],
            [
                ["全部型材", "只直切并去毛刺，不打孔，不攻丝。"],
                ["梁柱角码", "两肢各 Ø6.6，距外角 20，两肢长 32，宽 30，厚 4，宽向居中。"],
                ["台面角码", "竖肢 Ø6.6，水平肢 Ø5，孔心均距外角 20，宽向居中。"],
                ["槽连接", "M6 × 16 配 Ø14 × 1.5 平垫与槽 8 滑块螺母。"],
            ],
        )
    node_tab = ("逐角连接", ["立柱", "位置", "连接件位", "定位", "配套"], contact_table(v))
    coords = ("立柱定位", ["柱号", "位置", "X mm", "Y mm", "横梁", "侧梁"], POSTS)
    deck = (
        "桌面安装",
        ["位置", "横梁", "全局 X", "全局 Y", "距 X 梁左端", "板左起 U", "板前起 V", "入木深度"],
        [
            [p[0], "X01" if i < 4 else "X02", p[2] - 20, p[3] - 20, p[2] - 60, p[2], p[3], p[4]]
            for i, p in enumerate(board_points(v))
        ],
    )
    e_pages = [stock(v)]
    if v == "tap":
        e_pages.extend([rail_machining(), tool_window()])
    e_pages += [
        joint(v, "型材厂商", "E04" if v == "tap" else "E02"),
        desktop(v, "型材厂商", "E05" if v == "tap" else "E03"),
    ]
    extra_tabs = [("工具窗装拆", ["步骤", "操作与复核"], WINDOW_STEPS)] if v == "tap" else []
    extra_pages = [insertion()] if v == "tap" else []
    packages = [
        ("extrusions", "铝型材加工", [stock_tab, processing, hw, *extra_tabs], e_pages),
        ("panels", "板材加工", [board_tab, trial], [panel(v)]),
        (
            "assembly",
            "组装",
            [
                stock_tab,
                board_tab,
                ("紧固件点收", *hw[1:]),
                coords,
                node_tab,
                deck,
                parts_index(v),
                *extra_tabs,
            ],
            [general(v), joint(v, "组装", "A02"), desktop(v, "组装", "A03"), assembly(v), *extra_pages],
        ),
    ]
    with ThreadPoolExecutor(max_workers=3) as pool:
        ok = list(pool.map(lambda item: _pack(folder, v, *item), packages))
    if not all(ok):
        print("部分图册未自动打印，检查 CHROME_BIN，或用包内 HTML 生成 A3 PDF。", file=sys.stderr)
