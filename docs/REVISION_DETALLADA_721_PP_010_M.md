# Revisión detallada: 7SJ621 → 7SK82, 721-PP-010-M

Se contrasta el CSV S4 con una plantilla S5 independiente, el TEA-X de referencia y el printout. El CSV y el DEX tienen MLFB diferentes; no está demostrada su pertenencia a un mismo respaldo. El CSV es la fuente de ajustes utilizada por la prueba.

[Abrir informe de migración](../trabajos/migraciones/721-PP-010-M_20261028-001414/informe_migracion.html).

Participar en una regla aplicada no acredita por sí solo equivalencia funcional integral. Las rutas, CFC, conexiones físicas, ajustes latentes y la importación DIGSI 5 requieren revisión.

| Dirección S4 | Parámetro | Valor original | Estado | Destino o comprobación pendiente |
|---|---|---|---|---|
| 0103 | Setting Group Change Option | Disabled | Escrito mediante reglas | AppType_SP11#aplicacion > General > Activat. of settings group |
| 0104 | Oscillographic Fault Records | Enabled | Escrito mediante reglas | RECORDER_DEF > General > Mode |
| 0112 | DMT / IDMT Phase | Time Overcurrent Curve  IEC | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Inverse-T 1 > Type of character. curve |
| 0113 | DMT / IDMT Earth | Definite Time only | Escrito mediante reglas | ^FNType_Gnd_overcurrent$ > Definite-T 1 > Mode / ^FNType_Gnd_overcurrent$ > Definite-T 2 > Mode / ^FNType_Gnd_overcurrent$ > Definite-T 3 > Mode |
| 0115 | DMT / IDMT Directional Phase | Disabled | Sin transferencia directa | Función deshabilitada en S4: confirmar ausencia o deshabilitación de la función y sus bloques S5; no contar solo la falta de un nombre como prueba completa. |
| 0116 | DMT / IDMT Directional Earth | Disabled | Sin transferencia directa | Función deshabilitada en S4: confirmar ausencia o deshabilitación de la función y sus bloques S5; no contar solo la falta de un nombre como prueba completa. |
| 0127 | DMT 1Phase | Enabled | Escrito mediante reglas | ^FNType_Gnd_overcurrent_Bas$ > Definite-T 1 > Mode / ^FNType_Gnd_overcurrent_Bas$ > Definite-T 2 > Mode |
| 0117 | Cold Load Pickup | Disabled | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Definite-T 1 > Effect. b. cold-load pickup / ^FNType_3ph_overcurrent_3pol$ > Inverse-T 1 > Effect. b. cold-load pickup |
| 0122 | 2nd Harmonic Inrush Restraint | Disabled | Escrito mediante reglas | FGType_Motor#grupo > Inrush detect. > Mode / FGType_Motor#grupo > Inrush detect. > Blocking with 2. harmonic |
| 0131 | (sensitive) Earth fault | Definite Time only | Escrito mediante reglas | dir_sens_GFP > V0> 1 > Mode / dir_sens_GFP > 3I0> cos/sinφ1 > Mode |
| 0130 | (sens.) Earth fault dir. characteristic | cos phi / sin phi measurement (standard) | Escrito mediante reglas | dir_sens_GFP > 3I0> cos/sinφ1 > Dir. measuring method |
| 0140 | Unbalance Load (Negative Sequence) | Disabled | Escrito mediante reglas | NSP_DefTime > Definite-T 1 > Mode / NSP_DefTime > Definite-T 2 > Mode |
| 0141 | Startup Time Supervision for Motors | Enabled | Escrito mediante reglas | StartTimeSV > Inverse-T 1 > Mode |
| 0142 | Thermal Overload Protection | Without ambient temperature measurement | Escrito mediante reglas | TOLP > 49 Th.overl. 1 > Mode |
| 0143 | Startup Counter for Motors | Enabled | Escrito mediante reglas | Motor_RestartInhibit > Thermal stage > Mode |
| 0144 | Load Jam Protection | Enabled | Escrito mediante reglas | FGType_Motor#grupo > Load-jam prot. > Mode |
| 0150 | Under / Overvoltage Protection | Enabled | Escrito mediante reglas | Overvoltage_3ph > Definite-T 1 > Mode / Overvoltage_3ph > Definite-T 2 > Mode / ^FNType_Undervoltage_3ph_3pol$ > Definite-T 1 > Mode / ^FNType_Undervoltage_3ph_3pol$ > Definite-T 2 > Mode |
| 0154 | Over / Underfrequency Protection | Enabled | Escrito mediante reglas | UFQP > Stage 1 > Mode / UFQP > Stage 2 > Mode / UFQP > Stage 3 > Mode / UFQP > Stage 4 > Mode / ^FNType_OFQP_A$ > Stage 1 > Mode |
| 0170 | Breaker Failure Protection | Disabled | Sin transferencia directa | Función deshabilitada en S4: confirmar ausencia o deshabilitación de la función y sus bloques S5; no contar solo la falta de un nombre como prueba completa. |
| 0172 | Circuit Breaker Wear Monitoring | Disabled | Sin transferencia directa | Función deshabilitada en S4: confirmar ausencia o deshabilitación de la función y sus bloques S5; no contar solo la falta de un nombre como prueba completa. |
| 0182 | Trip Circuit Supervision | Disabled | Sin transferencia directa | Función deshabilitada en S4: confirmar ausencia o deshabilitación de la función y sus bloques S5; no contar solo la falta de un nombre como prueba completa. |
| 0190 | External Temperature Input | Port C | Sin transferencia directa | RTD: S4 indica Port C y 12 sondas half duplex; S5 usa una unidad y puerto distintos. Verificar modelo de unidad, interfaz física, comunicación y asociación de los 12 sensores. |
| 0191 | Ext. Temperature Input Connection Type | 12 RTD half duplex operation | Sin transferencia directa | RTD: S4 indica Port C y 12 sondas half duplex; S5 usa una unidad y puerto distintos. Verificar modelo de unidad, interfaz física, comunicación y asociación de los 12 sensores. |
| 0214 | Rated Frequency | 50 Hz | Escrito mediante reglas | MUCurrent_3ph > CT 1 > Rated frequency / MUVoltage_3ph > VT 1 > Rated frequency / MUCurrent_3ph > CT 2 > Rated frequency / MUVoltage_3ph > VT 2 > Rated frequency / MUCurrent_3ph > CT 3 > Rated frequency / MUVoltage_3ph > VT 3 > Rated frequency / MUCurrent_3ph > CT 4 > Rated frequency / MUVoltage_3ph > VT 4 > Rated frequency / MUCurrent_1ph > CT 1 > Rated frequency |
| 0209 | Phase Sequence | L1 L2 L3 | Escrito mediante reglas | FGType_PowerSystem#grupo > General > Phase sequence |
| 0276 | Unit of temperature measurement | Degree Celsius | Escrito mediante reglas | AppType_SP11#aplicacion > Localization > Unit system |
| 0201 | CT Starpoint | towards Line | Escrito mediante reglas | MUCurrent_3ph > CT 3-phase > Neutr.point in dir.of ref.obj |
| 0280 | Holmgreen-conn. (for fast sum-i-monit.) | NO | Escrito mediante reglas | ^FNType_MUCurrent_3ph$ > Supv. sum I > Mode |
| 0251A | CT Connection | IL1, IL2, IL3, (IE) | Escrito mediante reglas | MUCurrent_3ph > CT 3-phase > CT connection / MUCurrent_3ph > CT 4 > Phase / ^FNType_Gnd_overcurrent$ > General > Measured value |
| 0213 | VT Connection, three-phase | U12, U23, UE | Aplicación parcial o fallida | TP: el origen indica U12/U23/UE; el ajuste S5 escrito indica 2 fases-fases + VN, pero el punto de medida declara 3 fases-tierra. El printout y TEA-X de referencia también difieren; verificar conexiones y versión en DIGSI 5. |
| 0240 | VT Connection, single-phase | NO | Sin transferencia directa | Entrada TP monofásica NO en S4: verificar la ausencia efectiva y la asignación del TP trifásico, incluidos canales y conexiones. |
| 0235A | Storage of th. Replicas w/o Power Supply | NO | Escrito mediante reglas | FN0_FGMotor > Th.repli.rotor > Storage of thermal replica / TOLP > 49 Th.overl. 1 > Storage of thermal replica |
| 0250A | Time Overcurrent with 2 phase prot. | OFF | Sin transferencia directa | Protección bifásica OFF: comprobar que estén configuradas y conectadas las tres fases en la función de sobrecorriente. |
| 0204 | CT Rated Primary Current | 600 A | Escrito mediante reglas | MUCurrent_3ph > CT 3-phase > Rated primary current / MUCurrent_3ph > CT 1 > Rated primary current / MUCurrent_3ph > CT 2 > Rated primary current / MUCurrent_3ph > CT 3 > Rated primary current / FN0_FGMotor > General > Motor rated current / FN0_FGMotor > General > Rated apparent power / MUCurrent_3ph > CT 1 > Rat / MUCurrent_3ph > CT 2 > Rat / MUCurrent_3ph > CT 3 > Rat |
| 0205 | CT Rated Secondary Current | 5A | Escrito mediante reglas | MUCurrent_3ph > CT 3-phase > Rated secondary current / FN0_FGMotor > General > Motor rated current / FN0_FGMotor > General > Rated apparent power / TOLP > 49 Th.overl. 1 > K-factor / MUCurrent_3ph > CT 1 > Rat / MUCurrent_3ph > CT 2 > Rat / MUCurrent_3ph > CT 3 > Rat |
| 0217 | IE-CT rated primary current | 10 A | Escrito mediante reglas | MUCurrent_3ph > CT 3-phase > Rated primary current [2] / MUCurrent_3ph > CT 4 > Rated primary current / MUCurrent_3ph > CT 4 > Rat / MUCurrent_1ph > General > Rated primary current / MUCurrent_1ph > CT 1 > Rated primary current / MUCurrent_1ph > CT 1 > Rat |
| 0218 | IE-CT rated secondary current | 1A | Escrito mediante reglas | MUCurrent_3ph > CT 3-phase > Rated secondary current [2] / MUCurrent_3ph > CT 4 > Rat / MUCurrent_1ph > General > Rated secondary current / MUCurrent_1ph > CT 1 > Rat |
| 0202 | Rated Primary Voltage | 3,30 kV | Escrito mediante reglas | MUVoltage_3ph > VT 3-phase > Rated primary voltage / FN0_FGMotor > General > Motor rated voltage / FN0_FGMotor > General > Rated apparent power / MUVoltage_3ph > VT 1 > Rat / MUVoltage_3ph > VT 2 > Rat / MUVoltage_3ph > VT 3 > Rat |
| 0203 | Rated Secondary Voltage (L-L) | 110 V | Escrito mediante reglas | MUVoltage_3ph > VT 3-phase > Rated secondary voltage / MUVoltage_3ph > VT 1 > Rat / MUVoltage_3ph > VT 2 > Rat / MUVoltage_3ph > VT 3 > Rat |
| 0206A | Matching ratio Phase-VT To Open-Delta-VT | 1,73 | Escrito mediante reglas | MUVoltage_3ph > VT 3-phase > Matching ratio Vph/VN / dir_sens_GFP > 3I0> cos/sinφ1 > V0> threshold value / dir_sens_GFP > V0> 1 > Threshold / MUVoltage_3ph > VT 3-phase > Matching ratio Vph/VN |
| 0210A | Minimum TRIP Command Duration | 0,15 sec | Escrito mediante reglas | FGType_Breaker_3pol#grupo > Circuit break. > Output time |
| 0211A | Maximum Close Command Duration | 1,00 sec | Sin transferencia directa | Duración máxima de cierre: localizar un ajuste S5 con la misma semántica; no confundirlo con tiempo de disparo o feedback. |
| 0212 | Closed Breaker Min. Current Threshold | 0,20 A | Escrito mediante reglas | FGType_Breaker_3pol#grupo > General > Current thresh. CB open / ^FNType_Undervoltage_3ph_3pol$ > General > Threshold I> |
| 0614A | Operating Quantity for Overvolt. Prot. | Uph-ph | Escrito mediante reglas | Overvoltage_3ph > Definite-T 1 > Measured value / Overvoltage_3ph > Definite-T 2 > Measured value |
| 0615A | Operating Quantity for Undervolt. Prot. | Uph-ph | Escrito mediante reglas | ^FNType_Undervoltage_3ph_3pol$ > Definite-T 1 > Measured value / ^FNType_Undervoltage_3ph_3pol$ > Definite-T 2 > Measured value |
| 1101 | Measurement: Full Scale Voltage (100%) | 3,30 kV | Escrito mediante reglas | FGType_Breaker_3pol#grupo > General > Rated voltage |
| 1102 | Measurement: Full Scale Current (100%) | 600 A | Escrito mediante reglas | FGType_Breaker_3pol#grupo > General > Rated normal current |
| 1107 | Motor Start Current (BLK OVL,Start Mon.) | 11,36 A | Escrito mediante reglas | Motor_Monitor > State detect. > Curr.thres.starting |
| 1108 | P,Q operational measured values sign | not reversed | Escrito mediante reglas | FN0_FGMotor > General > P, Q sign |
| 1201 | Phase Time Overcurrent | ON | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Definite-T 1 > Mode / ^FNType_3ph_overcurrent_3pol$ > Inverse-T 1 > Mode / ^FNType_3ph_overcurrent_3pol$ > Definite-T 2 > Mode / ^FNType_3ph_overcurrent_3pol$ > Definite-T 3 > Mode |
| 1213A | Manual Close Mode | I> instantaneously | Sin transferencia directa | Cierre manual instantáneo: verificar señal, ventana y lógica que acelera la etapa correspondiente; para tierra considerar además el estado global OFF. |
| 1215A | Dropout Time Delay DMT Phase | 0,00 sec | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Definite-T 1 > Dropout delay |
| 1301 | Earth Time Overcurrent | OFF | Escrito mediante reglas | ^FNType_Gnd_overcurrent$ > Definite-T 1 > Mode / ^FNType_Gnd_overcurrent$ > Definite-T 2 > Mode / ^FNType_Gnd_overcurrent$ > Definite-T 3 > Mode |
| 1313A | Manual Close Mode | IE> instantaneously | Sin transferencia directa | Cierre manual instantáneo: verificar señal, ventana y lógica que acelera la etapa correspondiente; para tierra considerar además el estado global OFF. |
| 1315A | Dropout Time Delay DMT Earth | 0,00 sec | Escrito mediante reglas | ^FNType_Gnd_overcurrent$ > Definite-T 1 > Dropout delay / ^FNType_Gnd_overcurrent$ > Definite-T 2 > Dropout delay / ^FNType_Gnd_overcurrent$ > Definite-T 3 > Dropout delay |
| 1219A | I>>> measurement of | Fundamental component | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Definite-T 3 > Method of measurement |
| 1216A | I>>> active | Always | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Definite-T 3 > Effect. by AR off/n.ready / ^FNType_3ph_overcurrent_3pol$ > Definite-T 3 > Effected by AR cycle 1 / ^FNType_3ph_overcurrent_3pol$ > Definite-T 3 > Effected by AR cycle 2 / ^FNType_3ph_overcurrent_3pol$ > Definite-T 3 > Effected by AR cycle 3 / ^FNType_3ph_overcurrent_3pol$ > Definite-T 3 > Effected by AR cycle gr. 3 |
| 1217 | I>>> Pickup | oo A | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Definite-T 3 > Mode |
| 1218 | T I>>> Time Delay | 0,00 sec | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Definite-T 3 > Operate delay |
| 1220A | I>> measurement of | Fundamental component | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Definite-T 2 > Method of measurement |
| 1214A | I>> active | Always | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Definite-T 2 > Effect. by AR off/n.ready / ^FNType_3ph_overcurrent_3pol$ > Definite-T 2 > Effected by AR cycle 1 / ^FNType_3ph_overcurrent_3pol$ > Definite-T 2 > Effected by AR cycle 2 / ^FNType_3ph_overcurrent_3pol$ > Definite-T 2 > Effected by AR cycle 3 / ^FNType_3ph_overcurrent_3pol$ > Definite-T 2 > Effected by AR cycle gr. 3 |
| 1202 | I>> Pickup | oo A | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Definite-T 2 > Mode |
| 1203 | T I>> Time Delay | 0,00 sec | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Definite-T 2 > Operate delay |
| 1221A | I> measurement of | Fundamental component | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Definite-T 1 > Method of measurement |
| 1204 | I> Pickup | 28,90 A | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Definite-T 1 > Mode / ^FNType_3ph_overcurrent_3pol$ > Definite-T 1 > Threshold |
| 1205 | T I> Time Delay | 0,10 sec | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Definite-T 1 > Operate delay |
| 1222A | Ip measurement of | Fundamental component | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Inverse-T 1 > Method of measurement |
| 1207 | Ip Pickup | 3,16 A | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Inverse-T 1 > Mode / ^FNType_3ph_overcurrent_3pol$ > Inverse-T 1 > Threshold |
| 1208 | T Ip Time Dial | 2,00 sec | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Inverse-T 1 > Time dial |
| 1210 | Drop-Out Characteristic | Instantaneous | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Inverse-T 1 > Reset |
| 1211 | IEC Curve | Extremely Inverse | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$ > Inverse-T 1 > Type of character. curve |
| 1223 | Voltage Influence | NO | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol_Vol_Dep$ > V-release 1 > Mode |
| 1224 | U< Threshold for Release Ip | 75,0 V | Sin transferencia directa | Umbral latente de liberación por tensión: ubicar función y dependencias. El origen desactiva la influencia por tensión; no activar una protección adicional. |
| 1319A | IE>>> measurement of | Fundamental component | Escrito mediante reglas | ^FNType_Gnd_overcurrent$ > Definite-T 3 > Method of measurement |
| 1316A | IE>>> active | Always | Escrito mediante reglas | ^FNType_Gnd_overcurrent$ > Definite-T 3 > Effect. by AR off/n.ready / ^FNType_Gnd_overcurrent$ > Definite-T 3 > Effected by AR cycle 1 / ^FNType_Gnd_overcurrent$ > Definite-T 3 > Effected by AR cycle 2 / ^FNType_Gnd_overcurrent$ > Definite-T 3 > Effected by AR cycle 3 / ^FNType_Gnd_overcurrent$ > Definite-T 3 > Effected by AR cycle gr. 3 |
| 1317 | IE>>> Pickup | oo A | Escrito mediante reglas | ^FNType_Gnd_overcurrent$ > Definite-T 3 > Mode |
| 1318 | T IE>>> Time Delay | 0,00 sec | Escrito mediante reglas | ^FNType_Gnd_overcurrent$ > Definite-T 3 > Operate delay |
| 1320A | IE>> measurement of | Fundamental component | Escrito mediante reglas | ^FNType_Gnd_overcurrent$ > Definite-T 2 > Method of measurement |
| 1314A | IE>> active | Always | Escrito mediante reglas | ^FNType_Gnd_overcurrent$ > Definite-T 2 > Effect. by AR off/n.ready / ^FNType_Gnd_overcurrent$ > Definite-T 2 > Effected by AR cycle 1 / ^FNType_Gnd_overcurrent$ > Definite-T 2 > Effected by AR cycle 2 / ^FNType_Gnd_overcurrent$ > Definite-T 2 > Effected by AR cycle 3 / ^FNType_Gnd_overcurrent$ > Definite-T 2 > Effected by AR cycle gr. 3 |
| 1302 | IE>> Pickup | oo A | Escrito mediante reglas | ^FNType_Gnd_overcurrent$ > Definite-T 2 > Mode |
| 1303 | T IE>> Time Delay | 0,00 sec | Escrito mediante reglas | ^FNType_Gnd_overcurrent$ > Definite-T 2 > Operate delay |
| 1321A | IE> measurement of | Fundamental component | Escrito mediante reglas | ^FNType_Gnd_overcurrent$ > Definite-T 1 > Method of measurement |
| 1304 | IE> Pickup | 0,25 A | Escrito mediante reglas | ^FNType_Gnd_overcurrent$ > Definite-T 1 > Mode / ^FNType_Gnd_overcurrent$ > Definite-T 1 > Threshold |
| 1305 | T IE> Time Delay | 0,00 sec | Escrito mediante reglas | ^FNType_Gnd_overcurrent$ > Definite-T 1 > Operate delay |
| 2701 | 1Phase Time Overcurrent | ON | Escrito mediante reglas | ^FNType_Gnd_overcurrent_Bas$ > Definite-T 1 > Mode / ^FNType_Gnd_overcurrent_Bas$ > Definite-T 2 > Mode |
| 2703 | 1Phase O/C I>> Pickup | oo A | Escrito mediante reglas | ^FNType_Gnd_overcurrent_Bas$ > Definite-T 2 > Mode |
| 2704 | T 1Phase O/C I>> Time Delay | 0,00 sec | Escrito mediante reglas | ^FNType_Gnd_overcurrent_Bas$ > Definite-T 2 > Operate delay |
| 2706 | 1Phase O/C I> Pickup | 0,100 A | Escrito mediante reglas | ^FNType_Gnd_overcurrent_Bas$ > Definite-T 1 > Threshold |
| 2707 | T 1Phase O/C I> Time Delay | 0,10 sec | Escrito mediante reglas | ^FNType_Gnd_overcurrent_Bas$ > Definite-T 1 > Operate delay |
| 5101 | Undervoltage Protection | OFF | Escrito mediante reglas | ^FNType_Undervoltage_3ph_3pol$ > Definite-T 1 > Mode / ^FNType_Undervoltage_3ph_3pol$ > Definite-T 2 > Mode |
| 5001 | Overvoltage Protection | ON | Escrito mediante reglas | Overvoltage_3ph > Definite-T 1 > Mode / Overvoltage_3ph > Definite-T 2 > Mode |
| 5103 | U< Pickup | 75 V | Escrito mediante reglas | ^FNType_Undervoltage_3ph_3pol$ > Definite-T 1 > Threshold |
| 5106 | T U< Time Delay | 1,50 sec | Escrito mediante reglas | ^FNType_Undervoltage_3ph_3pol$ > Definite-T 1 > Operate delay |
| 5111 | U<< Pickup | 70 V | Escrito mediante reglas | ^FNType_Undervoltage_3ph_3pol$ > Definite-T 2 > Threshold |
| 5112 | T U<< Time Delay | 0,50 sec | Escrito mediante reglas | ^FNType_Undervoltage_3ph_3pol$ > Definite-T 2 > Operate delay |
| 5113A | Dropout Ratio U< | 1,20 | Escrito mediante reglas | ^FNType_Undervoltage_3ph_3pol$ > Definite-T 1 > Dropout ratio |
| 5114A | Dropout Ratio U<< | 1,20 | Escrito mediante reglas | ^FNType_Undervoltage_3ph_3pol$ > Definite-T 2 > Dropout ratio |
| 5120A | Current Supervision | ON | Escrito mediante reglas | ^FNType_Undervoltage_3ph_3pol$ > General > Current-flow criterion |
| 5003 | U> Pickup | 127 V | Escrito mediante reglas | Overvoltage_3ph > Definite-T 1 > Threshold |
| 5004 | T U> Time Delay | 60,00 sec | Escrito mediante reglas | Overvoltage_3ph > Definite-T 1 > Operate delay |
| 5006 | U>> Pickup | 132 V | Escrito mediante reglas | Overvoltage_3ph > Definite-T 2 > Threshold |
| 5007 | T U>> Time Delay | 5,00 sec | Escrito mediante reglas | Overvoltage_3ph > Definite-T 2 > Operate delay |
| 5017A | Dropout Ratio U> | 0,95 | Escrito mediante reglas | Overvoltage_3ph > Definite-T 1 > Dropout ratio |
| 5018A | Dropout Ratio U>> | 0,95 | Escrito mediante reglas | Overvoltage_3ph > Definite-T 2 > Dropout ratio |
| 4101 | Startup Time Supervision for Motors | ON | Escrito mediante reglas | StartTimeSV > Inverse-T 1 > Mode |
| 4301 | Startup Counter for Motors | ON | Escrito mediante reglas | Motor_RestartInhibit > Thermal stage > Mode |
| 4401 | Load Jam Protection | ON | Escrito mediante reglas | FGType_Motor#grupo > Load-jam prot. > Mode |
| 4102 | Startup Current | 19,56 A | Escrito mediante reglas | StartTimeSV > Inverse-T 1 > Start.cur./mot.rated cur. |
| 4103 | Startup Time | 3,0 sec | Escrito mediante reglas | StartTimeSV > Inverse-T 1 > Max.start.time,cold motor |
| 4104 | Permissible Locked Rotor Time | 20,0 sec | Escrito mediante reglas | StartTimeSV > Inverse-T 1 > Locked rotor oper. delay |
| 4105 | Startup Time for warm motor | 2,5 sec | Escrito mediante reglas | StartTimeSV > Inverse-T 1 > Max.str.time, warm motor |
| 4106 | Temperature limit for cold motor | 50 % | Escrito mediante reglas | FN0_FGMotor > Th.repli.rotor > Tempr.thres. cold motor |
| 4302 | I Start /  I Motor nominal | 6,50 | Escrito mediante reglas | FN0_FGMotor > Th.repli.rotor > Start.cur./mot.rated cur. |
| 4303 | Maximum Permissible Starting Time | 2 sec | Escrito mediante reglas | FN0_FGMotor > Th.repli.rotor > Starting time |
| 4304 | Temperature Equalizaton Time | 1,0 min | Escrito mediante reglas | FN0_FGMotor > Th.repli.rotor > Equilibrium time |
| 4305 | Rated Motor Current | 3,01 A | Escrito mediante reglas | FN0_FGMotor > General > Motor rated current / FN0_FGMotor > General > Rated apparent power / StartTimeSV > Inverse-T 1 > Start.cur./mot.rated cur. / TOLP > 49 Th.overl. 1 > K-factor / TOLP > 49 Th.overl. 1 > Imax thermal |
| 4306 | Maximum Number of Warm Starts | 1 | Escrito mediante reglas | FN0_FGMotor > Th.repli.rotor > Perm.no. of warm starts / FN0_FGMotor > Th.repli.rotor > Perm.no. of cold starts |
| 4307 | Number of Cold Starts - Warm Starts | 1 | Escrito mediante reglas | FN0_FGMotor > Th.repli.rotor > Perm.no. of cold starts |
| 4308 | Extension of Time Constant at Stop | 5,0 | Escrito mediante reglas | FN0_FGMotor > Th.repli.rotor > Factor T-const. standstill |
| 4309 | Extension of Time Constant at Running | 2,0 | Escrito mediante reglas | FN0_FGMotor > Th.repli.rotor > Factor T-const. at oper. |
| 4310 | Minimum Restart Inhibit Time | 6,0 min | Escrito mediante reglas | Motor_RestartInhibit > Thermal stage > Min. restart inhibit time |
| 4311 | Rotor Overload Protection | ON | Escrito mediante reglas | FGType_Motor#grupo > 49R Overl.rot. > Mode |
| 4406 | Load Jam Blocking after motor start | 2,00 sec | Escrito mediante reglas | FGType_Motor#grupo > Load-jam prot. > Release delay |
| 4402 | Load Jam Tripping Threshold | 4,51 A | Escrito mediante reglas | FGType_Motor#grupo > Load-jam prot. > Threshold for operate |
| 4403 | Load Jam Trip Delay | 3,00 sec | Escrito mediante reglas | FGType_Motor#grupo > Load-jam prot. > Operate delay |
| 4404 | Load Jam Alarm Threshold | 4,51 A | Escrito mediante reglas | FGType_Motor#grupo > Load-jam prot. > Threshold for warning |
| 4405 | Load Jam Alarm Delay | 3,00 sec | Escrito mediante reglas | FGType_Motor#grupo > Load-jam prot. > Warning delay |
| 5401 | Over / Under Frequency Protection | ON | Escrito mediante reglas | UFQP > Stage 1 > Mode / UFQP > Stage 2 > Mode / UFQP > Stage 3 > Mode / UFQP > Stage 4 > Mode / ^FNType_OFQP_A$ > Stage 1 > Mode |
| 5421 | Over / Under Frequency Protection F1 | ON - underfrequency stage | Escrito mediante reglas | UFQP > Stage 1 > Mode |
| 5422 | Over / Under Frequency Protection F2 | OFF | Escrito mediante reglas | UFQP > Stage 2 > Mode |
| 5423 | Over / Under Frequency Protection F3 | OFF | Escrito mediante reglas | UFQP > Stage 3 > Mode |
| 5424 | Over / Under Frequency Protection F4 | OFF | Escrito mediante reglas | UFQP > Stage 4 > Mode / ^FNType_OFQP_A$ > Stage 1 > Mode |
| 5402 | Minimum required voltage for operation | 65 V | Escrito mediante reglas | UFQP > General > Minimum voltage / ^FNType_OFQP_A$ > General > Minimum voltage |
| 5415A | Dropout differential | 0,02 Hz | Escrito mediante reglas | UFQP > General > Dropout differential / ^FNType_OFQP_A$ > General > Dropout differential |
| 5403 | F1 Pickup | 49,00 Hz | Escrito mediante reglas | UFQP > Stage 1 > Threshold |
| 5405 | T F1 Time Delay | oo sec | Escrito mediante reglas | UFQP > Stage 1 > Operate delay / UFQP > Stage 1 > Operate & flt.rec. blocked |
| 5406 | F2 Pickup | 48,90 Hz | Escrito mediante reglas | UFQP > Stage 2 > Threshold |
| 5408 | T F2 Time Delay | 0,00 sec | Escrito mediante reglas | UFQP > Stage 2 > Operate delay |
| 5409 | F3 Pickup | 48,80 Hz | Escrito mediante reglas | UFQP > Stage 3 > Threshold |
| 5411 | T F3 Time delay | 0,00 sec | Escrito mediante reglas | UFQP > Stage 3 > Operate delay |
| 5412 | F4 Pickup | 51,00 Hz | Escrito mediante reglas | ^FNType_OFQP_A$ > Stage 1 > Threshold |
| 5414 | T F4 Time delay | 30,00 sec | Escrito mediante reglas | ^FNType_OFQP_A$ > Stage 1 > Operate delay |
| 4201 | Thermal overload protection | ON | Escrito mediante reglas | TOLP > 49 Th.overl. 1 > Mode |
| 4202 | K-Factor | 0,63 | Escrito mediante reglas | TOLP > 49 Th.overl. 1 > K-factor |
| 4203 | Time Constant | 5,0 min | Escrito mediante reglas | TOLP > 49 Th.overl. 1 > Thermal time constant / TOLP > 49 Th.overl. 1 > Cooling time constant |
| 4204 | Thermal Alarm Stage | 90 % | Escrito mediante reglas | TOLP > 49 Th.overl. 1 > Threshold thermal warn. |
| 4205 | Current Overload Alarm Setpoint | 2,84 A | Escrito mediante reglas | TOLP > 49 Th.overl. 1 > Threshold current warning |
| 4207A | Kt-FACTOR when motor stops | 1,0 | Escrito mediante reglas | TOLP > 49 Th.overl. 1 > Cooling time constant |
| 4208A | Emergency time | 100 sec | Escrito mediante reglas | TOLP > 49 Th.overl. 1 > Emerg. start T overtravel |
| 8101 | Measurement Supervision | ON | Escrito mediante reglas | MUCurrent_3ph > Supv. balan. I > Mode / MUVoltage_3ph > Supv. balan. V > Mode |
| 8102 | Voltage Threshold for Balance Monitoring | 50 V | Escrito mediante reglas | MUVoltage_3ph > Supv. balan. V > Release threshold |
| 8103 | Balance Factor for Voltage Monitor | 0,75 | Escrito mediante reglas | MUVoltage_3ph > Supv. balan. V > Threshold min/max |
| 8104 | Current Balance Monitor | 2,50 A | Escrito mediante reglas | MUCurrent_3ph > Supv. balan. I > Release threshold |
| 8105 | Balance Factor for Current Monitor | 0,50 | Escrito mediante reglas | MUCurrent_3ph > Supv. balan. I > Threshold min/max |
| 3101 | (Sensitive) Earth Fault | ON | Escrito mediante reglas | dir_sens_GFP > V0> 1 > Mode / dir_sens_GFP > 3I0> cos/sinφ1 > Mode |
| 3111 | Time Delay Pickup | 0,50 sec | Escrito mediante reglas | dir_sens_GFP > V0> 1 > Pickup delay / dir_sens_GFP > 3I0> 1 > Pickup delay |
| 3130 | Sensitive Earth Fault PICKUP criteria | Uen/3U0 OR  IEE | Sin transferencia directa | Criterio OR Uen/3U0 o IEE: demostrar el circuito lógico completo entre las etapas y arranque/disparo; no asumir que dos etapas independientes reproduzcan la combinación. |
| 3121A | Dropout Time Delay DMT | 0,00 sec | Escrito mediante reglas | dir_sens_GFP > General > Dropout delay |
| 3113 | IEE>> Pickup | 0,300 A | Escrito mediante reglas | dir_sens_GFP > 3I0> cos/sinφ1 > 3I0> threshold value / dir_sens_GFP > 3I0> cos/sinφ1 > Mode |
| 3114 | T IEE>> Time Delay | 0,05 sec | Escrito mediante reglas | dir_sens_GFP > 3I0> cos/sinφ1 > Operate delay |
| 3117 | IEE> Pickup | 0,100 A | Escrito mediante reglas | dir_sens_GFP > 3I0> 1 > Threshold |
| 3118 | T IEE> Time delay | oo sec | Escrito mediante reglas | dir_sens_GFP > 3I0> 1 > Mode / dir_sens_GFP > 3I0> 1 > Operate delay / dir_sens_GFP > 3I0> 1 > Operate & flt.rec. blocked |
| 3106 | L-E Voltage of Faulted Phase  Uph Min | 40 V | Escrito mediante reglas | dir_sens_GFP > V0> 1 > V< faulty ph-to-gnd volt. |
| 3107 | L-E Voltage of Unfaulted Phase Uph Max | 75 V | Escrito mediante reglas | dir_sens_GFP > V0> 1 > V> healthy ph-to-gnd volt. |
| 3109 | Uen> Earth Displacement Voltage | 40,0 V | Escrito mediante reglas | dir_sens_GFP > 3I0> cos/sinφ1 > V0> threshold value / dir_sens_GFP > V0> 1 > Threshold / dir_sens_GFP > V0> 1 > Mode |
| 3112 | T-DELAY TRIP Uen/3U0 | 10,00 sec | Escrito mediante reglas | dir_sens_GFP > V0> 1 > Operate delay |
| 3115 | Direction IEE>> | Forward | Escrito mediante reglas | dir_sens_GFP > 3I0> cos/sinφ1 > Directional mode |
| 3122 | Direction IEE> / IEEp | Forward | Sin transferencia directa | Dirección IEE>: localizar etapa direccional individual y verificar Forward y su habilitación; no confundir con otra etapa existente. |
| 3123 | Release directional element | 0,010 A | Escrito mediante reglas | dir_sens_GFP > 3I0> cos/sinφ1 > Min.polar.3I0> for dir.det. |
| 3124 | Correction Angle for Dir. Determination | 0,0 ° | Escrito mediante reglas | dir_sens_GFP > 3I0> cos/sinφ1 > φ correction |
| 3125 | Measurement method for Direction | COS phi | Escrito mediante reglas | dir_sens_GFP > 3I0> cos/sinφ1 > Dir. measuring method |
| 3126 | Reset Delay | 1 sec | Sin transferencia directa | Retardo de reset direccional: identificar parámetro con semántica temporal equivalente y ensayar la reposición. |
| 3102 | Current I1 for CT Angle Error | 0,050 A | Escrito mediante reglas | dir_sens_GFP > General > Core balance CT- current 1 |
| 3103 | CT Angle Error at I1 | 0,0 ° | Escrito mediante reglas | dir_sens_GFP > General > CT angle error at I1 |
| 3104 | Current I2 for CT Angle Error | 1,000 A | Escrito mediante reglas | dir_sens_GFP > General > Core balance CT- current 2 |
| 3105 | CT Angle Error at I2 | 0,0 ° | Escrito mediante reglas | dir_sens_GFP > General > CT angle error at I2 |
| 9011A | RTD 1: Type | Pt 100 Ohm | Escrito mediante reglas | TemperatureSup > Point 1 > Mode |
| 9012A | RTD 1: Location | Winding | Escrito mediante reglas | TemperatureSup > Point 1 > Sensor location |
| 9013 | RTD 1: Temperature Stage 1 Pickup | 95 °C | Escrito mediante reglas | TemperatureSup > Point 1 > Threshold stage 1 |
| 9015 | RTD 1: Temperature Stage 2 Pickup | 115 °C | Escrito mediante reglas | TemperatureSup > Point 1 > Threshold stage 2 |
| 9021A | RTD 2: Type | Pt 100 Ohm | Escrito mediante reglas | TemperatureSup > Point 2 > Mode |
| 9022A | RTD 2: Location | Winding | Escrito mediante reglas | TemperatureSup > Point 2 > Sensor location |
| 9023 | RTD 2: Temperature Stage 1 Pickup | 95 °C | Escrito mediante reglas | TemperatureSup > Point 2 > Threshold stage 1 |
| 9025 | RTD 2: Temperature Stage 2 Pickup | 115 °C | Escrito mediante reglas | TemperatureSup > Point 2 > Threshold stage 2 |
| 9031A | RTD 3: Type | Pt 100 Ohm | Escrito mediante reglas | TemperatureSup > Point 3 > Mode |
| 9032A | RTD 3: Location | Winding | Escrito mediante reglas | TemperatureSup > Point 3 > Sensor location |
| 9033 | RTD 3: Temperature Stage 1 Pickup | 95 °C | Escrito mediante reglas | TemperatureSup > Point 3 > Threshold stage 1 |
| 9035 | RTD 3: Temperature Stage 2 Pickup | 115 °C | Escrito mediante reglas | TemperatureSup > Point 3 > Threshold stage 2 |
| 9041A | RTD 4: Type | Pt 100 Ohm | Escrito mediante reglas | TemperatureSup > Point 4 > Mode |
| 9042A | RTD 4: Location | Winding | Escrito mediante reglas | TemperatureSup > Point 4 > Sensor location |
| 9043 | RTD 4: Temperature Stage 1 Pickup | 95 °C | Escrito mediante reglas | TemperatureSup > Point 4 > Threshold stage 1 |
| 9045 | RTD 4: Temperature Stage 2 Pickup | 115 °C | Escrito mediante reglas | TemperatureSup > Point 4 > Threshold stage 2 |
| 9051A | RTD 5: Type | Pt 100 Ohm | Escrito mediante reglas | TemperatureSup > Point 5 > Mode |
| 9052A | RTD 5: Location | Winding | Escrito mediante reglas | TemperatureSup > Point 5 > Sensor location |
| 9053 | RTD 5: Temperature Stage 1 Pickup | 95 °C | Escrito mediante reglas | TemperatureSup > Point 5 > Threshold stage 1 |
| 9055 | RTD 5: Temperature Stage 2 Pickup | 115 °C | Escrito mediante reglas | TemperatureSup > Point 5 > Threshold stage 2 |
| 9061A | RTD 6: Type | Pt 100 Ohm | Escrito mediante reglas | TemperatureSup > Point 6 > Mode |
| 9062A | RTD 6: Location | Winding | Escrito mediante reglas | TemperatureSup > Point 6 > Sensor location |
| 9063 | RTD 6: Temperature Stage 1 Pickup | 95 °C | Escrito mediante reglas | TemperatureSup > Point 6 > Threshold stage 1 |
| 9065 | RTD 6: Temperature Stage 2 Pickup | 115 °C | Escrito mediante reglas | TemperatureSup > Point 6 > Threshold stage 2 |
| 9071A | RTD 7: Type | Pt 100 Ohm | Escrito mediante reglas | TemperatureSup > Point 7 > Mode |
| 9072A | RTD 7: Location | Bearing | Escrito mediante reglas | TemperatureSup > Point 7 > Sensor location |
| 9073 | RTD 7: Temperature Stage 1 Pickup | 80 °C | Escrito mediante reglas | TemperatureSup > Point 7 > Threshold stage 1 |
| 9075 | RTD 7: Temperature Stage 2 Pickup | 100 °C | Escrito mediante reglas | TemperatureSup > Point 7 > Threshold stage 2 |
| 9081A | RTD 8: Type | Pt 100 Ohm | Escrito mediante reglas | TemperatureSup > Point 8 > Mode |
| 9082A | RTD 8: Location | Bearing | Escrito mediante reglas | TemperatureSup > Point 8 > Sensor location |
| 9083 | RTD 8: Temperature Stage 1 Pickup | 80 °C | Escrito mediante reglas | TemperatureSup > Point 8 > Threshold stage 1 |
| 9085 | RTD 8: Temperature Stage 2 Pickup | 100 °C | Escrito mediante reglas | TemperatureSup > Point 8 > Threshold stage 2 |
| 9091A | RTD 9: Type | not connected | Escrito mediante reglas | TemperatureSup > Point 9 > Mode |
| 9092A | RTD 9: Location | Other | Escrito mediante reglas | TemperatureSup > Point 9 > Sensor location |
| 9093 | RTD 9: Temperature Stage 1 Pickup | 100 °C | Escrito mediante reglas | TemperatureSup > Point 9 > Threshold stage 1 |
| 9095 | RTD 9: Temperature Stage 2 Pickup | 120 °C | Escrito mediante reglas | TemperatureSup > Point 9 > Threshold stage 2 |
| 9101A | RTD10: Type | not connected | Escrito mediante reglas | TemperatureSup > Point 10 > Mode |
| 9102A | RTD10: Location | Other | Escrito mediante reglas | TemperatureSup > Point 10 > Sensor location |
| 9103 | RTD10: Temperature Stage 1 Pickup | 100 °C | Escrito mediante reglas | TemperatureSup > Point 10 > Threshold stage 1 |
| 9105 | RTD10: Temperature Stage 2 Pickup | 120 °C | Escrito mediante reglas | TemperatureSup > Point 10 > Threshold stage 2 |
| 9111A | RTD11: Type | not connected | Escrito mediante reglas | TemperatureSup > Point 11 > Mode |
| 9112A | RTD11: Location | Other | Escrito mediante reglas | TemperatureSup > Point 11 > Sensor location |
| 9113 | RTD11: Temperature Stage 1 Pickup | 100 °C | Escrito mediante reglas | TemperatureSup > Point 11 > Threshold stage 1 |
| 9115 | RTD11: Temperature Stage 2 Pickup | 120 °C | Escrito mediante reglas | TemperatureSup > Point 11 > Threshold stage 2 |
| 9121A | RTD12: Type | not connected | Escrito mediante reglas | TemperatureSup > Point 12 > Mode |
| 9122A | RTD12: Location | Other | Escrito mediante reglas | TemperatureSup > Point 12 > Sensor location |
| 9123 | RTD12: Temperature Stage 1 Pickup | 100 °C | Escrito mediante reglas | TemperatureSup > Point 12 > Threshold stage 1 |
| 9125 | RTD12: Temperature Stage 2 Pickup | 120 °C | Escrito mediante reglas | TemperatureSup > Point 12 > Threshold stage 2 |
| 8301 | Demand Calculation Intervals | 60 Min per., 1 Sub. | Escrito mediante reglas | AppType_SP11#aplicacion > General > Average calc. interval / AppType_SP11#aplicacion > General > Average update interval |
| 8302 | Demand Synchronization Time | On the Hour | Escrito mediante reglas | AppType_SP11#aplicacion > General > Average synchroniz. time |
| 8311 | Automatic Cyclic Reset Function | YES | Escrito mediante reglas | AppType_SP11#aplicacion > General > Min/Max cyclic reset |
| 8312 | MinMax Reset Timer | 0 min | Escrito mediante reglas | AppType_SP11#aplicacion > General > Min/Max reset minute |
| 8313 | MinMax Reset Cycle Period | 7 day(s) | Escrito mediante reglas | AppType_SP11#aplicacion > General > Min/Max reset each |
| 8314 | MinMax Start Reset Cycle in | 1 Days | Escrito mediante reglas | AppType_SP11#aplicacion > General > Min/Max days until start |
| 8315 | Meter resolution | Standard | Sin transferencia directa | Resolución Standard del contador: identificar escala y granularidad reales S5; no confundir con restauración de energía. |
| 0401 | Waveform Capture | Save with TRIP | Escrito mediante reglas | RECORDER_DEF > Control > Storage |
| 0402 | Scope of Waveform Data | Power System fault | Sin transferencia directa | Power System fault: comprobar agrupación de faltas y señales incluidas en el registro; no equivale solo a condición de inicio o almacenamiento. |
| 0403 | Max. length of a Waveform Capture Record | 5,00 sec | Escrito mediante reglas | RECORDER_DEF > Control > Maximum record time |
| 0404 | Captured Waveform Prior to Trigger | 0,25 sec | Escrito mediante reglas | RECORDER_DEF > Control > Pre-trigger time |
| 0405 | Captured Waveform after Event | 0,10 sec | Escrito mediante reglas | RECORDER_DEF > Control > Post-trigger time |
| 0406 | Capture Time via Binary Input | 0,50 sec | Escrito mediante reglas | RECORDER_DEF > Control > Manual record time |
| 0610 | Fault Display on LED / LCD | Display Targets on every Pickup | Escrito mediante reglas | AppType_SP11#aplicacion > General > Fault-display |
| 0640 | Start image Default Display | image 1 | Sin transferencia directa | Pantalla inicial: identificar contenido de image 1 y reconstruir o asignar página equivalente en el HMI. |
| Flx 01:Flexible Function | Flexible Function | ON | Escrito mediante reglas | FreqChgRte > df/dt falling1 > Mode |
| Flx 01:Mode of Operation | Mode of Operation | Without Phase Reference | Sin transferencia directa | Revisar semántica y configuración del destino. |
| Flx 01:Selection of Measured Quantity | Selection of Measured Quantity | Rate of Frequency Change (df/dt) falling | Escrito mediante reglas | FreqChgRte > df/dt falling1 > Mode |
| Flx 01:Pickup Threshold | Pickup Threshold | 0,60 Hz/s | Escrito mediante reglas | FreqChgRte > df/dt falling1 > Threshold |
| Flx 01:Trip Time Delay | Trip Time Delay | 3600,00 sec | Escrito mediante reglas | FreqChgRte > df/dt falling1 > Operate delay |
| Flx 01A:Pickup Time Delay | Pickup Time Delay | 0,00 sec | Sin transferencia directa | Revisar semántica y configuración del destino. |
| Flx 01A:Dropout Time Delay | Dropout Time Delay | 0,00 sec | Sin transferencia directa | Revisar semántica y configuración del destino. |

## Hallazgos específicos

- El CSV identifica 7SJ62155EE923HH0----0S---------- y el DEX 7SJ62155EE923HH0----0B----------. Es imprescindible verificar su procedencia y revisión.
- El CSV pide TP `U12, U23, UE`; el ajuste escrito en el TEA-X generado es `2 ph-to-ph volt. + VN`, pero su punto de medida conserva `3 ph-to-gnd voltages`. No se modificaron automáticamente los canales físicos.
- El printout, página PDF 7, declara TC `trifásico + IN separada` y TP `3 tens. fase-tierra`. El TEA-X de referencia declara TC `3-phase` y TP `2 ph-to-ph voltages`. Debe identificarse qué revisión y cableado corresponden al equipo.
- La condición 0280 NO se traduce en desactivar la supervisión S5 de suma de corrientes. Una condición YES exige comprobar conexión y parámetros; no se habilita por inferencia.
- La traducción incluye estructuras copiadas de la biblioteca y del archivo de referencia. Deben verificarse compatibilidad, interacciones y señales en DIGSI 5; las coincidencias heredadas no son prueba independiente.
