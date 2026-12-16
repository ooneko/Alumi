import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

// Shot boundaries in seconds. The camera and all part placements use CAD coordinates in mm.
const times = [0, 3, 7, 11, 16, 20, 24, 27, 31, 35, 39];
const labels = {
  zh: [
    [
      "九层储物架",
      "9 层，18 个箱位",
      "整架用 2020 铝型材。",
      "层板与横梁齐平，可单独取下。",
      "710 × 280 × 2400 mm",
      "示意方案   /   必须墙固",
    ],
    [
      "拼装骨架",
      "先把框架搭好",
      "上下共 10 道框，顶框不铺板。",
      "先锁侧梁半圆头，再装穿柱杯头。",
      "44 根型材   /   4 个脚垫",
      "临时支稳，校方后紧固",
    ],
    [
      "防倾倒",
      "先做四点墙固",
      "两根后柱各设中、上两处。",
      "墙固验收前保持临时支撑。",
      "标记仅示意连接区域",
      "安装方须按墙体确认锚固",
    ],
    [
      "后装层板托",
      "从槽口装进去",
      "从架内侧将托面向上倾。",
      "插入卡头，再向下转平。",
      "约 40°   /   V 槽喉宽 6.25 mm",
      "先用实物试装，检查卡合",
    ],
    [
      "托件定位",
      "前后各装三只",
      "沿横梁从左端量，前后对齐。",
      "确认每个靠脚贴住梁面。",
      "80   /   335   /   590 mm",
      "每层 6 只   /   整架 54 只",
    ],
    [
      "安装层板",
      "从正面送入",
      "层板略高于梁顶，水平推进。",
      "对准六个托面，轻轻放下。",
      "668 × 236 × 12 mm",
      "左右各留 1 mm，前后各留 2 mm",
    ],
    [
      "检查齐平",
      "直接搁放，不打孔",
      "托面比梁顶低 12 mm。",
      "板面与梁顶齐平，无板底螺钉。",
      "12 mm 桦木多层板",
      "试装复核防滑移与抗抬升",
    ],
    [
      "逐层复核",
      "顶框留空",
      "装好九块层板，逐层查松动。",
      "复核层板托、梁端、四处墙固。",
      "层间距 262 mm",
      "每格净高 242 mm",
    ],
    [
      "存放示意",
      "低处先放，重物放低",
      "确认墙固和承载后再放箱。",
      "切勿攀爬或推拉未固定的架体。",
      "每层 2 箱   /   共 18 箱",
      "仅示意容量，不代表额定承重",
    ],
    [
      "选装件",
      "右侧留空再挂钩",
      "单格洞洞板和挂钩可选装。",
      "背部双 X 也不能替代墙固。",
      "含挂钩总宽 734.5 mm",
      "720 mm 净宽内请勿装外伸挂钩",
    ],
  ],
  en: [
    [
      "STORAGE RACK",
      "Nine shelves, 18 boxes",
      "The rack uses 20 mm square profiles.",
      "Each flush shelf lifts out on its own.",
      "710 × 280 × 2400 mm",
      "Wall anchors required",
    ],
    [
      "FRAME",
      "Build the frame first",
      "Tighten side rail button heads first.",
      "Then fit the cap screws across the posts.",
      "44 extrusions   /   4 foot pads",
      "Brace the frame and check square",
    ],
    [
      "TIP PREVENTION",
      "Anchor at four points",
      "Secure both rear posts at mid height",
      "and near the top. Keep braces in place.",
      "Markers show approximate areas",
      "Verify anchors for the actual wall",
    ],
    [
      "SHELF SUPPORT",
      "Tilt, insert, rotate",
      "Tilt the support up from inside the rack.",
      "Insert the hook and rotate it down.",
      "About 40°   /   6.25 mm throat",
      "Test the fit on your extrusion",
    ],
    [
      "SUPPORT SPACING",
      "Three per rail",
      "Measure from the left end of each rail.",
      "Seat each heel against the rail.",
      "80   /   335   /   590 mm",
      "6 per shelf   /   54 in total",
    ],
    [
      "SHELF INSTALLATION",
      "Slide the shelf in",
      "Clear the front rail and slide the shelf",
      "in flat. Lower it onto all six supports.",
      "668 × 236 × 12 mm",
      "1 mm per side, 2 mm front and back",
    ],
    [
      "CHECK THE FIT",
      "No holes or screws",
      "The ledge sits 12 mm below the rail top.",
      "The shelf rests flush with the rail.",
      "12 mm birch plywood",
      "Check for sliding and lift",
    ],
    [
      "FINAL INSPECTION",
      "Leave the top open",
      "Check all nine shelves, the supports,",
      "the joints and the four wall anchors.",
      "262 mm pitch",
      "242 mm clear opening",
    ],
    [
      "STORAGE LAYOUT",
      "Fill from the bottom",
      "Verify anchors and capacity first.",
      "Keep heavy loads low. Never climb.",
      "Two boxes per shelf",
      "Layout only. No load rating.",
    ],
    [
      "OPTIONAL ACCESSORIES",
      "Allow side clearance",
      "The hooks need open space on the right.",
      "Cross straps cannot replace wall anchors.",
      "734.5 mm wide with hooks",
      "Too wide for a 720 mm recess",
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

window.setup = async ({ model, sample, width, height }) => {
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
      Aluminium: solid(0x9caeb9, 0.53, 0.36),
      Spring: solid(0xe78330, 0.44),
      Cap: solid(0x125868, 0.43),
      Button: solid(0x394f83, 0.44),
      Pad: solid(0x263a49, 0.3, 0.32),
      SlotSeat: solid(0xf26b26, 0.34, 0.41),
      Birch: solid(0xc38e52, 0.02, 0.58),
      Kraft: solid(0xbb8047),
      PaperTape: solid(0xe0b077),
      Label: solid(0xfaf3df),
      Print: solid(0x3a4b4a),
      Ivory: solid(0xe5e4d9),
      Amber: solid(0xf37113),
      BraceInner: solid(0x98563d),
      BraceOuter: solid(0xf5773f),
    };
  const edges = new T.LineBasicMaterial({ color: 0x193645, transparent: true, opacity: 0.28 });
  function insert(model, prefix) {
    model.scene.updateMatrixWorld(true);
    model.scene.traverse((item) => {
      if (!item.isMesh) return;
      const id = prefix + item.name,
        geo = item.geometry
          .clone()
          .applyMatrix4(item.matrixWorld)
          .rotateX(Math.PI / 2)
          .scale(1000, 1000, 1000);
      geo.computeBoundingBox();
      const center = geo.boundingBox.getCenter(V());
      geo.translate(-center.x, -center.y, -center.z);
      const skin = mat[item.material.name] || mat.Aluminium;
      const obj = new T.Mesh(geo, skin);
      if (!id.startsWith("Panel_")) obj.add(new T.LineSegments(new T.EdgesGeometry(geo, 28), edges));
      const [type, level] = id.split("_");
      parts[id] = { id, obj, skin, center, n: Number(level), type };
      scene.add(obj);
    });
  }
  insert(glb, "");
  const closeup = await new GLTFLoader().parseAsync(
    Uint8Array.from(atob(sample), (c) => c.charCodeAt(0)).buffer,
    "",
  );
  insert(closeup, "Sample_");
  if (Object.keys(parts).length !== 416 || !parts.CapX_10_LF || !parts.Seat_05_FC || !parts.Sample_Seat)
    throw Error("Use the AR-710-T1 model");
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
    [355, 140, 1200, 560],
    [10, 10, 160, 90],
    [700, 10, 160, 90],
    [10, 270, 160, 90],
    [700, 270, 160, 90],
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
  function part(id, offset = V()) {
    const p = parts[id];
    p.obj.visible = true;
    p.obj.position.copy(p.center).add(offset);
    p.obj.quaternion.identity();
    p.obj.material = p.skin;
  }
  const all = (test, shift = () => V()) => {
    for (const p of Object.values(parts)) if (test(p)) part(p.id, shift(p));
  };
  function mount(id, pivot, side, u) {
    const p = parts[id],
      angle = (side * (1 - ease(u, 0.5, 0.96)) * 40 * Math.PI) / 180;
    part(id);
    p.obj.position
      .sub(pivot)
      .applyAxisAngle(X, angle)
      .add(pivot)
      .addScaledVector(Y, side * 12 * (1 - ease(u, 0.06, 0.49)));
    p.obj.quaternion.setFromAxisAngle(X, angle);
  }
  const isRail = (p) => ["Post", "Beam", "Side", "Pad"].includes(p.type);
  const isFrame = (p) => isRail(p) || ["ClipY", "ButtonY", "CapX"].includes(p.type);
  const isShelf = (p) => p.type === "Seat" || p.type === "Deck";
  const isBox = (p) => p.type.startsWith("Carton");
  const frame = () => all(isFrame);
  function shelfLayer(k) {
    const num = String(k).padStart(2, "0");
    return "Deck_" + num;
  }
  function shot(t, i) {
    for (const p of Object.values(parts)) p.obj.visible = false;
    for (const s of shadows) s.visible = [0, 1, 2, 7, 8, 9].includes(i);
    const a = ramp(t, times[i], times[i + 1]);
    if (i === 0) {
      cameraAt([355, 140, 1190], 34 - 21 * a, 10, 2720 - 70 * a);
      all((p) => isFrame(p) || isShelf(p) || isBox(p));
    } else if (i === 1) {
      cameraAt([355, 140, 1200], 29 + 12 * a, 12, 2910 - 210 * a);
      const spread = 1 - ease(t, 3.54, 6.1);
      // Only show installed fasteners once the frame has closed.
      all(spread ? isRail : isFrame, (p) =>
        V(
          (p.center.x < 355 ? -1 : 1) * (p.type === "Beam" ? 0 : 256) * spread,
          (p.center.y < 140 ? -1 : 1) * (p.type === "Side" ? 0 : 245) * spread,
          0,
        ),
      );
    } else if (i === 2) {
      cameraAt([355, 140, 1200], 162 + 18 * a, 6 * (1 - a), 2750);
      frame();
    } else if (i === 3 || i === 6) {
      const insert = i === 3;
      cameraAt(
        [9, insert ? 8 : 5, insert ? 4 : 3],
        insert ? 102 - 12 * a : 90 + 15 * a,
        insert ? 11 - 11 * a : 11 * a,
        insert ? 59 - 7 * a : 55,
      );
      part("Sample_Beam");
      mount("Sample_Seat", V(0, 0, 0), 1, insert ? ramp(t, 11.42, 15.2) : 1);
      if (!insert) part("Sample_Deck", V(0, 0, 14 * (1 - ease(t, 24.33, 25.65))));
    } else if (i === 4 || i === 5) {
      const select = (p) => p.n === 5;
      cameraAt(
        [355, 140 - (i === 5 ? 74 * (1 - ease(t, 20, 22.53)) : 0), 1080],
        i === 4 ? 17 - 17 * a : -8 - 11 * a,
        i === 4 ? 41 + 18 * a : 51 - 25 * a,
        i === 4 ? 740 - 72 * a : 895 - 175 * a,
      );
      all((p) => select(p) && isRail(p));
      for (const p of Object.values(parts))
        if (p.type === "Seat" && select(p)) {
          const side = p.center.y < 140 ? 1 : -1;
          const offset = p.center.x < 200 ? 0 : p.center.x < 500 ? 0.39 : 0.78;
          mount(
            p.id,
            V(p.center.x, side === 1 ? 20 : 260, 1080),
            side,
            i === 4 ? ramp(t, 16.27 + offset, 18.53 + offset) : 1,
          );
        }
      if (i === 5) part("Deck_05", V(0, -296 * (1 - ease(t, 20.22, 22.24)), 41 * (1 - ease(t, 22.4, 23.65))));
    } else if (i === 7) {
      cameraAt([355, 140, 1200], 30 - 12 * a, 10, 2740);
      frame();
      all((p) => p.type === "Seat");
      for (let k = 1; k <= 9; k++) {
        const u = ease(t, 27.15 + (k - 1) * 0.27, 28.2 + (k - 1) * 0.27);
        if (u > 0) part(shelfLayer(k), V(0, -260 * (1 - ease(u, 0, 0.6)), 35 * (1 - ease(u, 0.64, 1))));
      }
    } else if (i === 8) {
      cameraAt([355, 126, 1190], 21 + 14 * a, 8, 2780);
      all((p) => isShelf(p) || isFrame(p));
      for (const p of Object.values(parts))
        if (isBox(p)) {
          const u = ease(t, 31.02 + (p.n - 1) * 0.29, 32.0 + (p.n - 1) * 0.29);
          if (u > 0) part(p.id, V(0, -335 * (1 - u), 0));
        }
    } else {
      cameraAt([355, 132, 1190], 30 + 39 * ease(a, 0, 0.9), 9, 2730);
      all((p) => isFrame(p) || isShelf(p) || isBox(p) || p.type === "Br");
      if (a > 0.12) all((p) => p.type === "Panel");
      if (a > 0.28) all((p) => p.type === "Hook");
    }
    renderer.render(scene, camera);
  }
  function overlay(t, i, lang) {
    if (i === 2) {
      for (const x of [10, 700])
        for (const z of [1342, 2390]) {
          const [u, v] = point(x, 270, z);
          const grow = ease(t, 7.32 + (z > 2000 ? 0.5 : 0), 7.9 + (z > 2000 ? 0.5 : 0));
          circle(u, v, grow * 22, "#ff8b2544");
          circle(u, v, grow * 13, "#ec7022");
          circle(u, v, grow * 6, "white");
        }
      if (t > 8.42) {
        const [u, v] = point(10, 270, 1342);
        line([u + 18, v], [u + 133, v], "#c66213", 3);
        text(lang === "zh" ? "墙固区 × 4" : "4 anchors", u + 146, v + 9, 25, 660, "#9c450c", 158);
      }
    }
    if (i === 4 && t > 19.1) {
      for (const x of [100, 355, 610]) {
        const [u, v] = point(x, 20, 1080);
        line([u, v + 25], [u, v + 68], "#0f6770", 2);
        text(x - 20 + " mm", u, v + 108, 28, 600, "#13394b", 155, mono, "center");
      }
    }
    if (i === 6 && t > 25.8) {
      const a = point(12, -20, 10.4),
        b = point(12, 30, 10.4);
      line(a, b, "#005e5a", 4, [16, 6]);
      text(lang === "zh" ? "齐平" : "FLUSH", a[0] + 50, a[1] - 24, 29, 650, "#005e5a");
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
    overlay(t, i, lang);
    const field = d.createLinearGradient(0, 0, 620, 1080);
    field.addColorStop(0, "#153e47");
    field.addColorStop(1, "#081f2d");
    d.fillStyle = field;
    d.fillRect(0, 0, left, 1080);
    const cyan = "#63e2be",
      white = "#f5fbfa";
    text("Alumi", 55, 96, 52, 700, white);
    text("2020", 543, 88, 24, 500, "#bae3dd", 220, mono, "right");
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
