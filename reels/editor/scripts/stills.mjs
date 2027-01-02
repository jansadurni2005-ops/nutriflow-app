// Fotogramas de control: node scripts/stills.mjs <public_dir> <plan.json> <out_dir> t1 t2 ...
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const [publicDir, planPath, outDir, ...times] = process.argv.slice(2);
const CHROME = process.env.REMOTION_CHROME || '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const inputProps = JSON.parse(fs.readFileSync(planPath, 'utf8'));
const serveUrl = await bundle({entryPoint: path.join(__dirname, '../src/index.ts'), publicDir: path.resolve(publicDir), symlinkPublicDir: true});
const composition = await selectComposition({serveUrl, id: inputProps.voice ? 'Reel' : inputProps.textos ? 'Frase' : inputProps.cards ? 'Texto' : 'Reel', inputProps, browserExecutable: CHROME});
fs.mkdirSync(outDir, {recursive: true});
for (const t of times) {
  const out = path.join(outDir, `${inputProps.id}_${t}.jpg`);
  await renderStill({composition, serveUrl, inputProps, frame: Math.round(Number(t) * 30), output: out, imageFormat: 'jpeg', jpegQuality: 80, browserExecutable: CHROME, scale: 0.5});
  console.log(out);
}
