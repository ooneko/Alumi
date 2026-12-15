# 2020 与加双 X 撑的 2020

```sh
npm install --prefix tools/assembly-video --ignore-scripts --no-package-lock
node tools/assembly-video/rack-render.mjs --compare build/comparison
```

21 秒中英文视频比较原搭接层板架的两组 PyNite 静力结果。两侧均为 2020 型材，架体 710 × 280 × 2400 mm，原层板 668 × 278 × 12 mm。18 箱各 8 kg，在前左柱 2390 mm 处向右施力。只改变背撑，右侧在后柱标高 32、1342、2390 mm 之间加上下两组受拉钢带。两组均省略墙固，仅作计算对照，实架须完成四点墙固和承载复核后才可使用。

[comparison.json](../../examples/storage_rack/comparison.json) 按 0.5 N 间隔保存 0 到 20 N 的 41 组数据，每组含 11 个高度、每个高度 4 根柱的 X 向位移增量，单位 mm，顺序为前左、前右、后左、后右。[compare-scene.js](compare-scene.js) 在相邻计算点间插值，水平变形放大 100 倍。视频时间表示播放进度，不能用来读取振动频率、阻尼或回弹时间。

## Compare two 2020 racks

The commands above render the two 21-second videos. Both cases use the same original overlapping shelves, payload, supports and extrusion section. Four rear tension straps form two X braces on the right. Each video interpolates 41 static load steps. Horizontal displacements appear at 100× scale. These estimates do not establish a load rating or validate the new flush shelves.

# 九层储物架装配演示

从仓库根目录执行以下命令。渲染器读取 Sculta 生成的 `show.glb` 和同目录的 `joint.glb`。后者是横梁与层板托的剖面特写。所有部件按编号取自 AR-710-F1 的固定尺寸模型。

```sh
python3 examples/storage_rack/build.py -o build/storage-rack
npm install --prefix tools/assembly-video --ignore-scripts --no-package-lock
node tools/assembly-video/rack-render.mjs build/storage-rack/show.glb build/rack-video
```

需要 Node.js 18+、Chrome、FFmpeg 和中文字体。输出为 `alumi-rack-zh.mp4` 和 `alumi-rack-en.mp4`，时长 39 秒，1920 × 1080，24 帧/秒。第 11 秒展示倾斜插入和绕梁转平，第 16 秒展示前、后各三处支承，第 20 秒从正面送板，第 24 秒看齐平落座。靠脚贴梁，层板直接搁放。视频中的墙固标记是参考区域，实际锚固与承载须另行复核。

## Render the storage rack

Run the three commands above with Chrome, Node.js 18+, FFmpeg and a Chinese font installed. The renderer uses the full rack and a separate section model for the close-up. It produces two 39-second MP4 files, one per language. [rack.js](rack.js) rotates each support about its beam axis and lowers the board onto all six ledges. Wall attachment markers are schematic. Verify the anchors and load capacity before use.

---

# 工作台装配视频

[English](#render-the-workbench-video)

这个脚本把 [bench.json](../../examples/bench.json) 的 134 件装配做成 39 秒的中英文视频。每个镜头按示例的零件编号、孔位和轴向编排。换尺寸或换接头后需要重新编排镜头。

准备 Python 3.10 及以上版本、Node.js 18 及以上版本、Google Chrome 和带 libx264 编码器的 FFmpeg。从仓库根目录执行以下命令。

```sh
python3 scripts/frame.py build examples/bench.json -o build/bench
npm install --prefix tools/assembly-video --ignore-scripts --no-package-lock
node tools/assembly-video/render.mjs build/bench/model.glb build/movie
```

输出为 `alumi-assembly-zh.mp4` 和 `alumi-assembly-en.mp4`，分辨率 1920 × 1080，每秒 24 帧。中文标题需要系统有中文字体。脚本会覆盖目标目录中的同名视频。若只需检查几个时间点，追加秒数即可导出对应的静帧。

```sh
node tools/assembly-video/render.mjs build/bench/model.glb build/stills 5.5 13.25 22 26.5 33.5
```

| 时间 | 镜头 |
|---|---|
| 00:00 | 成品与件数 |
| 00:03 | 预装槽螺母 |
| 00:07 | 拼装前后框 |
| 00:11 | S022 穿过 P02，拧入 X03 的端面螺孔 |
| 00:16 | 四根侧梁合框 |
| 00:20 | J03 加强角件 |
| 00:24 | 检查对角线 |
| 00:27 | 背板与台面 |
| 00:31 | S001 穿板紧固 |
| 00:35 | 完工复核 |

视频用橙色标出正在装入的滑块。镜头省略了临时支撑和部分重复操作。动画转速不能用于设定工具转速或扭矩。请按实际供应商要求锁紧，使用前复核支承、锚固和承载。

## Render the workbench video

Run the three commands above at the repository root with Python 3.10+, Node.js 18+, Google Chrome and FFmpeg with libx264. Use a system with a Simplified Chinese font to render both caption tracks. The last command produces separate Chinese and English MP4 files in `build/movie`. It overwrites existing videos of the same names. To render stills, pass timestamps in seconds as shown above.

[scene.js](scene.js) loads the 134 named parts in the Sculta GLB. It positions each fastener on its axis and rotates the hex key with the screw. The sequence depends on this workbench's dimensions and part IDs. [sound.mjs](sound.mjs) synthesizes the tool sounds. [render.mjs](render.mjs) renders the shots with Three.js in Chrome and streams frames to FFmpeg.

The animation highlights sliding nuts in orange and omits temporary supports and repeated operations. Follow the actual hardware specifications for tightening and check anchorage and load capacity before use.

The section geometry comes from [FreeCAD-library under CC BY 3.0](../../references/profiles.md). These tools use the [project license](../../LICENSE).
