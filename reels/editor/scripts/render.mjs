// Renderiza uno o varios reels: node scripts/render.mjs <public_dir> <out_dir> plan1.json [plan2.json ...]
import {bundle} from '@remotion/bundler';
import {renderMedia, selectComposition} from '@remotion/renderer';
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const [publicDir, outDir, ...plans] = process.argv.slice(2);
const CHROME = process.env.REMOTION_CHROME || '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const MAX_MB = 29;
const MAX_KBPS = 16000; // de sobra para 1080x1920; en vídeos cortos evita archivos enormes

fs.mkdirSync(outDir, {recursive: true});
const serveUrl = await bundle({
  entryPoint: path.join(__dirname, '../src/index.ts'),
  publicDir: path.resolve(publicDir),
  symlinkPublicDir: true,
});

const SAFE = {top: 250, bottom: 1350, maxWidth: 840}; // zona segura de Reels
for (const planPath of plans) {
  const inputProps = JSON.parse(fs.readFileSync(planPath, 'utf8'));
  for (const t of inputProps.textos || []) {
    const h = (t.text.split('\n').length * t.size * (t.lineHeight ?? 1.16)) / 2;
    if (t.y - h < SAFE.top || t.y + h > SAFE.bottom || (t.maxWidth ?? 840) > SAFE.maxWidth)
      console.warn(`\n! ${inputProps.id}: "${t.text.replace(/\n/g, ' ')}" se sale de la zona segura de Reels (y ${Math.round(t.y - h)}-${Math.round(t.y + h)})`);
  }
  const composition = await selectComposition({serveUrl, id: inputProps.voice ? 'Reel' : inputProps.textos ? 'Frase' : inputProps.cards ? 'Texto' : 'Reel', inputProps, browserExecutable: CHROME});
  const t0 = Date.now();
  if (inputProps.overlay) {
    // solo textos con transparencia (ProRes 4444) para montarlos encima del vídeo HDR original (render_hdr.py)
    const ov = path.join(outDir, `${inputProps.id}.overlay.mov`);
    await renderMedia({composition, serveUrl, codec: 'prores', proResProfile: '4444', imageFormat: 'png', pixelFormat: 'yuva444p10le',
      muted: true, outputLocation: ov, inputProps, browserExecutable: CHROME, concurrency: Number(process.env.CONCURRENCY || 4)});
    console.log(`\n${inputProps.id}: capa de textos en ${Math.round((Date.now() - t0) / 1000)} s -> ${ov}`);
    continue;
  }
  const out = path.join(outDir, `${inputProps.id}.mp4`);
  await renderMedia({
    composition,
    serveUrl,
    codec: 'h264',
    outputLocation: out,
    inputProps,
    browserExecutable: CHROME,
    jpegQuality: 100,
    videoBitrate: `${Math.min(MAX_KBPS, Math.floor(((MAX_MB - 1.2) * 8000) / inputProps.duration) - 220)}k`,
    x264Preset: 'slow',
    audioBitrate: '192k',
    pixelFormat: 'yuv420p',
    concurrency: Number(process.env.CONCURRENCY || 4),
    onProgress: ({progress}) => {
      if (Math.round(progress * 100) % 25 === 0) process.stdout.write(`\r${inputProps.id} ${Math.round(progress * 100)}%`);
    },
  });
  let mb = fs.statSync(out).size / 1e6;
  if (mb > MAX_MB) {
    // recomprime a bitrate fijo para quedar < 30 MB
    const dur = inputProps.duration;
    const kbps = Math.min(MAX_KBPS, Math.floor(((MAX_MB - 1) * 8000) / dur) - 200);
    const tmp = out.replace('.mp4', '.tmp.mp4');
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', out, '-c:v', 'libx264', '-b:v', `${kbps}k`, '-maxrate', `${kbps}k`, '-bufsize', `${kbps * 2}k`, '-preset', 'medium', '-c:a', 'copy', '-movflags', '+faststart', tmp]);
    fs.renameSync(tmp, out);
    mb = fs.statSync(out).size / 1e6;
  }
  console.log(`\n${inputProps.id}: ${mb.toFixed(1)} MB en ${Math.round((Date.now() - t0) / 1000)} s -> ${out}`);
}
