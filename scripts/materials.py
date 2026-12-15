"""合并供应商或实测数据，保留 FreeCAD 几何和各项参数来历。"""

import math
from collections.abc import Mapping

from mechanics import DEFAULTS

_TEXT = {"source", "alloy"}
_NUMERIC = {
    "density_kg_m3",
    "kg_per_m",
    "m_per_kg",
    "area_mm2",
    "ix_mm4",
    "iy_mm4",
    "wx_mm3",
    "wy_mm3",
    "E_MPa",
    "allowable_MPa",
}
_DENSITY = 2700
# 用于提醒检查单位、型号和来源，不是制造公差。
_ALERT = 0.05


def _positive(name, value):
    if type(value) not in (int, float) or not 0 < value < math.inf:
        raise ValueError(f"{name} 必须是有限正数")
    return float(value)


def _validate(properties):
    if not isinstance(properties, Mapping):
        raise ValueError("properties 必须是对象")
    extra = set(properties) - _TEXT - _NUMERIC
    if extra:
        raise ValueError(f"未知型材参数 {sorted(extra)}")
    if "kg_per_m" in properties and "m_per_kg" in properties:
        raise ValueError("kg_per_m 与 m_per_kg 互为倒数，请只填一个")
    props = {}
    for key, value in properties.items():
        if key in _TEXT:
            if not isinstance(value, str) or not value.strip() or not value.isprintable():
                raise ValueError(f"properties.{key} 应为非空单行文本")
            props[key] = value.strip()
        else:
            props[key] = _positive("properties." + key, value)
    return props


def _compare(notes, name, value, base):
    delta = (value - base) / base
    if abs(delta) > _ALERT + 1e-10:
        notes.append(f"请复核{name}，相差 {delta:+.1%}，请核对单位、截面版本与资料来源。")


def _pair(properties, kind, unit, label, defaults, default_source, notes):
    xkey, ykey = (kind + suffix + "_" + unit for suffix in "xy")
    if xkey in properties and ykey in properties:
        values = properties[xkey], properties[ykey]
        source = "输入双轴数值"
    elif xkey in properties or ykey in properties:
        key = xkey if xkey in properties else ykey
        values = properties[key], properties[key]
        source = f"仅给定 {key}，假定方截面双轴等值"
    else:
        values = defaults
        source = default_source
    x, y = values
    symbol = {"mm4": "mm⁴", "mm3": "mm³"}[unit]
    notes.append(
        f"{label} 的双轴值为 {x:.7g}、{y:.7g} {symbol}，取较小值 {min(values):.7g}（{source}）。"
    )
    return values


def resolve(section, load, properties):
    """返回截面、工况和中文说明。只替换计算值，不修改输入及任何几何坐标。"""
    if not isinstance(section, Mapping) or not isinstance(load, Mapping):
        raise ValueError("section、load 必须是对象")
    props = _validate(properties)
    s, p = dict(section), dict(load)
    b = _positive("section.size", s["size"])
    original_A = _positive("section.area_mm2", s["area_mm2"])
    original_I = _positive("section.ix_mm4", s["ix_mm4"])
    original_Iy = _positive("section.iy_mm4", s.get("iy_mm4", original_I))
    s["properties_source"] = props.get("source", "")
    s["alloy"] = props.get("alloy", "")
    notes = [f"型材 {s.get('id', '')}，合金及状态{('为 ' + s['alloy']) if s['alloy'] else '未提供'}。"]
    if s["properties_source"]:
        notes.append(f"补充参数来源为 {s['properties_source']}。")
    elif set(props) & _NUMERIC:
        notes.append("补充参数未注明出处，请按商家规格书或实测记录复核。")

    A = s["area_mm2"] = props.get("area_mm2", original_A)
    if A > b * b * (1 + 1e-6):
        raise ValueError("area_mm2 超过外廓实心面积，请核对单位和型号")
    density = s["density_kg_m3"] = props.get("density_kg_m3", _DENSITY)
    if not 1000 <= density <= 10000:
        raise ValueError(
            "材料密度单位为 kg/m³。若商家标的是 g/cm³，乘 1000 换算；kg/m 或 m/kg 请使用相应的米重参数。"
        )
    estimated = _positive("理论米重", density * (A / 1e6))
    if "kg_per_m" in props:
        mu, source = props["kg_per_m"], "直接输入每米质量"
    elif "m_per_kg" in props:
        mu, source = 1 / props["m_per_kg"], "由输入的每公斤长度取倒数"
    elif "area_mm2" not in props and "density_kg_m3" not in props:
        mu, source = s.get("mass_kg_m", estimated), "库截面积与假设密度估算"
    else:
        mu, source = estimated, "由密度和有效截面积估算"
    s["mass_kg_m"] = _positive("米重", mu)
    s["m_per_kg"] = _positive("每公斤长度", 1 / mu)
    notes.append(
        f"净截面积 {A:.7g} mm²（{'输入' if 'area_mm2' in props else 'FreeCAD 库截面'}），材料密度 {density:g} kg/m³（{'输入' if 'density_kg_m3' in props else '假设'}）。"
    )
    notes.append(f"米重 {mu:.7g} kg/m，每公斤长度 {1 / mu:.7g} m/kg（{source}）。")
    if "kg_per_m" in props or "m_per_kg" in props:
        _compare(notes, f"输入米重与密度乘截面积的估计值 {estimated:.7g} kg/m", mu, estimated)
    _compare(notes, "输入截面积与库截面积", A, original_A)
    _compare(notes, "密度与铝材估算值 2700 kg/m³", density, _DENSITY)

    ix, iy = _pair(
        props, "i", "mm4", "截面惯性矩 I", (original_I, original_Iy), "FreeCAD 截面的主惯性矩", notes
    )
    effective = (ix / (b / 2), iy / (b / 2))
    wx, wy = _pair(props, "w", "mm3", "弯曲截面模量 W", effective, "形心居中，按 2I/b 估算", notes)
    for axis, inertia, modulus, expected, base in zip(
        "xy", (ix, iy), (wx, wy), effective, (original_I, original_Iy)
    ):
        if inertia > min(b**4 / 12, A * b * b / 4) * (1 + 1e-6):
            raise ValueError(f"i{axis}_mm4 超过截面惯性矩几何上限，请核对单位、截面积和型号")
        if modulus > min(b**3 / 6, A * b / 2) * (1 + 1e-6):
            raise ValueError(f"w{axis}_mm3 超过方截面模量几何上限，请核对单位、截面积和型号")
        _compare(notes, f"I{axis} 与库截面值", inertia, base)
        _compare(notes, f"W{axis} 与 2I{axis}/b", modulus, expected)
    s["axis_ix_mm4"], s["axis_iy_mm4"] = ix, iy
    s["axis_wx_mm3"], s["axis_wy_mm3"] = wx, wy
    s["ix_mm4"], s["iy_mm4"] = sorted((ix, iy))
    s["wx_mm3"], s["wy_mm3"] = sorted((wx, wy))
    if "ix_mm4" not in props and "iy_mm4" not in props:
        notes.append("米重只决定杆件自重。实际抗弯刚度还须按采购截面核对惯性矩。")

    for key, label in [("E_MPa", "弹性模量 E"), ("allowable_MPa", "材料许用正应力")]:
        available = key in load and not (key == "allowable_MPa" and load[key] is None)
        if available:
            p[key] = _positive("load." + key, load[key])
        if key in props:
            if available and not math.isclose(p[key], props[key], rel_tol=1e-9):
                raise ValueError(f"properties.{key} 与 load.{key} 不一致，请统一数值")
            p[key], origin = props[key], "properties 输入"
        elif available:
            origin = "load 输入"
        else:
            p[key], origin = DEFAULTS[key], "假设"
        if p[key] is not None:
            notes.append(f"{label} 取 {p[key]:g} MPa（{origin}）。")
        else:
            notes.append(f"{label}未提供，不能仅凭牌号推算。")
    _compare(notes, "弹性模量与铝材估算值 69000 MPa", p["E_MPa"], DEFAULTS["E_MPa"])
    return s, p, notes
