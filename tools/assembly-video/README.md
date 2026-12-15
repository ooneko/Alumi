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
