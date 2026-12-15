"""Write both offline editions of the desk joint comparison."""

from __future__ import annotations

import base64
from html import escape
import json
from pathlib import Path
import re
import struct


HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[1] / "assets"


def _encode(glb_path):
    data = glb_path if isinstance(glb_path, bytes) else Path(glb_path).read_bytes()
    if len(data) < 20 or struct.unpack_from("<4sII", data) != (b"glTF", 2, len(data)):
        raise ValueError("Expected a glTF 2.0 binary model")
    return base64.b64encode(data).decode("ascii")


def write(folder, angle_glb, tap_glb):
    """Embed the same two Sculta assemblies, controls and licenses in each file."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    template = (HERE / "viewer.html").read_text(encoding="utf-8")
    library = (ASSETS / "viewer" / "three.min.js").read_text(encoding="utf-8")
    notice = (ASSETS / "viewer" / "LICENSE-three.txt").read_text(encoding="utf-8")
    source = json.loads(
        (ASSETS / "profiles" / "E3030.json").read_text(encoding="utf-8")
    )["source"]
    models = (_encode(angle_glb), _encode(tap_glb))
    for index, lang in enumerate(("zh", "en")):

        def translate(match):
            return escape(match.group(index + 1))

        html = re.sub(r"\{\{([^{}|\n]+)\|([^{}|\n]+)\}\}", translate, template)
        html = html.replace("/*PROFILE_URL*/", escape(source["url"]))
        html = html.replace("/*AUTHOR*/", escape(source["author"]))
        html = html.replace(
            "/*THREE*/", "/* Three.js r180\n" + notice + "*/\n" + library
        )
        html = html.replace("/*ANGLE*/", models[0]).replace("/*TAP*/", models[1])
        (folder / f"desk-{lang}.html").write_text(html, encoding="utf-8")
