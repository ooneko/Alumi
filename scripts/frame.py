#!/usr/bin/env python3
"""铝型材设计、Sculta 装配导出、出图与本机参数调整。"""

import argparse
from collections import Counter
from http.server import BaseHTTPRequestHandler, HTTPServer
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import webbrowser
import zipfile
import io

sys.dont_write_bytecode = True
import lists  # noqa: E402
import delivery  # noqa: E402
from urllib.parse import quote  # noqa: E402
import mechanics  # noqa: E402
import sheets  # noqa: E402
import shop  # noqa: E402
import viewer  # noqa: E402
from model import Design, KITS, ROOT  # noqa: E402

VERSION = "0.4.7"
STAMP = ".alumi.json"
LEGACY_STAMP = ".alu-frame.json"  # v0.1.0 输出在下次成功生成时迁移。


def report_json(data):
    return json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def sculta():
    if os.environ.get("SCULTA_BIN"):
        return [os.environ["SCULTA_BIN"]]
    if shutil.which("sculta"):
        return ["sculta"]
    if shutil.which("npx"):
        return ["npx", "--yes", "sculta-3d@" + VERSION]
    raise RuntimeError("需要 Sculta CLI 或 Node.js 18+（含 npx），详见 SKILL.md")


def engine(folder, design):
    (folder / "model.sculta").write_text(design.script, encoding="utf8")

    def run(args):
        p = subprocess.run(sculta() + args, cwd=folder, capture_output=True, text=True, timeout=150)
        if p.returncode:
            raise RuntimeError("Sculta 失败。" + (p.stderr or p.stdout)[-1200:])
        return json.loads(p.stdout)

    opts = ["--strict", "--scene", "--json"]
    meta = run(
        [
            "eval",
            *opts,
            "--out",
            "model.glb",
            "--out",
            "model.step",
            "--render",
            "preview.png",
            "--view",
            "iso",
            "--size",
            "1200",
            "model.sculta",
        ]
    )
    parts = meta["parts"]
    if (
        not meta["ok"]
        or meta.get("boolean_approximate")
        or set(parts) != {p["id"] for p in design.parts}
    ):
        raise ValueError("Sculta 严格检查失败或导出零件数不符")
    for uid, p in parts.items():
        if (
            not p["watertight"]
            or p["non_manifold_edges"]
            or p["non_manifold_verts"]
            or p["components"] != 1
            or p["volume"] <= 0
            or p["boundary_edges"]
            or not p["consistent_winding"]
        ):
            raise ValueError(f"{uid} 的几何检查未通过")
    bounds = [
        round(
            max(p["bbox_max"][i] for p in parts.values())
            - min(p["bbox_min"][i] for p in parts.values()),
            5,
        )
        for i in range(3)
    ]
    if design.target and any(abs(v - target) > 0.001 for v, target in zip(bounds, design.target)):
        raise ValueError(f"实际外廓 {bounds} 与指定的 {design.target} 不符，请检查五金和板厚")
    lint = run(["lint", *opts, "--critique", "model.sculta"])
    findings = Counter(f["code"] for f in lint["findings"])
    if any(c["kind"] not in {"FlushContact", "NearGap"} for c in lint["contacts"]) or any(
        f["severity"] == "error" for f in lint["findings"]
    ):
        raise ValueError("Sculta 检出异常接触或装配错误，请检查间距、螺钉与板件")
    for file, v in (("contacts.json", lint), ("geometry.json", dict(bounds_mm=bounds, parts=parts))):
        (folder / file).write_text(report_json(v), encoding="utf8")
    return bounds, findings


def summary(m):
    r = m.mechanical
    b = r["beam"]
    return f"静载初算{mechanics.LABELS[r['status']]}  ·  X 梁挠度 {b['deflection_mm']:.2f} / {b['limit_mm']:.2f} mm"


def stamp(folder, marker=STAMP):
    return {
        p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in folder.rglob("*")
        if p.is_file() and p != folder / marker and p.name != ".DS_Store"
    }


def verify_target(folder):
    if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
        raise ValueError("输出目录不能是软链接或普通文件")
    if not folder.exists() or not list(folder.iterdir()):
        return
    tag = folder / STAMP
    if not tag.exists():
        tag = folder / LEGACY_STAMP
    if not tag.is_file() or any(p.is_symlink() for p in folder.rglob("*")):
        raise ValueError("请选择空目录，避免覆盖现有文件")
    known = json.loads(tag.read_text(encoding="utf8"))
    files = stamp(folder, tag.name)
    if not isinstance(known, dict) or not {"model.glb", "design.json", "index.html"}.issubset(known):
        raise ValueError("无法识别输出目录清单，请另选空目录")
    dirs = {parent.as_posix() for name in known for parent in Path(name).parents}
    if any(p.is_dir() and p.relative_to(folder).as_posix() not in dirs for p in folder.rglob("*")):
        raise ValueError("目录含额外文件夹，请另选输出目录")
    if any(v != known.get(k) for k, v in files.items() if k != "design.json"):
        raise ValueError("目录含新增或另行修改的文件。请保留原件并另选输出目录")


def build(c, folder, pdf=True):
    folder = Path(os.path.abspath(folder))
    verify_target(folder)
    m = Design(c)
    bars = shop.plan(m.members, c.get("stock", {}))
    stock = {**shop.DEFAULT_STOCK, **c.get("stock", {})}
    folder.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".alumi-", dir=folder.parent) as staging:
        out = Path(staging) / "new"
        out.mkdir()
        bounds, findings = engine(out, m)
        (out / "design.json").write_text(report_json(c), encoding="utf8")
        (out / "mechanics.json").write_text(report_json(m.mechanical), encoding="utf8")
        info = (
            mechanics.markdown(m.mechanical)
            + "\n## 截面参数与来源\n\n"
            + "\n".join("- " + line for line in m.property_notes)
            + "\n"
        )
        (out / "mechanics.md").write_text(info, encoding="utf8")
        (out / "parts.json").write_text(report_json(m.parts), encoding="utf8")
        shutil.copyfile(ROOT / "references" / "profiles.md", out / "sources.md")
        shutil.copyfile(ROOT / "assets" / "LICENSE-Assets", out / "LICENSE-Assets")
        shop.dxf(out / "dxf", m.section, m.panels)
        steps = lists.write(out, m, bars, stock)
        sheets.write(out, m, bounds, steps, bars, stock)
        made_pdf = pdf and sheets.print_pdf(out)
        packages = delivery.write(out, m, bounds, steps, bars, stock, pdf)
        package_lines = []
        for key, ok in packages.items():
            stem, table, title = delivery.ROLES[key]
            package_lines.append(
                f"- [{stem}](交付/{stem}.zip)  ·  [{table}](交付/{stem}/{table}.xlsx)  ·  [{title}](交付/{stem}/{title}.{'pdf' if ok else 'html'})"
            )
        if m.simulation:
            package_lines.insert(0, "[先看晃动回放](交付/04-力学仿真/晃动回放.html)")
        package_index = "\n".join(package_lines)
        viewer.write_html(
            out / "index.html", out / "model.glb", c, m.parts, title=m.name, summary=summary(m)
        )
        detail = summary(m)
        paths = "，".join(f"{key} × {q}" for key, q in findings.items()) or "无"
        readme = f"""# Alumi 项目存档 · {delivery.version(m)}

分发时只取相应的独立压缩包。总目录含设计源文件和内部参数。

{package_index}

铝型材包内的配套五金单独报价，组装包按同一批物料点收。没有板件时板材包标注零件数为 0，无需下单。工艺公差、材料及许用值未核定前，图纸仅供询价与技术复核。

## 内部设计文件

{detail}。含五金总外廓 {sheets.mm(bounds)} mm。详读 mechanics.md 的适用边界，确认后再下单。

- 交互查看请用 [index.html](index.html)，离线修改后可下载 JSON。本机服务模式可直接重建全部成果。
- [设计图册](book.html) 含骨架投影、节点、孔图、排料、安装与力学摘要。{"可打印 book.pdf。" if made_pdf else "可用浏览器打印为横向 A3 PDF。"}
- [装配说明](assembly.md) 搭配 bom.csv、cuts.csv、machining.csv 和 fasteners.csv 使用。请先按图试装一角。
- drawings 内是分张 SVG。dxf 内是毫米制 1∶1 板件与原截面。加工前复核采购截面和材料公差，不能直接将截面图用作挤压模具图。
- design.json 为设计源。model.sculta 是展开的装配脚本，model.glb 与 model.step 为多实体模型。端面攻丝、滑块内牙为工艺标注，模型中省略牙型。角件、滑块与螺钉按目标尺寸建模。
- {len(m.parts)} 个实体通过 Sculta 严格闭合检查。装配提示为 {paths}。THIN_WALL 和 EXTREME_ASPECT 是长杆或薄板比例提示，GRAZING_GAP 可来自螺纹简化间隙。请按 contacts.json 中的件号核对，这些检查不替代实际公差或结构校核。
- sources.md 和 LICENSE-Assets 为截面来源、作者、修改及许可，分发模型时请附带。
"""
        (out / "README.md").write_text(readme, encoding="utf8")
        (out / STAMP).write_text(report_json(stamp(out)), encoding="utf8")
        verify_target(folder)
        old = Path(staging) / "previous"
        if folder.exists():
            folder.rename(old)
        try:
            out.rename(folder)
        except BaseException:
            if old.exists():
                old.rename(folder)
            raise
    print(
        f"{m.name}  ·  {len(m.parts)} 个实体  ·  {detail}  ·  {len(bars)} 根原料\n{folder}", flush=True
    )
    if pdf and (not made_pdf or not all(packages.values())):
        print("未生成 PDF，可打开 book.html 打印，或设置 CHROME_BIN。", file=sys.stderr)
    return m


def serve(folder, port, pdf, open_browser):
    class Handler(BaseHTTPRequestHandler):
        def reply(self, code, payload, ctype="application/json"):
            if not isinstance(payload, bytes):
                payload = report_json(payload).encode()
            self.send_response(code)
            if ctype == "application/zip":
                key = self.path[1:-4]
                name = delivery.ROLES[key][0] if key in delivery.ROLES else "项目存档"
                self.send_header(
                    "Content-Disposition", "attachment; filename*=UTF-8''" + quote(name + ".zip")
                )
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(payload)

        def do_GET(self):
            if self.headers.get("Host") != host:
                return self.reply(403, {"error": "仅限本机"})
            if self.path == "/sway.html":
                file = folder / delivery.BASE / delivery.ROLES["simulation"][0] / "晃动回放.html"
                if not file.is_file() or not file.resolve().is_relative_to(folder.resolve()):
                    return self.reply(404, {"error": "未启用仿真"})
                return self.reply(200, file.read_bytes(), "text/html; charset=utf-8")
            for key, (stem, _, title) in delivery.ROLES.items():
                if self.path in {"/" + key + ".zip", "/" + key + ".html"}:
                    download = self.path.endswith(".zip")
                    file = (
                        folder
                        / delivery.BASE
                        / ((stem + ".zip") if download else (stem + "/" + title + ".html"))
                    )
                    if not file.is_file() or not file.resolve().is_relative_to(folder.resolve()):
                        return self.reply(404, {"error": "当前方案未生成这一项"})
                    return self.reply(
                        200,
                        file.read_bytes(),
                        "application/zip" if download else "text/html; charset=utf-8",
                    )
            if self.path == "/project.zip":
                data = io.BytesIO()
                tag = folder / STAMP
                with zipfile.ZipFile(data, "w", zipfile.ZIP_DEFLATED) as z:
                    # 仅导出生成器自己的文件，不打包用户后加的材料。
                    allowed = json.loads(tag.read_text(encoding="utf8"))
                    for file in folder.rglob("*"):
                        name = file.relative_to(folder).as_posix()
                        if (
                            not file.is_symlink()
                            and file.is_file()
                            and name in allowed
                            and file.resolve().is_relative_to(folder.resolve())
                        ):
                            z.write(file, "project/" + name)
                    z.writestr("project/" + STAMP, report_json(allowed))
                return self.reply(200, data.getvalue(), "application/zip")
            files = {
                "/": "index.html",
                "/index.html": "index.html",
                "/book.html": "book.html",
                "/book.pdf": "book.pdf",
            }
            name = files.get(self.path)
            if not name or not (folder / name).is_file():
                return self.reply(404, {"error": "文件不存在"})
            self.reply(
                200,
                (folder / name).read_bytes(),
                "application/pdf" if name.endswith(".pdf") else "text/html; charset=utf-8",
            )

        def do_POST(self):
            if (
                self.path != "/rebuild"
                or self.headers.get("Host") != host
                or self.headers.get("Origin") != url
            ):
                return self.reply(403, {"error": "仅接受本机页面提交"})
            try:
                count = int(self.headers.get("Content-Length", 0))
                if not 0 < count <= 65536 or self.headers.get_content_type() != "application/json":
                    raise ValueError("请提交有效 JSON")
                cfg = json.loads(self.rfile.read(count))
                build(cfg, folder, pdf)
            except Exception as error:
                return self.reply(422, {"error": str(error)})
            self.reply(200, {"ok": True})

    class Server(HTTPServer):
        def get_request(self):
            sock, addr = super().get_request()
            sock.settimeout(8)
            return sock, addr

    with Server(("127.0.0.1", port), Handler) as server:
        host = f"127.0.0.1:{server.server_port}"
        url = "http://" + host
        print(f"预览与调整 {url}/   ·   设计图 {url}/book.html   ·   Ctrl+C 停止", flush=True)
        if open_browser:
            threading.Timer(0.3, webbrowser.open, args=[url + "/"]).start()
        server.serve_forever()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["build", "serve", "compare"])
    parser.add_argument("config", type=Path, help="JSON 方案")
    parser.add_argument("-o", "--out", type=Path, default=Path("alu-output"), help="成果目录")
    parser.add_argument("--port", type=int, default=0, help="本机端口，默认自动选择")
    parser.add_argument("--open", action="store_true", help="自动打开浏览器")
    parser.add_argument("--no-pdf", action="store_true", help="仅生成 HTML 与 SVG 图纸")
    a = parser.parse_args()
    c = json.loads(a.config.read_text(encoding="utf-8-sig"))
    if not isinstance(c, dict):
        raise ValueError("配置必须是 JSON 对象")
    if a.command == "compare":
        print("选型初估。换型不会沿用原规格的商家参数及接头许用值。")
        print("型材    杆件质量     X 梁挠度 / 限值      梁端需求      静载初算")
        for key in KITS:
            try:
                trial = {**c, "profile": key, "simulation": False}
                if key != c.get("profile"):
                    trial.pop("properties", None)
                    trial["load"] = {
                        k: v
                        for k, v in c["load"].items()
                        if k not in {"E_MPa", "allowable_MPa", "joint_allowable_N"}
                    }
                m = Design(trial)
                shop.plan(m.members, c.get("stock", {}))
                r = m.mechanical
                print(
                    f"{key}   {r['mass']['profiles_kg']:6.2f} kg    {r['beam']['deflection_mm']:5.2f} / {r['beam']['limit_mm']:.2f} mm     {r['joint']['demand_N']:7.2f} N    {mechanics.LABELS[r['status']]}"
                )
            except ValueError as error:
                print(key, "不适用", error)
        return
    build(c, a.out, not a.no_pdf)
    if a.command == "serve":
        serve(a.out, a.port, not a.no_pdf, a.open)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except (
        ValueError,
        KeyError,
        RuntimeError,
        TypeError,
        OverflowError,
        OSError,
        subprocess.TimeoutExpired,
    ) as exc:
        sys.exit(f"生成失败，{exc}")
