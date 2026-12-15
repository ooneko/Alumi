// A 3D beam-axis illustration. Draw each of the four posts through the calculation nodes.
// Force is interpolated between static cases. Timeline seconds are presentation time.
window.setup = async ({ data: D, width, height }) => {
  const canvas = document.createElement("canvas"),
    g = canvas.getContext("2d");
  canvas.width = width;
  canvas.height = height;
  const font = 'system-ui,"PingFang SC","Noto Sans CJK SC",sans-serif';
  const ink = "#102f40",
    pale = "#d6e5ea",
    light = "#eaf1f5",
    slate = "#476675",
    orange = "#be511c",
    green = "#007567";
  function text(t, x, y, sz, c = ink, w = 500, align = "left", max = 1800) {
    g.font = w + " " + sz + "px " + font;
    const length = g.measureText(t).width;
    if (length > max) g.font = w + " " + Math.floor((sz * max) / length) + "px " + font;
    g.fillStyle = c;
    g.textAlign = align;
    g.fillText(t, x, y);
  }
  function rect(x, y, w, h, c) {
    g.fillStyle = c;
    g.fillRect(x, y, w, h);
  }
  function line(a, b, c, w = 2, dash = []) {
    g.strokeStyle = c;
    g.lineWidth = w;
    g.setLineDash(dash);
    g.beginPath();
    g.moveTo(...a);
    g.lineTo(...b);
    g.stroke();
    g.setLineDash([]);
  }
  function poly(p, c, stroke, sw = 1.1) {
    g.beginPath();
    for (let v of p) g.lineTo(...v);
    g.closePath();
    g.fillStyle = c;
    g.fill();
    if (stroke) {
      g.strokeStyle = stroke;
      g.lineWidth = sw;
      g.stroke();
    }
  }
  function dot(p, r, c) {
    g.fillStyle = c;
    g.beginPath();
    g.arc(...p, r, 0, 2 * Math.PI);
    g.fill();
  }
  const mix = (a, b, f) => a + (b - a) * f;
  const ease = (t, a, b) => {
    let x = Math.max(0, Math.min(1, (t - a) / (b - a)));
    return x * x * (3 - 2 * x);
  };
  const shift = (a, level, col, F) => {
    const low = Math.min(19.5, Math.floor(F * 2) / 2);
    return mix(a[low][level][col], a[low + 0.5][level][col], (F - low) * 2);
  };
  const sets = [D.plain, D.back];
  const results = sets.map((a) => Math.max(...a[20].flat().map(Math.abs)));

  if (Math.abs(results[0] - 4.482826) > 1e-5 || Math.abs(results[1] - 1.839967) > 1e-5)
    throw Error("Wrong rack cases");
  function render(t, zh) {
    const C = (a, b) => (zh ? a : b);
    const F =
      10 * (ease(t, 4.55, 7.55) + ease(t, 8.3, 11.4)) * (1 - ease(t, 13.15, 14.7) + ease(t, 14.85, 16.8));
    const theta = ((28 + 14 * ease(t, 0, 2.6) - 28 * ease(t, 2.65, 4.58)) * Math.PI) / 180;
    const br = 1 - ease(t, 2.8, 4.5);
    const phase = t < 4.55 ? 0 : t < 11.4 ? 1 : t < 17 ? 2 : 3;
    const captions = [
      C("同样用 2020 型材，加两组 X 撑有多大区别？", "Same 20 × 20 extrusion. What do two X braces change?"),
      C("同一位置，施加相同的水平力", "Same horizontal force, same point on each rack"),
      C("20 N 推力下，加撑后架顶少移了 2.64 mm", "Rear braces cut peak travel by 2.64 mm at 20 N"),
      C(
        "侧移减少约 59%，实际安装仍须四点墙固",
        "About 59% less drift. Four wall anchors are still required.",
      ),
    ];
    rect(0, 0, 1920, 1080, "#e9f0f3");
    rect(0, 0, 1920, 175, ink);
    text(captions[phase], 62, 77, 52, "#fff", 700, "left", 1540);
    text("Alumi", 1856, 75, 51, "#83e4c9", 750, "right");
    text(
      C(
        "九层储物架    /    同一框架尺寸    /    18 箱 × 8 kg    /    两组均无墙固，仅作计算对照",
        "Nine tiers    /    Identical dimensions    /    18 boxes × 8 kg    /    Both cases unanchored for analysis only",
      ),
      65,
      138,
      29,
      "#c6d9df",
      450,
      "left",
      1760,
    );
    for (let j = 0; j < 2; j++) {
      const x = 43 + j * 932,
        y = 202,
        tone = j ? green : orange;
      rect(x, y, 901, 706, "#fff");
      rect(x, y, 901, 8, tone);
      text(
        j ? C("2020  ＋  背部双 X", "2020 with rear X braces") : C("2020  /  无背撑", "2020 without braces"),
        x + 34,
        y + 66,
        36,
        tone,
        700,
        "left",
        740,
      );
      const data = sets[j],
        val = shift(data, 10, 0, F),
        s = 0.229;
      const project = (a, b, z, d = 0) => [
        x + 563 + s * ((a - 345 + d) * Math.cos(theta) + (b - 130) * Math.sin(theta)),
        y + 655 - s * z + s * ((a - 345) * Math.sin(theta) - (b - 130) * Math.cos(theta)) * 0.128,
      ];
      const P = (l, k, ref = false) =>
        project((k % 2) * 690, k > 1 ? 260 : 0, D.z_mm[l], ref ? 0 : shift(data, l, k, F) * 100);
      const strut = (a, b) => {
        line(a, b, "#344e5c", 6.4);
        line(a, b, "#bad3dd", 3.2);
      };
      // Background guides at the undeformed post axes
      for (let k = 0; k < 4; k++) line(P(0, k, true), P(10, k, true), "#90a9b6", 1.7, [6, 7]);
      const beam = (l, a, b) => strut(P(l, a), P(l, b));
      for (let k = 0; k < 4; k++) {
        const p = P(0, k);
        rect(p[0] - 6, p[1], 12, 5, ink);
      }
      for (let l = 1; l <= 10; l++) {
        for (let k = 2; k < 4; k++) strut(P(l - 1, k), P(l, k));
        beam(l, 2, 3);
      }
      if (j) {
        for (let [a, b] of [
          [1, 6],
          [6, 10],
        ])
          for (let [u, v] of [
            [2, 3],
            [3, 2],
          ]) {
            const start = P(a, u),
              end = P(b, v),
              q = ease(t, 0.4 + (a === 6 ? 0.7 : 0), 1.8 + (a === 6 ? 0.7 : 0));
            const tip = [mix(start[0], end[0], q), mix(start[1], end[1], q)];
            line(start, tip, "#084e4b", 8);
            line(start, tip, "#10b399", 4.5);
            dot(start, 5, "#053d39");
            dot(tip, 5, "#053d39");
          }
      }
      for (let l = 1; l <= 10; l++) {
        if (l < 10) {
          // Rigid box dimensions are illustrative. Only frame displacement is amplified.
          const p = P(l, 0),
            q = P(l, 1),
            p2 = P(l, 2);
          g.globalAlpha = j ? 0.14 + 0.06 * br : 0.28 + 0.42 * br;
          for (const i of [0, 1]) {
            const a = mix(p[0], q[0], 0.032 + 0.49 * i),
              b = mix(p[1], q[1], 0.032 + 0.49 * i) - 4;
            const w = (q[0] - p[0]) * 0.44,
              h = 43,
              dx = (p2[0] - p[0]) * 0.8;
            const dy = (q[1] - p[1]) * 0.44;
            poly(
              [
                [a, b],
                [a + w, b + dy],
                [a + w, b + dy - h],
                [a, b - h],
              ],
              "#deb479",
              "#946338",
              1,
            );
            poly(
              [
                [a + w, b + dy],
                [a + w + dx, b + dy - 6],
                [a + w + dx, b + dy - h - 6],
                [a + w, b + dy - h],
              ],
              "#a97540",
            );
            poly(
              [
                [a, b - h],
                [a + w, b + dy - h],
                [a + w + dx, b + dy - h - 6],
                [a + dx, b - h - 6],
              ],
              "#edcfa7",
            );
            rect(a + 7, b - h + 12, w * 0.32, 8, "#fff");
          }
          g.globalAlpha = 1;
        }
        beam(l, 0, 2);
        beam(l, 1, 3);
        beam(l, 0, 1);
        for (let k = 0; k < 2; k++) strut(P(l - 1, k), P(l, k));
      }
      const pt = P(10, 0);
      dot(pt, 9, "#fff");
      dot(pt, 6, tone);
      const alen = 48 + F * 4;
      if (t > 3.6) {
        line([pt[0] - alen - 16, pt[1]], [pt[0] - 17, pt[1]], tone, 5);
        poly(
          [
            [pt[0] - 11, pt[1]],
            [pt[0] - 30, pt[1] - 10],
            [pt[0] - 30, pt[1] + 10],
          ],
          tone,
        );
        text(F.toFixed(1) + " N", pt[0] - 18, pt[1] - 20, 22, tone, 660, "right");
      }
      text(C("前左柱顶  /  当前侧移", "Top left  /  Current shift"), x + 35, 405, 24, slate, 570);
      text(val.toFixed(2), x + 28, 508, 99, tone, 720);
      text("mm", x + 270, 506, 29, tone, 650);
      rect(x + 34, 545, 296, 14, light);
      rect(x + 34, 545, (296 * val) / 5, 14, tone);
      text("0", x + 34, 595, 21, slate);
      text("5 mm", x + 330, 595, 21, slate, 500, "right");
      if (phase >= 1) {
        text(C("后左柱顶  /  当前侧移", "Rear left  /  Current shift"), x + 34, 692, 24, slate, 500);
        text(shift(data, 10, 2, F).toFixed(2) + " mm", x + 34, 755, 42, ink, 700);
      } else {
        text(
          j
            ? C("上下两组，四条拉带", "Four tension straps")
            : C("保持原有横梁与立柱", "Original rails and posts"),
          x + 34,
          703,
          24,
          slate,
          600,
        );
        text(
          j ? C("钢带 20 × 1.5 mm", "20 × 1.5 mm steel") : C("共 44 根型材", "44 extrusions"),
          x + 34,
          747,
          24,
          slate,
        );
      }
      text(C("水平变形 ×100", "Horizontal motion ×100"), x + 34, 867, 22, slate);
    }
    text(
      C(
        "原搭接层板方案的静力估算。加载和卸载为慢动作示意，非实测振动。",
        "Static estimates for the original overlapping shelves. The animation shows load steps, not vibration.",
      ),
      56,
      969,
      29,
      ink,
      600,
      "left",
      1810,
    );
    text(
      C(
        "未固定时严禁装箱或推拉。双 X 只减小侧移，不能替代防倾倒墙固，也不代表额定承重提高。",
        "Do not load or push an unanchored rack. X braces cannot replace anchors or establish a higher load rating.",
      ),
      56,
      1025,
      29,
      "#99421e",
      650,
      "left",
      1810,
    );
    rect(0, 1073, (1920 * t) / 21, 7, green);
    return canvas.toDataURL("image/jpeg", 0.955);
  }
  window.frame = (t) => [render(t, true), render(t, false)];
  return 21;
};
