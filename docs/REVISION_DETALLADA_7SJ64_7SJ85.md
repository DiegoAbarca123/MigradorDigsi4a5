# Revisión detallada: 7SJ64 → 7SJ85

Esta revisión corresponde al CSV y DEX 7SJ642 y al TEA-X y printout 7SJ85 «SIN TAG». La misma configuración de destino se usa como plantilla y referencia; no es una prueba independiente. La importación, el comportamiento y las rutas/CFC no se han validado en DIGSI 5.

[Abrir informe completo de la ejecución](../trabajos/migraciones/7SJ642_V4.7_Var_S_TAG_20261028-000448/informe_migracion.html).

Las filas escritas también incluyen entradas que participan en reglas conjuntas; no prueban por sí solas que la función completa esté migrada. El inventario conserva el texto original del CSV, incluidas las unidades y subperíodos.

Fuentes principales: manual 7SJ62/63/64 V4.6, págs. PDF 270–272 y 350–352; manual 7SJ82/85 V07, págs. PDF 379–380, 794–796, 1199 y 1236–1240; manual 7SJ62/64 V4.42, sección 2.12, para la condición Holmgreen de la vigilancia de suma.

La frecuencia nominal es 50 Hz en ambos archivos, pero el campo de destino se presenta como solo lectura. Los valores coincidentes sin escritura siguen pendientes de comprobación y no incrementan la cobertura.

Los datos 0217/0218 del TC de tierra son 100 A/5 A y coinciden con los valores de fase de este caso. El destino declara conexión `3-phase + IN`; eso es un indicio para revisar la misma relación, no una demostración del cableado ni una escritura de dos ajustes de TC independientes.

| Dirección S4 | Parámetro | Valor original | Estado en la prueba | Destino o trabajo pendiente |
|---|---|---|---|---|
| 0103 | Setting Group Change Option | Disabled | Escrito mediante reglas | AppType_SP11#aplicacion > General > Activat. of settings group |
| 0104 | Oscillographic Fault Records | Enabled | Escrito mediante reglas | RECORDER_DEF > General > Mode |
| 0112 | DMT / IDMT Phase | Time Overcurrent Curve  IEC | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol_Bas$ > Definite-T 1 > Mode / ^FNType_3ph_overcurrent_3pol_Bas$ > Definite-T 2 > Mode / ^FNType_3ph_overcurrent_3pol_Bas$ > Inverse-T 1 > Mode / ^FNType_3ph_overcurrent_3pol_Bas$ > Inverse-T 1 > Type of character. curve |
| 0113 | DMT / IDMT Earth | Time Overcurrent Curve  IEC | Sin transferencia directa | Tierra 50N/51N: la función básica no expone selector IN/3I0; obtener función compatible con 3I0 calculado y comprobar conexiones, etapas y disparo. |
| 0127 | DMT 1Phase | Disabled | Sin transferencia directa | Función deshabilitada en S4: verificar si existe función S5 homóloga y conservar inactividad sin desactivar funciones distintas. |
| 0117 | Cold Load Pickup | Disabled | Sin transferencia directa | Función deshabilitada en S4: verificar si existe función S5 homóloga y conservar inactividad sin desactivar funciones distintas. |
| 0122 | 2nd Harmonic Inrush Restraint | Disabled | Sin transferencia directa | Función deshabilitada en S4: verificar si existe función S5 homóloga y conservar inactividad sin desactivar funciones distintas. |
| 0131 | (sensitive) Earth fault | Disabled | Sin transferencia directa | Función deshabilitada en S4: verificar si existe función S5 homóloga y conservar inactividad sin desactivar funciones distintas. |
| 0130 | (sens.) Earth fault dir. characteristic | cos phi / sin phi measurement (standard) | Sin transferencia directa | Opción latente de una función deshabilitada: identificar función compatible y conservar valor sin activarla. |
| 0140 | Unbalance Load (Negative Sequence) | Disabled | Sin transferencia directa | Función deshabilitada en S4: verificar si existe función S5 homóloga y conservar inactividad sin desactivar funciones distintas. |
| 0142 | Thermal Overload Protection | Disabled | Sin transferencia directa | Función deshabilitada en S4: verificar si existe función S5 homóloga y conservar inactividad sin desactivar funciones distintas. |
| 0170 | Breaker Failure Protection | Enabled | Escrito mediante reglas | FGType_Breaker_3pol#grupo > 50BF Ad.CBF 1 > Mode |
| 0172 | Circuit Breaker Wear Monitoring | Disabled | Sin transferencia directa | Función deshabilitada en S4: verificar si existe función S5 homóloga y conservar inactividad sin desactivar funciones distintas. |
| 0182 | Trip Circuit Supervision | Disabled | Sin transferencia directa | Función deshabilitada en S4: verificar si existe función S5 homóloga y conservar inactividad sin desactivar funciones distintas. |
| 0190 | External Temperature Input | Disabled | Sin transferencia directa | Función deshabilitada en S4: verificar si existe función S5 homóloga y conservar inactividad sin desactivar funciones distintas. |
| 0191 | Ext. Temperature Input Connection Type | 6 RTD simplex operation | Sin transferencia directa | Opción latente de una función deshabilitada: identificar función compatible y conservar valor sin activarla. |
| 0214 | Rated Frequency | 50 Hz | Sin transferencia directa | Frecuencia nominal del destino 50 Hz coincide en esta prueba, pero el campo es de solo lectura; verificar configuración de equipo sin contarla como escritura. |
| 0209 | Phase Sequence | L1 L2 L3 | Escrito mediante reglas | FGType_PowerSystem#grupo > General > Phase sequence |
| 0276 | Unit of temperature measurement | Degree Celsius | Escrito mediante reglas | AppType_SP11#aplicacion > Localization > Unit system |
| 0201 | CT Starpoint | towards Line | Escrito mediante reglas | ^FNType_MUCurrent_3ph$ > CT 3-phase > Neutr.point in dir.of ref.obj |
| 0280 | Holmgreen-conn. (for fast sum-i-monit.) | NO | Escrito mediante reglas | ^FNType_MUCurrent_3ph$ > Supv. sum I > Mode |
| 0251A | CT Connection | IL1, IL2, IL3, (IE) | Sin transferencia directa | Conexión o relación TC/TP: comparar canales físicos, polaridad y relación de transformación; el parecido de valores no prueba el cableado. |
| 0213 | VT Connection, three-phase | U1E, U2E, U3E | Escrito mediante reglas | ^FNType_MUVoltage_3ph$ > VT 3-phase > VT connection |
| 0240 | VT Connection, single-phase | NO | Sin transferencia directa | Conexión o relación TC/TP: comparar canales físicos, polaridad y relación de transformación; el parecido de valores no prueba el cableado. |
| 0235A | Storage of th. Replicas w/o Power Supply | NO | Sin transferencia directa | Opción latente de una función deshabilitada: identificar función compatible y conservar valor sin activarla. |
| 0250A | Time Overcurrent with 2 phase prot. | OFF | Sin transferencia directa | Protección bifásica OFF: comprobar la selección de fases de la función S5 y la conexión antes de traducir. |
| 0204 | CT Rated Primary Current | 100 A | Escrito mediante reglas | ^FNType_MUCurrent_3ph$ > CT 3-phase > Rated primary current |
| 0205 | CT Rated Secondary Current | 5A | Escrito mediante reglas | ^FNType_MUCurrent_3ph$ > CT 3-phase > Rated secondary current |
| 0217 | IE-CT rated primary current | 100 A | Sin transferencia directa | Conexión o relación TC/TP: comparar canales físicos, polaridad y relación de transformación; el parecido de valores no prueba el cableado. |
| 0218 | IE-CT rated secondary current | 5A | Sin transferencia directa | Conexión o relación TC/TP: comparar canales físicos, polaridad y relación de transformación; el parecido de valores no prueba el cableado. |
| 0202 | Rated Primary Voltage | 115,00 kV | Escrito mediante reglas | ^FNType_MUVoltage_3ph$ > VT 3-phase > Rated primary voltage |
| 0203 | Rated Secondary Voltage (L-L) | 115 V | Escrito mediante reglas | ^FNType_MUVoltage_3ph$ > VT 3-phase > Rated secondary voltage |
| 0206A | Matching ratio Phase-VT To Open-Delta-VT | 1,73 | Sin transferencia directa | Conexión o relación TC/TP: comparar canales físicos, polaridad y relación de transformación; el parecido de valores no prueba el cableado. |
| 0210A | Minimum TRIP Command Duration | 0,15 sec | Escrito mediante reglas | FGType_Breaker_3pol#grupo > Circuit break. > Output time |
| 0211A | Maximum Close Command Duration | 1,00 sec | Sin transferencia directa | Duración máxima de cierre: identificar parámetro y comprobar semántica de la orden de cierre, no confundir con tiempo de disparo. |
| 0212 | Closed Breaker Min. Current Threshold | 0,20 A | Escrito mediante reglas | FGType_Breaker_3pol#grupo > General > Current thresh. CB open |
| 0613A | (I) DMT Earth Overcurrent with | 3I0 (calculated) | Sin transferencia directa | Tierra 50N/51N: la función básica no expone selector IN/3I0; obtener función compatible con 3I0 calculado y comprobar conexiones, etapas y disparo. |
| 1101 | Measurement: Full Scale Voltage (100%) | 110,00 kV | Sin transferencia directa | Escala de visualización de mediciones: identificar magnitud de escala S5 y unidades; no confundir con relación TC/TP. |
| 1102 | Measurement: Full Scale Current (100%) | 100 A | Sin transferencia directa | Escala de visualización de mediciones: identificar magnitud de escala S5 y unidades; no confundir con relación TC/TP. |
| 1108 | P,Q operational measured values sign | not reversed | Sin transferencia directa | Convención de signo P y Q: identificar el parámetro S5 del grupo de medida y comprobar dirección de referencia. |
| 1201 | Phase Time Overcurrent | ON | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol_Bas$ > Definite-T 1 > Mode / ^FNType_3ph_overcurrent_3pol_Bas$ > Definite-T 2 > Mode / ^FNType_3ph_overcurrent_3pol_Bas$ > Inverse-T 1 > Mode |
| 1213A | Manual Close Mode | Inactive | Sin transferencia directa | Cierre manual: comprobar lógica SOTF, señales de cierre y aceleración; Inactive no demuestra automáticamente una función S5 equivalente. |
| 1215A | Dropout Time Delay DMT Phase | 0,00 sec | Sin transferencia directa | Tiempo de reposición DMT: localizar un retardo de reposición equivalente; no confundir con retardo de disparo. |
| 1301 | Earth Time Overcurrent | ON | Aplicación parcial o fallida | Tierra 50N/51N: la función básica no expone selector IN/3I0; obtener función compatible con 3I0 calculado y comprobar conexiones, etapas y disparo. |
| 1313A | Manual Close Mode | Inactive | Sin transferencia directa | Cierre manual: comprobar lógica SOTF, señales de cierre y aceleración; Inactive no demuestra automáticamente una función S5 equivalente. |
| 1315A | Dropout Time Delay DMT Earth | 0,00 sec | Sin transferencia directa | Tiempo de reposición DMT: localizar un retardo de reposición equivalente; no confundir con retardo de disparo. |
| 1219A | I>>> measurement of | Fundamental component | Sin transferencia directa | Tercera etapa de fase I>>>: no existe tercera etapa en esta plantilla; obtener estructura válida. Umbral infinito implica etapa inactiva. |
| 1216A | I>>> active | Always | Sin transferencia directa | Tercera etapa de fase I>>>: no existe tercera etapa en esta plantilla; obtener estructura válida. Umbral infinito implica etapa inactiva. |
| 1217 | I>>> Pickup | oo A | Sin transferencia directa | Tercera etapa de fase I>>>: no existe tercera etapa en esta plantilla; obtener estructura válida. Umbral infinito implica etapa inactiva. |
| 1218 | T I>>> Time Delay | 0,00 sec | Sin transferencia directa | Tercera etapa de fase I>>>: no existe tercera etapa en esta plantilla; obtener estructura válida. Umbral infinito implica etapa inactiva. |
| 1220A | I>> measurement of | Fundamental component | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol_Bas$ > Definite-T 2 > Method of measurement |
| 1214A | I>> active | Always | Sin transferencia directa | Condición Always para I>>: verificar autorizaciones y bloqueo; no equivale por sí sola a modo activo. |
| 1202 | I>> Pickup | oo A | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol_Bas$ > Definite-T 2 > Mode |
| 1203 | T I>> Time Delay | 0,00 sec | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol_Bas$ > Definite-T 2 > Operate delay |
| 1221A | I> measurement of | Fundamental component | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol_Bas$ > Definite-T 1 > Method of measurement |
| 1204 | I> Pickup | 50,00 A | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol_Bas$ > Definite-T 1 > Mode / ^FNType_3ph_overcurrent_3pol_Bas$ > Definite-T 1 > Threshold |
| 1205 | T I> Time Delay | 0,00 sec | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol_Bas$ > Definite-T 1 > Operate delay |
| 1222A | Ip measurement of | Fundamental component | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol_Bas$ > Inverse-T 1 > Method of measurement |
| 1207 | Ip Pickup | 4,75 A | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol_Bas$ > Inverse-T 1 > Mode / ^FNType_3ph_overcurrent_3pol_Bas$ > Inverse-T 1 > Threshold |
| 1208 | T Ip Time Dial | 0,73 sec | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol_Bas$ > Inverse-T 1 > Time dial |
| 1210 | Drop-Out Characteristic | Instantaneous | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol_Bas$ > Inverse-T 1 > Reset |
| 1211 | IEC Curve | Extremely Inverse | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol_Bas$ > Inverse-T 1 > Type of character. curve |
| 1223 | Voltage Influence | NO | Sin transferencia directa | Influencia de tensión para Ip: identificar función y lógica equivalente y conservar el umbral latente aunque la influencia esté desactivada. |
| 1224 | U< Threshold for Release Ip | 75,0 V | Sin transferencia directa | Influencia de tensión para Ip: identificar función y lógica equivalente y conservar el umbral latente aunque la influencia esté desactivada. |
| 1319A | IE>>> measurement of | Fundamental component | Sin transferencia directa | Tierra 50N/51N: la función básica no expone selector IN/3I0; obtener función compatible con 3I0 calculado y comprobar conexiones, etapas y disparo. |
| 1316A | IE>>> active | Always | Sin transferencia directa | Tierra 50N/51N: la función básica no expone selector IN/3I0; obtener función compatible con 3I0 calculado y comprobar conexiones, etapas y disparo. |
| 1317 | IE>>> Pickup | oo A | Sin transferencia directa | Tierra 50N/51N: la función básica no expone selector IN/3I0; obtener función compatible con 3I0 calculado y comprobar conexiones, etapas y disparo. |
| 1318 | T IE>>> Time Delay | 0,00 sec | Sin transferencia directa | Tierra 50N/51N: la función básica no expone selector IN/3I0; obtener función compatible con 3I0 calculado y comprobar conexiones, etapas y disparo. |
| 1320A | IE>> measurement of | Fundamental component | Sin transferencia directa | Tierra 50N/51N: la función básica no expone selector IN/3I0; obtener función compatible con 3I0 calculado y comprobar conexiones, etapas y disparo. |
| 1314A | IE>> active | Always | Sin transferencia directa | Tierra 50N/51N: la función básica no expone selector IN/3I0; obtener función compatible con 3I0 calculado y comprobar conexiones, etapas y disparo. |
| 1302 | IE>> Pickup | oo A | Sin transferencia directa | Tierra 50N/51N: la función básica no expone selector IN/3I0; obtener función compatible con 3I0 calculado y comprobar conexiones, etapas y disparo. |
| 1303 | T IE>> Time Delay | 0,00 sec | Sin transferencia directa | Tierra 50N/51N: la función básica no expone selector IN/3I0; obtener función compatible con 3I0 calculado y comprobar conexiones, etapas y disparo. |
| 1321A | IE> measurement of | Fundamental component | Sin transferencia directa | Tierra 50N/51N: la función básica no expone selector IN/3I0; obtener función compatible con 3I0 calculado y comprobar conexiones, etapas y disparo. |
| 1304 | IE> Pickup | 8,00 A | Sin transferencia directa | Tierra 50N/51N: la función básica no expone selector IN/3I0; obtener función compatible con 3I0 calculado y comprobar conexiones, etapas y disparo. |
| 1305 | T IE> Time Delay | 0,00 sec | Sin transferencia directa | Tierra 50N/51N: la función básica no expone selector IN/3I0; obtener función compatible con 3I0 calculado y comprobar conexiones, etapas y disparo. |
| 1322A | IEp measurement of | Fundamental component | Sin transferencia directa | Tierra 50N/51N: la función básica no expone selector IN/3I0; obtener función compatible con 3I0 calculado y comprobar conexiones, etapas y disparo. |
| 1307 | IEp Pickup | 2,00 A | Sin transferencia directa | Tierra 50N/51N: la función básica no expone selector IN/3I0; obtener función compatible con 3I0 calculado y comprobar conexiones, etapas y disparo. |
| 1308 | T IEp Time Dial | 0,05 sec | Sin transferencia directa | Tierra 50N/51N: la función básica no expone selector IN/3I0; obtener función compatible con 3I0 calculado y comprobar conexiones, etapas y disparo. |
| 1310 | Drop-Out Characteristic | Instantaneous | Sin transferencia directa | Tierra 50N/51N: la función básica no expone selector IN/3I0; obtener función compatible con 3I0 calculado y comprobar conexiones, etapas y disparo. |
| 1311 | IEC Curve | Normal Inverse | Sin transferencia directa | Tierra 50N/51N: la función básica no expone selector IN/3I0; obtener función compatible con 3I0 calculado y comprobar conexiones, etapas y disparo. |
| 5301 | Fuse Fail Monitor | OFF | Sin transferencia directa | Supervisión de falla de fusible: localizar función de tensión/criterios de corriente y verificar bloqueo de protección e interacciones. |
| 5310 | Block protection by FFM | YES | Sin transferencia directa | Supervisión de falla de fusible: localizar función de tensión/criterios de corriente y verificar bloqueo de protección e interacciones. |
| 8101 | Measurement Supervision | ON | Escrito mediante reglas | MUCurrent_3ph > Supv. balan. I > Mode / MUVoltage_3ph > Supv. balan. V > Mode |
| 5302 | Zero Sequence Voltage | 30 V | Sin transferencia directa | Supervisión de falla de fusible: localizar función de tensión/criterios de corriente y verificar bloqueo de protección e interacciones. |
| 5303 | Residual Current | 0,50 A | Sin transferencia directa | Supervisión de falla de fusible: localizar función de tensión/criterios de corriente y verificar bloqueo de protección e interacciones. |
| 5307 | I> Pickup for block FFM | 1,00 A | Sin transferencia directa | Supervisión de falla de fusible: localizar función de tensión/criterios de corriente y verificar bloqueo de protección e interacciones. |
| 8102 | Voltage Threshold for Balance Monitoring | 50 V | Escrito mediante reglas | MUVoltage_3ph > Supv. balan. V > Release threshold |
| 8103 | Balance Factor for Voltage Monitor | 0,75 | Escrito mediante reglas | MUVoltage_3ph > Supv. balan. V > Threshold min/max |
| 8104 | Current Balance Monitor | 2,50 A | Escrito mediante reglas | MUCurrent_3ph > Supv. balan. I > Release threshold |
| 8105 | Balance Factor for Current Monitor | 0,50 | Escrito mediante reglas | MUCurrent_3ph > Supv. balan. I > Threshold min/max |
| 7001 | Breaker Failure Protection | ON | Escrito mediante reglas | FGType_Breaker_3pol#grupo > 50BF Ad.CBF 1 > Mode |
| 7004 | Check Breaker contacts | ON | Sin transferencia directa | Criterio de contactos 50BF: S4 y S5 tienen lógicas de preferencia distintas; verificar contactos, arranque y reposición antes de asignar el selector. |
| 7005 | TRIP-Timer | 0,20 sec | Escrito mediante reglas | FGType_Breaker_3pol#grupo > 50BF Ad.CBF 1 > Delay T2 for 3-pole trip |
| 7006 | Pick-up threshold I> | 0,50 A | Escrito mediante reglas | FGType_Breaker_3pol#grupo > 50BF Ad.CBF 1 > Threshold phase current |
| 8301 | Demand Calculation Intervals | 15 Min per., 3 Subs | Escrito mediante reglas | AppType_SP11#aplicacion > General > Average calc. interval / AppType_SP11#aplicacion > General > Average update interval |
| 8302 | Demand Synchronization Time | 30 Min. after Hour | Escrito mediante reglas | AppType_SP11#aplicacion > General > Average synchroniz. time |
| 8311 | Automatic Cyclic Reset Function | YES | Escrito mediante reglas | AppType_SP11#aplicacion > General > Min/Max cyclic reset |
| 8312 | MinMax Reset Timer | 0 min | Escrito mediante reglas | AppType_SP11#aplicacion > General > Min/Max reset minute |
| 8313 | MinMax Reset Cycle Period | 7 day(s) | Escrito mediante reglas | AppType_SP11#aplicacion > General > Min/Max reset each |
| 8314 | MinMax Start Reset Cycle in | 1 Days | Escrito mediante reglas | AppType_SP11#aplicacion > General > Min/Max days until start |
| 8315 | Meter resolution | Standard | Sin transferencia directa | Resolución de energía: localizar opción equivalente y escala real de contadores; no deducir por coincidencia nominal. |
| 0401 | Waveform Capture | Save with TRIP | Escrito mediante reglas | RECORDER_DEF > Control > Storage |
| 0402 | Scope of Waveform Data | Fault event | Sin transferencia directa | Alcance de registro de perturbografía: verificar agrupación y señales registradas; no confundir con condición de inicio o almacenamiento. |
| 0403 | Max. length of a Waveform Capture Record | 0,80 sec | Escrito mediante reglas | RECORDER_DEF > Control > Maximum record time |
| 0404 | Captured Waveform Prior to Trigger | 0,10 sec | Escrito mediante reglas | RECORDER_DEF > Control > Pre-trigger time |
| 0405 | Captured Waveform after Event | 0,10 sec | Escrito mediante reglas | RECORDER_DEF > Control > Post-trigger time |
| 0406 | Capture Time via Binary Input | 0,50 sec | Escrito mediante reglas | RECORDER_DEF > Control > Manual record time |
| 0610 | Fault Display on LED / LCD | Display Targets on every Pickup | Escrito mediante reglas | AppType_SP11#aplicacion > General > Fault-display |
| 0611 | Spontaneous display of flt.annunciations | NO | Sin transferencia directa | Anuncios espontáneos de falla: identificar configuración HMI de eventos y comportamiento equivalente. |

## Límites críticos

- La corriente de tierra del origen es 3I0 calculada. La función básica disponible no expone el selector de medida. No se escriben umbrales de tierra hasta disponer de una función y conexión compatibles.
- El TEA-X incluye ajuste de fallo de interruptor, pero la selección de contactos y las rutas de arranque/disparo requieren validación; ajustar Mode, T2 y umbral no traslada toda la lógica.
- El parámetro 0280 NO impide la supervisión de suma del origen. Se deja OFF el bloque S5 de suma; para YES se requiere validar conexión, umbrales y disponibilidad.
- Los parámetros de medias y mínimos/máximos se trasladan a ajustes del equipo; falta comprobar que las funciones de medición estén configuradas con las mismas magnitudes.
- Los manuales consultados son anteriores a la versión de configuración V11.02.01 del printout; el firmware efectivo del relé no queda acreditado por esa etiqueta.
