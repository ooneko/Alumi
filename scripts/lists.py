"""从装配对象生成物料、切割、孔位、紧固点和装配说明。"""

import csv
import html
import math
from collections import Counter, defaultdict
from pathlib import Path

from model import FACES, JOINTS, num
from mechanics import LABELS


def _csv(path, headings, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(headings)
        writer.writerows(rows)


def _bom(m):
    groups = defaultdict(list)
    member = {a["id"]: a for a in m.members}
    slot, lip, b, t, d, leg, width, thick, q, wt, od, reach = m.kit
    for part in m.parts:
        uid, group, name, spec = (part[k] for k in ("id", "group", "name", "spec"))
        unit, note = "件", ""
        if uid in member:
            unit, name = "根", m.section["name"]
            axis = member[uid]["axis"]
            note = (
                ("柱横钻" if m.drill else "通高")
                if axis == "z"
                else (axis.upper() + " 向 · " + ("两端攻丝" if axis == m.drill else "平切"))
            )
        elif group == "板材":
            unit, note = "块", "按编号核对板件孔图"
        elif group == "角件":
            spec = f"{leg} × {leg} × {width}，厚 {thick}，孔 Ø{num(d + 0.6)}，距外角 {q}"
            note = "定制或等效采购，核对角件朝向、安装工具空间与承载"
        elif group in ("螺钉", "垫圈", "滑块"):
            spec = spec.rsplit(" · ", 1)[0]
            if group == "螺钉":
                note = "头下长度，槽用规格可能需定制或修短"
            elif group == "滑块":
                note = f"沿槽长 × 宽 × 厚，槽喉 {slot}，从端部预装"
            else:
                note = "外径 × 厚度，内孔按配套螺钉核对"
        groups[group, name, spec, unit, note].append(uid)
    order = ("立柱", "横梁", "角件", "板材", "螺钉", "垫圈", "滑块")
    for group, name, spec, unit, note in sorted(groups, key=lambda k: order.index(k[0])):
        ids = groups[group, name, spec, unit, note]
        yield group, name, spec, len(ids), unit, " ".join(ids), note


def _cuts(m, bars, stock):
    members = {item["id"]: item for item in m.members}
    names = {p["id"]: p["name"] for p in m.parts}
    length, kerf, trim = (stock[k] for k in ("length", "kerf", "trim"))
    for i, bar in enumerate(bars, 1):
        cursor = trim
        for j, uid in enumerate(bar["pieces"], 1):
            part = members[uid]
            cursor += part["length"]
            yield (
                f"R{i:02}",
                m.profile,
                num(length),
                num(trim),
                j,
                uid,
                names[uid],
                part["axis"].upper(),
                num(part["length"]),
                "90°",
                num(kerf),
                num(cursor),
                num(bar["left"]) if j == len(bar["pieces"]) else "",
            )
            cursor += kerf


def _machining(m):
    d, pitch, pilot, clearance, depth, L, tw, od = m.tap
    if m.drill:
        a, u = ("X", "Y") if m.drill == "x" else ("Y", "X")
        for member in m.members:
            uid = member["id"]
            if member["axis"] == "z":
                for i, z in enumerate(m.zs, 1):
                    yield (
                        uid,
                        i,
                        "穿柱通孔",
                        f"柱底、{u} 坐标较小侧",
                        f"{u} / Z",
                        num(m.s / 2),
                        num(z),
                        a,
                        num(clearance),
                        "贯穿",
                        "",
                        "",
                        "沿槽中心线，对准梁心",
                    )
            elif member["axis"] == m.drill:
                for i, end in enumerate(("小", "大"), 1):
                    yield (
                        uid,
                        i,
                        "梁端攻丝",
                        f"{a} 坐标较{end}端面中心",
                        f"{u} / Z",
                        0,
                        0,
                        a,
                        num(pilot),
                        "原有通芯孔",
                        f"M{d} × {pitch}",
                        depth,
                        "实测底孔并确认适合切削丝锥，预留引牙行程，用通止规复核",
                    )
    _, _, _, _, d, leg, width, thick, q, *_ = m.kit
    for j in m.brackets:
        for i, contact in enumerate((j["member"], j["post"]), 1):
            yield (
                j["id"],
                i,
                "角件配孔",
                f"贴 {contact} 面，外角线和侧缘",
                "沿肢 / 沿宽",
                q,
                num(width / 2),
                "垂直贴合面",
                num(d + 0.6),
                "贯穿",
                "",
                "",
                f"{JOINTS[j['type']]}，肢长 {leg}，宽 {width}，厚 {thick}，成品件核孔即可",
            )
    for p in m.panels:
        axes = " / ".join(p["axes"].upper())
        normal = next(k for k in "XYZ" if k not in axes)
        for i, (u, v) in enumerate(p["holes"], 1):
            yield (
                p["id"],
                i,
                "板材通孔",
                "板图左下角，两轴正向",
                axes,
                num(u),
                num(v),
                normal,
                num(p["diameter"]),
                "贯穿",
                "",
                "",
                f"{FACES[p['face']]}，{p['label']} {num(p['width'])} × {num(p['height'])} × {num(p['thickness'])}",
            )


def _panel_rail(m, panel, fastener):
    """板件滑块落在对应横梁的外侧槽。用板内两轴及安装面确定唯一横梁。"""
    along, across = panel["axes"]
    i, j = "xyz".index(across), "xyz".index(fastener["axis"])
    at = fastener["at"]
    matches = [
        p
        for p in m.members
        if p["axis"] == along
        and abs(p["at"][i] - at[i]) < 0.001
        and abs(p["at"][j] + fastener["sign"] * m.s / 2 - at[j]) < 0.001
    ]
    if len(matches) != 1:
        raise ValueError(f"无法确认 {panel['id']} 的滑块所在槽")
    return matches[0]


def _fasteners(m):
    panels = {p["id"]: p for p in m.panels}
    members = {p["id"]: p for p in m.members}
    for f in m.fasteners:
        idx, target = f["id"], f["target"]
        face = ("正" if f["sign"] > 0 else "负") + f["axis"].upper()
        if f["nut"]:
            rail = (
                _panel_rail(m, panels[target], f) if target in panels else members[target.split("·")[1]]
            )
            axis = rail["axis"]
            k = "xyz".index(axis)
            location = rail["id"], face, f"{axis.upper()} 坐标较小端", num(f["at"][k] - rail["at"][k])
        else:
            location = ("", "", "", "")
        yield (
            "S" + idx,
            target,
            f"M{f['m']}",
            num(f["length"]),
            "W" + idx,
            f["washer"],
            "N" + idx if f["nut"] else "",
            *location,
            face,
            *map(num, f["at"]),
        )


def _steps(m, bars, stock):
    n = len(m.fasteners)
    nuts = sum(f["nut"] for f in m.fasteners)
    a = m.drill or "x"
    side, other = ("前后", "Y") if a == "x" else ("左右", "X")
    d, pitch, pilot, clear, depth, *_ = m.tap
    holes = (
        f"四柱沿 {a.upper()} 各钻 {m.levels} 个 Ø{num(clear)} 通孔，{a.upper()} 梁两端攻 M{d} × {pitch}，有效深 {depth}。"
        if m.drill
        else "梁柱切口修平，按角件图核对肢厚、孔距、安装方向和工具空间。"
    )
    attach = (
        (
            "外贴板安装",
            f"先试配 {len(m.panels)} 块板，检查孔位与伸缩余量。逐孔加垫，从中间向两端对称紧固。",
        )
        if m.panels
        else ("检查外廓", "本方案未设板件。检查外露五金与支承面净空，确认槽内没有遗留滑块。")
    )
    status = m.mechanical["status"]
    gate = {
        "fail": "初算超限，暂停投产并修改方案。",
        "review": "初算待复核，补齐许用数据。",
        "pass": "所列初算项目满足，另核侧向稳定。",
    }[status]
    cutting = f"按下料表切 {len(bars)} 根原料，每端修 {num(stock['trim'])}，每件留锯缝 {num(stock['kerf'])}。标记 {len(m.members)} 根杆件。"
    if len(cutting) > 64:
        cutting = f"按下料表切 {len(bars)} 根原料，计入修边和锯缝，逐件标记 {len(m.members)} 根杆件。"
    return [
        ("核料与试装", f"{gate}核对 {m.profile} 实物槽形，试装一角并检查螺钉啮合。"),
        ("下料与编号", cutting),
        ("加工与检验", holes),
        (
            "预装滑块",
            f"依紧固表从端部装入 {nuts} 只滑块，按杆号、槽面和距起端位置分配，封端前逐槽点数。",
        ),
        (
            "拼装分框",
            f"平放拼出{side}两片框。按柱底基准定位 {m.levels} 层 {a.upper()} 梁，先松装，核对层高。",
        ),
        (
            "合框与校方",
            f"支稳两片框，用 {other} 梁相连。复测平面对角线约 {math.hypot(m.w, m.d):.1f}，找正后分轮对称锁紧。",
        ),
        attach,
        ("终检与交付", f"逐点复核 {n} 套螺钉和平垫。复核支承、防倾覆与实际承载，未通过前禁止加载。"),
    ]


def _assembly(m, bars, stock, steps, *, install_only=False):
    slot, lip, b, t, d, leg, width, thick, q, wt, od, reach = m.kit
    screws = Counter((f["m"], f["length"]) for f in m.fasteners)
    washers = Counter((f["m"], f["washer"]) for f in m.fasteners)
    nuts = sum(f["nut"] for f in m.fasteners)
    status = m.mechanical["status"]
    names = {p["id"]: p for p in m.members}
    lines = [
        f"# {html.escape(m.name)} · 装配说明",
        "",
        f"框架外廓 {num(m.w)} × {num(m.d)} × {num(m.h)} mm，{m.levels} 层。外贴板、垫圈和螺钉头另占空间。下文及各表尺寸均用 mm 表示。",
        "",
        f"**静载初算 · {LABELS[status]}**",
        *[f"- {w}" for w in m.mechanical["warnings"]],
        "",
        "超限时停止投产，先修改并重算。待复核时先补齐数据。所有方案均需单独核实侧向稳定、锚固、板厚与跨度、开孔削弱及实际接头性能，确认后方可加工和加载。",
        "",
        "## 装配顺序",
        "",
        *[f"{i}. **{title}**　{body}" for i, (title, body) in enumerate(steps, 1)],
        "",
        "## 基准与备料",
        "",
        "- 站在正前方，原点在框架左前下角。X 向右，Y 向后，Z 向上。P01 左前、P02 右前、P03 左后、P04 右后。按柱底向上逐层编号，每层 X 梁按前、后排序，Y 梁按左、右排序。",
        f"- 柱底起算，各层梁中心标高依次为 {'、'.join(map(num, m.zs))}。X 向用{JOINTS[m.joints['x']]}，Y 向用{JOINTS[m.joints['y']]}。",
        f"- 型材 {m.profile}，{m.section['name']}，槽喉 {slot}，唇厚 {lip}，槽底深 {m.section['slot_depth_mm']}。采购前核对实际型材、配合件与孔位。先用余料完成一角试配。",
        "- 备平整平台、夹具、角尺、卷尺、卡尺、内六角工具和经校验的扭矩工具。锯切与钻孔时支承并夹牢工件，佩戴护目和听力防护，按材料做好排屑、吸尘。停机后清屑，修除毛刺。",
        "",
        "## 原料排程",
        "",
        f"备 {len(bars)} 根长 {num(stock['length'])} 的原料，每端修边 {num(stock['trim'])}，每件扣一道 {num(stock['kerf'])} 锯缝。按长度降序首次适应排料。修边量须覆盖修边本身的锯耗。应核对实测锯路及末端夹持余量，必要时增加修边量重新排料。",
        "",
        "| 原料 | 锯切顺序与成品长 | 可用余料 |",
        "|---|---|---:|",
    ]
    if install_only:
        lines = lines[: lines.index("## 原料排程")]
        lines.extend(
            [
                "## 到货点收",
                "",
                "- 依组装清单逐项点收，按件号分区摆放。外协加工件到场后核对尺寸、孔位和表面状态，有偏差先联系供方。",
            ]
        )
    for i, bar in enumerate([] if install_only else bars, 1):
        pieces = " → ".join(f"{uid} ({num(names[uid]['length'])})" for uid in bar["pieces"])
        lines.append(f"| R{i:02} | {pieces} | {num(bar['left'])} |")
    lines.extend(
        [
            "",
            "本清单只供点收与装配，勿重复下单。底层和顶层梁需要的滑块请在合框前全部穿入。"
            if install_only
            else "按 `cuts.csv` 从同一原料起端放样。锯缝起点为靠成品侧锯路边缘，已计入起端修边和前面锯缝。90° 平切，首件复测长度及垂直度后再批量切。划出起端、轴向及面向，逐件贴号。",
            "",
            "## 五金与接头",
            "",
            f"- `bom.csv` 汇总成品件，原料根数另见排程。内六角螺钉共 {len(m.fasteners)} 只，"
            + "、".join(
                f"M{size} × {num(length)} 共 {count} 只"
                for (size, length), count in sorted(screws.items())
            )
            + "。",
            "- 加大平垫置于螺钉头下，"
            + "、".join(
                f"M{size} 用 {washer} 共 {count} 片"
                for (size, washer), count in sorted(washers.items())
            )
            + "。确认跨槽承压、垫片内径与板边支承。",
            f"- 预装 M{d} 滑块 {nuts} 只，沿槽长 × 宽 × 厚为 {2 * d + 4} × {b} × {t}。按 `fasteners.csv` 将同一槽的滑块从杆件端部按位置顺序推入，先推进离入口最远的一只。未合框前同时装好板件滑块。",
            "- 紧固表的 S、W、N 同号配套。槽面按外法线标识，滑块中心距从所在杆件的小坐标端量起。参考点为槽口表面中心或穿柱连接的梁端中心，螺钉头位于所列朝向一侧。",
            f"- 槽螺钉头下长 = 夹持件厚 + 平垫 {wt} + 槽内伸入 {reach}。长度可能非标，按实测值定制或由供应方修短、倒角并复验螺纹。逐一确认有效啮合且不顶槽底，禁止简单向上取整。",
            f"- 共 {len(m.brackets)} 只角件。每只角件配两套 M{d} × {num(thick + wt + reach)} 螺钉、平垫和滑块，一肢贴梁、一肢贴柱。肢长 {leg}、宽 {width}、厚 {thick}，两孔 Ø{num(d + 0.6)} 分别距外角线 {q}，沿宽居中。按模型定制或采购经核实的等效件。",
        ]
    )
    if m.drill:
        size, pitch, pilot, clear, depth, length, tw, _ = m.tap
        lines.append(
            f"- 穿柱连接 {len(m.fasteners) - nuts} 处。柱沿 {m.drill.upper()} 轴贯钻 Ø{num(clear)}，孔位取槽中线和梁中心标高。梁两端核对原芯孔 Ø{num(pilot)}，切削攻丝 M{size} × {pitch}，每端有效牙深 {depth}，另留引牙行程。清屑并用通止规检验。M{size} × {length} 螺钉配 {tw} 厚平垫后，名义伸入梁端 {num(length - m.s - tw)}。端攻按工艺标注执行，三维中杆部以小径光杆简化，未生成螺旋牙。"
        )
    lines.extend(
        [
            "",
            "| 角件 | 连接件类型 | 梁 / 柱 | 安装侧 |",
            "|---|---|---|---|",
            *[
                f"| {j['id']} | {JOINTS[j['type']]} | {j['member']} / {j['post']} | 梁{'上' if j['up'] else '下'}侧 |"
                for j in m.brackets
            ],
            "",
            "拼框时给所有螺钉留出调整量，检查角件朝向与扳手空间。用夹具或临时支撑防止侧倒。对照平面两条对角线，复测各立面方正、层高和柱垂直度。按实际供应商对材料、螺纹、润滑及垫圈的规定分轮锁紧，记录扭矩与标记。未给定的配合公差及紧固扭矩应在加工前确定。",
        ]
    )
    if m.panels:
        lines.extend(
            [
                "",
                "## 板件定位",
                "",
                "`machining.csv` 逐孔列出加工数据。板图左下角定为局部原点，U 向图右，V 向图上，分别沿所列装配轴的正方向。按轴向作记号，避免从外侧观察造成镜像。板的两向起边均距对应框边一个内缩量。孔贯穿板厚，滑块装在横梁外槽。",
                "",
                "| 板号与材质 | 宽 × 高 × 厚 | U / V | 内缩 | 孔数 × 孔径 | 单边径向余量 | 配套螺钉 |",
                "|---|---|---|---:|---|---:|---|",
            ]
        )
        for p in m.panels:
            w, h, th, dia = (p[k] for k in ("width", "height", "thickness", "diameter"))
            count = len(p["holes"])
            lines.append(
                f"| {p['id']} {FACES[p['face']]} · {p['label']} | {num(w)} × {num(h)} × {num(th)} | {' / '.join(p['axes'].upper())} | {num(p['inset'])} | {count} × Ø{num(dia)} | {num((dia - d) / 2)} | M{d} × {num(th + wt + reach)} 共 {count} 只 |"
            )
        lines.append("")
        for p in m.panels:
            us, vs = zip(*p["holes"])
            count = len(set(us))
            lines.append(
                f"- {p['id']} 两排孔的 V 坐标为 {num(min(vs))}、{num(max(vs))}，每排 {count} 孔，U 从 {num(min(us))} 至 {num(max(us))} 等距布置。逐孔尺寸按加工表。"
            )
        lines.extend(
            [
                "",
                "先复核边距、板厚与孔位。按材料要求用垫板支承加工，去毛刺并检查裂纹。孔的单边径向余量为孔径与螺钉公称直径差的一半。按材料与铝框线膨胀系数之差、温差及距定位点长度估算相对位移，另计装配偏差和湿胀。余量不足时先改孔型或固定方式并更新图纸。",
                "",
                "底板如有，应在可靠支撑下先装，给底部螺钉头留净空。其余板逐块托稳，所有螺钉先手拧定位，再从中间向两端均匀紧固。塑料板须按板材供应商要求留滑移余量，避免过压开裂，增设隔套或软垫时重新核对头下长度。禁止借紧固力强拉错位孔。",
            ]
        )
    lines.extend(
        [
            "",
            "## 终检",
            "",
            "逐项对照清单检查漏装、松动和干涉。确认底部稳定、支承与锚固可靠，检查板件滑移及边缘防护。完成承载复核后，按批准方案在隔离区域分级检验，出现异响、异常挠度或滑移立即停止。保存尺寸、紧固和复检记录。",
            "",
        ]
    )
    text = "\n".join(lines)
    if install_only:
        text = (
            text.replace("`bom.csv` 汇总成品件，原料根数另见排程", "组装清单的“点收总表”汇总成品件")
            .replace("`fasteners.csv`", "组装清单的“紧固点”页")
            .replace("`machining.csv` 逐孔列出加工数据。", "组装清单的“板件定位”页列出逐孔位置。")
            .replace("逐孔尺寸按加工表。", "逐孔位置见组装清单。")
        )
    return text


def write(folder, m, bars, stock):
    """写入一份中文装配说明及四张明细表，返回供图册使用的简版步骤。"""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    _csv(
        folder / "bom.csv", ("类别", "名称", "规格（mm）", "数量", "单位", "零件编号", "说明"), _bom(m)
    )
    _csv(
        folder / "cuts.csv",
        (
            "原料号",
            "型材",
            "原料长mm",
            "每端修边mm",
            "锯切顺序",
            "杆号",
            "名称",
            "轴向",
            "成品长mm",
            "切角",
            "锯缝mm",
            "锯缝起点距原料起端mm",
            "整根可用余料mm",
        ),
        _cuts(m, bars, stock),
    )
    _csv(
        folder / "machining.csv",
        (
            "零件编号",
            "孔序",
            "工序",
            "局部基准",
            "U与V方向",
            "U坐标mm",
            "V坐标mm",
            "孔轴",
            "孔径或底孔mm",
            "孔深方式",
            "螺纹及螺距",
            "有效牙深mm",
            "说明",
        ),
        _machining(m),
    )
    _csv(
        folder / "fasteners.csv",
        (
            "螺钉编号",
            "安装位置",
            "公称螺纹",
            "头下长mm",
            "垫圈编号",
            "垫圈外径与厚度mm",
            "滑块编号",
            "滑块所在杆",
            "槽面",
            "起端",
            "滑块中心距起端mm",
            "螺钉头朝向",
            "参考点Xmm",
            "参考点Ymm",
            "参考点Zmm",
        ),
        _fasteners(m),
    )
    steps = _steps(m, bars, stock)
    (folder / "assembly.md").write_text(_assembly(m, bars, stock, steps), encoding="utf-8")
    return steps
