# Revisión de manuales y printouts de los cuatro equipos

Se revisaron los seis manuales aportados y los printouts disponibles para orientar correspondencias concretas. La comparación documental se centra en las diferencias y funciones descritas aquí; no se ha realizado una comparación automática exhaustiva de todas las páginas, señales y valores de los PDF. Los printouts correspondientes se han adjuntado a las nuevas pruebas. Ningún TEA-X generado está aprobado para puesta en servicio o importación validada en DIGSI 5.

| Perfil | Parámetros que participan en reglas aplicadas | Pendientes o parciales | Informe de la nueva prueba |
|---|---:|---:|---|
| 7SJ64 → 7SJ85 | 40/109 | 69 | [Informe](../trabajos/migraciones/7SJ642_V4.7_Var_S_TAG_20261027-235532/informe_migracion.html) |
| 7SJ62 → 7SK82 | 223/246 | 23 | [Informe](../trabajos/migraciones/721-PP-010-M_20261027-235654/informe_migracion.html) |
| 7SJ80 → 7SX800 | 49/137 | 88 | [Informe](../trabajos/migraciones/INCOMING_52-3_20261027-235730/informe_migracion.html) |
| 7UT63 → 7UT86 | 72/162 | 90 | [Informe](../trabajos/migraciones/INCOMING_3000A_52-1_20261027-235744/informe_migracion.html) |

Estos conteos incluyen parámetros que intervienen en reglas conjuntas y no representan el porcentaje de migración funcional completa. Las asignaciones y el CFC no se consideran traducidos por el mero hecho de que existan en la plantilla. En 7SJ85, 7SX800 y 7UT86 se usa el mismo TEA-X como plantilla y referencia; no hay validación independiente de los valores heredados.

## Identificación de printouts

- El PDF `EB1 - 742-RP-001 (PO).pdf`, página PDF 4, identifica un **7UT86 - 742-RP-001**. No corresponde al TEA-X de 7SJ85. La identificación anterior de 742-RP-001 como TAG del 7SJ85 debe considerarse corregida.
- En la misma carpeta se encontró `EB1 - 742-RP-001 sin tag (PO).pdf`, página PDF 4, que identifica **7SJ85 - 742-RP-001 SIN TAG**, coherente con el nombre del TEA-X facilitado. El CSV de origen no aporta un TAG completo; el identificador físico sigue sin confirmar. Se usó este printout para la prueba 7SJ85.
- Los printouts `721-PP-010-M`, `Incoming 52-3` e `incoming 52-1` identifican respectivamente 7SK82, 7SX800 y 7UT86. La identidad del 7SK82 sigue pendiente de contraste porque los MLFB de su CSV y DEX no coinciden.

## Hallazgos de sobrecorriente de tierra

El CSV del 7SJ64 indica `3I0 (calculated)` en 0613. El TEA-X 7SJ85 tiene una función de tierra básica. El manual 7SJ82-85 V07, páginas PDF 379-380, explica las opciones IN medido y 3I0 calculado e indica que el selector de medida no está disponible en la función básica. Por ello se retiraron las reglas que escribían umbrales, retardos y curva de tierra en ese bloque. En la prueba anterior 52 parámetros figuraban como participantes; en la nueva son 40, porque ya no se cuenta como transferencia una correspondencia cuya entrada no se ha demostrado.

Para completar esa protección hay que identificar o incorporar una función S5 compatible con la selección `3I0 calculado`, verificar su fuente de medida y conexiones, y luego trasladar y ensayar las etapas. El archivo de referencia puede conservar ajustes o estados heredados: no se considera funcionalmente validado.

En el 7SX800, el origen indica IE medida, mientras que la configuración de TC de la referencia indica `3-phase`. El manual 7SX800 V08.70 también documenta la selección de medida y su dependencia del tipo de conexión; debe verificarse la entrada efectiva antes de habilitar etapas de tierra equivalentes.

## Protección diferencial del transformador

Los manuales 7UT6x, página PDF 137, y 7UT85-86-87 V04, páginas PDF 374-375 y 391-392, describen los umbrales, ramas y bases de la característica. El manual S5 dice expresamente que el procedimiento de estabilización cambió respecto de SIPROTEC 4 y recomienda una pendiente mayor. S4 describe una corriente de estabilización basada en suma; S5 utiliza la mayor corriente de punto de medida. No se deduce una transformación universal de pendientes para todos los estados de falla por una simple coincidencia numérica.

Se agregaron las reglas 1221 → `I-DIFF > Threshold` y 1231 → `I-DIFF fast > Threshold`: ambos umbrales se refieren a la corriente nominal del objeto. No se activan las etapas a partir de estos ajustes latentes. Las direcciones 1241, 1242, 1243, 1244, 1251 y 1261 quedan como candidatas con verificación explícita de la característica, bases y ensayos; no se copian directamente.

El printout `incoming 52-1`, página PDF 26, muestra diferencial normal **OFF**, umbral 0,3, pendiente 1 de 0,5, pendiente 2 de 0,95 y diferencial rápida **OFF** con umbral 13,7. El TEA-X de referencia, en cambio, tenía la etapa rápida **ON**. El generado la deja OFF, siguiendo el origen y el printout. Esta diferencia no valida automáticamente toda la protección.

En el mismo printout, página PDF 27, el punto neutro usa ID de medida 3 y muestra intensidad nominal 79 A; en el TEA-X revisado figura ID 5 y 2547,13354 A en el campo nominal del grupo de punto neutro. Se requiere determinar si representan revisiones o configuraciones distintas y comprobar la asignación de TC antes de transferir protección de neutro. No se asume que sean equivalentes por compartir el nombre del equipo.

## Versiones y pruebas

Los printouts indican **versión de configuración** V11.02.01 para los equipos 7SJ85, 7SK82 y 7UT86, y V11.00.01 para 7SX800. Esta información no acredita por sí sola el firmware instalado en el equipo. Los manuales S5 facilitados son V07, V04 y V08.70, anteriores a esas versiones de configuración; sus descripciones se usan como evidencia funcional, sin afirmar que certifiquen V11.

La auditoría de las cuatro ejecuciones no encontró diferencias entre el valor escrito y el recalculado por cada regla aplicada. Esa prueba no valida la equivalencia funcional, las rutas, la importación ni el funcionamiento del relé. Las pruebas de perfiles y equivalencias terminaron con 10 aprobadas.
