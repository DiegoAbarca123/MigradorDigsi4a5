# Revisión detallada: 7SJ804 → 7SX800, Incoming 52-3

El CSV de DIGSI 4 es la fuente de valores. La referencia se usa también como plantilla; valores heredados y semejanzas no prueban migración. La prueba no valida importación, conexiones, CFC ni comportamiento físico.

[Abrir informe completo](../trabajos/migraciones/INCOMING_52-3_20261028-002537/informe_migracion.html).

Una regla aplicada puede depender de varios parámetros y no acredita por sí sola la función completa. Cada fila conserva el texto original del CSV.

| Dirección S4 | Parámetro | Valor original | Estado | Destino o comprobación pendiente |
|---|---|---|---|---|
| 0103 | Setting Group Change Option | Disabled | Escrito mediante reglas | AppType_SP11#aplicacion > General > Activat. of settings group |
| 0104 | Oscillographic Fault Records | Enabled | Escrito mediante reglas | RECORDER_DEF > General > Mode |
| 0112 | DMT / IDMT Phase | Time Overcurrent Curve  IEC | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Definite-T 1 > Mode / ^FNType_3ph_overcurrent_3pol$ > Inverse-T 1 > Mode / ^FNType_3ph_overcurrent_3pol$ > Inverse-T 1 > Type of character. curve |
| 0113 | DMT / IDMT Earth | Definite Time only | Escrito mediante reglas | ^FNType_Gnd_overcurrent_Bas$ > Inverse-T 1 > Mode |
| 0115 | DMT / IDMT Directional Phase | Disabled | Sin transferencia directa | Función deshabilitada en origen: identificar función o agrupación S5, comprobar estado OFF y sus interacciones; no asumir equivalencia solo por ausencia de nombre. |
| 0116 | DMT / IDMT Directional Earth | Disabled | Sin transferencia directa | Función deshabilitada en origen: identificar función o agrupación S5, comprobar estado OFF y sus interacciones; no asumir equivalencia solo por ausencia de nombre. |
| 0117 | Cold Load Pickup | Disabled | Sin transferencia directa | Función deshabilitada en origen: identificar función o agrupación S5, comprobar estado OFF y sus interacciones; no asumir equivalencia solo por ausencia de nombre. |
| 0122 | 2nd Harmonic Inrush Restraint | Disabled | Sin transferencia directa | Función deshabilitada en origen: identificar función o agrupación S5, comprobar estado OFF y sus interacciones; no asumir equivalencia solo por ausencia de nombre. |
| 0131 | (sensitive) Earth fault | Disabled | Sin transferencia directa | Función deshabilitada en origen: identificar función o agrupación S5, comprobar estado OFF y sus interacciones; no asumir equivalencia solo por ausencia de nombre. |
| 0130 | (sens.) Earth fault dir. characteristic | cos phi / sin phi measurement (standard) | Sin transferencia directa | Opción direccional latente de una función deshabilitada: localizar estructura compatible sin activar la función. |
| 0133 | Intermittent earth fault protection | Disabled | Sin transferencia directa | Función deshabilitada en origen: identificar función o agrupación S5, comprobar estado OFF y sus interacciones; no asumir equivalencia solo por ausencia de nombre. |
| 0140 | Unbalance Load (Negative Sequence) | Disabled | Sin transferencia directa | Función deshabilitada en origen: identificar función o agrupación S5, comprobar estado OFF y sus interacciones; no asumir equivalencia solo por ausencia de nombre. |
| 0142 | Thermal Overload Protection | Without ambient temperature measurement | Sin transferencia directa | Función térmica disponible sin medida de ambiente: confirmar condiciones S5 y selección de temperatura; la etapa está OFF en el origen. |
| 0150 | Under / Overvoltage Protection | Disabled | Sin transferencia directa | Función deshabilitada en origen: identificar función o agrupación S5, comprobar estado OFF y sus interacciones; no asumir equivalencia solo por ausencia de nombre. |
| 0154 | Over / Underfrequency Protection | Disabled | Sin transferencia directa | Función deshabilitada en origen: identificar función o agrupación S5, comprobar estado OFF y sus interacciones; no asumir equivalencia solo por ausencia de nombre. |
| 0170 | Breaker Failure Protection | Disabled | Sin transferencia directa | Función deshabilitada en origen: identificar función o agrupación S5, comprobar estado OFF y sus interacciones; no asumir equivalencia solo por ausencia de nombre. |
| 0172 | Circuit Breaker Wear Monitoring | Disabled | Sin transferencia directa | Función deshabilitada en origen: identificar función o agrupación S5, comprobar estado OFF y sus interacciones; no asumir equivalencia solo por ausencia de nombre. |
| 0182 | Trip Circuit Supervision | Disabled | Sin transferencia directa | Función deshabilitada en origen: identificar función o agrupación S5, comprobar estado OFF y sus interacciones; no asumir equivalencia solo por ausencia de nombre. |
| 0192 | Capacitive voltage measurement | NO | Sin transferencia directa | Medición capacitiva de tensión: identificar hardware y modo de medida S5; no asignar a otro tipo de sensor por nombre. |
| 0214 | Rated Frequency | 50 Hz | Sin transferencia directa | Frecuencia nominal S4 50 Hz: comparar configuración del equipo y campo S5 de solo lectura; no se cuenta como escritura individual. |
| 0209 | Phase Sequence | L1 L3 L2 | Escrito mediante reglas | FGType_PowerSystem#grupo > General > Phase sequence |
| 0201 | CT Starpoint | towards Line | Escrito mediante reglas | ^FNType_MUCurrent_3ph$ > CT 3-phase > Neutr.point in dir.of ref.obj |
| 0280 | Holmgreen-conn. (for fast sum-i-monit.) | NO | Escrito mediante reglas | ^FNType_MUCurrent_3ph$ > Supv. sum I > Mode |
| 0251A | CT Connection | IL1, IL2, IL3, (IE) | Sin transferencia directa | TC de tierra: el origen requiere IE medida y TC 400/1 A. El printout presenta IN separado en 1C7-1C8, pero el TEA-X declara solo tres fases. Verificar y configurar el punto y la conexión antes de activar protección. |
| 0213 | VT Connection, three-phase | U12, U23 | Escrito mediante reglas | ^FNType_MUVoltage_3ph$ > VT 3-phase > VT connection |
| 0235A | Storage of th. Replicas w/o Power Supply | YES | Escrito mediante reglas | ^FNType_TOLP_3ph_Adv$ > 49 Th.overl. 1 > Storage of thermal replica |
| 0250A | Time Overcurrent with 2 phase prot. | OFF | Sin transferencia directa | Protección de dos fases OFF: verificar selección de las tres fases y cableado de la función S5. |
| 0613A | (I) DMT Earth Overcurrent with | IE (measured) | Sin transferencia directa | TC de tierra: el origen requiere IE medida y TC 400/1 A. El printout presenta IN separado en 1C7-1C8, pero el TEA-X declara solo tres fases. Verificar y configurar el punto y la conexión antes de activar protección. |
| 0204 | CT Rated Primary Current | 3000 A | Escrito mediante reglas | ^FNType_MUCurrent_3ph$ > CT 3-phase > Rated primary current |
| 0205 | CT Rated Secondary Current | 5A | Escrito mediante reglas | ^FNType_MUCurrent_3ph$ > CT 3-phase > Rated secondary current |
| 0217 | IE-CT rated primary current | 400 A | Sin transferencia directa | TC de tierra: el origen requiere IE medida y TC 400/1 A. El printout presenta IN separado en 1C7-1C8, pero el TEA-X declara solo tres fases. Verificar y configurar el punto y la conexión antes de activar protección. |
| 0218 | IE-CT rated secondary current | 1A | Sin transferencia directa | TC de tierra: el origen requiere IE medida y TC 400/1 A. El printout presenta IN separado en 1C7-1C8, pero el TEA-X declara solo tres fases. Verificar y configurar el punto y la conexión antes de activar protección. |
| 0202 | Rated Primary Voltage | 3,30 kV | Escrito mediante reglas | ^FNType_MUVoltage_3ph$ > VT 3-phase > Rated primary voltage |
| 0203 | Rated Secondary Voltage (L-L) | 110 V | Escrito mediante reglas | ^FNType_MUVoltage_3ph$ > VT 3-phase > Rated secondary voltage |
| 0210A | Minimum TRIP Command Duration | 0,15 sec | Escrito mediante reglas | FGType_Breaker_3pol#grupo > Circuit break. > Output time |
| 0211A | Maximum Close Command Duration | 1,00 sec | Sin transferencia directa | Tiempo máximo de cierre: identificar semántica S5 equivalente; no confundir con duración de disparo ni supervisión de feedback. |
| 0212 | Closed Breaker Min. Current Threshold | 0,20 A | Escrito mediante reglas | FGType_Breaker_3pol#grupo > General > Current thresh. CB open / ^FNType_TOLP_3ph_Adv$ > 49 Th.overl. 1 > Imin cooling |
| 0220 | Threshold for Binary Input 1 | Threshold for Binary Input: 88V | Sin transferencia directa | Umbral de entrada binaria 88 V: comprobar configuración por canal y hardware; el printout muestra 44/88 V, pero falta trazabilidad entre entradas S4 y S5. |
| 0221 | Threshold for Binary Input 2 | Threshold for Binary Input: 88V | Sin transferencia directa | Umbral de entrada binaria 88 V: comprobar configuración por canal y hardware; el printout muestra 44/88 V, pero falta trazabilidad entre entradas S4 y S5. |
| 0222 | Threshold for Binary Input 3 | Threshold for Binary Input: 88V | Sin transferencia directa | Umbral de entrada binaria 88 V: comprobar configuración por canal y hardware; el printout muestra 44/88 V, pero falta trazabilidad entre entradas S4 y S5. |
| 0223 | Threshold for Binary Input 4 | Threshold for Binary Input: 88V | Sin transferencia directa | Umbral de entrada binaria 88 V: comprobar configuración por canal y hardware; el printout muestra 44/88 V, pero falta trazabilidad entre entradas S4 y S5. |
| 0224 | Threshold for Binary Input 5 | Threshold for Binary Input: 88V | Sin transferencia directa | Umbral de entrada binaria 88 V: comprobar configuración por canal y hardware; el printout muestra 44/88 V, pero falta trazabilidad entre entradas S4 y S5. |
| 0225 | Threshold for Binary Input 6 | Threshold for Binary Input: 88V | Sin transferencia directa | Umbral de entrada binaria 88 V: comprobar configuración por canal y hardware; el printout muestra 44/88 V, pero falta trazabilidad entre entradas S4 y S5. |
| 0226 | Threshold for Binary Input 7 | Threshold for Binary Input: 88V | Sin transferencia directa | Umbral de entrada binaria 88 V: comprobar configuración por canal y hardware; el printout muestra 44/88 V, pero falta trazabilidad entre entradas S4 y S5. |
| 1101 | Measurement: Full Scale Voltage (100%) | 3,30 kV | Sin transferencia directa | Escala de visualización de medidas: localizar campo S5 con la misma función y base; no confundir con TC/TP nominal. |
| 1102 | Measurement: Full Scale Current (100%) | 3000 A | Sin transferencia directa | Escala de visualización de medidas: localizar campo S5 con la misma función y base; no confundir con TC/TP nominal. |
| 1107 | Motor Start Current (BLK OVL,Start Mon.) | 2,00 A | Sin transferencia directa | Intensidad de arranque de motor: identificar lógica de bloqueo/supervisión y si aplica al objeto protegido; no deducirla de la intensidad nominal. |
| 1108 | P,Q operational measured values sign | not reversed | Sin transferencia directa | Signo de P y Q: comprobar configuración de signos y dirección de referencia del punto de medida S5. |
| 1201 | Phase Time Overcurrent | ON | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Definite-T 1 > Mode / ^FNType_3ph_overcurrent_3pol$ > Inverse-T 1 > Mode |
| 1213A | Manual Close Mode | I>> instantaneously | Sin transferencia directa | Cierre manual instantáneo: comprobar señal de cierre, etapa afectada, ventana y lógica de aceleración; I>> e IE>> están en infinito en este caso. |
| 1215A | Dropout Time Delay DMT Phase | 0,00 sec | Sin transferencia directa | Retardo de reposición DMT: identificar y trasladar por todas las etapas aplicables; no confundir con retardo de disparo. |
| 1301 | Earth Time Overcurrent | ON | Sin transferencia directa | Etapas y habilitación de tierra: las dos etapas definidas disponibles están OFF por umbrales infinitos; comprobar IE medida, función completa y etapas ausentes antes de activar. |
| 1313A | Manual Close Mode | IE>> instantaneously | Sin transferencia directa | Cierre manual instantáneo: comprobar señal de cierre, etapa afectada, ventana y lógica de aceleración; I>> e IE>> están en infinito en este caso. |
| 1315A | Dropout Time Delay DMT Earth | 0,00 sec | Sin transferencia directa | Retardo de reposición DMT: identificar y trasladar por todas las etapas aplicables; no confundir con retardo de disparo. |
| 1219A | I>>> measurement of | Fundamental component | Sin transferencia directa | Segunda o tercera etapa de fase: esta plantilla solo contiene una etapa de tiempo definido. En este caso los umbrales de las etapas faltantes son infinito; verificar comportamiento y crear etapa compatible si otro origen la necesita. |
| 1216A | I>>> active | Always | Sin transferencia directa | Segunda o tercera etapa de fase: esta plantilla solo contiene una etapa de tiempo definido. En este caso los umbrales de las etapas faltantes son infinito; verificar comportamiento y crear etapa compatible si otro origen la necesita. |
| 1217 | I>>> Pickup | oo A | Sin transferencia directa | Segunda o tercera etapa de fase: esta plantilla solo contiene una etapa de tiempo definido. En este caso los umbrales de las etapas faltantes son infinito; verificar comportamiento y crear etapa compatible si otro origen la necesita. |
| 1218 | T I>>> Time Delay | 0,00 sec | Sin transferencia directa | Segunda o tercera etapa de fase: esta plantilla solo contiene una etapa de tiempo definido. En este caso los umbrales de las etapas faltantes son infinito; verificar comportamiento y crear etapa compatible si otro origen la necesita. |
| 1220A | I>> measurement of | Fundamental component | Sin transferencia directa | Segunda o tercera etapa de fase: esta plantilla solo contiene una etapa de tiempo definido. En este caso los umbrales de las etapas faltantes son infinito; verificar comportamiento y crear etapa compatible si otro origen la necesita. |
| 1214A | I>> active | Always | Sin transferencia directa | Identificar significado, función o estructura correspondiente, y dependencias S5. |
| 1202 | I>> Pickup | oo A | Sin transferencia directa | Segunda o tercera etapa de fase: esta plantilla solo contiene una etapa de tiempo definido. En este caso los umbrales de las etapas faltantes son infinito; verificar comportamiento y crear etapa compatible si otro origen la necesita. |
| 1203 | T I>> Time Delay | 0,00 sec | Sin transferencia directa | Segunda o tercera etapa de fase: esta plantilla solo contiene una etapa de tiempo definido. En este caso los umbrales de las etapas faltantes son infinito; verificar comportamiento y crear etapa compatible si otro origen la necesita. |
| 1221A | I> measurement of | Fundamental component | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Definite-T 1 > Method of measurement |
| 1204 | I> Pickup | oo A | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Definite-T 1 > Mode |
| 1205 | T I> Time Delay | 0,00 sec | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Definite-T 1 > Operate delay |
| 1222A | Ip measurement of | Fundamental component | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Inverse-T 1 > Method of measurement |
| 1207 | Ip Pickup | 5,03 A | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Inverse-T 1 > Mode / ^FNType_3ph_overcurrent_3pol$ > Inverse-T 1 > Threshold |
| 1208 | T Ip Time Dial | 0,53 sec | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Inverse-T 1 > Time dial |
| 1210 | Drop-Out Characteristic | Instantaneous | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Inverse-T 1 > Reset |
| 1211 | IEC Curve | Extremely Inverse | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Inverse-T 1 > Type of character. curve |
| 1223 | Voltage Influence | NO | Sin transferencia directa | Influencia de tensión sobre Ip: origen indica NO; identificar la lógica y conservar el umbral latente sin activarla. |
| 1224 | U< Threshold for Release Ip | 75,0 V | Sin transferencia directa | Influencia de tensión sobre Ip: origen indica NO; identificar la lógica y conservar el umbral latente sin activarla. |
| 1319A | IE>>> measurement of | Fundamental component | Sin transferencia directa | Etapas y habilitación de tierra: las dos etapas definidas disponibles están OFF por umbrales infinitos; comprobar IE medida, función completa y etapas ausentes antes de activar. |
| 1317 | IE>>> Pickup | oo A | Sin transferencia directa | Etapas y habilitación de tierra: las dos etapas definidas disponibles están OFF por umbrales infinitos; comprobar IE medida, función completa y etapas ausentes antes de activar. |
| 1318 | T IE>>> Time Delay | 0,00 sec | Sin transferencia directa | Etapas y habilitación de tierra: las dos etapas definidas disponibles están OFF por umbrales infinitos; comprobar IE medida, función completa y etapas ausentes antes de activar. |
| 1320A | IE>> measurement of | Fundamental component | Escrito mediante reglas | ^FNType_Gnd_overcurrent_Bas$ > Definite-T 2 > Method of measurement |
| 1302 | IE>> Pickup | oo A | Escrito mediante reglas | ^FNType_Gnd_overcurrent_Bas$ > Definite-T 2 > Mode |
| 1303 | T IE>> Time Delay | 0,00 sec | Escrito mediante reglas | ^FNType_Gnd_overcurrent_Bas$ > Definite-T 2 > Operate delay |
| 1321A | IE> measurement of | Fundamental component | Escrito mediante reglas | ^FNType_Gnd_overcurrent_Bas$ > Definite-T 1 > Method of measurement |
| 1304 | IE> Pickup | oo A | Escrito mediante reglas | ^FNType_Gnd_overcurrent_Bas$ > Definite-T 1 > Mode |
| 1305 | T IE> Time Delay | 0,00 sec | Escrito mediante reglas | ^FNType_Gnd_overcurrent_Bas$ > Definite-T 1 > Operate delay |
| 1314A | IE>> active | Always | Sin transferencia directa | Etapas y habilitación de tierra: las dos etapas definidas disponibles están OFF por umbrales infinitos; comprobar IE medida, función completa y etapas ausentes antes de activar. |
| 1316A | IE>>> active | Always | Sin transferencia directa | Etapas y habilitación de tierra: las dos etapas definidas disponibles están OFF por umbrales infinitos; comprobar IE medida, función completa y etapas ausentes antes de activar. |
| 1322A | IEp measurement of | Fundamental component | Sin transferencia directa | Etapas y habilitación de tierra: las dos etapas definidas disponibles están OFF por umbrales infinitos; comprobar IE medida, función completa y etapas ausentes antes de activar. |
| 4201 | Thermal overload protection | OFF | Escrito mediante reglas | ^FNType_TOLP_3ph_Adv$ > 49 Th.overl. 1 > Mode |
| 4202 | K-Factor | 1,10 | Escrito mediante reglas | ^FNType_TOLP_3ph_Adv$ > 49 Th.overl. 1 > K-factor |
| 4203 | Time Constant | 100,0 min | Escrito mediante reglas | ^FNType_TOLP_3ph_Adv$ > 49 Th.overl. 1 > Thermal time constant / ^FNType_TOLP_3ph_Adv$ > 49 Th.overl. 1 > Cooling time constant |
| 4204 | Thermal Alarm Stage | 90 % | Escrito mediante reglas | ^FNType_TOLP_3ph_Adv$ > 49 Th.overl. 1 > Threshold thermal warn. / ^FNType_TOLP_3ph_Adv$ > 49 Th.overl. 1 > Dropout threshold operate |
| 4205 | Current Overload Alarm Setpoint | 0,67 A | Escrito mediante reglas | ^FNType_TOLP_3ph_Adv$ > 49 Th.overl. 1 > Threshold current warning |
| 4207A | Kt-FACTOR when motor stops | 1,0 | Escrito mediante reglas | ^FNType_TOLP_3ph_Adv$ > 49 Th.overl. 1 > Cooling time constant |
| 4208A | Emergency time | 100 sec | Escrito mediante reglas | ^FNType_TOLP_3ph_Adv$ > 49 Th.overl. 1 > Emerg. start T overtravel |
| 8101 | Measurement Supervision | ON | Escrito mediante reglas | ^FNType_MUCurrent_3ph$ > Supv. balan. I > Mode / ^FNType_MUVoltage_3ph$ > Supv. balan. V > Mode |
| 8102 | Voltage Threshold for Balance Monitoring | 10 V | Escrito mediante reglas | ^FNType_MUVoltage_3ph$ > Supv. balan. V > Release threshold |
| 8103 | Balance Factor for Voltage Monitor | 0,75 | Escrito mediante reglas | ^FNType_MUVoltage_3ph$ > Supv. balan. V > Threshold min/max |
| 8104 | Current Balance Monitor | 0,50 A | Escrito mediante reglas | ^FNType_MUCurrent_3ph$ > Supv. balan. I > Release threshold |
| 8105 | Balance Factor for Current Monitor | 0,50 | Escrito mediante reglas | ^FNType_MUCurrent_3ph$ > Supv. balan. I > Threshold min/max |
| 8110A | T Balance Factor for Voltage Monitor | 5 sec | Escrito mediante reglas | ^FNType_MUVoltage_3ph$ > Supv. balan. V > Delay failure indication |
| 8111A | T Current Balance Monitor | 5 sec | Escrito mediante reglas | ^FNType_MUCurrent_3ph$ > Supv. balan. I > Delay failure indication |
| 8301 | Demand Calculation Intervals | 60 Min per., 1 Sub. | Escrito mediante reglas | AppType_SP11#aplicacion > General > Average calc. interval / AppType_SP11#aplicacion > General > Average update interval |
| 8302 | Demand Synchronization Time | On the Hour | Escrito mediante reglas | AppType_SP11#aplicacion > General > Average synchroniz. time |
| 8311 | Automatic Cyclic Reset Function | YES | Escrito mediante reglas | AppType_SP11#aplicacion > General > Min/Max cyclic reset |
| 8312 | MinMax Reset Timer | 0 min | Escrito mediante reglas | AppType_SP11#aplicacion > General > Min/Max reset minute |
| 8313 | MinMax Reset Cycle Period | 7 day(s) | Escrito mediante reglas | AppType_SP11#aplicacion > General > Min/Max reset each |
| 8314 | MinMax Start Reset Cycle in | 1 Days | Escrito mediante reglas | AppType_SP11#aplicacion > General > Min/Max days until start |
| 8315 | Meter resolution | Standard | Sin transferencia directa | Resolución de energía: identificar escala efectiva de contador; no confundir con restauración de datos. |
| 0401 | Waveform Capture | Save with Pickup | Escrito mediante reglas | RECORDER_DEF > Control > Storage / RECORDER_DEF > Control > Fault recording |
| 0402 | Scope of Waveform Data | Fault event | Sin transferencia directa | Alcance de registro: verificar selección de señales y agrupación de fallas, además de inicio y almacenamiento. |
| 0403 | Max. length of a Waveform Capture Record | 2,00 sec | Escrito mediante reglas | RECORDER_DEF > Control > Maximum record time |
| 0404 | Captured Waveform Prior to Trigger | 0,25 sec | Escrito mediante reglas | RECORDER_DEF > Control > Pre-trigger time |
| 0405 | Captured Waveform after Event | 0,10 sec | Escrito mediante reglas | RECORDER_DEF > Control > Post-trigger time |
| 0406 | Capture Time via Binary Input | 0,50 sec | Escrito mediante reglas | RECORDER_DEF > Control > Manual record time |
| 0610 | Fault Display on LED / LCD | Display Targets on every Pickup | Escrito mediante reglas | AppType_SP11#aplicacion > General > Fault-display |
| 0611 | Spontaneous display of flt.annunciations | NO | Sin transferencia directa | HMI: comprobar visualización espontánea y contenido de la pantalla inicial; nombres de pantalla no demuestran equivalencia. |
| 0640 | Start image Default Display | image 1 | Sin transferencia directa | HMI: comprobar visualización espontánea y contenido de la pantalla inicial; nombres de pantalla no demuestran equivalencia. |
| 0132 | Earth CT | Normal | Sin transferencia directa | TC de tierra: el origen requiere IE medida y TC 400/1 A. El printout presenta IN separado en 1C7-1C8, pero el TEA-X declara solo tres fases. Verificar y configurar el punto y la conexión antes de activar protección. |
| 0700 | GOOSE-Stop | NO | Sin transferencia directa | Comunicación y acceso: verificar servicios GOOSE o acceso DIGSI, según configuración y arquitectura; no cambiar conectividad sin equivalencia identificada. |
| 0660 | IP address [0] (NTP-Primary) | 0 | Sin transferencia directa | NTP: verificar cliente, servidor y configuración de sincronismo destino. Una dirección 0.0.0.0 en el origen no identifica una configuración válida automáticamente. |
| 0661 | IP address [1] (NTP-Primary) | 0 | Sin transferencia directa | NTP: verificar cliente, servidor y configuración de sincronismo destino. Una dirección 0.0.0.0 en el origen no identifica una configuración válida automáticamente. |
| 0662 | IP address [2] (NTP-Primary) | 0 | Sin transferencia directa | NTP: verificar cliente, servidor y configuración de sincronismo destino. Una dirección 0.0.0.0 en el origen no identifica una configuración válida automáticamente. |
| 0663 | IP address [3] (NTP-Primary) | 0 | Sin transferencia directa | NTP: verificar cliente, servidor y configuración de sincronismo destino. Una dirección 0.0.0.0 en el origen no identifica una configuración válida automáticamente. |
| 0664 | IP address [0] (NTP-Sekundary) | 0 | Sin transferencia directa | NTP: verificar cliente, servidor y configuración de sincronismo destino. Una dirección 0.0.0.0 en el origen no identifica una configuración válida automáticamente. |
| 0665 | IP address [1] (NTP-Sekundary) | 0 | Sin transferencia directa | NTP: verificar cliente, servidor y configuración de sincronismo destino. Una dirección 0.0.0.0 en el origen no identifica una configuración válida automáticamente. |
| 0666 | IP address [2] (NTP-Sekundary) | 0 | Sin transferencia directa | NTP: verificar cliente, servidor y configuración de sincronismo destino. Una dirección 0.0.0.0 en el origen no identifica una configuración válida automáticamente. |
| 0667 | IP address [3] (NTP-Sekundary) | 0 | Sin transferencia directa | NTP: verificar cliente, servidor y configuración de sincronismo destino. Una dirección 0.0.0.0 en el origen no identifica una configuración válida automáticamente. |
| 0668 | Client activ | OFF | Sin transferencia directa | NTP: verificar cliente, servidor y configuración de sincronismo destino. Una dirección 0.0.0.0 en el origen no identifica una configuración válida automáticamente. |
| 0669 | Daylight Set | OFF | Escrito mediante reglas | AppType_SP11#aplicacion > Time managem. > Switch daylight sav. time |
| 0670 | Offset for time zone in minutes | 60 min | Escrito mediante reglas | AppType_SP11#aplicacion > Time managem. > Time zone offset to UTC |
| 0671 | Offset for daylight in minutes | 60 min | Escrito mediante reglas | AppType_SP11#aplicacion > Time managem. > Offset daylight sav. time |
| 0672 | month of time set winter to summer | 3 | Sin transferencia directa | Fechas de horario de verano: origen tiene cambio OFF; conservar valores como latentes y traducir el calendario antes de aceptar ON. |
| 0673 | week of time set winter to summer | 5 | Sin transferencia directa | Fechas de horario de verano: origen tiene cambio OFF; conservar valores como latentes y traducir el calendario antes de aceptar ON. |
| 0674 | day of time set winter to summer | Sunday | Sin transferencia directa | Fechas de horario de verano: origen tiene cambio OFF; conservar valores como latentes y traducir el calendario antes de aceptar ON. |
| 0675 | hour of time set winter to summer | 2 | Sin transferencia directa | Fechas de horario de verano: origen tiene cambio OFF; conservar valores como latentes y traducir el calendario antes de aceptar ON. |
| 0676 | month of time set summer to winter | 10 | Sin transferencia directa | Fechas de horario de verano: origen tiene cambio OFF; conservar valores como latentes y traducir el calendario antes de aceptar ON. |
| 0677 | week of time set summer to winter | 5 | Sin transferencia directa | Fechas de horario de verano: origen tiene cambio OFF; conservar valores como latentes y traducir el calendario antes de aceptar ON. |
| 0678 | day of time set summer to winter | Sunday | Sin transferencia directa | Fechas de horario de verano: origen tiene cambio OFF; conservar valores como latentes y traducir el calendario antes de aceptar ON. |
| 0679 | hour of time set summer to winter | 3 | Sin transferencia directa | Fechas de horario de verano: origen tiene cambio OFF; conservar valores como latentes y traducir el calendario antes de aceptar ON. |
| 0651 | DIGSI-config. over EN100 (LC) blocked | OFF | Sin transferencia directa | Comunicación y acceso: verificar servicios GOOSE o acceso DIGSI, según configuración y arquitectura; no cambiar conectividad sin equivalencia identificada. |

## Ajustes agrupados y diferencias

- 4204 se escribe en dos ajustes: alarma térmica y reposición de disparo. S4 manual 7SJ80 p.162 explica que la alarma también es el umbral de reposición; S5 manual 7SX800 p.698 separa ambos.
- Constante de enfriamiento S5 = 4207 × 4203 × 60; se usan segundos. 0212 se utiliza además como umbral de corriente para el enfriamiento. Verificar objeto, curvas y condiciones de parada.
- 0235 YES se traslada a conservación de réplica térmica. El manual S5 p.698 limita la conservación a 500 minutos sin alimentación; el manual S4 p.158 describe almacenamiento no volátil. La equivalencia temporal sigue pendiente.
- El printout pp.7 y 18 declara IN separado en 1C7-1C8 y 400/1 A, coherente con los datos de origen. El TEA-X declara conexión 3-phase, sin SourceRef IN y sin campo primario IN utilizable. Agregar un valor o cambiar una etiqueta no configura el canal; requiere configurar y comprobar la estructura en DIGSI 5.
- 0113 Definite Time only desactiva la etapa inversa de tierra. Los umbrales infinitos 1302 y 1304 desactivan las dos etapas definidas disponibles, pero no acreditan que la fuente de IE ni la función completa estén migradas.
- La configuración del printout es V11.00.01 y el manual aportado V08.70; no se considera confirmada la compatibilidad exacta de firmware ni la importación.
