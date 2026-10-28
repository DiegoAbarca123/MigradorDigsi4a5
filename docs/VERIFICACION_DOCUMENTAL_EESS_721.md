# Verificación documental 721-PP-012-M

Fecha de revisión: 2026-10-21. Resultado: los documentos permiten aclarar equivalencias y detectar discrepancias, pero no acreditan una migración completa del equipo.

## Fuentes y alcance

- **H**: informe `26046-INF-TUN-002-RA - HOMOLOGACIÓN - 721-PP-012-M.pdf`, 21 páginas, revisión A del 04/10/2026, para revisión del cliente.
- **P5**: `EB1 - 721-PP-012-M (PO).pdf`, 63 páginas, printout DIGSI 5 / 7SK82.
- **P4**: `721-PP-012.pdf`, 172 páginas, obtenido del respaldo de red indicado por el usuario. Es **DIGSI 4 / 7SJ621**, aunque fue descrito inicialmente como DIGSI 5. Identifica parámetros V04.71.04 y programa V04.73.06.
- **T5-EESS**: `trabajos/migraciones/721-PP-012-M_20261008-181627/entradas/referencia_EESS_Siprotec_7SK82 - 721-PP-012-M.teax`.
- **T5-REF**: `trabajos/migraciones/721-PP-012-M_20261008-181627/entradas/Siprotec_721-PP-012-M.teax`, referencia anterior no EESS. No se ha sustituido por T5-EESS.
- **CSV4**: `721-PP-012M.csv` en la misma carpeta de entradas.

Se extrajo el texto de los tres PDF y se revisaron visualmente portadas y páginas relevantes de tablas, Flx01 y CFC. Las páginas citadas son las posiciones del PDF, empezando por 1. Se contrastaron los ajustes de P5, páginas 22–33, mediante sus identificadores con T5-EESS; se revisaron manualmente las discrepancias documentales siguientes. No se ejecutó una nueva migración ni una prueba de importación o funcionamiento en DIGSI 5.

El cruce automático recuperó **382 filas con identificador y valor**: 187 coincidencias numéricas a la precisión impresa, 30 coincidencias literales, 154 filas sin comparación automática y 11 identificadores no localizados en el TEAX. No aparecieron diferencias entre los números que pudieron compararse. Las 154 filas incluyen enumerados traducidos y unidades que el cruce conservador no normaliza; no deben contabilizarse como aprobadas. Las 11 ausencias corresponden a configuración de horario de verano `8821.107`–`8821.116` y `28231.137` (Use time source 1). Ausencia del identificador no prueba ausencia funcional del ajuste.

La evidencia de este cruce está en [VERIFICACION_DOCUMENTAL_EESS_721_datos.json](VERIFICACION_DOCUMENTAL_EESS_721_datos.json). No representa una comparación de todos los ajustes de origen ni de toda la lógica del equipo.

## Hallazgos principales

| Tema | Evidencia | Resultado e implicación |
|---|---|---|
| Conexión de tensión | H p.7 propone dos tensiones fase-fase + VN, partiendo de U12/U23/UE. P5 p.25 indica **3 tensiones fase-tierra**, ID `11.941.8911.104`. T5-EESS contiene `3 ph-to-gnd voltages`; T5-REF contiene `2 ph-to-ph voltages`. | Discrepancia confirmada entre informe y configuración EESS. No es un simple cambio de nombre; debe resolverse con cableado y asignación de entradas antes de usar EESS como patrón. |
| Flx01 | H p.19 dice que sus ajustes no figuran en el printout. P4 p.172 muestra función activada, df/dt descendente, **0,60 Hz/s**, disparo **3600 s**, arranque y reposición **0 s**. CSV4 contiene esos mismos valores. | La afirmación del informe no se cumple para el PDF suministrado. Ya existe evidencia de los ajustes, aunque falta reconstruir su lógica y conexiones originales. |
| Flx01 frente a referencia no EESS | T5-REF contiene `FNType_FreqChgRte`, `df/dt falling1`, umbral 0,6 y retardo **60 s**. | La diferencia 3600 s frente a 60 s es real; P4 confirma que no es una confusión entre minutos y segundos en el CSV. No debe copiarse el retardo de la referencia como si fuera el origen. |
| Sensibilidad direccional | P4 p.151 y CSV4: 3123 = **0,010 A**. H pp.10–11 declara el cambio a **0,150 A** por el mínimo de la entrada seleccionada. P5 p.28 y T5-EESS lo confirman (`1251.1861.12601.102`). | Cambio deliberado de ingeniería, no equivalencia exacta. El propio informe plantea otra entrada sensible si se exige conservar el umbral. No generalizar ese mínimo a todos los equipos. |
| Escalón IEE> de aviso | P4 p.151: 3117/3118 = **0,100 A / infinito**. H pp.10 y 19 dice expresamente que el segundo escalón cos/sin no se implementó. P5 muestra solamente cos/sinφ1. | EESS reconoce una función de origen no implementada. El escalón de sobrecorriente de neutro de 0,10 A no demuestra sustitución de este escalón direccional. |
| Tiempo de arranque | CSV4: 4303 = **2 s**. H pp.12 y 20 describe el cambio a **3 s** por rango; P5 p.26 y T5-EESS contienen 3 s (`1251.1781.11161.108`). | Otra modificación respecto al origen; debe quedar visible en el informe de migración. |
| Frecuencia f1 | H p.13: 48,8 Hz, infinito sustituido por 600 s **con disparo y registrador bloqueados**. P5 p.31 y T5-EESS confirman ambos ajustes. | No basta copiar 600 s: el bloqueo forma parte del tratamiento. La lógica EDAC que utiliza el arranque sigue siendo una comprobación separada. |
| CFC de temperatura | P5 p.60 enumera un OR10 con los avisos de disparo del escalón 2 de los puntos 1–8, conectado a `Disp. externo 1 >Acoplamiento`. P5 p.31 muestra disparo externo habilitado y asociado al interruptor. | Se puede reconstruir documentalmente esta lógica concreta de EESS. Eso no prueba que el migrador actual haya generado y validado el CFC, ni sustituye los CFC originales de otras funciones. |
| Matriz de entradas/salidas | H pp.17–18 presenta una matriz **propuesta** y pp.18–19 otra **implementada**. Por ejemplo, BO1.3 pasa de una propuesta de banco de condensadores a disparo enclavado; BI1.3 implementada sirve al arranque de emergencia. | No se deben combinar ambas tablas ni asumir conservación de números de bornes. Deben cotejarse señales, modos y cableado. |
| Registrador | P5 p.25 y T5-EESS distinguen `Fault recording = Start with pickup` de `Storage = Store with trip`. | El criterio de memorización de origen 0401 corresponde a almacenamiento; no autoriza cambiar automáticamente el inicio del registro a disparo. |
| Nombre de estación | P5 p.22 muestra **EB1 - 721-PP-010-M** dentro del equipo 721-PP-012-M. T5-EESS conserva ese nombre. | Inconsistencia de identificación que conviene corregir o justificar; no es una discrepancia de traducción del PDF. |

## Qué queda mejor explicado y qué sigue abierto

Los TC de fase 600/5 A y de neutro 50/5 A se confirman en P5 p.24 y T5-EESS. H explica que el neutro de origen era 10/1 A: ambas relaciones son 10, pero eso no convierte en idénticas las entradas físicas ni sus rangos. Los TP de P5 son 3300/110 V. Esta coincidencia documental no resuelve por sí sola la selección entre los circuitos de medida y control de los planos revisados previamente.

P4 p.154 confirma los valores medios y mínimos/máximos del CSV: periodo de 60 minutos, sincronización a hora completa, reposición cíclica habilitada cada 7 días e inicio en 1 día. Es evidencia adicional para los destinos generales localizados en el análisis anterior; no significa que el migrador ya los escriba.

H p.13 identifica f4 de 51 Hz / 30 s, desactivado, con **sobrefrecuencia**. Por tanto, el candidato de la revisión anterior que encontraba esos números en una cuarta etapa de subfrecuencia no puede aceptarse como equivalencia funcional por similitud de valores. La desactivación evita operación actual, pero no corrige la identidad de la función.

H p.7 menciona `Max. close cmd. duration` para 0211 = 1 s. P5 p.32 muestra tiempo activo de cierre manual **0,3 s** y supervisión de retroaviso **1 s**. T5-EESS confirma 0,3 s para `201.6541.101`. Ninguno de esos nombres demuestra la equivalencia con la duración máxima de la orden de cierre; el destino de 0211 sigue pendiente de justificación.

Para 3102/3104, origen y CSV tienen 0,050/1,000 A; P5 p.27 y T5-EESS contienen aproximadamente 5/50 A en los puntos de corrección del toroidal. H p.10 considera innecesaria la corrección por ser ambos ángulos cero. Eso explica por qué no se priorizó, pero no significa que sus valores se copiaran exactamente.

P4 es un respaldo de enero de 2026; CSV4 es una exportación de octubre. Además, el MLFB impreso termina en `0B...` y el CSV en `0S...`. Los valores comprobados coinciden, pero no se certifica que ambos archivos representen exactamente la misma revisión de equipo.

El propio informe H p.19 mantiene pendientes EDAC, banco de condensadores, PartOK y la función flexible. En Flx01 ya pueden cerrarse las dudas sobre sus ajustes numéricos gracias a P4 p.172; todavía no las relativas a toda su lógica CFC. La configuración RTD disponible en P5 sí reduce una parte concreta de la incertidumbre.

## Consecuencia para la aplicación

La referencia EESS resulta útil como evidencia adicional, pero contiene modificaciones, omisiones reconocidas y discrepancias con su informe. No permite declarar que todo el DIGSI 4 se ha migrado exactamente.

La aplicación debe separar: ajustes copiados, conversiones de unidad/base, modificaciones por rango o ingeniería, funciones omitidas, y lógica/conexiones pendientes. La discrepancia de conexión de tensión y el retardo Flx01 deben permanecer visibles en las comparaciones; no deben normalizarse como diferencias aceptables automáticamente.

Esta revisión añade documentación y evidencia al proyecto. No cambia valores de protección, código de migración ni archivos TEAX.
