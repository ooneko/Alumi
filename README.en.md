# Alumi

[Simplified Chinese](README.md) · English

**Design an aluminum extrusion frame, send each shop its drawings, then bolt the finished parts together at home.**

Tell Alumi where the bench needs to fit and what it will carry. Inspect the assembly in 3D and compare how different sections move under load. When the design is ready, download separate packages for the extrusion shop, panel shop and assembler.

[Download the 3D bench](https://github.com/ooneko/Alumi/releases/download/v0.1.2/workbench.html) · [Replay the sway test](https://github.com/ooneko/Alumi/releases/download/v0.1.2/sway-en.html) · [39-second assembly video](https://github.com/ooneko/Alumi/releases/download/v0.1.2/alumi-assembly-en.mp4) · [Quickstart](#quickstart)

## 1. Leave room for the bolt heads

Will a 900 mm frame fit a 900 mm recess? On this bench, each washer and bolt head adds 10 mm. The finished bench measures **920 mm** across. Set the overall width to 900 mm and Alumi sizes the bare frame to 880 mm. Leave extra clearance for installation.

![The frame grows by 140 mm. Rail length, panel width and hole count change together. The last shot shows the tapped joint.](docs/demo/design-en.gif)

Now widen the bare frame from 900 to 1040 mm. Front rail X03 grows from 840 to 980 mm. The top grows from 896 to 1036 mm. To keep the spacing between holes under 300 mm, Alumi adds two holes, bringing the total to ten.

Use brackets or pass a bolt through the post into a tapped rail end. Alumi flags bolts that would collide inside a post or block a side panel.

## 2. Compare sway before ordering

Put 40 kg on the bench and push it front to back with a peak force of 50 N once per second for five cycles. In this simulation, switching from 20 × 20 to 30 × 30 mm extrusions cuts peak travel by about **74%, from 2.82 mm to 0.72 mm**.

![Two frames under the same push. The animation magnifies both displacements 80 times. The chart shows travel in millimeters.](docs/demo/sway-en.gif)

[Open the English replay](https://github.com/ooneko/Alumi/releases/download/v0.1.2/sway-en.html) to switch directions, jump to peak travel and watch the frame settle. Enter the movement you can tolerate or turn off magnification to see the true deformation ratio.

The [example](examples/demo-sway.json) assumes fixed feet and illustrative values for joint stiffness and damping. Casters, unanchored feet or loose joints can allow more movement. Alumi asks for supplier data only when you request structural analysis. A listing or a photo of the exact section's specification table is a good starting point.

[Download the report and solvers](https://github.com/ooneko/Alumi/releases/download/v0.1.2/simulation-demo.zip) · [Check the assumptions](#benchmarks-and-checks)

## 3. Send each shop the files it needs

Here are the shop sheets for the original 900 mm bench. The extrusion shop needs cut lengths and tapped ends. The panel shop needs thicknesses and hole coordinates. Both sets of drawings use the same design revision.

![The extrusion order shows cut lengths and taps. The panel order shows two sheets and the hole pattern for the top.](docs/demo/workshops-en.png)

| Recipient | Contents | Sample |
|---|---|---|
| Extrusion shop | Cut list for 12 pieces, drilling and tapping drawings, section DXF and a separate hardware list for pricing | [Extrusion ZIP](https://github.com/ooneko/Alumi/releases/download/v0.1.2/extrusions.zip) |
| Panel shop | Cut sizes for the 18 mm plywood top and 4 mm clear back, hole coordinates and two 1:1 DXF files | [Panel ZIP](https://github.com/ooneko/Alumi/releases/download/v0.1.2/panels.zip) |

Send each shop its ZIP for a quote. Check the revision IDs, section dimensions, hole tolerances, finish and screw lengths before approving the order.

## 4. Bolt it together at home

The shops cut, drill and tap the parts. Start by sliding the T-nuts into the open ends of the rails. The clip shows bolt S022 passing through front post P02 into the M8 thread in rail X03.

[![Assembly clip showing T-nut insertion, a hex key turning the bolt and the top going on.](docs/demo/fasten-en.gif)](https://github.com/ooneko/Alumi/releases/download/v0.1.2/alumi-assembly-en.mp4)

[Download the full video · 39 seconds, 1080p](https://github.com/ooneko/Alumi/releases/download/v0.1.2/alumi-assembly-en.mp4) · [Assembly ZIP](https://github.com/ooneko/Alumi/releases/download/v0.1.2/assembly.zip) · [Animation source](tools/assembly-video/README.md#render-the-workbench-video)

The animation uses all 134 parts from the bench model. Jump to 00:11 for the through bolt, 00:20 for the gusset and 00:24 to check the diagonals. The assembly list gives the rail, slot face and distance from the end for every one of the 32 T-nuts.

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

Open `build/bench/index.html` to inspect the assembly offline. [Sculta](https://github.com/wrong-nebula/sculta) builds and checks the solids. The 3D model simplifies the threads. See the drawings for pitch and depth. The output folder contains `model.step`, `model.glb` and the editable `design.json`. To render four views from the generated Sculta script, run this command with Node.js installed.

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

Open the generated project's `README.md` for links to each ZIP. The drawings and spreadsheets share a design ID. Keep the parent project folder for your own records.

## More designs

Choose a 20, 30 or 40 mm square section from [FreeCAD-library](https://github.com/FreeCAD/FreeCAD-library). Each design uses one section, four continuous posts and two to six evenly spaced rectangular frames. Use plain brackets, gusseted brackets or tapped ends. Mount plywood, MDF, acrylic, polycarbonate or aluminum panels on any of the six faces.

| Example | Section | Bare frame in mm | Finished assembly in mm | Pieces including hardware |
|---|---|---:|---:|---:|
| [Workbench](examples/bench.json) | 30 × 30 | 900 × 520 × 720 | 920 × 531.5 × 745.5 | 134 |
| [Display shelf](examples/shelf.json) | 20 × 20 | 540 × 320 × 630 | 547 × 320 × 641 | 216 |
| [Equipment rack](examples/rack.json) | 40 × 40 | 1100 × 660 × 800 | 1117.5 × 680 × 800 | 103 |
| [Instrument enclosure](examples/enclosure.json) | 30 × 30 | 737 × 408.5 × 547.5 | 760 × 420 × 560 | 260 |

Dimensions are width × depth × height. The enclosure example sets `frame.reference` to `overall` so the finished assembly fits the specified space.

## Where Alumi runs

| Task | Requirement |
|---|---|
| Compare sections or rerun the analysis scripts | Python 3.10 or later |
| Build geometry | Alumi checks `SCULTA_BIN`, then `sculta` on your path, then `npx --yes sculta-3d@0.4.7`. The first npx run can require internet access. |
| Print PDFs | Install Chrome or Chromium, or set `CHROME_BIN` to its executable. Without a browser, Alumi writes printable A3 HTML. |
| Open the [3D demo](https://github.com/ooneko/Alumi/releases/download/v0.1.2/workbench.html) or [English sway replay](https://github.com/ooneko/Alumi/releases/download/v0.1.2/sway-en.html) | Download the HTML and open it locally. The 3D viewer requires WebGL 2. |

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

### Reproduce the sway comparison

```sh
python3 tools/compare-sway.py
python3 scripts/frame.py build examples/demo-sway.json -o build/sway
```

Both frames measure 900 × 520 × 720 mm. The model assumes a joint stiffness of 500 N·m/rad and a damping ratio of 3% for both. Changing the section changes the mass that moves with the frame. Alumi calculates lateral stiffness with a spatial frame model and uses a damped oscillator for each axis. The orange line in the replay is a preference, never a safety limit.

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
