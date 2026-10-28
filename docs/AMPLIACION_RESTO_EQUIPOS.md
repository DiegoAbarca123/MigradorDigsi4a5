# Ampliación de perfiles de migración

> **Revisión posterior:** los manuales recibidos después de esta prueba cambiaron la evaluación de la sobrecorriente de tierra del 7SJ85. El resultado vigente se documenta en `docs/REVISION_MANUALES_PRINTOUTS.md`. Las cifras y TEA-X de esta página corresponden a la prueba anterior y no deben tomarse como estado actual.

Se han ampliado las reglas de los perfiles 7SJ64→7SJ85, 7SJ80→7SX80 y 7UT63→7UT86. La evidencia y los resultados se refieren exclusivamente a los archivos de prueba disponibles y a las funciones que contienen. Los TEA-X siguen siendo experimentales: las rutas, la lógica, la importación y el comportamiento del relé requieren verificación.

| Perfil | Participan en reglas aplicadas antes | Participan ahora | Pendientes o parciales | Informe nuevo |
|---|---:|---:|---:|---|
| 7SJ64→7SJ85 | 36/109 | 52/109 | 57 | [Informe](../trabajos/migraciones/7SJ642_V4.7_Var_S_TAG_20261027-233539/informe_migracion.html) |
| 7SJ80→7SX80 | 32/137 | 49/137 | 88 | [Informe](../trabajos/migraciones/INCOMING_52-3_20261027-233746/informe_migracion.html) |
| 7UT63→7UT86 | 33/162 | 70/162 | 92 | [Informe](../trabajos/migraciones/INCOMING_3000A_52-1_20261027-233930/informe_migracion.html) |

El contador incluye parámetros que actúan como condición de una regla conjunta. No equivale al porcentaje de migración funcional completa. Las cifras de pendientes incluyen resultados parciales; excluyen la trazabilidad independiente de señales y CFC.

## Equivalencias ampliadas y límites

- **7SJ85:** el TEA-X contiene el bloque `Circuit breaker 1 > 50BF Ad.CBF 1`. Se trasladan habilitación, umbral de fase y temporización T2 a partir de 0170/7001, 7006 y 7005. El manual local 7SJ62-64, página PDF 272, describe 7005 como temporización de disparo de fallo de interruptor; el manual local 7SJ82-85 V07, página PDF 808, describe T2 como temporización del disparo de reserva. Aún deben comprobarse las señales de arranque, contactos y disparos; estas reglas no traducen la lógica de la matriz.
- **7SJ85:** se escriben umbrales, tiempos, métodos y curva de la sobrecorriente de tierra disponible. No se ha demostrado que el bloque de destino use la misma corriente residual calculada `3 I0` que el ajuste 0613; la habilitación y la conexión física de tierra requieren comprobación. Una coincidencia de valores en la referencia no demuestra esa conexión.
- **7SX800:** se trasladan valores de la réplica térmica que pueden identificarse (constante en minutos convertida a segundos, factor K y umbrales de alarma), y la supervisión de simetría de tensión y corriente. La función térmica se desactiva cuando el origen está OFF; no se habilita automáticamente para ON mientras falte validar la réplica y sus dependencias. La entrada de tierra sigue pendiente de comprobar.
- **7SX800:** se trasladan el intervalo de demanda con un subperiodo, la visualización de fallas y los desplazamientos horarios. El cambio de horario se desactiva si 0669 está OFF; ON queda pendiente mientras no se traduzcan las fechas de cambio. El [manual Siemens 7SJ80, sección 2.1](https://support.industry.siemens.com/cs/attachments/109742521/7SJ80xx_Manual_A9_V990903_us.pdf) describe 0669 a 0679 y sus unidades.
- **7UT86:** se trasladan ajustes de supervisión de corriente a cada uno de los dos puntos de medida, supervisión de tensión, registro de faltas, sobretensión y parámetros identificables de diferencial. El estado OFF global del diferencial se mantiene en ambas etapas; los ajustes de característica, relaciones de corriente y conexiones siguen requiriendo revisión.
- **7UT86:** los ciclos de estabilización y bloqueo cruzado 1262, 1263 y 1272 se convierten usando la frecuencia nominal 0270. Solo se escribe el resultado si es representable con paso de 0,01 s; la frecuencia es una dependencia y no se contabiliza como ajuste transferido por esta conversión. El manual Siemens [7UT613/63x, capítulo 2.2](https://cache.industry.siemens.com/dl/files/422/109743422/att_961594/v1/7UT613x_Manual_A2_V046004_en.pdf) describe los parámetros de arranque, la segunda armónica y los tiempos en ciclos.
- Las pendientes de la característica diferencial no se completan por semejanza de cifras: las pendientes y puntos de referencia pueden expresarse con convenciones y bases distintas. El manual Siemens [7UT6x, capítulo 2.2](https://cache.industry.siemens.com/dl/files/415/109743415/att_903739/v1/7UT6x_Manual_A5_V040400_en.pdf) describe las ramas y la corriente de estabilización; falta documentar y comprobar su transformación contra el manual y firmware exactos de 7UT86.

Los tres archivos de referencia también se usaron como plantilla para estas pruebas, por lo que los valores heredados y las coincidencias no son validación independiente. La auditoría verifica la ejecución de las reglas, no las conexiones físicas ni la equivalencia de toda la protección.
