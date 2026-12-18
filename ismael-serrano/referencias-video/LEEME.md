# Referencia de vídeo de Ismael Serrano

`ref_ismael_2025.mp4` (24,7 s, sin audio): cuatro recortes de una pieza informativa de betevé sobre su concierto con la Orquestra Simfònica del Vallès en el Palau de la Música (mayo de 2025).

- Origen: https://beteve.cat/cultura/ismael-serrano-enlluerna-public-palau-musica-orquestra-simfonica-valles/
- Derechos: betevé. Uso exclusivamente interno, como referencia de fisonomía y gesto para el modelo. No se monta ni se publica.
- Tratamiento: recortada la mosca de la cadena y casi sin color, para que el modelo tome forma y movimiento y no la luz azul de la sala.
- Limitación: canta con micrófono de mano, sin guitarra y sin caminar. Conviene sustituirla por material propio de la gira en cuanto esté disponible.

## ref_ismael_caminando_2026.mp4 (8,6 s)

- Origen: pieza de Telenoticias de Telemadrid (junio de 2026) sobre su montaje teatral «Golpe a golpe, verso a verso». Material de terceros: **solo referencia interna**, no se monta ni se publica.
- Qué aporta: cuerpo entero, giro y unos pasos por el escenario → postura, forma de andar, volumen del cuerpo.
- Límites: va caracterizado (abrigo largo, **sin barba**) y no hay guitarra. Por eso se usa **solo para movimiento y complexión**; vestuario, barba, decorado y luz salen siempre del prompt y de los keyframes.
- En Higgsfield: media `25795e78-1680-4d93-9498-81d748c19a28` (la de concierto es `85ec1635-3818-49fa-8d26-0c8b7c4a2c8c`).

## Juego de cinco clips por tipo de acción (ref_01 … ref_05)

Cortados el 18-12-2026 de material ya existente en el archivo de proyectos de Ismael Serrano (`Archivo Mac 2026-12/Ismael Serrano/`); no se descargó nada. Todos en vertical: H.264, yuv420p, 720x1280, 24 fps, CRF 18, sin audio, `+faststart`, sin cortes internos y sin bandas.

| Clip | Archivo de origen | Entrada | Salida | Duración | Derechos |
|---|---|---|---|---|---|
| `ref_01_andando.mp4` | `Ismael Serrano - Papa cuentame x3/fuentes/20anos.mp4` | 0:57.90 | 1:05.10 | 7,21 s | Jurroconjota (confirmado el 18-12-2026) |
| `ref_02_guitarra_sentado.mp4` | `Ismael Serrano - Lucia/Ismael Serrano - Lucia (discurso + cancion) v1.mp4` | 6:40.00 | 6:49.00 | 9,00 s | Jurroconjota (confirmado el 18-12-2026) |
| `ref_03_guitarra_de_pie.mp4` | `Ismael Serrano - Hace 10 20 30/Archivo/vertigo20.mp4` | 1:01.00 | 1:09.50 | 8,50 s | Jurroconjota (confirmado el 18-12-2026) |
| `ref_04_hablando.mp4` | `Ismael Serrano - Lucia/Ismael Serrano - Lucia (discurso + cancion) v1.mp4` | 1:54.00 | 2:03.00 | 9,00 s | Jurroconjota (confirmado el 18-12-2026) |
| `ref_05_frontal.mp4` | `Ismael Serrano - Mensajes amigos/norm/ISMAEL.mov` | 0:05.55 | 0:09.95 | 4,42 s | Jurroconjota (confirmado el 18-12-2026) |

**Total de los cinco: 38,13 s** (límite de Happy Wan: 10 clips y 45 s en total).

- Derechos: el titular del repositorio (Jurroconjota) confirmó el 18-12-2026 que tiene los derechos de los cuatro archivos de origen. Los archivos no llevan metadatos de procedencia, así que consta solo por esa confirmación.
- Épocas: `ref_01` y `ref_03` son de la gira de los 20 años (hacia 2017: más delgado, menos barba). `ref_02`, `ref_04` y `ref_05` son recientes.
- Formato: `ref_02`, `ref_04` y `ref_05` ya eran verticales de móvil (1080x1920) y solo se reescalan. `ref_01` y `ref_03` vienen de planos horizontales y se recortan a 9:16 sobre él (`crop=608:1080:656:0` y `crop=406:720:680:0`), sin bandas.
- `ref_03` es un plano medio de pie con la guitarra entera; a mitad del clip se gira de perfil. `ref_04` habla a cámara, no a un público. `ref_05` dura 4,4 s porque es el tramo sin saltos de montaje más largo de ese vídeo.
- Estos cinco suman 38,13 s por sí solos y son verticales: no caben junto con `ref_ismael_2025.mp4` (24,7 s) y `ref_ismael_caminando_2026.mp4` (8,6 s), que además son horizontales, en una misma generación.
