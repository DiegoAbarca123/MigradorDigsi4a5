"""Genera academia/equivalencias-d4-d5.js: conceptos de DIGSI 4 sin un ajuste equivalente en DIGSI 5.

Cada entrada explica qué es el concepto en SIPROTEC 4, qué lo reemplaza en SIPROTEC 5, dónde se revisa y qué
comprobar, con las páginas de los manuales oficiales donde está escrito. Las páginas y la zona se miden aquí:
cada fuente lleva una frase ancla que tiene que aparecer en el PDF (cerca de la página indicada); si no aparece,
el script falla para no dejar una referencia equivocada.

Estado de cada entrada:
  confirmado      el manual de SIPROTEC 5 describe el reemplazo (y el de SIPROTEC 4 el concepto original)
  deducido        los dos lados están en los manuales, pero ninguno dice explícitamente que uno reemplaza al otro
  sin-equivalente no se encontró nada en SIPROTEC 5 que haga lo mismo

Uso:  .venv\\Scripts\\python academia\\generar_equivalencias.py "Información Proyecto\\Manuales pedidos por Claude"
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pymupdf

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "academia"))

from digsi_tools.digsi4_csv import load_csv_bytes  # noqa: E402
from generar_recorrido import PERFILES, reglas_perfiles  # noqa: E402


def F(manual, pagina, ancla, pie, clave=None):
    f = {"manual": manual, "pagina": pagina, "ancla": ancla, "pie": pie}
    if clave:
        f["clave"] = clave
    return f


# direcciones: regex sobre la dirección de 4 cifras sin la A final; seccion: regex sobre el cuadro de DIGSI 4.
ENTRADAS = [
    dict(id="capacidad", termino="Capacidad de función (Functional Scope / Device Configuration)", estado="confirmado",
         d4="Parámetros → Capacidad de función (direcciones 01xx). Cada función se marca «Enabled / Disabled» o se elige su tipo (Definite Time, TOC IEC…).",
         significado="Lista de qué funciones existen en el equipo. Una función «Disabled» desaparece de los grupos de parámetros.",
         d5="No hay lista de casillas. Al crear el equipo se elige una plantilla de aplicación, y las funciones se agregan o quitan arrastrándolas desde la biblioteca (Global DIGSI 5 library) al grupo de funciones. Cada función y etapa tiene además su parámetro Mode (on / off / test).",
         revisar=["Cada función «Enabled» en DIGSI 4 existe en DIGSI 5, dentro del grupo de funciones correcto.",
                  "Las funciones «Disabled» no están en DIGSI 5, o están con Mode = off.",
                  "Si DIGSI 4 elegía una curva (por ejemplo TOC IEC), en DIGSI 5 está la etapa Inverse-T con esa curva."],
         direcciones=r"^01\d\d$", seccion=r"^Device Configuration",
         fuentes=[F("sj62", 32, r"Functional Scope", "SIPROTEC 4: la capacidad de función decide qué funciones existen."),
                  F("digsi5", 65, r"How do I set the Functional scope", "DIGSI 5: el alcance de funciones se arma con la plantilla y agregando o quitando funciones.")]),
    dict(id="infinito", termino="Umbral en ∞ («oo») para anular una etapa", estado="confirmado",
         d4="En el valor del umbral de la etapa: se escribe ∞ (en el printout aparece «oo» o «∞»).",
         significado="La etapa existe pero nunca arranca: es la forma de SIPROTEC 4 de no usarla.",
         d5="No hay infinito en los umbrales. La etapa se apaga con su parámetro Mode = off (o no se agrega).",
         revisar=["Para cada umbral ∞ en DIGSI 4, la etapa de DIGSI 5 está con Mode = off o no existe.",
                  "Ninguna etapa activa de DIGSI 5 quedó con un umbral «muy alto» como sustituto del ∞ sin decirlo."],
         general=True,
         fuentes=[F("sj82", 586, r"Definite-T 1:Mode", "SIPROTEC 5: cada etapa tiene Mode (off / on / test).")]),
    dict(id="adicionales", termino="Parámetros adicionales (direcciones terminadas en A)", estado="deducido",
         d4="En el cuadro de la función, casilla «Mostrar parámetros adicionales» (Additional Settings). Son las direcciones con A al final, por ejemplo 1213A.",
         significado="Ajustes de detalle que DIGSI 4 esconde por defecto y que solo se cambian desde DIGSI.",
         d5="No existe esa casilla: el editor de la función muestra sus ajustes. Algunos aparecen solo cuando otro ajuste los habilita (por ejemplo, al poner la etapa en on). Para tener a mano los que importan existe el editor «Favorite settings».",
         revisar=["Abriste «Mostrar parámetros adicionales» en DIGSI 4 antes de comparar.",
                  "Si un ajuste no aparece en DIGSI 5, revisa si depende de otro (Mode, tipo de curva, método…)."],
         general=True,
         fuentes=[F("sj62", 38, r"appended .A. can only be changed with DIGSI", "SIPROTEC 4: las direcciones con A solo se cambian en DIGSI, en Additional Settings."),
                  F("digsi5", 343, r"Overview of Favorite Settings", "DIGSI 5: «Favorite settings» junta hasta 200 ajustes en un solo editor.")]),
    dict(id="grupos", termino="Grupos de parámetros A, B, C, D y su cambio", estado="confirmado",
         d4="Capacidad de función 0103 «Grp Chge OPTION» y, en Datos generales, 0302 (grupo activo). Los ajustes están en «Grupo de parámetros A…D».",
         significado="Juegos de ajustes alternativos; solo uno está activo.",
         d5="Ajustes del equipo → «Number of settings groups» (hasta 8) y «Active settings group» (Settings-group switching). En el editor cada grupo es una columna: 1, 2, 3…",
         revisar=["El número de grupos de DIGSI 5 coincide con los grupos usados en DIGSI 4.",
                  "El grupo activo es el equivalente (A → 1, B → 2…).",
                  "Si el cambio era por entrada binaria, la señal está enrutada en DIGSI 5."],
         direcciones=r"^(0103|0302)$", general=True,
         fuentes=[F("sj62", 50, r"Group A is the default", "SIPROTEC 4: sin cambio de grupo, actúa el grupo A."),
                  F("sj82", 268, r"Number of settings groups", "SIPROTEC 5: hasta 8 grupos; para cambiar de grupo debe haber más de 1.")]),
    dict(id="puntos-medida", termino="Puntos de medida, lados y asignación de TC (7UT: 0211–0252)", estado="confirmado",
         d4="Datos de la planta 1: número de puntos de medida y de lados (0211, 0212, 0213), asignación de cada punto a un lado (0220…), uso de los TC auxiliares IX1/IX2 (0251, 0252).",
         significado="Le dicen al relé qué TC mide qué lado del transformador y para qué se usa cada entrada auxiliar.",
         d5="No son ajustes: se dibujan. En el editor «Measuring-points routing» se une cada punto de medida con sus bornes, y luego cada punto de medida se conecta al grupo de funciones (Lado 1, Lado 2, Neutro…).",
         revisar=["Hay tantos puntos de medida de corriente como puntos de medida en DIGSI 4.",
                  "Cada punto está conectado al lado correcto (compara con 0220 y el unifilar).",
                  "La entrada que en DIGSI 4 era IX1/IX2 está conectada al punto de medida 1-fase y al grupo de funciones que corresponde (neutro, tanque…)."],
         direcciones=r"^(021[1-3]|022\d|025[12])$",
         fuentes=[F("ut6", 40, r"Topology of the Protected Object", "SIPROTEC 4 7UT6x: topología del objeto protegido (puntos de medida y lados)."),
                  F("digsi5", 333, r"Opening the Measuring-Point Routing", "DIGSI 5: editor Measuring-points routing.")]),
    dict(id="objeto", termino="Objeto protegido (7UT 0105)", estado="deducido",
         d4="Capacidad de función, 0105 «Protection Object»: transformador trifásico, autotransformador, generador/motor, barras…",
         significado="Define cómo calcula la diferencial (qué corrientes compara y cómo las ajusta).",
         d5="Se decide al elegir la plantilla de aplicación y los grupos de funciones (por ejemplo, «Transformer side» + «Transformer diff.»). No es un ajuste.",
         revisar=["El tipo de grupo de funciones de DIGSI 5 corresponde al objeto de 0105 (un transformador no quedó armado como motor o como línea)."],
         direcciones=r"^0105$",
         fuentes=[F("ut6", 30, r"Functional Scope", "SIPROTEC 4 7UT6x: capacidad de función, incluido el objeto protegido."),
                  F("digsi5", 65, r"application template", "DIGSI 5: la plantilla de aplicación fija el alcance básico del equipo.")]),
    dict(id="pendientes-87", termino="Característica de la diferencial 7UT (1241A–1244A, pendientes y puntos base)", estado="confirmado",
         d4="Grupo de parámetros A → Protección diferencial (parámetros adicionales): pendiente 1 y 2 y sus puntos base.",
         significado="Forma de la curva de disparo de la diferencial: cuánto se estabiliza con corriente pasante alta.",
         d5="Transf. Dif. → 87T → I-DIFF: «Slope 1», «Slope 2» y los puntos de intersección. El manual del 7UT8x advierte que el método de estabilización cambió respecto del 7UT6x: los valores NO se copian.",
         revisar=["Los valores de pendiente de DIGSI 5 vienen del estudio de protecciones o de la recomendación del manual SIPROTEC 5, no copiados de 1241A–1244A.",
                  "Queda anotado en el informe que la característica se recalculó."],
         direcciones=r"^124\d$",
         herramienta=["#diferencial", "Calcular los valores de DIGSI 5"],
         fuentes=[F("ut8", 722, r"Parameter: Slope 1", "SIPROTEC 5 7UT8x: «el procedimiento de estabilización cambió respecto de 7UT6x… no adopte el valor». Pendiente 1 = 2 · 1,2 · rango del cambiador, mínimo 0,3.", "pendiente1"),
                  F("ut8", 721, r"Stage I-DIFF Setting the Characteristic", "SIPROTEC 5 7UT8x: umbral 0,2 I/IrObj; 0,3 con TC muy distintos de la nominal, varios puntos de medida o cargas con constantes de tiempo grandes; más la corrección del cambiador si no se sigue su posición.", "umbral"),
                  F("ut8", 723, r"Parameter: Intersection 1 Irest", "SIPROTEC 5 7UT8x: Intersection 1 = 0,67; Intersection 2 = 2,5; Pendiente 2 al menos el doble de la pendiente 1 (0,7).", "puntos"),
                  F("ut8", 687, r"largest are used as restraint current", "SIPROTEC 5: la corriente de estabilización es la del punto de medida con la mayor corriente.", "estab5"),
                  F("ut6", 119, r"arithmetical sum of the currents", "SIPROTEC 4 7UT6x: la corriente de estabilización es la suma aritmética, es decir, el doble de la corriente pasante.", "estab4")]),
    dict(id="matriz", termino="Matriz de configuración (Masking I/O)", estado="confirmado",
         d4="Ventana del equipo → Configuración (matriz): filas = señales, columnas = entradas binarias, salidas, LED, CFC, display, buffer.",
         significado="Qué señal sale por qué relé, qué LED se enciende y qué entrada activa qué función.",
         d5="Editor «Information routing» del equipo. Las columnas de CFC y display ya no se enrutan: todo lo de la matriz está disponible en CFC y en las páginas de display.",
         revisar=["Cada salida de disparo y cada LED de DIGSI 4 tiene su enrutamiento en DIGSI 5.",
                  "Las entradas binarias activan las mismas funciones (bloqueos, cierre manual, cambio de grupo, >GOOSE Stop…).",
                  "Se comparó contra el plano de bornes, no solo contra el archivo."],
         general=True,
         fuentes=[F("sj62", 37, r"Device, General Settings", "SIPROTEC 4: datos generales del equipo (los LED y la matriz se revisan en la configuración)."),
                  F("digsi5", 65, r"Why Can I Not Route to CFC", "DIGSI 5: ya no se enruta a CFC ni al display; todo está disponible.")]),
    dict(id="flx", termino="Funciones flexibles (Flx 01…20)", estado="deducido",
         d4="Capacidad de función → Flexible Functions; cada Flx tiene su cuadro con magnitud medida (I, V, P, f, df/dt…), umbral y tiempos.",
         significado="Protecciones «a medida»: el usuario elige la magnitud y arma una etapa simple.",
         d5="No hay «función flexible» genérica: se usa la función específica de esa magnitud (por ejemplo df/dt → «Rate of frequency change protection», potencia → protección de potencia) o se arma en CFC.",
         revisar=["Para cada Flx usada, anota qué magnitud medía (Selection of Measured Quantity) y busca la función SIPROTEC 5 de esa magnitud.",
                  "Umbral, retardo y sentido (subida / bajada) iguales.",
                  "Si no existe función equivalente, la lógica está en CFC y se probó."],
         seccion=r"^Flx",
         fuentes=[F("sj62", 270, r"Flexible Protection Functions", "SIPROTEC 4: funciones flexibles."),
                  F("sj82", 1177, r"Rate of frequency change protection", "SIPROTEC 5: ejemplo de función específica (df/dt) que reemplaza una Flx de frecuencia.")]),
    dict(id="cierre-manual", termino="Modo de cierre manual (Manual Close Mode: 1213A, 1313A, 2008A, 2408A)", estado="deducido",
         d4="Grupo A → Sobreintensidad (parámetros adicionales): qué etapa dispara sin retardo cuando se cierra el interruptor a mano sobre una falla.",
         significado="Al cerrar sobre una falla, la protección dispara al instante en vez de esperar el retardo.",
         d5="Dos piezas: «Detection manual closure» en el grupo Interruptor (detecta el cierre manual) y la función «Instantaneous tripping at switch onto fault», cuya etapa se conecta al arranque de la etapa de sobreintensidad que debe disparar al instante.",
         revisar=["Si DIGSI 4 tenía 1213A/1313A distinto de «Inactive», en DIGSI 5 existe «Instantaneous tripping at switch onto fault» conectada a la etapa equivalente (I>> → Definite-T 2, etc.).",
                  "La entrada binaria de cierre manual (o el contacto del interruptor) está enrutada a «Manual close»."],
         direcciones=r"^(1213|1313|2008|2408)$",
         fuentes=[F("sj62", 57, r"Manual Close signal is an exception", "SIPROTEC 4: con cierre manual se salta el retardo de la etapa."),
                  F("sj82", 837, r"Instantaneous tripping at switch onto fault", "SIPROTEC 5: disparo instantáneo al cerrar sobre falla, conectado al arranque de otra etapa."),
                  F("sj82", 454, r"Action time", "SIPROTEC 5: detección de cierre manual en el grupo Interruptor.")]),
    dict(id="inrush", termino="Bloqueo por corriente de energización (Inrush, 2.º armónico)", estado="confirmado",
         d4="Capacidad de función 0122 y, en cada sobreintensidad, «InRush Restrained» (2002, 2402) y el % de 2.º armónico (2041, 2441) y corriente máxima (2042, 2442).",
         significado="Evita disparos al energizar un transformador, cuando aparece corriente alta con mucho 2.º armónico.",
         d5="Función «Inrush-current detection» (con su % de 2.º armónico y corriente máxima) y, en cada etapa, el ajuste «Blk. w. inrush curr. detect.» = yes.",
         revisar=["Existe «Inrush-current detection» con el mismo % de 2.º armónico y la misma corriente máxima.",
                  "Las etapas que en DIGSI 4 estaban con InRush Restrained = ON tienen «Blk. w. inrush curr. detect.» = yes."],
         direcciones=r"^(0122|2002|2402|204[12]|244[12])$",
         fuentes=[F("sj62", 69, r"Inrush Restraint", "SIPROTEC 4: bloqueo por inrush."),
                  F("sj82", 799, r"Inrush-current detection", "SIPROTEC 5: función Inrush-current detection.")]),
    dict(id="cold-load", termino="Cold Load Pickup (arranque en frío)", estado="confirmado",
         d4="Capacidad de función 0117 y su cuadro (17xx): umbrales más altos durante un tiempo tras un corte largo.",
         significado="Tras un corte largo, la carga arranca con corriente alta; se suben los umbrales un rato para no disparar.",
         d5="Función «Cold-Load Pickup Detection» en el grupo Interruptor y, en cada etapa, los «dynamic settings» (Dyn.s: Cold load PU) con sus umbrales y retardos.",
         revisar=["Si 0117 = Enabled, existe «Cold-Load Pickup Detection» con los mismos tiempos.",
                  "Las etapas tienen activado el dynamic setting de cold load con los umbrales del cuadro 17xx."],
         direcciones=r"^(0117|17\d\d)$",
         fuentes=[F("sj62", 111, r"Dynamic Cold Load Pickup", "SIPROTEC 4: Dynamic Cold Load Pickup."),
                  F("sj82", 475, r"Cold-Load Pickup Detection", "SIPROTEC 5: Cold-Load Pickup Detection.")]),
    dict(id="ffm", termino="Fuse Failure Monitor (FFM, falla de fusible del TP)", estado="confirmado",
         d4="Supervisión de valores de medida: 5301 / 8403 y sus umbrales (5302, 5303, 5307, 8422A…8426A, 2911A); 5310 bloquea protecciones.",
         significado="Detecta que se perdió la tensión del TP (fusible) para no disparar en falso las funciones de tensión.",
         d5="Función «Measuring-voltage failure detection» (en el punto de medida de tensión / grupo de funciones) y, en las funciones de tensión, su bloqueo por falla de tensión de medida.",
         revisar=["Si el FFM estaba ON, existe «Measuring-voltage failure detection».",
                  "Las funciones que bloqueaba (5310) tienen el bloqueo por falla de tensión activado."],
         direcciones=r"^(53\d\d|84[02]\d|2911)$",
         fuentes=[F("sj62", 180, r"Measurement Supervision", "SIPROTEC 4: supervisión de valores de medida (incluye FFM)."),
                  F("sj82", 1938, r"Measuring-voltage failure detection", "SIPROTEC 5: Measuring-voltage failure detection.")]),
    dict(id="simetria", termino="Supervisión de simetría de corrientes y tensiones", estado="confirmado",
         d4="Supervisión de valores de medida: Symmetry I / V (81xx; en 7UT 8133A, 8143A, 8153A por punto de medida).",
         significado="Avisa si las tres fases están muy desequilibradas por un problema de medida (cable, TC).",
         d5="En cada punto de medida: «Supv. balan. I» / «Supv. balan. V» (Current-/Voltage-balance supervision) con su umbral y retardo.",
         revisar=["Mode, umbral y retardo de la supervisión de cada punto de medida."],
         direcciones=r"^81\d\d$",
         fuentes=[F("sj82", 1972, r"Current-balance supervision", "SIPROTEC 5: Current-balance supervision.")]),
    dict(id="polo-abierto", termino="Umbral de corriente de interruptor abierto (0212, 1111–1122)", estado="confirmado",
         d4="Datos de la planta 1 / 2: «BkrClosed I MIN» o «Pole Open Current Threshold».",
         significado="Por debajo de esta corriente el relé considera que el interruptor (o el polo) está abierto.",
         d5="Grupo Interruptor → «Current thresh. CB open».",
         revisar=["«Current thresh. CB open» tiene el mismo valor (en la misma base)."],
         direcciones=r"^(0212|11[12]\d)$",
         fuentes=[F("sj62", 45, r"BkrClosed I MIN", "SIPROTEC 4: umbral de corriente de interruptor cerrado."),
                  F("sj82", 438, r"Current thresh\. CB open", "SIPROTEC 5: Current threshold Circuit Breaker Open.")]),
    dict(id="direccional", termino="Sobreintensidad direccional 67 / 67N", estado="confirmado",
         d4="Capacidad de función 0115 / 0116 y sus cuadros (15xx, 16xx).",
         significado="Sobreintensidad que dispara solo si la falla está hacia adelante (o atrás).",
         d5="Funciones aparte «Directional overcurrent protection, phases / ground», que se agregan desde la biblioteca al grupo de funciones.",
         revisar=["Si 0115/0116 estaban habilitadas, las funciones direccionales existen en DIGSI 5 con el mismo sentido y ángulo."],
         direcciones=r"^(011[56]|1[56]\d\d)$",
         fuentes=[F("sj82", 693, r"Directional overcurrent protection, phases", "SIPROTEC 5: sobreintensidad direccional de fases.")]),
    dict(id="51v", termino="Influencia de la tensión en la sobreintensidad (1223, 1224)", estado="confirmado",
         d4="Grupo A → Sobreintensidad: «U< Threshold for Release Ip».",
         significado="La etapa de corriente solo actúa si además baja la tensión (51V).",
         d5="Función «Voltage-dependent overcurrent protection, phases».",
         revisar=["Si 1224 se usaba, existe la función dependiente de tensión con el mismo umbral."],
         direcciones=r"^122[34]$",
         fuentes=[F("sj82", 620, r"Voltage-dependent overcurrent protection", "SIPROTEC 5: sobreintensidad dependiente de tensión.")]),
    dict(id="etapa-activa", termino="Etapa activa «siempre» o «con 79» (1214A, 1216A, 1314A, 1316A)", estado="deducido",
         d4="Grupo A → Sobreintensidad (adicionales): «I>> active», «I>>> active»: Always / with 79 active.",
         significado="Si la etapa funciona siempre o solo cuando el reenganche (79) está listo.",
         d5="En cada etapa, los «dynamic settings» del reenganche: «Effect. by AR off/n.ready» y «Effected by AR cycle 1…» con «Stage blocked».",
         revisar=["Si en DIGSI 4 la etapa era «with 79 active», en DIGSI 5 la etapa está bloqueada cuando el AR está off / no listo.",
                  "Si era «Always», los dynamic settings del AR están en no."],
         direcciones=r"^(1214|1216|1314|1316)$",
         fuentes=[F("sj62", 57, r"automatic reclosing function", "SIPROTEC 4: las etapas se pueden bloquear o acelerar según el 79."),
                  F("sj82", 586, r"Effect\. by AR off/n\.ready", "SIPROTEC 5: dynamic settings del reenganche en cada etapa.")]),
    dict(id="metodo-medida", termino="Magnitud medida de la etapa (1219A, 1220A, 1319A–1322A «measurement of»)", estado="confirmado",
         d4="Grupo A → Sobreintensidad (adicionales): «I>> measurement of»: Fundamental / True RMS / Instantaneous.",
         significado="Si la etapa mira solo la onda fundamental (50 Hz) o el valor eficaz con armónicos.",
         d5="En cada etapa: «Method of measurement» (fundamental comp. / RMS value).",
         revisar=["Mismo método en cada etapa. «Instantaneous» de DIGSI 4 no tiene igual: anótalo y decide con el estudio."],
         direcciones=r"^(12(19|20|21|22)|13(19|20|21|22))$",
         fuentes=[F("sj82", 591, r"Method of measurement", "SIPROTEC 5: método de medida de la etapa.")]),
    dict(id="retardo-reposicion", termino="Retardo de reposición de etapas de tiempo definido (1215A, 1315A)", estado="confirmado",
         d4="Grupo A → Sobreintensidad (adicionales): «Dropout Time Delay DMT».",
         significado="Cuánto espera la etapa antes de reponerse; útil con fallas intermitentes o para coordinar con relés electromecánicos.",
         d5="En cada etapa Definite-T: «Dropout delay».",
         revisar=["Mismo valor en cada etapa de tiempo definido."],
         direcciones=r"^(1215|1315)$",
         fuentes=[F("sj62", 57, r"stabilized by setting the dropout times", "SIPROTEC 4: retardo de reposición de las etapas."),
                  F("sj82", 586, r"Dropout delay", "SIPROTEC 5: Dropout delay de la etapa.")]),
    dict(id="tcs", termino="Supervisión del circuito de disparo (0182)", estado="confirmado",
         d4="Capacidad de función 0182 y su cuadro (8201…).",
         significado="Vigila que la bobina de disparo del interruptor esté conectada.",
         d5="Función «Trip-circuit supervision» en el grupo Interruptor, con 1 o 2 entradas binarias.",
         revisar=["Existe la supervisión y usa las mismas entradas binarias (1 o 2) que el plano."],
         direcciones=r"^(0182|82\d\d)$",
         fuentes=[F("sj82", 1982, r"Trip-Circuit Supervision with 2 Binary Inputs", "SIPROTEC 5: supervisión del circuito de disparo.")]),
    dict(id="desgaste", termino="Desgaste del interruptor (0172, 0260–0267)", estado="deducido",
         d4="Capacidad de función 0172 y Datos de la planta 1 (Ir-52, ciclos a Ir…).",
         significado="Cuenta cuánto se desgastan los contactos del interruptor con cada apertura.",
         d5="«Circuit-breaker monitoring» (funciones de monitoreo del interruptor).",
         revisar=["Si 0172 estaba habilitado, existe el monitoreo del interruptor con los mismos datos del interruptor."],
         direcciones=r"^(0172|026\d)$",
         fuentes=[F("sj82", 2060, r"Circuit-breaker monitoring", "SIPROTEC 5: monitoreo del interruptor.")]),
    dict(id="falla-interruptor", termino="Falla de interruptor 50BF (0170, 7001–7004)", estado="confirmado",
         d4="Capacidad de función 0170 y cuadro 70xx; 7004 decide si se usan los contactos auxiliares del interruptor.",
         significado="Si el interruptor no abre tras el disparo, dispara los interruptores vecinos.",
         d5="Función «Circuit-breaker failure protection» en el grupo Interruptor: criterio de flujo de corriente o de contacto auxiliar.",
         revisar=["Existe 50BF con el mismo retardo.", "El criterio de contacto auxiliar coincide con 7004."],
         direcciones=r"^(0170|700\d)$",
         fuentes=[F("sj82", 1240, r"circuit-breaker auxiliary contact criterion", "SIPROTEC 5: criterios de la falla de interruptor.")]),
    dict(id="frecuencia", termino="Frecuencia nominal (0214)", estado="confirmado",
         d4="Datos de la planta 1 → 0214 Rated Frequency.", significado="50 o 60 Hz.",
         d5="Ajustes del equipo → «Rated frequency».", revisar=["Mismo valor (50 Hz)."],
         direcciones=r"^0214$",
         fuentes=[F("sj82", 260, r"Parameter: Rated frequency", "SIPROTEC 5: frecuencia nominal en los ajustes del equipo.")]),
    dict(id="display", termino="Pantalla y avisos espontáneos (0610, 0611, 0640, 0202 en 7UT)", estado="confirmado",
         d4="Datos generales del equipo: LED/LCD con arranque o disparo (0610), avisos espontáneos (0611), imagen de inicio (0640).",
         significado="Qué muestra el display del relé al ocurrir una falla y en reposo.",
         d5="Ajustes del equipo → «Fault-display» (con arranque / con disparo). Las pantallas se arman en el editor «Display pages».",
         revisar=["«Fault-display» equivale a 0610/0611.", "La página de inicio del display muestra lo mismo que la imagen de 0640 (si importa)."],
         direcciones=r"^(061[01]|0640|0202)$", seccion=r"^Device$",
         fuentes=[F("sj82", 261, r"Parameter: Fault-display", "SIPROTEC 5: Fault-display."),
                  F("digsi5", 1035, r"Display pages", "DIGSI 5: editor de páginas de display.")]),
    dict(id="fondo-escala", termino="Fondo de escala de medidas (1101, 1102)", estado="confirmado",
         d4="Datos generales de la planta 2: tensión y corriente de fondo de escala.",
         significado="Referencia para mostrar las medidas en %.",
         d5="La referencia de los valores en % es la corriente / tensión nominal del grupo de funciones («Rated current», «Rated voltage»).",
         revisar=["Las nominales del grupo de funciones coinciden con 1101/1102 (o se decidió otra referencia y se anotó)."],
         direcciones=r"^110[12]$",
         fuentes=[F("sj62", 51, r"referenced to full scale", "SIPROTEC 4: fondo de escala para valores referidos."),
                  F("sj82", 300, r"reference value for the measured values in percent", "SIPROTEC 5: la tensión nominal del grupo es la referencia de los %.")]),
    dict(id="signo-pq", termino="Signo de P y Q (1107/1108)", estado="confirmado",
         d4="Datos generales de la planta 2: P,Q operational measured values sign.",
         significado="Invierte el signo de potencias y energías si el TC está al revés respecto de la convención.",
         d5="Grupo de funciones → General → «P, Q sign».", revisar=["Mismo criterio (not reversed / reversed)."],
         direcciones=r"^110[78]$",
         fuentes=[F("sj82", 301, r"P, Q sign", "SIPROTEC 5: P, Q sign en el grupo de funciones.")]),
    dict(id="dos-fases", termino="Sobreintensidad con 2 fases (0250A)", estado="sin-equivalente",
         d4="Datos de la planta 1 → 0250A «50/51 2-ph prot».",
         significado="Con ON, la fase B se ignora en la sobreintensidad (se usa 0 A), para convivir con protecciones de 2 fases.",
         d5="No se encontró un ajuste igual. Si solo hay 2 TC, se elige en el punto de medida una conexión de 2 TC (por ejemplo «2ph, 2p. CT + …»). Si había 3 TC y 0250A = ON, el comportamiento hay que resolverlo con el estudio de protecciones.",
         revisar=["Si 0250A = OFF: no hay nada que revisar.", "Si 0250A = ON: queda anotado en el informe cómo se resolvió (conexión de TC o decisión del estudio)."],
         direcciones=r"^0250$",
         fuentes=[F("sj62", 45, r"50/51 2-ph prot", "SIPROTEC 4: con ON, la fase B no arranca."),
                  F("sj82", 547, r"2ph, 2p\. CT", "SIPROTEC 5: conexiones de TC con 2 transformadores de fase.")]),
    dict(id="medida-tierra", termino="Tierra medida o calculada (0613A)", estado="confirmado",
         d4="Datos de la planta 1 → 0613A: 50N/51N con Ignd medida o 3I0 calculada.",
         significado="Si la protección de tierra usa el TC de tierra o la suma de las 3 fases.",
         d5="Sobreintensidad de tierra → General → selección «IN measured» o «3I0 calculated» (solo con conexión de TC con IN).",
         revisar=["Misma elección; si DIGSI 5 no ofrece las dos, revisa la conexión del TC en el punto de medida."],
         direcciones=r"^0613$",
         fuentes=[F("sj82", 642, r"IN measured or 3I0 calculated", "SIPROTEC 5: selección de valor medido o calculado.")]),
    dict(id="memoria-termica", termino="Guardar la imagen térmica sin alimentación (0235A ATEX100)", estado="confirmado",
         d4="Datos de la planta 1 → 0235A ATEX100.", significado="Conserva el calentamiento calculado si se corta la alimentación auxiliar.",
         d5="Sobrecarga térmica → «Storage of thermal replica».", revisar=["Mismo valor (yes / no)."],
         direcciones=r"^0235$",
         fuentes=[F("sj62", 47, r"Storage of th\. Replicas", "SIPROTEC 4: 0235A."),
                  F("sj82", 1031, r"Parameter: Storage of thermal replica", "SIPROTEC 5: Storage of thermal replica.")]),
    dict(id="goose-ntp", termino="GOOSE-Stop y hora por red (7SJ80: 0700, 0660–0679)", estado="deducido",
         d4="Datos generales del equipo: 0700 GOOSE-Stop; direcciones IP del servidor NTP y cambio de hora de verano.",
         significado="Detiene la mensajería GOOSE de IEC 61850; sincroniza la hora del equipo.",
         d5="GOOSE Stop es una entrada binaria del equipo («>GOOSE Stop»), no un ajuste. La hora se configura en DIGSI 5 → comunicación / sincronización de hora (SNTP).",
         revisar=["Si 0700 = YES, la entrada >GOOSE Stop está enrutada a una entrada binaria.", "El servidor de hora (SNTP) es el mismo."],
         direcciones=r"^(0700|06[6-7]\d)$",
         fuentes=[F("sj80", 35, r"GOOSE-Stop", "SIPROTEC Compact 7SJ80: GOOSE-Stop."),
                  F("sj82", 266, r">GOOSE Stop", "SIPROTEC 5: >GOOSE Stop es una señal de entrada del equipo.")]),
    dict(id="perturbografia", termino="Criterio y alcance de la perturbografía (0401, 0402)", estado="deducido",
         d4="Perturbografía: 0401 (guardar con arranque / con disparo), 0402 (evento de falla o falla del sistema).",
         significado="Cuándo se guarda un registro y si cubre solo el evento o toda la falla.",
         d5="Registro → Registrador perturb. → «Storage» (always / with trip) y «Fault recording». El alcance de 0402 no tiene un ajuste con el mismo nombre.",
         revisar=["«Storage» equivale a 0401.", "Tiempos máx., previo y posterior iguales (ya están en el recorrido)."],
         direcciones=r"^040[12]$",
         fuentes=[F("sj62", 49, r"WAVEFORMTRIGGER", "SIPROTEC 4: criterio de guardado del registro."),
                  F("sj82", 135, r"Parameter: Storage", "SIPROTEC 5: Storage del registrador.")]),
    dict(id="resolucion-energia", termino="Resolución del contador de energía (8315)", estado="sin-equivalente",
         d4="Contador de energía → 8315 MeterResolution (Standard, ×10, ×100).",
         significado="Aumenta los decimales de los contadores de energía.",
         d5="No se encontró un ajuste equivalente. En SIPROTEC 5 la energía se configura en Ajustes del equipo (Energy restore interval / time).",
         revisar=["Si 8315 ≠ Standard, confirma con quien lee los contadores (SCADA) que la resolución de SIPROTEC 5 sirve."],
         direcciones=r"^8315$",
         fuentes=[F("sj62", 339, r"MeterResolution", "SIPROTEC 4: resolución del contador."),
                  F("sj82", 2032, r"Energy restore interval", "SIPROTEC 5: ajustes de energía del equipo.")]),
    dict(id="tp-monofasico", termino="Conexión de TP monofásico (0240)", estado="deducido",
         d4="Datos de la planta 1 → 0240 VT Connect. 1ph (NO, Van, Vab…).",
         significado="Si el equipo mide una sola tensión y cuál.",
         d5="Punto de medida de tensión monofásico (V-1ph) conectado al grupo de funciones, con su tipo de tensión.",
         revisar=["Si 0240 ≠ NO, existe el punto de medida V-1ph con la misma tensión."],
         direcciones=r"^0240$",
         fuentes=[F("sj62", 43, r"VT Connect\. 3ph", "SIPROTEC 4: conexión de los TP.")]),
    dict(id="cfc", termino="Lógica CFC", estado="confirmado",
         d4="Ventana del equipo → CFC (planos de función).",
         significado="Lógica propia: enclavamientos, avisos combinados, automatismos.",
         d5="CFC de DIGSI 5. Se puede portar parte desde DIGSI 4 (DIGSI 4 ≥ V4.83 y DIGSI 5 ≥ V6.00), pero las señales se vuelven a conectar a mano y hay que probarlo.",
         revisar=["Cada plano CFC de DIGSI 4 existe en DIGSI 5 con sus entradas y salidas conectadas.", "Se probó con inyección o simulación."],
         general=True,
         fuentes=[F("digsi5", 65, r"Meaning of CFC", "DIGSI 5: CFC y el paso desde DIGSI 4.")]),
]


class Pdfs:
    def __init__(self, carpeta: Path):
        texto = (RAIZ / "academia" / "manuales.js").read_text(encoding="utf-8")
        self.archivos = dict(re.findall(r'^\s+(\w+): \{titulo:.*?archivo:"([^"]+)"', texto, re.M))
        self.carpeta, self.docs = carpeta, {}

    def medir(self, f: dict) -> dict:
        clave = f["manual"]
        if clave not in self.docs:
            self.docs[clave] = pymupdf.open(self.carpeta / self.archivos[clave])
        doc = self.docs[clave]
        rx = re.compile(f["ancla"].replace(" ", r"\s+"), re.I)
        orden = sorted(range(doc.page_count), key=lambda i: abs(i + 1 - f["pagina"]))
        for i in orden:
            if abs(i + 1 - f["pagina"]) > 20:
                break
            texto = doc[i].get_text()
            m = rx.search(texto)
            if not m:
                continue
            p = doc[i]
            rects = p.search_for(m.group(0).split("\n")[0][:60])
            y = rects[0].y0 / p.rect.height if rects else 0.1
            y0 = round(max(0.0, y - 0.04), 3)
            extra = {"clave": f["clave"]} if f.get("clave") else {}
            return {**extra, "manual": clave, "pagina": i + 1, "caja": [0.04, y0, 0.92, round(min(0.3, 1 - y0), 3)],
                    "pie": f["pie"], "ancla": m.group(0)[:80]}
        raise SystemExit(f"No encontré «{f['ancla']}» cerca de la página {f['pagina']} de {clave}")


def por_perfil() -> dict:
    """Direcciones de cada equipo de referencia que caen en cada entrada (sin regla en el perfil)."""
    reglas = reglas_perfiles()
    salida = {}
    for clave, (ruta_csv, _, _) in PERFILES.items():
        s4 = load_csv_bytes(ruta_csv.read_bytes())
        cubiertas = {d.rstrip("A") for r in reglas[clave]["reglas"] for d in r[0]}
        salida[clave] = {}
        for e in ENTRADAS:
            filas = []
            for p in s4.params:
                base = p.address.rstrip("A")
                if base in cubiertas:
                    continue
                por_dir = e.get("direcciones") and re.match(e["direcciones"], base)
                por_sec = e.get("seccion") and re.search(e["seccion"], p.section or "")
                if por_dir or por_sec:
                    filas.append({"dir": p.address, "nombre": p.name, "seccion": p.section})
            if filas or e.get("general"):
                salida[clave][e["id"]] = filas
    return salida


def main(carpeta: Path):
    pdfs = Pdfs(carpeta)
    entradas = []
    for e in ENTRADAS:
        e = dict(e)
        e["fuentes"] = [pdfs.medir(f) for f in e["fuentes"]]
        entradas.append(e)
    datos = {"entradas": entradas, "porPerfil": por_perfil()}
    texto = ('"use strict";\n\n// Generado por academia/generar_equivalencias.py: conceptos de DIGSI 4 sin ajuste equivalente en DIGSI 5.\n'
             f"const equivalenciasD4D5 = {json.dumps(datos, ensure_ascii=False, indent=1)};\n")
    (RAIZ / "academia" / "equivalencias-d4-d5.js").write_text(texto, encoding="utf-8")
    for k, v in datos["porPerfil"].items():
        print(k, len(v), "conceptos,", sum(len(x) for x in v.values()), "direcciones")
    sin = [d for d in por_perfil_sin_concepto()]
    print("direcciones sin regla ni concepto:", len(sin))
    for x in sin[:40]:
        print("  ", x)


def por_perfil_sin_concepto():
    reglas = reglas_perfiles()
    for clave, (ruta_csv, _, _) in PERFILES.items():
        s4 = load_csv_bytes(ruta_csv.read_bytes())
        cubiertas = {d.rstrip("A") for r in reglas[clave]["reglas"] for d in r[0]}
        for p in s4.params:
            base = p.address.rstrip("A")
            if base in cubiertas:
                continue
            if not any((e.get("direcciones") and re.match(e["direcciones"], base)) or
                       (e.get("seccion") and re.search(e["seccion"], p.section or "")) for e in ENTRADAS):
                yield f"{clave}: {p.address} {p.name} [{p.section}]"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]))
