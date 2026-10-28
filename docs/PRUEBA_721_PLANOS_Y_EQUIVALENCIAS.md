# Nueva prueba: correspondencias funcionales y cinco planos

Fecha: 20 de octubre de 2026. Referencia: **Siprotec_721-PP-012-M.teax**, sin EESS.

## Corrección del diagnóstico anterior

Los 53 pendientes de la primera prueba no eran 53 funciones ausentes en DIGSI 4. Eran reglas que
la plantilla independiente no podía recibir, o cuya conversión no estaba resuelta.
La correspondencia debe considerar el tipo interno de función, la etapa, el grupo funcional y el punto de medida.
Los grupos de ajustes A–D son otra cuestión: el CSV de este caso solo contiene A.

Se revisaron visualmente los cinco PDF suministrados, incluida ampliación de los TC y TP del E-02.
El JSON `ejemplos/721-PP-012/ingenieria_planos_revision_20261020.json` conserva los datos, la revisión
y los SHA-256 de cada PDF. Ambos ensayos incluyen copias de los cinco planos en sus entradas.

## Hallazgos de los planos

| Evidencia | Lectura | Aplicación en la prueba |
|---|---|---|
| E-01, disposición, partida 721-PP-012-M | Bomba 1790 kW, FVNR 800 A | Contexto del equipo; 800 A no es la relación del TC |
| E-02, 742-SP-004 / 721-PP-012-M; E-04, trifilar | TC de fases 600/5 A; toroidal 50/5 A | Se comprueban fases y se migra el toroidal |
| E-02, TP1/2 | 3,3/0,1 kV | Conflicto con 110 V configurados; se mantiene pendiente de resolución |
| E-08, circuito de control | CPT 3300/110 Vac, distinto de TP1/2 | No usar el secundario del CPT como prueba del TP de medida |
| E-08/E-09, entradas de tensión | R14/R15/R16 cableados; no se dibuja cable externo a R17/R18 | Revisar V0 y la selección de conexión antes de cambiar protecciones |
| E-08/E-09, contactos y RTD | BI de estado M/MXA, salidas de control y dos 7XV5662 por RS-485 | Contraste con rutas y señales de usuario del TEA-X |

Los planos están en `C:/Users/diego/Downloads/78080-8-E-01.pdf`, `78080-8-E-02.pdf`,
`78080-8-E-04.pdf`, `78080-8-E-08.pdf` y `78080-8-E-09.pdf`, además de las copias de cada ensayo.
El E-08 es un típico de partidores; los valores de TC se verificaron en la partida concreta del E-02/E-04.
Se conserva 110 V del S4 en el generado: no se declara resuelta la discrepancia con 100 V de planos.
Cambiar la relación exige revisar también umbrales de tensión y datos heredados.

## Correspondencias comprobadas y correcciones

1. **Sobrecorriente monofásica S4 (270x).** En la referencia hay un punto `MUCurrent_1ph`
   independiente y una protección `1ph_overcurrent` en `FGType_StandardUI_1ph`.
   El conversor ahora dirige allí los ajustes, en vez de enviarlos siempre a `Gnd_overcurrent` del motor.
   La decisión se limita al perfil motor y a una única instancia de esas funciones; queda registrada en las notas.
2. **Toroidal.** Con esa estructura, 50/5 A se escribe en el punto I-1ph. No se fuerza a la vez
   `IN-separate` ni se duplica el toroidal sobre CT 4 del punto trifásico.
   La referencia conserva 10/1 A: ambos tienen relación 10, pero no representan los mismos datos de placa.
3. **Etapa deshabilitada.** Una etapa con umbral infinito en S4 y sin instancia en S5 se clasifica
   como «no aplica», cuando la operación solicitada era desactivarla. No se crea una etapa innecesaria.
4. **RTD.** El diagnóstico reconoce las señales de usuario `Trip RTD` enrutadas a BO1. Su nombre
   no tiene que ser `Temperature Sup`. Se mantiene pendiente comprobar la lógica interna de CFC;
   ya no se afirma que no existe ruta a disparo cuando las señales están enrutadas.
5. **67Ns.** La presencia de la función ya no basta para afirmar que está activa:
   se inspeccionan sus ajustes Mode visibles.
6. **Diagnóstico de mapeo.** Cada ensayo con referencia genera `diagnostico_correspondencias.xlsx`,
   distinguiendo función no instanciada, variante/etapa distinta y error de conversión.

No todos los nombres son intercambiables: la plantilla independiente usa `Undervoltage_V1_3pol`
y la referencia `Undervoltage_3ph_3pol`. Siemens distingue la subtensión de secuencia positiva
de la trifásica; no se añadió un alias automático entre ambas.
Fuente: [catálogo SIPROTEC 5 de Siemens, funciones de subtensión](https://cache.industry.siemens.com/dl/files/143/109792143/att_1051200/v1/SIDG-C10059-00-7600_SIPROTEC_5_Catalog_EN.pdf).
Análogamente, las etapas 67Ns `φ(VI)` y `cos/sinφ` se señalan como distintas, sin asumir
que renombrarlas preserva su comportamiento.

## Resultados finales

| Control | Plantilla independiente | Estructura de la referencia |
|---|---:|---:|
| Reglas aplicadas | 148 | 185 |
| Aplicadas consistentes con recálculo S4 | 148 | 185 |
| Escrito distinto del recálculo | 0 | 0 |
| Aplicadas equivalentes a referencia | 122 | 170 |
| Reglas pendientes | 52 | 0 |
| Rutas nuevas escritas | 0 | 0 |

La prueba sobre la estructura de referencia es deliberadamente controlada:
recalcula y escribe ajustes desde CSV/planos, pero hereda hardware, funciones, rutas y CFC.
No prueba la construcción independiente de esa estructura ni la traducción de CFC.
Se marca como no comparable para aprobación independiente, aun cuando los valores exportados
coincidan en 888/903 ajustes.

En la plantilla independiente, los 52 pendientes se clasifican así:

- 30: ajuste disponible en referencia, función no instanciada en la plantilla.
- 19: función presente, etapa o variante distinta.
- 3: ajuste localizado, conversión de tensión residual todavía no resuelta.

Eso confirma que las limitaciones del ensayo anterior dependían mucho de la plantilla elegida.

## Quince diferencias entre ajustes aplicados y referencia

Persisten discrepancias de conexión TP, corriente nominal de interruptor (S4 600 A / referencia 800 A),
redondeo térmico (7,525 / 7,52), umbrales y temporizaciones de tierra sensible,
df/dt (S4 3600 s / referencia 60 s), criterio de corriente de subtensión y datos del toroidal.
La auditoría identifica cada dirección S4 y su destino S5. No se copiaron valores de referencia
para ocultar estas diferencias, ni se consideraron todas errores del conversor.

## Entregables y validación

- Independiente: `trabajos/migraciones/721-PP-012-M_20261020-160509/`.
- Estructura de referencia: `trabajos/migraciones/721-PP-012-M_20261020-160518/`.
- En cada carpeta: TEA-X, Excel de auditoría, diagnóstico de correspondencias, informes Word/HTML,
  JSON revisado, reglas usadas y cinco PDF.
- **27 pruebas correctas, 2 regresiones históricas EESS omitidas**.
- Nuevas regresiones: topología monofásica 721, topología 724, señales RTD con nombres de usuario,
  y clasificación de ausencia frente a variante.
- No se ha validado la importación en DIGSI 5 ni la ejecución de CFC. Ambos resultados permanecen
  **NO APROBADOS** como migración completa.
