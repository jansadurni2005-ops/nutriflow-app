# Reels diarios · Jan Sadurní (@jansadurnii)

Sistema para producir 10 reels/día: guion → nota de voz de Jan → vídeo editado 1080x1920.

## Carpetas
- `MATERIAL.md` — qué material necesito de Jan (voz diaria, b-roll una vez, números).
- `registro.md` — registro de ganchos/formatos y resultados (aprendizaje).
- `biblioteca/catalogo.json` — b-roll de Drive (`Contingut - Jan`) clasificado clip a clip (A/B/C/X).
- `biblioteca/uso.json` — cuántas veces se ha usado cada clip (para rotar y que no se note repetición).
- `dias/<fecha>/guiones/*.json` — guion de cada reel (locución, énfasis, cajas, planos, caption, música).
- `dias/<fecha>/FICHAS.md` — fichas legibles para grabar y publicar.
- `editor/` — proyecto Remotion + scripts.

## Drive
`claude edició` → `REELS DIARIOS (Claude)` → `1_VOZ` (notas de voz), `2_BROLL_NUEVO`, `3_REELS_LISTOS` (reservado: desde la sesión de Claude, Drive solo acepta subidas < 10 MB, así que los MP4 se entregan por el chat).

## Flujo técnico
```bash
cd reels/editor && npm install
# 1) b-roll: descarga de Drive + 1080x1920 SDR (HLG->SDR, 60 fps conservados para cámara lenta)
python3 scripts/normalizar.py ../biblioteca/catalogo.json $RAW $PUBLIC/lib AB
# 2) plan por reel: whisper (palabra a palabra) + corte de silencios + alineado con guion + planos + cajas
WHISPER_PY=.../python python3 scripts/planificar.py ../dias/<fecha>/guiones/R01-x.json voz/R01.m4a $PUBLIC planes/R01-x.json
# 3) render (Remotion, H.264, <30 MB)
node scripts/render.mjs $PUBLIC out planes/*.json
# fichas legibles
python3 scripts/fichas.py ../dias/<fecha>
```
Requisitos: Node 18+, FFmpeg con zscale, `pip install openai-whisper` (modelo `medium`).

## Descripción (caption) — formato directo
1. **Línea 1 = CTA**: `Comenta PROTOCOLO y te envío GRATIS mi biblioteca de nutrición para corredores 👇` (es lo único que se ve sin pulsar «más»).
2. **2-3 líneas** con la idea del reel (gancho + verdad + qué hacer). Sin rollo, sin datos inventados.
3. **Cierre**: `👇 Solo escribe PROTOCOLO y te lo mando por DM.`
4. 3 hashtags: `#running #corredores #nutriciondeportiva`.
