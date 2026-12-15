# 三层仪器罩 · 3030

[Sculta 模型](model.sculta) · [编辑器配置](../../../configs/enclosure.json)

这个案例演示如何从成品外廓反推骨架尺寸。成品宽 760、深 420、高 560 mm，包含外贴板和外露五金。扣除它们占用的空间后，骨架尺寸为 737 × 408.5 × 547.5 mm。

先看顶板 `B01`、两侧板 `B02` 和 `B03`、背板 `B04` 的厚度和位置。再对照 `_beamX` 和 `_beamY`。两端各扣除 30 mm 的立柱宽度，得到前后梁长 677 mm、侧梁长 348.5 mm。

在仓库根目录导出完整装配。

```sh
sculta eval --strict --scene --out enclosure.glb examples/basics/enclosure/model.sculta
```
