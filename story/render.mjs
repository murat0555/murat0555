import { createServer } from "node:http";
import { readFile, mkdir, rm, writeFile } from "node:fs/promises";
import { createReadStream, existsSync } from "node:fs";
import { dirname, extname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { spawn } from "node:child_process";
import puppeteer from "puppeteer-core";

const __dirname = dirname(fileURLToPath(import.meta.url));
const root = resolve(__dirname, "..");
const framesDir = join(__dirname, ".frames");
const outDir = join(root, "dist");
const outMp4 = join(outDir, "regaip-kandili-story.mp4");
const outGif = join(outDir, "regaip-kandili-story.gif");

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".png": "image/png",
  ".css": "text/css",
  ".js": "text/javascript",
  ".mjs": "text/javascript",
};

function contentType(filePath) {
  return MIME[extname(filePath).toLowerCase()] || "application/octet-stream";
}

async function startStaticServer() {
  const server = createServer(async (req, res) => {
    try {
      const urlPath = decodeURIComponent((req.url || "/").split("?")[0]);
      const safe = urlPath === "/" ? "/story/index.html" : urlPath;
      const filePath = resolve(root, "." + safe);
      if (!filePath.startsWith(root) || !existsSync(filePath)) {
        res.writeHead(404);
        res.end("Not found");
        return;
      }
      res.writeHead(200, { "Content-Type": contentType(filePath) });
      createReadStream(filePath).pipe(res);
    } catch (err) {
      res.writeHead(500);
      res.end(String(err));
    }
  });

  await new Promise((resolvePromise) => server.listen(0, "127.0.0.1", resolvePromise));
  const { port } = server.address();
  return { server, port };
}

function run(cmd, args) {
  return new Promise((resolvePromise, reject) => {
    const child = spawn(cmd, args, { stdio: "inherit" });
    child.on("error", reject);
    child.on("exit", (code) => {
      if (code === 0) resolvePromise();
      else reject(new Error(`${cmd} exited with ${code}`));
    });
  });
}

async function main() {
  const fps = 30;
  const durationSec = 10;
  const totalFrames = fps * durationSec;
  const width = 1080;
  const height = 1920;

  await rm(framesDir, { recursive: true, force: true });
  await mkdir(framesDir, { recursive: true });
  await mkdir(outDir, { recursive: true });

  const { server, port } = await startStaticServer();
  const url = `http://127.0.0.1:${port}/story/index.html?render=1`;

  const browser = await puppeteer.launch({
    executablePath: "/usr/bin/google-chrome-stable",
    headless: "new",
    args: [
      "--no-sandbox",
      "--disable-dev-shm-usage",
      "--font-render-hinting=none",
      `--window-size=${width},${height}`,
    ],
    defaultViewport: { width, height, deviceScaleFactor: 1 },
  });

  try {
    const page = await browser.newPage();
    await page.goto(url, { waitUntil: "networkidle0", timeout: 60000 });
    await page.evaluateHandle("document.fonts.ready");
    await new Promise((r) => setTimeout(r, 500));

    // Deterministic scrub: pause every CSS/WAAPI animation and seek by frame time.
    await page.evaluate(() => {
      const freeze = (root) => {
        root.getAnimations({ subtree: true }).forEach((a) => {
          try {
            a.pause();
          } catch (_) {}
        });
      };
      freeze(document);
      // Pseudo-element animations live on the element too via getAnimations(subtree)
    });

    for (let i = 0; i < totalFrames; i++) {
      const timeMs = (i / fps) * 1000;
      await page.evaluate((t) => {
        document.getAnimations({ subtree: true }).forEach((a) => {
          try {
            a.currentTime = t;
            a.pause();
          } catch (_) {}
        });
      }, timeMs);

      const file = join(framesDir, `frame-${String(i).padStart(4, "0")}.png`);
      await page.screenshot({ path: file, type: "png" });
      if (i % 30 === 0) console.log(`Captured frame ${i}/${totalFrames}`);
    }
  } finally {
    await browser.close();
    server.close();
  }

  console.log("Encoding MP4...");
  await run("ffmpeg", [
    "-y",
    "-framerate", String(fps),
    "-i", join(framesDir, "frame-%04d.png"),
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-crf", "18",
    "-preset", "medium",
    "-movflags", "+faststart",
    "-vf", "scale=1080:1920",
    outMp4,
  ]);

  console.log("Encoding preview GIF...");
  await run("ffmpeg", [
    "-y",
    "-i", outMp4,
    "-vf", "fps=12,scale=540:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer",
    "-loop", "0",
    outGif,
  ]);

  // Keep a still poster frame near the end of the intro
  const posterSrc = join(framesDir, "frame-0270.png");
  const posterDst = join(outDir, "regaip-kandili-poster.jpg");
  await run("ffmpeg", ["-y", "-i", posterSrc, "-q:v", "2", posterDst]);

  await writeFile(
    join(outDir, "README.txt"),
    [
      "Şahin Bilişim — Regaip Kandili Instagram Story",
      "",
      "regaip-kandili-story.mp4  → Instagram Story olarak yükleyin (1080x1920, ~10 sn)",
      "regaip-kandili-story.gif  → Önizleme / WhatsApp paylaşımı",
      "regaip-kandili-poster.jpg → Kapak karesi",
      "",
    ].join("\n")
  );

  await rm(framesDir, { recursive: true, force: true });
  console.log(`Done:\n  ${outMp4}\n  ${outGif}\n  ${posterDst}`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
