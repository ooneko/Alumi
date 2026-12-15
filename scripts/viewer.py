"""Generate a self-contained HTML viewer for a multi-part Sculta GLB."""

from __future__ import annotations

import base64
import json
from pathlib import Path

_ASSETS = Path(__file__).resolve().parent.parent / "assets" / "viewer"


def write_html(path, glb_path, config, parts, *, title=None, summary=None):
    """Embed the model, configuration and part labels without external requests."""

    def asset(name):
        return (_ASSETS / name).read_text(encoding="utf-8")

    key = config.get("profile")
    source = {}
    if key in ("E2020", "E3030", "E4040"):
        profile = _ASSETS.parent / "profiles" / f"{key}.json"
        source = json.loads(profile.read_text(encoding="utf-8"))["source"]
    data = json.dumps(
        {
            "title": title or config.get("name") or "铝型材装配",
            "summary": summary or "",
            "source": source,
            "config": config,
            "parts": parts,
            "model": base64.b64encode(Path(glb_path).read_bytes()).decode("ascii"),
        },
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
    ).replace("<", "\\u003c")
    libs = "/* Three.js r180\n" + asset("LICENSE-three.txt") + "*/\n" + asset("three.min.js")
    html = (
        asset("index.html")
        .replace("/*STYLE*/", asset("style.css"))
        .replace("/*LIBRARY*/", libs)
        .replace("/*APP*/", asset("app.js"))
        .replace("/*DATA*/", data)
    )
    Path(path).write_text(html, encoding="utf-8")
