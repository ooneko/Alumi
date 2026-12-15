"""四柱框架竖向线弹性有限元。仅依赖 Python 标准库，单位 N、mm、MPa。"""

from math import fsum, isfinite, isclose

G = 9.80665


def _number(value, name, positive=False):
    if type(value) not in (int, float) or not isfinite(value) or value < 0 or (positive and value == 0):
        raise ValueError(f"{name} 需要{'正' if positive else '非负'}有限数值")
    return float(value)


def _parts(data):
    """按装配基准核对编号、杆长和各端坐标，防止误用其他拓扑。"""
    frame, section = data["frame"], data["section"]
    width, depth, height = [_number(frame[a], a, True) for a in ("width", "depth", "height")]
    size = _number(section["size"], "size", True)
    n = frame["levels"]
    if type(n) is not int or not 2 <= n <= 6 or min(width, depth) <= 2 * size or height < n * size:
        raise ValueError("有限元适用于 2–6 层、具有有效净跨的四柱框架")
    zs = [_number(z, "层高", True) for z in data["zs"]]
    if (
        len(zs) != n
        or any(b - a < size - 0.0001 for a, b in zip(zs, zs[1:]))
        or abs(zs[0] - size / 2) > 0.0001
        or abs(zs[-1] - height + size / 2) > 0.0001
    ):
        raise ValueError("梁中心标高与框架不符")
    expected = {}
    for i in range(4):
        expected[f"P0{i + 1}"] = (
            "z",
            height,
            [size / 2 + (i % 2) * (width - size), size / 2 + (i // 2) * (depth - size), 0],
        )
    for layer, z in enumerate(zs):
        for s in (0, 1):
            idx = 2 * layer + s + 1
            expected[f"X{idx:02d}"] = ("x", width - 2 * size, [size, size / 2 + s * (depth - size), z])
            expected[f"Y{idx:02d}"] = ("y", depth - 2 * size, [size / 2 + s * (width - size), size, z])
    members = {m["id"]: m for m in data["members"]}
    if len(members) != len(data["members"]) or set(members) != set(expected):
        raise ValueError("构件编号重复或与四柱框架拓扑不符")
    for name, (axis, length, at) in expected.items():
        m = members[name]
        if (
            m["axis"] != axis
            or len(m["at"]) != 3
            or any(
                not isclose(_number(a, "杆件坐标"), b, abs_tol=0.00011, rel_tol=0)
                for a, b in zip([m["length"], *m["at"]], [length, *at])
            )
        ):
            raise ValueError(f"{name} 的轴向、长度或坐标与设计不符")
    return members, zs, height


def _eliminate(rows, rhs):
    """对称稀疏高斯消元。梁独有的自由度排在柱后，先消去梁内自由度。"""
    # 0–3 为四个柱脚，位移为零。只储存刚度矩阵下三角。
    for i in range(len(rows) - 1, 3, -1):
        pivot = rows[i][i]
        if not isfinite(pivot) or pivot <= 0:
            raise ValueError("刚度矩阵非正定，请检查约束与截面参数")
        neighbors = [(j, k) for j, k in rows[i].items() if j < i and j >= 4 and k]
        for j, kij in neighbors:
            factor = kij / pivot
            rhs[j] -= factor * rhs[i]
            for k, kik in neighbors:
                if k <= j:
                    rows[j][k] = rows[j].get(k, 0.0) - factor * kik
    u = [0.0] * len(rows)
    for i in range(4, len(rows)):
        u[i] = (rhs[i] - fsum(k * u[j] for j, k in rows[i].items() if j < i)) / rows[i][i]
    return u


def _beam(length, ei, q):
    """两节点三次 Hermite 梁，弯曲自由度顺序为挠度、斜率、挠度、斜率。q 向下为正。"""
    a = 12 * ei / length**3
    b = 6 * ei / length**2
    c = 2 * ei / length
    matrix = ((a, b, -a, b), (b, 2 * c, -b, c), (-a, -b, a, -b), (b, c, -b, 2 * c))
    force = -q * length / 2
    moment = -q * length**2 / 12
    return matrix, (force, moment, force, -moment)


def _stress(forces, length, q, area, modulus):
    # 轴杆取两端轴力中的绝对值较大者。梁由左端单元结点力和分布荷载恢复弯矩。
    if len(forces) == 2:
        return max(abs(f) for f in forces) / area
    shear, torque, _, right_moment = forces
    peak = max(abs(torque), abs(right_moment))
    if 0 < shear < q * length:
        peak = max(peak, abs(-torque + shear**2 / (2 * q)))
    return peak / modulus


def solve(data, divisions=12):
    """求解竖向位移和使用载应力。节点向上为正，载荷总量、下挠量和应力为正值。"""
    if type(divisions) is not int or not 2 <= divisions <= 48 or divisions % 2:
        raise ValueError("为使集中力落在跨中节点，divisions 须为 2–48 的偶数")
    try:
        members, zs, height = _parts(data)
        sec, load = data["section"], data["load"]
        mass = data["mass"]["by_face_kg"]
        area = _number(sec["area_mm2"], "area_mm2", True)
        inertia = _number(sec["ix_mm4"], "ix_mm4", True)
        modulus = _number(sec["wx_mm3"], "wx_mm3", True)
        e = _number(load["E_MPa"], "E_MPa", True)
        own = _number(sec["mass_kg_m"], "mass_kg_m") * G / 1000
        case = load["case"]
        share = _number(load["share"], "share")
        payload = _number(load["payload_kg"], "payload_kg") * G
        faces = ("front", "back", "left", "right", "top", "bottom")
        if set(mass) - set(faces):
            raise ValueError("by_face_kg 包含未知板面名称")
        panels = {f: _number(mass.get(f, 0), f) * G for f in faces}
    except (TypeError, KeyError, AttributeError) as error:
        raise ValueError("有限元输入格式错误或缺少字段") from error
    if case not in ("uniform", "center") or not 0.5 <= share <= 1:
        raise ValueError("载荷须为 uniform 或 center，前梁分担比例须在 0.5 至 1 之间")
    rows = [{} for _ in range(4)]
    rhs = [0.0] * 4
    nodes = []
    vertical = []
    cells = []
    results = {}
    beam_info = {}

    def dof():
        rows.append({})
        rhs.append(0.0)
        return len(rhs) - 1

    def node(xyz, shared=None):
        nodes.append({"xyz": list(xyz)})
        vertical.append(dof() if shared is None else shared)
        return len(nodes) - 1

    def assemble(name, i, j, dofs, k, loads, length, q):
        for r, u in enumerate(dofs):
            rhs[u] += loads[r]
            for c, v in enumerate(dofs):
                if v <= u:
                    rows[u][v] = rows[u].get(v, 0.0) + k[r][c]
        cells.append((name, i, j, dofs, k, loads, length, q))

    # 每根柱在柱脚、各梁中心和柱顶设节点。柱端半截面长度也计入轴向自重。
    supports = []
    for corner in range(4):
        name = f"P0{corner + 1}"
        x, y, _ = members[name]["at"]
        ids = [node((x, y, 0.0), corner)] + [node((x, y, z)) for z in (*zs, height)]
        supports.append([vertical[i] for i in ids[1:-1]])
        for i, j in zip(ids, ids[1:]):
            length = nodes[j]["xyz"][2] - nodes[i]["xyz"][2]
            k = e * area / length
            assemble(
                name,
                i,
                j,
                (vertical[i], vertical[j]),
                ((k, -k), (-k, k)),
                (-own * length / 2,) * 2,
                length,
                own,
            )

    for axis in ("x", "y"):
        for layer in range(len(zs)):
            for side in (0, 1):
                name = f"{axis.upper()}{2 * layer + side + 1:02d}"
                member = members[name]
                span = member["length"]
                length = span / divisions
                # 梁端到柱轴的刚性偏移只传递竖向位移，每根梁保留独立转角。
                left, right = (2 * side, 2 * side + 1) if axis == "x" else (side, side + 2)
                ids = []
                for step in range(divisions + 1):
                    xyz = list(member["at"])
                    xyz[0 if axis == "x" else 1] += step * length
                    shared = (
                        supports[left][layer]
                        if step == 0
                        else supports[right][layer]
                        if step == divisions
                        else None
                    )
                    index = node(xyz, shared)
                    ids.append((index, vertical[index], dof()))
                total = own * span
                point = 0.0
                if axis == "x" and layer == 0:
                    total += panels["bottom"] / 2
                if layer == len(zs) - 1:
                    if axis == "x":
                        total += panels["top"] / 2
                        point += panels[("front", "back")[side]]
                        load_part = payload * (1 - share if side else share)
                        if case == "center":
                            point += load_part
                        else:
                            total += load_part
                    else:
                        point += panels[("left", "right")[side]]
                mid = ids[divisions // 2][1]
                rhs[mid] -= point
                q = total / span
                k, forces = _beam(length, e * inertia, q)
                for (i, w1, t1), (j, w2, t2) in zip(ids, ids[1:]):
                    assemble(name, i, j, (w1, t1, w2, t2), k, forces, length, q)
                beam_info[name] = (span, total, point, ids[0][1], mid, ids[-1][1])

    applied = own * fsum(p["length"] for p in members.values()) + fsum(panels.values()) + payload
    u = _eliminate(rows, rhs)
    for i, wdof in enumerate(vertical):
        nodes[i]["uz_mm"] = u[wdof]
        nodes[i]["uz_dof"] = wdof
    elements = []
    reactions = {}
    for name, i, j, dofs, k, loads, length, q in cells:
        r = results.setdefault(name, {"max_down_mm": 0.0, "max_stress_MPa": 0.0})
        internal = [fsum(a * u[b] for a, b in zip(row, dofs)) - f for row, f in zip(k, loads)]
        stress = _stress(internal, length, q, area, modulus)
        elements.append(dict(member=name, i=i, j=j, stress_MPa=stress))
        r["max_stress_MPa"] = max(r["max_stress_MPa"], stress)
        r["max_down_mm"] = max(r["max_down_mm"], -nodes[i]["uz_mm"], -nodes[j]["uz_mm"])
        if name in beam_info:
            r.setdefault("left_reaction_N", internal[0])
            r["right_reaction_N"] = internal[2]
        elif dofs[0] < 4:
            reactions[name] = internal[0]
    # 独立解析对照只在有限元结果生成后进行，不参与求解或场量恢复。
    errors = {"max_beam_error_mm": 0.0, "max_stress_error_MPa": 0.0, "max_reaction_error_N": 0.0}
    for name, (span, total, point, a, b, c) in beam_info.items():
        r = results[name]
        disp = r["midspan_deflection_mm"] = (u[a] + u[c]) / 2 - u[b]
        r.update(uniform_N=total, point_N=point)
        ref = (5 * total / 384 + point / 48) * span**3 / (e * inertia)
        ref_stress = (total / 8 + point / 4) * span / modulus
        errors["max_beam_error_mm"] = max(errors["max_beam_error_mm"], abs(disp - ref))
        errors["max_stress_error_MPa"] = max(
            errors["max_stress_error_MPa"], abs(r["max_stress_MPa"] - ref_stress)
        )
        for end in ("left", "right"):
            errors["max_reaction_error_N"] = max(
                errors["max_reaction_error_N"], abs(r[f"{end}_reaction_N"] - (total + point) / 2)
            )
    balance = abs(fsum(reactions.values()) - applied)
    if not all(map(isfinite, [*u, applied, balance, *errors.values()])) or balance > max(
        1e-7, applied * 1e-7
    ):
        raise ValueError("有限元求解未通过静力平衡检查，请核对截面、载荷和网格")
    return dict(
        divisions=divisions,
        nodes=nodes,
        elements=elements,
        reactions_N=reactions,
        applied_N=applied,
        balance_error_N=balance,
        member_results=results,
        dof_count=len(u),
        free_dof_count=len(u) - 4,
        max_down_mm=max(r["max_down_mm"] for r in results.values()),
        max_stress_MPa=max(r["max_stress_MPa"] for r in results.values()),
        verification=errors,
    )
