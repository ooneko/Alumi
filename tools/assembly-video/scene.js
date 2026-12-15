import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

// Shot boundaries in seconds. The camera and all part placements use CAD coordinates in mm.
const times = [0, 3, 7, 11, 16, 20, 24, 27, 31, 35, 39];
const labels = {
  zh: [
    [
      "工作台到家",
      "从散件到整桌",
      "型材已切好、钻孔、攻丝。",
      "按图号核对零件，再开始组装。",
      "12 根型材  /  2 块板",
      "900 × 520 × 720 mm 骨架",
    ],
    [
      "预装滑块",
      "先穿入槽螺母",
      "从型材端部推入，远的先装。",
      "把板件滑块也装好，再封端。",
      "X03   /   顶部前梁",
      "M6 滑块   ·   全桌 32 只",
    ],
    [
      "拼装分框",
      "拼好前后两片",
      "每片用两根立柱、两根横梁。",
      "对准预钻孔，先把螺钉带上。",
      "P01 + P02   /   前框",
      "P03 + P04   /   后框",
    ],
    [
      "穿柱连接",
      "螺钉拧入梁端",
      "先套平垫，从立柱外侧穿入。",
      "对准梁端螺孔，用内六角带紧。",
      "S022   /   M8 × 45",
      "W022   /   Ø18 × 2",
    ],
    ["合框", "装上四根侧梁", "支稳前后两片框架。", "对齐上下侧梁，保持端面贴合。", "Y01 – Y04", "4 × 460 mm"],
    [
      "角件连接",
      "固定加强角件",
      "一边接梁，一边接柱。",
      "让两颗螺钉分别拧入滑块。",
      "J03   /   右前下角",
      "2 × M6 × 13   +   平垫",
    ],
    [
      "校方",
      "量两条对角线",
      "两条读数要一致，再查垂直度。",
      "按配件规定的扭矩对称锁紧。",
      "900 × 520 mm",
      "骨架外角对角线  1039.4 mm",
    ],
    [
      "板件安装",
      "先背板，后台面",
      "托稳板材，再对准预留孔位。",
      "所有螺钉先用手带上几扣。",
      "B02   /   4 mm 透明背板",
      "B01   /   18 mm 多层板",
    ],
    [
      "台面紧固",
      "从中间向两端拧",
      "平垫贴住板面，对称分轮紧固。",
      "逐一检查，避免过度压紧板材。",
      "S001   /   M6 × 27",
      "顶板共 8 个紧固点",
    ],
    [
      "完工复核",
      "检查全部连接",
      "逐点核对螺钉、滑块和角件。",
      "复核支承、锚固与承载后再使用。",
      "40 颗螺钉   /   8 只角件",
      "134 件   ·   组装完成",
    ],
  ],
  en: [
    [
      "WORKBENCH",
      "Ready to assemble",
      "The shop has cut, drilled and tapped",
      "the parts. Check the labels first.",
      "12 rails and posts  /  2 panels",
      "900 × 520 × 720 mm frame",
    ],
    [
      "PRELOAD",
      "Slide in the T-nuts",
      "Start at the open end. Load the",
      "farthest nut first, including panel nuts.",
      "X03   /   Top front rail",
      "32 M6 T-nuts in total",
    ],
    [
      "BUILD THE PAIR",
      "Make two frames",
      "Use two posts and two rails per frame.",
      "Start the bolts and leave them loose.",
      "P01 + P02   /   Front frame",
      "P03 + P04   /   Rear frame",
    ],
    [
      "END CONNECTION",
      "Bolt through the post",
      "Fit the washer. Pass the bolt through",
      "the post into the tapped rail end.",
      "S022   /   M8 × 45",
      "W022   /   Ø18 × 2",
    ],
    [
      "JOIN THE FRAMES",
      "Fit the side rails",
      "Brace both frames. Align the four",
      "side rails flush with the posts.",
      "Y01 – Y04",
      "4 × 460 mm",
    ],
    [
      "CORNER BRACKETS",
      "Attach the brackets",
      "One leg sits on the rail, one on the post.",
      "Thread each screw into its T-nut.",
      "J03   /   Lower front right",
      "2 × M6 × 13 with washers",
    ],
    [
      "CHECK FOR SQUARE",
      "Check both diagonals",
      "Match both lengths and check plumb.",
      "Tighten evenly to the specified torque.",
      "900 × 520 mm frame",
      "Outer diagonal   1039.4 mm",
    ],
    [
      "PANEL FITTING",
      "Fit the back and top",
      "Support the panels. Align the holes.",
      "Start each screw by hand.",
      "B02   /   4 mm clear panel",
      "B01   /   18 mm plywood",
    ],
    [
      "TOP FASTENERS",
      "Tighten in pairs",
      "Work from the center to the ends.",
      "Seat the washers without crushing the top.",
      "S001   /   M6 × 27",
      "8 screws in the top",
    ],
    [
      "FINAL CHECK",
      "Check all 40 screws",
      "Check the brackets and T-nuts. Verify",
      "the supports and anchors before loading.",
      "8 brackets   /   134 parts",
      "Check load capacity before use",
    ],
  ],
};
const V = (...args) => new T.Vector3(...args);
const X = V(1, 0, 0),
  Y = V(0, 1, 0),
  Z = V(0, 0, 1);
const clamp = (x) => Math.max(0, Math.min(1, x)),
  ramp = (x, a, b) => clamp((x - a) / (b - a));
const ease = (x, a, b) => {
  let v = ramp(x, a, b);
  return v * v * (3 - 2 * v);
};
const lerp = (a, b, u) => a + (b - a) * u;
const tau = 2 * Math.PI;
function solid(color, metalness = 0.1, roughness = 0.46) {
  return new T.MeshStandardMaterial({ color, metalness, roughness });
}
function allen(flat) {
  const key = new T.Group();
  const metal = solid(0x748999, 0.78, 0.24),
    rubber = solid(0x007e79, 0.2, 0.44),
    orange = solid(0xed974c, 0.18, 0.32);
  const size = (flat / Math.sqrt(3)) * 0.98;
  function rod(r, length, sides, mat, start, alongX = false) {
    const geo = new T.CylinderGeometry(r, r, length, sides, 1, false, Math.PI / 6);
    const obj = new T.Mesh(geo, mat);
    if (alongX) {
      obj.rotation.z = -Math.PI / 2;
      obj.position.set(start + length / 2, 0, 39);
    } else {
      obj.rotation.x = Math.PI / 2;
      obj.position.z = start + length / 2;
    }
    key.add(obj);
  }
  rod(size, 39, 6, metal, 0);
  rod(size, 32, 6, metal, 0, true);
  rod(size * 1.65, 23, 24, rubber, 8, true);
  rod(size * 1.68, 2.5, 24, orange, 26, true);
  const ball = new T.Mesh(new T.SphereGeometry(size, 16, 10), metal);
  ball.position.z = 39;
  key.add(ball);
  return key;
}
function axisOf(n) {
  if (n <= 8 || (n > 24 && n % 2 === 1)) return n <= 32 ? Z : V(0, 0, -1);
  if (n <= 16) return Y;
  if (n <= 24) return n % 2 === 0 ? X : V(-1, 0, 0);
  return (n - 26) % 4 === 0 ? Y : V(0, -1, 0);
}
window.setup = async ({ model, width, height }) => {
  const glb = await new GLTFLoader().parseAsync(
    Uint8Array.from(atob(model), (c) => c.charCodeAt(0)).buffer,
    "",
  );
  const canvas = document.createElement("canvas"),
    d = canvas.getContext("2d");
  canvas.width = width;
  canvas.height = height;
  const renderer = new T.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  const left = 600,
    viewWidth = 1920 - left;
  renderer.setSize(Math.round((width * viewWidth) / 1920), height);
  const scene = new T.Scene(),
    camera = new T.OrthographicCamera(-1, 1, 1, -1, 1, 14000);
  camera.up.set(0, 0, 1);
  const env = new T.PMREMGenerator(renderer);
  scene.environment = env.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.66;
  scene.add(new T.HemisphereLight(0xf6fcff, 0x8593a3, 0.88));
  for (const [x, y, z, color, power] of [
    [-2, -3, 4, 0xfff5e4, 1.08],
    [4, -1, 2, 0xe1f3ff, 0.91],
    [2, 4, 3, 0xf0feff, 0.85],
  ]) {
    const sun = new T.DirectionalLight(color, power);
    sun.position.set(x, y, z);
    scene.add(sun);
  }
  const parts = {},
    mat = {
      anodized: solid(0x9caeb9, 0.53, 0.36),
      oxide: solid(0x263a49, 0.68, 0.27),
      zinc: solid(0x84969d, 0.74, 0.34),
      bracket: solid(0x037d77, 0.52, 0.28),
      plywood: solid(0xc18a4b, 0.04, 0.63),
      polycarbonate: new T.MeshStandardMaterial({
        color: 0x36a19e,
        transparent: true,
        opacity: 0.33,
        roughness: 0.42,
        depthWrite: false,
      }),
    };
  const hot = solid(0xe98b31, 0.38, 0.32),
    edges = new T.LineBasicMaterial({ color: 0x264655, transparent: true, opacity: 0.31 });
  glb.scene.updateMatrixWorld(true);
  glb.scene.traverse((item) => {
    if (!item.isMesh) return;
    const id = item.name,
      geo = item.geometry
        .clone()
        .applyMatrix4(item.matrixWorld)
        .rotateX(Math.PI / 2)
        .scale(1000, 1000, 1000);
    geo.computeBoundingBox();
    const center = geo.boundingBox.getCenter(V());
    geo.translate(-center.x, -center.y, -center.z);
    const skin = mat[item.material.name] || mat.anodized;
    const obj = new T.Mesh(geo, skin);
    obj.add(new T.LineSegments(new T.EdgesGeometry(geo, 28), edges));
    const n = Number(id.slice(1));
    parts[id] = { id, obj, skin, center, n, type: id[0], axis: axisOf(n) };
    scene.add(obj);
  });
  if (
    Object.keys(parts).length !== 134 ||
    !parts.S022 ||
    !parts.J03 ||
    Math.abs(parts.P02.center.x - 885) > 0.01
  )
    throw Error("Use the unmodified examples/bench.json assembly.");
  const key6 = allen(6),
    key5 = allen(5);
  scene.add(key6, key5);
  const shadowTexture = document.createElement("canvas");
  shadowTexture.width = shadowTexture.height = 256;
  const sx = shadowTexture.getContext("2d"),
    rad = sx.createRadialGradient(128, 128, 0, 128, 128, 128);
  rad.addColorStop(0, "rgba(18,54,67,.36)");
  rad.addColorStop(0.56, "rgba(18,54,67,.18)");
  rad.addColorStop(1, "rgba(18,54,67,0)");
  sx.fillStyle = rad;
  sx.fillRect(0, 0, 256, 256);
  const tex = new T.CanvasTexture(shadowTexture);
  const shadows = [];
  for (const [x, y, w, h] of [
    [450, 260, 1450, 920],
    [15, 15, 180, 110],
    [885, 15, 180, 110],
    [15, 505, 180, 110],
    [885, 505, 180, 110],
  ]) {
    const o = new T.Mesh(
      new T.PlaneGeometry(w, h),
      new T.MeshBasicMaterial({
        map: tex,
        transparent: true,
        opacity: w > 200 ? 0.47 : 0.75,
        depthWrite: false,
      }),
    );
    o.position.set(x, y, -1);
    scene.add(o);
    shadows.push(o);
  }
  function cameraAt(pt, yaw, elevation, h) {
    const theta = (yaw * Math.PI) / 180,
      phi = (elevation * Math.PI) / 180;
    camera.position
      .copy(V(...pt))
      .addScaledVector(
        V(Math.cos(phi) * Math.sin(theta), -Math.cos(phi) * Math.cos(theta), Math.sin(phi)),
        6000,
      );
    camera.lookAt(...pt);
    camera.top = h / 2;
    camera.bottom = -h / 2;
    camera.right = ((h / 2) * viewWidth) / 1080;
    camera.left = -camera.right;
    camera.updateMatrixWorld();
    camera.updateProjectionMatrix();
  }
  function part(id, offset = V(), turn = 0, highlight = false) {
    const p = parts[id];
    p.obj.visible = true;
    p.obj.position.copy(p.center).add(offset);
    p.obj.quaternion.setFromAxisAngle(p.axis, turn * tau);
    p.obj.material = highlight ? hot : p.skin;
  }
  function setAll(test, offset = () => V()) {
    for (const p of Object.values(parts)) if (test(p)) part(p.id, offset(p));
  }
  function fast(n, distance, washerDistance, turn = 0, highlight = false) {
    const suffix = String(n).padStart(3, "0"),
      v = axisOf(n);
    part("S" + suffix, v.clone().multiplyScalar(distance), turn, highlight);
    part("W" + suffix, v.clone().multiplyScalar(washerDistance));
  }
  function drive(n, t, start, boltLen, threadLen, pitch, turnStart, turnEnd, key, head, bitDepth) {
    const startDistance = boltLen + (n === 22 ? 29 : 16),
      seat = 1 - ease(t, turnStart, turnEnd);
    const extra = (startDistance - threadLen) * (1 - ease(t, start + 0.1, turnStart)) + seat * threadLen;
    const turn = (seat * threadLen) / pitch;
    fast(n, extra, (n === 22 ? 24 : 13) * (1 - ease(t, start - 0.7, start)), turn);
    if (t >= turnStart - 0.78 && t < turnEnd + 0.54) {
      key.visible = true;
      key.position
        .copy(V(...head))
        .addScaledVector(
          axisOf(n),
          extra -
            bitDepth +
            124 * (1 - ease(t, turnStart - 0.78, turnStart - 0.03) + ease(t, turnEnd, turnEnd + 0.54)),
        );
      key.quaternion.setFromUnitVectors(Z, axisOf(n));
      key.rotateZ(turn * tau);
    }
  }
  function point(x, y, z) {
    const a = V(x, y, z).project(camera);
    return [left + (viewWidth * (1 + a.x)) / 2, 540 * (1 - a.y)];
  }
  const titleFont = '-apple-system, BlinkMacSystemFont, "PingFang SC", "Noto Sans CJK SC", sans-serif',
    mono = "Menlo, monospace";
  function text(s, x, y, size, weight, color, room = 501, font = titleFont, align = "left") {
    d.font = weight + " " + size + "px " + font;
    if (d.measureText(s).width > room)
      d.font = weight + " " + Math.floor((size * room) / d.measureText(s).width) + "px " + font;
    d.textAlign = align;
    d.fillStyle = color;
    d.fillText(s, x, y);
  }
  function line(start, end, color, w = 3, dash = []) {
    d.setLineDash(dash);
    d.strokeStyle = color;
    d.lineWidth = w;
    d.beginPath();
    d.moveTo(...start);
    d.lineTo(...end);
    d.stroke();
    d.setLineDash([]);
  }
  function circle(x, y, r, col) {
    d.fillStyle = col;
    d.beginPath();
    d.arc(x, y, r, 0, tau);
    d.fill();
  }
  function squareCheck(t) {
    const k = ease(t, 24.2, 25.1),
      j = ease(t, 25.1, 26);
    for (const [x, y, p, col] of [
      [0, 0, k, "#0f8c82"],
      [900, 0, j, "#c55916"],
    ]) {
      const a = point(x, y, 722),
        b = point(900 - x, 520 - y, 722);
      if (p > 0) {
        line(a, [lerp(a[0], b[0], p), lerp(a[1], b[1], p)], col, 5, [16, 10]);
        circle(...a, 9, col);
        if (p === 1) circle(...b, 9, col);
      }
    }
    if (j > 0.9) {
      d.fillStyle = "#0c3640";
      d.fillRect(1025, 482, 470, 82);
      text("D1 = D2 = 1039.4 mm", 1260, 535, 31, 600, "#ffffff", 434, mono, "center");
    }
  }
  function shot(t, i) {
    for (const p of Object.values(parts)) p.obj.visible = false;
    key5.visible = key6.visible = false;
    for (const s of shadows) s.visible = [0, 4, 7, 9].includes(i);
    const a = ramp(t, times[i], times[i + 1]);
    if (i === 0 || i === 9) {
      cameraAt([450, 260, 360], i === 0 ? 39 - 14 * a : 20 + 22 * a, 22 + 5 * a, 1250 - 43 * a);
      setAll(() => true);
    } else if (i === 1) {
      cameraAt([32 + 19 * a, 15, 704], -39 + 14 * a, 30 + 15 * a, 147);
      part("X03");
      part("N002", V(-355 * (1 - ease(t, 3.6, 4.86)), 0, 0), 0, true);
      part("N001", V(-114 * (1 - ease(t, 5.05, 6.29)), 0, 0), 0, true);
    } else if (i === 2) {
      cameraAt([450, 260, 356], 22 + 9 * a, 17, 1385 - 132 * a);
      const gap = 92 * (1 - ease(t, 7.3, 8.55));
      setAll(({ type, n }) => type === "X" || (type === "N" && n < 17));
      setAll(
        ({ type, n }) => type === "P" || (type === "N" && n >= 26 && n % 2 === 0),
        (p) => V((p.center.x < 450 ? -1 : 1) * gap, 0, 0),
      );
      for (let n = 17; n <= 24; n++)
        if (t > 8.46) fast(n, 83 * (1 - ease(t, 8.9, 10.14)) + 2, 31 * (1 - ease(t, 8.5, 9.54)));
    } else if (i === 3) {
      cameraAt([916 + 9 * (1 - a), 15, 702], 37 + 14 * a, 21 + 4 * a, 133 - 17 * a);
      part("X03");
      part("P02");
      part("N004");
      drive(22, t, 12.03, 45, 13, 1.25, 13.13, 14.99, key6, [910, 15, 705], 3.8);
    } else if (i === 4) {
      cameraAt([450, 260, 350], 45 - 11 * a, 25, 1450 - 240 * a);
      const gap = 122 * (1 - ease(t, 16.55, 18.1));
      setAll(
        ({ type, n }) =>
          "PX".includes(type) ||
          (type === "N" && (n <= 16 || n % 2 === 0)) ||
          ("SW".includes(type) && n >= 17 && n <= 24),
        (p) => V(0, (p.center.y < 260 ? -1 : 1) * gap, 0),
      );
      setAll(({ type, n }) => type === "Y" || (type === "N" && n > 24 && n % 2 === 1));
      if (t > 18.12)
        setAll(
          ({ type }) => type === "J",
          (p) =>
            V(0, (p.center.y < 260 ? 1 : -1) * 55, (p.center.z < 360 ? 1 : -1) * 55).multiplyScalar(
              1 - ease(t, 18.12, 19.65),
            ),
        );
    } else if (i === 5) {
      cameraAt([884, 55, 56], -124 - 10 * a, 29 + 8 * a, 157 - 42 * a);
      part("P02");
      part("Y02");
      part("N029");
      part("N030");
      const j = 1 - ease(t, 20.07, 20.98);
      part("J03", V(0, 43 * j, 43 * j));
      if (t > 20.98) {
        const w = 1 - ease(t, 20.98, 21.45);
        for (const [n, start, end] of [
          [29, 21.58, 22.49],
          [30, 22.86, 23.72],
        ]) {
          const feed = 1 - ease(t, start, end);
          const extra = 7.5 * feed + 20 * (1 - ease(t, start - 0.42, start));
          if (n === 29 || t > 22.43) fast(n, extra, 11 * w, 7.5 * feed);
          else part("W030", Y.clone().multiplyScalar(11 * w));
        }
      }
    } else if (i === 6) {
      cameraAt([450, 260, 360], 0, 89.99, 960);
      setAll(({ type, n }) => type !== "B" && (type === "N" || !("SW".includes(type) && n <= 16)));
    } else if (i === 7) {
      const rear = t < 29;
      cameraAt(
        [450, 260, 435],
        rear ? 148 - 9 * ramp(t, 27, 29) : 34 - 8 * ramp(t, 29, 31),
        rear ? 19 : 27,
        1420 - 75 * a,
      );
      setAll(({ type, n }) => type !== "B" && (type === "N" || !("SW".includes(type) && n <= 16)));
      part("B02", V(0, 210 * (1 - ease(t, 27.1, 28.32)), 0));
      if (t > 28.32)
        for (let n = 9; n <= 16; n++)
          fast(n, 43 * (1 - ease(t, 28.46, 28.99)), 19 * (1 - ease(t, 28.35, 28.7)));
      if (t >= 29) {
        part("B01", V(0, 199 * (1 - ease(t, 29, 30.05))));
        if (t > 30.08)
          for (let n = 1; n <= 8; n++) {
            let lag = [0.18, 0, 0.06, 0.21][(n - 1) % 4];
            fast(
              n,
              55 * (1 - ease(t, 30.25 + lag, 30.75 + lag)),
              20 * (1 - ease(t, 30.08 + lag, 30.46 + lag)),
            );
          }
      }
    } else if (i === 8) {
      cameraAt([60, 15, 754], -31 + 23 * a, 24 + 11 * a, 143 - 23 * a);
      setAll(({ type, id, n }) => ["X03", "P01", "N001", "B01", "Y03", "S021", "W021"].includes(id));
      drive(1, t, 31.92, 27, 7.5, 1, 32.82, 34.34, key5, [60, 15, 745.5], 2.83);
    }
    renderer.render(scene, camera);
  }
  function compose(t, i, lang) {
    const [step, heading, c1, c2, b1, b2] = labels[lang][i];
    const progress = t / 39;
    const bg = d.createLinearGradient(0, 0, 0, 1080);
    bg.addColorStop(0, "#f9fcfd");
    bg.addColorStop(1, "#dee8ed");
    d.fillStyle = bg;
    d.fillRect(0, 0, 1920, 1080);
    for (let u = left + 24; u < 1920; u += 38)
      for (let v = 21; v < 1080; v += 38) circle(u, v, 1.2, "#bcced51f");
    d.drawImage(renderer.domElement, left, 0, viewWidth, 1080);
    if (i === 6) squareCheck(t);
    const field = d.createLinearGradient(0, 0, 620, 1080);
    field.addColorStop(0, "#153e47");
    field.addColorStop(1, "#081f2d");
    d.fillStyle = field;
    d.fillRect(0, 0, left, 1080);
    const cyan = "#63e2be",
      white = "#f5fbfa";
    text("Alumi", 55, 96, 52, 700, white);
    text("E3030", 543, 88, 24, 500, "#bae3dd", 220, mono, "right");
    line([56, 146], [543, 146], "#53747a", 2);
    text(String(i + 1).padStart(2, "0"), 52, 342, 119, 700, cyan);
    text(step, 58, 408, 29, 600, cyan);
    text(heading, 55, 512, 55, 700, white, 495);
    text(c1, 57, 587, lang === "zh" ? 29 : 26, 400, "#d6e8ea", 492);
    text(c2, 57, 637, lang === "zh" ? 29 : 26, 400, "#d6e8ea", 492);
    line([56, 777], [543, 777], "#55767c", 2);
    text(b1, 57, 845, 30, 600, white, 492);
    text(b2, 57, 899, 26, 400, "#bcd1d6", 492);
    for (let j = 0; j < 10; j++) {
      d.fillStyle = j < i ? cyan : j === i ? "#ecac60" : "#3b5962";
      d.fillRect(56 + j * 50, 988, 39, 6);
    }
    d.fillStyle = "#20a685";
    d.fillRect(left, 1073, viewWidth * progress, 7);
    if (i > 0 && i < 9) {
      const remaining = times[i + 1] - t;
      const fade = Math.max(1 - ease(t, times[i], times[i] + 0.16), 1 - ease(remaining, 0, 0.13));
      d.fillStyle = "rgba(243,248,250," + fade * 0.86 + ")";
      d.fillRect(left, 0, viewWidth, 1073);
    }
    return canvas.toDataURL("image/jpeg", 0.955);
  }
  d.scale(width / 1920, height / 1080);
  window.frame = (t) => {
    const i = times.findLastIndex((s) => s <= t);
    shot(t, i);
    return [compose(t, i, "zh"), compose(t, i, "en")];
  };
  return times.at(-1);
};
