"""Reproduce the two illustrative workbench sway curves in the README."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import fem  # noqa: E402
import solve_case  # noqa: E402
from model import Design  # noqa: E402


def main():
    sample = json.loads((ROOT / "examples/demo-sway.json").read_text(encoding="utf8"))
    peaks = {}
    for code in ("E2020", "E3030"):
        model = Design({**sample, "profile": code})
        case = {key: model.mechanical[key] for key in ("frame", "section", "load", "mass")}
        case.update(members=model.members, zs=model.zs, lateral=model.lateral)
        motion = solve_case.horizontal(case, fem.solve(case))
        peaks[code] = motion["dynamic"]["y"]["peak_mm"]
        print(f"{code}   Y peak {peaks[code]:.4f} mm   X peak {motion['dynamic']['x']['peak_mm']:.4f} mm")
    print(f"Y peak reduction {1 - peaks['E3030'] / peaks['E2020']:.1%} under the demo assumptions")


if __name__ == "__main__":
    main()
