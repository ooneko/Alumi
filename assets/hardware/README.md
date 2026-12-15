# 铝型材配件 · Sculta

95 款配件，可独立运行。单位为 mm。按装配位置选件，再核对具体型材的槽宽、槽深、孔距与螺纹。相同外形尺寸的型材可能使用不同槽型。

| 用途 | 选型 | 定位 |
|---|---|---|
| 两根杆件直角相接 | [2020 角码](connectors/Angle2020.sculta)、[35 × 35 加强角码](connectors/Gusset35.sculta) | 两安装面交线中点，双臂朝 +X、+Y，定位凸台在安装面外 |
| 共面拼接 | [一字四孔](connectors/Straight4.sculta)、[L 形五孔](connectors/PlateL5.sculta)、[T 形五孔](connectors/PlateT5.sculta)、[十字板](connectors/PlateXUniform2.sculta) | 底面包围框中心，孔轴沿 Z。表格展开的板件按 20 孔距建模 |
| 小型框架 | [MakerBeam 折弯角码](connectors/BeamBend.sculta)、[三向连接块](connectors/BeamCube.sculta) | 连接块原点在中心，沉孔从 +X、−Y、+Z 进入 |
| 从端部滑入 | [槽 6 M5](nuts/Slide6M5.sculta)、[30S M6](nuts/Square30M6.sculta) | 沿 Y 入槽，槽颈朝 +Z |
| 后装弹珠螺母 | [2020 M5](nuts/Roll20M5.sculta) | 沿 X 入槽，平底侧孔心为原点，珠座朝 +Z。移动时同步放置钢珠 |

[查看按商品图建模的螺钉、弹片螺母和弹性扣件](#按商品图建模)

[查看 T 型紧固件、角槽连接件、方形三通、调平脚轮和地脚](#连接件紧固件和调平支撑)

## 参数化配件

[共用函数库](families.sculta) 可独立运行。保留文件开头到 `# 放置示例` 前的定义，替换末尾示例即可组合不同规格。用 `python3 scripts/build_hardware.py --step` 生成全部独立配件的 STEP、GLB 和可搜索的离线目录 `build/hardware/index.html`。省略 `--step` 可只生成预览和 GLB。

| 类别 | 调用示例 | 选型与参数 |
|---|---|---|
| 杯头、圆头 | `capM8(40,28)`、`capM6Knurled(30)`、`button(5,20)` | 杯头可指定螺纹长，圆头按公称直径与杆长选取，支持 M3、4、5、6、8 |
| T 型螺栓与法兰螺母 | `tBolt(40,8,16)`、`flangeNut(8)` | 20、30、40 系列，杆长含颈，螺母单独放置 |
| 旋入式、方形、弹片 | `tNut(30,6)`、`squareNut(20,4)`、`springNut(40,6)` | 系列与螺纹直径。弹片 M4 有 20、30、40 型，M6 为 30、40 通用 |
| 滑入式 | `slideNut(6,5,10)` | 槽宽、螺纹直径、长度。槽 6 的 M2 至 M5 取自原模型，槽 8 按估值 |
| 方形三通、加强角码 | `cube(30)`、`gusset(35)` | 三通边长 20、30、40，仅含本体。角码边长 20、28、35、40、58，可另传宽度与孔宽 |
| 一字板 | `straightPlate(6,30,5)` | 孔数、孔距、板厚。可追加孔径、板宽 |
| L、T 形板 | `lPlate(2,3,20,4)`、`tPlate(5,3,20,4,5.5,20,2)` | 两向孔数均含交点，T 横向孔数为奇数。后接孔距、厚度，可追加孔径、臂宽、补强档 1 至 3 |
| 十字板与五孔板 | `xPlate(1,3,2,4,30,5)`、`chamferL5(4,5.5)`、`chamferT5(4,5.5)` | 十字板左、右、上、下孔数不含交点，其余同 L 形板。倒角五孔板按厚度、孔径调用 |
| 地脚 | `foot(50,8,50)` | 底盘直径、螺纹直径、杆长。可追加底盘高度和锁母偏移 |
| 调平脚轮 | `casterF(60,5)`、`casterS(80,15)` | F 平板、S 丝杆。40、60、80 型的最大下伸量分别为 10、10、15 |

共用函数输出便于整体放置。要保留多色、单独移动轮子或螺母时使用各自的独立模型。非原图的尺寸组合为估值，换规格后应检查孔边、螺纹和槽口余量。

## 合页、带柄连接件和开孔器

[三种暗铰链的柜门装配及演示](../../examples/furniture/hinges/README.md) 包含门板、2040 立柱、转接板、槽内螺母和紧固件。单只铰链可选 [全盖直弯](hinges/ConcealedFull.sculta)、[半盖中弯](hinges/ConcealedHalf.sculta)、[无盖大弯](hinges/ConcealedInset.sculta)。图 9319 至 9322 未标注具体尺寸，铰点与弯臂均按示意设计。

明装合页以销轴中心为原点，轴向为 Y。修改末尾的角度变量（如 `angleHinge3040`）可旋转右叶。下表的厚度指叶片厚度。轴径、沉孔口和倒角按照片估算。

| 图片 | 型号 | 展开长 × 宽 × 厚 | 轴到左、右孔列 | 同列孔距 | 孔径 |
|---|---|---|---|---|---|
| 9310 | [2020](hinges/Hinge2020.sculta) | 38 × 30 × 4.5 | 10、10 | 14 | 5.4 |
| 9311 | [3030](hinges/Hinge3030.sculta) | 52.5 × 40 × 7 | 15.5、15.5 | 23 | 6.5 |
| 9312 | [3040 不等边](hinges/Hinge3040.sculta) | 60 × 45 × 7.2 | 15.1、20.1 | 25 | 6.5 |
| 9313 | [4040](hinges/Hinge4040.sculta) | 64 × 45 × 7.2 | 20.05、20.05 | 25 | 6.6 |
| 9314 | [4545 万能](hinges/Hinge4545.sculta) | 80 × 45 × 7.7 | 20、20 | 上下槽距估为 22 | 8.5，四处长圆孔长 23.2 |

带柄连接件以圆柱底面中心为原点，柄朝 −Y，横孔沿 Y。图 9317 的 M8 配合按图中 Ø8.5 通孔表达。柄厚和背面避空按照片估算。

| 图片 | 型号 | 柱径 × 柱高 | 含柄总长 | 柄宽 | 横孔 |
|---|---|---|---|---|---|
| 9315 | [2020](connectors/Barrel2020.sculta) | 10 × 8.5 | 18 | 5.8 | 4.8 |
| 9316 | [3030](connectors/Barrel3030.sculta) | 14 × 12 | 23 | 5.8 | 6.5 |
| 9317 | [4040](connectors/Barrel4040.sculta) | 18 × 15.5 | 28 | 7.8 | 8.5 |

图 9318 的 [Ø35 铰链开孔器套装](tools/CupJig35.sculta) 含翻夹、导向桥、双刃开孔钻、引孔钻、两枚限位环、批头和两把六角扳手。底板宽 60、厚 4.2，导向孔 Ø12。图示 48 按窗口直径、145 按夹具总长解释，夹紧机构和刀刃为简化外形。

## 调用方式

从项目根目录运行。保留 `--scene` 以导出所有实体，包括弹珠螺母的独立钢珠。

```sh
sculta eval --strict --scene --out angle.glb assets/hardware/connectors/Angle2020.sculta
sculta eval --strict --scene --out nut.step assets/hardware/nuts/Slide6M5.sculta
```

组合零件时，保留一行 `units("mm")`，复制各文件中单位声明之后、`# 放置示例` 之前的定义。用不同的变量名重复调用。下面的两颗螺母沿槽方向相距 20 mm。

```sculta
NutA = makeSlide6M5(10,4.13397,5,0.8)
NutB = makeSlide6M5(10,4.13397,5,0.8) | move(0,20,0)
```

## 来源与精度

其中 57 款配件基于 [FreeCAD-library 固定版本](https://github.com/FreeCAD/FreeCAD-library/tree/abe9eaf5243196137c68b25dda740b30dae6a423) 的 27 组源文件，按 [CC BY 3.0](../LICENSE-Assets) 分发。各文件头注明来源链接、署名和改动。

- **实体** 表示按源实体重建。30 款已逐一对照原件的三向外形尺寸和体积，比较时忽略坐标轴顺序。弹珠螺母的钢珠单独建模。外形尺寸包含凸台和外露钢珠。
- **规格表** 表示依据 FreeCAD 内嵌表格和对应实体的构造展开。共 27 款，含 17 款连接板和 10 款方螺母。20S M5 和 30S M6 已有独立 STEP，计入实体组。
- 圆弧采用离散近似。方螺母和滑入螺母的螺旋牙形按公称直径与螺距近似，弹珠螺母沿用原件的光孔。模型供装配参考，加工前请核对实物图纸及公差。

## 按商品图建模

本批 11 张尺寸图对应 10 款新配件和已有的 [OB-3090 型材](../profiles/3090.sculta)。下表尺寸取自图中标注，单位为 mm。图号对应 IMG 文件名，包装数量不影响模型数量。

### 参数化杯头螺钉

[SocketM6x20.sculta](screws/SocketM6x20.sculta) 是整组杯头螺钉的模板，文件名保留原图规格。将 `# 放置示例` 后的末行换成下列任意一行即可。头下承压面位于 Z = 0，杆沿 −Z，头沿 +Z。杆长不含头部。

```sculta
BoltA = capM6Knurled(30)
BoltB = capM5(16)
BoltC = capM8(40,28)
BoltD = socketCap(6,30,1,10.4,6.2,5,3)
```

- **滚花杯头** 取自图 9283，M6 头径 10.2，头高 6，对边 5。用 `capM6Knurled(杆长)` 改长度。旧调用 `makeSocketM6x20(20,1,5,3)` 仍可用。
- **光面杯头** 可选 `capM3`、`capM4`、`capM5`、`capM6`、`capM8`、`capM10`、`capM12`。各规格的粗牙螺距、头径、头高、内六角对边和深度参考 [ISO 4762 尺寸表](https://www.fasteners.eu/standards/ISO/4762/)。光面 M6 头径 10，和图示滚花头相差 0.2。
- **螺纹长度** 默认等于杆长。传入第二个参数可保留光杆段，例如 `capM8(40,28)` 从杆端起有 28 螺纹，头下有 12 光杆。按实物选取螺纹长度。
- **自定义光面杯头** 用 `socketCap(d,L,p,D,H,s,t,b)`。依次为公称直径、杆长、螺距、头径、头高、内六角对边、直壁深度、螺纹长度。可省略最后一项。各项须为正，螺纹长度不超过杆长，内六角及孔底钻尖须留在头部内。模型用于装配参考，牙形、倒角、滚花和孔底按近似几何处理。

### 304 不锈钢内六角螺钉

头下承压面中心为原点，螺杆沿 −Z。螺杆长度不含头部。圆头螺钉的参数依次为杆长、螺距、内六角对边和直壁深度。9283 的螺距按 1 估算，9285 标注为 1。孔深、钻尖、牙形、滚花和头部圆角为近似值。

| 图号 | 零件 | 头径 × 头高 | 六角对边 | 调用 |
|---|---|---|---:|---|
| 9283 | [圆柱头 M6×20](screws/SocketM6x20.sculta) | 10.2 × 6 | 5 | `capM6Knurled(20)` |
| 9285 | [圆头 M6×10](screws/ButtonM6x10.sculta) | 10 × 3 | 4 | `makeButtonM6x10(10,1,4,1.8)` |

### 欧标弹片螺母

平面孔心为原点，沿 Y 入槽，圆背和弹片朝 +Z。前四个参数为本体宽、长、高、台阶宽，后两个为估算的台阶高和弹片厚度。弹片按自由状态建模，伸出长度、斜度和避让缺口参考侧视图。模型未模拟受压变形。30 型 M4 与 30/40 型 M6 的台阶宽和本体高不同。

| 图号 | 零件 | 本体宽 × 长 × 高 | 台阶宽 | 含弹片总高约 | 调用 |
|---|---|---|---:|---:|---|
| 9284 | [30/40 型 M6](nuts/Leaf3040M6.sculta) | 12.5 × 20 × 6.8 | 8 | 11.48 | `makeLeaf3040M6(12.5,20,6.8,8,1.05,0.22)` |
| 9288 | [20 型 M4](nuts/Leaf20M4.sculta) | 8.5 × 14 × 4.3 | 5.6 | 7.49 | `makeLeaf20M4(8.5,14,4.3,5.6,0.55,0.16)` |
| 9289 | [30 型 M4](nuts/Leaf30M4.sculta) | 12.5 × 20 × 6.7 | 8.2 | 11.38 | `makeLeaf30M4(12.5,20,6.7,8.2,0.85,0.22)` |
| 9290 | [40 型 M4](nuts/Leaf40M4.sculta) | 13.9 × 20 × 7.8 | 7.8 | 13.00 | `makeLeaf40M4(13.9,20,7.8,7.8,1.0,0.24)` |

### 欧标弹性扣件

平板外侧孔心为原点，双钩沿 X 排列，朝 +Z 卷起。参数依次为平板长度、平板宽度、孔径、回钩水平尺寸。回钩尺寸从卷边最外侧量到钩尖最内侧。两张 3030 图的标注相差 0.3，分别保留为 A、B 两个版本。2020 的回钩水平尺寸按图估为 6.3。折弯半径、钩尖间隙和孔口倒角为估值。

| 图号 | 零件 | 总宽 × 板宽 × 总高 | 板厚 | 钩宽 | 调用 |
|---|---|---|---:|---:|---|
| 9291 | [2020](connectors/Clip2020.sculta) | 19 × 10.2 × 4.7 | 1.2 | 5 | `makeClip2020(16.7,10.2,6.4,6.3)` |
| 9286 | [3030 A](connectors/Clip3030A.sculta) | 28.6 × 15.7 × 8.6 | 1.5 | 7.6 | `makeClip3030A(23.2,15.7,8.2,9.6)` |
| 9292 | [3030 B](connectors/Clip3030B.sculta) | 28.6 × 15.7 × 8.6 | 1.5 | 7.6 | `makeClip3030B(23.2,15.7,8.2,9.3)` |
| 9293 | [4040](connectors/Clip4040.sculta) | 37.5 × 16.8 × 8.6 | 1.8 | 7.3 | `makeClip4040(32.1,16.8,8.1,14.1)` |

### OB-3090 型材

图 9287 沿用 [3090.sculta](../profiles/3090.sculta)，截面 90 × 30，芯孔 3 × Ø6.8，孔距 30，槽口 8.2。默认样件 `rail3090(100)` 沿 +Z 拉伸，长度可改。圆角和定位缺口按图近似。

## 角码和直角连接件（7 款）

| 零件 | X × Y × Z（mm） | 调用 | 依据 |
|---|---|---|---|
| [2020 角码](connectors/Angle2020.sculta) | 21 × 21 × 17 | `makeAngle2020(17,6)` | 实体 |
| [加强角码 · 20 × 20](connectors/Gusset20.sculta) | 21 × 21 × 17 | `makeGusset20(17,6)` | 实体 |
| [加强角码 · 28 × 28](connectors/Gusset28.sculta) | 29 × 29 × 20 | `makeGusset28(20,6.5)` | 实体 |
| [加强角码 · 35 × 35](connectors/Gusset35.sculta) | 36 × 36 × 28 | `makeGusset35(28,7.1)` | 实体 |
| [加强角码 · 40 × 40](connectors/Gusset40.sculta) | 41 × 41 × 35 | `makeGusset40(35,9)` | 实体 |
| [加强角码 · 58 × 58](connectors/Gusset58.sculta) | 59 × 59 × 28 | `makeGusset58(28,11)` | 实体 |
| [2020 直角连接件](connectors/Joint2020.sculta) | 20.75 × 20.75 × 17 | `makeJoint2020(17,6)` | 实体 |

## 连接板（23 款）

| 零件 | X × Y × Z（mm） | 调用 | 依据 |
|---|---|---|---|
| [一字连接板 · 3 孔](connectors/Straight3.sculta) | 60 × 20 × 4 | `makeStraight3(4,5.5)` | 规格表 |
| [一字连接板 · 4 孔](connectors/Straight4.sculta) | 80 × 20 × 4 | `makeStraight4(4,5.5)` | 实体 |
| [一字连接板 · 5 孔](connectors/Straight5.sculta) | 100 × 20 × 4 | `makeStraight5(4,5.5)` | 规格表 |
| [L 形连接板 · 短臂 1 · 4 孔](connectors/PlateLShort1.sculta) | 40 × 60 × 4 | `makePlateLShort1(4,5.5)` | 规格表 |
| [L 形连接板 · 短臂 2 · 4 孔](connectors/PlateLShort2.sculta) | 40 × 60 × 4 | `makePlateLShort2(4,5.5)` | 规格表 |
| [L 形连接板 · 短臂 3 · 4 孔](connectors/PlateLShort3.sculta) | 40 × 60 × 4 | `makePlateLShort3(4,5.5)` | 实体 |
| [L 形连接板 · 等臂 1 · 5 孔](connectors/PlateLUniform1.sculta) | 60 × 60 × 4 | `makePlateLUniform1(4,5.5)` | 规格表 |
| [L 形连接板 · 等臂 2 · 5 孔](connectors/PlateLUniform2.sculta) | 60 × 60 × 4 | `makePlateLUniform2(4,5.5)` | 规格表 |
| [L 形连接板 · 等臂 3 · 5 孔](connectors/PlateLUniform3.sculta) | 60 × 60 × 4 | `makePlateLUniform3(4,5.5)` | 规格表 |
| [T 形连接板 · 短臂 1 · 5 孔](connectors/PlateTShort1.sculta) | 60 × 60 × 4 | `makePlateTShort1(4,5.5)` | 规格表 |
| [T 形连接板 · 短臂 2 · 5 孔](connectors/PlateTShort2.sculta) | 60 × 60 × 4 | `makePlateTShort2(4,5.5)` | 实体 |
| [T 形连接板 · 短臂 3 · 5 孔](connectors/PlateTShort3.sculta) | 60 × 60 × 4 | `makePlateTShort3(4,5.5)` | 规格表 |
| [T 形连接板 · 等臂 1 · 7 孔](connectors/PlateTUniform1.sculta) | 100 × 60 × 4 | `makePlateTUniform1(4,5.5)` | 规格表 |
| [T 形连接板 · 等臂 2 · 7 孔](connectors/PlateTUniform2.sculta) | 100 × 60 × 4 | `makePlateTUniform2(4,5.5)` | 规格表 |
| [T 形连接板 · 等臂 3 · 7 孔](connectors/PlateTUniform3.sculta) | 100 × 60 × 4 | `makePlateTUniform3(4,5.5)` | 规格表 |
| [X 形连接板 · 短臂 1 · 7 孔](connectors/PlateXShort1.sculta) | 60 × 100 × 4 | `makePlateXShort1(4,5.5)` | 规格表 |
| [X 形连接板 · 短臂 2 · 7 孔](connectors/PlateXShort2.sculta) | 60 × 100 × 4 | `makePlateXShort2(4,5.5)` | 规格表 |
| [X 形连接板 · 短臂 3 · 7 孔](connectors/PlateXShort3.sculta) | 60 × 100 × 4 | `makePlateXShort3(4,5.5)` | 规格表 |
| [X 形连接板 · 等臂 1 · 9 孔](connectors/PlateXUniform1.sculta) | 100 × 100 × 4 | `makePlateXUniform1(4,5.5)` | 规格表 |
| [X 形连接板 · 等臂 2 · 9 孔](connectors/PlateXUniform2.sculta) | 100 × 100 × 4 | `makePlateXUniform2(4,5.5)` | 实体 |
| [X 形连接板 · 等臂 3 · 9 孔](connectors/PlateXUniform3.sculta) | 100 × 100 × 4 | `makePlateXUniform3(4,5.5)` | 规格表 |
| [L 形五孔板 · 孔口倒角](connectors/PlateL5.sculta) | 60 × 60 × 4 | `makePlateL5(4,5.5)` | 实体 |
| [T 形五孔板 · 孔口倒角](connectors/PlateT5.sculta) | 55 × 60 × 4 | `makePlateT5(4,5.5)` | 实体 |

## MakerBeam（8 款）

| 零件 | X × Y × Z（mm） | 调用 | 依据 |
|---|---|---|---|
| [MakerBeam · 45° 连接板](connectors/Beam45.sculta) | 20.025 × 28.856 × 1.5 | `makeBeam45(1.5,3)` | 实体 |
| [MakerBeam · 60° 连接板](connectors/Beam60.sculta) | 20.024 × 30.671 × 1.5 | `makeBeam60(1.5,3)` | 实体 |
| [MakerBeam · 90° 短角板](connectors/Beam90.sculta) | 30 × 20 × 1.5 | `makeBeam90(1.5,3)` | 实体 |
| [MakerBeam · T 形板](connectors/BeamT.sculta) | 50 × 40 × 1.5 | `makeBeamT(1.5,3)` | 实体 |
| [MakerBeam · 直角板](connectors/BeamRight.sculta) | 30 × 30 × 1.5 | `makeBeamRight(1.5,3)` | 实体 |
| [MakerBeam · 一字板](connectors/BeamStraight.sculta) | 50 × 10 × 1.5 | `makeBeamStraight(1.5,3)` | 实体 |
| [MakerBeam · 折弯角码](connectors/BeamBend.sculta) | 32.6 × 32.6 × 10 | `makeBeamBend(10,3)` | 实体 |
| [MakerBeam · 三向连接块](connectors/BeamCube.sculta) | 10 × 10 × 10 | `makeBeamCube(3,6)` | 实体 |

## FreeCAD 槽内螺母（19 款）

“滑入”描述安装方式，“T 型方螺母”描述外形。两种都可从型材端部滑入。以 M5 为例，下面两款的槽颈宽度都是 6 mm，底座宽度和高度不同。选型时要核对槽口、槽腔宽度和槽唇下方的可用深度。

| M5 型号 | 最大宽度 | 沿槽长度 | 总高 | 槽颈高度 | 槽颈下方厚度 |
|---|---:|---:|---:|---:|---:|
| [滑入螺母 2020 槽 6](nuts/Slide6M5.sculta) | 9 | 10 | 4.5 | 1.5 | 3 |
| [T 型方螺母 20S](nuts/Square20M5.sculta) | 10.5 | 10.5 | 5 | 1.25 | 3.75 |

| 零件 | X × Y × Z（mm） | 调用 | 依据 |
|---|---|---|---|
| [T 型方螺母 · 20S M3](nuts/Square20M3.sculta) | 10.5 × 10.5 × 5 | `makeSquare20M3(10.5,5,6,2.5,3,0.5)` | 规格表 |
| [T 型方螺母 · 20S M4](nuts/Square20M4.sculta) | 10.5 × 10.5 × 5 | `makeSquare20M4(10.5,5,6,3.3,4,0.7)` | 规格表 |
| [T 型方螺母 · 20S M5](nuts/Square20M5.sculta) | 10.5 × 10.5 × 5 | `makeSquare20M5(10.5,5,6,4.224,5,0.8)` | 实体 |
| [T 型方螺母 · 20S M6](nuts/Square20M6.sculta) | 10.5 × 10.5 × 5 | `makeSquare20M6(10.5,5,6,5.026,6,1)` | 规格表 |
| [T 型方螺母 · 30S M4](nuts/Square30M4.sculta) | 16 × 16 × 6 | `makeSquare30M4(16,6,8,3.3,4,0.7)` | 规格表 |
| [T 型方螺母 · 30S M5](nuts/Square30M5.sculta) | 16 × 16 × 6 | `makeSquare30M5(16,6,8,4.224,5,0.8)` | 规格表 |
| [T 型方螺母 · 30S M6](nuts/Square30M6.sculta) | 16 × 16 × 6 | `makeSquare30M6(16,6,8,5.026,6,1)` | 实体 |
| [T 型方螺母 · 30S M8](nuts/Square30M8.sculta) | 16 × 16 × 6 | `makeSquare30M8(16,6,8,6.8,8,1.25)` | 规格表 |
| [T 型方螺母 · 40S M4](nuts/Square40M4.sculta) | 20 × 20 × 10 | `makeSquare40M4(20,10,8,3.3,4,0.7)` | 规格表 |
| [T 型方螺母 · 40S M5](nuts/Square40M5.sculta) | 20 × 20 × 10 | `makeSquare40M5(20,10,8,4.224,5,0.8)` | 规格表 |
| [T 型方螺母 · 40S M6](nuts/Square40M6.sculta) | 20 × 20 × 10 | `makeSquare40M6(20,10,8,5.026,6,1)` | 规格表 |
| [T 型方螺母 · 40S M8](nuts/Square40M8.sculta) | 20 × 20 × 10 | `makeSquare40M8(20,10,8,6.8,8,1.25)` | 规格表 |
| [滑入螺母 · 2020 槽 6 M2](nuts/Slide6M2.sculta) | 9 × 10 × 4.5 | `makeSlide6M2(10,1.56699,2,0.4)` | 实体 |
| [滑入螺母 · 2020 槽 6 M3](nuts/Slide6M3.sculta) | 9 × 10 × 4.5 | `makeSlide6M3(10,2.45874,3,0.5)` | 实体 |
| [滑入螺母 · 2020 槽 6 M4](nuts/Slide6M4.sculta) | 9 × 10 × 4.5 | `makeSlide6M4(10,3.24223,4,0.7)` | 实体 |
| [滑入螺母 · 2020 槽 6 M5](nuts/Slide6M5.sculta) | 9 × 10 × 4.5 | `makeSlide6M5(10,4.13397,5,0.8)` | 实体 |
| [弹珠螺母 · 2020 M3](nuts/Roll20M3.sculta) | 13.5 × 8 × 5.62 | `makeRoll20M3(2.4)` | 实体 |
| [弹珠螺母 · 2020 M4](nuts/Roll20M4.sculta) | 13.5 × 8 × 5.62 | `makeRoll20M4(3.2)` | 实体 |
| [弹珠螺母 · 2020 M5](nuts/Roll20M5.sculta) | 13.5 × 8 × 5.62 | `makeRoll20M5(4)` | 实体 |

## 连接件、紧固件和调平支撑

图号对应 IMG_9294 至 IMG_9309，单位为 mm。每个文件可单独运行。修改 `# 放置示例` 下的参数，导出时使用 `--scene` 保留各独立实体。螺纹、倒角及未标尺寸按图近似，适合核对装配空间，生产前需核对实物。

```sh
sculta eval --strict --scene --out GD60F.step --out GD60F.glb assets/hardware/supports/GD60F.sculta
```

### T 型紧固件和圆头螺钉

| 图号 | 零件 | 图示尺寸 | 参数说明 |
|---|---|---|---|
| 9294 | [20 型 M4](nuts/Turn20M4.sculta) | 10 × 6 × 4.5，肩高 3.3 | 槽 6.2 |
| 9295 | [30 型 M4](nuts/Turn30M4.sculta) | 15.5 × 8 × 6.3，肩高 4.8 | 槽 8.2 |
| 9296 | [40 型 M4](nuts/Turn40M4.sculta) | 19.5 × 8 × 7.6，肩高 5.1 | 槽 8.2 |
| 9297 | [201 圆头内六角](screws/ButtonM4x8.sculta) | M4×8 | `makeButtonM4x8(12)` 改为杆长 12，头径、头高、内六角及螺距可改 |
| 9302 | [40 型 T 型螺栓和法兰螺母](screws/Hammer40M8.sculta) | M8×16，头 18 × 8 × 5，颈宽 8、高 3 | `makeHammer40M8(16)` 的杆长含颈部，法兰 Ø16.2，对边 13 |

三款旋入螺母以底面孔心为原点，长边沿 X，肩面与槽颈朝 +Z。构造参数依次为长、宽、总高、肩高、每侧齿槽数。螺钉和螺栓以头下承压面为基准，杆沿 −Z。圆头尺寸、法兰螺母厚度和防滑齿形为估值。

### 角槽连接件与方形三通

| 图号 | 零件 | 图示尺寸 | 螺纹或选配螺钉 |
|---|---|---|---|
| 9298 | [欧标 2020 角槽件](connectors/SlotAngle2020.sculta) | 双臂 25、26，宽 9.5，槽颈 6，厚 4.8 | 两处 M4，随附两颗紧定螺钉，长度估为 6 |
| 9299 | [国标 2020 三通](connectors/Cube2020.sculta) | 边长 20，通孔 Ø4.5，沉孔 Ø13 | M4×10 |
| 9300 | [欧标 3030 三通](connectors/Cube3030.sculta) | 边长 30，通孔 Ø9.5，沉孔 Ø17.5 | M8×20 |
| 9301 | [欧标 4040 三通](connectors/Cube4040.sculta) | 边长 40，通孔 Ø9.5，沉孔 Ø17.5 | M8×20 |

角槽件沿 +X、+Z 展开，孔心距自由端暂取 7.5，两颗紧定螺钉沿孔轴分开放置。三通仅含连接块本体，原点在方块中心。+X、−Y、+Z 为沉孔入口，反面有定位柱。公称边长不含定位柱。构造参数依次为边长、通孔直径、沉孔直径、安装面余壁。定位柱及余壁为估值。

### 调平脚轮和无孔地脚

| 图号 | 型号 | 轮径 × 轮宽 | 安装高与行程 | 安装方式 |
|---|---|---|---|---|
| 9303 | [GD-40F](supports/GD40F.sculta) | 40 × 20 | 71 + 10 | 方板 55，孔距 42 × 42 |
| 9304 | [GD-60F](supports/GD60F.sculta) | 50 × 25 | 82 + 10 | 方板 73，孔距 58 × 58 |
| 9305 | [GD-80F](supports/GD80F.sculta) | 63 × 30 | 102 + 15 | 方板 92，孔距 70 × 70 |
| 9306 | [GD-80S](supports/GD80S.sculta) | 63 × 30 | 102 + 15 | 外露 M12×15 |
| 9307 | [GD-60S](supports/GD60S.sculta) | 50 × 25 | 82 + 10 | 外露 M12×15 |
| 9308 | [GD-40S](supports/GD40S.sculta) | 40 × 20 | 71 + 10 | 外露 M8×10 |
| 9309 | [D50 无孔调节地脚](supports/FootD50M8.sculta) | 底盘 Ø50 | 底盘高 27 | M8 牙长 50 |

脚轮回转轴穿过原点，轮轴沿 Y。轮底在 Z = 0。以 GD-60F 为例，把 `liftGD60F = 0` 改为 `liftGD60F = 6`，支脚和丝杆同步下移 6，支脚底面到安装面为 88。若地面固定在 Z = 0，装配时整组上移 6。三种规格的上限分别为 10、10、15。

F 型安装高量至方板顶面。S 型量至回转座顶面，另加锁母厚度和外露丝杆才是总高。壳体、偏心距、内部机构、锁母厚度和安装孔径按照片估算。三种方板孔径分别暂取 6.5、8.5、10.5。地脚底盘下表面为 Z = 0，修改 `lengthFootD50M8` 可调整下六角座上方的螺纹长度，锁母随杆端移动。
