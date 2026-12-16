# 三根 2020 型材的直角连接

[Sculta 装配模型](model.sculta) · [扳手直杆](key.sculta) · [English](#three-way-joint)

一根立柱、两根同高的横梁，怎样让两颗螺丝在柱角错开？把 **Y 向半圆头留在柱槽里，X 向杯头穿过立柱**。两颗螺丝都拧入梁端。双钩弹性扣件的中心是光孔，扣件本身没有内螺纹。

## 看三维装配

在仓库根目录执行以下命令，需要 Python 3.10+ 和 Sculta 或 npx。

```sh
python3 scripts/build_example.py three-way-joint
```

打开 `build/three-way-joint/three-way-joint-zh.html`。从分解图开始，按 01 至 04 切换装配步骤。第 04 步点「俯视」查看两颗螺丝的相对位置，关闭「型材透明」可检查外表面。输出的 `model.step` 和 `model.glb` 都含六个零件。扳手直杆只用于第 02 步演示。

也可以直接导出节点。

```sh
sculta eval --strict --scene --out three-way-joint.step --out three-way-joint.glb examples/basics/three-way-joint/model.sculta
```

## 从同一高度定位两道孔

以立柱底面中心为原点，Z 向上。两根梁从立柱的 +X、+Y 面向外伸出。立柱长 90 mm，梁心均在 z = 80 mm，三根型材顶面齐平。两道柱孔均在各自面的中线上，距柱顶 10 mm。

| 方向 | 梁与梁端 | 立柱加工 | 紧固件 | 名义入梁长度 |
|---|---|---|---|---|
| Y | 侧梁 55 mm，端攻 M5 × 0.8 | 从 −Y 面开 Ø4.2 mm 扳手通孔 | 2020 双钩扣件、M5 × 10 半圆头内六角螺丝 | 10 − 1.8 − 1.2 = 7 mm |
| X | 横梁 65 mm，端攻 M5 × 0.8 | 从 −X 面开 Ø5.5 mm 通孔，同轴 Ø10 mm 平底沉孔深 6.5 mm | M5 × 25 杯头内六角螺丝 | 25 − (20 − 6.5) = 11.5 mm |

1. **预装侧梁。** 双钩朝向侧梁端面，沿 Z 方向分布。半圆头穿过扣件的 Ø6.4 mm 光孔，预拧入侧梁。预览中松开四分之一圈，按 0.8 mm 螺距留 0.2 mm 示意间隙。
2. **从柱顶滑入。** 保持立柱槽口敞开，将扣件与半圆头沿 +Y 面的槽一起下滑。对齐梁顶和柱顶，用对边 3 mm 的内六角扳手穿过柱孔锁紧半圆头，抽出扳手。
3. **穿柱锁横梁。** 横梁端面贴柱。杯头穿过立柱后拧入横梁，头下平面坐在沉孔底。按头高 5 mm 计算，头顶比柱面低 1.5 mm。杯头使用对边 4 mm 的内六角扳手。
4. **检查与拆卸。** 杯头螺杆横穿了 Y 向扳手通道。拆卸时先退杯头，再松半圆头，最后将侧梁连扣件向上滑出。

## 模型依据与限制

- 型材取自 [2020 V 槽截面](../../../assets/profiles/2020.sculta)，外轮廓来自 FreeCAD-library 的 Charles Fox，按 [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) 许可改编。芯孔 Ø4.2 mm 在模型中用 48 边形近似，梁端分别建内螺纹。[T1 储物架](../../furniture/storage_rack/README.md)沿用这个节点。旧版 F1 截面的芯孔和槽腔不同，不能直接套用此孔图。
- 扣件采用库中 [Clip2020](../../../assets/hardware/connectors/Clip2020.sculta) 的自由形状。半圆头尺寸参考 [ISO 7380-1 表](https://www.fasteners.eu/standards/iso/7380/)，杯头参考 [ISO 4762 表](https://www.fasteners.eu/standards/ISO/4762/)。头部曲线、牙形、螺纹间隙和收尾均作了简化。
- 这是教学样件。几何检查只覆盖名义尺寸，未模拟扣件变形、预紧力或承载。实物试装需复核槽唇、钩尖与芯部净空、沉孔底部承压面积、交叉孔剩余材料和有效啮合长度。

如需复查装配干涉，先让 `sculta` 在 PATH 中可用，或用 `SCULTA_BIN` 指向可执行文件，再运行以下命令。测试检查六个零件两两相交体积、扳手通道以及侧梁沿槽滑入的 27 个位置。

```sh
uv run --with trimesh --with manifold3d python -m unittest discover -s tests -p test_examples.py -k three_way_joint -v
```

## Three-way joint

Run the build command above and open `build/three-way-joint/three-way-joint-en.html`. Both rails meet the post 10 mm below its top. Start the M5 × 10 button head through the unthreaded spring clip into the Y rail. Slide the assembly down the post slot and tighten it through the Ø4.2 access hole. Withdraw the hex key before fitting the M5 × 25 socket cap screw through the post into the X rail. Its flat-bottom counterbore is Ø10 × 6.5 mm. The cap screw blocks the key path, so remove it first during disassembly.

This example uses the 20 mm V-slot profile with a 4.2 mm core. Verify actual clip fit, tapped engagement, remaining section and head seating on a sample. No load rating is implied.
