# 三层展示架 · 2020

[Sculta 模型](model.sculta) · [编辑器配置](../../../configs/shelf.json)

这个案例演示如何把三道水平框等距放在四根立柱之间。骨架宽 540、深 320、高 630 mm，型材截面为 20 × 20 mm。

先看前梁 `X01`、`X03`、`X05`。底梁和顶梁的中心各向内收半个型材高度，分别位于 10 和 620 mm。中梁居中，中心高度为 315 mm。再对照同层的侧梁，检查四根梁的中心高度是否一致。

在仓库根目录导出完整装配。

```sh
sculta eval --strict --scene --out shelf.glb examples/basics/shelf/model.sculta
```
