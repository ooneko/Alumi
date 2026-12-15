"""侧推与往复工况。缺项只有在用户同意估算后才能使用演示参数。"""

import math

LABELS = {
    "force_x_N": "左右力幅 N",
    "force_y_N": "前后力幅 N",
    "base": "地脚约束",
    "joint_Nm_rad": "接头转动刚度 N·m/rad",
    "torsion_mm4": "扭转常数 J mm⁴",
    "poisson": "泊松比",
    "frequency_hz": "推拉频率 Hz",
    "cycles": "连续周期数",
    "damping_ratio": "阻尼比",
    "moving_mass_kg": "等效移动质量 kg",
    "sway_limit_mm": "单侧位移偏好 mm",
}


def resolve(m, settings, allow):
    if not isinstance(settings, dict) or set(settings) - set(LABELS):
        raise ValueError("请检查 lateral 侧向工况字段")
    r = m.mechanical
    defaults = dict(
        force_x_N=50,
        force_y_N=50,
        base="fixed",
        joint_Nm_rad=500,
        torsion_mm4=0.2 * m.section["ix_mm4"],
        poisson=0.33,
        frequency_hz=1,
        cycles=5,
        damping_ratio=0.03,
        moving_mass_kg=r["load"]["payload_kg"] + r["mass"]["panels_kg"] + r["mass"]["profiles_kg"] / 3,
    )
    absent = [k for k in defaults if k not in settings]
    if (absent or m.missing) and not allow:
        raise ValueError(
            "仿真还缺少"
            + "、".join(m.missing + [LABELS[k] for k in absent])
            + "。请提供商家参数表、商品页截图或实测值，并确认推力及固定条件。只有同意估算后才启用 allow_estimates。"
        )
    values = {**defaults, **settings}
    if values["base"] not in ("fixed", "pinned"):
        raise ValueError("base 须取 fixed 或 pinned。自由放置不适用此模型")
    for k, v in values.items():
        if k == "base":
            continue
        if (
            type(v) not in (int, float)
            or not math.isfinite(v)
            or v < 0
            or (v == 0 and k not in ("poisson", "damping_ratio", "joint_Nm_rad"))
        ):
            raise ValueError(f"{LABELS[k]} 取值无效")
    if not (
        0.01 <= values["frequency_hz"] <= 50
        and type(values["cycles"]) is int
        and 1 <= values["cycles"] <= 100
    ):
        raise ValueError("推拉频率须为 0.01–50 Hz，周期数须为 1–100 的整数")
    if not 0 <= values["damping_ratio"] <= 0.5 or not 0 <= values["poisson"] < 0.5:
        raise ValueError("请核实阻尼比 0–0.5、泊松比 0 至小于 0.5")
    if values["base"] == "pinned" and not values["joint_Nm_rad"]:
        raise ValueError("所有梁端与柱脚都为铰接，框架会发生机构侧移。应先提供实际约束或修改结构。")
    return values, absent
