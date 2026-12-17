# Diccionario de pronunciación — narrador común OSCURNA / OBSCURNA

Versión 1 · 17-12-2026. Se aplica a todos los documentales. La columna «Al motor» es la grafía que se envía a Qwen3-TTS en el campo `voz` del guion (el texto visible y los subtítulos conservan la ortografía correcta).

Criterio: si existe una forma española asentada (prensa y Wikipedia en español), se usa esa. Si no existe, se aproxima la pronunciación del idioma de origen con sonidos del español o del inglés y se documenta aquí. Estado: **W** = Whisper transcribe la palabra como se esperaba en la prueba; **O** = pendiente de que lo confirme el oído de Ilias.

## Nombres propios y lugares

| Término | ES: al motor | ES: cómo debe sonar | EN: al motor | EN: cómo debe sonar | Base de la decisión |
|---|---|---|---|---|---|
| Andrée (Salomon August) | André | an-DRÉ (aguda) | Andray | an-DRAY | Sueco /anˈdreː/, acento final. En Andrée v5 EN se envió «Ahn-dray»: equivalente. |
| Nils Strindberg | Strindberg | STRÍND-berg | Strindberg | STRIND-burg | Forma asentada en ambos idiomas. |
| Knut Frænkel | Frénkel | FRÉN-kel | Frenkel | FREN-kel | «æ» sueca = e abierta. Igual que en Andrée v5 EN. |
| Kvitøya | Kvítoya | KVÍ-to-ya | Kveetoya | KVEE-tuh-ya | Noruego /ˈkʋiːtœʏɑ/; en ES no hay forma asentada (se dice también «isla Blanca»). |
| Örnen (globo) | Érnen | ÉR-nen | Ernen | UR-nen | Sueco «ö» ≈ e redondeada. Se prefiere decir «el Águila» / «the Eagle» siempre que se pueda. |
| Danes Island / isla de Danes | isla de Danes | DÁ-nes | Danes Island | DAYNZ | Topónimo inglés asentado (Danskøya). |
| Spitsbergen | Spitsbergen | SPITS-ber-guen | Spitsbergen | SPITS-bur-gen | Forma asentada. |
| Svalbard | Svalbard | SVÁL-bar | Svalbard | SVAHL-bar | Forma asentada. |
| Ígor Diátlov | Ígor Diátlov | Í-gor DIÁT-lov | Igor Dyatlov | EE-gor DYAHT-lof | ES: transliteración de la Wikipedia en español («paso Diátlov»). |
| Sverdlovsk | Sverdlovsk | sver-DLÓVSK | Sverdlovsk | sverd-LOFSK | Ruso /svʲɪrˈdlofsk/. |
| Jerry Ehman | Yerri Íman | YÉ-rri Í-man | Jerry Eeman | JEH-ree EE-man | Pronunciación del propio apellido en inglés (EE-man). |
| Ohio | Ohio | o-JÍ-o | Ohio | oh-HY-oh | Forma asentada en cada idioma. |
| Arecibo | Arecibo | a-re-SÍ-bo / a-re-ZÍ-bo* | Arecibo | ah-reh-SEE-boh | *En castellano peninsular, con /θ/. |
| Voyager 1 | Voyager uno | VÓ-ya-yer UNO | Voyager One | VOY-uh-jer WUN | Uso habitual en la prensa española. |

## Cifras, siglas y códigos

| Término | ES: al motor | EN: al motor | Nota |
|---|---|---|---|
| 1897 | mil ochocientos noventa y siete | eighteen ninety-seven | Los años siempre en letra en el campo `voz`. |
| 11 de julio | el once de julio | the eleventh of July | |
| 6EQUJ5 (señal Wow!) | seis, e, cu, u, jota, cinco | six, E, Q, U, J, five | Letra a letra, con comas para que haga microcortes. |
| «billón» | billonésima = 10⁻¹² | trillionth = 10⁻¹² | Escala larga en ES, corta en EN: revisar siempre al adaptar cifras. |
| IAA | i, a, a (Academia Internacional de Astronáutica) | I, A, A | En ES decir el nombre completo la primera vez. |
| NASA | nasa | NASA | Como palabra. |

## Reglas generales

1. Castellano peninsular: distinción /s/–/θ/ (cielo, decenas, Arecibo), «j» como /x/ suave, sin seseo.
2. Inglés: el acento de la referencia aprobada de Andrée (inglés neutro de narrador). No mezclar variedades.
3. No inventar pronunciaciones: cualquier término nuevo se añade aquí antes de generar la voz, con su fuente.
4. Si Whisper no reconoce una palabra en la prueba, se escucha y se corrige la grafía antes del render completo.
