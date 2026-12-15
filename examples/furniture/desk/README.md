# 欧标 3030 书桌的两种连接方式

[English](#two-ways-to-build-the-same-desk)

成品 1200 × 600 × 750 mm。两版共用 24 mm 桦木多层板，桌面四周各伸出 20 mm。骨架 1160 × 560 × 726 mm。四根立柱占外角，两根梁分别顶住同一柱的相邻两面。

| 下料 | 长度 mm | 数量 | 合计 mm |
|---|---:|---:|---:|
| 立柱 P01 至 P04 | 726 | 4 | 2904 |
| 前后梁 X01、X02 | 1100 | 2 | 2200 |
| 侧梁 Y01、Y02 | 500 | 2 | 1000 |
| 净长合计 | | 8 | 6104 |

## 全角码版 AD-1200-A3

每个角用两只角码，分别固定横梁和侧梁的底槽与立柱的相邻两面。8 只梁柱角码和 8 只台面角码的孔位不同。型材只切长和去毛刺。桌面从下方用 4.5 × 20 木螺钉固定，穿过 3 mm 角码后入木 17 mm，名义余厚 7 mm。

## 攻丝打孔版 AD-1200-T3

左前角的两孔都在柱顶下 15 mm，孔轴互相垂直。柱前面的孔只供扳手穿入，螺钉头留在槽里。侧梁不开长窗。**先紧 Y 向圆头，再装 X 向杯头。**

1. **预装扣件。** 侧梁 Y01、Y02 两端的芯孔攻 M6 × 1。将 304 不锈钢 M6 × 10 圆头内六角螺钉穿过弹性扣件的 Ø8.2 光孔，预拧入侧梁。扣件的卷耳朝向梁端。扣件本身没有内螺纹。
2. **沿柱槽滑入。** 在桌板尚未安装、柱顶槽口敞开时，让两端扣件分别进入两根柱子的内槽。保持两柱平行，沿槽下移，梁顶与柱顶齐平后对孔。
3. **锁紧侧梁。** 对边 4 mm 的内六角扳手从立柱外侧经过 Y 向 Ø5.5 通孔，拧紧槽内的圆头螺钉。取出扳手。左右两片分框都按此顺序完成。
4. **连接前后梁。** 前后梁两端攻 M6 × 1。M6 × 30 杯头从柱外侧 X 向穿过 Ø6.6 通孔，头部落在 Ø12 深 12 mm 的平底沉孔内。柱内穿过 18 mm，名义入梁 12 mm。这一步会挡住 Y 向扳手通道。返修先退杯头，支稳各部件后再拆。
5. **从下方固定桌板。** 校方后，木螺钉从 X 梁底面穿入。Ø4.5 × 40 螺钉扣除梁内 20 mm 和平垫 1.5 mm，入木 18.5 mm，名义余厚 5.5 mm。两版都不穿透桌面。模型中的板底凹位表示螺钉所占空间，木工导孔按实物试配。

## 五金与试装边界

圆头螺钉的图示头径 10 mm，头厚 3 mm，牙距 1 mm，头下长度 10 mm。欧标 3030 镀镍碳钢弹性扣件的图示包络为 28.6 × 15.7 × 8.6 mm，料厚 1.5 mm，直板长 23.2 mm，耳宽 7.6 mm。单侧 9.6 mm 是自由状态参考值。CAD 示意卷耳安装后的避让形状，未求解受压变形或夹紧力。

**先确认实物配套。** Ø10 mm 头径与 Ø8.2 mm 孔同心时，单边名义搭边只有 0.9 mm。按 2 mm 槽唇、1.5 mm 扣件计算，M6 × 10 的名义入梁量为 6.5 mm。螺钉倒角、扣件偏心、槽形和攻丝引牙会影响实际承压和有效啮合。商品尺寸没有证明这两件可配套承载。

本例要求采购能攻 M6 的欧标 3030 槽 8 型材，芯孔示意值 Ø5.0 mm。借用 [FreeCAD-library 30 mm 参考截面](../../../references/profiles.md)的外轮廓及角孔，独立设置芯孔。原库 Ø6.8 mm 的芯孔不能直接攻 M6。采购前要核实槽腔、槽唇和芯孔。不得按图把大孔改小。立柱两向交叉孔会削弱局部截面，应先试切、试装并校核强度。两版均未核定承重。

## 直接运行 Sculta

[角码版](angle.sculta)和[攻丝版](tap.sculta)可独立编辑。文件开头定义桌面尺寸和梁高。以下命令在仓库根目录运行。

```sh
sculta eval --strict --scene --out angle.glb examples/furniture/desk/angle.sculta
sculta eval --strict --scene --out tap.step examples/furniture/desk/tap.sculta
```

## 生成预览和加工包

打包脚本直接读取这两份模型。加工图和五金清单对应原尺寸，改动模型后需单独复核。

```sh
python3 scripts/build_example.py desk
```

打开 `build/desk/desk-zh.html`，切换两版、左前角和桌底。在攻丝版选择半透明型材，查看扳手和扣件的相对位置。加工前请按同一版号选取型材、桌板和组装包，A3 和 T3 不混用。

## Two ways to build the same desk

Run the command above and open `build/desk/desk-en.html`. Both desks measure 1200 × 600 × 750 mm. Each uses eight lengths of 30 × 30 mm extrusion with 8 mm slots. Both tops fasten from underneath.

The bracket version uses two angles under each corner. On the machined version, prefit each spring clip with an M6 × 10 button head screw in the tapped side rail end. Slide both ends into the post slots. Tighten the screws through the post access holes with a 4 mm hex key. Then install the perpendicular M6 × 30 socket head screws through the post counterbores. Those screws block the hex key path, so remove them first during disassembly.

The model uses an illustrative 5 mm pilot bore instead of the 6.8 mm bore in the source library. Specify stock suitable for M6 tapping. The 10 mm head overlaps the 8.2 mm clip hole by only 0.9 mm per side when centered. Confirm clip fit, head seating, effective thread engagement, remaining section and load capacity on a physical sample.
