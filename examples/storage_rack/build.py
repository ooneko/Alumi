#!/usr/bin/env python3
"""Build the AR-710-F1 rack example and each independent workshop package."""

import argparse
import json
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

sys.dont_write_bytecode = True
import geometry  # noqa: E402
import shop  # noqa: E402
import render_viewer  # noqa: E402


def validate(folder):
    rack = json.loads((folder / "rack.json").read_text(encoding="utf8"))
    show = json.loads((folder / "show.json").read_text(encoding="utf8"))
    assert len(rack) == 111 and len(show) == 293
    assert sum(name.startswith("Seat_") for name in rack) == 54
    assert sum(name.startswith("Carton_") for name in show) == 18
    for n in range(1, 10):
        base = 32 + 262 * (n - 1)
        plate = rack[f"Deck_{n:02d}"]
        assert plate["genus"] == 0 and plate["faces"] == 6
        assert abs(plate["volume"] - 668 * 236 * 12) < 0.0001
        assert abs(plate["bbox_max"][2] - base - 10) < 1e-5
        for side in "FB":
            beam = rack[f"Beam_{n:02d}_{side}"]
            assert abs(plate["bbox_max"][2] - beam["bbox_max"][2]) < 0.0001
            for col, x in zip("LCR", geometry.PIVOTS):
                seat = rack[f"Seat_{n:02d}_{side}{col}"]
                assert seat["genus"] == 0
                assert abs(seat["bbox_min"][0] - x + 12) < 1e-5
                assert abs(seat["bbox_min"][2] - base + 9) < 1e-5
    assert not any(k.startswith(("Deck_10", "Seat_10", "Screw")) for k in rack)
    for model, expected in [(rack, [710, 280, 2400]), (show, [734.5, 292, 2400])]:
        for axis, v in enumerate(expected):
            assert abs(max(p["bbox_max"][axis] for p in model.values()) - v) < 0.0001


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--out", type=Path, default=Path("build/storage-rack"))
    args = parser.parse_args()
    folder = args.out.absolute()
    folder.mkdir(parents=True, exist_ok=True)
    geometry.build(folder)
    validate(folder)
    render_viewer.write(folder, folder / "show.glb")
    template = Path(__file__).with_name("support.tpl").read_text(encoding="utf8")
    for lang, title in [("zh", "九层储物架 · 静力对比"), ("en", "Nine-tier rack | Static comparison")]:
        text = (
            template.replace("LANGUAGE", "zh-CN" if lang == "zh" else "en")
            .replace("TITLE", title)
            .replace("ISZH", str(lang == "zh").lower())
        )
        (folder / f"rack-support-{lang}.html").write_text(text, encoding="utf8")
    shop.write(folder)
    with ZipFile(folder / "assembly.zip", "a", ZIP_DEFLATED) as z:
        z.write(folder / "rack-zh.html", "AR-710-F1-三维装配.html")
    with ZipFile(folder / "rack-cad.zip", "w", ZIP_DEFLATED) as z:
        for stem in ("seat", "joint", "rack", "show"):
            for suffix in (".sculta", ".glb", ".step"):
                file = folder / (stem + suffix)
                if file.is_file():
                    z.write(file, file.name)
        z.write(Path(__file__).with_name("README.md"), "README.md")
    print("AR-710-F1", folder)


if __name__ == "__main__":
    main()
