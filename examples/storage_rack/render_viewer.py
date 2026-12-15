"""Render the rack preview as two offline, standalone HTML files."""

import base64
from pathlib import Path
from html import escape
import re

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[1] / "assets" / "viewer"


def write(folder: Path, glb_path: Path):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    mesh = Path(glb_path).read_bytes()
    if not mesh.startswith(b"glTF"):
        raise ValueError("Expected a binary glTF model")
    code = (ASSETS / "three.min.js").read_text(encoding="utf-8")
    notice = (ASSETS / "LICENSE-three.txt").read_text(encoding="utf-8")
    template = (HERE / "viewer.html").read_text(encoding="utf-8")
    for i, lang in enumerate(("zh", "en")):

        def translate(match):
            value = match.group(1).split("|")[i]
            return escape(value)

        text = re.sub(r"\{\{([^{}\n]+\|[^{}\n]+)\}\}", translate, template)
        text = text.replace("/*THREE*/", "/* Three.js r180\n" + notice + "*/\n" + code)
        text = text.replace("/*MODEL*/", base64.b64encode(mesh).decode("ascii"))
        (folder / f"rack-{lang}.html").write_text(text, encoding="utf-8")
