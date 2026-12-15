# Alu Frame

**English** · [简体中文](README.zh-CN.md) · [Download the demo files](https://github.com/ooneko/alu-frame/releases/latest)

Design a four-post aluminum extrusion frame, inspect the assembly in 3D, and give each workshop its own drawings. Alu Frame works as a [Codex skill](SKILL.md) or a local Python CLI. It uses [FreeCAD-library](https://github.com/FreeCAD/FreeCAD-library) cross-sections and [Sculta](https://github.com/wrong-nebula/sculta) for geometry.

![A workbench rotates, separates into parts, highlights an 840 mm beam and comes back together](docs/demo/assembly.gif)

## Demo

The [workbench](examples/bench.json) has a **900 × 520 × 720 mm** bare frame, a plywood top and a clear polycarbonate back. One set of beams uses tapped ends. The other uses reinforced brackets. Count the screw heads and panels and the outside dimensions become **920 × 531.5 × 745.5 mm**. Set `frame.reference` to `overall` to work backwards from a size limit.

| Try it | What to look for |
|---|---|
| [3D assembly](https://github.com/ooneko/alu-frame/releases/download/v0.1.0/workbench.html) | Rotate, explode, hide groups or select a part to find its ID and size. |
| [Sway replay](https://github.com/ooneko/alu-frame/releases/download/v0.1.0/sway.html) | Switch push direction, scrub the motion, jump to peak travel or watch the frame settle. Turn off magnification to see the model at its true deformation ratio. |
| [Fabrication and assembly samples](https://github.com/ooneko/alu-frame/releases/download/v0.1.0/workshop-samples.zip) | Inspect the individual supplier packages for the same workbench. |
| [Reproducible analysis](https://github.com/ooneko/alu-frame/releases/download/v0.1.0/simulation-demo.zip) | Read the illustrated report or rerun its solvers from the extracted directory. |

Download the HTML files and open them locally. They work offline. The current interface, skill instructions and generated shop documents are in Simplified Chinese.

### How much does it move?

![Side-by-side displacement comparison, a magnified frame and a time trace of the simulated push and release](docs/demo/sway.png)

In the [illustrative case](examples/demo-sway.json), the bench carries 40 kg. A sinusoidal push reaches 50 N once per second for five cycles along each axis separately. The estimated peak distance from rest is **0.73 mm left–right** and **0.72 mm front–back**. The example assumes anchored feet and illustrative joint stiffness and damping. These values describe the example only. The orange line is an adjustable preference, never a safety limit.

## Run locally

Use Python 3.10+ and either the Sculta CLI or Node.js 18+ with npx. The Python code uses only the standard library. The fallback command fetches `sculta-3d@0.4.7` on first use. Chrome or Chromium enables automatic PDF export. Set `CHROME_BIN` or `SCULTA_BIN` to an executable path if needed. Without Chrome the generator produces printable A3 HTML.

```sh
git clone https://github.com/ooneko/alu-frame.git
cd alu-frame
python3 scripts/frame.py serve examples/bench.json -o build/bench --open
```

Edit dimensions, section, joints, boards or loads in the browser. Regenerate to update the model, part numbers and drawings together. The service binds to loopback only. Stop it with Ctrl+C. To resume, run the same command with `build/bench/design.json` as input. On macOS you can also double-click `启动设计.command`.

```sh
# Compare three sections, generate the separate shop packages, or run the demo analysis
python3 scripts/frame.py compare examples/bench.json
python3 scripts/frame.py build examples/bench.json -o build/bench
python3 scripts/frame.py build examples/demo-sway.json -o build/sway
python3 -B -m unittest discover -s tests
```

### Install as a skill

From the cloned directory, link it into your local Codex skill directory on macOS or Linux. An existing installation is left untouched.

```sh
skills="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills"
if [ ! -e "$skills/alu-frame" ] && [ ! -L "$skills/alu-frame" ]; then
  ln -s "$PWD" "$skills/alu-frame"
fi
```

Try this in a new Codex conversation.

> Use $alu-frame to design a 760 × 420 × 560 mm instrument enclosure including fasteners. Leave the front open, use a 5 mm aluminum top and 4 mm clear acrylic sides and back. Give me separate shop drawings and assembly instructions.

## Deliverables

Open the `交付/` directory in the output. Each ZIP is self-contained and shares the design ID printed on the drawings and spreadsheets. Keep the parent project folder for your own records.

| Package | Contents |
|---|---|
| 01 · Extrusion supplier | Cut lengths, saw schedule, drilling and tapping, section DXF, connection details, separate hardware quotation |
| 02 · Panel supplier | Material, thickness, finished dimensions, hole coordinates and a 1:1 DXF for each panel |
| 03 · Assembly | Receiving checklist, numbered views, joint map, fastener positions, installation sequence and offline 3D view |
| 04 · Analysis, on request | Sway replay, report, displacement and stress plots, reaction forces, Excel, VTK, CSV histories, inputs and standalone Python solvers |

The parent folder also contains STEP, GLB, the Sculta script, editable JSON, SVG sheets, contact checks and a combined drawing book. STEP models use simplified fasteners. Thread pitch and effective depth are specified on the drawings.

## Scope and analysis inputs

The generator supports four continuous posts, 2–6 equally spaced rectangular frames and one square section per design. The included sections are OpenBuilds V-Slot 20 × 20, Misumi HFS 30 × 30 and a light I-type 40 × 40. It supports external plywood, MDF, acrylic, polycarbonate and aluminum panels on six faces. See the [configuration reference](references/config.md).

**Only request supplier data for structural analysis.** For a real analysis, provide the selected SKU, cross-section drawing, material state, section properties, load placement, supports, connection data and push conditions. A product listing or a photo of the specification table is a good starting point. Distinguish kg/m from m/kg and kg/m³. Linear mass determines self-weight. It cannot establish bending stiffness.

Set `simulation` to true to generate the fourth package. Missing data is flagged. Only use `allow_estimates` with explicit agreement to an illustrative run. The demo enables this option and must not be used as a product specification.

- [Vertical loads](references/fem.md) use axial posts and simply supported Euler–Bernoulli beams.
- [Four lateral pushes](references/lateral.md) use a 3D linear frame with rotational springs at beam ends and fixed or pinned feet.
- [Sway and decay](references/sway.md) use an equivalent damped single-degree-of-freedom model per axis. The replay scales the static shape by the calculated response.
- [Material inputs](references/materials.md) and [hand checks](references/mechanics.md) document assumptions and units.

These are separate screening models. They do not establish rated capacity. Verify supplier dimensions, tolerances, joint slip, panel bending, anchorage, overturning, fatigue and real dynamic behavior before fabrication or use. Unanchored feet, caster motion and floor contact require a different support model.

## Credits and licenses

Original project code is available under the [MIT License](LICENSE). Derived FreeCAD section data follows [CC BY 3.0](assets/LICENSE-Assets). See [authors, pinned sources and changes](references/profiles.md). The bundled Three.js viewer uses the [Three.js MIT license](assets/viewer/LICENSE-three.txt). Sculta is a separately installed GPL-3.0-or-later CLI. Its binary is not distributed here.
