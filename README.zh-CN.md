# Alumi

**用 Codex 或命令行设计铝型材框架，生成三维装配，再把图纸和清单分给型材厂、板材厂和组装人员。**

[English](README.md) · 简体中文 · [下载演示文件](https://github.com/ooneko/Alumi/releases/latest)

<p align="center">
  <img src="docs/demo/assembly.gif" alt="工作台分解后，高亮显示 X03 横梁和 840 mm 下料长度，再回到装配状态。" width="100%">
</p>

900 mm 宽的工作台能放进 900 mm 宽的凹位吗？上图的骨架宽 900 mm，算上两侧螺钉头，实际需要 **920 mm**。你可以给出骨架尺寸，也可以让 Alumi 根据可用空间反算骨架。

| 示例 | 型材截面 | 骨架尺寸 mm | 含板材与五金的外廓 mm | 总件数，含五金 |
|---|---|---:|---:|---:|
| [装配工作台](examples/bench.json) | 30 × 30 | 900 × 520 × 720 | 920 × 531.5 × 745.5 | 134 |
| [展示架](examples/shelf.json) | 20 × 20 | 540 × 320 × 630 | 547 × 320 × 641 | 216 |
| [设备框架](examples/rack.json) | 40 × 40 | 1100 × 660 × 800 | 1117.5 × 680 × 800 | 103 |
| [仪器罩](examples/enclosure.json) | 30 × 30 | 737 × 408.5 × 547.5 | 760 × 420 × 560 | 260 |

尺寸按宽、深、高排列。仪器罩示例把 `frame.reference` 设为 `overall`，程序会先扣除板厚和外露五金占用的空间。

---

## 功能

- **框架建模。** 从 [FreeCAD-library](https://github.com/FreeCAD/FreeCAD-library) 选用边长 20、30 或 40 mm 的正方形截面。每套框架用一种截面，四根通高立柱之间可布置 2 至 6 层等距水平框。
- **连接和孔位。** 可选直角件、带肋加强角件，或让螺钉穿过立柱拧入梁端。两颗螺钉会在柱内相撞时，程序会提示修改。螺距和有效牙深见加工图，三维模型简化了螺纹。
- **板材安装。** 六个外侧面可安装多层板、密度板、亚克力、聚碳酸酯或铝板。每块板都有孔位表和 1∶1 DXF。
- **装配检查。** [Sculta](https://github.com/wrong-nebula/sculta) 生成并检查实体。旋转、分解模型，选中横梁就能按件号查下料表。
- **按需分析。** 比较竖向挠度，查看前后左右四个方向的侧推结果，回放反复推拉和松手后的晃动。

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

打开 `build/bench/index.html` 即可离线检查装配。同一目录还包含 `model.step`、`model.glb` 和可编辑的 `design.json`。安装了 Node.js 后，还可以用下面的命令从 Sculta 脚本生成四视图。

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

只有你要求力学分析时，技能才会索取商家参数。可以直接发淘宝链接或选中规格的截图。先看单位，商家写的每公斤 1.25 米相当于每米 0.8 千克。米重用于计算自重，算抗弯刚度还需要弹性模量和截面惯性矩。

## 分厂交付

[下载工作台的三份样例](https://github.com/ooneko/Alumi/releases/download/v0.1.1/workshop-samples.zip)，或从生成目录的 `README.md` 打开各自的 ZIP。图纸和 Excel 清单上印有同一个设计编号，便于收件人核对版本。

| 收件人 | 交付内容 |
|---|---|
| 01 · 铝型材厂商 | 下料清单、锯切顺序、钻孔攻丝图、截面 DXF 和单独报价的五金清单 |
| 02 · 板材厂商 | 材质、厚度、成品尺寸、逐孔坐标及每块板的 1∶1 DXF |
| 03 · 组装人员 | 到货点收表、编号图、角件和紧固点位置、安装顺序和离线三维装配 |
| 04 · 按需提供给设计复核人员 | 晃动回放、仿真报告、Excel 结果、VTK、CSV 时程和独立复算脚本 |

各包位于 `交付/`。上层目录包含设计源文件及录入的厂商资料，留作内部存档。

## 运行环境

| 用途 | 要求 |
|---|---|
| 比较截面或独立复算 | Python 3.10 及以上版本 |
| 三维建模 | 依次检查 `SCULTA_BIN`、系统路径中的 `sculta` 和 `npx --yes sculta-3d@0.4.7`。首次调用 npx 可能需要联网 |
| 打印 PDF | 使用 Chrome 或 Chromium，可用 `CHROME_BIN` 指定程序路径。缺少浏览器时会生成可打印的 A3 HTML |
| 查看[三维演示](https://github.com/ooneko/Alumi/releases/download/v0.1.1/workbench.html)或[晃动回放](https://github.com/ooneko/Alumi/releases/download/v0.1.1/sway.html) | 下载 HTML 后在本地打开。三维查看器需要 WebGL 2 |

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

### 这样设计晃不晃？

[打开中文回放](https://github.com/ooneko/Alumi/releases/download/v0.1.1/sway.html) · [下载仿真文件](https://github.com/ooneko/Alumi/releases/download/v0.1.1/simulation-demo.zip)

<p align="center">
  <img src="docs/demo/sway.png" alt="顶部左右最大偏移 0.73 mm，前后最大偏移 0.72 mm。曲线展示松手后的晃动。" width="100%">
</p>

[演示工况](examples/demo-sway.json)假设地脚固定，顶部载荷为 40 kg。左右、前后分别施加峰值 50 N 的正弦推力，每秒往复一次，连续五次后松手。顶部离原位最远约为**左右 0.73 mm、前后 0.72 mm**。松手后约两秒，晃动幅度降到刚松手时的十分之一。

```sh
python3 scripts/frame.py build examples/demo-sway.json -o build/sway
```

侧推用空间框架模型计算，往复晃动则按两个方向分别计算阻尼振动。回放会放大位移，关闭放大即可看原始比例。橙色标记代表你能接受的单侧位移，可自行调整。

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
