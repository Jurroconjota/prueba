# Proyecto DaVinci Resolve — «Ese cuento tan bonito» v8

Todo a 24 fps, 265 s (4:25). Sin desenfoques en ningún plano.

## Qué hay

| Carpeta / archivo | Contenido |
|---|---|
| `ese_cuento_tan_bonito_v8_horizontal.fcpxml` | Línea de tiempo 1920×1080 (125 cortes). |
| `ese_cuento_tan_bonito_v8_vertical.fcpxml` | Línea de tiempo 1080×1920 (mismos cortes). |
| `ese_cuento_tan_bonito_v8_efectos_sueltos.fcpxml` | Solo los 76 efectos de sonido, cada uno como clip suelto en su sitio (2 pistas). |
| `*.edl` | Lo mismo en EDL, por si el FCPXML diera problemas. |
| `media_horizontal/` | Clips originales **enteros**, sin recortar ni etalonar. |
| `media_vertical/` | Los mismos clips **enteros, ya reencuadrados a 9:16** siguiendo la acción. |
| `audio/mezcla_v2.wav` | Voz + música (la mezcla «más música»). |
| `audio/efectos_sfx.wav` | Premezcla de efectos de la v8 (ya nivelada). |
| `audio/sfx/` | 59 efectos sueltos (los colocados y alternativas). |
| `efectos_colocacion_v8.md` | Tabla: en qué código de tiempo va cada efecto, desde qué segundo del archivo y a qué nivel. |
| `minutaje_v8.md` | Tabla de planos: entrada, duración, archivo y punto de entrada dentro del clip. |
| `etalonaje_cine_espanol_v8.cube` | LUT 33³ con el etalonaje del montaje (Rec.709 → Rec.709). |

## Cómo abrirlo

1. Proyecto nuevo a 24 fps (1920×1080 para el horizontal; 1080×1920 para el vertical).
2. *Archivo ▸ Importar ▸ Línea de tiempo…* y elegir el `.fcpxml`. Si pide los medios, señalar esta carpeta (`davinci/v8`): los clips se reenlazan por nombre.
3. Como cada clip está entero, se puede alargar o mover cualquier corte con los tiradores.

## Notas

- **Horizontal:** algunos clips traen bandas negras de origen; el FCPXML lleva en cada clip la escala que las elimina (y un 4 % de estirado vertical, igual que en el render). Si al importar no se aplicara, es *Zoom* en el Inspector: X = valor de escala, Y = X × 1,0426.
- **Vertical:** los clips ya vienen reencuadrados y estirados; no llevan transformación.
- **Etalonaje:** los medios van sin color. Para igualar el render, aplicar la LUT en un nodo sobre toda la línea de tiempo y añadir una viñeta suave. El primer plano (0–6,7 s) lleva además una bajada de altas luces que no está en la LUT.
- **Cartel final:** entra en 4:18,4 con un fundido de 1 s sobre la imagen; en el FCPXML está en la pista V2 como corte, hay que añadirle el fundido.
- **Efectos:** la línea de tiempo principal lleva la premezcla `efectos_sfx.wav`. Para recolocar efectos a mano, importar `…_efectos_sueltos.fcpxml`, copiar sus clips a la línea de tiempo principal y silenciar la premezcla. Si las ganancias no se importan, están en `efectos_colocacion_v8.md`.
- **Licencia de los efectos (Epidemic Sound):** cada descarga cubre un tema en un vídeo. Para cada versión que se publique (y cada versión por plataforma) hay que volver a descargar los temas usados.
