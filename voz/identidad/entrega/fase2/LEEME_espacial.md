# Muestras de voz más humana — misma voz ES B (22-12-2026)

Ninguna narración entregada se ha tocado. La v3 sigue intacta. Son fragmentos sueltos para comparar de oído.

## Qué escuchar
- `comparar_actual_M1_M2/`: cada archivo tiene los tres seguidos, con 1,3 s de silencio entre ellos: **actual → M1 → M2**. Es lo más rápido.
- `M1_toma_continua/` y `M2_toma_continua_mas_variacion/`: los mismos fragmentos por separado.
- La voz actual por separado está en `../voz_actual/`.
- Todo va a la misma sonoridad (−18,5 LUFS) para que el volumen no influya.

## Qué cambia
- **Actual**: cada frase se generó por separado y se unió con una pausa fija (155 de 205 pausas miden exactamente 0,65 s). Por eso suena a sucesión de grabaciones.
- **M1, toma continua**: cada pasaje sale en una sola toma, con las pausas que pone la propia voz. Misma referencia y mismos ajustes que la v3. El texto no cambia.
- **M2, toma continua con más variación**: igual que M1, pero con un muestreo algo más libre. Se generaron 4 tomas y se eligió la más expresiva entre las que conservan el timbre.

## Medido (no escuchado)
Media de los 10 fragmentos:

| | Actual | M1 | M2 |
|---|---|---|---|
| Recorrido de entonación por frase | 4,2 st | 5,4 st | 5,0 st |
| Variedad melódica entre frases | 0,80 st | 0,98 st | 1,11 st |
| Pausa media | 0,64 s | 0,50 s | 0,48 s |
| Duración media | 18,8 s | 17,3 s | 17,5 s |
| Parecido de timbre con la voz actual | — | 0,985–0,988 | 0,985–0,988 |

## Veredicto honesto
- La mejora es **moderada y real en el ritmo**: desaparecen las pausas clónicas y las ideas se enlazan. También hay algo más de movimiento melódico.
- **El timbre se conserva** (por encima de 0,98, que equivale a «mismo hablante»).
- **ES B tiene un techo**: el modelo que la genera copia el estilo de su grabación de referencia y no admite indicaciones como «con curiosidad» o «más tenso aquí». La cola de las frases apenas mejora (alargamiento final 0,73 → 0,72 → 0,66).
- Está en marcha un tercer método (M3, «referencia viva»: la misma voz partiendo de una toma suya más expresiva). Si mejora, se añade aquí como `M3_referencia_viva/`.

Solo tú puedes decidir de oído. Si M1 o M2 te convencen, lo siguiente sería renarrar por escenas completas con la misma voz, en una versión nueva y sin tocar la v3.
