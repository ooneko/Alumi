# Alumi

**Design an aluminum extrusion frame in Codex or on the command line. Get a 3D assembly and separate drawings for each workshop.**

English · [Simplified Chinese](README.zh-CN.md) · [Download demos](https://github.com/ooneko/Alumi/releases/latest)

<p align="center">
  <img src="docs/demo/assembly.gif" alt="The workbench comes apart, highlights beam X03 and its 840 mm cut length, then fits back together." width="100%">
</p>

Will a 900 mm bench fit in a 900 mm recess? The workbench above needs **920 mm** once you include the screw heads. Alumi can start with the bare frame dimensions or work backwards from the space you have.

| Example | Section | Bare frame in mm | Finished assembly in mm | Pieces including hardware |
|---|---|---:|---:|---:|
| [Workbench](examples/bench.json) | 30 × 30 | 900 × 520 × 720 | 920 × 531.5 × 745.5 | 134 |
| [Display shelf](examples/shelf.json) | 20 × 20 | 540 × 320 × 630 | 547 × 320 × 641 | 216 |
| [Equipment rack](examples/rack.json) | 40 × 40 | 1100 × 660 × 800 | 1117.5 × 680 × 800 | 103 |
| [Instrument enclosure](examples/enclosure.json) | 30 × 30 | 737 × 408.5 × 547.5 | 760 × 420 × 560 | 260 |

Dimensions are width × depth × height. The enclosure example sets `frame.reference` to `overall` so the finished assembly fits the specified space.

---

## Features

- **Frame geometry.** Choose a 20, 30 or 40 mm square section from [FreeCAD-library](https://github.com/FreeCAD/FreeCAD-library). Place two to six rectangular frames along four continuous posts. Each design uses one section.
- **Joints and holes.** Use plain brackets, gusseted brackets or bolts through posts into tapped beam ends. Alumi rejects bolts that would collide inside a post. The drawings specify thread pitch and depth. The 3D model simplifies the threads.
- **Panels.** Mount plywood, MDF, acrylic, polycarbonate or aluminum on any of the six outside faces. Each panel gets a hole table and a full-size DXF.
- **Assembly inspection.** [Sculta](https://github.com/wrong-nebula/sculta) builds and checks the solids. Rotate the assembly, pull it apart and select a beam to match its ID to the cut list.
- **Optional analysis.** Compare vertical deflection, push the frame in four directions and replay the motion after release.

---

## Quickstart

You need Python 3.10 or later and either the Sculta CLI or Node.js 18 or later with npx. Alumi uses the Python standard library.

```sh
git clone https://github.com/ooneko/Alumi.git
cd Alumi
```

### Option 1. Edit the workbench in a browser

```sh
python3 scripts/frame.py serve examples/bench.json -o build/bench --open
```

Change the width, then regenerate. Check the new beam length and panel hole positions before downloading the drawings. The server listens on the local machine. Press Ctrl+C to stop it. To resume, use `build/bench/design.json` as the input.

### Option 2. Generate the files without starting a server

```sh
python3 scripts/frame.py build examples/bench.json -o build/bench
```

Open `build/bench/index.html` to inspect the assembly offline. The same folder contains `model.step`, `model.glb` and the editable `design.json`. To render four views from the generated Sculta script, run this command with Node.js installed.

```sh
npx --yes sculta-3d@0.4.7 eval --strict --scene --view quad --size 1200 \
  --render build/bench-views.png build/bench/model.sculta
```

<p align="center">
  <img src="docs/demo/workbench-views.png" alt="Front, right, top and isometric views of the assembled workbench." width="520">
</p>

---

## For AI agents

The [Alumi skill](SKILL.md) lets Codex edit a design and regenerate its workshop files. Run this once in the cloned repository on macOS or Linux. It leaves any existing installation in place.

```sh
skills="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills"
if [ ! -e "$skills/alumi" ] && [ ! -L "$skills/alumi" ]; then
  ln -s "$PWD" "$skills/alumi"
fi
```

Try this in a new Codex conversation.

> Use $alumi to design an instrument enclosure that fits inside 760 × 420 × 560 mm, including the fasteners. Leave the front open. Use a 5 mm aluminum top and 4 mm clear acrylic sides and back. Give me separate drawings for the extrusion shop, the panel shop and the assembler.

The skill asks for supplier data only when you request structural analysis. A product listing or a photo of the exact section's specification sheet is a good starting point. Check the units. A profile that gives 1.25 m/kg weighs 0.8 kg/m. To calculate bending stiffness, you also need the elastic modulus and second moment of area.

## Workshop files

[Download the three workbench packages](https://github.com/ooneko/Alumi/releases/download/v0.1.1/workshop-samples.zip) or open the generated project's `README.md` for links to each ZIP. The design ID on the drawings and spreadsheets lets the workshops check that they have the same revision.

| Recipient | What to send |
|---|---|
| 01 · Extrusion shop | Cut list, saw schedule, drilling and tapping drawings, section DXF and a separate hardware list for pricing |
| 02 · Panel shop | Material, thickness, finished dimensions, hole coordinates and a 1:1 DXF per panel |
| 03 · Assembler | Receiving checklist, numbered views, joint and fastener locations, installation sequence and offline 3D viewer |
| 04 · Design reviewer, on request | Sway replay, report, Excel results, VTK files, CSV time histories and Python scripts to repeat the analysis |

Keep the parent project folder for your own records. It includes the source design and any supplier data you entered.

## Where Alumi runs

| Task | Requirement |
|---|---|
| Compare sections or rerun the analysis scripts | Python 3.10 or later |
| Build geometry | Alumi checks `SCULTA_BIN`, then `sculta` on your path, then `npx --yes sculta-3d@0.4.7`. The first npx run can require internet access. |
| Print PDFs | Install Chrome or Chromium, or set `CHROME_BIN` to its executable. Without a browser, Alumi writes printable A3 HTML. |
| Open the [3D demo](https://github.com/ooneko/Alumi/releases/download/v0.1.1/workbench.html) or [English sway replay](https://github.com/ooneko/Alumi/releases/download/v0.1.1/sway-en.html) | Download the HTML and open it locally. The 3D viewer requires WebGL 2. |

The local editor, skill instructions, reference guides and generated workshop documents currently use Simplified Chinese.

## Documentation

| Goal | Guide |
|---|---|
| Set dimensions, joints, panels and saw allowances | [Design configuration](references/config.md) |
| Check slot dimensions and trace the original models | [Section library](references/profiles.md) |
| Convert density and mass per meter | [Material inputs](references/materials.md) |
| Check beam deflection, posts and end reactions | [Hand calculations](references/mechanics.md) and [vertical finite elements](references/fem.md) |
| Model the feet, joint stiffness and push direction | [Lateral frame model](references/lateral.md) |
| Choose a push frequency and estimate decay | [Sway model](references/sway.md) |

---

## Benchmarks and checks

### Which section meets the deflection target?

```sh
python3 scripts/frame.py compare examples/bench.json
```

The workbench carries a 40 kg distributed load. The two main beams share it equally. The comparison keeps the bare frame dimensions fixed, so a wider post shortens the clear span. The target is the span divided by 300.

| Section | Mass of extrusions | Main beam deflection | Target |
|---|---:|---:|---:|
| 20 × 20 | 3.82 kg | 4.71 mm | 2.87 mm |
| 30 × 30 | 7.33 kg | 1.07 mm | 2.80 mm |
| 40 × 40 | 14.06 kg | 0.32 mm | 2.73 mm |

The 30 mm section is the lightest of these three that meets the example's deflection target. Material strength and joint capacity still need supplier data.

### How much does it move?

[Open the English replay](https://github.com/ooneko/Alumi/releases/download/v0.1.1/sway-en.html) · [Download the simulation files](https://github.com/ooneko/Alumi/releases/download/v0.1.1/simulation-demo.zip)

<p align="center">
  <img src="docs/demo/sway-en.png" alt="The simulated top moves 0.73 mm sideways and 0.72 mm front to back. The chart shows the motion after release." width="100%">
</p>

The [demo](examples/demo-sway.json) assumes fixed feet and a 40 kg load. A 50 N sinusoidal force acts at 1 Hz for five cycles along each axis separately. Peak travel from rest is **0.73 mm sideways** and **0.72 mm front to back**. After release, the amplitude falls to a tenth of its initial value in about two seconds.

```sh
python3 scripts/frame.py build examples/demo-sway.json -o build/sway
```

Alumi uses a spatial frame model for static pushes and a damped oscillator for each direction of motion. The replay magnifies the calculated displacement. Turn off magnification to see the true deformation ratio. The orange marker shows your preferred limit.

For your own analysis, set `simulation` to `true`. Check the supports, load placement, section properties, joint stiffness and damping. The demo sets `allow_estimates` to `true` to fill gaps with illustrative values. Use that setting only if you accept those assumptions.

These calculations cannot establish a load rating. Sliding feet, casters and loose joints can change the response. Check panel bending, anchorage, tipping and joint strength before fabrication.

---

## Contributing

Run the tests from the repository root.

```sh
python3 -B -m unittest discover -s tests
```

When [reporting a problem](https://github.com/ooneko/Alumi/issues), include a minimal design JSON, the command you ran and the affected part ID. Remove private supplier details first.

## License

Alumi's original code uses the [MIT License](LICENSE). The derived section data follows [CC BY 3.0](assets/LICENSE-Assets). See the [authors, sources and changes](references/profiles.md). The viewer bundles [Three.js under MIT](assets/viewer/LICENSE-three.txt). Alumi calls Sculta as a separate GPL-3.0-or-later program.
