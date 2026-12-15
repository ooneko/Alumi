"""按用途拆分交付。每包按明确的文件清单生成，分厂数据不交叉引用。"""

import csv
import hashlib
import json
import shutil
from base64 import b64encode
from copy import copy
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
from concurrent.futures import ThreadPoolExecutor

import installation_view
import lists
import sheets
import viewer
import workbook
from model import FACES, JOINTS, num
from sheets import ACC, HOT, INK, PAPER, LINE, Sheet

ROLES = {
    "aluminum": ("01-铝型材厂商", "铝型材加工清单", "铝型材加工图"),
    "panels": ("02-板材厂商", "板材加工清单", "板材加工图"),
    "assembly": ("03-组装", "组装清单", "组装图"),
    "simulation": ("04-力学仿真", "有限元结果", "力学仿真报告"),
}
BASE = "交付"


def version(m):
    # 由配置和最终建模脚本生成，任何几何或参数变化都会改变对版标记。
    data = json.dumps(m.config, sort_keys=True, ensure_ascii=False) + m.script
    return "AF-" + hashlib.sha256(data.encode()).hexdigest()[:8].upper()


def role_model(m, key):
    r = copy(m)
    r.issue = version(m)
    r.recipient = ROLES[key][0].split("-", 1)[1]
    return r


def source_note(m, folder):
    s = m.section["source"]
    (folder / "截面来源.txt").write_text(
        f"{m.section['name']}    {s['author']}\n{s['repo']}\n{s['url']}\n{s['license']}    {s['license_url']}\n"
        f"{s['changes']}。用于截面示意与变长装配，尺寸需与实际供货图核实。\n",
        encoding="utf8",
    )


def csv_data(folder, name):
    with (folder / name).open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    return rows[0], rows[1:]


def tab(folder, name, file, prefix=""):
    header, rows = csv_data(folder, file)
    return name, header, [r for r in rows if not prefix or r[0][0] in prefix]


def table(g, y, head, widths, rows, step=48):
    assert sum(widths) == 1344
    for j, row in enumerate([head, *rows]):
        x = 48
        top = y + j * step
        g.rect(x, top, 1344, step - 1, INK if not j else (PAPER if j % 2 else "#fafbfc"), "none")
        for width, value in zip(widths, row):
            value = str(value)
            chars = sum(1 if ord(c) > 255 else 0.58 for c in value)
            size = min(17, (width - 25) / max(chars, 1))
            g.txt(
                x + 13,
                top + step / 2 + 6,
                value,
                size,
                "white" if j == 0 else (ACC if x == 48 else INK),
                600 if j == 0 or x == 48 else 450,
            )
            x += width


def headline(g, title, sub):
    g.txt(48, 175, title, 24, ACC, 650)
    g.note(48, 215, sub)


def memberrows(m):
    rows = []
    for a in "zxy":
        items = [r for r in m.members if r["axis"] == a]
        kind = {"z": "立柱", "x": "主梁", "y": "边梁"}[a]
        length = items[0]["length"]
        task = "直切，去毛刺"
        if a == "z" and m.drill:
            task = f"每根 {m.levels} 处 Ø{m.tap[3]} 通孔"
        if a == m.drill:
            task = f"两端攻 M{m.tap[0]} × {m.tap[1]}，有效深 ≥ {m.tap[4]}"
        rows.append(
            [
                items[0]["id"] + " – " + items[-1]["id"],
                kind,
                m.profile,
                length,
                len(items),
                length * len(items),
                task,
            ]
        )
    return rows


def metal(m, folder, root, bars, stock):
    heads = ["零件编号", "部位", "截面", "成品长 mm", "数量（根）", "合计长 mm", "加工要求"]
    rows = memberrows(m)
    g = Sheet(m, "L01", "铝型材加工清单")
    headline(
        g,
        f"{len(m.members)} 根    /    成品总长 {num(sum(i['length'] for i in m.members))} mm    /    两端 90° 直切",
        f"按 M01 加工杆件并逐根标记。锯切排程按 {len(bars)} 根 × {num(stock['length'])} mm 原料试排，供备料参考。",
    )
    table(
        g,
        251,
        heads,
        [195, 110, 140, 165, 140, 175, 419],
        [[*r[:3], num(r[3]), r[4], num(r[5]), r[6]] for r in rows],
        60,
    )
    g.label(48, 551, "01   加工与检验")
    alloy = m.section.get("alloy", "")
    g.note(
        48,
        597,
        ("合金及状态  " + alloy[:40] if alloy else "合金及状态待确认")
        + "。请先确认实物截面、壁厚、表面处理、切长和孔位公差。",
    )
    g.note(
        48,
        636,
        "检查切口垂直度和毛刺。端面攻丝时复测底孔，确认引牙余量及通止规结果。未标注的孔不加工。"
        if m.drill
        else "检查切口垂直度与毛刺。本套型材均为直切，保留原有芯孔和槽口，不另钻孔或攻丝。",
    )
    g.line(48, 686, 1392, 686, LINE)
    g.label(48, 737, "02   交付范围")
    g.note(
        48, 782, "按 P、X、Y 编号分组贴签并保护端面。截面 DXF 供确认槽口和孔形，杆件长度及工艺见 M01。"
    )
    g.note(
        48,
        821,
        "角件与五金见 L02 和 M02，单独报价，确认后供货。成品角件只核对配孔，已有孔位无需重复加工。",
    )
    g.txt(48, 897, "本版用于询价和技术复核。请在确认材料、配合、公差与首件后再批量加工。", 18, HOT, 550)
    accessory = [r for r in lists._bom(m) if r[0] in ("螺钉", "角件", "垫圈", "滑块")]
    pages = [g]
    for offset in range(0, len(accessory), 11):
        h = Sheet(m, "L" + str(2 + offset // 11).zfill(2), "配套角件与五金    /    单独报价")
        headline(
            h,
            "按规格汇总，确认后随型材配套供货",
            "螺钉长度为头下长度。滑块采用端部预装，角件的安装与配孔见 M02。",
        )
        table(
            h,
            245,
            ["类别", "名称", "规格（mm）", "数量", "单位"],
            [158, 242, 715, 115, 114],
            [r[:5] for r in accessory[offset : offset + 11]],
            47,
        )
        h.note(
            48,
            864,
            "角件配孔按 M02 逐项核对。非标螺钉可定制或修短后倒角、复验螺纹。未经确认不可向上取整或更换规格。",
        )
        h.note(48, 906, "如有同规格替代件，请提供实物安装尺寸、材料、承载与推荐扭矩资料。")
        pages.append(h)
    pages.extend([sheets.members(m), sheets.joints(m)])
    for start in range(0, len(bars), 6):
        pages.append(
            sheets.stockpage(
                m,
                bars,
                stock,
                list(enumerate(bars, 1))[start : start + 6],
                1 + start // 6,
                supplier=True,
            )
        )
    (folder / "dxf").mkdir()
    shutil.copy(root / "dxf" / (m.profile + ".dxf"), folder / "dxf")
    source_note(m, folder)
    _, columns, _ = tab(root, "", "bom.csv")
    tabs = [
        (
            "成品下料",
            [*heads, "原型", "合金及状态", "两端切角"],
            [[*row, m.section["name"], alloy or "待确认", "90°"] for row in rows],
        ),
        tab(root, "锯切顺序", "cuts.csv"),
        tab(root, "型材钻孔与攻丝", "machining.csv", "PXY"),
        ("五金单列报价", columns, accessory),
        tab(root, "角件配孔核对", "machining.csv", "J"),
    ]
    return pages, tabs


def board(m, folder, root):
    heads = ["件号", "板件", "材料", "宽 mm", "高 mm", "厚 mm", "数量", "孔数", "通孔 Ø mm"]
    rows = []
    for p in m.panels:
        rows.append(
            [
                p["id"],
                FACES[p["face"]],
                p["label"],
                p["width"],
                p["height"],
                p["thickness"],
                1,
                len(p["holes"]),
                p["diameter"],
            ]
        )
    g = Sheet(m, "B00", "板材加工清单")
    count = sum(len(p["holes"]) for p in m.panels)
    if rows:
        headline(
            g,
            f"{len(rows)} 块板    /    共 {count} 个通孔",
            "一件一图，按表中成品尺寸交付。图号与 DXF 文件名一致。每块板以图示左下角为基准，向右为 U，向上为 V。",
        )
        table(g, 250, heads, [112, 128, 274, 150, 150, 130, 105, 105, 190], rows, 58)
        (folder / "dxf").mkdir()
        for p in m.panels:
            shutil.copy(root / "dxf" / (p["id"] + ".dxf"), folder / "dxf")
        g.label(48, 733, "加工与交付")
        g.note(
            48,
            781,
            "按逐孔坐标表和分件图核对孔位。孔径为成品尺寸，DXF 单位 mm，比例 1∶1。板材厂只需加工板件。",
        )
        g.note(
            48,
            822,
            "开料前确认材质、颜色、纹向、封边与成品公差。板面贴签并保护，透明板保留保护膜，孔口清理毛刺。",
        )
        g.txt(
            48,
            896,
            "本版用于询价与复核。任何板厚、孔径或孔位变更须先确认，再更新图纸与开料数据。",
            18,
            HOT,
            550,
        )
    else:
        headline(g, "本方案无板件    /    数量 0", "无需板材报价、开料或打孔。本页仅用于对版。")
    coords = [
        [p["id"], i, u, v, p["diameter"], "贯通"]
        for p in m.panels
        for i, (u, v) in enumerate(p["holes"], 1)
    ]
    return [g] + [sheets.panel(m, p, fabrication=True) for p in m.panels], [
        ("开料清单", heads, rows),
        ("逐孔坐标", ["件号", "序号", "距左边 U mm", "距底边 V mm", "孔径 mm", "孔深"], coords),
    ]


def assembly(m, folder, root, bounds, steps, bars, stock):
    rows = list(lists._bom(m))
    pages = []
    for offset in range(0, len(rows), 13):
        g = Sheet(m, f"K{offset // 13 + 1:02d}", "组装点收清单")
        headline(
            g,
            f"{len(m.members)} 根型材    /    {len(m.panels)} 块板    /    {len(m.brackets)} 只角件    /    {len(m.fasteners)} 个紧固点",
            "本清单用于点收和装配，不重复采购。零件编号与逐点配套关系详见组装清单，先核对图册版本。",
        )
        table(
            g,
            250,
            ["类别", "名称", "规格（mm）", "应收", "单位", "实收", "复核"],
            [115, 240, 597, 96, 88, 110, 98],
            [[*r[:5], "", ""] for r in rows[offset : offset + 13]],
            43,
        )
        g.note(
            48,
            914,
            "按各部件编号点收并记录差异。先确认加工件尺寸和配合，再试装一角。未复核实际承载与锚固前禁止加载。",
        )
        pages.append(g)
    image = b64encode((root / "preview.png").read_bytes()).decode()
    steps = steps.copy()
    steps[1] = (
        "分拣与编号",
        f"核对 {len(m.members)} 根型材及各配件编号。P 为柱，X 为前后梁，Y 为左右梁，分层摆放。",
    )
    steps[2] = ("进料检查", "核实杆件成品长、孔位和端面状态。检查滑块能否顺畅入槽、螺钉能否充分啮合。")
    pages.extend(
        [
            sheets.overview(m, image, bounds),
            *installation_view.pages(m),
            sheets.joints(m),
            sheets.assembly(m, steps, installation=True),
        ]
    )
    tabs = [
        tab(root, "点收总表", "bom.csv"),
        (
            "逐件核对",
            ["编号", "名称", "规格与配套", "点收", "安装", "复核"],
            [[p["id"], p["name"], p["spec"], "", "", ""] for p in m.parts],
        ),
        tab(root, "紧固点", "fasteners.csv"),
        (
            "角件定位",
            ["角件", "类型", "横梁", "立柱", "安装方向"],
            [
                [j["id"], JOINTS[j["type"]], j["member"], j["post"], "梁上侧" if j["up"] else "梁下侧"]
                for j in m.brackets
            ],
        ),
    ]
    if m.panels:
        tabs.append(tab(root, "板件定位", "machining.csv", "B"))
    (folder / "安装说明.md").write_text(
        f"组装用    ·    {m.issue}\n\n" + lists._assembly(m, bars, stock, steps, install_only=True),
        encoding="utf8",
    )
    # 仅嵌入装配参数，避免附带商家链接等工程信息。
    config = {
        key: m.config[key]
        for key in ("name", "profile", "frame", "joints", "panels")
        if key in m.config
    }
    config["load"] = {
        "payload_kg": m.mechanical["load"]["payload_kg"],
        "case": m.mechanical["load"]["case"],
    }
    viewer.write_html(
        folder / "三维装配.html",
        root / "model.glb",
        config,
        m.parts,
        title=m.name,
        summary=f"{m.issue}   ·   请按组装图册点收",
    )
    source_note(m, folder)
    return pages, tabs


def package(root, key, pdf):
    stem, _, title = ROLES[key]
    folder = root / BASE / stem
    printed = pdf and sheets.print_pdf(folder)
    (folder / "book.html").rename(folder / (title + ".html"))
    if printed:
        (folder / "book.pdf").rename(folder / (title + ".pdf"))
    elif (folder / "book.pdf").exists():
        (folder / "book.pdf").unlink()
    with ZipFile(root / BASE / (stem + ".zip"), "w", ZIP_DEFLATED, compresslevel=5) as archive:
        for p in sorted(folder.rglob("*")):
            if p.is_file() and (p.name != title + ".html" or not printed):
                archive.write(p, Path(stem) / p.relative_to(folder))
    return printed


def write(root, m, bounds, steps, bars, stock, pdf):
    keys = ["aluminum", "panels", "assembly"]
    if m.simulation:
        keys.append("simulation")
    for key in keys:
        model = role_model(m, key)
        stem, tabletitle, title = ROLES[key]
        folder = root / BASE / stem
        folder.mkdir(parents=True)
        if key == "aluminum":
            pages, tabs = metal(model, folder, root, bars, stock)
        elif key == "panels":
            pages, tabs = board(model, folder, root)
        elif key == "assembly":
            pages, tabs = assembly(model, folder, root, bounds, steps, bars, stock)
        else:
            import simulation_report

            pages, tabs = simulation_report.generate(model, folder, root)
        subtitle = f"{m.name}    /    {model.issue}    /    设计复核版    /    长度 mm"
        workbook.write(folder / (tabletitle + ".xlsx"), tabletitle, subtitle, tabs)
        sheets.book(folder, pages, f"{m.name} · {title} · {model.issue}")
    with ThreadPoolExecutor(max_workers=2) as pool:
        status = list(pool.map(lambda key: package(root, key, pdf), keys))
    return {k: v for k, v in zip(keys, status)}
