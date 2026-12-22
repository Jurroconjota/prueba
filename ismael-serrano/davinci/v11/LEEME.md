# Proyecto DaVinci Resolve — «Ese cuento tan bonito» v11

Todo a 24 fps, 265 s (4:25). Sin desenfoques en ningún plano.

## Qué hay

| Carpeta / archivo | Contenido |
|---|---|
| `ese_cuento_tan_bonito_v11_horizontal.fcpxml` | Línea de tiempo 1920×1080 (124 cortes). |
| `ese_cuento_tan_bonito_v11_vertical.fcpxml` | Línea de tiempo 1080×1920 (mismos cortes). |
| `ese_cuento_tan_bonito_v11_efectos_sueltos.fcpxml` | Solo los 92 efectos de sonido, cada uno como clip suelto en su sitio (3 pistas). |
| `*.edl` | Lo mismo en EDL, por si el FCPXML diera problemas. |
| `media_horizontal/` | Clips originales **enteros**, sin recortar ni etalonar. |
| `media_vertical/` | Los mismos clips **enteros, ya reencuadrados a 9:16** siguiendo la acción. |
| `audio/mezcla_v3_musica_mas.wav` | Voz + música (la mezcla «más música», con +3 dB en los huecos sin voz). |
| `audio/efectos_sfx.wav` | Premezcla de efectos de la v11 (ya nivelada). |
| `audio/sfx/` | 61 efectos sueltos (los colocados y alternativas). |
| `efectos_colocacion_v11.md` | Tabla: en qué código de tiempo va cada efecto, desde qué segundo del archivo y a qué nivel. |
| `minutaje_v11.md` | Tabla de planos: entrada, duración, archivo y punto de entrada dentro del clip. |
| `etalonaje_cine_espanol_v11.cube` | LUT 33³ con el etalonaje del montaje (Rec.709 → Rec.709). |

## Cómo abrirlo

1. Proyecto nuevo a 24 fps (1920×1080 para el horizontal; 1080×1920 para el vertical).
2. *Archivo ▸ Importar ▸ Línea de tiempo…* y elegir el `.fcpxml`. Si pide los medios, señalar esta carpeta (`davinci/v11`): los clips se reenlazan por nombre.
3. Como cada clip está entero, se puede alargar o mover cualquier corte con los tiradores.

## Notas

- **Horizontal:** algunos clips traen bandas negras de origen; el FCPXML lleva en cada clip la escala que las elimina (y un 4 % de estirado vertical, igual que en el render). Si al importar no se aplicara, es *Zoom* en el Inspector: X = valor de escala, Y = X × 1,0426.
- **Vertical:** los clips ya vienen reencuadrados y estirados; no llevan transformación.
- **Etalonaje:** los medios van sin color. Para igualar el render, aplicar la LUT en un nodo sobre toda la línea de tiempo y añadir una viñeta suave. El primer plano (0–6,7 s) lleva además una bajada de altas luces que no está en la LUT.
- **Cartel final:** entra en 4:18,4 con un fundido de 1 s sobre la imagen; en el FCPXML está en la pista V2 como corte, hay que añadirle el fundido.
- **Efectos:** la línea de tiempo principal lleva la premezcla `efectos_sfx.wav`. Para recolocar efectos a mano, importar `…_efectos_sueltos.fcpxml`, copiar sus clips a la línea de tiempo principal y silenciar la premezcla. Si las ganancias no se importan, están en `efectos_colocacion_v11.md`.
- **Licencia de los efectos (Epidemic Sound):** cada descarga cubre un tema en un vídeo. Para cada versión que se publique (y cada versión por plataforma) hay que volver a descargar los temas usados.
- **Fundido a negro:** en el render hay un fundido a negro breve centrado en 3:11,0 (sale en 3:10,5–3:11,0 y entra en 3:11,0–3:11,4), antes de «En uno de estos universos, contra todo pronóstico…». En la línea de tiempo es un corte: hay que añadir el fundido a mano.
- **Audio:** los WAV duran 4:24,5; el final de la imagen (medio segundo) queda en silencio.
- **Cartel final:** ahora es el cartel con fecha (19 marzo 2028, Madrid, Movistar Arena) en los dos formatos: `cartel_final.mp4` horizontal recompuesto y vertical a pantalla completa con entrada en mosaico.
- **Cambios de la v11:** pared con todos los carteles pegados desde el primer fotograma (`p_pared.mp4`); vertical recentrado en calle cenital, pasillo, lápiz, calavera, mano con libros, las cuatro guitarras, Ismael en el telón, funda en la estación y pared; sin sonidos de tiza ni de hilo tenso; grillos y aula más bajos; sello en el fotograma del golpe (1:59,25); pasos de madera cuando sale a escena (2:55–2:59); papel arrugado (3:55,8); bombo de club sintetizado a 117,45 BPM en el bloque urbano (`bombo_club_sintetizado.mp3`, 1:28–1:37, sube con el fader en 1:32,4).
- **Cambios de la v11 (solo sonido y un corte):** música +1 dB en todo y +2 dB más en los huecos sin voz (`mezcla_v3_musica_mas.wav`); fuera lluvia y llave en 0:23–0:28; puerta en 0:30,4 (cuando se abre) y pasos desde 0:31,3; grillos, papel de 0:57, jóvenes de 1:04–1:12, copas y los tres bloques de aplausos más bajos; fuera la página de 1:54; sello dos fotogramas antes (pico en 1:59,17) y más fuerte; bombo de club más fuerte al subir el fader; pasos de adoquín colocados pisada a pisada (3:59 y 4:10); ambiente de calle cambia en el corte de 4:08; `p_10a.mp4` entra tres fotogramas antes para tapar el plano que se colaba en 3:58,9.
