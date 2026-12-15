"""横向动力单自由度解的解析基准、单位、边界和时程守恒检查。"""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from sway import solve  # noqa: E402


class SwayTests(unittest.TestCase):
    def test_exact_resonance_and_nearby(self):
        force, k, mass, n = 60, 12, 30, 9
        frequency = math.sqrt(k * 1000 / mass) / math.tau
        result = solve(force, k, mass, frequency, n, 0)
        expected = math.pi * n * force / k
        # 无阻尼同频起振，卸载时位移为 −πN F/k，速度为零。
        end = next(row for row in result["samples"] if row[0] == result["forced_duration_s"])
        self.assertAlmostEqual(end[1], -expected, places=8)
        self.assertAlmostEqual(end[2], 0, places=7)
        self.assertAlmostEqual(result["peak_mm"], expected, places=8)
        self.assertAlmostEqual(result["max_mm"], expected, places=8)
        almost = solve(force, k, mass, frequency * (1 + 1e-12), n, 1e-13)
        self.assertAlmostEqual(almost["peak_mm"], expected, places=7)

    def test_undamped_closed_form(self):
        force, k, mass, hz = 23, 10, 15, 2.0
        result = solve(force, k, mass, hz, 5, 0)
        wn = math.sqrt(k * 1000 / mass)
        omega = math.tau * hz
        amplitude = force * 1000 / (mass * (wn**2 - omega**2))
        for t, x, v, acc, external in result["samples"]:
            if t > result["forced_duration_s"]:
                break
            expected = amplitude * (math.sin(omega * t) - omega / wn * math.sin(wn * t))
            self.assertAlmostEqual(x, expected, places=9)
            self.assertAlmostEqual(
                v, amplitude * omega * (math.cos(omega * t) - math.cos(wn * t)), places=8
            )

    def test_damping_and_force_balance(self):
        force, k, mass, zeta = 70, 9, 18, 0.073
        result = solve(force, k, mass, 2.15, 8, zeta)
        samples = result["samples"]
        self.assertEqual(samples[0], [0, 0, 0, 0, 0])
        self.assertTrue(all(a[0] < b[0] for a, b in zip(samples, samples[1:])))
        self.assertEqual(samples[-1][0], result["duration_s"])
        c = 2 * zeta * math.sqrt(k * 1000 * mass)
        for t, x, v, acc, external in samples:
            self.assertAlmostEqual(mass * acc + c * v / 1000 + k * x, external, places=8)
        free = [row for row in samples if row[0] >= result["forced_duration_s"]]
        self.assertTrue(all(row[-1] == 0 for row in free))
        # 整个衰减周期后，位移与速度同相，只相差指数包络。
        ratio = math.exp(
            -math.tau * result["natural_hz"] * zeta * result["free_cycles"] / result["damped_hz"]
        )
        for idx in [1, 2, 3]:
            self.assertAlmostEqual(free[-1][idx], free[0][idx] * ratio, places=8)
        self.assertEqual(max(abs(r[1]) for r in samples), result["peak_mm"])
        self.assertEqual(max(abs(r[3]) for r in samples), result["peak_accel_m_s2"])

    def test_sampling_cap_and_quasistatic_limit(self):
        result = solve(100, 125, 10, 0.01, 100, 0.1)
        self.assertTrue(result["resolution_limited"])
        self.assertLessEqual(len(result["samples"]), 10000)
        self.assertIn(result["forced_duration_s"], {r[0] for r in result["samples"]})
        self.assertAlmostEqual(result["peak_mm"], 100 / 125, places=5)
        self.assertAlmostEqual(result["min_mm"], -100 / 125, places=5)
        zero = solve(0, 10, 40, 50, 1, 0.5)
        self.assertTrue(all(r[1:] == [0, 0, 0, 0] for r in zero["samples"]))

    def test_inputs(self):
        args = [15, 22, 35, 1, 5, 0.03]
        for idx, bad in [
            (0, -5),
            (1, 0),
            (2, 0),
            (3, 0.001),
            (3, 50.1),
            (4, 0),
            (4, 101),
            (4, True),
            (4, 2.5),
            (5, -0.01),
            (5, 0.51),
            (0, float("nan")),
            (3, float("inf")),
        ]:
            case = args.copy()
            case[idx] = bad
            with self.subTest(idx=idx, bad=bad), self.assertRaises(ValueError):
                solve(*case)


if __name__ == "__main__":
    unittest.main()
