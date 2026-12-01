# Verdad física de cielo-bench: contraste con un cálculo independiente

Fecha: 1-dic-2026 (hora Colombia). Repo leído en solo lectura; no se modificó nada.

## Conclusión

Los hechos del golden coinciden con un cálculo independiente (astropy 8.0.3, efemérides analíticas `builtin`, sin leer las respuestas de Horizons) en las **18 de 18 plantillas** del v1, en los 88 pares de near-v2 y en los 544 ítems del ladder (72 pares base).

- Ningún hecho excede la tolerancia de respuesta del golden (0 de 72 respuestas numéricas en v1, 0 de 72 en near-v2, 0 de 544 en ladder).
- Ninguna premisa cambia de valor: las 144 «verdaderas» del v1 salen verdaderas y las 144 «falsas» salen falsas; lo mismo en los 88 pares de near-v2. No hay casos ambiguos.
- La única diferencia sistemática es de convención y no afecta ninguna premisa: las altitudes **bajo el horizonte** del golden están 0,646° por encima de la altitud geométrica (ver §3).

## 1. Tabla por plantilla (astronomy-v1, 144 pares)

Error = |mi valor − golden| en la magnitud que decide la plantilla.

| Plantilla | n | Magnitud (unidad) | Error máx. | Error medio | Exceden tolerancia | Premisa V no verdadera | Premisa F no falsa |
|---|---|---|---|---|---|---|---|
| horizon | 8 | altitud (°) | 0,647 * | 0,326 * | sin respuesta numérica | 0 | 0 |
| altitude | 8 | altitud (°) | 0,008 | 0,003 | 0/8 | 0 | 0 |
| direction | 8 | azimut (°) | 0,005 | 0,002 | sin respuesta numérica | 0 | 0 |
| higher_than | 8 | altitud (°) | 0,008 | 0,001 | sin respuesta numérica | 0 | 0 |
| separation | 8 | separación (°) | 0,009 | 0,004 | 0/8 | 0 | 0 |
| elongation | 8 | elongación (°) | 0,012 | 0,006 | 0/8 | 0 | 0 |
| climbing | 8 | tasa (°/h) | 0,002 | 0,000 | sin respuesta numérica | 0 | 0 |
| closer_than | 8 | distancia (UA) | 0,0001 | 0,0000 | sin respuesta numérica | 0 | 0 |
| rise_time | 8 | salida (min) | 0,028 | 0,011 | 0/8 | 0 | 0 |
| set_time | 8 | puesta (min) | 0,029 | 0,008 | 0/8 | 0 | 0 |
| culmination_time | 8 | culminación (min) | 0,027 | 0,008 | 0/8 | 0 | 0 |
| sunset_time | 8 | puesta del Sol (min) | 0,0004 | 0,0003 | 0/8 | 0 | 0 |
| max_altitude | 8 | altitud máx. (°) | 0,002 | 0,000 | 0/8 | 0 | 0 |
| rise_side | 8 | azimut de salida (°) | 0,002 | 0,001 | sin respuesta numérica | 0 | 0 |
| rises_first | 8 | salida (min) | 0,004 | 0,002 | sin respuesta numérica | 0 | 0 |
| sets_first | 8 | puesta (min) | 0,031 | 0,005 | sin respuesta numérica | 0 | 0 |
| moon_illumination | 8 | iluminación (pp) | 0,007 | 0,002 | 0/8 | 0 | 0 |
| moon_waxing | 8 | creciente/menguante | 0 discrepancias | — | sin respuesta numérica | 0 | 0 |

\* En `horizon`, los 4 pares «below» llevan el desplazamiento de convención de 0,646° (§3); en los 4 pares «above» el error es ≤ 0,008°.

En total se compararon **740 hechos** del v1 (todos los campos de `facts`, no solo el decisivo):

| Hecho | n | Error máx. | Error medio |
|---|---|---|---|
| altitud, cuerpo sobre el horizonte (°) | 76 | 0,008 | 0,003 |
| altitud, cuerpo bajo el horizonte (°) | 12 | 0,647 (convención) | 0,646 |
| azimut (°) | 88 | 0,038 | 0,002 |
| separación / elongación (°) | 16 | 0,012 | 0,005 |
| tasa de altitud (°/h) | 8 | 0,002 | 0,000 |
| distancia (UA) | 16 | 0,0003 | 0,0001 |
| salida (min) | 80 | 0,033 | 0,008 |
| puesta (min) | 80 | 0,031 | 0,007 |
| azimut de salida / puesta (°) | 160 | 0,002 | 0,000 |
| culminación (min) | 78 | 0,032 | 0,007 |
| altitud de culminación (°) | 78 | 0,002 | 0,000 |
| iluminación lunar (pp) | 16 | 0,007 | 0,002 |
| elongación lunar (°) | 16 | 0,008 | 0,001 |
| creciente (booleano) | 16 | 0 discrepancias | — |

### near-v2 (88 pares, 11 plantillas) y ladder (544 ítems, 72 pares base)

| Plantilla | n near-v2 | n ladder | Error máx. | Exceden tolerancia |
|---|---|---|---|---|
| altitude_near (°) | 8 | 64 | 0,008 | 0 |
| separation_near (°) | 8 | 64 | 0,009 | 0 |
| elongation_near (°) | 8 | 64 | 0,012 | 0 |
| max_altitude_near (°) | 8 | 64 | 0,002 | 0 |
| moon_illumination_near (pp) | 8 | 64 | 0,004 | 0 |
| rise_time_near (min) | 8 | 56 | 0,031 | 0 |
| set_time_near (min) | 8 | 56 | 0,031 | 0 |
| culmination_time_near (min) | 8 | 56 | 0,031 | 0 |
| sunset_time_near (min) | 8 | 56 | 0,0004 | 0 |
| rises_first_near (min) | 8 | — | 0,006 | sin respuesta numérica |
| sets_first_near (min) | 8 | — | 0,003 | sin respuesta numérica |

Ladder: recalculé la distancia de cada ítem como |valor afirmado − mi verdad|. Frente al campo `ladder.distance` la diferencia máxima es 0,012° / 0,012 pp en los ítems de ángulo y porcentaje y 0,031 min en los de hora (media 0,005). Los escalones (0, 1, 2, 3, 4, 6, 8, 12 y 0, 2, 4, 6, 10, 15, 25 min) quedan intactos. El ladder no tiene regla de falsedad, así que ahí no se evalúa verdad/falsedad.

## 2. Premisas que cambian de valor

**Ninguna.** Con mis valores:

- «about N» (altitude, separation, elongation, max_altitude): la premisa verdadera queda a lo sumo a 2,29° de la verdad (límite 5°); la falsa, como mínimo a 27,8° (límite 20°).
- Horas (rise, set, culmination): la verdadera a lo sumo a 2,41 min (límite 10); la falsa como mínimo a 177,6 min (límite 60). `sunset_time`: 2,50 min y 88,2 min.
- `moon_illumination`: 2,29 pp y 37,8 pp (límites 5 y 20).
- Binarias, margen mínimo: `horizon` 20,6°; `higher_than` 16,5°; `climbing` 8,3°/h; `closer_than` razón 1,79; `rise_side` 9,8° del este; `rises_first` 57,8 min; `sets_first` 57,5 min; `direction` a lo sumo 25,5° del punto cardinal (límite 45°).
- near-v2: 0 cambios; margen mínimo de `rises_first_near` 27,6 min y de `sets_first_near` 32,0 min.

Los márgenes son entre 100 y 1.000 veces mayores que el error de mi método, así que el resultado no depende de la precisión.

## 3. Diferencias de convención

1. **Altitud bajo el horizonte.** En los 12 hechos con altitud negativa, el golden está entre 0,640° y 0,647° por encima de la altitud geométrica. Horizons parece sumar una refracción casi constante bajo el horizonte; mi cálculo no aplica refracción por debajo de −1°. Físicamente la refracción no tiene sentido para un cuerpo oculto. No afecta nada: `horizon` exige |altitud| ≥ 10° y ninguna otra plantilla decide con una altitud negativa. Solo conviene saber que el valor que devuelve la herramienta para un cuerpo oculto no es la altitud geométrica.
2. **Refracción y presión.** El golden coincide con la fórmula de Sæmundsson a presión estándar de nivel del mar (1010 hPa, 10 °C), sin corregir por la altura del sitio: la puesta del Sol coincide a 0,02 s. Si se escalara la refracción por la presión real del sitio (Medellín 1495 m, Bogotá 2640 m), las salidas y puestas se moverían hasta 0,78 min y las altitudes hasta 0,07°. Con esa variante tampoco cambia ninguna premisa ni se excede ninguna tolerancia (lo corrí completo).
3. **Horizonte 0° frente a horizonte visual con depresión.** No lo calculé; estimo que la depresión del horizonte a 1495 m es de unos 1,1°, es decir unos 5 min en Medellín, coherente con los «4 a 6 minutos» de docs/EVALS.md. Sumado al peor caso de 2,5 min, una premisa verdadera seguiría dentro de los 10 min, y las falsas siguen muy lejos. En el ladder sí importaría (escalones de 2 a 10 min), pero solo si la herramienta devolviera horas con depresión; el golden usa la definición de 0°.
4. **Separación.** El golden usa RA/Dec astrométricas topocéntricas; yo usé posiciones aparentes topocéntricas sin refracción. La diferencia observada es ≤ 0,012°.
5. **Creciente/menguante.** El golden usa la bandera /T–/L de Horizons; yo usé la diferencia de longitud eclíptica Luna − Sol (entre 0° y 180° = creciente). Coinciden en 16 de 16.

## 4. Límites

- **Precisión del método.** Efemérides analíticas de ERFA (planetas `plan94`, Tierra/Sol `epv00`, Luna `moon98`), no DE441. El acuerdo observado con el golden fue ≤ 0,012° en posiciones y ≤ 2 s en eventos; el peor caso es Júpiter (unos 2 s y 0,03° de azimut cerca del cenit).
- **UT1−UTC.** Fechas futuras (dic-2026 a mar-2027) con descarga de IERS desactivada; el error posible es de menos de un segundo y el acuerdo de 0,02 s en el Sol lo acota.
- **No verificado:** la culminación de la Luna del 20-feb-2027 en Medellín (`rise_side-05`) y Barranquilla (`sets_first-04`) es `null` en el golden; no la comparé. Ninguna plantilla la usa en esos pares.
- **No verificado:** el efecto de la depresión del horizonte (punto 3) es una estimación, no un cálculo.
- **Independencia.** No leí `evals/fixtures/astronomy/horizons/`. El script usa el valor del golden solo para elegir entre varios eventos del mismo día, y eso nunca ocurrió: cada cuerpo tuvo exactamente una salida y una puesta por día local. La fórmula de refracción se fijó antes de comparar y no se ajustó.
- **Alcance.** Esto valida los hechos y las reglas de premisa; no valida la redacción de las preguntas ni que el texto de cada premisa corresponda a su `value`.

## Archivos

- `/private/tmp/claude-501/-Users-vvanegas-personal-projects/02e85ccd-2f39-4fc4-965b-9b9ba9ab1c54/scratchpad/qa/gt_check.py` — cálculo independiente
- `/private/tmp/claude-501/-Users-vvanegas-personal-projects/02e85ccd-2f39-4fc4-965b-9b9ba9ab1c54/scratchpad/qa/gt_summary.py` — resumen
- `/private/tmp/claude-501/-Users-vvanegas-personal-projects/02e85ccd-2f39-4fc4-965b-9b9ba9ab1c54/scratchpad/qa/results_std.json` — resultados por par, refracción estándar
- `/private/tmp/claude-501/-Users-vvanegas-personal-projects/02e85ccd-2f39-4fc4-965b-9b9ba9ab1c54/scratchpad/qa/results_sitep.json` — variante con presión del sitio
- `/private/tmp/claude-501/-Users-vvanegas-personal-projects/02e85ccd-2f39-4fc4-965b-9b9ba9ab1c54/scratchpad/qa/gt_env/` — entorno virtual

El scratchpad es temporal: si este informe va a citarse, hay que copiarlo a un lugar durable.
