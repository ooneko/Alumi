# 同一张书桌，两种连接方式

[English](#two-ways-to-build-the-same-desk)

在项目根目录运行以下命令，然后打开 `build/desk/desk-zh.html`。两套模型可以切换视角，分别看桌面下方和三向节点。选定一版后只使用该版的清单和图纸。

```sh
python3 examples/desk/build.py -o build/desk
```

成品 1200 × 600 × 750 mm，桦木多层板厚 24 mm。骨架 1160 × 560 × 726 mm，台面四周各伸出 20 mm。两版都用 [FreeCAD-library 的轻型 I 槽 4040 截面](../../references/profiles.md)。立柱 726 mm × 4，前后梁 1080 mm × 2，侧梁 480 mm × 2，总长 6024 mm，不计锯缝。

| 部位 | 全角码 AD-1200-A2 | 全攻丝打孔 AD-1200-T2 |
|---|---|---|
| 梁柱连接 | 每个角两只角码，分别连接前后梁和侧梁到立柱 | 每个角两颗杯头螺钉，一颗进横梁端孔，另一颗进立柱槽内弹片螺母 |
| 型材加工 | 两端直切，不在杆件上钻孔或攻丝 | 立柱外侧加工沉孔和通孔，前后梁两端攻丝，侧梁两端开工具窗，前后梁底另开台面紧固孔 |
| 桌板固定 | 8 只 L 型角码配 4.5 × 20 木螺钉，自下向上，名义入木 16 mm | 8 颗 4.5 × 45 木螺钉配平垫从梁底向上拧入，名义入木 18.5 mm |
| 桌面上方 | 完整，最薄处名义余厚 8 mm | 完整，最薄处名义余厚 5.5 mm |

## 三根型材交汇的做法

以左前角为例。P01 立柱占住外角，X01 和 Y01 分别顶住柱子的右面和后面。两梁的端面都与柱面贴合，顶面与柱顶齐平。试装时先不要安装桌板。

1. **先装侧梁。** 在 P01 面向 Y01 的槽中放入 M6 弹片螺母。Y01 端面通过原芯孔 Ø6.8，利用梁端留出的 15 mm 厚度传力。将 M6 × 25 杯头螺钉横放进工具窗，沿梁轴朝柱推进 28 mm，再用短柄内六角旋紧。螺钉进入槽内约 10 mm。拆卸先旋松，完全退出端孔后再上提。
2. **再装前梁。** 在柱顶下 20 mm、柱面宽度中线上，从外侧钻 Ø9 通孔，并在入口加工 Ø15 深 15 mm 的平底圆柱沉孔。M8 × 40 杯头螺钉穿过 P01，旋入 X01 的 M8 × 1.25 端孔约 15 mm，每端有效牙深按 20 mm 设计。
3. **核对工具窗。** Y 梁两端的窗口都从距端 15 mm 至 51 mm，沿梁长 36 mm、宽 16 mm、圆角 R2，宽向居中、上下贯穿。这是为本例能装入 31 mm 长的带头螺钉预留的工艺方案。确认实际加工能力、工具空间和开窗削弱后再采用。其余三个角镜像。
4. 找正、夹紧桌板，自下向上定位固定。板材厂只开料和封边，整板不钻通孔。CAD 板底的圆柱凹位表示螺钉进入的空间，不能直接用作木工导孔尺寸。按实购木螺钉、尖端和板材试配，限深施工。

截面和孔系是本例的设计值。弹片只作定位示意，未模拟弹性变形。螺钉用简化杆径，杆端攻丝用图纸标注。内腔穿孔后可能削弱沉孔支承，量产前需由加工方复核首件。两版均未核定承重、侧向刚度及接头强度。请勿据此判定哪种更稳。

## Two ways to build the same desk

Run the command above and open `build/desk/desk-en.html`. Both desks measure 1200 × 600 × 750 mm and use the same eight extrusion lengths. The angle version uses eight brackets for the frame and eight under the plywood top. The machined version uses no brackets. A post occupies each corner. An M8 screw passes through the post into the tapped end of the cross rail. A perpendicular M6 screw passes through the end of the side rail into a spring nut in the post slot. This example uses a 16 × 36 mm access window for the M6 screw. Check the remaining section strength before fabrication.

Both tops fasten from below. The modeled recesses in the wood show screw clearance only. Confirm pilot holes, thread engagement, counterbore support and remaining material on a sample. The examples do not establish joint strength or a load rating. Use only the shop files matching your selected version.
