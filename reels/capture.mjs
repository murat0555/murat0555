import puppeteer from "puppeteer";
import http from "http";
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";
import { spawn } from "child_process";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = __dirname;
const FRAMES = path.join(ROOT, "frames");
const OUT = path.join(ROOT, "sahin_bilisim_reels.mp4");
const FPS = 30;
const W = 1080;
const H = 1920;

fs.rmSync(FRAMES, { recursive: true, force: true });
fs.mkdirSync(FRAMES, { recursive: true });

function contentType(file) {
  if (file.endsWith(".html")) return "text/html; charset=utf-8";
  if (file.endsWith(".css")) return "text/css";
  if (file.endsWith(".js")) return "application/javascript";
  if (file.endsWith(".jpg") || file.endsWith(".jpeg")) return "image/jpeg";
  if (file.endsWith(".png")) return "image/png";
  if (file.endsWith(".ttf")) return "font/ttf";
  return "application/octet-stream";
}

const server = http.createServer((req, res) => {
  const urlPath = decodeURIComponent((req.url || "/").split("?")[0]);
  const safe = path.normalize(urlPath).replace(/^(\.\.[/\\])+/, "");
  const filePath = path.join(ROOT, safe === "/" ? "index.html" : safe);
  if (!filePath.startsWith(ROOT)) {
    res.writeHead(403);
    res.end("Forbidden");
    return;
  }
  fs.readFile(filePath, (err, data) => {
    if (err) {
      res.writeHead(404);
      res.end("Not found");
      return;
    }
    res.writeHead(200, { "Content-Type": contentType(filePath) });
    res.end(data);
  });
});

await new Promise((resolve) => server.listen(8765, "127.0.0.1", resolve));
console.log("Server on http://127.0.0.1:8765");

const browser = await puppeteer.launch({
  headless: "new",
  executablePath: "/usr/bin/google-chrome",
  args: [
    `--window-size=${W},${H}`,
    "--force-device-scale-factor=1",
    "--hide-scrollbars",
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--font-render-hinting=none",
  ],
  defaultViewport: { width: W, height: H, deviceScaleFactor: 1 },
});

const page = await browser.newPage();
await page.evaluateOnNewDocument(() => {
  window.__CAPTURE__ = true;
});
await page.goto("http://127.0.0.1:8765/index.html", {
  waitUntil: "networkidle0",
  timeout: 120000,
});
await page.waitForFunction(
  () => document.documentElement.getAttribute("data-ready") === "1",
  { timeout: 120000 }
);

const durationMs = await page.evaluate(() => window.__REELS_DURATION_MS);
const holdMs = 500;
const totalFrames = Math.ceil(((durationMs + holdMs) / 1000) * FPS);
console.log(`Duration ${durationMs}ms → ${totalFrames} frames @ ${FPS}fps`);

for (let i = 0; i < totalFrames; i++) {
  const t = (i * 1000) / FPS;
  await page.evaluate((ms) => window.__seek(ms), t);
  // allow layout/paint
  await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
  const file = path.join(FRAMES, `frame_${String(i).padStart(5, "0")}.jpg`);
  await page.screenshot({ path: file, type: "jpeg", quality: 92 });
  if (i % 60 === 0 || i === totalFrames - 1) {
    console.log(`Captured ${i + 1}/${totalFrames}`);
  }
}

console.log("Frames done");
await browser.close();
server.close();

const seconds = totalFrames / FPS;
const audio = path.join(ROOT, "bed.wav");

await new Promise((resolve, reject) => {
  const fadeOutStart = Math.max(0.5, seconds - 1.5).toFixed(2);
  const p = spawn(
    "ffmpeg",
    [
      "-y",
      "-f", "lavfi",
      "-i", "sine=frequency=98:sample_rate=44100",
      "-f", "lavfi",
      "-i", "sine=frequency=147:sample_rate=44100",
      "-f", "lavfi",
      "-i", "sine=frequency=196:sample_rate=44100",
      "-f", "lavfi",
      "-i", "anoisesrc=color=pink:amplitude=0.012:sample_rate=44100",
      "-filter_complex",
      `[0]volume=0.04[a];[1]volume=0.028[b];[2]volume=0.018[c];[3]volume=0.4[d];[a][b][c][d]amix=inputs=4:duration=longest,lowpass=f=1800,afade=t=in:st=0:d=1.1,afade=t=out:st=${fadeOutStart}:d=1.4`,
      "-t",
      seconds.toFixed(2),
      audio,
    ],
    { stdio: "inherit" }
  );
  p.on("exit", (code) => (code === 0 ? resolve() : reject(new Error("audio failed"))));
});

await new Promise((resolve, reject) => {
  const p = spawn(
    "ffmpeg",
    [
      "-y",
      "-framerate", String(FPS),
      "-i", path.join(FRAMES, "frame_%05d.jpg"),
      "-i", audio,
      "-c:v", "libx264",
      "-pix_fmt", "yuv420p",
      "-profile:v", "high",
      "-level", "4.1",
      "-crf", "17",
      "-preset", "medium",
      "-movflags", "+faststart",
      "-c:a", "aac",
      "-b:a", "160k",
      "-shortest",
      OUT,
    ],
    { stdio: "inherit" }
  );
  p.on("exit", (code) => (code === 0 ? resolve() : reject(new Error("encode failed"))));
});

console.log("Wrote", OUT);
