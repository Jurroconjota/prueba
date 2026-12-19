# Proyecto DaVinci Resolve — «Ese cuento tan bonito» v12 (borrador, horizontal)

Todo a 24 fps, 265 s (4:25). Es el mismo corte que `montaje/borrador_v12_horizontal_720p.mp4`.

## Qué hay

| Carpeta / archivo | Contenido |
|---|---|
| `ese_cuento_tan_bonito_v12_horizontal.fcpxml` | Línea de tiempo 1920×1080 con 130 cortes. |
| `minutaje_v12.md` | Tabla de planos: entrada, duración, carpeta, archivo, segundo de entrada, velocidad y nivel del sonido del clip. |
| `media/v11/` | Los clips del v11, **enteros**, sin recortar ni etalonar. |
| `media/generados/` | **Todo** lo generado para el v12 (tandas 2 a 12), enteros y con su sonido. Incluye los descartados. |
| `media/reales_video/` | Vídeos reales: `real_vid_*` son los usados en el corte; `real_extra_*` son el resto de los que enviaste, sin usar. |
| `media/reales_foto/` | Fotos reales del Drive (JPG a tamaño original) y sus versiones con movimiento (`real_*.mp4`). |
| `audio/locucion_v12.wav` | **Locución sola** (pista A1). |
| `audio/musica_v12.wav` | **Música sola** (pista A2), con la subida de +3 dB en los huecos sin voz ya hecha. |
| `audio/efectos_sfx_v12.wav` | Premezcla de efectos (pista A3; la del v11, bajada a la mitad en 0:59,5–1:04,5). |
| `audio/sfx/` | Los 61 efectos sueltos. |
| `ese_cuento_tan_bonito_efectos_sueltos.fcpxml` | Los 92 efectos colocados uno a uno en su sitio (3 pistas), para moverlos o subirlos por separado. Su tabla está en `efectos_colocacion_v11.md`. |
| `audio/mezcla_voz_musica_v12.wav` | La mezcla original de voz + música junta, de referencia (no está en la línea de tiempo). |
| `etalonaje_cine_espanol_v11.cube` | LUT del etalonaje (Rec.709 → Rec.709). |

## Cómo abrirlo

1. Proyecto nuevo a 24 fps, 1920×1080. En *Ajustes del proyecto ▸ Escalado de imagen* dejar «Ajustar la imagen completa al fotograma» (hay clips a 1280×720 y a 640×352).
2. Arrastrar la carpeta `media` entera al panel de medios: así quedan disponibles también los clips que no están en el corte.
3. *Archivo ▸ Importar ▸ Línea de tiempo…* y elegir el `.fcpxml`. Si pide los medios, señalar esta carpeta (`davinci/v12`): se reenlazan por nombre.
4. Cada clip está entero, así que cualquier corte se puede alargar, mover o cambiar por otro trozo con los tiradores.

## Notas

- **Locución y música separadas:** no existían por separado; las he sacado de la mezcla con un separador automático. En la pista de locución queda un resto de música muy bajo (unos 20 dB por debajo de la voz) y en la de música algún resto de voz. Sumadas dan la mezcla original. Si subes mucho una sola de las dos, ese resto se puede notar; con el máster original de locución y de música por separado quedaría limpio.
- **Efectos:** la línea de tiempo lleva la premezcla en A3. Para tocar efectos uno a uno, importar también `ese_cuento_tan_bonito_efectos_sueltos.fcpxml`, copiar sus clips a la línea principal y silenciar la premezcla.
- **Color:** el borrador lleva además un igualado plano a plano (negros, blancos, dominante y saturación) que no está en estos clips; el guion es `montaje/scripts/igualar_color_v12.py`.

- **Velocidad:** los clips que en el borrador van ralentizados o acelerados llevan el cambio de velocidad en el FCPXML. Si al importar no se aplicara, el porcentaje está en `minutaje_v12.md`.
- **Sonido de los clips:** los generados traen su propio sonido; en la línea de tiempo va al nivel del borrador (columna «Sonido del clip»; 0,00 = silenciado).
- **Etalonaje:** los medios van sin color. En el borrador, los clips del v11 llevan la LUT; los nuevos, una versión más suave (saturación 0,86 y negros algo levantados) y los reales solo saturación 0,9.
- **Bandas y estirado:** los clips del v11 conservan su escala (quita bandas y estira un 4 % en vertical). Las siluetas de espaldas del v11 que el borrador estiliza llevan un 8 % más en vertical.
- **Vídeos reales de concierto:** vienen a 640×352; en el borrador llevan un enfoque suave (unsharp 5×5, 0,5).
- **Cartel final:** en V2 desde 4:18,4 como corte; el fundido de 1 s hay que añadirlo.
- **Fundido a negro** de 3:10,5–3:11,4: en la línea de tiempo es un corte.
- **Plano de la calle de espaldas** (`real_vid_calle.mp4`): es la grabación de pantalla ya recortada, sin bandas.
- **Pendiente:** la portada del libro dice «Peter Byrnen»; versión vertical; confirmaciones legales (imagen generada del artista, medalla Nobel, nombre real de autor en la portada).
- **Licencia de los efectos (Epidemic Sound):** volver a descargar los temas usados para cada versión que se publique.
- **No usar:** las fotos de fans o con terceros del Drive no están en esta carpeta a propósito. En `real_extra_*` y en los vídeos de concierto aparecen artistas invitados: esos planos no están en el corte.
