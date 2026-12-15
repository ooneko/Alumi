"""从同一装配定义生成几何、下料、加工特征及静力输入。所有长度均为 mm。"""

import math
import json
from pathlib import Path
import mechanics
import materials
import conditions

ROOT = Path(__file__).resolve().parents[1]
MATERIALS = {
    "plywood": ("多层板", 650, "0.84,0.65,0.42", 1),
    "mdf": ("密度板", 740, "0.65,0.49,0.34", 1),
    "polycarbonate": ("透明聚碳酸酯板", 1200, "0.29,0.64,0.71", 0.44),
    "acrylic": ("透明亚克力板", 1180, "0.49,0.75,0.89", 0.4),
    "aluminum": ("铝板", 2700, "0.59,0.64,0.68", 1),
}
FACES = {
    "top": "顶板",
    "bottom": "底板",
    "left": "左板",
    "right": "右板",
    "front": "前板",
    "back": "背板",
}
JOINTS = {"tap": "穿柱螺钉＋梁端攻丝", "angle": "直角件", "gusset": "带肋加强角件"}
# 槽口 / 唇厚 / 滑块宽厚 / 槽螺钉 / 角件边长、宽、厚、孔距 / 垫圈厚、外径 / 槽内伸入
KITS = {
    "E2020": (6.25, 1.8, 8, 3, 4, 26, 18, 3, 17, 1, 13, 5),
    "E3030": (8, 2, 12, 5, 6, 36, 26, 4, 24, 1.5, 16, 7.5),
    "E4040": (8, 4.5, 13, 5.5, 6, 40, 34, 5, 27, 1.5, 18, 10.5),
}
# 螺纹、牙距、底孔、公称通孔、有效牙深、螺钉长、垫圈厚及外径
TAPS = {
    "E2020": (5, 0.8, 4.2, 5.5, 12, 30, 1.5, 14),
    "E3030": (8, 1.25, 6.8, 9, 18, 45, 2, 18),
    "E4040": (8, 1.25, 6.8, 9, 18, 55, 2, 20),
}
AL = 'mat("anodized",color=(0.77,0.81,0.84),metallic=0.54,roughness=0.34)'
BLACK = 'mat("oxide",color=(0.14,0.19,0.22),metallic=0.48,roughness=0.34)'
ZN = 'mat("zinc",color=(0.55,0.61,0.64),metallic=0.56,roughness=0.38)'
TEAL = 'mat("bracket",color=(0.15,0.39,0.43),metallic=0.45,roughness=0.4)'


def num(v):
    return f"{v:.6f}".rstrip("0").rstrip(".") or "0"


def vec(pt):
    return "(" + ",".join(num(v) for v in pt) + ")"


def loop(points):
    return "[" + ",".join(map(vec, points)) + "]"


def checked(obj, keys, required=()):
    if not isinstance(obj, dict):
        raise ValueError("配置必须为 JSON 对象")
    extra, missing = set(obj) - set(keys), set(required) - set(obj)
    if extra or missing:
        raise ValueError(f"多余字段 {sorted(extra)}，缺少字段 {sorted(missing)}")


def scalar(value, key, low, high):
    if type(value) not in (int, float) or not low <= value <= high:
        raise ValueError(f"{key} 应在 {low} 至 {high} 范围内")
    return value


def shift(pt, axis, amount):
    return tuple(x + (amount if i == axis else 0) for i, x in enumerate(pt))


def rounded(v):
    return round(v, 4)


class Design:
    def __init__(self, c):
        checked(
            c,
            [
                "name",
                "profile",
                "frame",
                "joints",
                "panels",
                "load",
                "stock",
                "simulation",
                "lateral",
                "properties",
                "allow_estimates",
            ],
            ["profile", "frame", "load", "joints"],
        )
        self.config = c
        self.name = c.get("name", "四柱框架")
        if (
            not isinstance(self.name, str)
            or not self.name.strip()
            or len(self.name) > 32
            or not self.name.isprintable()
        ):
            raise ValueError("请提供 1–32 字的项目名称")
        self.profile = k = c["profile"]
        if not isinstance(k, str) or k not in KITS:
            raise ValueError("profile 可选 E2020、E3030、E4040")
        self.section = json.loads(
            (ROOT / "assets" / "profiles" / (k + ".json")).read_text(encoding="utf8")
        )
        self.s = s = int(self.section["size"])
        self.kit, self.tap = KITS[k], TAPS[k]
        self.joints = j = c["joints"]
        checked(j, "xy", "xy")
        if any(not isinstance(t, str) or t not in JOINTS for t in j.values()):
            raise ValueError("joints.x / y 仅支持 tap、angle、gusset")
        if j["x"] == j["y"] == "tap":
            raise ValueError("同高双向穿柱螺钉会相撞，请将一向改为角件")
        self.drill = next((a for a in "xy" if j[a] == "tap"), None)
        self.panels, self.parts, self.members, self.fasteners, self.brackets = [], [], [], [], []
        self._lines, self._cache = ['units("mm")'], {}
        if not isinstance(c.get("panels", []), list):
            raise ValueError("panels 应为数组")
        axes = ("width", "depth", "height")
        checked(c["frame"], [*axes, "levels", "reference"], axes)
        self.frame = f = c["frame"].copy()
        reference = f.pop("reference", "frame")
        if reference not in ("frame", "overall"):
            raise ValueError("frame.reference 应为 frame 或 overall")
        self.target = None
        if reference == "overall":
            self.target = [scalar(f[a], a, 6 * s, 12000) for a in axes]
            # 角件在内侧，穿柱螺钉两头各占一组垫圈与圆柱头。每块外贴板单独占一侧。
            if self.drill:
                key = axes["xy".index(self.drill)]
                f[key] -= 2 * (self.tap[0] + self.tap[6])
            for panel in c.get("panels", []):
                if (
                    not isinstance(panel, dict)
                    or not isinstance(panel.get("face"), str)
                    or panel["face"] not in FACES
                ):
                    raise ValueError("请检查板件安装面")
                key = {
                    "left": "width",
                    "right": "width",
                    "front": "depth",
                    "back": "depth",
                    "top": "height",
                    "bottom": "height",
                }[panel["face"]]
                f[key] -= scalar(panel.get("thickness"), "板厚", 1, 60) + self.kit[4] + self.kit[9]
            for key in axes:
                f[key] = rounded(f[key])
        self.w, self.d, self.h = [scalar(f[a], a, 6 * s, 12000) for a in ("width", "depth", "height")]
        self.levels = n = f.get("levels", 2)
        if type(n) is not int or not 2 <= n <= 6 or (self.h - s) / (n - 1) < s + 2 * self.kit[5] + 6:
            raise ValueError("水平框需 2–6 层，层间净距至少容纳两只角件和 6 mm 余量")
        self.zs = [rounded(s / 2 + i * (self.h - s) / (n - 1)) for i in range(n)]
        for p in c.get("panels", []):
            self.panel(p)
        self.simulation = c.get("simulation", False)
        allow = c.get("allow_estimates", False)
        if not isinstance(self.simulation, bool) or not isinstance(allow, bool):
            raise ValueError("simulation 与 allow_estimates 应为布尔值")
        if not isinstance(c.get("properties", {}), dict) or not isinstance(c["load"], dict):
            raise ValueError("properties、load 必须是对象")
        props = c.get("properties", {}).copy()
        if props.pop("profile", k) != k:
            raise ValueError("参数表与当前型材不匹配，换型后须重新填写")
        missing = []
        for field, label in [
            ("source", "数据来源"),
            ("alloy", "合金及状态"),
            ("area_mm2", "截面积 A"),
            ("ix_mm4", "惯性矩 I"),
            ("wx_mm3", "截面模量 W"),
            ("E_MPa", "弹性模量 E"),
            ("allowable_MPa", "材料许用应力"),
        ]:
            v = props.get(field, c["load"].get(field))
            if field in ("ix_mm4", "wx_mm3") and v is None:
                v = props.get(field.replace("x", "y"))
            if v is None or (isinstance(v, str) and not v.strip()):
                missing.append(label)
        if not any(props.get(x) for x in ("kg_per_m", "m_per_kg", "density_kg_m3")):
            missing.append("米重 kg/m、每公斤长度 m/kg 或密度 kg/m³")
        if not c["load"].get("joint_allowable_N"):
            missing.append("单端接头许用力")
        self.missing = missing
        self.section, load, self.property_notes = materials.resolve(self.section, c["load"], props)
        self.mechanical = mechanics.check(
            f, self.section, load, {p["face"]: p["mass"] for p in self.panels}
        )

        self.lateral, self.lateral_missing = ({}, [])
        if self.simulation:
            self.lateral, self.lateral_missing = conditions.resolve(self, c.get("lateral", {}), allow)
        self.skeleton()
        self.script = "\n".join(self._lines) + "\n"

    def part(self, uid, group, name, spec, expr, mat):
        self.parts.append(dict(id=uid, group=group, name=name, spec=spec))
        self._lines.append(f"{uid} = {expr} | {mat}")

    def cached(self, expr):
        if expr not in self._cache:
            ref = f"_shape{len(self._cache)}"
            self._cache[expr] = ref
            self._lines.append(f"{ref} = {expr}")
        return self._cache[expr]

    def fasten(self, target, at, axis, sign, grip, rail=None):
        """at 位于槽口外表面或梁端与柱贴合面；正向沿螺钉头外法线。rail 为槽轴。"""
        slot, lip, b, t, m, leg, bw, bt, q, tw, od, reach = self.kit
        if rail is None:
            m, pitch, pilot, clear, dep, L, tw, od = self.tap
            shaft = pilot - 0.12
        else:
            L = rounded(grip + tw + reach)
            shaft = m - 0.2
        index = f"{len(self.fasteners) + 1:03d}"
        rot = [(0, 90 * sign, 0), (-90 * sign, 0, 0), (0 if sign > 0 else 180, 0, 0)][axis]

        def here(expr, offset):
            return self.cached(expr) + f" | rot{vec(rot)} | move{vec(shift(at, axis, sign * offset))}"

        # 螺纹以光杆包络表达；端攻段按小径避让底孔。
        r = {4: 3.5, 5: 4.25, 6: 5, 8: 6.5}[m]
        socket = {4: 3, 5: 4, 6: 5, 8: 6}[m] / math.sqrt(3)
        screw = (
            f"cyl({r},{m},segs=20,z0=0) | cut(cyl({num(socket)},{m},segs=6,z0={m / 2}))"
            f" | add(cyl({num(shaft / 2)},{num(L + 0.2)},segs=16,z0=-{num(L)}))"
        )
        self.part(
            "S" + index,
            "螺钉",
            "内六角螺钉",
            f"M{m} × {num(L)} · {target}",
            here(screw, grip + tw),
            BLACK,
        )
        washer = f"pipe({od / 2},{m / 2 + 0.25},{tw},segs=24)"
        self.part(
            "W" + index, "垫圈", "加大平垫", f"Ø{od} × {tw} · {target}", here(washer, grip + tw / 2), ZN
        )
        if rail is not None:
            dims = [b, b, b]
            dims[axis], dims[rail] = t, 2 * m + 4
            center = shift(at, axis, -sign * (lip + t / 2))
            nut = f"box{vec(dims)} | cut(cyl({m / 2},{t + 2},axis={'xyz'[axis]},segs=16))"
            self.part(
                "N" + index,
                "滑块",
                "预装槽螺母",
                f"M{m} · {2 * m + 4} × {b} × {t} · {target}",
                self.cached(nut) + f" | move{vec(center)}",
                ZN,
            )
        self.fasteners.append(
            dict(
                id=index,
                target=target,
                at=at,
                axis="xyz"[axis],
                sign=sign,
                m=m,
                length=L,
                washer=f"Ø{od} × {tw}",
                nut=rail is not None,
            )
        )

    def panel(self, p):
        checked(
            p,
            ["face", "material", "thickness", "inset", "density", "pitch", "clearance"],
            ["face", "material", "thickness"],
        )
        face, mat = p["face"], p["material"]
        if (
            not isinstance(face, str)
            or face not in FACES
            or any(face == a["face"] for a in self.panels)
        ):
            raise ValueError("每面限一块外贴板，请检查 face")
        if not isinstance(mat, str) or mat not in MATERIALS:
            raise ValueError(f"板材类型可选 {', '.join(MATERIALS)}")
        s = self.s
        t = scalar(p["thickness"], "板厚", 1, 60)
        inset = scalar(p.get("inset", 2), "inset", 0, s / 2 - max(7, self.kit[10] / 2))
        pitch = scalar(p.get("pitch", 300), "pitch", 80, 600)
        label, rho, rgb, opacity = MATERIALS[mat]
        rho = scalar(p.get("density", rho), "density", 50, 12000)
        m = self.kit[4]
        thermal = mat in ("acrylic", "polycarbonate")
        dia = rounded(m + scalar(p.get("clearance", 2 if thermal else 1), "clearance", 0.5, 4))
        k = {"top": 2, "bottom": 2, "left": 0, "right": 0, "front": 1, "back": 1}[face]
        if "xyz"[k] == self.drill:
            raise ValueError(f"{FACES[face]}与穿柱螺钉头干涉，请取消该板或调整接头")
        sign = 1 if face in ("top", "back", "right") else -1
        a, b = [i for i in range(3) if i != k]
        envelope = [self.w, self.d, self.h]
        w, h = rounded(envelope[a] - 2 * inset), rounded(envelope[b] - 2 * inset)
        span = envelope[a] - 4 * s
        count = math.ceil(span / pitch) + 1
        holes = [
            [rounded(2 * s - inset + span * i / (count - 1)), rounded(v - inset)]
            for v in (s / 2, envelope[b] - s / 2)
            for i in range(count)
        ]
        uid = f"B{len(self.panels) + 1:02d}"
        mass = (w * h - len(holes) * math.pi * dia**2 / 4) * t * rho / 1e9
        self.panels.append(
            dict(
                id=uid,
                face=face,
                material=mat,
                label=label,
                width=w,
                height=h,
                thickness=t,
                inset=inset,
                holes=holes,
                diameter=dia,
                mass=mass,
                density=rho,
                axes="xyz"[a] + "xyz"[b],
            )
        )
        origin = [0, 0, 0]
        origin[k] = envelope[k] if sign > 0 else 0
        center = [v / 2 for v in envelope]
        center[k] = origin[k] + sign * t / 2
        dims = [0] * 3
        dims[a], dims[b], dims[k] = w, h, t
        cuts = []
        for u, v in holes:
            pos = origin.copy()
            pos[a], pos[b] = rounded(u + inset), rounded(v + inset)
            self.fasten(uid, tuple(pos), k, sign, t, a)
            cuts.append(shift(pos, k, sign * t / 2))
        expr = f"box{vec(dims)} | move{vec(center)} | cut(cyl({dia / 2},{num(t + 2)},axis={'xyz'[k]},segs=24), at={loop(cuts)})"
        self.part(
            uid,
            "板材",
            FACES[face],
            f"{label} {num(w)} × {num(h)} × {num(t)}",
            expr,
            f'mat("{mat}",color=({rgb}),alpha={opacity},roughness=0.52)',
        )

    def bracket(self, axis, sign, z, v, point, member, post, typ):
        slot, lip, nw, nt, m, L, b, t, q, tw, od, reach = self.kit
        poly = [(0, 0), (L, 0), (L, t), (t, t), (t, L), (0, L)]
        r = m / 2 + 0.3
        expr = (
            f"extrude2d({loop(poly)},{-b / 2},{b / 2})"
            f" | cut(cyl({r},{t + 2},axis=y,at=({q},{t / 2},0)))"
            f" | cut(cyl({r},{t + 2},axis=x,at=({t / 2},{q},0)))"
        )
        if typ == "gusset":
            tri = [(t - 0.2, t - 0.2), (L - 1, t - 0.2), (t - 0.2, L - 1)]
            rib = min(t, b / 2 - od / 2 - 0.5)
            expr += f" | add(extrude2d({loop(tri)},{b / 2 - rib},{b / 2}))"
        theta = (0 if sign > 0 else 180) if axis == 0 else 90 * sign
        org = shift(point, 2, v * self.s / 2)
        uid = f"J{len(self.brackets) + 1:02d}"
        self.part(
            uid,
            "角件",
            JOINTS[typ],
            f"{L} × {L} × {b} · {member} / {post}",
            self.cached(expr) + f" | rot({90 * v},0,0) | rot(0,0,{theta}) | move{vec(org)}",
            TEAL,
        )
        self.fasten(uid + "·" + member, shift(org, axis, sign * q), 2, v, t, axis)
        self.fasten(uid + "·" + post, shift(org, 2, v * q), axis, sign, t, 2)
        self.brackets.append(dict(id=uid, type=typ, member=member, post=post, up=v > 0))

    def skeleton(self):
        s, w, d, h = self.s, self.w, self.d, self.h
        outline = loop(self.section["outer"])
        holes = "[" + ",".join(map(loop, self.section["holes"])) + "]"

        def extrusion(length):
            return f"extrude2d({outline},0,{num(length)},holes={holes})"

        column = extrusion(h)
        if self.drill:
            column += f" | cut(cyl({self.tap[3] / 2},{s + 6},axis={self.drill},at={loop([(0, 0, z) for z in self.zs])}))"
        corners = [(s / 2, s / 2), (w - s / 2, s / 2), (s / 2, d - s / 2), (w - s / 2, d - s / 2)]
        for i, (x, y) in enumerate(corners):
            uid = f"P{i + 1:02d}"
            self.part(
                uid,
                "立柱",
                ("左前", "右前", "左后", "右后")[i] + "柱",
                f"{self.profile} × {num(h)}",
                self.cached(column) + f" | move{vec((x, y, 0))}",
                AL,
            )
            self.members.append(dict(id=uid, length=h, axis="z", at=(x, y, 0)))
        for a in (0, 1):
            key = "xy"[a]
            joint = self.joints[key]
            L = rounded((w, d)[a] - 2 * s)
            shape = self.cached(extrusion(L)) + (" | rot(0,90,0)" if a == 0 else " | rot(-90,0,0)")
            for i, z in enumerate(self.zs):
                for j in (0, 1):
                    point = [s, s, z]
                    point[1 - a] = s / 2 if j == 0 else (d, w)[a] - s / 2
                    uid = f"{key.upper()}{2 * i + j + 1:02d}"
                    self.members.append(dict(id=uid, length=L, axis=key, at=tuple(point)))
                    side = (("前", "后"), ("左", "右"))[a][j]
                    self.part(
                        uid,
                        "横梁",
                        f"第 {i + 1} 层{side}梁",
                        f"{self.profile} × {num(L)}",
                        shape + f" | move{vec(point)}",
                        AL,
                    )
                    for end, sign in enumerate((1, -1)):
                        origin = shift(point, a, L * end)
                        post = f"P{1 + (j * 2 + end if a == 0 else j + 2 * end):02d}"
                        if joint == "tap":
                            self.fasten(uid + "·" + post, origin, a, -sign, s)
                        else:
                            self.bracket(a, sign, z, 1 if i == 0 else -1, origin, uid, post, joint)
