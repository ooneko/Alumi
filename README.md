# Alumi

简体中文 · [English](README.en.md)

**自己画铝型材架子，商家按图加工，到家照着编号装。**

宽 720 mm、深 300 mm 的空位，能放下 18 个纸箱吗？这套九层储物架用 44 根 2020 铝型材，每层放两箱。架子装好以后再装层板托，9 块桦木层板直接搁上去，正反面都不用打孔。

[当前 T1 模型与加工说明](examples/furniture/storage_rack/README.md) · [旧版 F1 三维预览](https://github.com/ooneko/Alumi/releases/download/v0.2.0/rack-zh.html) · [39 秒安装视频](https://github.com/ooneko/Alumi/releases/download/v0.2.0/alumi-rack-zh.mp4) · [下载 STEP 和 Sculta 模型](https://github.com/ooneko/Alumi/releases/download/v0.2.0/rack-cad.zip) · [快速上手](#快速上手)

## 1. 像老手一样画，连取箱的空隙也留好

架子宽 710、深 280、高 2400 mm，含 5 mm 脚垫。每格净宽 670 mm，放两个宽 320 mm 的箱子，左右和中间各剩 10 mm。箱子高 200 mm，上方还留了 42 mm。

![九层储物架装箱、抬板、从横梁内侧安装层板托，再放下层板。右侧洞洞板与挂钩可选装](docs/demo/rack-design-zh.gif)

在三维预览中打开“第五层详图”，拖动滑条看卡头怎么进槽。切到仰视，可以看清每块板下方的六个支点。

如果右侧靠墙，别忘了挂钩。选装侧面挂钩后总宽达到 **734.5 mm**，放不进 720 mm 的空位。背面双 X 拉撑也会把总深增加到 292 mm。

## 2. 都用 2020，加两组 X 撑有多大区别？

左边是全 2020 铝型材架，右边只在背面增加上下两组 X 撑。两座架子同尺寸、同载荷、同位置施力。向右施加 20 N 水平力时，前左柱顶部的侧移从 **4.48 mm 降到 1.84 mm**，减少约 59%。

[![两座全 2020 储物架对比，右侧增加背部双 X 撑。侧移放大 100 倍](docs/demo/rack-support-zh.gif)](https://github.com/ooneko/Alumi/releases/download/v0.2.0/alumi-2020-vs-x-zh.mp4)

[看 21 秒对比视频](https://github.com/ooneko/Alumi/releases/download/v0.2.0/alumi-2020-vs-x-zh.mp4) · [切换到实际变形比例](https://github.com/ooneko/Alumi/releases/download/v0.2.0/rack-support-zh.html) · [查看计算条件](examples/furniture/storage_rack/README.md#原搭接版左右侧移对比)

原搭接层板架的静力算例按 18 箱、每箱 8 kg、施力高度 2390 mm 计算。视频用 41 个加载点展示静态变形。侧移减小不能推算出额定承重提高了多少。新版齐平层板与托件仍需另行核验。

**实架必须四点墙固，双 X 撑不能替代防倾倒固定。** 为单独比较加撑的作用，两组计算都省略了墙固。禁止在未固定的实架上装箱或推拉。

只有你要求力学分析时，Alumi 才会向你索取实际型材、连接和支承参数。可以先发淘宝商品页或所选规格的截图。

## 3. 画好就能分单，两家商家各拿一份

当前[储物架示例](examples/furniture/storage_rack/README.md)为 **AR-710-T1**。40 个柱角都采用[三向节点](examples/basics/three-way-joint/README.md)，侧梁用双钩扣件和半圆头，前后梁用穿柱杯头。请用下方构建命令生成 T1 的加工包，在「梁柱连接」中检查装配顺序。

以下截图和下载链接保留的是旧版 F1，型材截面与梁柱孔位不同。型材厂要切 4 根立柱、20 根前后梁和 20 根侧梁，成品净长共 27.78 m。板材厂只需按封边后尺寸开料。图纸和 Excel 都印有 **AR-710-F1**，方便对版。

![两张加工单分别列出 2020 型材下料、54 只后装层板托和 9 块无孔层板](docs/demo/rack-shops-zh.png)

| 发给谁 | 文件内容 | 下载 |
|---|---|---|
| 铝型材厂 | 逐根下料、层板托配合图和配件清单。80 处梁端按内置接头实物确认加工要求 | [铝型材包](https://github.com/ooneko/Alumi/releases/download/v0.2.0/extrusions.zip) |
| 板材厂 | 9 块 668 × 236 × 12 mm 桦木多层板、封边要求、无孔外轮廓 DXF | [板材包](https://github.com/ooneko/Alumi/releases/download/v0.2.0/panels.zip) |

询价时请按同一版号选择文件。批量开料前先试装一层，核实槽口、接头、托件卡合和封边后的板厚。

## 4. 到家装好框架，层板直接搁上去

先支稳框架，锁紧梁柱接头，完成四点墙固并验收。然后从架内侧把层板托向上倾，卡头插进槽口，向下转到水平。托件的靠脚应贴住横梁。**不必拆横梁，也不用给层板拧螺钉。**

[![安装节选。倾斜插入后装层板托，向下转平，从正面送入层板，再看齐平剖面](docs/demo/rack-install-zh.gif)](https://github.com/ooneko/Alumi/releases/download/v0.2.0/alumi-rack-zh.mp4)

[完整安装视频 · 39 秒，1080p](https://github.com/ooneko/Alumi/releases/download/v0.2.0/alumi-rack-zh.mp4) · [组装清单、图纸与三维预览](https://github.com/ooneko/Alumi/releases/download/v0.2.0/assembly.zip) · [视频源码](tools/assembly-video/README.md)

每层前后横梁各装 3 只托件，中心距梁左端分别为 80、335、590 mm。参照 [TUP 的 8 mm 齐平做法](https://makerworld.com.cn/zh/models/602081-lu-xing-cai-ceng-ban-tuo-2020#profileId-535614)，本例为 12 mm 板重新画了卡头，将托面再降低 4 mm。示意装入角度约 40°，实际配合、防滑移、抗抬升和承载均需试装复核。

---

## 5. 同一张书桌，角码和攻丝打孔怎么选？

两版都用欧标 3030 槽 8 型材，8 根净长 6.104 m。桌面用 24 mm 桦木多层板，成品 **1200 × 600 × 750 mm**。两版都从底下固定桌板，正面不露钉。

![两版 3030 书桌的相邻柱面连接。左侧是梁下角码，右侧是圆头螺钉、弹性扣件和穿柱杯头螺钉](docs/demo/desk-zh.gif)

| 方案 | 三向节点 | 桌面固定 |
|---|---|---|
| [全角码版](https://github.com/ooneko/Alumi/releases/download/v0.2.1/desk-angle.zip) | 每角两只角码，分别将前后梁和侧梁接到立柱相邻面。型材只直切 | 8 只 L 型角码从板底固定 |
| [全攻丝打孔版](https://github.com/ooneko/Alumi/releases/download/v0.2.1/desk-tap.zip) | 侧梁端装弹性扣件和 M6 × 10 圆头螺钉。另一向用 M6 × 30 杯头螺钉穿柱锁入前后梁 | 从前后梁底向上锁入桌板，不用角码 |

[打开两种接法的三维对比](https://github.com/ooneko/Alumi/releases/download/v0.2.1/desk-zh.html) · [查看尺寸与安装顺序](examples/furniture/desk/README.md)

注意立柱上两个孔的用途。先用 4 mm 内六角扳手穿过立柱的通孔，锁紧槽内圆头螺钉。抽出扳手后，再装垂直方向的杯头螺钉。先装杯头就会堵住扳手通道。

采购时要确认芯孔能攻 M6。图示 Ø10 圆头与 Ø8.2 扣件孔同心时，每边仅搭接 0.9 mm，须先试装并核查承压。

---

## 快速上手

[Sculta 型材零件库](assets/profiles/README.md) 提供 2020、2040、3030、3060、3090、4040、4080 七种截面。每种都有可改长度的独立模型。

[Sculta 配件库](assets/hardware/README.md) 收录 95 款配件，包括 49 款角码与连接件、26 款槽内螺母、4 款螺钉与螺栓、7 款脚轮与地脚、8 款合页和铰链、1 套开孔器。可使用[参数化函数](assets/hardware/families.sculta)调整规格，或查看[全盖、半盖、无盖柜门装配](examples/furniture/hinges/README.md)。

[示例目录](examples/) 中每个 `.sculta` 文件都能独立运行。安装 [Sculta](https://github.com/wrong-nebula/sculta) 或使用带 npx 的 Node.js 18+ 即可。保留 `--scene` 才能导出全部零件。

```sh
git clone https://github.com/ooneko/Alumi.git
cd Alumi
npx --yes sculta-3d@0.4.7 eval --strict --scene --out model.step --out model.glb examples/furniture/storage_rack/rack.sculta
```

最后一个路径可换成[角码书桌](examples/furniture/desk/angle.sculta)、[攻丝书桌](examples/furniture/desk/tap.sculta)或[工作台](examples/basics/bench/model.sculta)。已安装命令行工具时，直接把 `npx --yes sculta-3d@0.4.7` 换成 `sculta`。

### 先看三根型材怎样连接

[2020 三向直角节点](examples/basics/three-way-joint/README.md)用双钩弹性扣件和半圆头螺丝固定侧梁，再用杯头螺丝穿柱锁入横梁。运行 `python3 scripts/build_example.py three-way-joint`，打开 `build/three-way-joint/three-way-joint-zh.html`，可以分步查看扳手通道、平底沉孔和两颗螺丝的位置。

### 生成储物架交互预览和加工包

打包需要 Python 3.10+，安装 Chrome 后可自动导出 PDF。配套加工图按案例原尺寸编制，修改几何后需单独复核。

```sh
python3 scripts/build_example.py storage-rack
```

打开 `build/storage-rack/rack-zh.html` 看整架、40 个梁柱节点和托件装拆。两套厂商包、组装包、STEP、GLB 和 Sculta 脚本保存在同一目录。详见[九层储物架案例](examples/furniture/storage_rack/README.md)。

### 重建两版书桌

```sh
python3 scripts/build_example.py desk
```

打开 `build/desk/desk-zh.html` 比较两套节点。下单时只取选定版本的加工包。

### 设计其他尺寸的工作台和框架

九层储物架是固定尺寸案例。下面的通用编辑器适用于 2 至 6 层四柱框架，采用独立的板件连接方案。可在浏览器中调整型材、尺寸、接头和板材。

### 方式一，在浏览器里编辑工作台

```sh
python3 scripts/frame.py serve configs/bench.json -o build/bench --open
```

试着修改宽度，点击“重新生成”，再核对横梁长度和板件孔位。服务只监听本机地址。按 Ctrl+C 停止，下次将输入文件换成 `build/bench/design.json` 即可继续编辑。macOS 也可双击 `启动设计.command`。

### 方式二，直接生成文件

```sh
python3 scripts/frame.py build configs/bench.json -o build/bench
```

打开 `build/bench/index.html` 即可离线检查装配。同一目录还包含 `model.step`、`model.glb` 和可编辑的 `design.json`。[Sculta](https://github.com/wrong-nebula/sculta) 生成并检查实体，模型中的螺纹按加工图标注简化。

---

## 在 Codex 中使用

[Alumi 技能](SKILL.md)能让 Codex 修改设计并重新出图。在 macOS 或 Linux 上，从项目根目录执行一次以下命令。已有同名安装会保留。

```sh
skills="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills"
if [ ! -e "$skills/alumi" ] && [ ! -L "$skills/alumi" ]; then
  ln -s "$PWD" "$skills/alumi"
fi
```

在新的 Codex 对话里试试这句话。

> 用 $alumi 复建首页的九层储物架。层板用 12 mm 桦木多层板，合框后安装层板托，板面与梁顶齐平。请给我分厂清单和装配图。

九层案例在输出目录根部生成三份 ZIP。通用框架可从生成目录的 `README.md` 打开各包。每份清单和图纸都印有设计编号，整套项目文件留作内部存档。

## 还能画什么

内置 [FreeCAD-library](https://github.com/FreeCAD/FreeCAD-library) 的 2020、3030、4040 三款正方形截面。每套设计使用一种截面，四根通高立柱之间布置 2 至 6 层等距水平框。可用直角件、加强角件和端面攻丝连接。六面可外贴多层板、密度板、亚克力、聚碳酸酯或铝板。

| 示例 | 型材截面 | 骨架尺寸 mm | 含板材与五金的外廓 mm | 总件数，含五金 |
|---|---|---:|---:|---:|
| [装配工作台](examples/basics/bench/model.sculta) · [JSON](configs/bench.json) | 30 × 30 | 900 × 520 × 720 | 920 × 531.5 × 745.5 | 134 |
| [展示架](examples/basics/shelf/model.sculta) · [JSON](configs/shelf.json) | 20 × 20 | 540 × 320 × 630 | 547 × 320 × 641 | 216 |
| [设备框架](examples/basics/rack/model.sculta) · [JSON](configs/rack.json) | 40 × 40 | 1100 × 660 × 800 | 1117.5 × 680 × 800 | 103 |
| [仪器罩](examples/basics/enclosure/model.sculta) · [JSON](configs/enclosure.json) | 30 × 30 | 737 × 408.5 × 547.5 | 760 × 420 × 560 | 260 |

直接建模用 `.sculta`。参数编辑器、加工清单和力学分析读取独立的 JSON 配置，两份文件的修改不会自动同步。摇晃演示沿用工作台几何。

尺寸按宽、深、高排列。仪器罩示例把 `frame.reference` 设为 `overall`，程序会先扣除板厚和外露五金占用的空间。

## 运行环境

| 用途 | 要求 |
|---|---|
| 比较截面或独立复算 | Python 3.10 及以上版本 |
| 三维建模 | 依次检查 `SCULTA_BIN`、系统路径中的 `sculta` 和 `npx --yes sculta-3d@0.4.7`。首次调用 npx 可能需要联网 |
| 打印 PDF | 使用 Chrome 或 Chromium，可用 `CHROME_BIN` 指定程序路径。缺少浏览器时会生成可打印的 A3 HTML |
| 查看[工作台演示](https://github.com/ooneko/Alumi/releases/download/v0.1.2/workbench.html)或[晃动回放](https://github.com/ooneko/Alumi/releases/download/v0.1.2/sway.html) | 下载 HTML 后在本地打开。三维查看器需要 WebGL 2 |

九层储物架的预览和视频提供中英文两版。通用编辑器、技能说明与加工图纸使用简体中文。

## 技术文档

| 目的 | 说明 |
|---|---|
| 设置尺寸、接头、板件和锯缝 | [设计参数](references/config.md) |
| 核对槽口和原始模型 | [型材截面库](references/profiles.md) |
| 换算密度、米重和每公斤长度 | [材料参数](references/materials.md) |
| 复核梁挠度、柱压和梁端反力 | [手算方法](references/mechanics.md)与[竖向有限元](references/fem.md) |
| 设置柱脚、接头转动刚度与推力方向 | [侧推模型](references/lateral.md) |
| 选取推拉频率并估算衰减 | [摇晃模型](references/sway.md) |

---

## 工作台算例与验证

### 哪种截面满足挠度要求？

```sh
python3 scripts/frame.py compare configs/bench.json
```

工作台承受 40 kg 均布外载，两根主梁各分担一半。比较时固定骨架外廓，立柱越宽，主梁净跨越短。示例把挠度限值设为净跨的 1/300。

| 截面 | 型材总质量 | 主梁挠度 | 挠度限值 |
|---|---:|---:|---:|
| 20 × 20 | 3.82 kg | 4.71 mm | 2.87 mm |
| 30 × 30 | 7.33 kg | 1.07 mm | 2.80 mm |
| 40 × 40 | 14.06 kg | 0.32 mm | 2.73 mm |

在满足示例挠度要求的两种截面中，30 mm 型材更轻。材料强度与接头承载力仍需厂商数据复核。

### 复现工作台晃动对比

```sh
python3 tools/compare-sway.py
python3 scripts/frame.py build configs/demo-sway.json -o build/sway
```

对比采用同一个 900 × 520 × 720 mm 骨架。这是另一组工作台示例。两套模型都把梁端转动刚度设为 500 N·m/rad，阻尼比设为 3%。换型后，程序按型材自重重新估算参与摇晃的质量。侧推用空间框架计算，两个方向的往复运动各用一个阻尼振动模型。回放里的橙线代表个人使用偏好，不能当作安全限值。

实际分析时，将 `simulation` 设为 `true`，核实支承、载荷位置、截面参数、接头刚度和阻尼。演示开启了 `allow_estimates`，缺少的参数会用假设值补齐。只有接受这些假设时才启用该选项。

计算结果不能用来认定额定承重。脚底滑动、脚轮和接头松动都可能改变实物表现。加工前还需复核板件挠曲、锚固、抗倾覆和接头强度。

---

## 参与项目

在仓库根目录运行测试。安装本地 `sculta` 或设置 `SCULTA_BIN` 后会额外对比实体，安装 Shapely 后会检查托件插入路径。

```sh
python3 -B -m unittest discover -s tests
```

[反馈问题](https://github.com/ooneko/Alumi/issues)时，请附上能复现问题的最小设计 JSON、运行命令和相关件号，先移除私有厂商信息。

## 许可

Alumi 原创代码采用 [MIT 许可](LICENSE)。FreeCAD-library 衍生的截面数据与[配件模型](assets/hardware/README.md) 按 [CC BY 3.0](assets/LICENSE-Assets) 分发，详见[作者、来源与改动](references/profiles.md)。查看器内置的 [Three.js 采用 MIT 许可](assets/viewer/LICENSE-three.txt)。Alumi 通过命令行单独调用采用 GPL-3.0-or-later 许可的 Sculta。
