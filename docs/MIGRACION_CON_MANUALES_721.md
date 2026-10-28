# Revisión de pendientes con manuales Siemens

Actualización del 26 de octubre: [continuación y resultado de 223/246 parámetros](CIERRE_PENDIENTES_721_20261026.md). Las cifras 199/246 siguientes corresponden a la prueba anterior, conservada como antecedente.

Fuentes locales: manual 7SJ62/63/64 V4.6, C53000-G1178-C147-1, y manual 7SK82/85 V06.00, C53000-G5078-C024-3. El usuario indica firmware destino 11.05; el manual V06 respalda la interpretación funcional, no acredita compatibilidad con V11. Las escrituras usan exclusivamente campos existentes en los TEA-X disponibles.

## Correspondencias incorporadas

| Origen | Escritura y alcance | Fundamento |
|---|---|---|
| 0112 | Selección de familia IEC combinada con 1211 para escribir la curva de Inverse-T 1. No acepta familia ANSI como IEC. | S5 p.351, selección de característica IEC/ANSI. |
| 0117 | Disabled escribe no en Effect. b. cold-load pickup de las etapas de fase definida e inversa disponibles. Enabled queda sin traducción automática. | S5 pp.351, 363-368, influencia de funciones en parámetros dinámicos. |
| 0122 | Disabled escribe Off en Inrush detect. y no en Blocking with 2. harmonic. La plantilla tenía detección activa. Enabled requiere ajustes y conexiones adicionales y no se convierte automáticamente. | S5 pp.493-494, función central de bloqueo, análisis de segundo armónico y CWA; S4 configuración ESTABILIZ.RUSH. |
| Flx 01:Selection of Measured Quantity | La selección df/dt falling y Flexible Function gobiernan juntos Mode de df/dt falling1. OFF permanece Off; selección distinta se rechaza. | S5 pp.794-796: el tipo de etapa define el signo; el umbral es un valor absoluto. |

Estos cuatro parámetros pasan a participar explícitamente en reglas de escritura. No son cuatro protecciones activas nuevas: incluyen opciones deshabilitadas y selección de funciones ya presentes. Conservar distinción entre cobertura de parámetros y validación funcional completa.

## Límites de la incorporación automática

- Sobrefrecuencia (5412/5414): función documentada en S5 pp.783-787, pero sin estructura donante en las plantillas disponibles. El manual no proporciona los identificadores y dependencias TEA-X necesarios.
- Terceras etapas de fase y residuales: se requieren estructuras válidas y separación residual/monofásica. No sobrescribir 270x con 130x.
- 0211: S5 p.880 menciona duración máxima de cierre en el bloque interruptor, pero no se encontró un campo correspondiente en las exportaciones. No usar Action time ni Feedback monitoring time por coincidencia de valor.
- 1214: S4 p.85 explica independencia de autorización de reenganche. Always no significa Mode On ni debe reactivar umbrales infinitos.
- 0103: S5 p.178 exige dos grupos para conmutación; el contador de grupos del TEA-X es de solo lectura. No fingir transferencia escribiendo un bloqueo de edición de ajustes.
- 0276: S5 p.273 ubica SI/US en preferencias de DIGSI. Cambiar globalmente unidades no es una equivalencia aislada de temperatura.
- Flx: S5 pp.795-796 incluye estabilización interna; no equiparar su contador con retardos configurables S4 ni diferencial en Hz con tiempo en segundos.
- Restantes opciones de disponibilidad, RTD, topología, lógica direccional, HMI, resolución de energía y alcance del registrador: se mantienen pendientes cuando no existe correspondencia de escritura demostrada. El catálogo del informe conserva destinos candidatos y verificaciones.

Se mantienen los valores S4 y el contraste con planos como hallazgos; no se aplican los valores de ingeniería EESS como reemplazo automático.

## Resultado de la prueba

Carpeta: `trabajos/migraciones/721-PP-012-M_20261021-235812`.

- 199 de 246 parámetros con reglas aplicadas (80,9 %); antes 195. Quedan 47 pendientes.
- 243 pasos aplicados, 10 no aplicables, cero errores estructurales. Los 243 valores escritos coinciden con el recálculo; persisten 23 diferencias frente a la referencia y 2 reglas no comparables.
- Verificados directamente en el TEA-X: Inrush detect. Off, bloqueo por segundo armónico no, influencia de carga en frío no, curva IEC Extremely Inverse y df/dt falling1 On.
- HTML, Word y Excel de cobertura incluyen los 47 pendientes y su evidencia. Esta comprobación es de contenido, no de aceptación de ingeniería ni de importación en DIGSI 5.
- Prueba específica con plantilla adversa: se cambia la influencia de carga en frío a yes y se verifica que el origen Disabled vuelve a escribir no. También se comprueba rechazo de curva ANSI y df/dt ascendente por las reglas IEC/descendente.

No se declara migración completa. Faltan la validación en DIGSI 5, la revisión de rangos y la comprobación integral de lógica CFC y rutas.
