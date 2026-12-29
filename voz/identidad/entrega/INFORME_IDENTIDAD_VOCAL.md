# Informe final: identidad vocal común OSCURNA / OBSCURNA
17-12-2026 · Pruebas independientes: no se ha tocado ningún documental, no se ha sustituido ninguna voz aprobada, no se ha pagado nada, no se ha publicado nada y no se ha borrado nada.

**Aviso importante:** no puedo escuchar audio. Todo lo que sigue se apoya en mediciones: Praat para tono, timbre y espectro; Whisper para inteligibilidad e idioma; dos codificadores de hablante independientes para la identidad. Las notas de naturalidad e interpretación son estimaciones a partir de esas medidas, no una escucha. La voz no se puede dar por aprobada hasta que la escuches tú.

## 1. Motor utilizado
Qwen3-TTS 1.7B (Base para clonar y VoiceDesign para diseñar), Apache 2.0, ejecutado en CPU en GitHub Actions dentro del repositorio atlas-neon-legal. Para las pruebas creé un flujo nuevo e independiente (`voz_identidad.yml` + `voz/qwen/identidad.py`), así que el `qwen.py` de producción no cambia.

## 2. Capacidades reales (comprobadas en el código del paquete y en la ficha del modelo)
- Diez idiomas, entre ellos español e inglés.
- Crear voces originales: **sí**, describiéndolas por texto (VoiceDesign).
- Clonar desde una referencia de dos formas: **ICL** (copia timbre, prosodia y acento de la referencia) y **solo huella x-vector** (copia solo el timbre).
- **El mismo hablante en otro idioma: sí, con la huella x-vector.** Es la función que permite una identidad bilingüe de verdad.
- Control de interpretación: el modelo Base no lo tiene (sin instrucciones de estilo ni énfasis por palabra). VoiceDesign sí acepta instrucciones, pero cada generación es un hablante distinto.
- Formato nativo de 24 kHz mono. Es gratuito y no tiene límite de duración salvo el tiempo de CPU (unos 40–60 min por 2,5 min de prueba con 3 tomas).

## 3. Situación de partida (análisis de las voces aprobadas reales)
Analicé 6 min de la narración real de Andrée v5 (voz A) y 9 min de Exp04 en español:
- Inglés (voz A): F0 de 94 Hz, rango de 6,6 semitonos, voz algo texturada (HNR de 7,9 dB) y con brillo.
- Español actual (ref_vox4_l2, diseñada como «divulgador de economía, Madrid»): F0 de 86 Hz, rango de 5,4 semitonos (más plana) y agudos apagados (−20 dB en 4–8 kHz, −31 dB en 8–12 kHz).
- **Son dos voces distintas.** Con Resemblyzer, el parecido entre la narración inglesa y la española aprobadas es de **0,665**. Como referencia, dos fragmentos del mismo hablante en el mismo idioma dan 0,985–0,99. Hoy no existe una identidad compartida: son dos narradores parecidos.

## 4. Diseño de la identidad
Regla 9: la voz aprobada de Andrée no se descarta, así que se usó como ancla. La identidad común es su huella de hablante. En inglés se mantiene tal cual. En español la dice el mismo hablante con pronunciación nativa. Como control se probaron otros dos candidatos de la misma dirección (masculino, medio-grave, cálido, cercano):

| Candidato | Origen | Inglés | Español |
|---|---|---|---|
| **A** | Voz A de Andrée (ref_obscurna_en_b) | ICL, igual que en producción | Solo huella x-vector y, tras el afinado, ICL con una referencia española del mismo hablante (A3) |
| B | Voz ES aprobada (ref_vox4_l2) | Solo huella x-vector | ICL, igual que en producción |
| C | Voz nueva diseñada desde tu ficha de casting (6 tomas de diseño; elegida la 3, la más limpia y cálida) | ICL | Solo huella x-vector |

Variante técnica descartada, **Ai**: el español copiando la referencia inglesa (ICL). Whisper solo identifica español el **64 %** de las veces (mínimo 47 %). El acento inglés se cuela, como era de esperar. Queda en la muestra 08 como prueba.

Todos los candidatos leyeron los mismos textos: el texto de casting de tu punto 11 y una prueba de 8 párrafos (hechos, pregunta, ciencia, revelación, emoción, frase larga, nombres propios y conclusión), escrita en cada idioma con el mismo contenido. Unos 2,5–3 min por candidato e idioma.

## 5. Diferencias encontradas (medidas)
| | Inglés F0 | Español F0 | Parecido entre idiomas (Resemblyzer) | Español reconocido como español | Observación |
|---|---|---|---|---|---|
| A (EN + A3) | 94 Hz | 93 Hz | **0,873** | 99 % | Mismo tono en los dos idiomas. El inglés es idéntico a Andrée (0,988 frente a la producción). |
| B | 103 Hz | 88 Hz | 0,726 | 99,5 % | Al pasar al inglés sube 15 Hz y cambia de carácter. |
| C | 103 Hz | 109 Hz | 0,869 | 99 % | Voz muy limpia (HNR 13 dB), pero de agudos apagados y lenta en inglés (3,8 vocales/s). Sustituiría la voz de Andrée. |
| Pareja actual | 94 Hz | 86 Hz | 0,665 | — | Dos voces distintas. |

Lectura: cambiar de idioma baja por sí solo la puntuación del medidor, así que 0,87 entre idiomas indica el mismo hablante. 0,67–0,73 indica hablantes distintos. Un segundo medidor, la huella interna de Qwen, da el mismo orden: A 0,993, C 0,993, B 0,984 y la pareja actual 0,975.

## 6. Voz seleccionada y por qué
**Candidato A: inglés = la voz A de Andrée sin cambios; español = A3, el mismo hablante.**
1. Es el único que mantiene sin cambios la voz inglesa aprobada (regla 9 y regla 13).
2. Es identidad compartida real: la misma huella, la misma F0 (93–94 Hz) y la misma textura. El parecido entre idiomas pasa de 0,665 a 0,873.
3. El español se reconoce como nativo (99 %), cosa que no consigue Ai.
4. C es igual de coherente entre idiomas, pero obligaría a cambiar la voz de Andrée y suena más apagado. B rompe la identidad en inglés.

## 7. Comportamiento en español (A3)
Castellano reconocido al 99 %. Más variación de tono que la voz española actual (8,5 frente a 5,9 semitonos), es decir, menos monótona. Velocidad natural de 4,8 vocales/s, sin cambio de tempo. Algo más áspera que el inglés (jitter 3,3 %).

## 8. Comportamiento en inglés (A)
Igual que la producción de Andrée: 0,988 con Resemblyzer y 0,998 con Qwen frente a la narración real. Inglés al 99 %. Más contenida en tono (2,5 semitonos dentro de la frase): sobria y algo plana en las frases neutras.

## 9. Identidad común
Sí, y es técnica, no una impresión: el mismo hablante sintético (misma huella x-vector) habla los dos idiomas. Lo confirman dos medidores independientes y la F0. No es una coincidencia acústica forzada: no hay cambio de tono, de velocidad ni de formantes.

## 10. Defectos detectados
1. El español con solo la huella (A_es) tenía un **hueco de presencia en 1–4 kHz** de unos 4,5 dB respecto al inglés y graves dominantes (voz más apagada).
2. Ai: acento inglés en el español (descartada).
3. Nombres: Whisper oyó «Quitoya» por Kvitøya y unió «August André». Hay que confirmarlo de oído.
4. Preguntas: en «¿cómo puede desaparecer… y reaparecer treinta y tres años después?» el motor parece cerrar como afirmación (Whisper puntúa la segunda parte como frase). Hay que confirmarlo de oído.
5. Posible pronunciación pegada en «billonésima de vatio» (Whisper: «debatio»). Hay que confirmarlo de oído.

## 11. Correcciones realizadas (problema → cambio → prueba → comparación)
- Defecto 1 → A2: ICL con referencia española del mismo hablante. Mejoró la estabilidad (Qwen 0,993 frente a la referencia), pero la presencia quedó igual (−16,8 dB) → **A3**: la misma referencia con presencia +3 dB a 2,5 kHz y graves −2 dB, aplicados solo a la referencia. Resultado: 1–4 kHz de −16,2 a −14,5 dB y 4–8 kHz de −16,6 a −18,3 dB (más equilibrado), sin perder identidad (0,873 frente a 0,879 de A_es). Todas las versiones se conservan (muestra 07).
- Defecto 2 → descartado el modo ICL entre idiomas.
- Defectos 3–5 → diccionario de pronunciación con grafías para el motor. La corrección fina queda pendiente de tu escucha. No he generado más rondas a ciegas.

## 12. Calidad de audio conseguida
WAV PCM de 24 bits a 48 kHz (motor nativo de 24 kHz), mono, sin música, efectos, compresión ni reverberación. Solo paso alto a 60 Hz y una ganancia global. Sonoridad de la narración en bruto: −20 LUFS con picos a −1,5 dBFS; la variación entre párrafos es de 1,4–3 LU, así que la dinámica natural se conserva. Cero atascos detectados en los 26 párrafos elegidos de A (13 por idioma).

## 13. Limitaciones que persisten
No hay control de énfasis por palabra ni de estilo en el modo clon. La calidad nativa es de 24 kHz. El español es algo más áspero que el inglés. Los nombres raros cambian de una toma a otra. No he podido escuchar nada: falta tu oído.

## 14. Archivos de prueba
Muestras MP3 en `voz_identidad/muestras/` (carpeta del proyecto):
- 00 Continuidad: el mismo narrador en inglés y luego en español (texto de casting)
- 01 A en inglés (voz de Andrée, textos nuevos) · 02 A3 en español (recomendada)
- 03 B en español (voz actual) · 04 B en inglés
- 05 C en inglés · 06 C en español
- 07 Versiones del afinado en español (A_es → A2 → A3) · 08 Descartada: español con acento inglés

Masters WAV, tomas en bruto y métricas por toma: ramas `salidas-identidad-idv1b`, `-idv2`, `-idv3` y `-idv4b` de atlas-neon-legal.

## 15. Configuración para reproducir la voz
Está en `FICHA_IDENTIDAD_VOCAL.md`: referencias con su SHA-256, textos de referencia, modo, semillas, versión del motor y prueba de continuidad.

## 16. Derechos de uso comercial
Modelo Apache 2.0 (uso comercial permitido). Las referencias son voces sintéticas diseñadas por texto: no clonan a ninguna persona ni imitan a ningún creador. Es compatible con la monetización. La voz es sintética y nunca se presentará como humana. Sobre la etiqueta de YouTube, ver la ficha (punto 8).

## Valoración honesta (0–10)
| Área | Nota | Por qué |
|---|---|---|
| Naturalidad | 7,0 | Estimada: sin atascos y con variación de tono razonable, pero sigue siendo síntesis de 24 kHz. Sin tu escucha no puedo dar más. |
| Pronunciación | 7,5 | Idioma nativo reconocido al 99 % en los dos. Algunos nombres raros están por confirmar. |
| Interpretación | 6,5 | El motor no permite dirigir énfasis. El inglés es sobrio y algo plano; el español, algo más vivo. |
| Consistencia | 8,5 | El mismo hablante en los dos idiomas (0,87) y muy estable dentro de cada idioma (0,985–0,988). |
| Calidad técnica | 7,5 | Limpia y sin procesado agresivo. Límite nativo de 24 kHz y algo de aspereza en el español. |

### Puntuación por candidato (12 criterios; las cifras de naturalidad y expresividad son estimaciones medidas, no escuchadas)
| Criterio | A | B | C |
|---|---|---|---|
| Naturalidad humana | 7 | 6,5 | 7 |
| Credibilidad | 7,5 | 7 | 7 |
| Identidad vocal (entre idiomas) | 8,5 | 5 | 8,5 |
| Calidad del timbre | 7 | 6,5 | 7 |
| Claridad | 7,5 | 6,5 | 6,5 |
| Pronunciación | 7,5 | 7,5 | 7,5 |
| Expresividad | 6,5 | 6 | 7,5 |
| Control emocional | 7 | 7 | 7 |
| Ritmo | 7,5 | 7 | 6,5 |
| Consistencia | 8,5 | 6 | 8 |
| Ausencia de artefactos | 7,5 | 7,5 | 8 |
| Adecuación documental (incluye continuidad con Andrée) | 8,5 | 6,5 | 6 |

## Qué falta y quién decide
1. Que escuches 00, 01, 02 y 07 y digas si A3 te convence como el mismo narrador.
2. Si la apruebas: solo afecta a documentales nuevos o a narraciones que decidas regenerar. Exp04 y Andrée siguen con sus voces hasta que digas lo contrario.
3. Si algo suena mal (un nombre, una pregunta, un tramo áspero), dime el minuto y lo corrijo con una prueba concreta, sin rondas a ciegas.
