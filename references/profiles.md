# 型材截面及开源署名

三款型材使用 [FreeCAD/FreeCAD-library](https://github.com/FreeCAD/FreeCAD-library/tree/abe9eaf5243196137c68b25dda740b30dae6a423/Mechanical%20Parts/Profiles%20EN) 提交 `abe9eaf5243196137c68b25dda740b30dae6a423` 的 STL。项目编号仅用于本地选择，采购时请用实物图纸核对截面、槽系、材质和适配件。相同外宽不保证螺母通用。

| 编号 | 原始模型 | 作者及提交记录 |
|---|---|---|
| E2020 | [OpenBuilds V-Slot 20×20](https://github.com/FreeCAD/FreeCAD-library/blob/abe9eaf5243196137c68b25dda740b30dae6a423/Mechanical%20Parts/Profiles%20EN/OpenBuilds/V-Slot-20x20-100mm.stl) | [Charles Fox · charles-fox](https://github.com/FreeCAD/FreeCAD-library/commit/a305030944e02017dbb9b5de495b49022d8eafd5) |
| E3030 | [Misumi HFS 系列 6，槽 8，30×30](https://github.com/FreeCAD/FreeCAD-library/blob/abe9eaf5243196137c68b25dda740b30dae6a423/Mechanical%20Parts/Profiles%20EN/Misumi_profiles/misumi_profile_hfs_serie6_w8_30x30.stl) | [Felipe Machado · felipe-m](https://github.com/FreeCAD/FreeCAD-library/commit/ac594a59378ca3b66a0656ce359f4ed32b84b570) |
| E4040 | [Generic 40×40L I-Type，槽 8](https://github.com/FreeCAD/FreeCAD-library/blob/abe9eaf5243196137c68b25dda740b30dae6a423/Mechanical%20Parts/Profiles%20EN/Generic/Profile-40x40L-I-Type_Slot8.stl) | [mathis · Int-Circuit](https://github.com/FreeCAD/FreeCAD-library/commit/7c6a5be7577714570c9ea0fc70a774fd59a492f8) |

原件著作权归各自作者。按该提交的 [LICENSE-Assets](https://github.com/FreeCAD/FreeCAD-library/blob/abe9eaf5243196137c68b25dda740b30dae6a423/LICENSE-Assets)，导出的 STL 等资产采用 [CC BY 3.0 Unported](https://creativecommons.org/licenses/by/3.0/deed.zh-hans)。三维装配使用这些截面的重建、拉伸、变长、定位及开孔版本。转载或交付相关几何时，请附上作者、出处、许可链接和修改说明。品牌仅用于识别原件。这里取材于上述 STL，关联原生 FCStd 的历史属性另有不同标记，E2020、E4040 写有 All rights reserved，E3030 写有 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)，另行分发原生文件时请核对。

## 截面数据

| 编号 | 中心孔 Ø | 槽喉净宽 | 唇厚 | 槽底深 | 面积 mm² | 最小主惯性矩 mm⁴ | 理论 kg/m |
|---|---:|---:|---:|---:|---:|---:|---:|
| E2020 | 4.2 | 6.25 | 1.8 | 6.10 | 171.800 | 7,010.642 | 0.464 |
| E3030 | 6.8 | 8 | 2 | 9 | 336.040 | 29,045.353 | 0.907 |
| E4040 | 6.8 | 8 | 4.5 | 12.25 | 657.288 | 92,579.773 | 1.775 |

长度单位为 mm。中心孔按圆周顶点拟合直径列出。槽喉为最窄入口，唇厚从外表面量至螺母承压平面，槽底深沿槽中线测量。E2020 的 V 形入口最外侧开口约 9.16 mm。采购时应同时比对滑块实际外形、装入方式、螺钉长度及承压面，先试装一角。

几何使用二进制 STL 侧壁在两端留下的闭合边。两端边集一致后，按中心原点和毫米单位整理，外环逆时针，中心孔及其他空腔顺时针。坐标保留 5 位小数，E4040 将外轮廓从 832 点降为 520 点。简化时锁定长直边两端，仅压缩圆角折线，最大弦偏差阈值 0.01 mm，全部内孔沿用原始顶点。简化前 E4040 的面积为 657.145 mm²，最小主惯性矩为 92,586.152 mm⁴。

程序用有向多边形求和扣除内孔，移至形心后求最小主惯性矩。力学模块读取的 `ix_mm4` 为该最小值，`centroid_ix_mm4`、`centroid_iy_mm4` 为两条形心轴各自对应的值。理论线密度按 2700 kg/m³ 估算，忽略表面处理及后续开孔。计算结果受源模型及其三角化精度影响，采购和承载复核请使用供货商实测或认证数据，单独复核开孔削弱和局部承压。

## 重建及校验

通用编辑器从 `assets/profiles/` 下的 `2020.sculta`、`3030.sculta`、`4040.sculta` 读取截面。各文件的 `outline型号` 和 `holes型号` 是装配、DXF 和力学计算共用的点列。编辑时保留多行常量格式，外层右方括号顶格书写。运行时从点列计算面积、惯性矩和理论米重，再应用用户提供的材料参数。

[方形型材元数据](../assets/profile_metadata.json) 按 E2020、E3030、E4040 保存尺寸、截面参考值和来源。各项的 `source` 字段记录原件链接、SHA-256、作者和简化方式。常规使用无需联网。以下命令从固定版本的 STL 重建并比对三款方形型材的轮廓与计算值，保留 Sculta 函数、材质和示例长度。

```sh
python3 scripts/import_profiles.py --check
```

本机已有该版本的仓库或三个原名 STL 时，可以使用本地源。省略 `--check` 会更新三款方形型材的点列和元数据，覆盖手工调整的轮廓。可用 `--out` 指定独立的资源目录，输出 `profiles/*.sculta` 和 `profile_metadata.json`。

```sh
python3 scripts/import_profiles.py --from-dir /path/to/FreeCAD-library --check
```

若新增系列，先核对许可和原件署名，为固定版本的 STL 补充摘要值与槽孔尺寸，再核对端面、截面特性、槽口配件、直角件及攻丝底孔。导入器只处理两端一致、沿坐标轴拉伸的二进制 STL。已加工的开孔件、扭转型材及通用网格需要单独处理。
