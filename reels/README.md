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
- `ritmo`: `dopamina` (por defecto: corta todos los silencios por volumen), `natural` o `rapido`.
- `planos_ancla`: `[[palabra, clip|categoría], ...]` → corte justo en esa palabra (ensaladas → plato con ensalada).
- `cierre`: segundos que se mantiene la tarjeta de EL PROTOCOLO tras la voz (1,8 s si la voz no dice "comenta").

## Estilo v3 (2026-12-16, feedback de Jan)
- **Imagen natural, SIN filtros**: los clips HDR del iPhone se convierten con el blanco a 203 nits (medios tonos como en el móvil) y solo se comprimen las altas luces (mobius) → no se queman cielos ni platos y los colores no se inventan. Nada de saturación, contraste ni viñetas.
- **Nitidez**: zoom máximo ×1,06 (+3 % de Ken Burns), fotogramas intermedios al 100 % y vídeo final a bitrate objetivo (< 30 MB) en una sola pasada.
- **Clips con mala luz fuera** (calidad C): oscuros/apagados (c006, c039, c066, c084, c096).
- **Voz dopamínica**: se cortan TODOS los silencios midiendo el volumen real (umbral -33 dB, huecos de ~0,07 s); trabas fuera con `voz_quitar`. Comprobar con Whisper que no se pierde ninguna palabra.
- **Subtítulos**: tercio inferior (no tapan cara ni cuerpo, por encima del texto y botones de IG).
- **Rótulos sin cajas blancas**: texto con contorno + barra roja que barre; listas con ✓ rojos; CTA con etiqueta roja "PROTOCOLO" que late.

## Reels SIN VOZ (solo texto) — `formato: "texto"`

Para días sin nota de voz. Guion en `dias/<fecha>/guiones/T0X-*.json` con `tarjetas` (ver `editor/scripts/planificar_texto.py`):
`hook` (pregunta que abre un bucle; `fijar` la deja pequeña arriba hasta la respuesta) → `beat` (frases cortas) → `cuenta` (3-2-1 opcional, "piensa tu respuesta") → `reveal` (respuesta en rojo que entra de golpe) → `lista` (✓ o ✕) → `protocolo`.
Duración por tiempo de lectura (~30 s). Cada tarjeta corta plano; `plano` = clip o categoría y los cortes dentro de la tarjeta siguen esa categoría.

```
python3 editor/scripts/planificar_texto.py dias/<fecha>/guiones/T01-x.json <public> <planes>/T01-x.json
node editor/scripts/render.mjs <public> <out> <planes>/T01-x.json      # usa la composición "Texto"
```
Los MP4 salen sin audio: la música se pone en Instagram (audio en tendencia, al 100 %).

## Reels BÁSICOS (estilo de Jan) — cuando Jan dice «básico» → `formato: "basico"`

5-10 s. Como los que sube Jan: 1-2 clips naturales (sin zoom ni efectos), una sola frase con letra tipo Instagram
(serif blanca, sans "Clásica" o "N ERRORES" en serif roja + sans blanca en mayúsculas), sin animaciones,
y al final "lee la descripción". El contenido va en la descripción (que empieza con el CTA de PROTOCOLO).
Texto siempre sobre zona limpia (cielo, pista, camiseta oscura, agua), nunca tapando la cara ni en el 20 % inferior (UI de Instagram).

**Zona segura de Reels (obligatoria, pedida por Jan):** en el lienzo 1080×1920 todo el texto va entre **y = 250 y y = 1350** (abajo tapa el perfil/descripción, arriba la barra de Reels) y cada línea mide **≤ 820 px de ancho** (márgenes laterales; a la derecha están los iconos). Si una línea no cabe, se baja el tamaño de letra, nunca se deja partir en una línea suelta. Antes de renderizar:
`node editor/scripts/zona_segura.cjs dias/<fecha>/guiones` (y `render.mjs` avisa si algo se sale).
Ganchos concretos y nada genéricos; cada uno prueba un `tipo_gancho` y un `estilo` (se apuntan en registro.md).
El guion (`dias/<fecha>/guiones/B0X-*.json`) ya es el plan: `shots` + `textos` → `node editor/scripts/render.mjs <public> <out> guion.json`.
Música: canción conocida o en tendencia, en la app.

## Clip propio con voz (Jan manda un vídeo en el que habla) → `formato: "clip_voz"`
Imagen y voz del mismo vídeo: se cortan las pausas en los dos a la vez (siempre sincronizados), color natural, subtítulos palabra a palabra y título fijo opcional (`textos`, dentro de la zona segura).
`WHISPER_PY=... WHISPER_DIR=... python3 editor/scripts/clip_voz.py dias/<fecha>/guiones/V01-x.json <clip.mov> $PUBLIC planes/V01.json` y después `render.mjs` con ese plan.
Campos: `umbral_db` (-30), `min_pausa` (0,15 s), `pad` (0,04), `cola` (0,25 s al final), `capTop` (subtítulos; centro = capTop + 200, máx. ~1150), `enfasis`, `textos`.

### Color VIVO (obligatorio desde 2026-12-18, 2.º feedback de Jan: «tienen que ser vivos y no pueden estar quemados»)
`render_hdr.py` sale por defecto en `SALIDA=vivo`: H.264 SDR desde los originales, con tonemap mobius (comprime las luces en vez de quemarlas, sin desaturar) + saturación 1,18 / contraste 1,04 en clips HDR, y saturación 1,06 en clips SDR (`sat` en un plano lo cambia). Se ve igual en cualquier visor. `SALIDA=hdr` deja la salida HLG de abajo solo para casos concretos.
Planos con `"reverse": true` = al revés. Boomerang de Jan (camina hacia atrás y vuelve): el mismo tramo dos veces, primero con `reverse`. Ganchos: SIEMPRE de `biblioteca/plantillas_ganchos.md`.

### HDR (18/12, sustituido por el color VIVO: en visores sin HLG se veía lavado/quemado)
Los clips del iPhone son HDR (HLG) e Instagram los reproduce en HDR; si se pasan a SDR se ven apagados. `render_hdr.py` monta el vídeo original en HLG (HEVC Main10, `hvc1`) y pone encima la capa de textos de Remotion (ProRes 4444 con transparencia; blanco del texto = 203 nits, como los textos de Instagram):
`python3 editor/scripts/render_hdr.py $PUBLIC <salida> planes/V02a-x.json` → `<salida>/V02a-x.mov`.
Subtítulos `capStyle: "ig"` (minúscula, letra limpia, sombra suave, palabras de `enfasis` en cursiva serif) y en `textos` `*palabra*` = cursiva serif. `tramos` permite reordenar frases para empezar por la más potente.
BÁSICOS en HDR: el guion es directamente el plan; cada plano sale del original (`RAW_DIR` = carpeta de originales del Drive, o `raw` con la ruta de un clip/foto propio). `zoom` + `x`/`y` (0-1) recolocan el encuadre para dejar sitio limpio al texto. En `textos`: `dx` (desplaza el bloque en horizontal) y `halo: true` (sombra fuerte para hojas/cielo). Texto negro (`color: "#111111"`, `shadow: false`) sobre fondos claros.
`RAW_DIR=... python3 editor/scripts/render_hdr.py $PUBLIC <salida> dias/<fecha>/guiones/B11-x.json ...`
**Gancho (pedido de Jan, 2026-12-18):** pregunta + contexto en el primer golpe y la respuesta corta en el segundo golpe (~4 s), para que se queden hasta el final; «lee la descripción» desde ~5 s.
