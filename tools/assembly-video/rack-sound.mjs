// Short, synthesized workshop sounds. No external recordings.
import { writeFileSync } from "node:fs";
export function sound(file, duration, compare = false) {
  const sr = 48000,
    frames = duration * sr,
    data = new Float32Array(frames);
  let seed = 24171;
  const random = () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296) * 2 - 1;
  function event(t, d, fn) {
    const base = Math.round(t * sr);
    for (let i = 0; i < Math.round(d * sr) && base + i < frames; i++)
      data[base + i] += fn(i / sr, i / (sr * d));
  }
  const sine = (f, t) => Math.sin(2 * Math.PI * f * t);
  function click(t, a = 0.24, f = 980) {
    event(
      t,
      0.29,
      (s, u) =>
        a *
        (0.6 * random() * Math.exp(-s * 500) +
          0.46 * sine(f, s) * Math.exp(-s * 58) +
          0.23 * sine(f * 2.23, s) * Math.exp(-s * 30) +
          0.5 * sine(f * 0.18, s) * Math.exp(-s * 47)),
    );
  }
  function slide(t, d, a = 0.08) {
    let prev = 0;
    event(t, d, (s, u) => {
      prev = 0.83 * prev + 0.17 * random();
      return a * prev * Math.sin(Math.PI * u) ** 2;
    });
  }
  function drive(t, d, count) {
    slide(t, d, 0.105);
    for (let i = 0; i < count; i++) click(t + (d * i) / count, 0.038, 1050 + random() * 110);
    click(t + d, 0.22, 1270);
  }
  if (compare) {
    for (const t of [0.05, 1.87, 4.55, 7.55, 11.4, 13.18, 16.85]) {
      for (const [delay, f] of [
        [0, 440],
        [0.12, 660],
      ])
        event(t + delay, 0.85, (s, u) => 0.055 * (1 - Math.exp(-100 * s)) * Math.exp(-5 * s) * sine(f, s));
    }
    for (const t of [4.6, 8.35, 13.2, 14.9]) slide(t, 1.36, 0.08);
  } else {
    // Two-note cue, nut travel, driver engagement and seated fasteners.
    for (const [t, f] of [
      [0.1, 440],
      [0.26, 660],
      [35.23, 440],
      [35.39, 660],
      [35.55, 880],
    ])
      event(t, 1.35, (s, u) => 0.065 * (1 - Math.exp(-120 * s)) * Math.exp(-4 * s) * sine(f, s));
    for (const t of [3, 7, 11, 16, 20, 24, 27, 31, 35]) slide(t - 0.14, 0.38, 0.08);
    slide(3.54, 2, 0.23);
    click(6.1, 0.32, 480);
    for (let t of [7.85, 8.34, 13.22, 15.05, 18.45, 18.84, 19.23]) click(t, 0.16, 1160);
    slide(11.8, 1.3, 0.14);
    slide(13.5, 1.3, 0.12);
    slide(20.45, 1.7, 0.16);
    click(23.65, 0.29, 320);
    click(25.65, 0.25, 320);
    for (let k = 0; k < 9; k++) {
      click(28.2 + k * 0.27, 0.11, 310 + k * 13);
      slide(31.02 + k * 0.29, 0.86, 0.094);
    }
    click(35.52, 0.17, 780);
    click(36.18, 0.15, 920);
  }
  const bytes = Buffer.alloc(44 + frames * 2);
  bytes.write("RIFF");
  bytes.writeUInt32LE(bytes.length - 8, 4);
  bytes.write("WAVEfmt ", 8);
  bytes.writeUInt32LE(16, 16);
  bytes.writeUInt16LE(1, 20);
  bytes.writeUInt16LE(1, 22);
  bytes.writeUInt32LE(sr, 24);
  bytes.writeUInt32LE(sr * 2, 28);
  bytes.writeUInt16LE(2, 32);
  bytes.writeUInt16LE(16, 34);
  bytes.write("data", 36);
  bytes.writeUInt32LE(frames * 2, 40);
  for (let i = 0; i < frames; i++)
    bytes.writeInt16LE(Math.round(30000 * Math.tanh(1.6 * data[i])), 44 + i * 2);
  writeFileSync(file, bytes);
}
