# 设备框架 · 4040

[Sculta 模型](model.sculta) · [编辑器配置](../../../configs/rack.json)

这个案例演示同一根立柱上两种连接方式的布置。骨架宽 1100、深 660、高 800 mm，型材截面为 40 × 40 mm。

从左前角的 `P01` 开始。沿 X 方向看前梁 `X01` 和加强角件 `J01`，再沿 Y 方向看侧梁 `Y01`。侧梁端面攻丝，螺钉穿过立柱。对照 `_post` 中的 `cut`，检查通孔轴向和上下两道梁的中心高度。

在仓库根目录导出完整装配。

```sh
sculta eval --strict --scene --out equipment-rack.glb examples/basics/rack/model.sculta
```
