"""Build two independent desk orders and an offline side-by-side viewer."""

import argparse
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

sys.dont_write_bytecode = True
import geometry  # noqa: E402
import render_viewer  # noqa: E402
import shop  # noqa: E402


def build(folder):
    folder = Path(folder).absolute()
    here = Path(__file__).resolve().parent
    for key, issue in [("angle", "AD-1200-A2"), ("tap", "AD-1200-T2")]:
        desk = geometry.Desk(key)
        desk.export(folder)
        pack = folder / key
        pack.mkdir(exist_ok=True)
        shop.write(pack, key, {"id": issue})
    render_viewer.write(folder, folder / "angle.glb", folder / "tap.glb")
    for key in ("angle", "tap"):
        with ZipFile(folder / f"desk-{key}.zip", "w", ZIP_DEFLATED) as z:
            for part in ("extrusions", "panels", "assembly"):
                z.write(folder / key / (part + ".zip"), part + ".zip")
            for ext in ("step", "glb", "sculta", "png"):
                z.write(folder / f"{key}.{ext}", f"{key}.{ext}")
            z.write(here / "README.md", "README.md")
            z.write(here.parents[1] / "references/profiles.md", "profiles.md")
            z.write(here.parents[1] / "assets/LICENSE-Assets", "LICENSE-Assets")
    print(folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--out", type=Path, default=Path("build/desk"))
    build(parser.parse_args().out)
