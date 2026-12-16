# AR-710-T1 · 九层储物架

[English](#nine-tier-storage-rack)

这是一个用 Sculta 生成的固定尺寸案例。原架宽 710、深 280、高 2400 mm，含四个 5 mm 脚垫。四根立柱长 2395 mm，前后梁 670 mm 共 20 根，侧梁 240 mm 共 20 根。第 10 道框留空，下面九层各放两只 320 × 220 × 200 mm 的标称纸箱。

**先四点墙固并复核，再装箱。** 两根后柱各有两处墙固，1342 和 2390 mm 是参考高度。具体墙件、锚栓、基层和连接由安装方确定。图中已建梁端连接件，墙固件未建模。双 X 只能辅助控制侧移，不能替代防倾倒墙固。

## 梁柱怎么连

10 道框每框 4 角，共 **40 处[三向节点](../../basics/three-way-joint/README.md)**。两根梁同高，在柱内相交的是杯头螺杆和扳手通道。半圆头留在槽内，必须先锁侧梁。

| 零件 | 数量 | 位置与加工 |
|---|---:|---|
| 立柱 Post | 4 | 每柱 10 组交叉孔。面宽方向居中，第一组距成品柱底 27 mm，节距 262 mm，末组距柱顶 10 mm |
| 侧梁 Side | 20 | 两端芯孔攻 M5 × 0.8，每端 1 只双钩扣件和 1 颗半圆头 |
| 双钩弹性扣件 ClipY | 40 | 2020 规格，双钩朝向梁端，中心 Ø6.4 mm 光孔，板厚 1.2 mm |
| 半圆头 ButtonY | 40 | M5 × 10，名义入梁 7 mm。前后柱从前、后外侧开 Ø4.2 mm 扳手通孔 |
| 前后梁 Beam | 20 | 两端芯孔攻 M5 × 0.8，每端 1 颗穿柱杯头 |
| 杯头 CapX | 40 | M5 × 25，名义入梁 11.5 mm。柱上 Ø5.5 mm 通孔，左右外侧同轴 Ø10 mm 平底沉孔深 6.5 mm |

1. **先装左右两片侧框。** 在工作空间充足处试装。两端预拧半圆头，保持柱顶槽口敞开，侧梁两端扣件同时滑入前后柱，由第 01 框排至第 10 框。孔位从型材底端量，现场离地标高另加 5 mm 脚垫。
2. **先锁 Y，再锁 X。** 对边 3 mm 扳手穿过前后柱孔锁紧半圆头，退出扳手。临时支稳两片侧框，装入前后梁，用对边 4 mm 扳手从左右外侧锁杯头。校方并复核紧固。杯头低于柱面 1.5 mm，返拆时先退出杯头。
3. **最后布置附件。** 背撑、墙固和挂件须避开柱孔、紧固件及工具路径。后柱外侧的背撑端件会遮挡部分扳手孔，返修前须先支稳并安排避让。墙固参考高度仅标示区域。先核对现场空间和安装顺序，勿在狭窄安装位内强行穿入螺丝或扳手。

本版使用与三向节点一致的 [2020 V 槽截面](../../../assets/profiles/2020.sculta)，芯孔 Ø4.2 mm。原 F1 的 Ø4.9 mm 芯孔不能直接套用。整架以包络简化螺纹，梁端模型的 Ø5.16 mm 仅示意内螺纹大径，切勿当成底孔。详细牙形见[三向直角节点模型](../../basics/three-way-joint/model.sculta)。复核槽内空间、沉孔承压面、交叉孔剩余截面、有效牙深和接头强度后再决定加工。

## 层板怎么放

1. 先试装一层，核对 2020 型材实际槽形。示例的 V 槽喉宽 6.25 mm、唇厚 1.8 mm、槽底深 6.1 mm。
2. 前后梁内侧各装 3 只后装式层板托，托件中心距横梁左端 80、335、590 mm。安装时先合框。托面向上倾约 40°，从内侧将卡头插进槽口，再绕横梁长轴向下转至水平，确认靠脚贴梁。后梁镜像安装。演示中的 12 mm 平移为动画起始间隙。
3. 确认六个托面共面，距梁顶 12 mm。把 668 × 236 × 12 mm 的桦木多层板水平送入，直接搁在六个托面上。四边封边后左右各留 1 mm，前后各留 2 mm。板面与梁顶齐平。层板和层板托均不开孔，板底不用螺钉。
4. 首件应核实槽唇、卡合、防滑移、抗抬升、塑料蠕变、层板变形及实际承载。未通过复核前不得批量加工或加载。单件几何仅供配合讨论，不能直接作为打印承重件的依据。

[TUP 的 2020 层板托](https://makerworld.com.cn/zh/models/602081-lu-xing-cai-ceng-ban-tuo-2020#profileId-535614)展示了 8 mm 板齐平、直接搁放的做法。此处按 12 mm 板另画卡头，托面比 8 mm 方案低 4 mm。安装角度与尺寸只适用于本案例示意。未分发参考款的模型文件或图片。

## 直接运行 Sculta

[基础架](rack.sculta)、[带箱和选装件的展示版](show.sculta)、[节点](joint.sculta)和[层板托](seat.sculta)均可独立运行。展示版包含完整基础架，修改共用结构时需同步更新两份文件。

```sh
sculta eval --strict --scene --out rack.step examples/furniture/storage_rack/rack.sculta
sculta eval --strict --scene --out show.glb examples/furniture/storage_rack/show.sculta
```

## 生成预览和加工包

在仓库根目录运行。需要 Python 3.10+ 和 Sculta 命令行工具或 npx。PDF 使用 Chrome，缺少时可打印 HTML。可选的运动路径检查使用 Shapely。

```sh
python3 scripts/build_example.py storage-rack
uv run --with shapely python -m unittest discover -s tests -p test_examples.py -k test_clip_fit
```

- 打开 `rack-zh.html`，在「梁柱连接」中选择任意框号和立柱，切换锁侧梁、装杯头和装好状态。「第五层详图」演示层板托。抬板后可转动托件，切换到底部检查支承。选装双 X 使总深达到 292 mm，侧挂钩使总宽达到 734.5 mm。720 mm 净宽内不能安装外伸挂钩。
- `rack.step` 是无箱基础版，共 231 个实体，含 120 件梁柱五金。`joint.step` 是切到托件侧面的梁、托件和层板局部。沿梁长度对齐剖面以显示卡合。`seat.step` 是无孔托件。`show.glb` 含 18 箱和全部选装件。
- `extrusions.zip`、`panels.zip`、`assembly.zip` 分别为型材、板材和组装交付包。图 E03 和 A05 标出柱孔位置与安装方向。按 AR-710-T1 版号核对，勿与 F1 旧包混用。
- 本案例独立于通用四柱生成器。静力对比引用旧版 668 × 278 mm 搭接层板的计算结果，不能当作本版验证。可选侧板仅作布置示意，原设计的洞洞板样式参考 [Combo](https://makerworld.com.cn/zh/models/779797-wu-xian-pin-zhuang-dong-dong-ban-gua-pei-yi-jia)。

## Nine-tier storage rack

Run the two commands above at the repository root to build the fixed-size example and check 141 sampled insertion poses. Open `rack-en.html` to inspect the fifth shelf or the full rack. The rack measures 710 × 280 × 2400 mm with the pads. Its ten frames carry nine shelves. The top frame stays open.

The **Corners** tab shows all 40 connections. Use 2020 V-slot stock with a 4.2 mm core. Tap the 80 rail ends M5 × 0.8. Slide the side rails down from the post tops, lowest first. Tighten each M5 × 10 button head through its spring clip with a 3 mm key via the Ø4.2 access hole. Remove the key before fitting the M5 × 25 cap screws through the Ø5.5 post holes into the front and rear rails. Counterbore only the outer left and right faces to Ø10 × 6.5 mm. The first hole center is 27 mm above the post end, excluding the pad. The pitch is 262 mm.

The full rack uses simplified thread envelopes. See the [three-way joint model](../../basics/three-way-joint/model.sculta) for threaded parts. Verify stock, bearing area and remaining section on samples. Use AR-710-T1 documents together.

Fit three supports to the inside of each front and rear beam after assembly. Tilt the ledge up about 40 degrees, insert the hook and rotate it down about the beam axis. Each 668 × 236 × 12 mm birch shelf rests on six supports. Both faces stay flush with the intended bearing surfaces. There are no shelf holes or screws. Verify the fit and resistance to sliding and lifting on physical samples.

The 8 mm support linked above inspired the resting arrangement. This independently drawn concept lowers the ledge by 4 mm. The files illustrate nominal geometry only. Confirm the actual slot, material and load capacity before use.

Keep the rack temporarily braced until the four rear wall attachments have been verified. Do not load or push an unanchored rack. Rear X braces cannot replace wall attachments. The previous static comparison describes the earlier overlapping shelves. It does not rate these supports or the updated rack.

## 原搭接版左右侧移对比

在 `comparison.json` 中，`plain` 为无撑，`back` 为背部双 X，均未设置墙固，仅供比较加撑的作用。每个力值对应相对重力平衡状态的 11 层节点水平位移，单位 mm，含脚底节点。由原搭接架的 PyNiteFEA 3.2.2 工况复算。18 箱各 8 kg，前左柱 2390 mm 高处水平向右。20 N 时前左顶点侧移分别为 4.482826 和 1.839967 mm。

模型采用 2020 截面 A = 159.1 mm²，I = 6826 mm⁴，J 试取 2200 mm⁴，铝材 E = 69000 MPa，米重约 0.4411 kg/m。梁端转动刚度取 1000 N·m/rad。脚垫竖向、水平刚度分别为 5000、1000 N/mm，静摩擦系数 0.30。钢拉带 20 × 1.5 mm，E = 210 GPa，仅受拉，端部刚度按 2000 N/mm，无初始松量。原层板按每层 250 N/mm 的面内剪切刚度估算。新版 236 mm 深无孔层板直接搁放，不能默认传递同样的剪力。这组对照不能用作新版承载或抗倾覆结论。
