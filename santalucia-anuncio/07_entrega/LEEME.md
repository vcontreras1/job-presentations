# Anuncio «Asistente de Protección del Hogar» — entrega

## Versión actual: opción B, con la web en el portátil

**Vídeo:** `Santalucia_Asistente_Proteccion_Hogar_30s_16x9_1080p_opcionB.mp4`
(30,000 s · 1920×1080 · H.264 25 fps · AAC 48 kHz · −14,3 LUFS / −1,4 dBTP).
No está en el repositorio porque contiene las grabaciones reales (web y app).
Guion elegido: `Opciones_guion_portatil.docx`, opción B.

| Tiempo | Plano | Voz |
|---|---|---|
| 0:00–0:04 | POV: las manos dejan la taza en la mesa | «¿Tu seguro de hogar sigue encajando con lo que tienes en casa?» |
| 0:04–0:16 | Grabación de la web en el portátil, a tamaño real (1846×922, sin recortar ni retocar, sin su audio): portada, «3 sencillos pasos» y bajada hasta «No se trata de saber cuánto vale tu sofá» con sus seis tarjetas | «Con el Asistente de Protección del Hogar, puedes empezar con una foto de tu salón. En unos minutos tendrás una estimación de cuánto te costaría reponer lo que hay en él, sin hacer listas ni buscar precios.» |
| 0:16–0:19,5 | De espaldas, levanta el móvil para hacer la foto | «Así puedes comparar esa cifra con la cobertura de tu seguro» |
| 0:19,5–0:22,5 | Pantalla del móvil (grabación real de la cámara de la app) delante del salón nítido, sin desenfocar; hace la foto (obturador y destello a 21,56 s) y sale «Repetir / Usar foto» | «y decidir si te conviene revisarla.» |
| 0:22,5–0:27 | POV en el sofá: deja el móvil y coge el café | «Empieza con una foto. Pruébalo gratis.» |
| 0:27–0:30 | Cartela final | (sin voz) |

- Voz nueva: `05_audio/voz/locucion_lulu_propuesta_valor.mp3` (texto exacto del cliente; misma voz y modelo; 403 caracteres, una toma). Solo se reparte en el tiempo por las pausas; no se cambia ninguna palabra.
- En el plano del móvil, lo que ve la cámara y la foto hecha son el salón del anuncio (`03_fotogramas_clave/fotos_app/foto_disparo_opcionB.png`); textos, botones y zoom son los píxeles originales.
- Scripts: `movil_disparo.py`, `fondo_portatil.py` y `montaje_b.py` (en `06_montaje/scripts/`).
- Coste de esta versión: 403 caracteres de ElevenLabs; sin créditos de Higgsfield (se reutilizan clips, música y efectos).

## Versión anterior (app en el móvil, sin portátil)

**Vídeo final:** `Santalucia_Asistente_Proteccion_Hogar_30s_16x9_1080p.mp4`
(30,000 s · 1920×1080 · H.264 25 fps · AAC 48 kHz · −14,5 LUFS / −1,4 dBTP).
No está en el repositorio porque contiene la grabación real de la app.

### Estructura

| Tiempo | Plano | Sonido |
|---|---|---|
| 0:00–0:03,5 | POV: las manos dejan la taza en la mesa | Taza (1,1 s), pregunta de la locución (1,35 s) |
| 0:03,5–0:07 | POV: mirada al salón (sofá, tele, portátil) | Música y ambiente |
| 0:07–0:10 | De espaldas, alza el móvil (sin pantalla ni cara); destello al final | Segunda frase desde 6,65 s |
| 0:10–0:20 | Grabación real de la app, vertical, centrada, sobre el salón desenfocado; las fotos que se hacen son del salón del anuncio | Obturador a las 10,00 s |
| 0:20–0:27 | POV en el sofá: deja el móvil y coge el café | Tercera frase desde 20,25 s |
| 0:27–0:30 | Cartela final (3,0 s): título, subtítulo y «Estimación orientativa.» | Cierre de la música |

## Archivos

- `01_referencias/`: protagonista y salón de referencia.
- `03_fotogramas_clave/`: fotogramas clave (K3 y K4 se descartaron) y, en `fotos_app/`, las dos fotos del salón que aparecen dentro de la app.
- `04_clips/`: los cuatro clips de vídeo (MAGI-2, 1080p, sin audio).
- `05_audio/voz/`: locución completa y por frases (voz «Lulú – Warm & Natural» de ElevenLabs, modelo eleven_v4).
- `05_audio/musica/`: música de piano y guitarra (32 s).
- `05_audio/efectos/`: taza, obturador y ambiente de salón (Epidemic Sound vía Higgsfield).
- `05_audio/mezcla_final_-14LUFS.wav`: mezcla final.
- `06_montaje/`: cartela final (PNG completa y texto transparente) y los scripts de montaje.

## Coste

- Higgsfield: 60,41 créditos (saldo 160,53 → 100,12), dentro del máximo aprobado de 85.
- ElevenLabs: 278 caracteres (una toma; la segunda falló por saturación del plan gratuito).

## Notas

- **Logo:** no se adjuntó el oficial, así que no se ha puesto ninguno.
- **Licencia de voz:** la cuenta de ElevenLabs es del plan gratuito, que no incluye licencia comercial. Para emitir el anuncio hay que regenerar la locución con un plan de pago (mismo texto y voz).
- **Nombre de la app:** la grabación muestra la marca «Fotohogar» (app.fotocotizador.com). La locución y la cartela dicen «Asistente de Protección del Hogar», como pide el guion.
- **Fotos dentro de la app:** en la grabación, la foto revisada, el visor de la cámara y las miniaturas «#1» y «#2» mostraban la casa de quien grabó. Se han sustituido por el salón del anuncio (sofá con la manta; tele y aparador con el portátil). Solo cambia la imagen fotográfica: botones, textos, «#1/#2», papeleras y zoom son los píxeles originales de la grabación. Para que no se viera la casa real, se han sustituido cinco fotogramas de transición (0,2 s) por el fotograma contiguo.
- **Repositorio:** ni las grabaciones originales, ni el vídeo final, ni los intermedios de montaje se suben, porque contienen la grabación real.
- **Continuidad:** hay pequeñas diferencias de distribución del salón entre planos, y la taza del plano final es algo más grande.
