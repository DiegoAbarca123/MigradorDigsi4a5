# Continuación del caso 721 — 26 de octubre de 2026

La migración pasa de 199 a 223 parámetros con reglas de escritura aplicadas, de 246 totales: 90,7 %. Se incorporan 24 parámetros adicionales y quedan 23 pendientes. Este porcentaje corresponde al inventario de parámetros, no a importación validada, rutas ni lógica CFC completa.

## Fuente estructural adicional localizada

Exportación original: `C:/Users/diego/Downloads/Siprotec_724-PP-033-M/Siprotec_724-PP-033-M.teax`. Copia conservada en `biblioteca/7SK82/724-PP-033-M_estructura.teax` y en las entradas de cada migración que usa la biblioteca.

El archivo identifica el hardware como 7SK82, código corto P1H251280, y su aplicación como V11.00.01. Eso confirma el significado del código facilitado por el usuario dentro de esa exportación; no certifica por sí mismo el firmware físico 11.05. La plantilla independiente conserva su hardware y la referencia de comparación sigue siendo `Siprotec_721-PP-012-M.teax` (no EESS).

## Parámetros incorporados

| Origen S4 | Destino y tratamiento |
|---|---|
| 0103 | Activat. of settings group = settingsGroup1, solo con una plantilla de un grupo. No se modifica el contador de grupos de solo lectura. |
| 0276 | Unit system = UnitSI para Celsius, solo si el destino ya usa SI. Un destino US queda pendiente sin cambiar otras magnitudes. |
| 1216A, 1217, 1218, 1219A | Definite-T 3 de fase: independencia de RE, umbral infinito representado por Off, tiempo y método de medida. |
| 1214A | Definite-T 2 de fase: Always se traduce en ausencia de influencia de todos los estados/ciclos de RE; no activa la etapa. |
| 0113, 1301, 1302, 1303, 1304, 1305, 1314A, 1315A, 1316A, 1317, 1318, 1319A, 1320A, 1321A | Función Gnd_overcurrent ampliada independiente: tres etapas DMT, habilitadores, umbrales, retardos, medición, reposición e independencia de RE. 1301 OFF domina. |
| 5412, 5414 | F4 se escribe en Stage 1 de una función OFQP_A propia de sobrefrecuencia: 51 Hz, 30 s y Mode Off desde 5424. El número de etapa S5 puede diferir del número S4. |
| 1223 | Voltage Influence NO mantiene Off la función de sobrecorriente dependiente de tensión. El umbral latente 1224 sigue pendiente. |

Además se mejora la transferencia de 1202/1203/1220: I>> se aplica a la segunda etapa de la variante ampliada, sin duplicarla en la variante básica sustituida. Cuando el umbral es finito también se escribe; infinito queda representado por Mode Off.

La función básica de tierra conserva 270x, con el TC de neutro. La ampliada recibe 130x y mide IN, no la suma calculada 3I0. Sus valores de corriente se convierten con el TC de neutro de S4. No se mezcla el ajuste residual 1304 con el monofásico 2706.

Sobrefrecuencia se incorpora en Motor únicamente cuando el grupo tiene medida de tensión trifásica; se adaptan identificadores visibles, GUID, LLN0, menú e interacciones. Los valores físicos y las rutas de otra instalación no se copian. Una fuente incompatible no bloquea el uso de otra fuente compatible y el intento fallido no deja cambios parciales.

## Los 23 pendientes

| Direcciones | Motivo y material necesario |
|---|---|
| 0115, 0116, 0170, 0172, 0182 | Disponibilidad de funciones deshabilitadas: no hay escritura individual demostrada para estas opciones. Verificar traducción estructural en la biblioteca de DIGSI 5; la ausencia de una función no se contabiliza como ajuste escrito. |
| 0190, 0191 | Puerto y comunicación con 12 RTD en half duplex: falta confirmar módulo, protocolo, canales y equivalencia con la interfaz destino. Una Thermobox TCP no sustituye automáticamente a una interfaz serie. |
| 0280, 0240, 0250A | Opciones de topología/medición: falta acreditar el efecto equivalente de Holmgreen NO, TP monofásico NO y protección bifásica OFF. No convertirlas en un Mode genérico. |
| 0211A | Duración máxima de cierre: S5 V06 p.880 la menciona, pero no se localizó un campo equivalente en los TEA-X. Requiere ajuste/control exportado o lógica demostrada. |
| 1213A, 1313A | Aceleración de I>/IE> durante cierre manual: falta la lógica de enlace y su ventana. No reducir permanentemente el retardo de protección a cero. |
| 1224 | Umbral latente de liberación por subtensión, 75 V: falta demostrar el criterio de medida/escala exacto. La función está desactivada por 1223. |
| 3130 | Combinación OR del arranque por tensión residual y corriente: requiere verificar señales/conexiones, no solo presencia de etapas. |
| 3122 | Dirección Forward de IEE>: falta una etapa direccional independiente de la ya usada para IEE>>. |
| 3126 | Reposición de estabilización direccional, 1 s: sin temporizador equivalente demostrado. No usar Dropout general por parecido de nombre. |
| 8315, 0402, 0640 | Resolución de energía, alcance del registro y página inicial HMI: faltan campos/configuraciones equivalentes exportables. |
| Flx 01:Mode of Operation, Flx 01A:Pickup Time Delay, Flx 01A:Dropout Time Delay | Referencia de medida y retardos adicionales: el contador interno y el diferencial de reposición en Hz no son los retardos configurables S4. |

Los valores originales, destinos candidatos y motivos permanecen en el informe y en cobertura_origen.xlsx. No se dan por transferidos por aparecer en una tabla.

## Verificación y límites

Entrega: `trabajos/migraciones/721-PP-012-M_20261026-150728`. Suite completa: **44 pruebas pasadas y 2 omitidas**, sin fallos (385,24 s). Las pruebas específicas de biblioteca cubren valores distintos del donante, separación residual/monofásica, independencia de RE, selección sobre/subfrecuencia, integridad de referencias y rechazo de sobrefrecuencia sin tensión de medida en Motor.

En la prueba de incorporación: 291 pasos aplicados, 14 no aplicables por representación de infinitos/etapas ausentes, cero errores estructurales y cero diferencias escrito frente al recálculo. Persisten 23 diferencias frente a la referencia y 2 reglas no comparables; no se sustituyen valores S4 por los valores del ingeniero.

La verificación estructural compara los identificadores duplicados y las referencias antes y después: no aparecen duplicados nuevos ni referencias rotas nuevas. Se comprueba que no aumenten las rutas físicas BI/BO/LED copiadas. Las pruebas de fidelidad usan valores distintos de la biblioteca para demostrar que el origen gobierna la escritura.

Se comprobó el contenido del HTML, del Word y del Excel de cobertura: 246 parámetros, 223 con reglas aplicadas y 23 filas pendientes con destino candidato y evidencia. La exportación estructural usada está archivada en la entrega. Esta comprobación no incluye revisión visual de todas las páginas Word.

Los manuales de respaldo son 7SJ62/63/64 V4.6 y 7SK82/85 V06.00. La importación y Check consistency en DIGSI 5, los rangos dependientes de TC/TP, los valores heredados y la lógica/rutas CFC siguen pendientes de validación.
