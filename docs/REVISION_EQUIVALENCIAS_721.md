# Revisión de correspondencias múltiples y estructurales — caso 721

26 de octubre de 2026. Se revisa el TEA-X de la entrega `721-PP-012-M_20261026-150728`, el CSV S4 y los manuales 7SJ62/63/64 V4.6 y 7SK82/85 V06. La revisión no cambia el archivo nativo.

## Qué confirma la hipótesis

Hay 27 escrituras aplicadas donde se combinan dos o más parámetros de S4 antes de escribir un ajuste S5. Ejemplos:

- 0112 (familia IEC) + 1211 (característica) determinan Type of character. curve.
- 0113 (disponibilidad DMT) + 1301 (habilitación global) + 1304 (umbral) determinan Mode de la primera etapa de tierra.
- 0131 + 3101 + 3109 determinan Mode de la etapa de tensión residual V0.

Esto demuestra correspondencias de varios parámetros S4 hacia un ajuste S5. Algunos de esos parámetros también se usan en otras escrituras: no son relaciones exclusivas de tres a uno en todo el equipo.

## Resultado sobre los 23 pendientes de escritura

| Revisión | Direcciones | Alcance |
|---|---|---|
| Compatible por estructura: 6 | 0115, 0116, 0170, 0172, 0182, 0250A | Las cinco opciones Disabled coinciden con la ausencia de las funciones/bloques identificados en este perfil. 0250 OFF coincide con una función trifásica y entradas IA, IB e IC, conservando L2. |
| Indicio parcial: 4 | 0240, 0280, 0402, 8315 | La estructura proporciona parte de la evidencia, pero no demuestra todas las conexiones, la supervisión, el alcance de registro o la resolución. |
| Equivalencia no demostrada: 13 | 0190, 0191, 0211A, 1213A, 1313A, 1224, 3130, 3122, 3126, 0640 y las tres opciones/temporizaciones Flx restantes | Faltan correspondencias o pruebas de hardware, lógica, temporización, medida y HMI. |

Compatible por estructura se limita al inventario exportado y a los identificadores reconocidos del perfil. No descarta lógicas equivalentes en CFC, no garantiza todas las denominaciones de otra versión y no es aceptación funcional. En particular, 0116 no debe apagar la protección sensible 67Ns, que es una función distinta y sigue activa según S4.

## Una función puede existir sin tener parámetros Setting

El archivo contiene FNType_OMV_Energy_3ph con señales de energía, pero sin elementos Setting. El índice usado para buscar ajustes no mostraba esa función porque no contiene ajustes editables. Se revisa ahora el XML completo para no confundir una función sin ajustes con una función ausente.

Esto respalda la necesidad de buscar equivalencias estructurales, pero no demuestra que 8315 Standard esté trasladado. El manual S4 p.357 distingue Standard/10/100; el manual S5 p.1139 explica contadores y transferencia. Los ajustes Energy restore/interval no son una prueba de resolución equivalente.

## Coherencia de la conexión de TP

El mismo archivo declara:

- VT connection del punto trifásico: `2 ph-to-ph volt. + VN`.
- MeasuringPoint connectionType: `3 ph-to-gnd voltages`.

Las dos declaraciones son diferentes. Debe comprobarse cómo las resuelve DIGSI 5 al importar; no se acredita equivalencia de conexiones usando solo la presencia de MUVoltage_3ph. No se modifica automáticamente el cableado ni se afirma un resultado de importación que aún no se ha realizado.

## Conteos y trazabilidad

Se conservan 223/246 parámetros con escritura aplicada (90,7 %) y 23 sin transferencia directa. La revisión estructural no aumenta ese porcentaje ni cambia los estados de escritura. El TEA-X de la copia revisada tiene el mismo SHA-256 que el original: `10367c3cd30ac3e8a018e1ec0adb03f682e5b470266bf6954a64f0fb53078f4e`.

La entrega revisada está en `trabajos/revisiones/721-PP-012-M_equivalencias_20261026-152657`. El informe HTML/Word y los Excel incorporan las 23 revisiones individuales, las 27 combinaciones y el hallazgo de TP. La generación de futuros informes incluye la misma revisión automáticamente. La comprobación de Word es de contenido; no se ha revisado visualmente toda su paginación.

Validación: 3 pruebas nuevas de la revisión, 3 regresiones focalizadas y 1 prueba de generación del flujo completo pasadas. Se comprueba que una función sin Settings no se declare ausente, que la falta de la fase IB impida acreditar selección trifásica, que el análisis no se extienda a otra familia y que el TEA-X y los estados originales no cambien.
