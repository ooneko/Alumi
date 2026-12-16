"""Alumi AR-710-T1 — build three independent shop packs for the flush-shelf rack."""

from sheets import ACC, AL, INK, LINE, PAPER, Sheet

ISSUE = "AR-710-T1"
LEVELS = range(1, 11)
Z = [32 + 262 * i for i in range(10)]
CENTERS = (80, 335, 590)
WOOD = "#f2d1a4"
SEAT = "#eb8b46"
CUTS = [
    ["Post", "通高立柱", "2020", 2395, 4, 9580, "每柱 10 组交叉孔，孔位见 E03 / A05"],
    ["Beam", "前、后横梁", "2020", 670, 20, 13400, "两端攻 M5 × 0.8，含顶框"],
    ["Side", "左、右侧梁", "2020", 240, 20, 4800, "两端攻 M5 × 0.8，含顶框"],
]
HARDWARE = [
    ["Pad", "防滑脚垫", "20 × 20 × 5", 4, "只", "硬质，实测压缩厚度"],
    ["ClipY", "双钩弹性扣件", "2020，光孔 Ø6.4，厚 1.2", 40, "只", "侧梁端，双钩朝向侧梁"],
    ["ButtonY", "半圆头内六角螺丝", "M5 × 10，螺距 0.8", 40, "颗", "穿扣件拧入侧梁，3 mm 扳手"],
    ["CapX", "杯头内六角螺丝", "M5 × 25，螺距 0.8", 40, "颗", "穿柱拧入前后梁，4 mm 扳手"],
    [
        "Seat",
        "后装式层板托",
        "宽 24，出挑 24，下沉 12",
        54,
        "只",
        "托体无孔，底部带靠脚。上倾约 40° 装入",
    ],
]
BOARD = ["Deck_01 – 09", "桦木多层板", 668, 236, 12, 9, "四边封边后成品尺寸，整板无孔"]
CUT_HEAD = ["编号前缀", "部件", "截面", "成品长 mm", "根数", "净长 mm", "要求"]
HARD_HEAD = ["编号或部位", "品名", "规格 mm", "数量", "单位", "说明"]
PANEL_HEAD = ["板号", "材质", "宽 mm", "深 mm", "厚 mm", "块数", "交付要求"]
LEVEL_HEAD = [
    "框号",
    "梁心离地 mm",
    "梁顶离地 mm",
    "板面离地 mm",
    "托面离地 mm",
    "层板编号",
    "层板托数",
]
ROWS = [
    [
        f"{k:02d}",
        z,
        z + 10,
        z + 10 if k < 10 else "无",
        z - 2 if k < 10 else "无",
        f"Deck_{k:02d}" if k < 10 else "空顶框",
        6 if k < 10 else 0,
    ]
    for k, z in zip(LEVELS, Z)
]
RED = "#a6411e"


class Page(Sheet):
    """Use the common A3 graphics without importing any other product's title block."""

    def __init__(self, role, code, title):
        self.code = code
        self.body = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 1440 1018">',
            '<style>text{font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",Arial,sans-serif;font-variant-numeric:tabular-nums}</style>',
        ]
        self.rect(0, 0, 1440, 1018, "white", "none")
        self.rect(48, 41, 10, 54, ACC, "none")
        self.txt(76, 58, f"Alumi     /     {role}     /     {code}", 16, ACC, 650)
        self.txt(76, 94, title, 31, INK, 700)
        self.txt(1392, 62, ISSUE, 22, ACC, 700, "end")
        self.txt(1392, 94, "储物架    /    齐平内嵌层板", 17, INK, 500, "end")
        for y in (119, 948):
            self.line(48, y, 1392, y, INK, 2)
        self.txt(48, 982, "询价与试装复核稿    /    单位 mm    /    按标注取值，勿量图", 16, INK)
        self.txt(1392, 982, "材料、配合、公差与承载均需按实购物料确认", 16, INK, 400, "end")

    def table(self, x, y, cols, headers, rows, step=44):
        for j, row in enumerate([headers, *rows]):
            xx = x
            yy = y + j * step
            self.rect(
                x, yy, sum(cols), step - 1, INK if j == 0 else PAPER if j % 2 else "#f9fbfb", "none"
            )
            for w, v in zip(cols, row):
                s = str(v)
                length = sum(1 if ord(ch) > 255 else 0.61 for ch in s)
                self.txt(
                    xx + 12,
                    yy + step / 2 + 6,
                    s,
                    min(17, (w - 20) / max(1, length)),
                    "white" if not j else ACC if xx == x else INK,
                    600 if not j or xx == x else 450,
                )
                xx += w

    def warn(self, y, txt):
        self.rect(48, y - 31, 1344, 50, "#fff4e9", "none")
        self.txt(63, y, txt, 17, RED, 600)


def extrusion_page():
    g = Page("铝型材厂商", "E01", "型材下料与端部要求")
    g.label(48, 168, "44 根    /    2020 铝型材    /    成品净长 27.78 m")
    g.note(
        48,
        207,
        "均为 20 × 20 V 槽型材，芯孔 Ø4.2，端面直角切断。表内不含锯缝及修边。确认截面、合金状态、表面处理和长度公差后先制样。",
    )
    g.table(48, 237, [140, 208, 134, 170, 99, 163, 430], CUT_HEAD, CUTS, 48)
    for i, (key, label, _, length, *_) in enumerate(CUTS):
        y = 521 + 108 * i
        end = 326 + {2395: 1000, 670: 598, 240: 363}[length]
        g.txt(48, y + 4, key, 20, ACC, 650)
        g.note(48, y + 31, label)
        g.rect(326, y, end - 326, 29, AL)
        g.line(326, y + 14.5, end, y + 14.5, ACC, 1, "10 4")
        g.dim(326, end, y, -23, str(length))
    g.note(
        48,
        825,
        "杆长为成品长，分行示意。端面去毛刺，保持槽口通畅。逐根贴签，先合框，层板托须能从内侧槽口后装。",
    )
    g.warn(
        893,
        "参照 E03 核对 40 组交叉孔与 80 处梁端攻丝。沉孔只在左右外侧加工，按样件复核后再批量加工。",
    )
    return g


# 成品柱底为加工基准，现场梁心标高包含脚垫。
HOLE_HEAD = ["框号", "距柱底 mm", "距柱顶 mm", "梁心离地 mm"]
HOLE_ROWS = [[f"{i:02d}", z - 5, 2400 - z, z] for i, z in zip(LEVELS, Z)]
PROCESS = [
    ["截面", "V 槽 2020，槽喉 6.25，槽唇 1.8，芯孔 Ø4.2。先核型材和扣件实物。"],
    ["X 柱孔", "左右柱分别从左、右外侧加工。面宽居中，Ø5.5 通孔，同轴 Ø10 平底沉孔深 6.5，共 40 组。"],
    ["Y 柱孔", "前后柱分别从前、后外侧开 Ø4.2 扳手通孔，面宽居中，与 X 孔同高，共 40 孔。"],
    ["梁端", "20 根横梁、20 根侧梁，两端芯孔攻 M5 × 0.8，共 80 端。横梁名义入牙 11.5，侧梁 7。"],
    ["试装", "先锁侧梁半圆头，退出扳手，再穿柱锁杯头。核实有效牙深、沉孔承压面和交叉孔剩余截面。"],
]


def connection_page(role, code):
    g = Page(role, code, "三向节点    /    立柱交叉孔与梁端攻丝")
    g.label(48, 169, "四柱共用孔位    /    每柱 10 组，节距 262")
    g.table(48, 199, [85, 145, 145, 156], HOLE_HEAD, HOLE_ROWS, 42)
    g.note(48, 702, "柱长 2395。从成品柱底量起，脚垫厚 5 另计。")
    g.note(48, 741, "两孔均在各自面宽中线，距侧边 10。")
    g.note(48, 780, "左柱向左沉孔，右柱向右沉孔，切勿做反。")
    g.note(48, 819, "前柱从前面穿扳手，后柱从后面穿扳手。")
    g.label(626, 169, "左前柱俯视    /    两梁同高，槽形与螺纹简化")
    # 沿两孔中心切开，用颜色区分安装好的两颗螺丝及光孔扣件。
    x, y, k = 850, 448, 11

    def box(x0, y0, x1, y1, color):
        g.rect(x + k*x0, y - k*y1, (x1-x0)*k, (y1-y0)*k, color, INK, 1)

    box(-10, -10, 10, 10, AL)
    box(10, -10, 37, 10, PAPER)
    box(-10, 10, 10, 21, PAPER)
    box(-2.1, -10, 2.1, 3.9, "white")
    box(-5.5, 3.9, 5.5, 8.2, "white")
    box(-3.125, 8.2, 3.125, 10, "white")
    box(-10, -2.75, 10, 2.75, "white")
    box(-10, -5, -3.5, 5, "white")
    box(-8.5, -4.25, -3.5, 4.25, ACC)
    box(-3.5, -2.5, 21.5, 2.5, ACC)
    box(-5.1, 7, -3.2, 8.2, SEAT)
    box(3.2, 7, 5.1, 8.2, SEAT)
    box(-2.5, 7, 2.5, 17, "#48618e")
    g.polygon([(x+a*k, y-b*k) for a,b in [
        (-4.75, 7), (-4.5, 6), (-3.6, 5), (-2, 4.25),
        (2, 4.25), (3.6, 5), (4.5, 6), (4.75, 7)
    ]], "#48618e")
    g.line(646, y, 1290, y, INK, 1, "7 5")
    g.line(x, 190, x, 593, INK, 1, "7 5")
    g.txt(630, 429, "X  杯头 →", 17, ACC, 650)
    g.txt(980, 242, "Y  侧梁长 240", 18, INK, 650)
    g.txt(1160, 397, "横梁长 670", 17, INK, 650, "middle")
    g.txt(865, 595, "↑  扳手从前面伸入", 17, INK, 650)
    g.line(900, 364, 977, 298, RED)
    g.txt(987, 303, "双钩扣件  /  光孔 Ø6.4", 17, RED, 650)
    g.line(782, 502, 703, 552, ACC)
    g.txt(625, 579, "沉孔深 6.5", 17, ACC, 650)
    g.note(626, 652, "Y   Ø4.2 扳手通孔。侧梁两端预装双钩扣件与 M5 × 10 半圆头。")
    g.note(626, 693, "X   Ø5.5 通孔，外侧 Ø10 平底沉孔深 6.5。用 M5 × 25 杯头穿柱。")
    g.note(626, 734, "两向梁端均攻 M5 × 0.8。名义入梁 X 向 11.5、Y 向 7，另留引牙余量。")
    g.note(626, 775, "先锁 Y，退出 3 mm 扳手，再用 4 mm 扳手锁 X。返拆时先退杯头。")
    g.note(626, 816, "背撑端件和墙固件须避开交叉孔及工具路径，先合框，后装附件。")
    g.warn(899, "先试装一个闭合框。核实槽唇、芯孔、有效牙深、交叉孔剩余截面及沉孔承压面。原 Ø4.9 芯孔型材不可直接套用。")
    return g


def detail(g, profile, outline):
    x, y, k = 386, 432, 14

    def p(a, b):
        return x + a * k, y - b * k

    def poly(verts, color):
        g.polygon([p(*pt) for pt in verts], color)

    g.label(48, 171, "前梁截面    /    后装式层板托宽 24、出挑 24    /    后梁镜像安装")
    poly([(a - 10, b) for a, b in outline], AL)
    g.dot(*p(-10, 0), 2.1 * k, "white", INK)
    # Interface sketch. The actual head, catch and heel must follow the purchased component.
    poly(profile, SEAT)
    g.body.append(
        f'<rect x="{x - 6 * k}" y="{y - 4 * k}" width="{7 * k}" height="{8 * k}" stroke="{RED}" stroke-width="2" stroke-dasharray="7 4" fill="#ffefe2" fill-opacity="0.12"/>'
    )
    g.line(*p(-3, 3), *p(-7, 11), RED, 1.2)
    g.txt(*p(-8, 11.2), "卡头", 16, RED, 650)
    g.rect(*p(2, 10), 28 * k, 12 * k, WOOD)
    g.txt(*p(-20, -12.5), "2020 前梁", 19, INK, 650)
    g.txt(*p(10, 4.1), "桦木层板厚 12", 19, INK, 650)
    g.line(78, 292, 853, 292, ACC, 1, "10 4")
    g.dim(292, 460, 806, 39, "12", True)
    g.dim(386, 722, 544, 74, "24")
    g.line(401, 536, 338, 593, RED, 1.5)
    g.txt(330, 600, "靠脚贴梁", 17, RED, 600, "end")
    g.line(408, 460, 722, 460, ACC, 2.8)
    g.txt(106, 254, "梁顶与板面齐平，层板直接搁放", 18, ACC, 600)
    g.note(48, 675, "V 槽喉宽 6.25，虚线区为卡头接口。以实物核对卡头、槽唇和靠脚配合。")
    g.label(912, 213, "安装动作    /    沿梁长 X 轴观察")
    # Sketch the entering angle from the side. No shelf is present while the support turns.
    g.rect(950, 266, 74, 134, AL, INK)
    g.rect(992, 309, 34, 36, "white", INK)
    g.line(1024, 332, 1260, 332, LINE, 1.8, "7 5")
    g.line(1024, 332, 1142, 233, RED, 9)
    g.line(1024, 332, 1178, 332, ACC, 9)
    g.body.append(
        f'<path d="M 1162 225 A 174 174 0 0 1 1197 315" stroke="{INK}" stroke-width="2.5" fill="none"/>'
    )
    g.polygon([(1190, 307), (1197, 322), (1203, 306)], INK)
    g.txt(1220, 287, "约 40°", 19, RED, 650)
    g.txt(1214, 339, "水平", 17, ACC, 600)
    g.dot(1024, 332, 6, "white", INK, 2)
    notes = [
        "先合框，再从架内侧对准槽口。",
        "托面向上倾约 40°，插入卡头。",
        "绕梁长 X 轴向下转至水平卡住。",
        "靠脚贴梁，托面低于梁顶 12。",
        "比 8 mm 参考款降低 4 mm。",
        "确认各托面共面后直接搁放层板。",
    ]
    for i, note in enumerate(notes):
        g.note(912, 451 + i * 43, note)
    g.line(48, 713, 1392, 713, LINE)
    g.label(48, 765, "定位基准    /    第 01–09 框，顶框不装层板托")
    g.note(
        48,
        812,
        "按整架正面看，前后梁各 3 只，沿梁距左端 80、335、590。后梁托臂朝前，前梁托臂朝后。每层共 6 只。",
    )
    g.warn(
        895,
        "先用实物试装一层。层板托与层板均无孔，须试配验证卡头锁止、防滑移和抗抬升能力，并另核承载力。",
    )
    return g


def board_page():
    g = Page("板材厂商", "B01", "桦木多层板    /    9 块同规格")
    g.table(48, 158, [192, 190, 160, 158, 146, 112, 386], PANEL_HEAD, [BOARD], 48)
    g.label(48, 309, "封边后外轮廓    /    板面无孔")
    x, y, k = 155, 394, 1.14
    g.rect(x, y, 668 * k, 236 * k, WOOD)
    g.dim(x, x + 668 * k, y, -37, "668")
    g.dim(y, y + 236 * k, x, -41, "236", True)
    g.txt(x + 334 * k, 515, "Deck_01 – Deck_09", 26, INK, 650, "middle")
    g.txt(x + 334 * k, 559, "厚 12    /    四边封边    /    禁止打通", 20, RED, 600, "middle")
    g.label(984, 361, "交付与试装")
    for j, t in enumerate(
        [
            "宽、深、厚均为成品尺寸。",
            "先确认封边、纹向和公差。",
            "净开口为 670 × 240。",
            "左右各留 1，前后各留 2。",
            "先试制一件，合格后再批量。",
            "DXF 只含 1∶1 成品外轮廓。",
        ]
    ):
        g.note(984, 413 + j * 45, t)
    g.line(48, 716, 1392, 716, LINE)
    g.label(48, 762, "直接搁放    /    层板与梁顶齐平")
    g.note(
        48,
        808,
        "使用 12 mm 厚桦木多层板。支承面低于梁顶 12 mm，较 8 mm 参考款降低 4 mm。请实测封边后的厚度与平整度。",
    )
    g.warn(
        891,
        "本单仅开料、封边。整板无孔，无需反面加工。装配前先用一件核对安装间隙、齐平度和抗滑移情况。",
    )
    return g


def frame_page():
    g = Page("组装", "A01", "框架定位与四点墙固")
    g.label(48, 164, "正视   /   宽 710 × 深 280 × 高 2400")
    x, y, k = 150, 236, 0.257
    h = 2400 * k
    for px in (x, x + 690 * k):
        g.rect(px, y, 20 * k, 2395 * k, AL)
    for px in (x, x + 690 * k):
        g.rect(px, y + 2395 * k, 20 * k, 5 * k, INK)
    for i, z in enumerate(Z):
        yy = y + h - (z + 10) * k
        g.rect(x + 20 * k, yy, 670 * k, 20 * k, AL)
        if i < 9:
            g.rect(x + 21 * k, yy, 668 * k, 12 * k, WOOD, INK, 0.7)
        g.txt(x + 710 * k + 21, yy + 7, f"{i + 1:02d}", 14, ACC, 650)
    g.dim(x, x + 710 * k, y, -26, "710")
    g.dim(y, y + h, x, -45, "2400", True)
    g.txt(x + 88, y + h + 23, "脚垫厚 5", 16, INK, 550, "middle")
    g.label(445, 172, "从地面量起    /    由下至上编号，层距 262，框间净高 242")
    g.table(445, 207, [91, 143, 133, 136, 134, 176, 134], LEVEL_HEAD, ROWS[::-1], 40)
    g.note(445, 698, "第 10 框为顶框，不设层板或层板托。每框前后梁各 1 根，左右侧梁各 1 根。")
    g.label(445, 755, "必须墙固    /    两根后柱各 2 处，共 4 处")
    g.note(445, 799, "墙件、垫块与锚固件按现场墙体和墙距选型。安装位置与抗拔、沿墙受力由安装方核定。")
    g.note(445, 843, "背面双 X 的 4 条钢拉带和侧洞洞板均为选配，需复核干涉和附加荷载，均不能替代墙固。")
    g.warn(909, "全程设置临时支撑。四点墙固完成、连接及承载复核通过前，禁止独立放置或加载。")
    return g


def plan_page():
    g = Page("组装", "A02", "后装式层板托与层板落位")
    g.label(48, 172, "第 01–09 层俯视示意    /    支承位置示意")
    x, y, k = 110, 267, 1.59
    for a in (0, 690):
        g.rect(x + k * a, y, 20 * k, 280 * k, AL)
        for b in (0, 260):
            g.rect(x + k * a, y + b * k, 20 * k, 20 * k, INK)
    for v in (0, 260):
        g.rect(x + 20 * k, y + v * k, 670 * k, 20 * k, AL)
    g.rect(x + k * 21, y + 22 * k, 668 * k, 236 * k, WOOD, INK, 0.9)
    for i, c in enumerate(CENTERS):
        cx = x + k * (20 + c)
        for j in range(2):
            g.rect(cx - 12 * k, y + k * (236 if not j else 20), 24 * k, 24 * k, SEAT)
            g.txt(
                cx,
                y + k * (217 if not j else 68),
                f"{'F' if not j else 'B'}{'LCR'[i]}",
                17,
                INK,
                600,
                "middle",
            )
        g.line(cx, y + k * 20, cx, y - 19, ACC, 1, "4 3")
        g.txt(cx, y - 30, str(c), 17, ACC, 650, "middle")
    g.txt(x + 20 * k, y - 29, "0", 17, ACC, 650, "middle")
    g.txt(x + 690 * k, y - 29, "670", 17, ACC, 650, "middle")
    g.txt(664, 460, "Deck    /    668 × 236 × 12", 26, INK, 700, "middle")
    g.txt(664, 504, "层板无孔，直接搁放，左右各留 1，前后各留 2", 19, INK, 500, "middle")
    g.txt(664, 552, "橙色表示 6 个后装式层板托，板面与梁顶齐平", 17, RED, 500, "middle")
    g.txt(665, 758, "正前方    /    F 为前，B 为后；L、C、R 从左至右", 19, INK, 600, "middle")
    g.note(
        48,
        820,
        "上方标注从横梁左端量起，托件中心距左端 80、335、590。每层前后各 3 只，例如 Seat_01_FL 表示第一层前梁左侧托件。",
    )
    g.warn(
        900,
        "核对 54 只托件均卡合到位，底部靠脚贴梁，托面水平。试放层板后验证防滑移和抗抬升，未通过时停止使用。",
    )
    return g


def assembly_page():
    g = Page("组装", "A04", "收料及安装顺序")
    g.table(
        48,
        150,
        [153, 203, 301, 94, 105, 488],
        HARD_HEAD,
        HARDWARE + [["墙固", "刚性墙固组件", "按墙距及基层实测选型", 4, "处", "必选，左右后柱各 2 处"]],
        37,
    )
    g.note(
        48,
        452,
        "另核对 4 根 2395 立柱、20 根 670 横梁、20 根 240 侧梁、9 块 668 × 236 × 12 层板。按同一版号清点，勿重复采购。",
    )
    steps = [
        (
            "试装一层",
            "按 A05 试装一框。侧梁两端预装双钩扣件和半圆头，双钩朝向梁端，从柱顶同时滑入两根立柱。",
        ),
        (
            "组装骨架",
            "临时支稳。从底框起先锁两侧全部半圆头，抽出扳手，再装前后梁及杯头。校方、紧固，装脚垫。",
        ),
        (
            "安装墙固",
            "两根后柱各装两组刚性墙固，安装方确认墙体、连接与防倾覆能力。任何选装拉撑均不能替代墙固。",
        ),
        (
            "后装层板托",
            "合框后从架内侧将托面上倾约 40°，对准槽口插入卡头，绕梁长 X 轴向下转至水平卡住。按 A02 核对位置。",
        ),
        (
            "搁放层板",
            "核对靠脚贴梁，托面水平、共面且低于梁顶 12。直接搁放 12 厚桦木多层板，板面应与梁顶齐平。",
        ),
        (
            "逐层验收",
            "复查 54 只层板托、80 处梁端和 4 处墙固。核实卡合、防滑移、抗抬升和整架稳定性，按批准方案复核承载。",
        ),
    ]
    for i, (title, txt) in enumerate(steps):
        y = 515 + 61 * i
        g.txt(48, y, f"{i + 1:02d}   {title}", 18, ACC, 700)
        g.txt(235, y, txt, 17, INK)
    g.warn(
        900,
        "禁止攀爬。安装用的临时支撑须保持到墙固通过验收。未核定整架、接头、层板托与墙体承载力，本示例不提供额定荷载。",
    )
    return g


def packages(profile, outline):
    """按图号整理三套清单和图纸。托件轮廓取自 Sculta 模型。"""
    tags = [
        [f"Post_{pos}", 2395, t]
        for pos, t in zip(("LF", "RF", "LB", "RB"), ("左前", "右前", "左后", "右后"))
    ]
    for i in LEVELS:
        tags += [
            [f"{kind}_{i:02d}_{where}", length, f"第 {i:02d} 框{label}"]
            for kind, where, length, label in [
                ("Beam", "F", 670, "前梁"),
                ("Beam", "B", 670, "后梁"),
                ("Side", "L", 240, "左梁"),
                ("Side", "R", 240, "右梁"),
            ]
        ]
    boards = [[f"Deck_{i:02d}", 668, 236, 12, "整板无孔", "□"] for i in range(1, 10)]
    assert len(tags) == 44 and sum(r[1] for r in tags) == 27780
    cuts = ("型材下料", CUT_HEAD, CUTS)
    ids = ("逐根编号", ["杆号", "成品长度 mm", "位置"], tags)
    holes = ("立柱孔位", HOLE_HEAD, HOLE_ROWS)
    process = ("连接工艺", ["工序", "要求 mm"], PROCESS)
    hw = ("五金单独报价", HARD_HEAD, HARDWARE)
    panel = ("层板规格", PANEL_HEAD, [BOARD])
    return [
        (
            "extrusions",
            "铝型材加工",
            [
                cuts,
                ids,
                holes,
                process,
                hw,
                (
                    "待核工艺",
                    ["项目", "要求"],
                    [
                        [
                            "型材",
                            "按 2020 截面确认槽口、配件、合金状态、表面处理及公差。成品净长 27.78 m。",
                        ],
                        [
                            "梁端",
                            "40 组三向节点，按连接工艺与立柱孔位表试装。整架螺纹按包络示意，加工按 M5 × 0.8 螺纹要求。",
                        ],
                        [
                            "层板托",
                            "18 根承板梁各 3 只，距左端 80、335、590。合框后从架内将托面上倾约 40°，插入卡头，绕梁长 X 轴向下转至水平卡住。",
                        ],
                        [
                            "报价",
                            "V 槽喉宽 6.25。托面比 8 mm 参考款降低 4 mm，底部有靠脚。按实购件复核防滑移、抗抬升和承载。",
                        ],
                    ],
                ),
            ],
            [
                extrusion_page(),
                detail(Page("铝型材厂商", "E02", "后装式层板托配合复核    /    五金单独报价"), profile, outline),
                connection_page("铝型材厂商", "E03"),
            ],
        ),
        (
            "panels",
            "板材加工",
            [
                panel,
                ("逐件验收", ["板号", "宽 mm", "深 mm", "厚 mm", "加工限制", "验收"], boards),
                (
                    "加工约定",
                    ["项目", "要求"],
                    [
                        ["成品", "桦木多层板四边封边。首件试装通过后再批量。"],
                        ["交付", "整板无孔，正反面均不预钻。DXF 仅成品轮廓。"],
                        [
                            "试配",
                            "12 厚层板直接搁放。左右各留 1，前后各留 2，板面与梁顶齐平。",
                        ],
                    ],
                ),
            ],
            [board_page()],
        ),
        (
            "assembly",
            "组装",
            [
                cuts,
                ids,
                holes,
                process,
                panel,
                (
                    "安装五金",
                    HARD_HEAD,
                    HARDWARE
                    + [["墙固", "刚性墙固组件", "按实物选配", 4, "处", "必选，左右后柱各 2 处"]],
                ),
                ("框位与标高", LEVEL_HEAD, ROWS),
                (
                    "层板托安装",
                    ["步骤", "现场核对"],
                    [
                        [
                            "配合",
                            "后装式层板托宽 24、出挑 24、无孔，底部带靠脚。V 槽喉宽 6.25，按实物试配。",
                        ],
                        ["布置", "前后梁各 3 只，距梁左端 80、335、590。共 9 层，顶框不设托件。"],
                        [
                            "卡合",
                            "先合框，从架内侧将托面向上倾约 40°，插入卡头，绕梁长 X 轴向下转至水平卡住。",
                        ],
                        [
                            "搁放",
                            "托面低于梁顶 12，较 8 mm 参考款降低 4 mm。直接搁放 12 厚桦木多层板，整板无孔。",
                        ],
                        ["验收", "核对 54 只托件的靠脚、卡合、防滑移与抗抬升能力。四点墙固必选。"],
                    ],
                ),
                (
                    "墙固与选配",
                    ["项目", "数量", "核验要求"],
                    [
                        [
                            "必选墙固",
                            "4 处",
                            "安装方按墙距及基层选型，左右后柱各两处。未复核前不得加载。",
                        ],
                        ["选配双 X", "4 条", "两组钢拉带含端件，按连接点定长。复核背缝，不代替墙固。"],
                        ["选配侧洞洞板", "按需", "另核安装、干涉与附加荷载。"],
                    ],
                ),
            ],
            [
                frame_page(),
                plan_page(),
                detail(Page("组装", "A03", "后装式层板托    /    直接搁放"), profile, outline),
                assembly_page(),
                connection_page("组装", "A05"),
            ],
        ),
    ]
