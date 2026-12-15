"""由独立 Sculta 配件的注释、放置示例及几何结果生成离线目录。"""
import argparse
from base64 import b64encode
import json
from pathlib import Path
import re
import subprocess

from frame import sculta

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / "assets/hardware"
VIEWS = {
    ("Hinge",): [.36, 1.6, 1.07],
    ("CupJig",): [.43, 1.72, 1.28],
    ("Concealed",): [1, 1.8, .68],
    ("Hammer",): [.55, -1, 1.6],
    ("GD",): [-.79, .79, 1.55],
    ("Gusset", "Joint", "Angle", "BeamBend"): [1.2, .92, -1],
    ("Plate", "Straight", "Beam"): [.35, 1.2, .64],
    ("Leaf",): [1.48, 1.42, 1.18],
    ("Foot",): [.8, .63, 1.74],
}


def describe(path):
    key = path.stem
    src = path.read_text(encoding="utf8")
    lines = src.splitlines()
    name, origin = lines[0].removeprefix("# ").split("· mm ·")
    call = next(s for s in lines if s.startswith(key + " = ")).split(" = ")[1].split(" | ")[0]
    view = next((v for prefixes, v in VIEWS.items() if key.startswith(prefixes)), [1, 1.2, 1.4])
    item = dict(name=name.strip(), origin=origin.strip(), cat=path.parent.name,
                view=view, source=src, call=call)
    photo = re.search(r"IMG_\d+(?: \d+)?\.JPG", lines[1])
    if photo:
        item.update(photo=photo[0], note=lines[1].removeprefix("# "))
    else:
        item.update(author=lines[1][2:], src=lines[2][2:].split()[0], note=lines[3][2:])
    if key.startswith("GD"):
        item["height"], item["travel"] = {"40": (71, 10), "60": (82, 10), "80": (102, 15)}[key[2:4]]
    return item


def build(dest, step=False):
    dest.mkdir(parents=True, exist_ok=True)
    items = {}
    command = sculta() + ["eval", "--strict", "--scene", "--json"]
    for path in sorted(LIBRARY.glob("*/*.sculta")):
        key = path.stem
        item = describe(path)
        glb = dest / (key + ".glb")
        args = command + ["--out", glb]
        if step:
            args += ["--out", glb.with_suffix(".step")]
        result = subprocess.run(args + [path], capture_output=True, text=True, timeout=180)
        if result.returncode:
            raise ValueError(f"{key} 导出失败。{result.stderr or result.stdout}")
        report = json.loads(result.stdout)
        ps = report["parts"].values()
        if report["boolean_approximate"] or not all(p["watertight"] and p["components"] == 1 for p in ps):
            raise ValueError(f"{key} 含无效实体")
        size = [max(p["bbox_max"][i] for p in ps) - min(p["bbox_min"][i] for p in ps) for i in range(3)]
        item.update(size=" × ".join(f"{round(s, 3):g}" for s in size), glb=b64encode(glb.read_bytes()).decode())
        items[key] = item
    viewer = ROOT / "assets/viewer"
    js = "/*" + (viewer / "LICENSE-three.txt").read_text() + "*/\n" + (viewer / "three.min.js").read_text()
    html = (LIBRARY / "viewer.html").read_text().replace("{COUNT}", str(len(items)))
    data = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")
    (dest / "index.html").write_text(html.replace("/*THREE*/", js).replace("/*DATA*/", data), encoding="utf8")
    print(len(items), dest / "index.html")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "build/hardware")
    parser.add_argument("--step", action="store_true", help="同时导出 STEP 文件")
    args = parser.parse_args()
    build(args.out, args.step)
