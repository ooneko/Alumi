"""Manufacturing and assembly documents for the angle and tapped versions of the Alumi desk."""

from concurrent.futures import ThreadPoolExecutor
import importlib.util
from pathlib import Path
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "scripts"))
import workbook  # noqa: E402
from sheets import ACC, INK, HOT, MUTED, AL, LINE, Sheet, book, print_pdf  # noqa: E402
from delivery import table  # noqa: E402

VERSIONS = {"angle": ("AD-1200-A3", "角码版"), "tap": ("AD-1200-T3", "攻丝版")}


def profile():
    # Import lazily because the rendering entry point also imports shop.py.
    if __package__:
        from .geometry import section
    else:
        from geometry import section
    return section()


WOOD = "#f4d5a8"
STEEL = "#48667a"
POSTS = [
    ("P01", "左前", 15, 15, "X01", "Y01"),
    ("P02", "右前", 1145, 15, "X01", "Y02"),
    ("P03", "左后", 15, 545, "X02", "Y01"),
    ("P04", "右后", 1145, 545, "X02", "Y02"),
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
            "欧标 3030",
            726,
            4,
            2904,
            "X 轴沉孔和 Y 轴扳手孔" if variant == "tap" else "直切、端面去毛刺",
        ],
        [
            "X01、X02",
            "前、后梁",
            "欧标 3030",
            1100,
            2,
            2200,
            "两端攻丝及桌面孔，见 E03" if variant == "tap" else "直切、端面去毛刺",
        ],
        [
            "Y01、Y02",
            "左、右梁",
            "欧标 3030",
            500,
            2,
            1000,
            "两端芯孔攻 M6，详见 E03" if variant == "tap" else "直切、端面去毛刺",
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
                "型材厂商": "欧标 3030    /    槽 8    /    芯孔 Ø5.0",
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
    g.label(48, 169, "30 × 30    /    8 根    /    成品净长 6104 mm")
    g.note(48, 213, "采用同一欧标 3030 槽 8 截面。两端垂直切断，表内不含锯缝和原料修边。")
    table(g, 242, CUT_HEAD, [200, 168, 170, 160, 120, 175, 351], cuts(v), 48)
    g.label(48, 490, "截面核对")
    size = 261
    section = profile()
    for j, loop in enumerate([section["outer"]] + section["holes"]):
        g.polygon(
            [(253 + x * size / 30, 656 - y * size / 30) for x, y in loop], AL if not j else "white", INK
        )
    g.dim(253 - size / 2, 253 + size / 2, 656 + size / 2, 36, "30")
    g.line(454, 476, 454, 843, LINE)
    g.label(487, 490, "首件与交付")
    g.lines(
        487,
        544,
        [
            "实购欧标 3030 须能攻 M6，样例槽喉 8、槽唇厚 2、芯孔 Ø5.0。实测槽腔、壁厚及五金配合。",
            "截面图用于确认采购型号，来源及许可见随包说明。请确认合金、表面处理和公差。",
            "立柱和梁端切口修平并去毛刺，清屑后按编号分组，保护槽口和端面。",
            "同一标高有两个连接面，先试拼一角，核对垂直度、紧固工具和槽内配件净空。",
            "五金按单独清单询价，实际规格及套数以首件匹配为准。",
        ],
        56,
    )
    g.warn(
        "柱顶下 15 处 X、Y 孔轴垂直相交。先用余料试切，复核沉孔底、内壁、扳手通路及扣件承压，确认可行再加工。"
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
    for a, uid in ((0, "Y01"), (1130, "Y02")):
        rect(a, 30, 30, 500, AL)
        g.txt(*point(a + 22, 280), uid, 15, INK, 650, "middle", -90)
    for b, uid in ((0, "X01"), (530, "X02")):
        rect(30, b, 1100, 30, AL)
        g.txt(*point(580, b + 7), uid, 15, INK, 650, "middle")
    for uid, label, a, b, _, _ in POSTS:
        rect(a - 15, b - 15, 30, 30, ACC)
        g.txt(
            *point(a + (44 if a == 15 else -44), b + (48 if b == 15 else -62)),
            uid + "  " + label,
            15,
            ACC,
            600,
            "start" if a == 15 else "end",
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
    g.rect(x2 + 50 * k2, y - 726 * k2, 1100 * k2, 30 * k2, AL)
    for left in (20, 1150):
        g.rect(x2 + left * k2, y - 726 * k2, 30 * k2, 726 * k2, AL)
        g.line(x2 + (left + 15) * k2, y - 726 * k2, x2 + (left + 15) * k2, y, MUTED, 1)
        if v == "angle":
            px = x2 + (50 if left == 20 else 1118) * k2
            g.rect(px, y - 696 * k2, 32 * k2, 3 * k2, "#e6945d")
            g.rect(px + (0 if left == 20 else 29 * k2), y - 693 * k2, 3 * k2, 29 * k2, "#e6945d")
    g.dim(x2, x2 + 1200 * k2, y - 750 * k2, -38, "1200")
    g.dim(y - 750 * k2, y, x2, -40, "750", True)
    g.note(931, 638, "梁顶与柱顶齐平，骨架高 726。")
    g.line(48, 681, 1392, 681, LINE)
    g.label(48, 722, "装配基准    /    原点在骨架左前下角")
    g.lines(
        48,
        765,
        [
            "立柱占四个外角，柱心 X 为 15、1145，Y 为 15、545。X 与 Y 梁分别顶在柱的相邻面，梁中心标高 711。",
            "桌板范围 X = −20 至 1180，Y = −20 至 580，Z = 726 至 750。板底安装点须换算为桌板坐标。",
        ],
    )
    g.warn("立柱通高 726，X 梁长 1100，Y 梁长 500。先松装找方，核对桌面四周外伸量，再分轮锁紧。")
    return g


# Dimensions here are finished dimensions. Keep frame and panel coordinates separate.
DESK_X = (180, 440, 720, 980)
DESK_Y = {"angle": (50, 510), "tap": (15, 545)}
MACHINE_HEAD = [
    "件号",
    "加工面",
    "起点",
    "轴向位置 mm",
    "截面定位",
    "孔径或底孔 mm",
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
            17 if v == "angle" else 18.5,
            "仅供安装方试配，板厂不预钻",
        ]
        for i, y in enumerate(DESK_Y[v])
        for j, x in enumerate(DESK_X)
    ]


def hardware(v):
    if v == "angle":
        return [
            ["骨架", "梁柱直角码", "32 × 32，宽 24，厚 3", 8, "只", "两肢均为 Ø6.6，孔心距外角 20"],
            ["桌面", "台面角码", "32 × 32，宽 24，厚 3", 8, "只", "竖肢 Ø6.6，水平肢 Ø5，不可混用"],
            ["梁柱和桌面", "内六角杯头螺钉", "M6 × 12", 24, "只", "骨架 16，台面角码 8"],
            ["梁柱和桌面", "平垫", "Ø14 × 1.5，配 M6", 24, "片", "每颗 M6 配一片"],
            ["梁柱和桌面", "槽 8 滑块螺母", "M6，16 × 12 × 5", 24, "只", "每颗 M6 配一只，长边沿槽"],
            ["桌面", "盘头木螺钉", "Ø4.5 × 20", 8, "只", "穿过水平肢 3，入板 17，无垫圈"],
        ]
    return [
        ["X 梁端", "内六角杯头螺钉", "M6 × 30，头 Ø10 高 6", 4, "只", "最后穿柱装入，拧入梁端 12"],
        [
            "Y 梁端",
            "304 不锈钢圆头内六角螺钉",
            "M6 × 10，头 Ø10 高 3",
            4,
            "只",
            "对边 4，先锁紧，名义入牙 6.5",
        ],
        ["Y 梁端", "镀镍碳钢弹性扣件", "28.6 × 15.7 × 8.6", 4, "只", "直板 23.2，厚 1.5，中孔 Ø8.2"],
        ["桌面", "盘头木螺钉", "Ø4.5 × 40", 8, "只", "垫片厚 1.5，穿梁 20，入板 18.5"],
        ["桌面", "平垫", "Ø13 × 1.5，配 Ø4.5", 8, "片", "置于下侧沉孔底，逐颗试装"],
    ]


def machining():
    rows = []
    for post, _, x, y, _, _ in POSTS:
        rows.append(
            [
                post,
                "左外面，沿 +X" if x == 15 else "右外面，沿 −X",
                "柱顶向下",
                15,
                "居中 15，离地 711",
                6.6,
                "Ø12，深 12",
                "M6 × 30 穿柱，后装",
            ]
        )
        rows.append(
            [
                post,
                "前外面，沿 +Y" if y == 15 else "后外面，沿 −Y",
                "柱顶向下",
                15,
                "居中 15，离地 711",
                5.5,
                "无",
                "4 mm 内六角扳手通孔，与 X 孔垂直相交",
            ]
        )
    for beam in ["X01", "X02", "Y01", "Y02"]:
        main = beam.startswith("X")
        for face in ["左端面，沿 +X", "右端面，沿 −X"] if main else ["前端面，沿 +Y", "后端面，沿 −Y"]:
            rows.append(
                [
                    beam,
                    face,
                    "端面中心",
                    0,
                    "双向居中 15",
                    "原芯 Ø5.0",
                    "无",
                    f"M6 × 1，有效深 ≥ {16 if main else 12}",
                ]
            )
        if main:
            for x in DESK_X:
                rows.append(
                    [
                        beam,
                        "下表面，沿 +Z",
                        "左端",
                        x - 30,
                        "宽向居中 15",
                        5,
                        "Ø16，深 10",
                        "桌面木螺钉",
                    ]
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
                        "梁端起 20，柱槽离地 676",
                        "32 直角码，2 套 M6 × 12",
                    ]
                )
        else:
            rows.append(
                [
                    key,
                    side,
                    f"H{start:02d}   {key} → {xb}",
                    "柱顶下 15，沿 X 穿柱，后装",
                    "M6 × 30，入 X 梁端 12",
                ]
            )
            rows.append(
                [
                    key,
                    side,
                    f"H{start + 1:02d}   F{start + 1:02d} → {yb}",
                    "从柱顶滑入，先锁 Y 梁",
                    "M6 × 10，入 Y 梁端 6.5",
                ]
            )
    return rows


def parts_index(v):
    """Match the part IDs in the companion GLB. Spring fasteners on the Y axis are separate parts."""
    rows = []
    for i, (post, loc, x, y, xb, yb) in enumerate(POSTS):
        if v == "angle":
            for j, beam in enumerate([xb, yb]):
                k = i * 2 + j + 1
                for a in range(2):
                    t = 2 * k - 1 + a
                    host = beam if a == 0 else post
                    rows.append([loc, f"J{k:02}", host, f"S{t:03}", f"W{t:03}", f"N{t:03}", "M6 × 12"])
        else:
            end = 2 * i + 1
            col = end + 1
            rows.extend(
                [
                    [loc, post, xb, f"H{end:02}", "无", "端攻", "M6 × 30，后装"],
                    [
                        loc,
                        f"F{col:02}",
                        yb,
                        f"H{col:02}",
                        "无",
                        "端攻",
                        "304 圆头 M6 × 10，先装",
                    ],
                ]
            )
    for i in range(1, 9):
        beam = "X01" if i <= 4 else "X02"
        if v == "angle":
            k = 16 + i
            rows.append(["桌面", f"D{i:02}", beam, f"S{k:03}", f"W{k:03}", f"N{k:03}", "M6 × 12"])
            rows.append(["桌面", f"D{i:02}", "B01", f"T{i:02}", "无", "无", "Ø4.5 × 20"])
        else:
            rows.append(["桌面", beam, "B01", f"T{i:02}", f"W{i:02}", "无", "Ø4.5 × 40"])
    return (
        "逐件紧固索引",
        ["部位", "穿过", "固定至", "螺钉", "平垫", "槽件或端攻", "规格与说明"],
        rows,
    )


def _hole(g, x, y, r, rr=0):
    if rr:
        g.dot(x, y, rr, "#ffe2d4", HOT)
    g.dot(x, y, r, "white", INK)
    g.line(x - rr - 7, y, x + rr + 7, y, HOT, 1)
    g.line(x, y - rr - 7, x, y + rr + 7, HOT, 1)


def post_machining():
    g = Page("tap", "型材厂商", "E02", "立柱    /    同高正交孔与外侧沉孔")
    g.label(48, 166, "P01–P04   /   柱长 726    ·    每根两孔，孔轴在柱心垂直相交")
    g.note(
        48,
        209,
        "按装配方向确定外侧，先标注柱顶和柱号。以下为柱顶部局部展开图，孔心距柱顶 15、离地 711，宽向居中。",
    )
    for i, (uid, sub, diam) in enumerate([("X", "穿柱螺钉通孔", 6.6), ("Y", "扳手通孔", 5.5)]):
        x = 144 + 416 * i
        y = 339
        k = 7
        g.label(x - 68, 269, f"0{i + 1}   {uid} 向    /    {sub}")
        g.rect(x, y, 30 * k, 44 * k, AL)
        g.dim(x, x + 30 * k, y, -30, "30")
        g.dim(y, y + 15 * k, x, -35, "15", True)
        _hole(g, x + 15 * k, y + 15 * k, k * diam / 2, 6 * k if i == 0 else 0)
        g.line(x + 15 * k, y - 6, x + 15 * k, y + 44 * k, ACC, 1, "11 3 2 3")
        g.dim(x, x + 15 * k, y + 44 * k, 32, "15")
        g.txt(
            x + 15 * k,
            733,
            "Ø6.6 贯通，入口 Ø12 平底沉孔深 12" if not i else "Ø5.5 贯通，仅供对边 4 mm 扳手",
            17,
            INK,
            600,
            "middle",
        )
    g.label(942, 269, "03   X 向沉孔剖面")
    x, y, k = 963, 363, 11
    g.rect(x, y, 30 * k, 176, AL)
    g.rect(x, y + 2 * k, 12 * k, 12 * k, "white")
    g.rect(x + 12 * k, y + (8 - 3.3) * k, 18 * k, 6.6 * k, "white")
    g.dim(x, x + 12 * k, y, -31, "12")
    g.dim(x + 12 * k, x + 30 * k, y, -31, "18")
    g.line(x - 8, y + 8 * k, x + 30 * k + 8, y + 8 * k, ACC, 1, "9 4 2 4")
    g.lines(
        942,
        598,
        [
            "入口为柱外侧面。",
            "左侧 P01、P03 从左向右沿 +X。",
            "右侧 P02、P04 从右向左沿 −X。",
            "沉孔深度从外轮廓量起，省略型腔。",
        ],
        44,
    )
    g.note(
        48,
        819,
        "Y 向扳手通路从架外通往内槽。前柱 P01、P02 沿 +Y，后柱 P03、P04 沿 −Y。加工后清除交叉孔毛刺，检查槽口及内壁。",
    )
    g.warn(
        "仅 X 向入口有沉孔，Y 向不沉孔。先用 4 mm 内六角锁紧 Y 梁端，再穿柱安装 X 螺钉，反序会挡住扳手。"
    )
    return g


def rail_machining():
    g = Page("tap", "型材厂商", "E03", "横梁端面攻丝与桌面孔")
    g.label(48, 166, "01   X、Y 梁两端    /    以真实芯孔为准，需能攻 M6")
    table(
        g,
        204,
        ["件号", "成品长", "数量", "原芯孔", "两端螺纹", "每端有效牙深", "装入螺钉", "入牙"],
        [167, 137, 117, 145, 188, 215, 215, 160],
        [
            ["X01、X02", 1100, 2, "Ø5.0", "M6 × 1", "≥ 16", "M6 × 30 杯头", "12"],
            ["Y01、Y02", 500, 2, "Ø5.0", "M6 × 1", "≥ 12", "M6 × 10 圆头", "6.5"],
        ],
        50,
    )
    g.lines(
        48,
        393,
        [
            "四根梁共 8 个端面。沿梁轴从两端中心攻丝，双向居中 15。按丝锥另留引牙余量，首件用通止规核验。",
            "Y 梁只做端面攻丝，梁身不做二次加工。装配时预装弹性扣件，从两柱上端同步滑入。",
        ],
        37,
    )
    g.line(48, 469, 1392, 469, LINE)
    g.label(48, 516, "02   X01、X02    /    从梁底沿 +Z 向上加工，每根 4 孔")
    g.note(
        48,
        563,
        "从每根 X 梁左端放样，孔心宽向居中 15。Ø5 贯通，入口 Ø16 平底沉孔深 10。前、后梁保持相同的加工面。",
    )
    x, y, k = 128, 637, 1182 / 1100
    g.rect(x, y, 1100 * k, 30 * k, AL)
    g.dim(x, x + 1100 * k, y, -29, "1100")
    g.dim(y, y + 30 * k, x, -32, "30", True)
    for d in [p - 30 for p in DESK_X]:
        cx = x + d * k
        _hole(g, cx, y + 15 * k, 2.5 * k, 8 * k)
        g.line(cx, y + 30 * k, cx, 689, ACC, 1)
        g.txt(cx, 714, str(d), 17, ACC, 600, "middle")
    for xx in [x, x + 1084 * k]:
        g.rect(xx, y + 12 * k, 16 * k, 6 * k, "#ffe1cc", HOT)
    g.txt(x - 8, 714, "0", 17, MUTED, 500, "end")
    g.lines(
        48,
        770,
        [
            "橙色端部标记为 X 梁轴向螺纹区，圆孔为桌板安装孔。两端螺纹与桌面孔属不同工序。",
            "沉孔深度从型材外轮廓量起。芯孔、槽口和型腔会中断切削，须复核平底承压面及垫圈支承。",
        ],
        42,
    )
    g.warn(
        "欧标 3030 不同系列的芯孔尺寸与形状可能不同。样例 Ø5.0 仅供选型，实购物料不满足 M6 成牙条件时暂停加工。"
    )
    return g


def joint(v, role, code):
    g = Page(v, role, code, "梁柱连接    /    左前外角与连接剖面")
    g.label(48, 164, "01   P01 左前角俯视    /    向上为后方")
    g.label(
        775,
        164,
        "02   "
        + ("梁下直角码    /    X01 正视剖面" if v == "angle" else "弹性扣件    /    采购复核尺寸"),
    )
    x, y, k = 129, 721, 3.65

    def rect(a, b, w, h, fill):
        g.rect(x + k * a, y - k * (b + h), k * w, k * h, fill)

    rect(0, 0, 30, 30, "#d2e4f4")
    rect(0, 30, 30, 106, AL)
    rect(30, 0, 122, 30, "#c0e2de")
    g.txt(x + 15 * k, y - 119 * k, "Y01", 18, INK, 650, "middle")
    g.txt(x + 125 * k, y - 13 * k, "X01", 18, INK, 650, "middle")
    g.dim(x, x + 30 * k, y, 38, "30")
    g.dim(y - 30 * k, y, x, -31, "30", True)
    if v == "angle":
        g.txt(x + 15 * k, y - 13 * k, "P01", 17, INK, 650, "middle")
        for a, b, w, h in [(30, 3, 32, 24), (3, 30, 24, 32)]:
            g.body.append(
                f'<rect x="{x + a * k}" y="{y - k * (b + h)}" width="{w * k}" height="{h * k}" fill="#ffe6d4" stroke="{HOT}" stroke-width="1.8" stroke-dasharray="6 3"/>'
            )
        g.txt(x + 46 * k, y - 13 * k, "J01", 18, HOT, 650, "middle")
        g.txt(x + 15 * k, y - 44 * k, "J02", 18, HOT, 650, "middle")
        g.lines(
            350,
            331,
            [
                "J01 在 X01 下方，宽向沿 Y。",
                "J02 在 Y01 下方，宽向沿 X。",
                "虚线为梁底角码投影，各宽 24。",
                "两梁分别抵住立柱的相邻面。",
            ],
            48,
        )
        a, b, r = 1035, 485, 4.75

        def side(u, v, w, h, color):
            g.rect(a + u * r, b + v * r, w * r, h * r, color)

        side(-30, -30, 30, 85, "#d2e4f4")
        side(0, -30, 67, 30, "#c0e2de")
        side(0, 0, 32, 3, "#ed9a57")
        side(0, 3, 3, 29, "#ed9a57")
        side(12, -7, 16, 5, "#e5aa5a")
        side(-7, 12, 5, 16, "#e5aa5a")
        side(13, 3, 14, 1.5, AL)
        side(3, 13, 1.5, 14, AL)
        side(17, -7.5, 6, 12, STEEL)
        side(-7.5, 17, 12, 6, STEEL)
        side(15, 4.5, 10, 6, INK)
        side(4.5, 15, 6, 10, INK)
        g.txt(a - 15 * r, b - 15 * r, "P01", 17, INK, 650, "middle")
        g.txt(a + 35 * r, b - 15 * r, "X01", 17, INK, 650, "middle")
        g.dim(a, a + 32 * r, b - 30 * r, -46, "32")
        g.dim(a, a + 20 * r, b - 30 * r, -19, "20")
        g.dim(b, b + 32 * r, a - 30 * r, -47, "32", True)
        g.dim(b, b + 20 * r, a - 30 * r, -20, "20", True)
        g.txt(1233, b + 29, "梁底 696", 17, ACC, 600)
        g.txt(1180, b + 24 * r, "S002 侧入柱槽", 16, INK, 550)
        g.txt(1180, b + 16 * r, "S001 向上入梁底槽", 16, INK, 550)
        g.note(783, 799, "两肢 32，宽 24，厚 3，各 1 个 Ø6.6 孔。距外角 20，宽向居中。")
        g.note(783, 835, "每肢配 M6 × 12、Ø14 × 1.5 平垫及槽 8 螺母。型腔省略。")
        g.note(48, 816, "每柱 2 只角码。其余三个角镜像布置，角码竖肢均向下。")
        g.warn(
            "先装槽螺母。梁底孔心距端 20，柱侧螺钉中心离地 676。各梁与柱保持原截面，不钻孔、不攻丝。"
        )
    else:
        # P01, viewed from above. Keep the short screw seated behind the Y slot lips.
        rect(0, 9, 12, 12, "white")
        rect(12, 11.7, 18, 6.6, "white")
        rect(12.25, 0, 5.5, 30, "white")
        rect(12, 12, 30, 6, STEEL)
        rect(6, 10, 6, 10, INK)
        rect(7.15, 26.5, 15.7, 1.5, "#e6945d")
        rect(12, 26.5, 6, 10, STEEL)
        rect(10, 23.5, 10, 3, INK)
        g.line(x + 15 * k, y + 7, x + 15 * k, y - 23 * k, HOT, 1.7, "6 4")
        g.txt(x + 6 * k, y - 3.5 * k, "P01", 13, INK, 700, "middle")
        g.lines(
            302,
            275,
            [
                "① 先用 H02 短螺钉配 F02 扣件。",
                "两端预装后，从柱顶沿槽滑入。",
                "经柱外 Y 向 Ø5.5 孔用扳手锁紧。",
                "② 抽出扳手，再用 H01 长螺钉。",
                "从柱外沿 X 穿柱，拧入 X01 梁端。",
            ],
            43,
        )
        g.txt(x + 63 * k, y - 13 * k, "H01  →", 18, INK, 650, "middle")
        g.note(48, 819, "虚线示意 Y 向扳手通路。X 向长螺钉装入后会阻断该通路。")
        # Front view of the spring clip, rounded ears are envelopes only.
        cx, cy, r = 941, 449, 12
        g.rect(cx - 7.85 * r, cy - 11.6 * r, 15.7 * r, 23.2 * r, "#f4c99d")
        for sign in [-1, 1]:
            g.rect(cx - 3.8 * r, cy + (11.6 if sign == 1 else -14.3) * r, 7.6 * r, 2.7 * r, "#d99058")
        _hole(g, cx, cy, 4.1 * r, 4.1 * r)
        g.dim(cx - 7.85 * r, cx + 7.85 * r, cy - 11.6 * r, -76, "15.7")
        g.dim(cy - 14.3 * r, cy + 14.3 * r, cx - 3.8 * r, -111, "28.6", True)
        g.dim(cy - 11.6 * r, cy + 11.6 * r, cx + 7.85 * r, 32, "23.2", True)
        g.dim(cx - 3.8 * r, cx + 3.8 * r, cy + 14.3 * r, 32, "7.6")
        g.lines(
            1110,
            283,
            [
                "镀镍碳钢弹性扣件",
                "沿 Y 高度参考 8.6",
                "直板厚 1.5",
                "中孔 Ø8.2",
                "卷耳沿 X 宽 7.6",
                "单侧 9.6 为自由态参考。",
                "压缩后尺寸按实物核实。",
            ],
            48,
        )
        g.lines(
            783,
            716,
            [
                "沿 Z 长 28.6，沿 X 宽 15.7。板中心距梁端面 2.75。",
                "304 圆头内六角 M6 × 10，头 Ø10、高 3，对边 4。",
                "头径与中孔直径差 1.8，须核实承压与卷耳压缩量。",
            ],
            50,
        )
        g.warn(
            "两向位于同一标高。先锁 Y 再装 X，拆卸反序。槽腔示意内宽 16.5、深 9、唇厚 2。卷耳自由态与装配形状不同，须实物试配。"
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
            f"预计入板 {'17' if v == 'angle' else '18.5'}，距桌面尚余 {'7' if v == 'angle' else '5.5'}。",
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

    rect(-20, 0, 96 if angle else 76, 24, WOOD)
    rect(0, -30, 30, 30, AL)
    g.dim(y - k * 24, y, x - k * 20, -37, "24", True)
    g.dim(y, y + k * 30, x, -44, "30", True)
    g.txt(x - 95, y - 72, "桌板", 17, INK, 600)
    if angle:
        poly([(30, 0), (62, 0), (62, -3), (33, -3), (33, -32), (30, -32)], "#e6945d")
        rect(30, -18.3, 3, 6.6, "white")
        rect(23, -21, 5, 12, STEEL)
        rect(22.5, -18, 12, 6, INK)
        rect(33, -22, 1.5, 14, STEEL)
        rect(34.5, -20, 6, 10, INK)
        rect(47.5, -3, 5, 3, "white")
        g.dim(x + 30 * k, x + 50 * k, y + 32 * k, 67, "20")
        g.txt(x + 14 * k, y + 23 * k, "X01", 16, INK, 600, "middle")
        g.txt(x + 57 * k, y + 18 * k, "台面角码", 16, HOT, 600, "middle")
        u, entry, bottom = 50, 17, -3
    else:
        rect(7, -30, 16, 10, "white")
        rect(12.5, -20, 5, 20, "white")
        rect(8.5, -21.5, 13, 1.5, STEEL)
        g.dim(y + 20 * k, y + 30 * k, x + 30 * k, 35, "10", True)
        g.dim(y, y + 20 * k, x + 30 * k, 35, "20", True)
        g.dim(x, x + 15 * k, y + 30 * k, 31, "15")
        g.txt(x + 6 * k, y + 14 * k, "X01", 16, INK, 600, "middle")
        u, entry, bottom = 15, 18.5, -21.5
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
            "角码两肢 32、宽 24、厚 3，顶面与梁顶齐平。",
            "竖肢 Ø6.6，孔心距顶 15，以 M6 × 12、平垫及槽螺母固定。",
            "水平肢 Ø5，孔心距梁内面 20，两孔均沿宽度居中。",
            "盘头木螺钉 Ø4.5 × 20，穿肢厚 3，入木 17，余厚 7。",
            "核对角码顶面与桌板贴合，不得用紧固力强拉错位件。",
        ]
        if angle
        else [
            "X 梁下表面加工，孔心在宽度中线，沿 +Z 向上。",
            "Ø5 贯通，入口为同轴 Ø16 平底沉孔，深 10。",
            "每孔用 Ø4.5 × 40 盘头木螺钉及 Ø13 × 1.5 平垫。",
            "头下长 40，扣除平垫 1.5 和梁内 20，入木 18.5。",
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
        f"骨架左前下角为原点。X = 180、440、720、980，Y = {DESK_Y[v][0]}、{DESK_Y[v][1]}。从每根 X 梁左端量起分别为 150、410、690、950。",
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
        "另点收 4 根立柱 726、2 根 X 梁 1100、2 根 Y 梁 500 和 1 块 1200 × 600 × 24 桦木桌板。按版号核对，避免重复采购。",
    )
    lines = [
        "对照装配方向给每根梁和柱贴号。准备平整支撑、夹具、角尺及同材试件，梁柱先松装。",
        "封端前先装梁柱和桌面的槽螺母。每柱装两只梁下角码，分别接 X、Y 梁底槽，保持梁顶和柱顶齐平。"
        if v == "angle"
        else "按 A05 用弹性扣件和 M6 × 10 先锁 Y 梁，抽出 4 mm 扳手。确认 Y 向锁紧后，沿 X 穿柱装 M6 × 30。",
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
        "槽 8 滑块螺母按 16 × 12 × 5 示意，长边沿槽，封端前逐槽复核数量与方向。图册不提供额定承载结论。"
        if v == "angle"
        else "先锁 Y 梁，后装 X 梁。按实物确认圆头、扣件、槽唇承压及螺纹啮合。图册不提供额定承载结论。"
    )
    return g


CLIP_STEPS = [
    [
        "实物复核",
        "核对欧标 3030 的槽喉 8、内宽 16.5、槽深 9、唇厚 2、芯孔 Ø5.0 及 M6 成牙条件。以实物核实槽腔、扣件压缩量和螺钉头承压。",
    ],
    [
        "配件",
        "镀镍碳钢弹性扣件沿 Z 总长 28.6，沿 X 宽 15.7，沿 Y 高 8.6，直板长 23.2，背板厚 1.5，中孔 Ø8.2，卷耳宽 7.6。单侧 9.6 为自由态参考。装入后背板中心距梁端 2.75。",
    ],
    [
        "先预装 Y 梁",
        "将 304 圆头 M6 × 10 穿过扣件中孔，预拧入 Y 梁端 M6 × 1 螺孔，留出柱槽唇及滑入间隙。",
    ],
    [
        "滑入",
        "两端扣件对准两柱相对内侧槽，从柱顶同步向下滑入至梁顶与柱顶齐平。按实物核实卷耳压缩与背板贴合。",
    ],
    [
        "先锁 Y 梁",
        "经柱外侧 Y 向 Ø5.5 扳手通孔插入对边 4 内六角，锁紧 M6 × 10。名义入牙 6.5，头 Ø10、高 3，复核头下有效承压。",
    ],
    [
        "再锁 X 梁",
        "Y 向紧固复核完毕并抽出扳手后，沿 X 从外侧穿柱装 M6 × 30，杯头 Ø10、高 6，名义入牙 12。两孔轴相交，严禁颠倒顺序。",
    ],
    ["拆卸", "先卸桌板并支稳骨架，再卸 X 螺钉，恢复扳手通路后松开 Y 梁连接，从上方取出。"],
]


def insertion():
    g = Page("tap", "组装", "A05", "弹性扣件    /    先锁 Y 梁，再穿柱装 X 梁")
    g.label(48, 163, "01   预装并从柱顶滑入")
    g.label(754, 163, "02   截面示意    /    柱唇与扣件")
    # Elevation, looking at the two posts supporting one Y beam.
    for x in (96, 552):
        g.rect(x, 302, 73, 205, AL)
        g.rect(x + 29, 302, 15, 205, "#9db2b8")
    g.rect(169, 199, 383, 61, "#cae9e4")
    for x in (146, 552):
        g.rect(x, 201, 23, 56, "#e7a258")
    for x in (157, 564):
        g.line(x, 268, x, 328, ACC, 3, "7 3")
        g.polygon([(x - 7, 322), (x + 7, 322), (x, 336)], ACC, ACC)
    g.txt(360, 236, "Y 梁    /    M6 × 10 预装两端", 17, INK, 650, "middle")
    g.rect(169, 302, 383, 61, "none", ACC)
    g.txt(360, 339, "到位后梁顶与两柱顶齐平", 17, ACC, 600, "middle")
    g.txt(360, 400, "从柱外沿 Y 轴插入 4 mm 内六角", 16, MUTED, 600, "middle")
    for a, b in ((54, 148), (667, 574)):
        g.line(a, 333, b, 333, HOT, 4)
    g.txt(360, 458, "此时 X 向螺钉尚未装入", 18, HOT, 650, "middle")
    # Section along Y, diagrammatic; show the clearance and the 1.5 mm back plate.
    x, y, k = 1005, 355, 19

    def rect(a, b, w, h, fill):
        g.rect(x + a * k, y - (b + h) * k, w * k, h * k, fill)

    rect(0, -6.6, 15, 13.2, "#cfe9e5")
    rect(-2, 4, 2, 3.5, AL)
    rect(-2, -7.5, 2, 3.5, AL)
    rect(-3.5, 4.1, 1.5, 3.75, "#e6a557")
    rect(-3.5, -7.85, 1.5, 3.75, "#e6a557")
    rect(-3.5, -3, 10, 6, STEEL)
    g.body.append(
        f'<path d="M{x - 3.5 * k},{y - 5 * k} Q{x - 6.5 * k},{y - 5 * k} {x - 6.5 * k},{y} Q{x - 6.5 * k},{y + 5 * k} {x - 3.5 * k},{y + 5 * k} Z" fill="{INK}"/>'
    )
    g.dim(x, x + 6.5 * k, y + 6.6 * k, 48, "6.5")
    g.txt(1181, 359, "Y 梁端", 18, INK, 600)
    g.txt(755, 338, "4 mm", 16, HOT, 600)
    g.line(756, y, x - 5 * k, y, HOT, 4)
    g.txt(755, 421, "圆头 Ø10", 16, INK, 600)
    g.txt(755, 451, "头高 3", 16, INK, 600)
    g.txt(1033, 206, "柱唇厚 2，背板厚 1.5", 17, MUTED, 500)
    g.line(48, 553, 1392, 553, LINE)
    g.label(48, 598, "03   装配顺序    /    四角镜像")
    g.lines(48, 642, [step[1] for step in CLIP_STEPS[2:]], 44)
    g.warn(
        "左前角以梁端 Y = 30 为基准，扣件背板中心 Y = 27.25，圆头承压面 Y = 26.5，螺钉末端 Y = 36.5。先试配再加工。"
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
                section = profile()
                z.writestr(
                    f"{issue}-3030.dxf", _dxf()(section["outer"], section["holes"]).encode("ascii")
                )
                src = section.get("source", {})
                desc = "欧标 3030 示例截面，槽 8、槽唇 2、芯孔 Ø5.0，DXF 单位 mm。按实物确认与 M6 攻丝及弹性扣件的适配性。"
                if isinstance(src, dict):
                    desc += "\n" + "\n".join(
                        str(src[k])
                        for k in ("author", "url", "license", "license_url", "changes")
                        if src.get(k)
                    )
                z.writestr("截面说明.txt", desc + "\n")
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
                ["梁柱角码", "两肢各 Ø6.6，距外角 20，两肢长 32，宽 24，厚 3，宽向居中。"],
                ["台面角码", "竖肢 Ø6.6 距顶 15，水平肢 Ø5 距梁内面 20，宽向居中。"],
                ["槽连接", "M6 × 12 配 Ø14 × 1.5 平垫与槽 8 滑块螺母。"],
            ],
        )
    node_tab = ("逐角连接", ["立柱", "位置", "连接件位", "定位", "配套"], contact_table(v))
    coords = ("立柱定位", ["柱号", "位置", "X mm", "Y mm", "横梁", "侧梁"], POSTS)
    deck = (
        "桌面安装",
        ["位置", "横梁", "全局 X", "全局 Y", "距 X 梁左端", "板左起 U", "板前起 V", "入木深度"],
        [
            [p[0], "X01" if i < 4 else "X02", p[2] - 20, p[3] - 20, p[2] - 50, p[2], p[3], p[4]]
            for i, p in enumerate(board_points(v))
        ],
    )
    e_pages = [stock(v)]
    if v == "tap":
        e_pages.extend([post_machining(), rail_machining()])
    e_pages += [
        joint(v, "型材厂商", "E04" if v == "tap" else "E02"),
        desktop(v, "型材厂商", "E05" if v == "tap" else "E03"),
    ]
    extra_tabs = [("扣件预装", ["步骤", "操作与复核"], CLIP_STEPS)] if v == "tap" else []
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
