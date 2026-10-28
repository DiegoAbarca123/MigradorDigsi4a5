# Incorporación de pendientes del caso 721

Documento histórico del 21 de octubre. Resultado posterior: [223/246 parámetros y 23 pendientes, revisión del 26 de octubre](CIERRE_PENDIENTES_721_20261026.md).

Revisión: 2026-10-21. Plantilla independiente del caso 724 y referencia no EESS. Se mantiene la prioridad de los valores de DIGSI 4 y el contraste documental con los planos.

Se incorporaron 18 de los 69 parámetros antes sin transferencia directa. El inventario pasa de 177 a 195 parámetros con reglas de escritura, de 246 totales. Quedan 51. Las 239 reglas aplicadas coinciden con el recálculo del origen; 10 reglas no aplican. No hay errores de escritura ni de incorporación estructural en esta prueba.

Los habilitadores combinados se escriben de forma explícita: un OFF global domina a una etapa ON; un ON global no reactiva una etapa OFF. No se consideran equivalentes las etapas de sobre y subfrecuencia. El umbral infinito I>> se representa por Mode Off y conserva sus ajustes latentes; no se escribe un infinito numérico que el destino no admite.

## Parámetros incorporados

| Dirección | Parámetro | Valor original | Destino escrito |
|---|---|---|---|
| 0104 | Oscillographic Fault Records | Enabled  | RECORDER_DEF > General > Mode |
| 0127 | DMT 1Phase | Enabled  | Gnd_overcurrent > Definite-T 1 > Mode |
| 0131 | (sensitive) Earth fault | Definite Time only  | dir_sens_GFP > V0> 1 > Mode  /  dir_sens_GFP > 3I0> cos/sinφ1 > Mode |
| 0130 | (sens.) Earth fault dir. characteristic | cos phi / sin phi measurement (standard)  | dir_sens_GFP > 3I0> cos/sinφ1 > Dir. measuring method |
| 0141 | Startup Time Supervision for Motors | Enabled  | StartTimeSV > Inverse-T 1 > Mode |
| 0142 | Thermal Overload Protection | Without ambient temperature measurement  | TOLP > 49 Th.overl. 1 > Mode |
| 0143 | Startup Counter for Motors | Enabled  | Motor_RestartInhibit > Thermal stage > Mode |
| 0144 | Load Jam Protection | Enabled  | FGType_Motor#grupo > Load-jam prot. > Mode |
| 0150 | Under / Overvoltage Protection | Enabled  | Overvoltage_3ph > Definite-T 1 > Mode  /  Overvoltage_3ph > Definite-T 2 > Mode  /  ^FNType_Undervoltage_3ph_3pol$ > Definite-T 1 > Mode  /  ^FNType_Undervoltage_3ph_3pol$ > Definite-T 2 > Mode |
| 0154 | Over / Underfrequency Protection | Enabled  | UFQP > Stage 1 > Mode  /  UFQP > Stage 2 > Mode  /  UFQP > Stage 3 > Mode  /  UFQP > Stage 4 > Mode |
| 1101 | Measurement: Full Scale Voltage (100%) | 3.30 kV | FGType_Breaker_3pol#grupo > General > Rated voltage |
| 1201 | Phase Time Overcurrent | ON  | ^FNType_3ph_overcurrent_3pol$ > Definite-T 1 > Mode  /  ^FNType_3ph_overcurrent_3pol$ > Inverse-T 1 > Mode |
| 1220A | I>> measurement of | Fundamental component  | ^FNType_3ph_overcurrent_3pol_Bas$ > Definite-T 2 > Method of measurement |
| 1202 | I>> Pickup | ∞ A | ^FNType_3ph_overcurrent_3pol_Bas$ > Definite-T 2 > Mode |
| 1203 | T I>> Time Delay | 0.00 sec | ^FNType_3ph_overcurrent_3pol_Bas$ > Definite-T 2 > Operate delay |
| 2704 | T 1Phase O/C I>> Time Delay | 0.00 sec | Gnd_overcurrent > Definite-T 2 > Operate delay |
| 5401 | Over / Under Frequency Protection | ON  | UFQP > Stage 1 > Mode  /  UFQP > Stage 2 > Mode  /  UFQP > Stage 3 > Mode  /  UFQP > Stage 4 > Mode |
| 3101 | (Sensitive) Earth Fault | ON  | dir_sens_GFP > V0> 1 > Mode  /  dir_sens_GFP > 3I0> cos/sinφ1 > Mode |

## Pendientes que no se han agregado

No se fabricaron ajustes de biblioteca ni correspondencias solo por coincidencia de números. Las siguientes categorías describen el trabajo restante; la ausencia de una regla no demuestra ausencia funcional en DIGSI 5.

| Dirección | Parámetro | Valor original | Qué falta |
|---|---|---|---|
| 0103 | Setting Group Change Option | Disabled  | Opción de configuración/disponibilidad, interfaz o estructura. Falta su traducción individual y trazabilidad; la presencia o ausencia de funciones en la plantilla no acredita transferencia. |
| 0112 | DMT / IDMT Phase | Time Overcurrent Curve  IEC  | Opción de configuración/disponibilidad, interfaz o estructura. Falta su traducción individual y trazabilidad; la presencia o ausencia de funciones en la plantilla no acredita transferencia. |
| 0113 | DMT / IDMT Earth | Definite Time only  | Opción de configuración/disponibilidad, interfaz o estructura. Falta su traducción individual y trazabilidad; la presencia o ausencia de funciones en la plantilla no acredita transferencia. |
| 0115 | DMT / IDMT Directional Phase | Disabled  | Opción de configuración/disponibilidad, interfaz o estructura. Falta su traducción individual y trazabilidad; la presencia o ausencia de funciones en la plantilla no acredita transferencia. |
| 0116 | DMT / IDMT Directional Earth | Disabled  | Opción de configuración/disponibilidad, interfaz o estructura. Falta su traducción individual y trazabilidad; la presencia o ausencia de funciones en la plantilla no acredita transferencia. |
| 0117 | Cold Load Pickup | Disabled  | Opción de configuración/disponibilidad, interfaz o estructura. Falta su traducción individual y trazabilidad; la presencia o ausencia de funciones en la plantilla no acredita transferencia. |
| 0122 | 2nd Harmonic Inrush Restraint | Disabled  | Opción de configuración/disponibilidad, interfaz o estructura. Falta su traducción individual y trazabilidad; la presencia o ausencia de funciones en la plantilla no acredita transferencia. |
| 0170 | Breaker Failure Protection | Disabled  | Opción de configuración/disponibilidad, interfaz o estructura. Falta su traducción individual y trazabilidad; la presencia o ausencia de funciones en la plantilla no acredita transferencia. |
| 0172 | Circuit Breaker Wear Monitoring | Disabled  | Opción de configuración/disponibilidad, interfaz o estructura. Falta su traducción individual y trazabilidad; la presencia o ausencia de funciones en la plantilla no acredita transferencia. |
| 0182 | Trip Circuit Supervision | Disabled  | Opción de configuración/disponibilidad, interfaz o estructura. Falta su traducción individual y trazabilidad; la presencia o ausencia de funciones en la plantilla no acredita transferencia. |
| 0190 | External Temperature Input | Port C  | Opción de configuración/disponibilidad, interfaz o estructura. Falta su traducción individual y trazabilidad; la presencia o ausencia de funciones en la plantilla no acredita transferencia. |
| 0191 | Ext. Temperature Input Connection Type | 12 RTD half duplex operation | Opción de configuración/disponibilidad, interfaz o estructura. Falta su traducción individual y trazabilidad; la presencia o ausencia de funciones en la plantilla no acredita transferencia. |
| 0276 | Unit of temperature measurement | Degree Celsius  | Correspondencia contextual de unidades o topología: verificar alcance y conexiones, no tratar la opción como un Mode genérico. |
| 0280 | Holmgreen-conn. (for fast sum-i-monit.) | NO  | Correspondencia contextual de unidades o topología: verificar alcance y conexiones, no tratar la opción como un Mode genérico. |
| 0240 | VT Connection, single-phase | NO  | Correspondencia contextual de unidades o topología: verificar alcance y conexiones, no tratar la opción como un Mode genérico. |
| 0250A | Time Overcurrent with 2 phase prot. | OFF  | Correspondencia contextual de unidades o topología: verificar alcance y conexiones, no tratar la opción como un Mode genérico. |
| 0211A | Maximum Close Command Duration | 1.00 sec | No hay un temporizador de destino funcionalmente equivalente demostrado; no sustituir por Action time, feedback o dropout. |
| 1213A | Manual Close Mode | I> instantaneously  | Requiere verificar la condición de habilitación, aceleración o combinación/dirección de señales. No basta copiar un umbral o activar un Mode. |
| 1301 | Earth Time Overcurrent | OFF  | Separar la protección residual de la monofásica: la base usa OC-gnd para 270x. Estos valores no pueden sobrescribir esa misma etapa; falta incorporar la estructura independiente y/o las etapas residuales. |
| 1313A | Manual Close Mode | IE> instantaneously  | Separar la protección residual de la monofásica: la base usa OC-gnd para 270x. Estos valores no pueden sobrescribir esa misma etapa; falta incorporar la estructura independiente y/o las etapas residuales. |
| 1315A | Dropout Time Delay DMT Earth | 0.00 sec | Separar la protección residual de la monofásica: la base usa OC-gnd para 270x. Estos valores no pueden sobrescribir esa misma etapa; falta incorporar la estructura independiente y/o las etapas residuales. |
| 1219A | I>>> measurement of | Fundamental component  | Falta una tercera etapa de fases en la biblioteca disponible, con identidad, dependencias y habilitación verificadas. |
| 1216A | I>>> active | Always  | Falta una tercera etapa de fases en la biblioteca disponible, con identidad, dependencias y habilitación verificadas. |
| 1217 | I>>> Pickup | ∞ A | Falta una tercera etapa de fases en la biblioteca disponible, con identidad, dependencias y habilitación verificadas. |
| 1218 | T I>>> Time Delay | 0.00 sec | Falta una tercera etapa de fases en la biblioteca disponible, con identidad, dependencias y habilitación verificadas. |
| 1214A | I>> active | Always  | Requiere verificar la condición de habilitación, aceleración o combinación/dirección de señales. No basta copiar un umbral o activar un Mode. |
| 1223 | Voltage Influence | NO  | Requiere verificar la condición de habilitación, aceleración o combinación/dirección de señales. No basta copiar un umbral o activar un Mode. |
| 1224 | U< Threshold for Release Ip | 75.0 V | Requiere verificar la condición de habilitación, aceleración o combinación/dirección de señales. No basta copiar un umbral o activar un Mode. |
| 1319A | IE>>> measurement of | Fundamental component  | Separar la protección residual de la monofásica: la base usa OC-gnd para 270x. Estos valores no pueden sobrescribir esa misma etapa; falta incorporar la estructura independiente y/o las etapas residuales. |
| 1316A | IE>>> active | Always  | Separar la protección residual de la monofásica: la base usa OC-gnd para 270x. Estos valores no pueden sobrescribir esa misma etapa; falta incorporar la estructura independiente y/o las etapas residuales. |
| 1317 | IE>>> Pickup | ∞ A | Separar la protección residual de la monofásica: la base usa OC-gnd para 270x. Estos valores no pueden sobrescribir esa misma etapa; falta incorporar la estructura independiente y/o las etapas residuales. |
| 1318 | T IE>>> Time Delay | 0.00 sec | Separar la protección residual de la monofásica: la base usa OC-gnd para 270x. Estos valores no pueden sobrescribir esa misma etapa; falta incorporar la estructura independiente y/o las etapas residuales. |
| 1320A | IE>> measurement of | Fundamental component  | Separar la protección residual de la monofásica: la base usa OC-gnd para 270x. Estos valores no pueden sobrescribir esa misma etapa; falta incorporar la estructura independiente y/o las etapas residuales. |
| 1314A | IE>> active | Always  | Separar la protección residual de la monofásica: la base usa OC-gnd para 270x. Estos valores no pueden sobrescribir esa misma etapa; falta incorporar la estructura independiente y/o las etapas residuales. |
| 1302 | IE>> Pickup | ∞ A | Separar la protección residual de la monofásica: la base usa OC-gnd para 270x. Estos valores no pueden sobrescribir esa misma etapa; falta incorporar la estructura independiente y/o las etapas residuales. |
| 1303 | T IE>> Time Delay | 0.00 sec | Separar la protección residual de la monofásica: la base usa OC-gnd para 270x. Estos valores no pueden sobrescribir esa misma etapa; falta incorporar la estructura independiente y/o las etapas residuales. |
| 1321A | IE> measurement of | Fundamental component  | Separar la protección residual de la monofásica: la base usa OC-gnd para 270x. Estos valores no pueden sobrescribir esa misma etapa; falta incorporar la estructura independiente y/o las etapas residuales. |
| 1304 | IE> Pickup | 0.25 A | Separar la protección residual de la monofásica: la base usa OC-gnd para 270x. Estos valores no pueden sobrescribir esa misma etapa; falta incorporar la estructura independiente y/o las etapas residuales. |
| 1305 | T IE> Time Delay | 0.00 sec | Separar la protección residual de la monofásica: la base usa OC-gnd para 270x. Estos valores no pueden sobrescribir esa misma etapa; falta incorporar la estructura independiente y/o las etapas residuales. |
| 5412 | F4 Pickup | 51.00 Hz | F4 es sobrefrecuencia. No hay una función de sobrefrecuencia verificada en las fuentes disponibles; no escribirla en Stage 4 de subfrecuencia. |
| 5414 | T F4 Time delay | 30.00 sec | F4 es sobrefrecuencia. No hay una función de sobrefrecuencia verificada en las fuentes disponibles; no escribirla en Stage 4 de subfrecuencia. |
| 3130 | Sensitive Earth Fault PICKUP criteria | Uen/3U0 OR  IEE  | Requiere verificar la condición de habilitación, aceleración o combinación/dirección de señales. No basta copiar un umbral o activar un Mode. |
| 3122 | Direction IEE> / IEEp | Forward  | Requiere verificar la condición de habilitación, aceleración o combinación/dirección de señales. No basta copiar un umbral o activar un Mode. |
| 3126 | Reset Delay | 1 sec | No hay un temporizador de destino funcionalmente equivalente demostrado; no sustituir por Action time, feedback o dropout. |
| 8315 | Meter resolution | Standard  | Falta correspondencia de resolución del contador, alcance del registrador o página HMI; no usar ajustes de nombre parecido con otra finalidad. |
| 0402 | Scope of Waveform Data | Power System fault  | Falta correspondencia de resolución del contador, alcance del registrador o página HMI; no usar ajustes de nombre parecido con otra finalidad. |
| 0640 | Start image Default Display | image 1  | Falta correspondencia de resolución del contador, alcance del registrador o página HMI; no usar ajustes de nombre parecido con otra finalidad. |
| Flx 01:Mode of Operation | Mode of Operation | Without Phase Reference  | La etapa df/dt está identificada y sus umbral/retardo migrados. Falta trasladar o justificar por separado esta opción/temporización y sus conexiones; no equiparar reposición temporal con diferencial de frecuencia. |
| Flx 01:Selection of Measured Quantity | Selection of Measured Quantity | Rate of Frequency Change (df/dt) falling  | La etapa df/dt está identificada y sus umbral/retardo migrados. Falta trasladar o justificar por separado esta opción/temporización y sus conexiones; no equiparar reposición temporal con diferencial de frecuencia. |
| Flx 01A:Pickup Time Delay | Pickup Time Delay | 0.00 sec | La etapa df/dt está identificada y sus umbral/retardo migrados. Falta trasladar o justificar por separado esta opción/temporización y sus conexiones; no equiparar reposición temporal con diferencial de frecuencia. |
| Flx 01A:Dropout Time Delay | Dropout Time Delay | 0.00 sec | La etapa df/dt está identificada y sus umbral/retardo migrados. Falta trasladar o justificar por separado esta opción/temporización y sus conexiones; no equiparar reposición temporal con diferencial de frecuencia. |

## Validación

Suite general: 38 pruebas pasadas, 2 omitidas por disponibilidad de archivos. Tras reforzar la segunda etapa monofásica y añadir una prueba de escala/valores latentes: 3 pruebas focalizadas pasadas. La comparación de escala usa valores distintos del nominal del TP para evitar que la coincidencia de valores oculte un mapeo incorrecto.

No se ha validado la importación en DIGSI 5. Persisten advertencias de rango, estructura incorporada entre revisiones V11 y lógica/rutas CFC pendientes. No se declara migración completa ni aceptación eléctrica.
