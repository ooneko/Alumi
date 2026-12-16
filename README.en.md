# Alumi

[Simplified Chinese](README.md) · English

**Design an aluminum rack, send each shop its drawings and assemble the labeled parts at home.**

Can 18 boxes fit in a space 720 mm wide and 300 mm deep? This nine-tier rack uses 44 pieces of 20 × 20 mm extrusion. Fit the supports after assembling the frame, then rest the birch shelves on them. Neither face of the plywood needs drilling.

[Current T1 model and assembly notes](examples/furniture/storage_rack/README.md#nine-tier-storage-rack) · [Earlier F1 viewer](https://github.com/ooneko/Alumi/releases/download/v0.2.0/rack-en.html) · [39-second installation video](https://github.com/ooneko/Alumi/releases/download/v0.2.0/alumi-rack-en.mp4) · [STEP and Sculta models](https://github.com/ooneko/Alumi/releases/download/v0.2.0/rack-cad.zip) · [Quickstart](#quickstart)

## 1. Leave enough space to pull each box out

The rack measures 710 × 280 × 2400 mm including the 5 mm foot pads. Two 320 mm boxes fit in each 670 mm opening with a 10 mm gap between them and at each side. Each 200 mm box has 42 mm of headroom.

![See the loaded rack, take out a box, tilt a support into the slot and lower the shelf onto all six ledges.](docs/demo/rack-design-en.gif)

Open the fifth tier in the 3D viewer. Scrub the installation slider to see the hook enter the slot. Switch to the view from below to inspect all six supports.

Check the side clearance before adding hooks. They bring the width to **734.5 mm**, too wide for the original 720 mm opening. The optional rear X braces bring the depth to 292 mm.

## 2. Same 2020 extrusion. What changes with rear X braces?

Both racks use 20 × 20 mm extrusions, the same frame dimensions and the same payload. The rack on the right adds two pairs of diagonal straps on the back. Under a 20 N push, the top of the front left post moves **1.84 mm with braces versus 4.48 mm without them**. That is about 59% less movement.

[![The right-hand rack adds two X braces to the same 2020 frame. The illustration magnifies lateral movement 100 times.](docs/demo/rack-support-en.gif)](https://github.com/ooneko/Alumi/releases/download/v0.2.0/alumi-2020-vs-x-en.mp4)

[Watch the 21-second comparison](https://github.com/ooneko/Alumi/releases/download/v0.2.0/alumi-2020-vs-x-en.mp4) · [View at true scale](https://github.com/ooneko/Alumi/releases/download/v0.2.0/rack-support-en.html) · [See the calculation data](examples/furniture/storage_rack/comparison.json)

This static model uses the original overlapping shelves, 18 boxes at 8 kg each and a push 2390 mm above the floor. The video interpolates 41 load steps. Less motion does not establish a higher load rating. The new flush shelves and supports need a separate check.

**The actual rack requires four wall attachments.** Both calculations omit wall anchors to isolate the effect of bracing. Never load or push an unanchored rack. Rear X braces cannot replace the anchors.

Alumi asks for supplier data only when you request analysis. A photo of the specification table for your exact section is a useful starting point.

## 3. Send each shop its own order

The current [rack example](examples/furniture/storage_rack/README.md#nine-tier-storage-rack) is **AR-710-T1**. All 40 corners use a spring clip and button head on the side rail and a counterbored cap screw on the front or rear rail. Build the T1 packages locally and open **Corners** to inspect assembly order.

The screenshots and release downloads below cover the earlier F1 section and joint design. The extrusion shop cuts four posts, 20 front and rear beams and 20 side rails. Their combined finished length is 27.78 m. The panel shop works to the dimensions after edge banding. Check that both drawings and spreadsheets carry the same revision, **AR-710-F1**.

![Separate orders for the extrusion shop and panel shop, including 54 shelf supports and nine boards without holes.](docs/demo/rack-shops-en.png)

| Recipient | What the shop receives | Download |
|---|---|---|
| Extrusion shop | Cut lengths, support detail and hardware list. Confirm the concealed connectors before machining the 80 beam ends. | [Extrusion ZIP](https://github.com/ooneko/Alumi/releases/download/v0.2.0/extrusions.zip) |
| Panel shop | Nine 668 × 236 × 12 mm birch plywood shelves, edge banding instructions and the outline DXF without holes. | [Panel ZIP](https://github.com/ooneko/Alumi/releases/download/v0.2.0/panels.zip) |

Use matching revisions for quotes. Fit one tier first to check the slots, connectors, supports and finished board thickness.

## 4. Assemble the frame and rest the shelves on the supports

Brace the frame, tighten its joints and verify all four wall attachments. Tilt each support up from inside the rack, insert its hook through the slot and rotate the ledge down until the heel meets the rail. **The rails stay in place. The boards need no screws.**

[![Installation clip showing the tilted hook, seated support and flush shelf in cross section.](docs/demo/rack-install-en.gif)](https://github.com/ooneko/Alumi/releases/download/v0.2.0/alumi-rack-en.mp4)

[Full video · 39 seconds, 1080p](https://github.com/ooneko/Alumi/releases/download/v0.2.0/alumi-rack-en.mp4) · [Assembly package](https://github.com/ooneko/Alumi/releases/download/v0.2.0/assembly.zip) · [Animation source](tools/assembly-video/README.md#render-the-storage-rack)

Each front and rear beam carries three supports centered 80, 335 and 590 mm from its left end. [TUP's example](https://makerworld.com.cn/zh/models/602081-lu-xing-cai-ceng-ban-tuo-2020#profileId-535614) seats an 8 mm shelf flush with the rail. Our independently drawn concept lowers the ledge another 4 mm for a 12 mm board. The illustrated entry angle is about 40 degrees. Check fit, slip, lift and load capacity on actual parts.

---

## 5. One 3030 desk, two ways to join the corners

Both desks measure **1200 × 600 × 750 mm**. Each uses eight pieces of European 30 × 30 mm extrusion with 8 mm slots, totaling 6.104 m. Both versions fasten the 24 mm plywood top from below.

![Two 3030 joints compared. The left uses brackets. The right uses a spring clip and two screws on adjacent post faces.](docs/demo/desk-en.gif)

| Version | Three-way corner | Desktop |
|---|---|---|
| [All brackets](https://github.com/ooneko/Alumi/releases/download/v0.2.1/desk-angle.zip) | Two angles under the rails meet adjacent post faces. The extrusions need only square cuts. | Eight L brackets attach the top. |
| [Drilled and tapped](https://github.com/ooneko/Alumi/releases/download/v0.2.1/desk-tap.zip) | An M6 × 10 button head screw holds a spring clip on the side rail end. A perpendicular M6 × 30 socket head screw passes through the post into the cross rail. | Screws pass up through the rails. No brackets. |

[Open the desk comparison](https://github.com/ooneko/Alumi/releases/download/v0.2.1/desk-en.html) · [Check the assembly sequence](examples/furniture/desk/README.md#two-ways-to-build-the-same-desk)

Use a 4 mm hex key through the post to tighten the button head screw inside the slot. Withdraw the key before installing the perpendicular screw. Reversing the order blocks the tool path.

Specify stock that accepts an M6 thread. The 10 mm screw head overlaps the 8.2 mm clip hole by only 0.9 mm per side when centered. Check the actual fit and bearing area before ordering.

---

## Quickstart

The [Sculta profile library](assets/profiles/README.md) includes seven standalone profiles with adjustable lengths (2020, 2040, 3030, 3060, 3090, 4040 and 4080).

The [Sculta hardware library](assets/hardware/README.md) includes 49 brackets and connectors, 26 T-slot nuts, 4 screws and bolts, 7 leveling casters and feet, 8 hinges and a boring jig kit. Use the [parametric families](assets/hardware/families.sculta) to change sizes or explore [full-overlay, half-overlay and inset doors](examples/furniture/hinges/README.md).

Each [Sculta example](examples/) runs independently. Use the [Sculta CLI](https://github.com/wrong-nebula/sculta) or Node.js 18+ with npx. Keep `--scene` to include every named part.

```sh
git clone https://github.com/ooneko/Alumi.git
cd Alumi
npx --yes sculta-3d@0.4.7 eval --strict --scene --out model.step --out model.glb examples/furniture/storage_rack/rack.sculta
```

Replace the last path with [the bracket desk](examples/furniture/desk/angle.sculta), [the tapped desk](examples/furniture/desk/tap.sculta) or [the workbench](examples/basics/bench/model.sculta). With a local CLI, replace `npx --yes sculta-3d@0.4.7` with `sculta`.

### Inspect a three-way joint

The [2020 three-way joint example](examples/basics/three-way-joint/README.md#three-way-joint) uses a spring clip and button head on one rail and a counterbored socket cap screw on the other. Run `python3 scripts/build_example.py three-way-joint` and open `build/three-way-joint/three-way-joint-en.html` to inspect the tool path and assembly order.

### Build the rack viewer and shop packages

The optional packaging scripts require Python 3.10+. Install Chrome for automatic PDF export. The shop drawings use the published dimensions. Check them separately after changing geometry.

```sh
python3 scripts/build_example.py storage-rack
```

Open `build/storage-rack/rack-en.html` to inspect the rack, all 40 corners and the shelf supports. The same directory holds the three ZIP packages, STEP, GLB and Sculta files. See the [rack example](examples/furniture/storage_rack/README.md#nine-tier-storage-rack).

### Build both desk versions

```sh
python3 scripts/build_example.py desk
```

Open `build/desk/desk-en.html` to compare both joints. Order only the files for the selected version.

### Design a different bench or frame

The nine-tier rack is a fixed-size example. The general editor below handles four-post frames with two to six levels and a different panel mounting system. Use it to adjust dimensions, sections, joints and panels.

### Option 1. Edit the workbench in a browser

```sh
python3 scripts/frame.py serve configs/bench.json -o build/bench --open
```

Change the width, then regenerate. Check the new beam length and panel hole positions before downloading the drawings. The server listens on the local machine. Press Ctrl+C to stop it. To resume, use `build/bench/design.json` as the input.

### Option 2. Generate the files without starting a server

```sh
python3 scripts/frame.py build configs/bench.json -o build/bench
```

Open `build/bench/index.html` to inspect the assembly offline. [Sculta](https://github.com/wrong-nebula/sculta) builds and checks the solids. The 3D model simplifies the threads. See the drawings for pitch and depth. The output folder contains `model.step`, `model.glb` and the editable `design.json`.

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

> Use $alumi to build the nine-tier rack example. Fit supports after assembling the frame. Rest 12 mm birch plywood flush with each rail. Give me separate shop and assembly packages.

The rack example writes three ZIP files to the output directory. For general frames, the generated `README.md` links to each package. The drawings and spreadsheets share a design ID. Keep the parent project folder for your own records.

## More designs

Choose a 20, 30 or 40 mm square section from [FreeCAD-library](https://github.com/FreeCAD/FreeCAD-library). Each design uses one section, four continuous posts and two to six evenly spaced rectangular frames. Use plain brackets, gusseted brackets or tapped ends. Mount plywood, MDF, acrylic, polycarbonate or aluminum panels on any of the six faces.

| Example | Section | Bare frame in mm | Finished assembly in mm | Pieces including hardware |
|---|---|---:|---:|---:|
| [Workbench](examples/basics/bench/model.sculta) · [JSON](configs/bench.json) | 30 × 30 | 900 × 520 × 720 | 920 × 531.5 × 745.5 | 134 |
| [Display shelf](examples/basics/shelf/model.sculta) · [JSON](configs/shelf.json) | 20 × 20 | 540 × 320 × 630 | 547 × 320 × 641 | 216 |
| [Equipment rack](examples/basics/rack/model.sculta) · [JSON](configs/rack.json) | 40 × 40 | 1100 × 660 × 800 | 1117.5 × 680 × 800 | 103 |
| [Instrument enclosure](examples/basics/enclosure/model.sculta) · [JSON](configs/enclosure.json) | 30 × 30 | 737 × 408.5 × 547.5 | 760 × 420 × 560 | 260 |

Use `.sculta` for standalone geometry. The editor and analysis tools read the separate JSON configuration. Editing one file does not update the other. The sway demo uses the workbench geometry.

Dimensions are width × depth × height. The enclosure example sets `frame.reference` to `overall` so the finished assembly fits the specified space.

## Where Alumi runs

| Task | Requirement |
|---|---|
| Compare sections or rerun the analysis scripts | Python 3.10 or later |
| Build geometry | Alumi checks `SCULTA_BIN`, then `sculta` on your path, then `npx --yes sculta-3d@0.4.7`. The first npx run can require internet access. |
| Print PDFs | Install Chrome or Chromium, or set `CHROME_BIN` to its executable. Without a browser, Alumi writes printable A3 HTML. |
| Open the [workbench demo](https://github.com/ooneko/Alumi/releases/download/v0.1.2/workbench.html) or [English sway replay](https://github.com/ooneko/Alumi/releases/download/v0.1.2/sway-en.html) | Download the HTML and open it locally. The 3D viewer requires WebGL 2. |

The rack viewer and installation video are available in English and Simplified Chinese. The general editor and the shop documents use Simplified Chinese.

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

## Workbench benchmarks and checks

### Which section meets the deflection target?

```sh
python3 scripts/frame.py compare configs/bench.json
```

The workbench carries a 40 kg distributed load. The two main beams share it equally. The comparison keeps the bare frame dimensions fixed, so a wider post shortens the clear span. The target is the span divided by 300.

| Section | Mass of extrusions | Main beam deflection | Target |
|---|---:|---:|---:|
| 20 × 20 | 3.82 kg | 4.71 mm | 2.87 mm |
| 30 × 30 | 7.33 kg | 1.07 mm | 2.80 mm |
| 40 × 40 | 14.06 kg | 0.32 mm | 2.73 mm |

The 30 mm section is the lightest of these three that meets the example's deflection target. Material strength and joint capacity still need supplier data.

### Reproduce the workbench sway comparison

```sh
python3 tools/compare-sway.py
python3 scripts/frame.py build configs/demo-sway.json -o build/sway
```

Both frames measure 900 × 520 × 720 mm. The model assumes a joint stiffness of 500 N·m/rad and a damping ratio of 3% for both. Changing the section changes the mass that moves with the frame. Alumi calculates lateral stiffness with a spatial frame model and uses a damped oscillator for each axis. The orange line in the replay is a preference, never a safety limit.

For your own analysis, set `simulation` to `true`. Check the supports, load placement, section properties, joint stiffness and damping. The demo sets `allow_estimates` to `true` to fill gaps with illustrative values. Use that setting only if you accept those assumptions.

These calculations cannot establish a load rating. Sliding feet, casters and loose joints can change the response. Check panel bending, anchorage, tipping and joint strength before fabrication.

---

## Contributing

Run the tests from the repository root. Optional checks use a local `sculta` executable or `SCULTA_BIN` for solid comparisons and Shapely for clip insertion.

```sh
python3 -B -m unittest discover -s tests
```

When [reporting a problem](https://github.com/ooneko/Alumi/issues), include a minimal design JSON, the command you ran and the affected part ID. Remove private supplier details first.

## License

Alumi's original code uses the [MIT License](LICENSE). The section data and [hardware models](assets/hardware/README.md) derived from FreeCAD-library follow [CC BY 3.0](assets/LICENSE-Assets). See the [authors, sources and changes](references/profiles.md). The viewer bundles [Three.js under MIT](assets/viewer/LICENSE-three.txt). Alumi calls Sculta as a separate GPL-3.0-or-later program.
