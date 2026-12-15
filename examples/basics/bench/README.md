# 装配工作台 · 3030

[Sculta 模型](model.sculta) · [编辑器配置](../../../configs/bench.json) · [摇晃演示配置](../../../configs/demo-sway.json)

这张工作台适合练习从骨架外尺寸推算梁长。骨架宽 900、深 520、高 720 mm，四角各放一根 30 × 30 mm 通高立柱。

1. 找到 `rail(length)`，看同一截面如何拉伸成立柱和横梁。
2. 前后梁夹在两根立柱之间，长度为 900 − 2 × 30 = 840 mm。侧梁同理，长 460 mm。
3. 对照 `X01` 和 `Y01` 的旋转与平移。前后梁用端面攻丝连接，侧梁用加强角件连接。

在仓库根目录导出完整装配。

```sh
sculta eval --strict --scene --out bench.glb examples/basics/bench/model.sculta
```
