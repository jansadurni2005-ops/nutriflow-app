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

## Campos extra del guion (audio que manda Jan)
- `voz_quitar`: `[[ini, fin], ...]` en segundos del audio original → quita trabas o frases repetidas (localizarlas con Whisper + energía).
- `ritmo`: `natural` (por defecto: respeta pausas ≤ 0,30 s y deja 0,22 s en las largas) o `rapido`.
- `planos_ancla`: `[[palabra, clip|categoría], ...]` → corte justo en esa palabra (ensaladas → plato con ensalada).
- `cierre`: segundos que se mantiene la tarjeta de EL PROTOCOLO tras la voz (1,8 s si la voz no dice "comenta").

## Estilo v2 (2026-12-16, feedback de Jan)
- **Luz**: los clips HDR del iPhone se pasan a SDR con tone-mapping (reinhard) → no se queman cielos, platos ni caras; luego `iluminacion.py` corrige los clips muy claros u oscuros. Revisar siempre la hoja de fotogramas antes de entregar.
- **Subtítulos**: tercio inferior (no tapan cara ni cuerpo, por encima del texto y botones de IG), palabra a palabra, blanco con contorno; clave más grande y a veces en rojo.
- **Rótulos sin cajas blancas**: texto grande con contorno + barra roja que barre; listas que se construyen con ✓ rojos; CTA final con la imagen oscurecida y etiqueta roja "PROTOCOLO" que late.
- **Voz natural**: se respetan pausas cortas (≤ 0,30 s) y las largas quedan en ~0,22 s; trabas/repeticiones fuera con `voz_quitar`.
