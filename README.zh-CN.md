# Alu Frame · 铝型材设计

[English](README.md) · **简体中文** · [下载演示文件](https://github.com/ooneko/alu-frame/releases/latest)

设计四柱铝型材框架，在浏览器里拆看三维装配，再把清单和图纸分别交给型材厂、板材厂和组装人员。可以作为 [Codex 技能](SKILL.md) 使用，也可以独立运行 Python 命令。截面来自 [FreeCAD-library](https://github.com/FreeCAD/FreeCAD-library)，三维建模由 [Sculta](https://github.com/wrong-nebula/sculta) 完成。

![工作台旋转、分解、选中 840 mm 横梁并复装](docs/demo/assembly.gif)

## 演示

[装配工作台](examples/bench.json)的骨架尺寸是 **900 × 520 × 720 mm**，配多层板台面与透明聚碳酸酯背板。X 向横梁采用端面攻丝，Y 向用加强角件。计入外贴板、平垫和螺钉头后，总外廓是 **920 × 531.5 × 745.5 mm**。空间有限时，将 `frame.reference` 设为 `overall`，让程序反算骨架。

| 示例 | 可以查看的内容 |
|---|---|
| [三维装配](https://github.com/ooneko/alu-frame/releases/download/v0.1.0/workbench.html) | 旋转、分解、隐藏零件或点选编号与尺寸 |
| [晃动回放](https://github.com/ooneko/alu-frame/releases/download/v0.1.0/sway.html) | 切换左右和前后，拖动时间轴，查看最晃的一刻和松手后的衰减，可关闭位移放大 |
| [三份独立交付包](https://github.com/ooneko/alu-frame/releases/download/v0.1.0/workshop-samples.zip) | 同一工作台的铝型材加工、板材加工和组装样例 |
| [仿真样例](https://github.com/ooneko/alu-frame/releases/download/v0.1.0/simulation-demo.zip) | 看图读结果，也可解压后单独运行求解器复算 |

下载 HTML 后在浏览器里打开即可离线查看。当前界面、技能说明和加工文件使用简体中文。

### 这样设计晃不晃？

![晃动回放，展示位移放大、两个方向的对比和松手后的衰减](docs/demo/sway.png)

[示例工况](examples/demo-sway.json)在顶部放置 40 kg 载荷，左右、前后分别施加峰值 50 N 的正弦推力，每秒往复一次，连续五次后松手。顶部离原位最远约为**左右 0.73 mm、前后 0.72 mm**。示例假设地脚固定，并使用演示用接头刚度和阻尼值。实物表现需用实际参数复核。橙色参考线代表个人使用偏好，可自由调整，不能当作安全限值。

## 本机运行

需要 Python 3.10+，以及 Sculta 命令行工具或带 npx 的 Node.js 18+。Python 脚本只用标准库。首次使用 npx 会联网获取 `sculta-3d@0.4.7`。自动生成 PDF 需要 Chrome 或 Chromium，缺少浏览器时提供可打印的 A3 HTML。可用 `CHROME_BIN` 和 `SCULTA_BIN` 指定程序路径。

```sh
git clone https://github.com/ooneko/alu-frame.git
cd alu-frame
python3 scripts/frame.py serve examples/bench.json -o build/bench --open
```

在浏览器中修改尺寸、型材、连接件、安装板或载荷，点击“重新生成”同步更新模型与图纸。本机服务仅监听回环地址，按 Ctrl+C 停止。下次以 `build/bench/design.json` 为输入继续编辑。macOS 也可双击 `启动设计.command`。

```sh
# 比较截面、生成分厂文件、运行仿真演示、执行测试
python3 scripts/frame.py compare examples/bench.json
python3 scripts/frame.py build examples/bench.json -o build/bench
python3 scripts/frame.py build examples/demo-sway.json -o build/sway
python3 -B -m unittest discover -s tests
```

### 安装为 Codex 技能

在 macOS 或 Linux 上，从项目根目录执行以下命令。已有同名安装会保留。

```sh
skills="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills"
if [ ! -e "$skills/alu-frame" ] && [ ! -L "$skills/alu-frame" ]; then
  ln -s "$PWD" "$skills/alu-frame"
fi
```

在新对话里试试这句话。

> 使用 $alu-frame 设计一个含五金总外廓为 760 × 420 × 560 mm 的仪器罩，正面敞开，顶板用 5 mm 铝板，左右和背面用 4 mm 透明亚克力。请按厂商拆分清单和图纸，并给我组装说明。

## 交付给谁

成果目录内的 `交付/` 按收件人拆分。每个 ZIP 都能单独使用，图纸与 Excel 清单共用同一个设计编号。上层工程目录留作内部存档。

| 交付包 | 内容 |
|---|---|
| 01 · 铝型材厂商 | 成品下料、锯切顺序、钻孔攻丝、截面 DXF、连接详图和单独报价的五金 |
| 02 · 板材厂商 | 材质、厚度、成品尺寸、逐孔坐标、分件图和每块板的 1∶1 DXF |
| 03 · 组装人员 | 到货点收表、编号轴测图、接头定位、滑块与紧固点、安装说明和离线三维装配 |
| 04 · 按需提供的力学仿真 | 晃动回放、报告、位移及应力云图、反力、Excel、VTK、CSV 时程、输入和独立复算代码 |

工程目录另有 STEP、GLB、Sculta 脚本、可编辑 JSON、SVG、接触检查和总图册。三维模型中的紧固件简化表达，螺距和有效牙深以图纸标注为准。

## 适用范围和参数

当前支持四根通高立柱、2–6 层等距水平框，每套采用一种正方形截面。内置 OpenBuilds V-Slot 20 × 20、Misumi HFS 30 × 30 和轻型 I 槽 40 × 40。六面可外贴多层板、密度板、亚克力、聚碳酸酯或铝板。详见[配置说明](references/config.md)。

**只有用户要求力学分析时，技能才会索取商家力学参数。** 可以直接提供淘宝商品页、选中型号的规格表截图或实测记录。请核对型号、轻重型、合金状态、截面、载荷位置、支承、接头和推拉条件。商家标注的“密度”可能是 kg/m、m/kg 或 kg/m³，须看单位。米重能计算自重，抗弯刚度仍需要截面惯性矩和弹性模量。

设置 `simulation` 为 true 生成第四包。资料不全时会列出缺项。只有接受估算时才启用 `allow_estimates`。演示配置为展示功能开启了该选项，不可用作实际供货参数。

- [竖向静载](references/fem.md)采用轴杆柱和简支梁单元。
- [四向侧推](references/lateral.md)采用空间框架、梁端转动弹簧和固定或铰接柱脚。
- [往复摇晃与衰减](references/sway.md)按两个方向分别计算等效单自由度响应。回放按计算位移缩放静力变形形状。
- [材料与米重换算](references/materials.md)及[手算复核](references/mechanics.md)说明参数单位和假设。

以上属于分项估算，无法据此认定额定承重。加工前需确认材料、配合公差、接头滑移、板件弯曲、抗倾覆、锚固、疲劳和实际振动表现。自由落地、带轮或地面接触问题需要单独的支承模型。

## 许可与致谢

原创代码采用 [MIT 许可](LICENSE)。由 FreeCAD 截面生成的数据按 [CC BY 3.0](assets/LICENSE-Assets) 分发，详见[作者、原始版本与修改说明](references/profiles.md)。内置查看器使用 [Three.js MIT 许可](assets/viewer/LICENSE-three.txt)。Sculta 为单独调用的 GPL-3.0-or-later 命令行程序，本仓库不分发其二进制文件。
