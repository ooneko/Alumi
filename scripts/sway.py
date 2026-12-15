"""线性等效单自由度正弦摇晃及卸载响应。仅用 Python 标准库，X、Y 分别调用。"""

import cmath
import math

_TAU = math.tau
_PER_CYCLE = 48
_FORCE_LIMIT = 7200
_FREE_CYCLES = 8


def _finite(name, value):
    if type(value) not in (int, float) or not -math.inf < value < math.inf:
        raise ValueError(f"{name} 必须为有限数值")
    return float(value)


def _convolution(rate, t, oscillator, drive):
    """返回 (exp(λt)−exp(±iωt))/(λ∓iω)，共振处用解析极限。"""
    q = rate * t
    if abs(q) < 0.001:
        # expm1(q)/q 的泰勒展开，避免 λ≈iω 时两个近等复数相减。
        return drive * t * (1 + q * (1 / 2 + q * (1 / 6 + q * (1 / 24 + q * (1 / 120 + q / 720)))))
    return (oscillator - drive) / rate


def _extra_times(times, pole, omega, wn, cycles, stop):
    """长时程下重点保留初始瞬态及稳态包络附近的自由项峰谷。"""
    b = pole.imag
    for i in range(1, 8 * _PER_CYCLE + 1):
        times.add(i * _TAU / (_PER_CYCLE * b))
    # 卷积为稳态项与 H exp(λt) 之和，H=ω/(λ²+ω²)。
    # 对每个稳态极值，补入左右最近的两个瞬态极值；导数使 H 乘以 λ。
    h = omega / (pole * pole + omega * omega)
    lag = math.atan2(-2 * pole.real * omega, (wn - omega) * (wn + omega))
    for j in range(3):  # 位移、速度、加速度
        angle = cmath.phase(h * pole ** (j + 1))
        phase = lag + (math.pi / 2 if j != 1 else 0)
        for i in range(-1, 2 * cycles + 1):
            center = (phase + i * math.pi) / omega
            if not 0 < center < stop:
                continue
            times.add(center)
            n = math.floor((b * center + angle) / math.pi)
            for k in (n, n + 1):
                t = (k * math.pi - angle) / b
                if 0 < t < stop:
                    times.add(t)


def solve(force_N, k_N_mm, moving_mass_kg, frequency_hz, cycles, damping_ratio):
    """返回单轴正弦外力响应，samples 各行为 [秒,mm,mm/s,m/s²,N]。"""
    force = _finite("force_N", force_N)
    k = _finite("k_N_mm", k_N_mm)
    mass = _finite("moving_mass_kg", moving_mass_kg)
    frequency = _finite("frequency_hz", frequency_hz)
    zeta = _finite("damping_ratio", damping_ratio)
    if force < 0 or min(k, mass) <= 0:
        raise ValueError("外力幅值须非负，等效刚度与移动质量须大于零")
    if not 0.01 <= frequency <= 50 or not 0 <= zeta <= 0.5:
        raise ValueError("摇晃频率须为 0.01–50 Hz，阻尼比须为 0–0.5")
    if type(cycles) is not int or not 1 <= cycles <= 100:
        raise ValueError("摇晃周期数须为 1–100 的整数")

    # 内部单位为 m、s、kg、N。λ 是正虚部特征根。
    wn2 = 1000 * k / mass
    wn = math.sqrt(wn2)
    omega = _TAU * frequency
    decay = wn * zeta
    b = wn * math.sqrt(1 - zeta * zeta)
    pole = complex(-decay, b)
    amplitude = force / mass
    fd = b / _TAU
    stop = cycles / frequency
    if not (0 < fd < math.inf and math.isfinite(amplitude)) or stop + 1 / (fd * _PER_CYCLE) == stop:
        raise ValueError("等效质量、刚度或外力超出数值范围，请检查单位")
    end = stop + _FREE_CYCLES / fd
    if not math.isfinite(end):
        raise ValueError("时间跨度过大，请检查质量与刚度单位")

    def driven(t, drive):
        # q(t)=∫ exp(λ(t−τ)) sin(ωτ) dτ，初始位移与速度为零。
        transient = cmath.exp(pole * t)
        return (
            _convolution(pole - 1j * omega, t, transient, drive)
            - _convolution(pole + 1j * omega, t, transient, drive.conjugate())
        ) / (2j)

    final = driven(stop, 1 + 0j)

    def sample(t):
        if t < stop:
            drive = cmath.exp(1j * omega * t)
            q = driven(t, drive)
            sine = drive.imag
        else:
            q = final * cmath.exp(pole * (t - stop))
            sine = 0.0
        x = amplitude * q.imag / b
        v = amplitude * q.real - decay * x
        acc = amplitude * sine - 2 * decay * v - wn2 * x
        return [t, 1000 * x, 1000 * v, acc, force * sine]

    required = math.ceil(_PER_CYCLE * max(fd * stop, cycles))
    count = min(_FORCE_LIMIT, required)
    times = {stop * i / count for i in range(count)}
    if required > count:
        _extra_times(times, pole, omega, wn, cycles, stop)
    times.update(stop + (i / _PER_CYCLE) / fd for i in range(_FREE_CYCLES * _PER_CYCLE + 1))
    data = [sample(t) for t in sorted(times)]

    def derivative(t, idx, forced):
        _, _, v, acc, _ = sample(t)
        if idx == 1:
            return v
        if idx == 2:
            return acc
        return (
            (amplitude * omega * math.cos(omega * t) if forced else 0)
            - 2 * decay * acc
            - wn2 * v / 1000
        )

    # 对离散全局极值附近的导数零点二分细化。卸载时力连续、力的导数不连续。
    if force:
        for idx in (1, 2, 3):
            for sign in (1, -1):
                t = max(data, key=lambda r: sign * r[idx])[0]
                if t in (0, stop, end):
                    continue
                forced = t < stop
                dt = min(stop / count, 0.24 / fd) if forced else 1 / (fd * _PER_CYCLE)
                left = max(0 if forced else stop, t - dt)
                right = min(stop if forced else end, t + dt)
                if (
                    sign * derivative(left, idx, forced) < 0
                    or sign * derivative(right, idx, forced) > 0
                ):
                    continue
                for _ in range(36):
                    mid = (left + right) / 2
                    if sign * derivative(mid, idx, forced) > 0:
                        left = mid
                    else:
                        right = mid
                point = (left + right) / 2
                if point not in times:
                    times.add(point)
                    data.append(sample(point))
        data.sort(key=lambda row: row[0])
    if not all(math.isfinite(x) for row in data for x in row):
        raise ValueError("时程超出数值范围，请核对等效参数")

    peak = max(data, key=lambda row: abs(row[1]))
    notes = ["各方向按单自由度线弹性模型独立求解。忽略扭转耦合、接头滑移、间隙与支脚脱离。"]
    if required > count:
        notes.append(
            "时程点数受限，已补采初始瞬态与包络附近极值。图线可能省略高频振动，极值为数值估计。"
        )
    if zeta == 0:
        notes.append("未设阻尼，卸载后自由振动持续；有限周期的峰值不能外推为长期共振上限。")
    return {
        "force_N": force,
        "k_N_mm": k,
        "moving_mass_kg": mass,
        "frequency_hz": frequency,
        "cycles": cycles,
        "damping_ratio": zeta,
        "natural_hz": wn / _TAU,
        "damped_hz": fd,
        "forced_duration_s": stop,
        "duration_s": end,
        "free_cycles": _FREE_CYCLES,
        "min_mm": min(row[1] for row in data),
        "max_mm": max(row[1] for row in data),
        "peak_mm": abs(peak[1]),
        "peak_time_s": peak[0],
        "peak_speed_mm_s": max(abs(row[2]) for row in data),
        "peak_accel_m_s2": max(abs(row[3]) for row in data),
        "resolution_limited": required > count,
        "notes": notes,
        "samples": data,
    }
