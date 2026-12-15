// Short, synthesized workshop sounds. No external recordings.
import { writeFileSync } from "node:fs";
export function sound(file, duration) {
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
  for (const t of [3.78, 5.22]) {
    slide(t, 1.05);
    click(t + 1.05, 0.17, 1280);
  }
  click(8.55, 0.25, 510);
  click(9.54, 0.21);
  click(10.14, 0.17);
  click(12.03, 0.2);
  slide(12.08, 0.86);
  click(13.09, 0.22, 1250);
  drive(13.13, 1.86, 24);
  slide(16.65, 1.38, 0.17);
  click(18.1, 0.39, 440);
  click(18.2, 0.17, 690);
  click(20.98, 0.26, 740);
  click(21.45);
  drive(21.58, 0.91, 12);
  drive(22.86, 0.86, 9);
  click(26.46, 0.22, 750);
  for (const t of [28.32, 30.05]) {
    slide(t - 0.8, 0.7, 0.13);
    click(t, 0.32, 350);
    click(t + 0.18, 0.13, 730);
  }
  click(31.92);
  slide(32.07, 0.66);
  drive(32.82, 1.52, 16);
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
