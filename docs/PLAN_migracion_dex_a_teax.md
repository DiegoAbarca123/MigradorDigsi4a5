# Plan: migración `.dex` + planos → `.teax` (SIPROTEC 4 → SIPROTEC 5)

## Objetivo y prueba de aceptación
A partir de `721-PP-012-M.dex` (7SJ6215, firmware V4.71.04) y los planos 78080-8-E-01/02/04/08/09, generar un
`.teax` para 7SK82 que, comparado con el comparador de la app contra `EESS_Siprotec_7SK82 - 721-PP-012-M.teax`,
dé un resultado "similar": cada diferencia restante queda clasificada y justificada.

## Lo que se encontró en los archivos (2026-10-08)

**`.dex`** = cabecera (MLFB `7SJ6215-5EE92-3HH0`, V4.71.04) + ZIP con:
- `PARA/par.psp`, `PAR.PDS/PSD`: parámetros en **binario propietario** (no documentado).
- `en100par.icd/.iid`: modelo IEC 61850 del EN100 (XML, legible: IED, IP, datasets).
- registros de fallas, mensajes y medidas (no se usan para migrar).

**`721-PP-012M.csv`** (exportación de DIGSI 4, viene junto al `.dex`): **todo en texto**:
- configuración de funciones (01xx),
- Power System Data 1 (02xx),
- grupos de ajustes A–D por función,
- interfaces,
- matriz de asignación completa: BI (H), BO (U), LED (U/L), teclas F, IEC 61850, fuentes y destinos CFC.

→ Es la fuente principal. El `.dex` aporta metadatos e IEC 61850. La **lógica CFC** del S4 no viene en
el CSV (solo sus señales de entrada y salida).

**Planos**: PDF **vectoriales sin texto** (el texto está convertido a trazos), por lo que no sirve la
extracción de texto. Hay que renderizarlos por zonas a ~250 dpi y leerlos con visión (Gemini).
Con zoom se leen bien.
- E-01: disposición del CCM 742-MV-001 (3.45 kV, partida 721-PP-012-M, bomba 1790 kW, FVNR 800 A).
- E-02: unifilar. E-04: trifilar.
- E-08: control típico de partidor (TC1-A/B/C de fases, TC1-D toroidal, CPT 3300/110 V, contactor
  SL-800, bornes del 7SJ6215, BI/BO cableadas).
- E-09: contactos (7SJ6215 y 2 cajas RTD 7XV5662 por RS-485).

**EESS (objetivo) frente a la fuente**: los ajustes de protección coinciden con el `.dex` (50/51:
I> 28.9 A / 0.1 s, Ip 3.16 A, dial 2, IEC Extremely Inverse; TC secundario 5 A). Pero hay **decisiones
de ingeniería** que no salen del `.dex`:
- TP: 3 fase-tierra, frente a U12, U23, UE en S4.
- BO 1.1 / 1.3: disparo del interruptor, frente a Trip RTD vía CFC en S4.
- Sin grupo de usuario.
- Se agrega "External trip".
- 1 fase → 50N/51N de tierra con IN separado.

Parte puede venir de los planos y parte es criterio del ingeniero.

## Arquitectura (sobre lo ya construido)
```
dex.py            .dex → metadatos + ICD (IP, IED) + CSV asociado
digsi4_csv.py     CSV DIGSI 4 → S4Device: configuración, ajustes por grupo, matriz E/S y CFC
planos_vision.py  PDF → zonas a 250 dpi → Gemini (visión) → JSON de ingeniería
                  (TC/TP, bornes, BI/BO → señal, RTD, datos de motor). JSON cacheado y editable.
mappings/7SJ62_motor__7SK82.yaml   dirección S4 → (tipo de FG, tipo de función, bloque, ajuste S5)
                                   + conversión (∞ → Mode off, enums, unidades, derivados)
mappings/rutas_7SJ62__7SK82.yaml   n.º de señal S4 (p. ej. 00511) → señal S5 + códigos (H/L/U → U/L/H...)
convenciones/<empresa>.yaml        decisiones de ingeniería explícitas (p. ej. disparo a BO1.1 U y BO1.3 TL)
teax_writer.py    plantilla TEA-X del equipo destino + valores/rutas por visibleUniqueId;
                  funciones que falten se copian de una "biblioteca" extraída de .teax de referencia;
                  GUID y referencias regenerados; validación de enums (EnumType) y rangos (MetaData)
migration_report  Word/Excel: cada dato S5 con su origen (dex / plano / convención / defecto) y pendientes
```

## Etapas
| # | Entregable | Depende de |
|---|---|---|
| 0 | **Spike de importación**: modificar 1 ajuste en un .teax real e importarlo en DIGSI 5 (lo hace el usuario). Confirmar que DIGSI 5 acepta un TEA-X editado y conseguir una **plantilla base 7SK82** (equipo nuevo con la aplicación estándar `7SK82_4I_4U`, exportado a .teax sin ajustes propios). | usuario |
| 1 | Lector `.dex` + CSV + ICD, con pruebas sobre 721-PP-012-M | — |
| 2 | Planos: render por zonas + Gemini + JSON + pantalla de revisión/edición en la app. Para la prueba, el JSON validado queda versionado (resultado determinístico). | API key de Google |
| 3 | Mapeo de ajustes 7SJ62 motor → 7SK82. Se itera contra EESS hasta que los ajustes de protección coincidan; cada conversión documentada. | 1 |
| 4 | Matriz E/S y LEDs: S4 → S5, más reglas desde planos y convenciones | 1, 2 |
| 5 | Generador TEA-X + validaciones (enums, rangos, referencias) | 0, 3, 4 |
| 6 | Prueba de aceptación automática (`pytest`): generado frente a EESS con el comparador; informe de migración; integración en la UI (pestaña Migración) | 5 |

**Fuera de alcance en v1** (se listan como pendientes en el informe): traducción de la lógica CFC,
páginas de display y modelo de datos IEC 61850 más allá de IP/SNTP/servidor.

## Criterio de aceptación propuesto
- Ajustes de protección y de datos del sistema que salen del `.dex`: **≥ 95 %** iguales a EESS (con tolerancia
  numérica); el resto con motivo explícito.
- TC/TP, matriz BI/BO/LED: iguales a EESS **o** marcados como "decisión de ingeniería" con su origen.
- El `.teax` generado se importa en DIGSI 5 sin errores.

## Decisiones del usuario (2026-10-08)
- Convenciones de ingeniería **explícitas** en un archivo aparte (derivadas de EESS), con el origen de cada dato.
- Plantilla: el `.teax` "Siprotec_721-PP-012-M" (mismo equipo, otra ingeniería). Queda pendiente la prueba con
  una plantilla 7SK82 "en blanco" exportada de DIGSI 5. EESS **no** se usa como plantilla, para no invalidar la prueba.
- Gemini: modelos `gemini-3.8-flash` → `3.6-flash` → `3.5-flash` → `3.5-flash-lite` (respaldo automático por cuota).
  La clave está en `.env` (fuera del control de versiones).

## Estado
- [x] Etapa 1: `digsi4_csv.py` (CSV DIGSI 4: 246 ajustes, 754 asignaciones de matriz, interfaces) y `parse_dex`
  (MLFB, firmware, ICD). Probado con 721-PP-012.
- [x] Etapa 2: `gemini.py` (cadena de modelos, tiempo máximo por llamada) + `planos_vision.py` (rotación, zonas de alta
  resolución, JSON por plano, consolidación, caché). API habilitada; E-01/E-02/E-04 leídos correctamente
  (E-02: TC 600/5 y 50/5 A, relé 742-SP-004, igual que la lectura manual). La referencia manual queda en
  `ejemplos/721-PP-012/ingenieria_planos_referencia.json` para validar la extracción.
- [x] Etapa 3: `mappings/7SJ62_motor__7SK82.csv` (≈130 reglas + RTD 1–12 generadas) y
  `convenciones/EESS_7SK82_motor.csv` (22 decisiones documentadas).
- [x] Etapa 4: `convenciones/EESS_7SK82_motor_rutas.csv`:
  - BO1 = disparo y BO2 = cierre (del plano);
  - panel de LEDs y alarmas (convención);
  - LEDs de RTD y de frecuencia (del `.dex`).
- [x] Etapa 5: `teax_writer.py`:
  - valida contra EnumType (nombre interno), MetaData min/max y stepSize;
  - prefiere ajustes visibles;
  - reemplaza el enrutamiento BI/BO/LED.
- [x] Etapa 6: `aceptacion.py` + `migracion_export.py` + pestaña de la UI (modo ".dex + CSV + planos → .teax") +
  `test_aceptacion_dex_a_teax_721`. **Resultado: APROBADA.**
  - 640/649 ajustes comunes iguales a EESS;
  - enrutamiento 23/23 canales;
  - 0 diferencias sin explicar;
  - 7 valores que recalcula DIGSI, 1 metadato de proyecto y 33 acciones estructurales en DIGSI 5.
- [ ] Pendiente del usuario: importar el `.teax` generado en DIGSI 5; repetir con una plantilla 7SK82 en blanco.
- [ ] Pendiente: las acciones estructurales (agregar External trip y Slow-scan, reemplazar 50/51 A1→B1, mover 67Ns,
  quitar 27/81R/VI 1ph/grupo de usuario) se informan pero no se automatizan; requieren biblioteca de funciones
  o hacerlas en DIGSI 5.

## Hallazgos de los planos (lectura manual)
- E-02: 721-PP-012-M → relé 742-SP-004 7SJ6215; **TC 1/2/3 600/5 A; TC 4 (toroidal) 50/5 A**; motor 1790 kW.
- E-08/E-09:
  - BI1 = contacto NA de M; BI2 = contacto NC de M; BI3 = S1 "partidor listo".
  - BI7/BI8 = contactor MXA del banco de condensadores.
  - **BO1 (F6/F7, NC en serie con el circuito de partida) = disparo**.
  - **BO2 (F8/F9, NA en paralelo con P2, pulso) = partida/cierre**.
  - BO3 = F10/F11.
  - Reservas: BI4–BI6 y BO4–BO8.
  - TP: R14/R15/R16 desde el bus; UE (R17/R18) sin cablear.
- Consecuencias:
  - EESS BO1.1 = Trip y BO1.2 = Close salen **del plano**.
  - EESS CT 4 = 50 A sale **del plano** (el `.dex` dice 10/1 A).

## Reglas de conversión S4 → S5 observadas en EESS (base de la Etapa 3)
| S4 | S5 (EESS) | Regla |
|---|---|---|
| 4305 Rated Motor Current 3.01 A, 0204/0205 600/5 | Motor rated current 361.2 A | I_sec × relación TC |
| 0202 3.30 kV + 361.2 A | Rated apparent power 2 064 535 VA | √3·U·I |
| 1204/1205 I> 28.9 A / 0.1 s | 50/51 Definite-T 1: 28.9 A / 0.1 s | directo (A secundarios) |
| 1207/1208/1211 Ip 3.16 A, dial 2, Extremely Inverse | Inverse-T 1: 3.16 A, dial 2, IEC Extremely Inverse | enum + directo |
| 1202/1217 I>>, I>>> = ∞ | (sin etapa) | ∞ → etapa no instanciada / Mode off |
| 2701/2706/2707 1Phase O/C ON 0.1 A / 0.1 s | 50N/51N OC-gnd-B1 DT1: On, 0.1 A, 0.1 s | función 1 fase → tierra con IN separado |
| 3109 Uen> 40 V | 67Ns V0> 23.0933 V | Uen/√3 |
| 3113/3114 IEE>> 0.3 A / 0.05 s; 3111 0.5 s; 3112 10 s | 67Ns 3I0> 0.3 A / 0.05 s; pickup 0.5 s; V0> delay 10 s | directo |
| 5403/5405 F1 48.8 Hz, T = ∞ | 81 Stage 1: 48.8 Hz, 600 s | ∞ → máximo del rango S5 |
| 5003–5007 U> 127 V/60 s, U>> 132 V/5 s | 59 DT1/DT2 iguales | directo |
| 4203 τ 5 min; 4205 2.84 A; 4204 90 % | 49: 300 s; 2.84 A; 0.9 | min → s; % → p.u. |
| 4102–4105, 4302–4310 | 48 / Th.repli.rotor / 66 iguales | directo |
| 4402–4406 load jam 4.51 A / 3 s | Load-jam prot. igual | directo |
| 9011–9085 RTD 1–8 | Temperature Sup Point 1–8 igual | directo |
| 1102 Full Scale Current 600 A | CB Rated normal current 600 A | directo |
| 0213 U12, U23, UE | VT connection: **3 ph-to-gnd** (EESS) | **convención** (el plano no lo justifica) |
| 0217/0218 IE-CT 10/1 A | CT 4 50/5 A | **plano** prevalece sobre el `.dex` |
| 4202 K-Factor 0.63 | 49 K-factor 1.05 | **revisar**: referencia distinta (I motor frente a I objeto) |

## Riesgos
- DIGSI 5 podría rechazar TEA-X editados (firmas, TCF o extensiones) → la Etapa 0 lo resuelve primero.
- Conversiones no triviales S4 → S5 (factor k térmico, corriente nominal del motor frente a la del
  objeto, etapas de frecuencia con T = ∞) → documentarlas una por una y validarlas contra EESS.
- Lectura de planos por IA con errores → JSON revisable por el ingeniero antes de migrar.
