# Revisión detallada: 7UT633 → 7UT86, Incoming 52-1

El CSV de DIGSI 4 es la fuente de ajustes. El TEA-X de referencia también es la plantilla; los valores heredados no son validación independiente. La importación y el comportamiento en DIGSI 5 siguen pendientes.

[Abrir informe de la ejecución](../trabajos/migraciones/INCOMING_3000A_52-1_20261028-003435/informe_migracion.html).

Las reglas combinadas pueden usar varios parámetros. Una escritura parcial o latente no demuestra migración funcional completa. Se conserva el texto original del CSV.

| Dirección S4 | Parámetro | Valor original | Estado | Destino o comprobación pendiente |
|---|---|---|---|---|
| 0103 | Setting Group Change Option | Disabled | Escrito mediante reglas | AppType_SP11#aplicacion > General > Activat. of settings group |
| 0105 | Protection Object | 3 phase Transformer | Sin transferencia directa | El origen selecciona transformador trifásico; comprobar objeto y tipo funcional S5. No se demuestra por una escritura numérica de este campo. |
| 0112 | Differential Protection | Enabled | Escrito mediante reglas | ^FNType_TransformerDiff$ > I-DIFF > Mode / ^FNType_TransformerDiff$ > I-DIFF fast > Mode |
| 0117 | Cold Load Pickup | Disabled | Sin transferencia directa | Función deshabilitada en S4: identificar su estructura o función S5, comprobar inactividad y dependencias; una coincidencia de nombres no basta. |
| 0120 | DMT / IDMT Phase | Time Overcurrent Curve  IEC | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$@@^Transformer side 2$ > Definite-T 1 > Mode / ^FNType_3ph_overcurrent_3pol$@@^Transformer side 2$ > Definite-T 2 > Mode / ^FNType_3ph_overcurrent_3pol$@@^Transformer side 2$ > Inverse-T 1 > Mode / ^FNType_3ph_overcurrent_3pol$@@^Transformer side 2$ > Inverse-T 1 > Type of character. curve |
| 0130 | DMT / IDMT Phase 2 | Disabled | Sin transferencia directa | Función deshabilitada en S4: identificar su estructura o función S5, comprobar inactividad y dependencias; una coincidencia de nombres no basta. |
| 0132 | DMT / IDMT Phase 3 | Disabled | Sin transferencia directa | Función deshabilitada en S4: identificar su estructura o función S5, comprobar inactividad y dependencias; una coincidencia de nombres no basta. |
| 0122 | DMT / IDMT 3I0 | Disabled | Sin transferencia directa | Función deshabilitada en S4: identificar su estructura o función S5, comprobar inactividad y dependencias; una coincidencia de nombres no basta. |
| 0134 | DMT / IDMT 3I0 2 | Disabled | Sin transferencia directa | Función deshabilitada en S4: identificar su estructura o función S5, comprobar inactividad y dependencias; una coincidencia de nombres no basta. |
| 0136 | DMT / IDMT 3I0 3 | Disabled | Sin transferencia directa | Función deshabilitada en S4: identificar su estructura o función S5, comprobar inactividad y dependencias; una coincidencia de nombres no basta. |
| 0124 | DMT / IDMT Earth | Definite Time only | Escrito mediante reglas | ^FNType_1ph_overcurrent$@@^Transform\. neut\.p 1$ > Inverse-T 1 > Mode |
| 0138 | DMT / IDMT Earth 2 | Disabled | Sin transferencia directa | Función deshabilitada en S4: identificar su estructura o función S5, comprobar inactividad y dependencias; una coincidencia de nombres no basta. |
| 0142 | Thermal Overload Protection | Disabled | Escrito mediante reglas | ^FNType_TOLP_3ph_Adv$@@^Transformer side 1$ > 49 Th.overl. 1 > Mode |
| 0144 | Thermal Overload Protection 2 | Disabled | Escrito mediante reglas | ^FNType_TOLP_3ph_Adv$@@^Transformer side 1$ > 49 Th.overl. 1 > Mode |
| 0143 | Overexcitation Protection (U/f) | Disabled | Sin transferencia directa | Función deshabilitada en S4: identificar su estructura o función S5, comprobar inactividad y dependencias; una coincidencia de nombres no basta. |
| 0150 | Reverse Power Protection | Disabled | Sin transferencia directa | Función deshabilitada en S4: identificar su estructura o función S5, comprobar inactividad y dependencias; una coincidencia de nombres no basta. |
| 0151 | Forward Power Supervision | Disabled | Sin transferencia directa | Función deshabilitada en S4: identificar su estructura o función S5, comprobar inactividad y dependencias; una coincidencia de nombres no basta. |
| 0152 | Undervoltage Protection | Disabled | Sin transferencia directa | Función deshabilitada en S4: identificar su estructura o función S5, comprobar inactividad y dependencias; una coincidencia de nombres no basta. |
| 0153 | Overvoltage Protection | Enabled | Sin transferencia directa | Sobretensión disponible en S4, pero 5301 OFF. Las etapas se dejan OFF; validar configuración y entrada de tensión antes de habilitar. |
| 0156 | Over / Underfrequency Protection | Disabled | Sin transferencia directa | Función deshabilitada en S4: identificar su estructura o función S5, comprobar inactividad y dependencias; una coincidencia de nombres no basta. |
| 0180 | Disconnect measurment location | Disabled | Sin transferencia directa | Función deshabilitada en S4: identificar su estructura o función S5, comprobar inactividad y dependencias; una coincidencia de nombres no basta. |
| 0181 | Measured Values Supervision | Enabled | Sin transferencia directa | Supervisión disponible: revisar cada supervisión habilitada o deshabilitada y el conjunto de puntos de medida y bloqueos S5. |
| 0186 | External Trip Function 1 | Disabled | Sin transferencia directa | Función deshabilitada en S4: identificar su estructura o función S5, comprobar inactividad y dependencias; una coincidencia de nombres no basta. |
| 0187 | External Trip Function 2 | Disabled | Sin transferencia directa | Función deshabilitada en S4: identificar su estructura o función S5, comprobar inactividad y dependencias; una coincidencia de nombres no basta. |
| 0211 | Number of connected Measuring Locations | 2 | Sin transferencia directa | Topología S1:M1/S2:M2: contrastar cantidad, asociación de lados, IDs de punto de medida y entradas. Se usa como condición de reglas; no se reconfigura por completo la topología. |
| 0212 | Number of assigned Measuring Locations | 2 | Sin transferencia directa | Topología S1:M1/S2:M2: contrastar cantidad, asociación de lados, IDs de punto de medida y entradas. Se usa como condición de reglas; no se reconfigura por completo la topología. |
| 0213 | Number of Sides | 2 | Sin transferencia directa | Topología S1:M1/S2:M2: contrastar cantidad, asociación de lados, IDs de punto de medida y entradas. Se usa como condición de reglas; no se reconfigura por completo la topología. |
| 0220 | Assignment at 2 assig.Meas.Loc./ 2 Sides | S1:M1,  S2:M2 | Sin transferencia directa | Topología S1:M1/S2:M2: contrastar cantidad, asociación de lados, IDs de punto de medida y entradas. Se usa como condición de reglas; no se reconfigura por completo la topología. |
| 0251 | Auxiliary CT IX1 is used as | Side 2 earth | Sin transferencia directa | TC auxiliar: verificar ubicación de IX1, asignación a tierra lado 2 y terminal Q7 frente al canal físico, ID de medida y neutral S5. |
| 0252 | Auxiliary CT IX2 is used as | not connected | Sin transferencia directa | TC auxiliar: verificar ubicación de IX1, asignación a tierra lado 2 y terminal Q7 frente al canal físico, ID de medida y neutral S5. |
| 0253 | Auxiliary CT IX3 is used as | not connected | Sin transferencia directa | TC auxiliar: verificar ubicación de IX1, asignación a tierra lado 2 y terminal Q7 frente al canal físico, ID de medida y neutral S5. |
| 0255 | Type of auxiliary CT IX3 | 1A/5A current input | Sin transferencia directa | TC auxiliar: verificar ubicación de IX1, asignación a tierra lado 2 y terminal Q7 frente al canal físico, ID de medida y neutral S5. |
| 0261 | VT set UL1, UL2, UL3 is assigned | Measuring location 1 | Sin transferencia directa | TP: verificar asignación a M1, U4, conexión, ángulo y selección S5; no inferir hardware ni terminales por nombre. |
| 0262 | VT U4 is assigned | not connected | Sin transferencia directa | TP: verificar asignación a M1, U4, conexión, ángulo y selección S5; no inferir hardware ni terminales por nombre. |
| 0263 | VT U4 is used as | Udelta transformer | Sin transferencia directa | TP: verificar asignación a M1, U4, conexión, ángulo y selección S5; no inferir hardware ni terminales por nombre. |
| 0270 | Rated Frequency | 50 Hz | Sin transferencia directa | Frecuencia 50 Hz es dependencia para convertir ciclos; no se contabiliza como escritura del parámetro. Comprobar configuración S5. |
| 0271 | Phase Sequence | L1 L3 L2 | Escrito mediante reglas | FGType_PowerSystem#grupo > General > Phase sequence |
| 0276 | Unit of temperature measurement | Degree Celsius | Escrito mediante reglas | AppType_SP11#aplicacion > Localization > Unit system |
| 0311 | Rated Primary Voltage Side 1 | 110,0 kV | Escrito mediante reglas | ^FGType_PowerTransformerSide#grupo$@@^Transformer side 1$ > General > Rated voltage |
| 0312 | Rated Apparent Power of Transf. Side 1 | 15,00 MVA | Escrito mediante reglas | ^FGType_PowerTransformerSide#grupo$@@^Transformer side 1$ > General > Rated apparent power |
| 0313 | Starpoint of Side 1 is | Isolated | Escrito mediante reglas | ^FGType_PowerTransformerSide#grupo$@@^Transformer side 1$ > General > Neutral point |
| 0314 | Transf. Winding Connection Side 1 | D (Delta) | Escrito mediante reglas | ^FGType_PowerTransformerSide#grupo$@@^Transformer side 1$ > General > Winding configuration |
| 0321 | Rated Primary Voltage Side 2 | 3,4 kV | Escrito mediante reglas | ^FGType_PowerTransformerSide#grupo$@@^Transformer side 2$ > General > Rated voltage |
| 0322 | Rated Apparent Power of Transf. Side 2 | 15,00 MVA | Escrito mediante reglas | ^FGType_PowerTransformerSide#grupo$@@^Transformer side 2$ > General > Rated apparent power |
| 0323 | Starpoint of Side 2 is | Earthed | Escrito mediante reglas | ^FGType_PowerTransformerSide#grupo$@@^Transformer side 2$ > General > Neutral point |
| 0324 | Transf. Winding Connection Side 2 | Y (Wye) | Escrito mediante reglas | ^FGType_PowerTransformerSide#grupo$@@^Transformer side 2$ > General > Winding configuration |
| 0325 | Vector Group Numeral of Side 2 | 1 | Escrito mediante reglas | ^FGType_PowerTransformerSide#grupo$@@^Transformer side 2$ > General > Vector group numeral |
| 0420 | DMT / IDMT Phase assigned to | Measuring location 2 | Sin transferencia directa | Asignación de sobrecorriente de fase a M2: se exige M2/lado 2 como condición para escribir reglas; validar conexión física y grupo. |
| 0424 | DMT / IDMT Earth assigned to | Auxiliary CT IX1 | Sin transferencia directa | TC auxiliar: verificar ubicación de IX1, asignación a tierra lado 2 y terminal Q7 frente al canal físico, ID de medida y neutral S5. |
| 0511 | CT-Strpnt. Meas. Loc.1 in Dir. of Object | YES | Escrito mediante reglas | ^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph 1$ > CT 3-phase > Neutr.point in dir.of ref.obj |
| 0512 | CT Rated Primary Current Meas. Loc. 1 | 100 A | Escrito mediante reglas | ^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph 1$ > CT 3-phase > Rated primary current |
| 0513 | CT Rated Secondary Current Meas. Loc. 1 | 5A | Escrito mediante reglas | ^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph 1$ > CT 3-phase > Rated secondary current |
| 0521 | CT-Strpnt. Meas. Loc.2 in Dir. of Object | NO | Escrito mediante reglas | ^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph 2$ > CT 3-phase > Neutr.point in dir.of ref.obj |
| 0522 | CT Rated Primary Current Meas. Loc. 2 | 3000 A | Escrito mediante reglas | ^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph 2$ > CT 3-phase > Rated primary current |
| 0523 | CT Rated Secondary Current Meas. Loc. 2 | 5A | Escrito mediante reglas | ^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph 2$ > CT 3-phase > Rated secondary current |
| 0711 | Earthing electrod IX1 connected to | Terminal Q7 | Sin transferencia directa | TC auxiliar: verificar ubicación de IX1, asignación a tierra lado 2 y terminal Q7 frente al canal físico, ID de medida y neutral S5. |
| 0712 | CT rated primary current IX1 | 200 A | Escrito mediante reglas | ^FNType_MUCurrent_1ph$@@^Power system$@@^Meas.point I-1ph 1$ > General > Rated primary current |
| 0713 | CT rated secondary current IX1 | 5A | Escrito mediante reglas | ^FNType_MUCurrent_1ph$@@^Power system$@@^Meas.point I-1ph 1$ > General > Rated secondary current |
| 0801 | VT Rated Prim. Voltage Set UL1, UL2, UL3 | 3,3 kV | Escrito mediante reglas | ^FNType_MUVoltage_3ph$ > VT 3-phase > Rated primary voltage |
| 0802 | VT Rated Sec. Voltage Set UL1, UL2, UL3 | 110 V | Escrito mediante reglas | ^FNType_MUVoltage_3ph$ > VT 3-phase > Rated secondary voltage |
| 0803 | Angle correction UL1, UL2, UL3 - VT | 0,00 ° | Sin transferencia directa | TP: verificar asignación a M1, U4, conexión, ángulo y selección S5; no inferir hardware ni terminales por nombre. |
| 0831 | Switchgear / CBaux at Side 1 | Q0 | Sin transferencia directa | Asociación de interruptores/contactos: comprobar señales, posición, lado y rutas de disparo; no se reproduce por trasladar tiempos. |
| 0832 | Switchgear / CBaux at Side 2 | <none> | Sin transferencia directa | Asociación de interruptores/contactos: comprobar señales, posición, lado y rutas de disparo; no se reproduce por trasladar tiempos. |
| 0836 | Switchgear / CBaux at Measuring Loc. M1 | <none> | Sin transferencia directa | Asociación de interruptores/contactos: comprobar señales, posición, lado y rutas de disparo; no se reproduce por trasladar tiempos. |
| 0837 | Switchgear / CBaux at Measuring Loc. M2 | <none> | Sin transferencia directa | Asociación de interruptores/contactos: comprobar señales, posición, lado y rutas de disparo; no se reproduce por trasladar tiempos. |
| 0851A | Minimum TRIP Command Duration | 0,15 sec | Escrito mediante reglas | FGType_Breaker_3pol#grupo > Circuit break. > Output time |
| 1107 | sign of P,Q | not reversed | Sin transferencia directa | Signo de potencia: comprobar dirección de referencia y parámetro S5 para P y Q. |
| 1111 | Pole Open Current Threshold Side 1 | 1,00 I/InS | Sin transferencia directa | Umbrales de interruptor abierto: identificar base de intensidad nominal y asociación lado/punto de medida; no intercambiar umbrales entre lados. |
| 1112 | Pole Open Current Threshold Side 2 | 1,00 I/InS | Sin transferencia directa | Umbrales de interruptor abierto: identificar base de intensidad nominal y asociación lado/punto de medida; no intercambiar umbrales entre lados. |
| 1121 | Pole Open Current Threshold Meas.Loc. M1 | 5,00 A | Sin transferencia directa | Umbrales de interruptor abierto: identificar base de intensidad nominal y asociación lado/punto de medida; no intercambiar umbrales entre lados. |
| 1122 | Pole Open Current Threshold Meas.Loc. M2 | 5,00 A | Sin transferencia directa | Umbrales de interruptor abierto: identificar base de intensidad nominal y asociación lado/punto de medida; no intercambiar umbrales entre lados. |
| 1201 | Differential Protection | OFF | Escrito mediante reglas | ^FNType_TransformerDiff$ > I-DIFF > Mode / ^FNType_TransformerDiff$ > I-DIFF fast > Mode |
| 1205 | Increase of Trip Char. During Start | OFF | Escrito mediante reglas | ^FNType_TransformerDiff$ > I-DIFF > Starting detection |
| 1206 | Inrush with 2. Harmonic Restraint | ON | Escrito mediante reglas | ^FNType_TransformerDiff$ > I-DIFF > Blocking with 2. harmonic |
| 1207 | n-th Harmonic Restraint | OFF | Escrito mediante reglas | ^FNType_TransformerDiff$ > I-DIFF > Blocking with 3rd harm. / ^FNType_TransformerDiff$ > I-DIFF > Blocking with 5th harm. |
| 1212A | Diff-Prot. with meas. Earth Current S2 | NO | Sin transferencia directa | Uso de tierra medida en diferencial lado 2: la referencia indica no, pero la topología y los IDs difieren del printout. Confirmar configuración y conexiones antes de escribir. |
| 1221 | Pickup Value of Differential Curr. | 0,30 I/InO | Escrito mediante reglas | ^FNType_TransformerDiff$ > I-DIFF > Threshold |
| 1226A | T I-DIFF> Time Delay | 0,00 sec | Escrito mediante reglas | ^FNType_TransformerDiff$ > I-DIFF > Operate delay |
| 1231 | Pickup Value of High Set Trip | 13,7 I/InO | Escrito mediante reglas | ^FNType_TransformerDiff$ > I-DIFF fast > Threshold |
| 1236A | T I-DIFF>> Time Delay | 0,00 sec | Escrito mediante reglas | ^FNType_TransformerDiff$ > I-DIFF fast > Operate delay |
| 1241A | Slope 1 of Tripping Characteristic | 0,25 | Sin transferencia directa | Característica diferencial: S4 y S5 usan distinta corriente de estabilización. Calcular y ensayar la transformación; no copiar pendientes ni puntos por semejanza numérica. |
| 1242A | Base Point for Slope 1 of Charac. | 0,00 I/InO | Sin transferencia directa | Característica diferencial: S4 y S5 usan distinta corriente de estabilización. Calcular y ensayar la transformación; no copiar pendientes ni puntos por semejanza numérica. |
| 1243A | Slope 2 of Tripping Characteristic | 0,50 | Sin transferencia directa | Característica diferencial: S4 y S5 usan distinta corriente de estabilización. Calcular y ensayar la transformación; no copiar pendientes ni puntos por semejanza numérica. |
| 1244A | Base Point for Slope 2 of Charac. | 1,59 I/InO | Sin transferencia directa | Característica diferencial: S4 y S5 usan distinta corriente de estabilización. Calcular y ensayar la transformación; no copiar pendientes ni puntos por semejanza numérica. |
| 1251A | I-RESTRAINT for Start Detection | 1,10 I/InO | Sin transferencia directa | Característica diferencial: S4 y S5 usan distinta corriente de estabilización. Calcular y ensayar la transformación; no copiar pendientes ni puntos por semejanza numérica. |
| 1252A | Factor for Increasing of Char. at Start | 1,0 | Escrito mediante reglas | ^FNType_TransformerDiff$ > I-DIFF > Factor increasing char. |
| 1253 | Maximum Permissible Starting Time | 5,0 sec | Escrito mediante reglas | ^FNType_TransformerDiff$ > I-DIFF > Max. perm. Start. time |
| 1261A | Pickup for Add-on Stabilization | 2,50 I/InO | Sin transferencia directa | Característica diferencial: S4 y S5 usan distinta corriente de estabilización. Calcular y ensayar la transformación; no copiar pendientes ni puntos por semejanza numérica. |
| 1262A | Duration of Add-on Stabilization | 15 Cycle | Escrito mediante reglas | ^FNType_TransformerDiff$ > I-DIFF > Time of add-on stabiliz. |
| 1263A | Time for Cross-blocking Add-on Stabiliz. | 15 Cycle | Escrito mediante reglas | ^FNType_TransformerDiff$ > I-DIFF > Crossblk. time add-on st. |
| 1271 | 2nd Harmonic Content in I-DIFF | 15 % | Escrito mediante reglas | ^FNType_TransformerDiff$ > I-DIFF > 2nd harmonic content |
| 1272A | Time for Cross-blocking 2nd Harm. | 3 Cycle | Escrito mediante reglas | ^FNType_TransformerDiff$ > I-DIFF > Crossblock. time 2nd har. |
| 1276 | n-th Harmonic Content in I-DIFF | 30 % | Sin transferencia directa | Estabilización armónica n: comprobar qué armónico se selecciona, unidades y dependencia del límite. En el origen la función está OFF; no seleccionar automáticamente 3º o 5º. |
| 1277A | Time for Cross-blocking n-th Harm. | 0 Cycle | Sin transferencia directa | Estabilización armónica n: comprobar qué armónico se selecciona, unidades y dependencia del límite. En el origen la función está OFF; no seleccionar automáticamente 3º o 5º. |
| 1278A | Limit IDIFFmax of n-th Harm.Restraint | 1,5 I/InO | Sin transferencia directa | Estabilización armónica n: comprobar qué armónico se selecciona, unidades y dependencia del límite. En el origen la función está OFF; no seleccionar automáticamente 3º o 5º. |
| 2001 | Phase Time Overcurrent | ON | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$@@^Transformer side 2$ > Definite-T 1 > Mode / ^FNType_3ph_overcurrent_3pol$@@^Transformer side 2$ > Definite-T 2 > Mode / ^FNType_3ph_overcurrent_3pol$@@^Transformer side 2$ > Inverse-T 1 > Mode |
| 2002 | InRush Restrained O/C Phase | OFF | Sin transferencia directa | Bloqueo inrush fase: el origen lo tiene OFF. Identificar detector, bloqueo de etapa, límite y cross-block del lado 2; valores latentes no prueban equivalencia. |
| 2008A | O/C Manual Close Mode | Inactive | Sin transferencia directa | Cierre manual inactivo: comprobar señal y lógica de aceleración para la función y etapa correspondiente. |
| 2011 | I>> Pickup | oo A | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$@@^Transformer side 2$ > Definite-T 2 > Mode |
| 2013 | T I>> Time Delay | oo sec | Sin transferencia directa | Tiempo infinito de etapa de fase: verificar representación de no disparo y efecto sobre registro, sin confundirla con bloqueo total de registros. |
| 2014 | I> Pickup | oo A | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$@@^Transformer side 2$ > Definite-T 1 > Mode |
| 2016 | T I> Time Delay | oo sec | Sin transferencia directa | Tiempo infinito de etapa de fase: verificar representación de no disparo y efecto sobre registro, sin confundirla con bloqueo total de registros. |
| 2021 | Ip Pickup | 5,03 A | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$@@^Transformer side 2$ > Inverse-T 1 > Mode / ^FNType_3ph_overcurrent_3pol$@@^Transformer side 2$ > Inverse-T 1 > Threshold |
| 2023 | T Ip Time Dial | 0,54 sec | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$@@^Transformer side 2$ > Inverse-T 1 > Time dial |
| 2025 | TOC Drop-out characteristic | Instantaneous | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$@@^Transformer side 2$ > Inverse-T 1 > Reset |
| 2026 | IEC Curve | Extremely Inverse | Escrito mediante reglas | ^FNType_3ph_overcurrent_3pol$@@^Transformer side 2$ > Inverse-T 1 > Type of character. curve |
| 2041 | 2nd harmonic O/C Ph. in % of fundamental | 15 % | Sin transferencia directa | Bloqueo inrush fase: el origen lo tiene OFF. Identificar detector, bloqueo de etapa, límite y cross-block del lado 2; valores latentes no prueban equivalencia. |
| 2042 | Maximum Current for Inr. Rest. O/C Phase | 40,00 A | Sin transferencia directa | Bloqueo inrush fase: el origen lo tiene OFF. Identificar detector, bloqueo de etapa, límite y cross-block del lado 2; valores latentes no prueban equivalencia. |
| 2044 | CROSS BLOCK O/C Phase | YES | Sin transferencia directa | Bloqueo inrush fase: el origen lo tiene OFF. Identificar detector, bloqueo de etapa, límite y cross-block del lado 2; valores latentes no prueban equivalencia. |
| 2045 | CROSS BLOCK Time O/C Phase | 0,05 sec | Sin transferencia directa | Bloqueo inrush fase: el origen lo tiene OFF. Identificar detector, bloqueo de etapa, límite y cross-block del lado 2; valores latentes no prueban equivalencia. |
| 2401 | Earth Time Overcurrent | ON | Sin transferencia directa | Tierra IX1: validar habilitación global, detector de segundo armónico y límite de bloqueo. Los ajustes latentes escritos no acreditan toda la función ni el cableado. |
| 2402 | InRush Restrained O/C Earth | ON | Sin transferencia directa | Tierra IX1: validar habilitación global, detector de segundo armónico y límite de bloqueo. Los ajustes latentes escritos no acreditan toda la función ni el cableado. |
| 2408A | O/C IE Manual Close Mode | Inactive | Sin transferencia directa | Cierre manual inactivo: comprobar señal y lógica de aceleración para la función y etapa correspondiente. |
| 2411 | IE>> Pickup | oo A | Escrito mediante reglas | ^FNType_1ph_overcurrent$@@^Transform\. neut\.p 1$ > Definite-T 2 > Mode |
| 2412 | T IE>> Time Delay | 0,30 sec | Escrito mediante reglas | ^FNType_1ph_overcurrent$@@^Transform\. neut\.p 1$ > Definite-T 2 > Operate delay |
| 2413 | IE> Pickup | 1,00 A | Escrito mediante reglas | ^FNType_1ph_overcurrent$@@^Transform\. neut\.p 1$ > Definite-T 1 > Threshold |
| 2414 | T IE> Time Delay | 0,30 sec | Escrito mediante reglas | ^FNType_1ph_overcurrent$@@^Transform\. neut\.p 1$ > Definite-T 1 > Operate delay |
| 2441 | 2nd harmonic O/C E in % of fundamental | 15 % | Sin transferencia directa | Tierra IX1: validar habilitación global, detector de segundo armónico y límite de bloqueo. Los ajustes latentes escritos no acreditan toda la función ni el cableado. |
| 2442 | Maximum Current for Inr. Rest. O/C Earth | 37,50 A | Sin transferencia directa | Tierra IX1: validar habilitación global, detector de segundo armónico y límite de bloqueo. Los ajustes latentes escritos no acreditan toda la función ni el cableado. |
| 5301 | Overvoltage Protection | OFF | Escrito mediante reglas | ^FNType_Overvoltage_3ph$@@^Transformer side 2$ > Definite-T 1 > Mode / ^FNType_Overvoltage_3ph$@@^Transformer side 2$ > Definite-T 2 > Mode |
| 5311 | U> Pickup | 30,0 V | Escrito mediante reglas | ^FNType_Overvoltage_3ph$@@^Transformer side 2$ > Definite-T 1 > Threshold |
| 5313 | T U> Time Delay | 3,00 sec | Escrito mediante reglas | ^FNType_Overvoltage_3ph$@@^Transformer side 2$ > Definite-T 1 > Operate delay |
| 5314 | U>> Pickup | 30,0 V | Escrito mediante reglas | ^FNType_Overvoltage_3ph$@@^Transformer side 2$ > Definite-T 2 > Threshold |
| 5316 | T U>> Time Delay | 0,50 sec | Escrito mediante reglas | ^FNType_Overvoltage_3ph$@@^Transformer side 2$ > Definite-T 2 > Operate delay |
| 5317A | U>, U>> Drop Out Ratio | 0,95 | Escrito mediante reglas | ^FNType_Overvoltage_3ph$@@^Transformer side 2$ > Definite-T 1 > Dropout ratio / ^FNType_Overvoltage_3ph$@@^Transformer side 2$ > Definite-T 2 > Dropout ratio |
| 5318A | Measurement Values | Voltage protection with U-Phase-Phase | Escrito mediante reglas | ^FNType_Overvoltage_3ph$@@^Transformer side 2$ > Definite-T 1 > Measured value / ^FNType_Overvoltage_3ph$@@^Transformer side 2$ > Definite-T 2 > Measured value |
| 8101 | Current Balance Supervision | OFF | Escrito mediante reglas | ^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph 1$ > Supv. balan. I > Mode / ^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph 2$ > Supv. balan. I > Mode |
| 8102 | Voltage Balance Supervision | OFF | Escrito mediante reglas | ^FNType_MUVoltage_3ph$ > Supv. balan. V > Mode |
| 8105 | Current Phase Rotation Supervision | OFF | Escrito mediante reglas | ^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph 1$ > Supv. ph.seq.I > Mode / ^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph 2$ > Supv. ph.seq.I > Mode |
| 8106 | Voltage Phase Rotation Supervision | OFF | Escrito mediante reglas | ^FNType_MUVoltage_3ph$ > Supv. ph.seq.V > Mode |
| 8111 | Current Balance Monitor Meas. Loc. 1 | 0,50 A | Escrito mediante reglas | ^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph 1$ > Supv. balan. I > Release threshold |
| 8112 | Bal. Factor for Curr. Monitor Meas.Loc.1 | 0,50 | Escrito mediante reglas | ^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph 1$ > Supv. balan. I > Threshold min/max |
| 8113A | Symmetry Iph: Pick-up delay | 5 sec | Escrito mediante reglas | ^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph 1$ > Supv. balan. I > Delay failure indication |
| 8121 | Current Balance Monitor Meas. Loc. 2 | 2,50 A | Escrito mediante reglas | ^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph 2$ > Supv. balan. I > Release threshold |
| 8122 | Bal. Factor for Curr. Monitor Meas.Loc.2 | 0,50 | Escrito mediante reglas | ^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph 2$ > Supv. balan. I > Threshold min/max |
| 8123A | Symmetry Iph: Pick-up delay | 5 sec | Escrito mediante reglas | ^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph 2$ > Supv. balan. I > Delay failure indication |
| 8133A | Symmetry Iph: Pick-up delay | 5 sec | Sin transferencia directa | Retardos de simetría de puntos adicionales: verificar si esos puntos existen y cómo se asignan en el destino; no duplicar sobre M1/M2. |
| 8143A | Symmetry Iph: Pick-up delay | 5 sec | Sin transferencia directa | Retardos de simetría de puntos adicionales: verificar si esos puntos existen y cómo se asignan en el destino; no duplicar sobre M1/M2. |
| 8153A | Symmetry Iph: Pick-up delay | 5 sec | Sin transferencia directa | Retardos de simetría de puntos adicionales: verificar si esos puntos existen y cómo se asignan en el destino; no duplicar sobre M1/M2. |
| 8161 | Voltage Threshold for Balance Monitoring | 10 V | Escrito mediante reglas | ^FNType_MUVoltage_3ph$ > Supv. balan. V > Release threshold |
| 8162 | Balance Factor for Voltage Monitor | 0,75 | Escrito mediante reglas | ^FNType_MUVoltage_3ph$ > Supv. balan. V > Threshold min/max |
| 8163A | T Balance Factor for Voltage Monitor | 5 sec | Escrito mediante reglas | ^FNType_MUVoltage_3ph$ > Supv. balan. V > Delay failure indication |
| 8401 | Fast broken current-wire supervision | OFF | Escrito mediante reglas | ^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph 1$ > Brk.wire det. > Mode / ^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph 2$ > Brk.wire det. > Mode |
| 8403 | Fuse Failure Monitor | OFF | Sin transferencia directa | Supervisión de falla de fusible: identificar función, señales, puntos de medida, umbrales y bloqueos asociados. |
| 8422A | I< for FFM detection M1 | 0,20 A | Sin transferencia directa | Supervisión de falla de fusible: identificar función, señales, puntos de medida, umbrales y bloqueos asociados. |
| 8423A | I< for FFM detection M2 | 0,50 A | Sin transferencia directa | Supervisión de falla de fusible: identificar función, señales, puntos de medida, umbrales y bloqueos asociados. |
| 8424A | I< for FFM detection M3 | 0,50 A | Sin transferencia directa | Supervisión de falla de fusible: identificar función, señales, puntos de medida, umbrales y bloqueos asociados. |
| 2911A | Minimum Voltage Threshold U> | 10 V | Sin transferencia directa | Supervisión de falla de fusible: identificar función, señales, puntos de medida, umbrales y bloqueos asociados. |
| 8426A | Maximum Voltage Threshold U< (3phase) | 2 V | Sin transferencia directa | Supervisión de falla de fusible: identificar función, señales, puntos de medida, umbrales y bloqueos asociados. |
| 7611 | Demand Calculation Intervals | 60 Min per., 1 Sub. | Escrito mediante reglas | AppType_SP11#aplicacion > General > Average calc. interval / AppType_SP11#aplicacion > General > Average update interval |
| 7612 | Demand Synchronization Time | On the Hour | Escrito mediante reglas | AppType_SP11#aplicacion > General > Average synchroniz. time |
| 7621 | Automatic Cyclic Reset Function | YES | Escrito mediante reglas | AppType_SP11#aplicacion > General > Min/Max cyclic reset |
| 7622 | MinMax Reset Timer | 0 min | Escrito mediante reglas | AppType_SP11#aplicacion > General > Min/Max reset minute |
| 7623 | MinMax Reset Cycle Period | 7 day(s) | Escrito mediante reglas | AppType_SP11#aplicacion > General > Min/Max reset each |
| 7624 | MinMax Start Reset Cycle in | 1 Days | Escrito mediante reglas | AppType_SP11#aplicacion > General > Min/Max days until start |
| 0901 | Waveform Capture | Save with Pickup | Escrito mediante reglas | RECORDER_DEF > Control > Storage / RECORDER_DEF > Control > Fault recording |
| 0903 | Max. length of a Waveform Capture Record | 1,00 sec | Escrito mediante reglas | RECORDER_DEF > Control > Maximum record time |
| 0904 | Captured Waveform Prior to Trigger | 0,50 sec | Escrito mediante reglas | RECORDER_DEF > Control > Pre-trigger time |
| 0905 | Captured Waveform after Event | 0,50 sec | Escrito mediante reglas | RECORDER_DEF > Control > Post-trigger time |
| 0906 | Capture Time via Binary Input | 0,50 sec | Escrito mediante reglas | RECORDER_DEF > Control > Manual record time |
| 0201 | Fault Display on LED / LCD | Display Targets on every Pickup | Escrito mediante reglas | AppType_SP11#aplicacion > General > Fault-display |
| 0202 | Spontaneous display of flt.annunciations | NO | Sin transferencia directa | Visualización espontánea de faltas: verificar comportamiento HMI y configuración de avisos S5. |

## Hallazgos críticos

- IX1 está asignado en S4 a tierra del lado 2 y a la sobrecorriente de tierra. La prueba escribe umbral y tiempos latentes cuando la asociación declarada y los IDs internos coinciden; deja el infinito OFF. No acredita la habilitación global ni el bloqueo inrush ni el cableado.
- El printout Incoming 52-1 p.27 muestra ID de medida de neutro 3 e intensidad nominal de 79 A. El TEA-X usa ID 5 e intensidad nominal del grupo de neutro 2547,13354 A. Se deben identificar la revisión aplicable y las conexiones antes de validar.
- En S4 la diferencial está OFF. El TEA-X de referencia tenía la etapa rápida ON, pero el printout p.26 la muestra OFF. El generado la deja OFF; los ajustes de umbral y ciertos bloqueos se trasladan como valores latentes.
- La característica diferencial sigue pendiente: el manual 7UT6x p.137 y el 7UT8x V04 pp.374–375 y 392 describen un cálculo distinto de la corriente de estabilización. No se infiere una conversión universal de pendientes.
- Las capacidades térmicas 0142 y 0144 están Disabled. Solo cuando ambas lo están se escribe Off en la etapa térmica S5 identificada; la regla no habilita ni asigna una etapa cuando una de las capacidades está disponible.
- Las reglas de sobrecorriente de fase exigen M2 asociado a lado 2; las de tierra exigen IX1 asignado a lado 2 y un vínculo interno no ambiguo. La correspondencia de IDs no prueba cableado físico ni equivalencia total.
- Se conservan las asignaciones de origen como inventario; no hay traducción individual demostrada de rutas ni programas CFC. La configuración del printout V11.02.01 y el manual V04 no prueban compatibilidad exacta del firmware.
