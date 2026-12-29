# Ficha técnica permanente: identidad vocal «NARRADOR-A1»
OSCURNA (castellano peninsular) y OBSCURNA (inglés) · versión 1 · 17-12-2026
**Estado: APROBADA por Ilias el 17-12-2026 a las 06:31 (Madrid), tras escuchar las muestras 01 (inglés) y 02 (español A3): «1-2 son las mejores».** Se usa en los documentales nuevos. Las narraciones ya hechas (Andrée v6 EN y Exp04 ES) solo cambian si Ilias lo pide.

## 1. Identidad
- **Identificador:** NARRADOR-A1
- **Qué es:** un único hablante sintético original. Su huella de hablante se diseñó con Qwen3-TTS VoiceDesign (no es la clonación de ninguna persona real) y es la misma voz inglesa ya aprobada para Andrée. El español no es otra voz parecida: lo dice el mismo hablante. El motor reutiliza la misma huella de timbre (x-vector) y la pronunciación es nativa de cada idioma.
- **Descripción del timbre:** varón de 30 a 40 años, registro medio-grave, cálido y ligeramente oscuro, con algo de textura natural (no ronquera añadida). Voz cercana, de micrófono de estudio.
- **Personalidad:** sereno, curioso, con autoridad tranquila. Contenido, nunca teatral.

## 2. Motor y versión
- Qwen3-TTS (Alibaba Qwen), licencia **Apache 2.0**, ejecutado en CPU en los runners de GitHub Actions (sin coste ni claves).
- Clonación: `Qwen/Qwen3-TTS-12Hz-1.7B-Base`. Diseño de voz (solo para crear referencias): `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign`.
- Paquete `qwen-tts` 0.1.1, el último de PyPI el 17-12-2026. Conviene fijarlo con `qwen-tts==0.1.1` antes del próximo documental.
- Salida nativa del motor: 24 kHz mono. Se entrega en WAV PCM de 24 bits a 48 kHz, pero subir la frecuencia de muestreo no añade información.
- Control de interpretación: el modelo Base no acepta instrucciones de estilo. La interpretación sale de la referencia (modo ICL), del texto, de la puntuación y de elegir entre 3 tomas por párrafo. No hay control fino de énfasis por palabra.

## 3. Configuración exacta (repositorio atlas-neon-legal)
| | Inglés (OBSCURNA) | Español (OSCURNA) |
|---|---|---|
| Referencia | `voz/refs/ref_obscurna_en_b.wav` (SHA-256 18c5980b…a118) | `voz/refs/ref_identidad_a_es_eq.wav` (SHA-256 203347f4…a9fd) |
| Texto de referencia | «And then they see it. A tent. Half collapsed, half buried in snow. There's no one inside. The backpacks are still there. The food. Their boots…» | «Durante años, distintas personas intentaron reconstruir lo sucedido. Algunas encontraron respuestas. Otras descubrieron nuevas contradicciones.» |
| Modo | clon ICL (`xvec: false`) | clon ICL (`xvec: false`) |
| Origen de la referencia | Diseño Qwen VoiceDesign del 15-12 (guion `dyatlovenB`), aprobada como «voz A» | La genera el mismo hablante: toma c04_t2 de A_es, clonada solo con la huella de en_b (x-vector). Recorte de silencios, estante grave −2 dB a 180 Hz y presencia +3 dB a 2,5 kHz (Q ≈ 1,5 oct.) para compensar el hueco de 1–4 kHz medido |
| Idioma del motor | `English` | `Spanish` |
| Muestreo | valores por defecto de qwen-tts 0.1.1 | ídem |
| Tomas y semilla | 3 tomas por párrafo, semilla 3000 + 37·bloque + toma | ídem |
| Script y flujo | `voz/qwen/identidad.py` + `.github/workflows/voz_identidad.yml` | ídem |
| Guiones de ejemplo | `voz/identidad/idv1b/A_en_*.json` | `voz/identidad/idv3/A3_es_*.json` |

La producción de documentales con `voz/qwen/qwen.py` vale igual. En español basta con poner `"ref": "ref_identidad_a_es_eq.wav"` y su texto de referencia. En inglés no cambia nada (es la voz A actual).

## 4. Características acústicas medidas (Praat, prueba completa de unos 2,5 min por idioma)
| | EN (A) | ES (A3) | ES aprobada hoy (B) |
|---|---|---|---|
| F0 mediana | 94 Hz | 93 Hz | 88 Hz |
| Rango de tono p10–p90 | 6,7 semitonos | 8,5 semitonos | 5,9 semitonos |
| Variación dentro de la frase | 2,5 semitonos | 3,4 semitonos | 2,3 semitonos |
| HNR | 8,5 dB | 9,6 dB | 11,4 dB |
| Jitter / shimmer | 2,7 % / 8,6 % | 3,3 % / 9,1 % | 3,1 % / 10,5 % |
| Banda 1–4 kHz (rel.) | −11,7 dB | −14,5 dB | −13,4 dB |
| Banda 4–8 kHz (rel.) | −14,3 dB | −18,3 dB | −22,1 dB |
| Velocidad (vocales/s) | 4,8 | 4,8 | 4,6 |

## 5. Dirección de interpretación (cómo escribir para esta voz)
- Párrafos de 1 a 4 frases por toma. El motor hace la prosodia interna mejor que con frases sueltas.
- Las pausas entre párrafos las decide el guion según el sentido: 0,5–0,9 s. Sin silencios automáticos tras cada frase.
- Preguntas: terminar en «?» y evitar que la pregunta sea la última de una frase larga (el motor tiende a cerrarla en tono de afirmación).
- Velocidad natural del motor: **no se aplica cambio de tempo ni de tono** (la norma 0,90–0,92x queda sustituida por esta especificación).
- Cifras, años y siglas, siempre en letra en el campo `voz` (ver el diccionario).

## 6. Producción
- Bruto: WAV de 24 bits, sin compresión, sin reverberación, solo paso alto a 60 Hz y una ganancia global única (las frases no se normalizan una a una).
- En la mezcla: control de sibilancia solo si hace falta (la española mide −5 dB 5–9 kHz/1–4 kHz, sin exceso), compresión suave 2:1 y −14 LUFS / ≤ −1,8 dBTP finales según el manual.

## 7. Archivos
- Masters WAV: rama `salidas-identidad-idv1b` (A en inglés y variantes), `salidas-identidad-idv3` (A3 en español), `salidas-identidad-idv2` (C) y `salidas-identidad-idv4b` (matriz final de identidad).
- Muestras MP3 ligeras: `/mnt/project-files/voz_identidad/muestras/`.
- Diccionario: `DICCIONARIO_PRONUNCIACION.md`.

## 8. Derechos
- Modelo: Apache 2.0, que permite el uso comercial y la monetización.
- Referencias: voces sintéticas diseñadas por texto, sin la voz de ninguna persona real ni de ningún creador. Las instrucciones de diseño no nombran a nadie.
- Herramientas de medida: faster-whisper (MIT) y Resemblyzer (Apache 2.0), solo para analizar.
- La voz es sintética: nunca se presentará como humana. YouTube exige la etiqueta de contenido alterado o sintético cuando el contenido realista podría confundirse con una persona o un hecho reales. Un narrador sintético original no aparece en su lista de casos obligatorios. Aun así, se recomienda añadir una línea de transparencia en la descripción; la decisión es de Ilias.

## 9. Limitaciones conocidas
- Sin control de énfasis palabra a palabra ni de estilo por instrucciones en el modo clon.
- El español conserva algo más de aspereza (jitter 3,3 % frente a 2,7 %) y algo menos de brillo que el inglés.
- Los nombres raros pueden variar de una toma a otra (Kvitøya, Andrée): aplicar siempre el diccionario y revisar.
- Una actualización del modelo o del paquete puede cambiar la voz. Antes de usar otra versión, se hace la prueba de continuidad (matriz de identidad con `voz/qwen/comparar.py` contra estas muestras: Resemblyzer ≥ 0,98 en el mismo idioma).
