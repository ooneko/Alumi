"""四柱空间框架侧向准静态有限元。长度 mm，力 N，转角 rad，正应力 MPa。"""

from math import fsum, hypot, isclose, isfinite, sqrt

_FORCE_KEYS = ("fx_N", "fy_N", "fz_N", "mx_Nmm", "my_Nmm", "mz_Nmm")
# 局部 1 轴为杆件正向，另两轴循环排列，三个基底均为右手系。
_AXES = {"x": (0, 1, 2), "y": (1, 2, 0), "z": (2, 0, 1)}


def _value(d, key, zero=False):
    x = d[key]
    if type(x) not in (int, float) or not isfinite(x) or x < 0 or (not zero and x == 0):
        raise ValueError(f"{key} 应为{'非负' if zero else '正'}有限数值")
    return float(x)


def _parameters(data):
    frame, sec, conf = data["frame"], data["section"], data["lateral"]
    w, d, h = (_value(frame, k) for k in ("width", "depth", "height"))
    size, area, inertia, modulus = (_value(sec, k) for k in ("size", "area_mm2", "ix_mm4", "wx_mm3"))
    e = _value(data["load"], "E_MPa")
    force = [_value(conf, k, True) for k in ("force_x_N", "force_y_N")]
    torsion = _value(conf, "torsion_mm4")
    nu = conf["poisson"]
    if type(nu) not in (int, float) or not -1 < nu < 0.5:
        raise ValueError("泊松比应在 −1 与 0.5 之间")
    gj = e * torsion / (2 * (1 + nu))
    base = conf["base"]
    if base not in ("fixed", "pinned"):
        raise ValueError("柱脚约束仅支持 fixed 或 pinned")
    joint = 1000 * _value(conf, "joint_Nm_rad", True)
    if base == "pinned" and joint == 0:
        raise ValueError("柱脚和梁端均为铰接，框架形成侧移机构，无法计算稳定侧向刚度")
    zs = list(data["zs"])
    if (
        type(frame["levels"]) is not int
        or len(zs) != frame["levels"]
        or not 2 <= len(zs) <= 6
        or min(w, d) <= 2 * size
        or any(type(z) not in (int, float) or not isfinite(z) for z in zs)
        or not 0 < zs[0] < zs[-1] < h
        or any(b - a < size - 1e-4 for a, b in zip(zs, zs[1:]))
        or abs(zs[0] - size / 2) > 1e-4
        or abs(zs[-1] - h + size / 2) > 1e-4
    ):
        raise ValueError("侧向分析需要与框架一致的 2–6 层梁中心标高和有效净跨")
    return w, d, size, zs, area, modulus, e * area, e * inertia, gj, base, joint, force


def _topology(data, w, d, size, zs):
    # 节点号按柱脚开始逐层排列。顶层至柱顶的自由短段无横载，在静力解中可略去。
    xyz = [
        (x, y, z) for z in (0, *zs) for y in (size / 2, d - size / 2) for x in (size / 2, w - size / 2)
    ]
    cells = []
    for layer in range(len(zs)):
        top = 4 * (layer + 1)
        for corner in range(4):
            j = top + corner
            cells.append((f"P0{corner + 1}", j - 4, j, "z", xyz[j][2] - xyz[j - 4][2], 0.0))
        for side in range(2):
            idx = layer * 2 + side + 1
            i = top + 2 * side
            cells.append((f"X{idx:02d}", i, i + 1, "x", w - 2 * size, size / 2))
            i = top + side
            cells.append((f"Y{idx:02d}", i, i + 2, "y", d - 2 * size, size / 2))
    members = {m["id"]: m for m in data["members"]}
    if set(members) != {cell[0] for cell in cells} or len(members) != len(data["members"]):
        raise ValueError("侧向模型与构件清单不一致")
    for name, i, _, axis, span, offset in cells:
        m = members[name]
        pos = list(xyz[i])
        pos["xyz".index(axis)] += offset
        if axis == "z":
            pos[2] = 0.0
            span = data["frame"]["height"]
        if (
            m["axis"] != axis
            or len(m["at"]) != 3
            or any(
                type(v) not in (int, float) or not isclose(v, r, abs_tol=1.1e-4, rel_tol=0)
                for v, r in zip([m["length"], *m["at"]], [span, *pos])
            )
        ):
            raise ValueError(f"{name} 位置、长度或朝向不符合侧向分析模型")
    return xyz, cells


def _modes(length, offset, ea, ei, gj, joint):
    """刚度矩阵分解为六个 k vvᵀ 项。转动弹簧在梁端以对称和反对称弯曲模态静力凝聚。"""

    def effective(k, count=1):
        if joint is None:
            return k
        if joint == 0:
            return 0.0
        return 1.0 / (1.0 / k + count / joint)

    # 轴向、扭转、两平面各两个弯曲模态，局部 DOF 为 [u,v,w,rx,ry,rz] × 两端。
    modes = [(ea / length, ((0, -1), (6, 1))), (effective(gj / length, 2), ((3, -1), (9, 1)))]
    sym = effective(6 * ei / length) / 2
    anti = effective(2 * ei / length) / 2
    a, b = 2 / length, 1 + 2 * offset / length
    for v, r, sign in [(1, 5, 1), (2, 4, -1)]:
        modes.extend(
            [
                (sym, ((v, a), (v + 6, -a), (r, sign * b), (r + 6, sign * b))),
                (anti, ((r, sign), (r + 6, -sign))),
            ]
        )
    return modes


def _assemble(xyz, cells, ea, ei, gj, joint):
    n = 6 * len(xyz)
    matrix = [[0.0] * n for _ in range(n)]
    records = []
    for name, i, j, axis, length, offset in cells:
        modes = _modes(length, offset, ea, ei, gj, None if axis == "z" else joint)
        ids = [6 * node + p + local for node in (i, j) for p in (0, 3) for local in _AXES[axis]]
        for k, entries in modes:
            for u, a in entries:
                row = matrix[ids[u]]
                for v, b in entries:
                    row[ids[v]] += k * a * b
        records.append((name, i, j, axis, length, modes, ids))
    return matrix, records


def _factor(matrix, free):
    """平移和转动量纲不同，先作对角平衡，再分解正定刚度。"""
    if any(matrix[i][i] <= 0 or not isfinite(matrix[i][i]) for i in free):
        raise ValueError("存在无刚度自由度，请检查约束与截面")
    scale = [1 / sqrt(matrix[i][i]) for i in free]
    lower = []
    for i, r in enumerate(free):
        line = []
        for j, c in enumerate(free[:i]):
            v = matrix[r][c] * scale[i] * scale[j] - fsum(a * b for a, b in zip(line, lower[j]))
            line.append(v / lower[j][j])
        diag = 1 - fsum(a * a for a in line)
        if not isfinite(diag) or diag < 1e-12:
            raise ValueError("框架存在侧移机构或刚度矩阵病态，请检查柱脚、接头刚度和扭转参数")
        line.append(sqrt(diag))
        lower.append(line)
    return scale, lower


def _displacements(matrix, free, factor, axis):
    scale, lower = factor
    # 顶层四角各施加 0.25 N，总计 1 N。位移乘实际合力后得到线性解。
    top = set(range(len(matrix) - 24 + axis, len(matrix), 6))
    v = []
    for i, idx in enumerate(free):
        b = scale[i] * 0.25 if idx in top else 0.0
        v.append((b - fsum(x * y for x, y in zip(lower[i], v))) / lower[i][i])
    u = [0.0] * len(matrix)
    for i in reversed(range(len(free))):
        v[i] = (v[i] - fsum(lower[j][i] * v[j] for j in range(i + 1, len(free)))) / lower[i][i]
        u[free[i]] = scale[i] * v[i]
    mean = fsum(u[k] for k in top) / 4
    if not isfinite(mean) or mean <= 0:
        raise ValueError("顶层柔度不是正有限值，无法计算等效刚度")
    return u, 1 / mean


def _member_forces(records, u, area, modulus):
    result = {}
    for name, i, j, axis, length, modes, ids in records:
        # 由变形模态恢复净跨两端局部力。刚臂外端的附加力矩不计入梁的净截面应力。
        axial, twist, sy, ay, sz, az = [
            k * fsum(value * u[ids[idx]] for idx, value in entries) for k, entries in modes
        ]
        vy = 2 * sy / length
        vz = 2 * sz / length
        start = (-axial, vy, vz, -twist, -sz - az, sy + ay)
        end = (axial, -vy, -vz, twist, -sz + az, sy - ay)
        r = result.setdefault(
            name,
            dict(
                local_axes="".join("XYZ"[k] for k in _AXES[axis]),
                max_stress_MPa=0,
                max_axial_N=0,
                max_moment_Nmm=0,
                max_torsion_Nmm=0,
                max_shear_N=0,
                segments=[],
            ),
        )
        r["segments"].append(
            dict(
                i=i,
                j=j,
                length_mm=length,
                start=dict(zip(_FORCE_KEYS, start)),
                end=dict(zip(_FORCE_KEYS, end)),
            )
        )
        r["max_shear_N"] = max(r["max_shear_N"], hypot(vy, vz))
        r["max_torsion_Nmm"] = max(r["max_torsion_Nmm"], abs(twist))
        r["max_axial_N"] = max(r["max_axial_N"], abs(axial))
        for f in (start, end):
            r["max_moment_Nmm"] = max(r["max_moment_Nmm"], hypot(f[4], f[5]))
            stress = abs(axial) / area + (abs(f[4]) + abs(f[5])) / modulus
            r["max_stress_MPa"] = max(r["max_stress_MPa"], stress)
    return result


def _case(xyz, matrix, records, free, factor, axis, force, area, modulus):
    trial, stiffness = _displacements(matrix, free, factor, axis)
    # 先以单位荷载验算平衡，即使本方向输入为零也必须有可靠的等效刚度。
    reactions = {}
    residual = [0.0] * 6
    h = xyz[-1][2]
    residual[axis] = 1.0
    residual[4 - axis] = h if axis == 0 else -h
    cx = (xyz[0][0] + xyz[3][0]) / 2
    cy = (xyz[0][1] + xyz[3][1]) / 2
    free_set = set(free)
    for corner in range(4):
        dofs = range(6 * corner, 6 * corner + 6)
        r = [0.0 if k in free_set else fsum(x * y for x, y in zip(matrix[k], trial)) for k in dofs]
        reactions[f"P0{corner + 1}"] = dict(zip(_FORCE_KEYS, (v * force for v in r)))
        x, y = xyz[corner][0] - cx, xyz[corner][1] - cy
        for k in range(6):
            residual[k] += r[k]
        residual[3] += y * r[2]
        residual[4] -= x * r[2]
        residual[5] += x * r[1] - y * r[0]
    balance = hypot(*residual[:3])
    moment = hypot(*residual[3:])
    if not all(isfinite(v) for v in trial + residual) or balance > 1e-6 or moment > 1e-6 * h:
        raise ValueError("侧向有限元未通过力和力矩平衡检查，请复核接头与柱脚参数")
    u = [v * force for v in trial]
    posts = {f"P0{i + 1}": [] for i in range(4)}
    ratios = [0.0] * (len(xyz) // 4 - 1)
    top = []
    for i, pos in enumerate(xyz):
        dx, dy, dz = u[i * 6 : i * 6 + 3]
        posts[f"P0{i % 4 + 1}"].append(dict(id=i, xyz=list(pos), ux_mm=dx, uy_mm=dy, uz_mm=dz))
        if i >= 4:
            k = i // 4 - 1
            drift = hypot(dx - u[(i - 4) * 6], dy - u[(i - 4) * 6 + 1]) / (pos[2] - xyz[i - 4][2])
            ratios[k] = max(ratios[k], drift)
        if i >= len(xyz) - 4:
            top.append(hypot(dx, dy))
    return dict(
        force_N=force,
        mean_displacement_mm=force / stiffness,
        max_displacement_mm=max(top),
        max_drift_ratio=max(ratios),
        drift_ratios=ratios,
        stiffness_N_mm=stiffness,
        reactions=reactions,
        posts=posts,
        balance_error_N=force * balance,
        moment_balance_error_Nmm=force * moment,
        member_results=_member_forces(records, u, area, modulus),
        dof_count=len(matrix),
        free_dof_count=len(free),
    )


def solve(data):
    """分别施加顶层 +X、+Y 方向水平力。线性模型的反向位移和有符号内力均取反。"""
    try:
        w, d, s, zs, area, modulus, ea, ei, gj, base, joint, forces = _parameters(data)
        xyz, cells = _topology(data, w, d, s, zs)
    except (KeyError, TypeError, AttributeError) as exc:
        raise ValueError("侧向分析输入缺少字段或格式不正确") from exc
    matrix, records = _assemble(xyz, cells, ea, ei, gj, joint)
    free = [i for i in range(len(matrix)) if i >= 24 or (base == "pinned" and i % 6 >= 3)]
    factor = _factor(matrix, free)
    return {
        key: _case(xyz, matrix, records, free, factor, a, forces[a], area, modulus)
        for a, key in enumerate("xy")
    }
