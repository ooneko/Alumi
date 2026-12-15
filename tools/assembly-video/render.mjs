import { chromium } from "playwright-core";
import { build } from "esbuild";
import { join, resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { readFileSync, writeFileSync, mkdirSync, unlinkSync } from "node:fs";
import { spawn } from "node:child_process";
import { once } from "node:events";
import { sound } from "./sound.mjs";

const base = dirname(fileURLToPath(import.meta.url));
const source = resolve(process.argv[2] || "build/bench/model.glb");
const out = resolve(process.argv[3] || "build/movie");
const times = process.argv.slice(4).map(Number);
mkdirSync(out, { recursive: true });
const fps = 24,
  width = 1920,
  height = 1080;
const bundle = await build({
  entryPoints: [join(base, "scene.js")],
  bundle: true,
  write: false,
  format: "iife",
  platform: "browser",
  target: "es2021",
});
const browser = await chromium.launch({
  channel: "chrome",
  headless: true,
  args: ["--enable-unsafe-swiftshader", "--disable-background-timer-throttling"],
});
const jobs = [];
try {
  const page = await browser.newPage({ viewport: { width, height } });
  page.on("pageerror", console.error);
  await page.setContent('<!doctype html><html><meta charset="utf-8"><title>Alumi</title></html>');
  await page.addScriptTag({ content: bundle.outputFiles[0].text });
  const seconds = await page.evaluate((arg) => window.setup(arg), {
    model: readFileSync(source).toString("base64"),
    width,
    height,
  });
  const wav = join(out, "assembly-audio.wav");
  const languages = ["zh", "en"];
  if (!times.length) {
    sound(wav, seconds);
    for (const lang of languages) {
      const proc = spawn(
        "ffmpeg",
        [
          "-y",
          "-loglevel",
          "error",
          "-f",
          "image2pipe",
          "-framerate",
          String(fps),
          "-c:v",
          "mjpeg",
          "-i",
          "pipe:0",
          "-i",
          wav,
          "-c:v",
          "libx264",
          "-crf",
          "16",
          "-preset",
          "veryfast",
          "-threads",
          "3",
          "-pix_fmt",
          "yuv420p",
          "-movflags",
          "+faststart",
          "-c:a",
          "aac",
          "-b:a",
          "160k",
          "-metadata",
          "title=Alumi | Workbench assembly",
          "-shortest",
          join(out, "alumi-assembly-" + lang + ".mp4"),
        ],
        { stdio: ["pipe", "ignore", "inherit"] },
      );
      jobs.push({ proc, exit: once(proc, "close") });
    }
  }
  const schedule = times.length ? times : Array.from({ length: seconds * fps }, (_, i) => i / fps);
  const start = Date.now();
  for (let i = 0; i < schedule.length; i++) {
    const t = schedule[i];
    const frames = await page.evaluate((t) => window.frame(t), t);
    for (let j = 0; j < 2; j++) {
      const raw = Buffer.from(frames[j].split(",")[1], "base64");
      if (times.length) writeFileSync(join(out, languages[j] + t + ".jpg"), raw);
      else if (!jobs[j].proc.stdin.write(raw)) await once(jobs[j].proc.stdin, "drain");
    }
    if (i % 48 === 0) console.log(i, schedule.length, Math.round((Date.now() - start) * 0.001) + "s");
  }
  for (const job of jobs) job.proc.stdin.end();
  for (const job of jobs) {
    const [code] = await job.exit;
    if (code) throw new Error("ffmpeg: " + code);
  }
  if (!times.length) unlinkSync(wav);
} finally {
  for (const { proc } of jobs) if (proc.exitCode === null) proc.kill();
  await browser.close();
}
