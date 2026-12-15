# Alumi

简体中文 · [English](README.en.md)

**自己画铝型材家具，商家按图加工，到家按编号拧螺丝。**

告诉 Alumi 你想做多大的工作台、放在哪里、上面要摆什么。先看三维装配，试试推起来晃不晃。定稿后，分别下载铝型材厂、板材厂和自己组装用的文件。

[下载 3D 工作台](https://github.com/ooneko/Alumi/releases/download/v0.1.2/workbench.html) · [看晃动回放](https://github.com/ooneko/Alumi/releases/download/v0.1.2/sway.html) · [39 秒安装视频](https://github.com/ooneko/Alumi/releases/download/v0.1.2/alumi-assembly-zh.mp4) · [快速上手](#快速上手)

## 1. 像老手一样画，连螺钉头也算进去

墙边刚好空出 900 mm，能把骨架画成 900 mm 宽吗？这张工作台两侧的螺钉头和平垫各占 10 mm，成品会宽到 **920 mm**。把 900 mm 设成成品外廓，Alumi 就会把骨架收窄到 880 mm。安装余量还要另留。

![把骨架加宽 140 mm，查看横梁、台面和孔位如何变化，再放大梁端攻丝接头](docs/demo/design-zh.gif)

再看加宽的例子。把骨架从 900 mm 改到 1040 mm，前梁 X03 从 840 mm 变成 980 mm，台面从 896 mm 变成 1036 mm。为保证相邻孔距不超过 300 mm，台面安装孔从 8 个增加到 10 个。

可以选角件固定横梁，也可以让螺钉穿过立柱，拧进梁端的螺孔。两颗螺钉会在柱内相撞，或者外露螺钉头挡住侧板时，Alumi 会提示你换一种接法。

## 2. 下单前先推一推，看看哪种型材更稳

同一张工作台，顶部放 40 kg，前后推拉的峰值力为 50 N，每秒往复一次，连续五次。在这组模拟条件下，把 2020 换成 3030，桌面偏离原位的最大距离从 **2.82 mm 降到 0.72 mm**，少了约 74%。

![2020 和 3030 工作台在同一推力下同步晃动。画面把两套位移都放大 80 倍，曲线按实际毫米数标注](docs/demo/sway-zh.gif)

[打开晃动回放](https://github.com/ooneko/Alumi/releases/download/v0.1.2/sway.html)，切换左右和前后，拖到最晃的一刻，再看松手后多久能减到原来的一成。你可以把能接受的位移填进去，或关掉放大效果，按原始比例看。

这个[算例](examples/demo-sway.json)假设地脚固定，接头刚度和阻尼采用演示值。带轮、没有锚固或接头松动的实物可能更晃。**只有你要求力学分析时**，Alumi 才会向你索取商家参数。直接发淘宝商品页或所选规格的截图即可。

[下载仿真报告与复算文件](https://github.com/ooneko/Alumi/releases/download/v0.1.2/simulation-demo.zip) · [查看计算假设](#算例与验证)

## 3. 画完就能分单，发给两家商家加工

下面是骨架宽 900 mm 的工作台加工单。型材厂要知道哪根切多长、哪头攻丝。板材厂要知道板厚、孔径和孔心离板边多远。Alumi 按同一版设计分别出图，改完尺寸不必再抄两遍清单。

![左侧为铝型材厂的下料、钻孔和端攻要求，右侧为板材厂的材质、尺寸和顶板孔位](docs/demo/workshops-zh.png)

| 发给谁 | 对方拿到什么 | 下载样例 |
|---|---|---|
| 铝型材厂 | 12 根型材的下料表、钻孔和攻丝图、截面 DXF，另列角件和五金报价 | [型材加工包](https://github.com/ooneko/Alumi/releases/download/v0.1.2/extrusions.zip) |
| 板材厂 | 18 mm 多层板台面、4 mm 透明背板的开料清单、逐孔坐标和两份 1∶1 DXF | [板材加工包](https://github.com/ooneko/Alumi/releases/download/v0.1.2/panels.zip) |

把对应的 ZIP 发给商家询价。开工前，核对两份清单的设计编号，确认实物截面、孔位公差、表面处理和非标螺钉长度。

## 4. 到家拧螺丝，照着编号把桌子装起来

按图完成切割、打孔和攻丝后，家里就不用再架锯台。先把槽螺母从型材端部穿进去，再合框。下面这颗 S022 穿过右前立柱 P02，拧进前梁 X03 的 M8 螺孔。

[![安装视频节选。预装槽螺母、用内六角扳手拧入穿柱螺钉，再装台面](docs/demo/fasten-zh.gif)](https://github.com/ooneko/Alumi/releases/download/v0.1.2/alumi-assembly-zh.mp4)

[下载完整安装视频 · 39 秒，1080p](https://github.com/ooneko/Alumi/releases/download/v0.1.2/alumi-assembly-zh.mp4) · [下载组装包](https://github.com/ooneko/Alumi/releases/download/v0.1.2/assembly.zip) · [查看动画源代码](tools/assembly-video/README.md)

视频用这张工作台的 134 个三维零件演示装配。第 11 秒看穿柱螺钉，第 20 秒看加强角件，第 24 秒看怎么量对角线。组装包还列出了 32 只滑块各自应该装在哪根杆、哪一面、距端部多远。

---

## 快速上手

准备 Python 3.10 或更高版本，再安装 Sculta 命令行工具，或使用带 npx 的 Node.js 18 及以上版本。Python 部分只用标准库。

```sh
git clone https://github.com/ooneko/Alumi.git
cd Alumi
```

### 方式一，在浏览器里编辑工作台

```sh
python3 scripts/frame.py serve examples/bench.json -o build/bench --open
```

试着修改宽度，点击“重新生成”，再核对横梁长度和板件孔位。服务只监听本机地址。按 Ctrl+C 停止，下次将输入文件换成 `build/bench/design.json` 即可继续编辑。macOS 也可双击 `启动设计.command`。

### 方式二，直接生成文件

```sh
python3 scripts/frame.py build examples/bench.json -o build/bench
```

打开 `build/bench/index.html` 即可离线检查装配。同一目录还包含 `model.step`、`model.glb` 和可编辑的 `design.json`。[Sculta](https://github.com/wrong-nebula/sculta) 生成并检查实体，模型中的螺纹按加工图标注简化。安装了 Node.js 后，还可以用下面的命令生成四视图。

```sh
npx --yes sculta-3d@0.4.7 eval --strict --scene --view quad --size 1200 \
  --render build/bench-views.png build/bench/model.sculta
```

<p align="center">
  <img src="docs/demo/workbench-views.png" alt="工作台的正视、右视、俯视和轴测图。" width="520">
</p>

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

> 使用 $alumi 设计一个含五金总外廓为 760 × 420 × 560 mm 的仪器罩，正面敞开。顶板用 5 mm 铝板，左右和背面用 4 mm 透明亚克力。请分别给型材厂、板材厂和组装人员出图。

从生成目录的 `README.md` 可打开各包。每份清单和图纸都印有设计编号，整套项目文件留作内部存档。

## 还能画什么

内置 [FreeCAD-library](https://github.com/FreeCAD/FreeCAD-library) 的 2020、3030、4040 三款正方形截面。每套设计使用一种截面，四根通高立柱之间布置 2 至 6 层等距水平框。可用直角件、加强角件和端面攻丝连接。六面可外贴多层板、密度板、亚克力、聚碳酸酯或铝板。

| 示例 | 型材截面 | 骨架尺寸 mm | 含板材与五金的外廓 mm | 总件数，含五金 |
|---|---|---:|---:|---:|
| [装配工作台](examples/bench.json) | 30 × 30 | 900 × 520 × 720 | 920 × 531.5 × 745.5 | 134 |
| [展示架](examples/shelf.json) | 20 × 20 | 540 × 320 × 630 | 547 × 320 × 641 | 216 |
| [设备框架](examples/rack.json) | 40 × 40 | 1100 × 660 × 800 | 1117.5 × 680 × 800 | 103 |
| [仪器罩](examples/enclosure.json) | 30 × 30 | 737 × 408.5 × 547.5 | 760 × 420 × 560 | 260 |

尺寸按宽、深、高排列。仪器罩示例把 `frame.reference` 设为 `overall`，程序会先扣除板厚和外露五金占用的空间。

## 运行环境

| 用途 | 要求 |
|---|---|
| 比较截面或独立复算 | Python 3.10 及以上版本 |
| 三维建模 | 依次检查 `SCULTA_BIN`、系统路径中的 `sculta` 和 `npx --yes sculta-3d@0.4.7`。首次调用 npx 可能需要联网 |
| 打印 PDF | 使用 Chrome 或 Chromium，可用 `CHROME_BIN` 指定程序路径。缺少浏览器时会生成可打印的 A3 HTML |
| 查看[三维演示](https://github.com/ooneko/Alumi/releases/download/v0.1.2/workbench.html)或[晃动回放](https://github.com/ooneko/Alumi/releases/download/v0.1.2/sway.html) | 下载 HTML 后在本地打开。三维查看器需要 WebGL 2 |

本机编辑器、技能说明、技术文档和加工图纸使用简体中文。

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

## 算例与验证

### 哪种截面满足挠度要求？

```sh
python3 scripts/frame.py compare examples/bench.json
```

工作台承受 40 kg 均布外载，两根主梁各分担一半。比较时固定骨架外廓，立柱越宽，主梁净跨越短。示例把挠度限值设为净跨的 1/300。

| 截面 | 型材总质量 | 主梁挠度 | 挠度限值 |
|---|---:|---:|---:|
| 20 × 20 | 3.82 kg | 4.71 mm | 2.87 mm |
| 30 × 30 | 7.33 kg | 1.07 mm | 2.80 mm |
| 40 × 40 | 14.06 kg | 0.32 mm | 2.73 mm |

在满足示例挠度要求的两种截面中，30 mm 型材更轻。材料强度与接头承载力仍需厂商数据复核。

### 复现晃动对比

```sh
python3 tools/compare-sway.py
python3 scripts/frame.py build examples/demo-sway.json -o build/sway
```

对比采用同一个 900 × 520 × 720 mm 骨架。两套模型都把梁端转动刚度设为 500 N·m/rad，阻尼比设为 3%。换型后，程序按型材自重重新估算参与摇晃的质量。侧推用空间框架计算，两个方向的往复运动各用一个阻尼振动模型。回放里的橙线代表个人使用偏好，不能当作安全限值。

实际分析时，将 `simulation` 设为 `true`，核实支承、载荷位置、截面参数、接头刚度和阻尼。演示开启了 `allow_estimates`，缺少的参数会用假设值补齐。只有接受这些假设时才启用该选项。

计算结果不能用来认定额定承重。脚底滑动、脚轮和接头松动都可能改变实物表现。加工前还需复核板件挠曲、锚固、抗倾覆和接头强度。

---

## 参与项目

在仓库根目录运行测试。

```sh
python3 -B -m unittest discover -s tests
```

[反馈问题](https://github.com/ooneko/Alumi/issues)时，请附上能复现问题的最小设计 JSON、运行命令和相关件号，先移除私有厂商信息。

## 许可

Alumi 原创代码采用 [MIT 许可](LICENSE)。截面衍生数据按 [CC BY 3.0](assets/LICENSE-Assets) 分发，详见[作者、来源与改动](references/profiles.md)。查看器内置的 [Three.js 采用 MIT 许可](assets/viewer/LICENSE-three.txt)。Alumi 通过命令行单独调用采用 GPL-3.0-or-later 许可的 Sculta。
