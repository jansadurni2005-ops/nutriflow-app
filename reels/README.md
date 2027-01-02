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

## Descripción (caption) — una mini clase (Jan, 23/12)
«Quiero que dentro de cada descripción aprendan el máximo, que vean que soy muy bueno haciendo lo que hago.» Los reels nuevos usan `editor/scripts/lecciones.py`: se añade una entrada a `LECCIONES` (1ª línea que enseña, clase, fuentes) y `clase(id)` monta el texto y comprueba el límite de 2.200 caracteres. Estructura y reglas en registro.md (23/12).

### Versión anterior: dice QUÉ se llevan (Jan, 22/12; solo la usan los lotes antiguos)
«No pongas "te mando mi guía", porque no sabe qué hay. Especifica los apartados… que sea irresistible comentar.» La genera `editor/scripts/descripcion.py`:
1. **Línea 1 = CTA con el recurso concreto del tema del reel**: `Comenta PROTOCOLO y te mando GRATIS el plan de geles km a km para tu maratón (3h, 3h30 o 4h) 👇` (es lo único que se ve sin pulsar «más»).
2. **El valor** del reel, sin rollo y sin datos inventados.
3. **Y dentro también tienes:** los otros apartados reales de El Protocolo (geles, hidratos, sudor, horario, proteína, suplementos).
4. **Cierre**: `Escribe PROTOCOLO y te lo mando por DM 📩` y 3 hashtags.
Solo se promete lo que está de verdad en El Protocolo. Si Jan añade un módulo, se suma en `DENTRO`.

## Dos líneas de contenido (Jan, 22/12)
- **Volumen**: B31-B120 y B136-B150 (texto en pantalla, sin voz).
- **Hablados**: `dias/<fecha>/voz5` (R12+). Gancho en forma de pregunta, la respuesta no llega hasta la mitad o el final, y CTA con un recurso concreto. Jan manda la voz en off y yo pongo vídeo, subtítulos y ritmo.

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

### Color ORIGINAL (obligatorio desde 2026-12-21, orden de Jan: «no me edites los colores»)
NUNCA se toca el color: ni tonemap, ni saturación, ni contraste, ni filtros. `render_hdr.py` (por defecto `SALIDA=original`) monta desde los originales:
- Clips del iPhone (HLG + Dolby Vision 8.4): mismos píxeles HLG y se copian del original los metadatos Dolby Vision de cada fotograma (RPU) y las cajas `dvvC`/`amve` (`dolby.py`). Salida `.mp4` HEVC Main10 `hvc1`. Sin esos metadatos el iPhone lo enseña distinto al original.
- Clips/fotos SDR: H.264 SDR tal cual.
Comprobar siempre: `ffprobe` muestra «DOVI configuration record» en el stream y «Dolby Vision RPU Data» en los fotogramas.
Planos con `"reverse": true` = al revés. Boomerang de Jan (camina hacia atrás y vuelve): el mismo tramo dos veces, primero con `reverse`. Ganchos: SIEMPRE de `biblioteca/plantillas_ganchos.md`.
Fallo corregido el 21/12: `ffprobe ... csv=p=0` devuelve `arib-std-b67,` (con coma) en los clips con Dolby Vision; sin quitar la coma los clips HDR se trataban como SDR y el color salía mal (B11-B30).

### HDR sin Dolby Vision (18/12, sustituido por el color ORIGINAL)
Los clips del iPhone son HDR (HLG) e Instagram los reproduce en HDR; si se pasan a SDR se ven apagados. `render_hdr.py` monta el vídeo original en HLG (HEVC Main10, `hvc1`) y pone encima la capa de textos de Remotion (ProRes 4444 con transparencia; blanco del texto = 203 nits, como los textos de Instagram):
`python3 editor/scripts/render_hdr.py $PUBLIC <salida> planes/V02a-x.json` → `<salida>/V02a-x.mov`.
Subtítulos `capStyle: "ig"` (minúscula, letra limpia, sombra suave, palabras de `enfasis` en cursiva serif) y en `textos` `*palabra*` = cursiva serif. `tramos` permite reordenar frases para empezar por la más potente.
BÁSICOS en HDR: el guion es directamente el plan; cada plano sale del original (`RAW_DIR` = carpeta de originales del Drive, o `raw` con la ruta de un clip/foto propio). `zoom` + `x`/`y` (0-1) recolocan el encuadre para dejar sitio limpio al texto. En `textos`: `dx` (desplaza el bloque en horizontal) y `halo: true` (sombra fuerte para hojas/cielo). Texto negro (`color: "#111111"`, `shadow: false`) sobre fondos claros.
`RAW_DIR=... python3 editor/scripts/render_hdr.py $PUBLIC <salida> dias/<fecha>/guiones/B11-x.json ...`
**Gancho (pedido de Jan, 2026-12-18):** pregunta + contexto en el primer golpe y la respuesta corta en el segundo golpe (~4 s), para que se queden hasta el final; «lee la descripción» desde ~5 s.

## Carrera / competición (`render_carrera.py`, desde 2026-12-22)
Vídeo de una prueba grabado desde la grada → clips con zoom que sigue a Jan, desde el original 4K HLG + Dolby Vision (color sin tocar). Reloj de 1 pulso = 0,5 s (120 BPM).
`python3 editor/scripts/render_carrera.py <salida> plan.json ...` · planes de ejemplo: `dias/2026-12-22/carrera1000` (sin texto y con datos) y `dias/2026-12-22/nutri20` y `nutri15` (con texto de nutrición).
**El texto es siempre de nutrición**: la carrera es solo la imagen (Jan, 22/12).
- **Con texto (`"textos"`)**: tarjetas seguidas `{"n": pulsos, "t": "texto con *palabra clave*", "vuelta": 1-5, "pill", "cta", "lista", "vis", "check", "tam", "y"}`; `{crono}` = tiempo de carrera en directo. `estilo_texto`: `"claro"` (el bueno desde el 22/12: una letra, un tamaño, sin cajas). ~~`"caja"`~~ → Jan la rechazó, no usar.
- **Encuadre con texto**: `cab` = altura (px) a la que se queda la cabeza y `alto` = altura del cuerpo. Regla: texto centrado en y=670 y cabeza en y≈935 → nunca se tapan.
- **Seguir la cabeza**: `seguir_cabeza.py` (anclas a mano + tracker) → `track_cabeza.json`.
- **Antes de renderizar, siempre**: `python3 editor/scripts/previa_carrera.py <salida> <video_ligero> plan.json ...` → hoja por reel y medición de zona segura y distancia a la cabeza en todos los fotogramas.

### Mezclas de varios clips (`dias/2026-12-22/mix15`, formato por defecto para volumen)
Mismo motor: cada tramo lleva su `src` (original del Drive) y `fijo: [1, .5, .5]` (plano entero). Conserva HDR y Dolby Vision de cada clip; no se mezclan clips HDR y SDR. `mudo: true` = sin sonido (la canción la pone Jan). Los clips a 30 fps van siempre a `v: 1` (cámara lenta solo con los de 60).

**Encuadre y texto (regla del 23/12, tarde; Jan: «salen cortados todos»):** PLANO ENTERO siempre, zoom 1.0, sin golpes de zoom ni acercamientos. La altura del texto (`y`) se adapta al clip: en medio, sobre el torso o en el cielo, nunca sobre la cara. Punto de partida para lotes nuevos: `dias/2026-12-24/replica50/guiones.py` (limita solo la altura del texto para que nada quede por debajo de y=1350), donde cada reel lleva en `ref` el reel con éxito del que sale. Letras de los reels de Jan: `estilo_texto` (reel) o `estilo` (tarjeta) = `serif` («Qué comer antes de correr»), `rojo` («limitar el azúcar»), `errores` («5 ERRORES») o `claro`.
1. `RAW=<originales> python3 dias/2026-12-22/mix15/guiones.py` → planes + `FICHAS.md`. Comprueba que el gancho es la plantilla literal y que da tiempo a leer.
2. `python3 editor/scripts/previa_mezcla.py <salida> <clips_ligeros> plan.json ...` → tira por reel; avisa de márgenes, letra encogida y contraste menor de 3:1.
3. `python3 editor/scripts/render_carrera.py <salida> plan.json ...`

## Formatos de pantalla (`render_formatos.py`, desde 2026-12-27)
Para probar **formatos de vídeo** nuevos con ideas que ya funcionan: cuadrícula, duelo, deslizador, rebobinado, batería y reloj. Mismas reglas: plano entero (cada panel enseña su clip 9:16 completo), color original con Dolby Vision, texto entre y=250 y y=1350, sin caja blanca, sin sonido. Todos los clips de un reel tienen que ser HDR, o todos SDR.

1. `RAW=<originales> python3 dias/2026-12-27/formatos15/guiones.py` → planes + `FICHAS.md` (`BORRADOR=1` si faltan descripciones en `lecciones.py`).
2. `PREVIA=<clips_ligeros> python3 editor/scripts/render_formatos.py <salida> plan.json ...` → tira con principio, medio y final de cada escena, y avisos de márgenes y contraste.
3. `python3 editor/scripts/render_formatos.py <salida> plan.json ...` → vídeo final. Dos procesos a la vez van bien.

El formato del plan está explicado al principio de `render_formatos.py`; los textos, iconos, la batería y el reloj los dibuja `formatos_texto.mjs`.

Desde el 28-12 (versión 2, `dias/2026-12-28/formatos20/guiones.py`):
- `cajas` en un panel: el panel crece de su cuadrante a pantalla entera (`crece()` en `guiones.py`), sin recortar. El más grande va encima.
- `medidores`: `cuenta` (gramos, km o minutos, con barra si hay `meta`), `hora`, `atras` (3-2-1) y `semaforo`.
- `barridos()`: varios platos encadenados con la barra del deslizador.
- Reglas: pantalla llena desde el primer fotograma, algo que se mueve desde el segundo 0 y el plato que gana ocupa toda la pantalla al final. Contar lo que se ve en el plato antes de poner una cifra.

Desde el 30-12 (7 formatos nuevos, `dias/2026-12-30/nuevos20/guiones.py`):
- **Imagen congelada**: panel con `v: 0` + `marco` + `flecha` del cuerpo al rótulo. Clips de 60 fps (c022, c061) a `v: .5` antes y después.
- **Palabra a palabra** (`palabras()`): un corte y una palabra por pulso, la clave en amarillo. La altura se cambia palabra a palabra para no tapar la cara.
- **Mensajes** (`chat`), **buscador** (`busca`), **test A/B/C** (`quiz`, con barra de tiempo), **verdadero o falso** (`sello`), **baja un dedo** (`mano`) y **lo que no se ve** (`nose()`).
- Todas las tarjetas son oscuras: las cajas blancas están descartadas.
- `izq: 1` en un texto: `x` pasa a ser el borde izquierdo (para listas con icono).

Segundo lote del 30-12 (7 formatos más, `dias/2026-12-30/mix30/guiones.py`):
- **Fuera y dentro** (`io`: dos tarjetas, tachado y marcado), **tu 2026 en comida** (`wrap`: tarjeta de color por página, como los resúmenes del año), **videojuego** (`juego`: barras con letra de píxel, y textos con `estilo: 'pixel'`), **traductor** (`trad`: escribe lo que dices y sale lo que significa), **ranking** (`tier`: filas de la S a la D), **notificaciones** (`notis`, con reloj grande) y **ticket** (`ticket`: cuenta con total).
- La letra de píxel no tiene buenas mayúsculas con acento (Ó, É): en esos títulos, palabras sin acento.
- Tarjeta arriba (y=262) si Jan está lejos; tarjeta en y≈830-890 si se le ve la cara de cerca.

## Formato natural (desde 2027-01-02, el que se hace ahora)
Un solo plano real, tal cual, y una frase de 7-11 palabras con el estilo `ig` (letra como la de la app, contorno fino). Sin 3D, cortes ni zoom. Ejemplo y generador: `dias/2027-01-02/natural10/guiones.py`.
```bash
RAW=<carpeta de originales> python3 dias/<fecha>/natural10/guiones.py      # escribe los planes y FICHAS.md (BORRADOR=1 si faltan descripciones)
python3 editor/scripts/previa_mezcla.py <salida> <clips ligeros> plan.json…  # márgenes, tamaño de letra y contraste
python3 editor/scripts/render_carrera.py <salida> plan.json…                # final HLG + Dolby Vision
```
La previa avisa de «CONTRASTE» con `ig` sobre fondos claros: el contorno negro lo compensa, pero hay que mirar el fotograma a tamaño real.

## Cine 3D (`editor/scripts/cine3d`, 2027-01-01 · parado: Jan rechazó la tanda de 20)
Para pocos reels muy elaborados. Objetos gigantes con física dentro de un plano real de Jan, sin tocarle el color ni la cara.

1. **Plano:** extraer los fotogramas en YUV de 10 bits (`base.Placa`) y recortar a Jan (`mate.py`). Cámara fija o que gira: homografía. Cámara en mano: `sfm22.py` + `ba2.py` (posición por fotograma y persiana rodante) y comprobar con una rejilla de 1 m que se pega al suelo.
2. **Física:** MuJoCo (`sim*.py`). Jan entra como elipsoide que se mueve con su silueta; la cámara lenta va en el tiempo de la física, no en el render.
3. **Render:** Blender/Cycles (`render*.py`) en dos pasadas: `MODO=som` (solo sombras, 360 px) y `MODO=obj` (objetos, 864 px). Jan es una tarjeta que recorta los objetos que quedan detrás.
4. **Montaje:** `fin*.py` en luz lineal HLG; fuera de los objetos los píxeles son los originales. Texto con `acabado.pon_texto`; acaba en HEVC HLG + Dolby Vision 8.4 con el RPU del original.
5. **Sonido:** sintetizado a medida (`sonido.py`, `son*.py`): cada golpe cae en el fotograma del golpe. -14 LUFS.

Orientativo con 4 núcleos: 1 h de render por reel de 8-12 s. Probar siempre 2 fotogramas antes de lanzar la tirada.

### Versión rápida (`editor/scripts/cine3d/rapido`, desde 2027-01-01)
Para tandas de 10-20 reels con el mismo aspecto. Cada objeto se dibuja en 3D una vez y se anima en 2D.

1. **Concepto:** una clase por reel en `guiones20.py` (clip y trozo, cámara `F, HC, HY`, luz, textos `TX`, objetos `obj()`, movimiento `dibuja(t)`, golpes y sonido). Bases: `Piezas` (cámara fija o que gira), `VPiezas` (cámara que sigue a Jan), `Cajon` (salto al cajón) y `Discos` (comida en la barra; antes hay que seguir los discos con `disco.py`).
2. **Objetos:** `pieza.py REEL hilos [nombres]` dibuja cada uno con su sombra. Los modelos están en `comida.py`. Lo que rueda son 12 posturas y el resto del giro se hace en 2D. Para cientos de piezas con física: `rinde.py`.
3. **Previa:** `monta.py REEL ver 20 60 100…` (tira en `hojas/`; `Z=1080` para verla a tamaño real) y `compara.py` (original arriba, montado abajo) para revisar el recorte de Jan.
4. **Final:** `monta.py REEL final` y `verifica.py REEL` (formato, Dolby Vision en cada fotograma, volumen, fotogramas repetidos y color contra el original). `colaF.sh` los hace solos según se apuntan en `aprobados.txt`. `audio.py REEL` rehace solo el sonido.
5. **Cámara lenta** en clips de 30 fps: `inter.py REEL` calcula los fotogramas que faltan; nunca repetirlos.

Hace falta tener al lado las siluetas (`m/CLIP/`), los clips y Blender como módulo de Python (`bpy`). Unos 2 min de exportación por reel con 4 núcleos.
