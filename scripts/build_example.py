"""将 Sculta 示例导出为离线预览和配套模型。"""

import argparse
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from base64 import b64encode
from concurrent.futures import ThreadPoolExecutor
from html import escape
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import desk_shop
import rack_shop
import sheets
import shop
import workbook
from frame import sculta
from import_profiles import contour, metadata

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


def export(source, folder, *, step=True, preview=False):
    stem = source.stem
    shutil.copyfile(source, folder / source.name)
    cmd = sculta() + ["eval", "--strict", "--scene", "--json", "--out", stem + ".glb"]
    if step:
        cmd += ["--out", stem + ".step"]
    if preview:
        cmd += ["--render", stem + ".png", "--view", "iso", "--size", "950"]
    result = subprocess.run(
        cmd + [source.name], cwd=folder, capture_output=True, text=True, timeout=180, check=False
    )
    if result.returncode:
        raise ValueError(f"{source.name} 导出失败。{result.stderr or result.stdout}")
    report = json.loads(result.stdout)
    parts = report["parts"]
    if (
        not report["ok"]
        or report["boolean_approximate"]
        or not parts
        or any(
            not p["watertight"] or p["components"] != 1 or p["non_manifold_edges"]
            for p in parts.values()
        )
    ):
        raise ValueError(f"{source.name} 未通过实体校验")
    (folder / f"{stem}.json").write_text(json.dumps(parts, indent=1), encoding="utf8")
    print(source.name, len(parts), "solids")
    return parts


def viewer(template, folder, name, models, **values):
    assets = ROOT / "assets/viewer"
    notice = (assets / "LICENSE-three.txt").read_text(encoding="utf8")
    values["THREE"] = (
        "/* Three.js r180\n"
        + notice
        + "*/\n"
        + (assets / "three.min.js").read_text(encoding="utf8")
    )
    for token, stem in models.items():
        data = (folder / (stem + ".glb")).read_bytes()
        if len(data) < 20 or struct.unpack_from("<4sII", data) != (b"glTF", 2, len(data)):
            raise ValueError(f"{stem}.glb 格式异常")
        values[token] = b64encode(data).decode("ascii")
    source = template.read_text(encoding="utf8")
    for i, lang in enumerate(("zh", "en"), 1):
        html = re.sub(
            r"\{\{([^{}|\n]+)\|([^{}|\n]+)\}\}", lambda m, index=i: escape(m[index]), source
        )
        for token, value in values.items():
            html = html.replace(f"/*{token}*/", value)
        (folder / f"{name}-{lang}.html").write_text(html, encoding="utf8")


def packages(folder, issue, label, orders, extras):
    folder.mkdir(parents=True, exist_ok=True)

    def write(order):
        key, title, tabs, pages = order
        prefix = f"{issue}-{title}"
        with tempfile.TemporaryDirectory() as tmp:
            dst = Path(tmp)
            workbook.write(
                dst / "list.xlsx",
                f"{title}清单    /    {issue}",
                f"{label}    /    单位 mm    /    询价与试装复核稿",
                tabs,
            )
            sheets.book(dst, pages, prefix + "图")
            ready = sheets.print_pdf(dst)
            with ZipFile(dst / "pack.zip", "w", ZIP_DEFLATED) as z:
                z.write(dst / "list.xlsx", prefix + "清单.xlsx")
                z.write(dst / "book.html", prefix + "图.html")
                if ready:
                    z.write(dst / "book.pdf", prefix + "图.pdf")
                for filename, content in extras.get(key, {}).items():
                    z.writestr(filename, content)
            shutil.copyfile(dst / "pack.zip", folder / (key + ".zip"))
            return ready

    with ThreadPoolExecutor(max_workers=3) as pool:
        printed = list(pool.map(write, orders))
        if not all(printed):
            print("部分图册未打印 PDF，可打开包内 HTML 打印。", file=sys.stderr)


def check_size(parts, expected):
    for axis, length in enumerate(expected):
        size = max(p["bbox_max"][axis] for p in parts.values()) - min(
            p["bbox_min"][axis] for p in parts.values()
        )
        if abs(size - length) > 1e-4:
            raise ValueError(f"模型外廓与加工图 {expected} mm 不符")


def three_way_joint(folder):
    here = EXAMPLES / "basics" / "three-way-joint"
    parts = export(here / "model.sculta", folder)
    check_size(parts, (85, 75, 90))
    if set(parts) != {"Post", "SideY", "ClipY", "ButtonY", "BeamX", "CapX"}:
        raise ValueError("三向直角节点与预览件号不符")
    export(here / "key.sculta", folder, step=False)
    viewer(
        here / "viewer.html",
        folder,
        "three-way-joint",
        {"MODEL": "model", "KEY": "key"},
    )


def desk(folder):
    here = EXAMPLES / "furniture" / "desk"
    source = metadata()["E3030"]["source"]
    note = "欧标 3030 示例截面，槽 8、槽唇 2、芯孔 Ø5.0，DXF 单位 mm。沿用外轮廓与角孔，另设 M6 芯孔。\n"
    note += "\n".join(source[k] for k in ("author", "url", "license", "license_url"))
    for key, (issue, label) in desk_shop.VERSIONS.items():
        model = here / f"{key}.sculta"
        parts = export(model, folder, preview=True)
        expected = {
            value
            for row in desk_shop.parts_index(key)[2]
            for value in row[1:6]
            if value not in ("无", "端攻")
        }
        if set(parts) != expected:
            raise ValueError(f"{key} 与紧固索引的件号不符。{set(parts) ^ expected}")
        check_size(parts, (desk_shop.WIDTH, desk_shop.DEPTH, 750))
        outline, voids = contour(model, "outline"), contour(model, "voids")
        extras = {
            "panels": {
                f"{issue}-B01-outline.dxf": shop._drawing(
                    [(0, 0), (1200, 0), (1200, 600), (0, 600)]
                )
            },
            "extrusions": {
                f"{issue}-3030.dxf": shop._drawing(outline, voids),
                "截面说明.txt": note,
            },
        }
        packages(
            folder / key, issue, "书桌 · " + label, desk_shop.packages(key, outline, voids), extras
        )
        with ZipFile(folder / f"desk-{key}.zip", "w", ZIP_DEFLATED) as z:
            for part in ("extrusions", "panels", "assembly"):
                z.write(folder / key / (part + ".zip"), part + ".zip")
            for ext in ("step", "glb", "sculta", "png"):
                z.write(folder / f"{key}.{ext}", f"{key}.{ext}")
            z.write(here / "README.md", "README.md")
            z.write(ROOT / "references/profiles.md", "profiles.md")
            z.write(ROOT / "assets/LICENSE-Assets", "LICENSE-Assets")
    viewer(
        here / "viewer.html",
        folder,
        "desk",
        {"ANGLE": "angle", "TAP": "tap"},
        PROFILE_URL=escape(source["url"]),
        AUTHOR=escape(source["author"]),
    )


def validate_rack(rack, show):
    check_size(rack, (710, 280, 2400))
    check_size(show, (734.5, 292, 2400))
    if (
        len(rack) != 231
        or len(show) != 413
        or not rack.keys() <= show.keys()
        or sum(k.startswith("Seat_") for k in rack) != 54
        or sum(k.startswith("Carton_") for k in show) != 18
        or any(k.startswith(("Deck_10", "Seat_10")) for k in rack)
    ):
        raise ValueError("储物架件号与九层装配清单不符")
    for lr, x, sx in [("L", 10, 1), ("R", 700, -1)]:
        for fb, y, sy in [("F", 10, 1), ("B", 270, -1)]:
            post = lr + fb
            # 原芯孔加十组交叉孔，每组增加六个贯通环。
            if rack["Post_" + post]["genus"] != 61:
                raise ValueError(f"{post} 立柱孔数不符")
            for n, z in enumerate(rack_shop.Z, 1):
                for kind, cx, cy, size in (
                    ("CapX", x + sx * 6.5, y, (30, 8.5, 8.5)),
                    ("ButtonY", x, y + sy * 10.625, (9.5, 12.75, 9.5)),
                    ("ClipY", x, y + sy * 9.35, (10.2, 4.7, 19)),
                ):
                    uid = f"{kind}_{n:02d}_{post}"
                    for parts in (rack, show):
                        part = parts[uid]
                        for axis, center in enumerate((cx, cy, z)):
                            if (
                                abs(part["size"][axis] - size[axis]) > 1e-4
                                or abs(part["bbox_min"][axis] + size[axis] / 2 - center) > 1e-4
                            ):
                                raise ValueError(f"{uid} 与三向角节点的尺寸或朝向不符")
    for n, base in enumerate(rack_shop.Z[:-1], 1):
        plate = rack[f"Deck_{n:02d}"]
        top = plate["bbox_max"][2]
        if (
            plate["genus"]
            or plate["faces"] != 6
            or abs(plate["volume"] - 668 * 236 * 12) > 1e-4
            or abs(top - base - 10) > 1e-5
        ):
            raise ValueError(f"第 {n} 层板件与加工图不符")
        for side in "FB":
            beam = rack[f"Beam_{n:02d}_{side}"]
            if abs(top - beam["bbox_max"][2]) > 1e-4:
                raise ValueError(f"第 {n} 层板面与梁顶未齐平")
            for col, offset in zip("LCR", rack_shop.CENTERS):
                seat = rack[f"Seat_{n:02d}_{side}{col}"]
                x, _, z = seat["bbox_min"]
                if (
                    seat["genus"]
                    or abs(x - (20 + offset - 12)) > 1e-5
                    or abs(z - (base - 9)) > 1e-5
                ):
                    raise ValueError(f"第 {n} 层托件 {side}{col} 与安装图不符")


def storage_rack(folder):
    here = EXAMPLES / "furniture" / "storage_rack"
    models = {
        key: export(here / f"{key}.sculta", folder, step=key != "show")
        for key in ("seat", "joint", "rack", "show")
    }
    validate_rack(models["rack"], models["show"])
    export(EXAMPLES / "basics/three-way-joint/key.sculta", folder, step=False)
    viewer(here / "viewer.html", folder, "rack", {"MODEL": "show", "KEY": "key"})
    template = (here / "support.tpl").read_text(encoding="utf8")
    for lang, title in [
        ("zh", "九层储物架 · 静力对比"),
        ("en", "Nine-tier rack | Static comparison"),
    ]:
        text = (
            template.replace("LANGUAGE", "zh-CN" if lang == "zh" else "en")
            .replace("TITLE", title)
            .replace("ISZH", str(lang == "zh").lower())
        )
        (folder / f"rack-support-{lang}.html").write_text(text, encoding="utf8")
    deck = shop._drawing([(0, 0), (668, 0), (668, 236), (0, 236)])
    outline = contour(here / "rack.sculta", "outline")
    orders = rack_shop.packages(contour(here / "rack.sculta", "seatOutline"), outline)
    attribution = {
        "profiles.md": (ROOT / "references/profiles.md").read_bytes(),
        "LICENSE-Assets": (ROOT / "assets/LICENSE-Assets").read_bytes(),
    }
    packages(
        folder,
        rack_shop.ISSUE,
        "储物架 · 双钩扣件与穿柱杯头",
        orders,
        {
            "panels": {rack_shop.ISSUE + "-Deck-668x236-outline.dxf": deck},
            "extrusions": {
                rack_shop.ISSUE + "-2020.dxf": shop._drawing(outline, circles=[(0, 0, 2.1)]),
                **attribution,
            },
            "assembly": {
                rack_shop.ISSUE + "-三维装配.html": (folder / "rack-zh.html").read_bytes(),
                **attribution,
            },
        },
    )
    with ZipFile(folder / "rack-cad.zip", "w", ZIP_DEFLATED) as z:
        for stem in models:
            for suffix in (".sculta", ".glb", ".step"):
                if stem != "show" or suffix != ".step":
                    z.write(folder / (stem + suffix), stem + suffix)
        for filename, content in attribution.items():
            z.writestr(filename, content)
        for filename in ("model.sculta", "key.sculta"):
            z.write(EXAMPLES / "basics/three-way-joint" / filename, "three-way-joint/" + filename)
        z.write(ROOT / "assets/profiles/2020.sculta", "2020.sculta")
        readme = (here / "README.md").read_text(encoding="utf8")
        z.writestr("README.md", readme.replace("../../basics/three-way-joint/", "three-way-joint/")
                   .replace("../../../assets/profiles/", ""))
        detail = (EXAMPLES / "basics/three-way-joint/README.md").read_text(encoding="utf8")
        z.writestr("three-way-joint/README.md", detail.replace("../../furniture/storage_rack/", "../")
                   .replace("../../../assets/profiles/", "../")
                   .replace("../../../assets/hardware/connectors/", ""))
        z.write(ROOT / "assets/hardware/connectors/Clip2020.sculta", "three-way-joint/Clip2020.sculta")


if __name__ == "__main__":
    builders = {
        "three-way-joint": three_way_joint,
        "desk": desk,
        "storage-rack": storage_rack,
    }
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("example", choices=builders)
    parser.add_argument("-o", "--out", type=Path)
    args = parser.parse_args()
    folder = (args.out or Path("build") / args.example).absolute()
    if any(folder.resolve().is_relative_to(base) for base in (EXAMPLES, ROOT / "configs")):
        parser.error("请将输出目录设在 examples 和 configs 之外，避免覆盖源文件")
    folder.mkdir(parents=True, exist_ok=True)
    builders[args.example](folder)
    print(folder)
