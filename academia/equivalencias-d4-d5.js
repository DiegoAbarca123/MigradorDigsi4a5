"use strict";

// Generado por academia/generar_equivalencias.py: conceptos de DIGSI 4 sin ajuste equivalente en DIGSI 5.
const equivalenciasD4D5 = {
 "entradas": [
  {
   "id": "capacidad",
   "termino": "Capacidad de función (Functional Scope / Device Configuration)",
   "estado": "confirmado",
   "d4": "Parámetros → Capacidad de función (direcciones 01xx). Cada función se marca «Enabled / Disabled» o se elige su tipo (Definite Time, TOC IEC…).",
   "significado": "Lista de qué funciones existen en el equipo. Una función «Disabled» desaparece de los grupos de parámetros.",
   "d5": "No hay lista de casillas. Al crear el equipo se elige una plantilla de aplicación, y las funciones se agregan o quitan arrastrándolas desde la biblioteca (Global DIGSI 5 library) al grupo de funciones. Cada función y etapa tiene además su parámetro Mode (on / off / test).",
   "revisar": [
    "Cada función «Enabled» en DIGSI 4 existe en DIGSI 5, dentro del grupo de funciones correcto.",
    "Las funciones «Disabled» no están en DIGSI 5, o están con Mode = off.",
    "Si DIGSI 4 elegía una curva (por ejemplo TOC IEC), en DIGSI 5 está la etapa Inverse-T con esa curva."
   ],
   "direcciones": "^01\\d\\d$",
   "seccion": "^Device Configuration",
   "fuentes": [
    {
     "manual": "sj62",
     "pagina": 32,
     "caja": [
      0.04,
      0.158,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 4: la capacidad de función decide qué funciones existen.",
     "ancla": "Functional Scope"
    },
    {
     "manual": "digsi5",
     "pagina": 65,
     "caja": [
      0.04,
      0.24,
      0.92,
      0.3
     ],
     "pie": "DIGSI 5: el alcance de funciones se arma con la plantilla y agregando o quitando funciones.",
     "ancla": "How do I set the Functional scope"
    }
   ]
  },
  {
   "id": "infinito",
   "termino": "Umbral en ∞ («oo») para anular una etapa",
   "estado": "confirmado",
   "d4": "En el valor del umbral de la etapa: se escribe ∞ (en el printout aparece «oo» o «∞»).",
   "significado": "La etapa existe pero nunca arranca: es la forma de SIPROTEC 4 de no usarla.",
   "d5": "No hay infinito en los umbrales. La etapa se apaga con su parámetro Mode = off (o no se agrega).",
   "revisar": [
    "Para cada umbral ∞ en DIGSI 4, la etapa de DIGSI 5 está con Mode = off o no existe.",
    "Ninguna etapa activa de DIGSI 5 quedó con un umbral «muy alto» como sustituto del ∞ sin decirlo."
   ],
   "general": true,
   "fuentes": [
    {
     "manual": "sj82",
     "pagina": 585,
     "caja": [
      0.04,
      0.227,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: cada etapa tiene Mode (off / on / test).",
     "ancla": "Definite-T 1:Mode"
    }
   ]
  },
  {
   "id": "adicionales",
   "termino": "Parámetros adicionales (direcciones terminadas en A)",
   "estado": "deducido",
   "d4": "En el cuadro de la función, casilla «Mostrar parámetros adicionales» (Additional Settings). Son las direcciones con A al final, por ejemplo 1213A.",
   "significado": "Ajustes de detalle que DIGSI 4 esconde por defecto y que solo se cambian desde DIGSI.",
   "d5": "No existe esa casilla: el editor de la función muestra sus ajustes. Algunos aparecen solo cuando otro ajuste los habilita (por ejemplo, al poner la etapa en on). Para tener a mano los que importan existe el editor «Favorite settings».",
   "revisar": [
    "Abriste «Mostrar parámetros adicionales» en DIGSI 4 antes de comparar.",
    "Si un ajuste no aparece en DIGSI 5, revisa si depende de otro (Mode, tipo de curva, método…)."
   ],
   "general": true,
   "fuentes": [
    {
     "manual": "sj62",
     "pagina": 38,
     "caja": [
      0.04,
      0.553,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 4: las direcciones con A solo se cambian en DIGSI, en Additional Settings.",
     "ancla": "appended “A” can only be changed with DIGSI"
    },
    {
     "manual": "digsi5",
     "pagina": 343,
     "caja": [
      0.04,
      0.076,
      0.92,
      0.3
     ],
     "pie": "DIGSI 5: «Favorite settings» junta hasta 200 ajustes en un solo editor.",
     "ancla": "Overview of Favorite Settings"
    }
   ]
  },
  {
   "id": "grupos",
   "termino": "Grupos de parámetros A, B, C, D y su cambio",
   "estado": "confirmado",
   "d4": "Capacidad de función 0103 «Grp Chge OPTION» y, en Datos generales, 0302 (grupo activo). Los ajustes están en «Grupo de parámetros A…D».",
   "significado": "Juegos de ajustes alternativos; solo uno está activo.",
   "d5": "Ajustes del equipo → «Number of settings groups» (hasta 8) y «Active settings group» (Settings-group switching). En el editor cada grupo es una columna: 1, 2, 3…",
   "revisar": [
    "El número de grupos de DIGSI 5 coincide con los grupos usados en DIGSI 4.",
    "El grupo activo es el equivalente (A → 1, B → 2…).",
    "Si el cambio era por entrada binaria, la señal está enrutada en DIGSI 5."
   ],
   "direcciones": "^(0103|0302)$",
   "general": true,
   "fuentes": [
    {
     "manual": "sj62",
     "pagina": 50,
     "caja": [
      0.04,
      0.553,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 4: sin cambio de grupo, actúa el grupo A.",
     "ancla": "Group A is the default"
    },
    {
     "manual": "sj82",
     "pagina": 268,
     "caja": [
      0.04,
      0.333,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: hasta 8 grupos; para cambiar de grupo debe haber más de 1.",
     "ancla": "Number of settings groups"
    }
   ]
  },
  {
   "id": "puntos-medida",
   "termino": "Puntos de medida, lados y asignación de TC (7UT: 0211–0252)",
   "estado": "confirmado",
   "d4": "Datos de la planta 1: número de puntos de medida y de lados (0211, 0212, 0213), asignación de cada punto a un lado (0220…), uso de los TC auxiliares IX1/IX2 (0251, 0252).",
   "significado": "Le dicen al relé qué TC mide qué lado del transformador y para qué se usa cada entrada auxiliar.",
   "d5": "No son ajustes: se dibujan. En el editor «Measuring-points routing» se une cada punto de medida con sus bornes, y luego cada punto de medida se conecta al grupo de funciones (Lado 1, Lado 2, Neutro…).",
   "revisar": [
    "Hay tantos puntos de medida de corriente como puntos de medida en DIGSI 4.",
    "Cada punto está conectado al lado correcto (compara con 0220 y el unifilar).",
    "La entrada que en DIGSI 4 era IX1/IX2 está conectada al punto de medida 1-fase y al grupo de funciones que corresponde (neutro, tanque…)."
   ],
   "direcciones": "^(021[1-3]|022\\d|025[12])$",
   "fuentes": [
    {
     "manual": "ut6",
     "pagina": 40,
     "caja": [
      0.04,
      0.453,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 4 7UT6x: topología del objeto protegido (puntos de medida y lados).",
     "ancla": "Topology of the Protected Object"
    },
    {
     "manual": "digsi5",
     "pagina": 333,
     "caja": [
      0.04,
      0.088,
      0.92,
      0.3
     ],
     "pie": "DIGSI 5: editor Measuring-points routing.",
     "ancla": "Opening the Measuring-Point Routing"
    }
   ]
  },
  {
   "id": "objeto",
   "termino": "Objeto protegido (7UT 0105)",
   "estado": "deducido",
   "d4": "Capacidad de función, 0105 «Protection Object»: transformador trifásico, autotransformador, generador/motor, barras…",
   "significado": "Define cómo calcula la diferencial (qué corrientes compara y cómo las ajusta).",
   "d5": "Se decide al elegir la plantilla de aplicación y los grupos de funciones (por ejemplo, «Transformer side» + «Transformer diff.»). No es un ajuste.",
   "revisar": [
    "El tipo de grupo de funciones de DIGSI 5 corresponde al objeto de 0105 (un transformador no quedó armado como motor o como línea)."
   ],
   "direcciones": "^0105$",
   "fuentes": [
    {
     "manual": "ut6",
     "pagina": 30,
     "caja": [
      0.04,
      0.467,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 4 7UT6x: capacidad de función, incluido el objeto protegido.",
     "ancla": "Functional Scope"
    },
    {
     "manual": "digsi5",
     "pagina": 65,
     "caja": [
      0.04,
      0.303,
      0.92,
      0.3
     ],
     "pie": "DIGSI 5: la plantilla de aplicación fija el alcance básico del equipo.",
     "ancla": "application template"
    }
   ]
  },
  {
   "id": "pendientes-87",
   "termino": "Característica de la diferencial 7UT (1241A–1244A, pendientes y puntos base)",
   "estado": "confirmado",
   "d4": "Grupo de parámetros A → Protección diferencial (parámetros adicionales): pendiente 1 y 2 y sus puntos base.",
   "significado": "Forma de la curva de disparo de la diferencial: cuánto se estabiliza con corriente pasante alta.",
   "d5": "Transf. Dif. → 87T → I-DIFF: «Slope 1», «Slope 2» y los puntos de intersección. El manual del 7UT8x advierte que el método de estabilización cambió respecto del 7UT6x: los valores NO se copian.",
   "revisar": [
    "Los valores de pendiente de DIGSI 5 vienen del estudio de protecciones o de la recomendación del manual SIPROTEC 5, no copiados de 1241A–1244A.",
    "Queda anotado en el informe que la característica se recalculó."
   ],
   "direcciones": "^124\\d$",
   "herramienta": [
    "#diferencial",
    "Calcular los valores de DIGSI 5"
   ],
   "fuentes": [
    {
     "clave": "pendiente1",
     "manual": "ut8",
     "pagina": 722,
     "caja": [
      0.04,
      0.304,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5 7UT8x: «el procedimiento de estabilización cambió respecto de 7UT6x… no adopte el valor». Pendiente 1 = 2 · 1,2 · rango del cambiador, mínimo 0,3.",
     "ancla": "Parameter: Slope 1"
    },
    {
     "clave": "umbral",
     "manual": "ut8",
     "pagina": 721,
     "caja": [
      0.04,
      0.554,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5 7UT8x: umbral 0,2 I/IrObj; 0,3 con TC muy distintos de la nominal, varios puntos de medida o cargas con constantes de tiempo grandes; más la corrección del cambiador si no se sigue su posición.",
     "ancla": "Stage I-DIFF Setting the Characteristic"
    },
    {
     "clave": "puntos",
     "manual": "ut8",
     "pagina": 723,
     "caja": [
      0.04,
      0.041,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5 7UT8x: Intersection 1 = 0,67; Intersection 2 = 2,5; Pendiente 2 al menos el doble de la pendiente 1 (0,7).",
     "ancla": "Parameter: Intersection 1 Irest"
    },
    {
     "clave": "estab5",
     "manual": "ut8",
     "pagina": 687,
     "caja": [
      0.04,
      0.465,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: la corriente de estabilización es la del punto de medida con la mayor corriente.",
     "ancla": "largest are used as restraint current"
    },
    {
     "clave": "estab4",
     "manual": "ut6",
     "pagina": 119,
     "caja": [
      0.04,
      0.258,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 4 7UT6x: la corriente de estabilización es la suma aritmética, es decir, el doble de la corriente pasante.",
     "ancla": "arithmetical sum of the currents"
    }
   ]
  },
  {
   "id": "matriz",
   "termino": "Matriz de configuración (Masking I/O)",
   "estado": "confirmado",
   "d4": "Ventana del equipo → Configuración (matriz): filas = señales, columnas = entradas binarias, salidas, LED, CFC, display, buffer.",
   "significado": "Qué señal sale por qué relé, qué LED se enciende y qué entrada activa qué función.",
   "d5": "Editor «Information routing» del equipo. Las columnas de CFC y display ya no se enrutan: todo lo de la matriz está disponible en CFC y en las páginas de display.",
   "revisar": [
    "Cada salida de disparo y cada LED de DIGSI 4 tiene su enrutamiento en DIGSI 5.",
    "Las entradas binarias activan las mismas funciones (bloqueos, cierre manual, cambio de grupo, >GOOSE Stop…).",
    "Se comparó contra el plano de bornes, no solo contra el archivo."
   ],
   "general": true,
   "fuentes": [
    {
     "manual": "sj62",
     "pagina": 36,
     "caja": [
      0.04,
      0.742,
      0.92,
      0.258
     ],
     "pie": "SIPROTEC 4: datos generales del equipo (los LED y la matriz se revisan en la configuración).",
     "ancla": "Device, General Settings"
    },
    {
     "manual": "digsi5",
     "pagina": 65,
     "caja": [
      0.04,
      0.513,
      0.92,
      0.3
     ],
     "pie": "DIGSI 5: ya no se enruta a CFC ni al display; todo está disponible.",
     "ancla": "Why Can I Not Route to CFC"
    }
   ]
  },
  {
   "id": "flx",
   "termino": "Funciones flexibles (Flx 01…20)",
   "estado": "deducido",
   "d4": "Capacidad de función → Flexible Functions; cada Flx tiene su cuadro con magnitud medida (I, V, P, f, df/dt…), umbral y tiempos.",
   "significado": "Protecciones «a medida»: el usuario elige la magnitud y arma una etapa simple.",
   "d5": "No hay «función flexible» genérica: se usa la función específica de esa magnitud (por ejemplo df/dt → «Rate of frequency change protection», potencia → protección de potencia) o se arma en CFC.",
   "revisar": [
    "Para cada Flx usada, anota qué magnitud medía (Selection of Measured Quantity) y busca la función SIPROTEC 5 de esa magnitud.",
    "Umbral, retardo y sentido (subida / bajada) iguales.",
    "Si no existe función equivalente, la lógica está en CFC y se probó."
   ],
   "seccion": "^Flx",
   "fuentes": [
    {
     "manual": "sj62",
     "pagina": 270,
     "caja": [
      0.04,
      0.041,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 4: funciones flexibles.",
     "ancla": "Flexible Protection Functions"
    },
    {
     "manual": "sj82",
     "pagina": 1177,
     "caja": [
      0.04,
      0.041,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: ejemplo de función específica (df/dt) que reemplaza una Flx de frecuencia.",
     "ancla": "Rate of frequency change protection"
    }
   ]
  },
  {
   "id": "cierre-manual",
   "termino": "Modo de cierre manual (Manual Close Mode: 1213A, 1313A, 2008A, 2408A)",
   "estado": "deducido",
   "d4": "Grupo A → Sobreintensidad (parámetros adicionales): qué etapa dispara sin retardo cuando se cierra el interruptor a mano sobre una falla.",
   "significado": "Al cerrar sobre una falla, la protección dispara al instante en vez de esperar el retardo.",
   "d5": "Dos piezas: «Detection manual closure» en el grupo Interruptor (detecta el cierre manual) y la función «Instantaneous tripping at switch onto fault», cuya etapa se conecta al arranque de la etapa de sobreintensidad que debe disparar al instante.",
   "revisar": [
    "Si DIGSI 4 tenía 1213A/1313A distinto de «Inactive», en DIGSI 5 existe «Instantaneous tripping at switch onto fault» conectada a la etapa equivalente (I>> → Definite-T 2, etc.).",
    "La entrada binaria de cierre manual (o el contacto del interruptor) está enrutada a «Manual close»."
   ],
   "direcciones": "^(1213|1313|2008|2408)$",
   "fuentes": [
    {
     "manual": "sj62",
     "pagina": 57,
     "caja": [
      0.04,
      0.391,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 4: con cierre manual se salta el retardo de la etapa.",
     "ancla": "Manual Close signal is an exception"
    },
    {
     "manual": "sj82",
     "pagina": 837,
     "caja": [
      0.04,
      0.041,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: disparo instantáneo al cerrar sobre falla, conectado al arranque de otra etapa.",
     "ancla": "Instantaneous tripping at switch onto fault"
    },
    {
     "manual": "sj82",
     "pagina": 454,
     "caja": [
      0.04,
      0.42,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: detección de cierre manual en el grupo Interruptor.",
     "ancla": "Action time"
    }
   ]
  },
  {
   "id": "inrush",
   "termino": "Bloqueo por corriente de energización (Inrush, 2.º armónico)",
   "estado": "confirmado",
   "d4": "Capacidad de función 0122 y, en cada sobreintensidad, «InRush Restrained» (2002, 2402) y el % de 2.º armónico (2041, 2441) y corriente máxima (2042, 2442).",
   "significado": "Evita disparos al energizar un transformador, cuando aparece corriente alta con mucho 2.º armónico.",
   "d5": "Función «Inrush-current detection» (con su % de 2.º armónico y corriente máxima) y, en cada etapa, el ajuste «Blk. w. inrush curr. detect.» = yes.",
   "revisar": [
    "Existe «Inrush-current detection» con el mismo % de 2.º armónico y la misma corriente máxima.",
    "Las etapas que en DIGSI 4 estaban con InRush Restrained = ON tienen «Blk. w. inrush curr. detect.» = yes."
   ],
   "direcciones": "^(0122|2002|2402|204[12]|244[12])$",
   "fuentes": [
    {
     "manual": "sj62",
     "pagina": 69,
     "caja": [
      0.04,
      0.041,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 4: bloqueo por inrush.",
     "ancla": "Inrush Restraint"
    },
    {
     "manual": "sj82",
     "pagina": 799,
     "caja": [
      0.04,
      0.041,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: función Inrush-current detection.",
     "ancla": "Inrush-current detection"
    }
   ]
  },
  {
   "id": "cold-load",
   "termino": "Cold Load Pickup (arranque en frío)",
   "estado": "confirmado",
   "d4": "Capacidad de función 0117 y su cuadro (17xx): umbrales más altos durante un tiempo tras un corte largo.",
   "significado": "Tras un corte largo, la carga arranca con corriente alta; se suben los umbrales un rato para no disparar.",
   "d5": "Función «Cold-Load Pickup Detection» en el grupo Interruptor y, en cada etapa, los «dynamic settings» (Dyn.s: Cold load PU) con sus umbrales y retardos.",
   "revisar": [
    "Si 0117 = Enabled, existe «Cold-Load Pickup Detection» con los mismos tiempos.",
    "Las etapas tienen activado el dynamic setting de cold load con los umbrales del cuadro 17xx."
   ],
   "direcciones": "^(0117|17\\d\\d)$",
   "fuentes": [
    {
     "manual": "sj62",
     "pagina": 111,
     "caja": [
      0.04,
      0.041,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 4: Dynamic Cold Load Pickup.",
     "ancla": "Dynamic Cold Load Pickup"
    },
    {
     "manual": "sj82",
     "pagina": 475,
     "caja": [
      0.04,
      0.183,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: Cold-Load Pickup Detection.",
     "ancla": "Cold-Load Pickup Detection"
    }
   ]
  },
  {
   "id": "ffm",
   "termino": "Fuse Failure Monitor (FFM, falla de fusible del TP)",
   "estado": "confirmado",
   "d4": "Supervisión de valores de medida: 5301 / 8403 y sus umbrales (5302, 5303, 5307, 8422A…8426A, 2911A); 5310 bloquea protecciones.",
   "significado": "Detecta que se perdió la tensión del TP (fusible) para no disparar en falso las funciones de tensión.",
   "d5": "Función «Measuring-voltage failure detection» (en el punto de medida de tensión / grupo de funciones) y, en las funciones de tensión, su bloqueo por falla de tensión de medida.",
   "revisar": [
    "Si el FFM estaba ON, existe «Measuring-voltage failure detection».",
    "Las funciones que bloqueaba (5310) tienen el bloqueo por falla de tensión activado."
   ],
   "direcciones": "^(53\\d\\d|84[02]\\d|2911)$",
   "fuentes": [
    {
     "manual": "sj62",
     "pagina": 180,
     "caja": [
      0.04,
      0.144,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 4: supervisión de valores de medida (incluye FFM).",
     "ancla": "Measurement Supervision"
    },
    {
     "manual": "sj82",
     "pagina": 1938,
     "caja": [
      0.04,
      0.608,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: Measuring-voltage failure detection.",
     "ancla": "Measuring-voltage failure detection"
    }
   ]
  },
  {
   "id": "simetria",
   "termino": "Supervisión de simetría de corrientes y tensiones",
   "estado": "confirmado",
   "d4": "Supervisión de valores de medida: Symmetry I / V (81xx; en 7UT 8133A, 8143A, 8153A por punto de medida).",
   "significado": "Avisa si las tres fases están muy desequilibradas por un problema de medida (cable, TC).",
   "d5": "En cada punto de medida: «Supv. balan. I» / «Supv. balan. V» (Current-/Voltage-balance supervision) con su umbral y retardo.",
   "revisar": [
    "Mode, umbral y retardo de la supervisión de cada punto de medida."
   ],
   "direcciones": "^81\\d\\d$",
   "fuentes": [
    {
     "manual": "sj82",
     "pagina": 1972,
     "caja": [
      0.04,
      0.564,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: Current-balance supervision.",
     "ancla": "Current-balance supervision"
    }
   ]
  },
  {
   "id": "polo-abierto",
   "termino": "Umbral de corriente de interruptor abierto (0212, 1111–1122)",
   "estado": "confirmado",
   "d4": "Datos de la planta 1 / 2: «BkrClosed I MIN» o «Pole Open Current Threshold».",
   "significado": "Por debajo de esta corriente el relé considera que el interruptor (o el polo) está abierto.",
   "d5": "Grupo Interruptor → «Current thresh. CB open».",
   "revisar": [
    "«Current thresh. CB open» tiene el mismo valor (en la misma base)."
   ],
   "direcciones": "^(0212|11[12]\\d)$",
   "fuentes": [
    {
     "manual": "sj62",
     "pagina": 45,
     "caja": [
      0.04,
      0.426,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 4: umbral de corriente de interruptor cerrado.",
     "ancla": "BkrClosed I MIN"
    },
    {
     "manual": "sj82",
     "pagina": 438,
     "caja": [
      0.04,
      0.503,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: Current threshold Circuit Breaker Open.",
     "ancla": "Current thresh. CB open"
    }
   ]
  },
  {
   "id": "direccional",
   "termino": "Sobreintensidad direccional 67 / 67N",
   "estado": "confirmado",
   "d4": "Capacidad de función 0115 / 0116 y sus cuadros (15xx, 16xx).",
   "significado": "Sobreintensidad que dispara solo si la falla está hacia adelante (o atrás).",
   "d5": "Funciones aparte «Directional overcurrent protection, phases / ground», que se agregan desde la biblioteca al grupo de funciones.",
   "revisar": [
    "Si 0115/0116 estaban habilitadas, las funciones direccionales existen en DIGSI 5 con el mismo sentido y ángulo."
   ],
   "direcciones": "^(011[56]|1[56]\\d\\d)$",
   "fuentes": [
    {
     "manual": "sj82",
     "pagina": 693,
     "caja": [
      0.04,
      0.041,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: sobreintensidad direccional de fases.",
     "ancla": "Directional overcurrent protection, phases"
    }
   ]
  },
  {
   "id": "51v",
   "termino": "Influencia de la tensión en la sobreintensidad (1223, 1224)",
   "estado": "confirmado",
   "d4": "Grupo A → Sobreintensidad: «U< Threshold for Release Ip».",
   "significado": "La etapa de corriente solo actúa si además baja la tensión (51V).",
   "d5": "Función «Voltage-dependent overcurrent protection, phases».",
   "revisar": [
    "Si 1224 se usaba, existe la función dependiente de tensión con el mismo umbral."
   ],
   "direcciones": "^122[34]$",
   "fuentes": [
    {
     "manual": "sj82",
     "pagina": 620,
     "caja": [
      0.04,
      0.041,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: sobreintensidad dependiente de tensión.",
     "ancla": "Voltage-dependent overcurrent protection"
    }
   ]
  },
  {
   "id": "etapa-activa",
   "termino": "Etapa activa «siempre» o «con 79» (1214A, 1216A, 1314A, 1316A)",
   "estado": "deducido",
   "d4": "Grupo A → Sobreintensidad (adicionales): «I>> active», «I>>> active»: Always / with 79 active.",
   "significado": "Si la etapa funciona siempre o solo cuando el reenganche (79) está listo.",
   "d5": "En cada etapa, los «dynamic settings» del reenganche: «Effect. by AR off/n.ready» y «Effected by AR cycle 1…» con «Stage blocked».",
   "revisar": [
    "Si en DIGSI 4 la etapa era «with 79 active», en DIGSI 5 la etapa está bloqueada cuando el AR está off / no listo.",
    "Si era «Always», los dynamic settings del AR están en no."
   ],
   "direcciones": "^(1214|1216|1314|1316)$",
   "fuentes": [
    {
     "manual": "sj62",
     "pagina": 57,
     "caja": [
      0.04,
      0.363,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 4: las etapas se pueden bloquear o acelerar según el 79.",
     "ancla": "automatic reclosing function"
    },
    {
     "manual": "sj82",
     "pagina": 586,
     "caja": [
      0.04,
      0.332,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: dynamic settings del reenganche en cada etapa.",
     "ancla": "Effect. by AR\noff/n.ready"
    }
   ]
  },
  {
   "id": "metodo-medida",
   "termino": "Magnitud medida de la etapa (1219A, 1220A, 1319A–1322A «measurement of»)",
   "estado": "confirmado",
   "d4": "Grupo A → Sobreintensidad (adicionales): «I>> measurement of»: Fundamental / True RMS / Instantaneous.",
   "significado": "Si la etapa mira solo la onda fundamental (50 Hz) o el valor eficaz con armónicos.",
   "d5": "En cada etapa: «Method of measurement» (fundamental comp. / RMS value).",
   "revisar": [
    "Mismo método en cada etapa. «Instantaneous» de DIGSI 4 no tiene igual: anótalo y decide con el estudio."
   ],
   "direcciones": "^(12(19|20|21|22)|13(19|20|21|22))$",
   "fuentes": [
    {
     "manual": "sj82",
     "pagina": 592,
     "caja": [
      0.04,
      0.063,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: método de medida de la etapa.",
     "ancla": "method of measurement"
    }
   ]
  },
  {
   "id": "retardo-reposicion",
   "termino": "Retardo de reposición de etapas de tiempo definido (1215A, 1315A)",
   "estado": "confirmado",
   "d4": "Grupo A → Sobreintensidad (adicionales): «Dropout Time Delay DMT».",
   "significado": "Cuánto espera la etapa antes de reponerse; útil con fallas intermitentes o para coordinar con relés electromecánicos.",
   "d5": "En cada etapa Definite-T: «Dropout delay».",
   "revisar": [
    "Mismo valor en cada etapa de tiempo definido."
   ],
   "direcciones": "^(1215|1315)$",
   "fuentes": [
    {
     "manual": "sj62",
     "pagina": 57,
     "caja": [
      0.04,
      0.482,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 4: retardo de reposición de las etapas.",
     "ancla": "stabilized by setting the dropout times"
    },
    {
     "manual": "sj82",
     "pagina": 586,
     "caja": [
      0.04,
      0.165,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: Dropout delay de la etapa.",
     "ancla": "Dropout\ndelay"
    }
   ]
  },
  {
   "id": "tcs",
   "termino": "Supervisión del circuito de disparo (0182)",
   "estado": "confirmado",
   "d4": "Capacidad de función 0182 y su cuadro (8201…).",
   "significado": "Vigila que la bobina de disparo del interruptor esté conectada.",
   "d5": "Función «Trip-circuit supervision» en el grupo Interruptor, con 1 o 2 entradas binarias.",
   "revisar": [
    "Existe la supervisión y usa las mismas entradas binarias (1 o 2) que el plano."
   ],
   "direcciones": "^(0182|82\\d\\d)$",
   "fuentes": [
    {
     "manual": "sj82",
     "pagina": 1982,
     "caja": [
      0.04,
      0.558,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: supervisión del circuito de disparo.",
     "ancla": "Trip-Circuit Supervision with 2 Binary Inputs"
    }
   ]
  },
  {
   "id": "desgaste",
   "termino": "Desgaste del interruptor (0172, 0260–0267)",
   "estado": "deducido",
   "d4": "Capacidad de función 0172 y Datos de la planta 1 (Ir-52, ciclos a Ir…).",
   "significado": "Cuenta cuánto se desgastan los contactos del interruptor con cada apertura.",
   "d5": "«Circuit-breaker monitoring» (funciones de monitoreo del interruptor).",
   "revisar": [
    "Si 0172 estaba habilitado, existe el monitoreo del interruptor con los mismos datos del interruptor."
   ],
   "direcciones": "^(0172|026\\d)$",
   "fuentes": [
    {
     "manual": "sj82",
     "pagina": 2060,
     "caja": [
      0.04,
      0.041,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: monitoreo del interruptor.",
     "ancla": "Circuit-breaker monitoring"
    }
   ]
  },
  {
   "id": "falla-interruptor",
   "termino": "Falla de interruptor 50BF (0170, 7001–7004)",
   "estado": "confirmado",
   "d4": "Capacidad de función 0170 y cuadro 70xx; 7004 decide si se usan los contactos auxiliares del interruptor.",
   "significado": "Si el interruptor no abre tras el disparo, dispara los interruptores vecinos.",
   "d5": "Función «Circuit-breaker failure protection» en el grupo Interruptor: criterio de flujo de corriente o de contacto auxiliar.",
   "revisar": [
    "Existe 50BF con el mismo retardo.",
    "El criterio de contacto auxiliar coincide con 7004."
   ],
   "direcciones": "^(0170|700\\d)$",
   "fuentes": [
    {
     "manual": "sj82",
     "pagina": 1240,
     "caja": [
      0.04,
      0.469,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: criterios de la falla de interruptor.",
     "ancla": "circuit-breaker auxiliary contact\ncriterion"
    }
   ]
  },
  {
   "id": "frecuencia",
   "termino": "Frecuencia nominal (0214)",
   "estado": "confirmado",
   "d4": "Datos de la planta 1 → 0214 Rated Frequency.",
   "significado": "50 o 60 Hz.",
   "d5": "Ajustes del equipo → «Rated frequency».",
   "revisar": [
    "Mismo valor (50 Hz)."
   ],
   "direcciones": "^0214$",
   "fuentes": [
    {
     "manual": "sj82",
     "pagina": 260,
     "caja": [
      0.04,
      0.73,
      0.92,
      0.27
     ],
     "pie": "SIPROTEC 5: frecuencia nominal en los ajustes del equipo.",
     "ancla": "Parameter: Rated frequency"
    }
   ]
  },
  {
   "id": "display",
   "termino": "Pantalla y avisos espontáneos (0610, 0611, 0640, 0202 en 7UT)",
   "estado": "confirmado",
   "d4": "Datos generales del equipo: LED/LCD con arranque o disparo (0610), avisos espontáneos (0611), imagen de inicio (0640).",
   "significado": "Qué muestra el display del relé al ocurrir una falla y en reposo.",
   "d5": "Ajustes del equipo → «Fault-display» (con arranque / con disparo). Las pantallas se arman en el editor «Display pages».",
   "revisar": [
    "«Fault-display» equivale a 0610/0611.",
    "La página de inicio del display muestra lo mismo que la imagen de 0640 (si importa)."
   ],
   "direcciones": "^(061[01]|0640|0202)$",
   "seccion": "^Device$",
   "fuentes": [
    {
     "manual": "sj82",
     "pagina": 261,
     "caja": [
      0.04,
      0.353,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: Fault-display.",
     "ancla": "Parameter: Fault-display"
    },
    {
     "manual": "digsi5",
     "pagina": 1035,
     "caja": [
      0.04,
      0.041,
      0.92,
      0.3
     ],
     "pie": "DIGSI 5: editor de páginas de display.",
     "ancla": "Display pages"
    }
   ]
  },
  {
   "id": "fondo-escala",
   "termino": "Fondo de escala de medidas (1101, 1102)",
   "estado": "confirmado",
   "d4": "Datos generales de la planta 2: tensión y corriente de fondo de escala.",
   "significado": "Referencia para mostrar las medidas en %.",
   "d5": "La referencia de los valores en % es la corriente / tensión nominal del grupo de funciones («Rated current», «Rated voltage»).",
   "revisar": [
    "Las nominales del grupo de funciones coinciden con 1101/1102 (o se decidió otra referencia y se anotó)."
   ],
   "direcciones": "^110[12]$",
   "fuentes": [
    {
     "manual": "sj62",
     "pagina": 51,
     "caja": [
      0.04,
      0.576,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 4: fondo de escala para valores referidos.",
     "ancla": "referenced to full scale"
    },
    {
     "manual": "sj82",
     "pagina": 300,
     "caja": [
      0.04,
      0.668,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: la tensión nominal del grupo es la referencia de los %.",
     "ancla": "reference value for the measured values\nin percent"
    }
   ]
  },
  {
   "id": "signo-pq",
   "termino": "Signo de P y Q (1107/1108)",
   "estado": "confirmado",
   "d4": "Datos generales de la planta 2: P,Q operational measured values sign.",
   "significado": "Invierte el signo de potencias y energías si el TC está al revés respecto de la convención.",
   "d5": "Grupo de funciones → General → «P, Q sign».",
   "revisar": [
    "Mismo criterio (not reversed / reversed)."
   ],
   "direcciones": "^110[78]$",
   "fuentes": [
    {
     "manual": "sj82",
     "pagina": 301,
     "caja": [
      0.04,
      0.235,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: P, Q sign en el grupo de funciones.",
     "ancla": "P, Q sign"
    }
   ]
  },
  {
   "id": "dos-fases",
   "termino": "Sobreintensidad con 2 fases (0250A)",
   "estado": "sin-equivalente",
   "d4": "Datos de la planta 1 → 0250A «50/51 2-ph prot».",
   "significado": "Con ON, la fase B se ignora en la sobreintensidad (se usa 0 A), para convivir con protecciones de 2 fases.",
   "d5": "No se encontró un ajuste igual. Si solo hay 2 TC, se elige en el punto de medida una conexión de 2 TC (por ejemplo «2ph, 2p. CT + …»). Si había 3 TC y 0250A = ON, el comportamiento hay que resolverlo con el estudio de protecciones.",
   "revisar": [
    "Si 0250A = OFF: no hay nada que revisar.",
    "Si 0250A = ON: queda anotado en el informe cómo se resolvió (conexión de TC o decisión del estudio)."
   ],
   "direcciones": "^0250$",
   "fuentes": [
    {
     "manual": "sj62",
     "pagina": 45,
     "caja": [
      0.04,
      0.722,
      0.92,
      0.278
     ],
     "pie": "SIPROTEC 4: con ON, la fase B no arranca.",
     "ancla": "50/51 2-ph prot"
    },
    {
     "manual": "sj82",
     "pagina": 547,
     "caja": [
      0.04,
      0.043,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: conexiones de TC con 2 transformadores de fase.",
     "ancla": "2ph, 2p. CT"
    }
   ]
  },
  {
   "id": "medida-tierra",
   "termino": "Tierra medida o calculada (0613A)",
   "estado": "confirmado",
   "d4": "Datos de la planta 1 → 0613A: 50N/51N con Ignd medida o 3I0 calculada.",
   "significado": "Si la protección de tierra usa el TC de tierra o la suma de las 3 fases.",
   "d5": "Sobreintensidad de tierra → General → selección «IN measured» o «3I0 calculated» (solo con conexión de TC con IN).",
   "revisar": [
    "Misma elección; si DIGSI 5 no ofrece las dos, revisa la conexión del TC en el punto de medida."
   ],
   "direcciones": "^0613$",
   "fuentes": [
    {
     "manual": "sj82",
     "pagina": 642,
     "caja": [
      0.04,
      0.128,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: selección de valor medido o calculado.",
     "ancla": "IN measured or 3I0 calculated"
    }
   ]
  },
  {
   "id": "memoria-termica",
   "termino": "Guardar la imagen térmica sin alimentación (0235A ATEX100)",
   "estado": "confirmado",
   "d4": "Datos de la planta 1 → 0235A ATEX100.",
   "significado": "Conserva el calentamiento calculado si se corta la alimentación auxiliar.",
   "d5": "Sobrecarga térmica → «Storage of thermal replica».",
   "revisar": [
    "Mismo valor (yes / no)."
   ],
   "direcciones": "^0235$",
   "fuentes": [
    {
     "manual": "sj62",
     "pagina": 47,
     "caja": [
      0.04,
      0.126,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 4: 0235A.",
     "ancla": "Storage of th. Replicas"
    },
    {
     "manual": "sj82",
     "pagina": 1031,
     "caja": [
      0.04,
      0.247,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: Storage of thermal replica.",
     "ancla": "Parameter: Storage of thermal replica"
    }
   ]
  },
  {
   "id": "goose-ntp",
   "termino": "GOOSE-Stop y hora por red (7SJ80: 0700, 0660–0679)",
   "estado": "deducido",
   "d4": "Datos generales del equipo: 0700 GOOSE-Stop; direcciones IP del servidor NTP y cambio de hora de verano.",
   "significado": "Detiene la mensajería GOOSE de IEC 61850; sincroniza la hora del equipo.",
   "d5": "GOOSE Stop es una entrada binaria del equipo («>GOOSE Stop»), no un ajuste. La hora se configura en DIGSI 5 → comunicación / sincronización de hora (SNTP).",
   "revisar": [
    "Si 0700 = YES, la entrada >GOOSE Stop está enrutada a una entrada binaria.",
    "El servidor de hora (SNTP) es el mismo."
   ],
   "direcciones": "^(0700|06[6-7]\\d)$",
   "fuentes": [
    {
     "manual": "sj80",
     "pagina": 35,
     "caja": [
      0.04,
      0.356,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC Compact 7SJ80: GOOSE-Stop.",
     "ancla": "GOOSE-Stop"
    },
    {
     "manual": "sj82",
     "pagina": 266,
     "caja": [
      0.04,
      0.606,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: >GOOSE Stop es una señal de entrada del equipo.",
     "ancla": ">GOOSE Stop"
    }
   ]
  },
  {
   "id": "perturbografia",
   "termino": "Criterio y alcance de la perturbografía (0401, 0402)",
   "estado": "deducido",
   "d4": "Perturbografía: 0401 (guardar con arranque / con disparo), 0402 (evento de falla o falla del sistema).",
   "significado": "Cuándo se guarda un registro y si cubre solo el evento o toda la falla.",
   "d5": "Registro → Registrador perturb. → «Storage» (always / with trip) y «Fault recording». El alcance de 0402 no tiene un ajuste con el mismo nombre.",
   "revisar": [
    "«Storage» equivale a 0401.",
    "Tiempos máx., previo y posterior iguales (ya están en el recorrido)."
   ],
   "direcciones": "^040[12]$",
   "fuentes": [
    {
     "manual": "sj62",
     "pagina": 49,
     "caja": [
      0.04,
      0.252,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 4: criterio de guardado del registro.",
     "ancla": "WAVEFORMTRIGGER"
    },
    {
     "manual": "sj82",
     "pagina": 135,
     "caja": [
      0.04,
      0.041,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: Storage del registrador.",
     "ancla": "Parameter: Storage"
    }
   ]
  },
  {
   "id": "resolucion-energia",
   "termino": "Resolución del contador de energía (8315)",
   "estado": "sin-equivalente",
   "d4": "Contador de energía → 8315 MeterResolution (Standard, ×10, ×100).",
   "significado": "Aumenta los decimales de los contadores de energía.",
   "d5": "No se encontró un ajuste equivalente. En SIPROTEC 5 la energía se configura en Ajustes del equipo (Energy restore interval / time).",
   "revisar": [
    "Si 8315 ≠ Standard, confirma con quien lee los contadores (SCADA) que la resolución de SIPROTEC 5 sirve."
   ],
   "direcciones": "^8315$",
   "fuentes": [
    {
     "manual": "sj62",
     "pagina": 339,
     "caja": [
      0.04,
      0.47,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 4: resolución del contador.",
     "ancla": "MeterResolution"
    },
    {
     "manual": "sj82",
     "pagina": 2032,
     "caja": [
      0.04,
      0.309,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 5: ajustes de energía del equipo.",
     "ancla": "Energy restore interval"
    }
   ]
  },
  {
   "id": "tp-monofasico",
   "termino": "Conexión de TP monofásico (0240)",
   "estado": "deducido",
   "d4": "Datos de la planta 1 → 0240 VT Connect. 1ph (NO, Van, Vab…).",
   "significado": "Si el equipo mide una sola tensión y cuál.",
   "d5": "Punto de medida de tensión monofásico (V-1ph) conectado al grupo de funciones, con su tipo de tensión.",
   "revisar": [
    "Si 0240 ≠ NO, existe el punto de medida V-1ph con la misma tensión."
   ],
   "direcciones": "^0240$",
   "fuentes": [
    {
     "manual": "sj62",
     "pagina": 43,
     "caja": [
      0.04,
      0.553,
      0.92,
      0.3
     ],
     "pie": "SIPROTEC 4: conexión de los TP.",
     "ancla": "VT Connect. 3ph"
    }
   ]
  },
  {
   "id": "cfc",
   "termino": "Lógica CFC",
   "estado": "confirmado",
   "d4": "Ventana del equipo → CFC (planos de función).",
   "significado": "Lógica propia: enclavamientos, avisos combinados, automatismos.",
   "d5": "CFC de DIGSI 5. Se puede portar parte desde DIGSI 4 (DIGSI 4 ≥ V4.83 y DIGSI 5 ≥ V6.00), pero las señales se vuelven a conectar a mano y hay que probarlo.",
   "revisar": [
    "Cada plano CFC de DIGSI 4 existe en DIGSI 5 con sus entradas y salidas conectadas.",
    "Se probó con inyección o simulación."
   ],
   "general": true,
   "fuentes": [
    {
     "manual": "digsi5",
     "pagina": 65,
     "caja": [
      0.04,
      0.718,
      0.92,
      0.282
     ],
     "pie": "DIGSI 5: CFC y el paso desde DIGSI 4.",
     "ancla": "Meaning of CFC"
    }
   ]
  }
 ],
 "porPerfil": {
  "motor": {
   "capacidad": [
    {
     "dir": "0115",
     "nombre": "DMT / IDMT Directional Phase",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0116",
     "nombre": "DMT / IDMT Directional Earth",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0140",
     "nombre": "Unbalance Load (Negative Sequence)",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0170",
     "nombre": "Breaker Failure Protection",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0172",
     "nombre": "Circuit Breaker Wear Monitoring",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0182",
     "nombre": "Trip Circuit Supervision",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0190",
     "nombre": "External Temperature Input",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0191",
     "nombre": "Ext. Temperature Input Connection Type",
     "seccion": "Device Configuration"
    }
   ],
   "infinito": [],
   "adicionales": [],
   "grupos": [],
   "puntos-medida": [
    {
     "dir": "0211A",
     "nombre": "Maximum Close Command Duration",
     "seccion": "Power System Data 1"
    }
   ],
   "matriz": [],
   "flx": [
    {
     "dir": "Flx 01:Mode of Operation",
     "nombre": "Mode of Operation",
     "seccion": "Flx 01"
    },
    {
     "dir": "Flx 01A:Pickup Time Delay",
     "nombre": "Pickup Time Delay",
     "seccion": "Flx 01"
    },
    {
     "dir": "Flx 01A:Dropout Time Delay",
     "nombre": "Dropout Time Delay",
     "seccion": "Flx 01"
    }
   ],
   "cierre-manual": [
    {
     "dir": "1213A",
     "nombre": "Manual Close Mode",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1313A",
     "nombre": "Manual Close Mode",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    }
   ],
   "direccional": [
    {
     "dir": "0115",
     "nombre": "DMT / IDMT Directional Phase",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0116",
     "nombre": "DMT / IDMT Directional Earth",
     "seccion": "Device Configuration"
    }
   ],
   "51v": [
    {
     "dir": "1224",
     "nombre": "U< Threshold for Release Ip",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    }
   ],
   "tcs": [
    {
     "dir": "0182",
     "nombre": "Trip Circuit Supervision",
     "seccion": "Device Configuration"
    }
   ],
   "desgaste": [
    {
     "dir": "0172",
     "nombre": "Circuit Breaker Wear Monitoring",
     "seccion": "Device Configuration"
    }
   ],
   "falla-interruptor": [
    {
     "dir": "0170",
     "nombre": "Breaker Failure Protection",
     "seccion": "Device Configuration"
    }
   ],
   "display": [
    {
     "dir": "0640",
     "nombre": "Start image Default Display",
     "seccion": "Device"
    }
   ],
   "dos-fases": [
    {
     "dir": "0250A",
     "nombre": "Time Overcurrent with 2 phase prot.",
     "seccion": "Power System Data 1"
    }
   ],
   "perturbografia": [
    {
     "dir": "0402",
     "nombre": "Scope of Waveform Data",
     "seccion": "Oscillographic Fault Records"
    }
   ],
   "resolucion-energia": [
    {
     "dir": "8315",
     "nombre": "Meter resolution",
     "seccion": "Energy"
    }
   ],
   "tp-monofasico": [
    {
     "dir": "0240",
     "nombre": "VT Connection, single-phase",
     "seccion": "Power System Data 1"
    }
   ],
   "cfc": []
  },
  "alimentador": {
   "capacidad": [
    {
     "dir": "0113",
     "nombre": "DMT / IDMT Earth",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0127",
     "nombre": "DMT 1Phase",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0117",
     "nombre": "Cold Load Pickup",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0122",
     "nombre": "2nd Harmonic Inrush Restraint",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0131",
     "nombre": "(sensitive) Earth fault",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0130",
     "nombre": "(sens.) Earth fault dir. characteristic",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0140",
     "nombre": "Unbalance Load (Negative Sequence)",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0142",
     "nombre": "Thermal Overload Protection",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0172",
     "nombre": "Circuit Breaker Wear Monitoring",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0182",
     "nombre": "Trip Circuit Supervision",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0190",
     "nombre": "External Temperature Input",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0191",
     "nombre": "Ext. Temperature Input Connection Type",
     "seccion": "Device Configuration"
    }
   ],
   "infinito": [],
   "adicionales": [],
   "grupos": [],
   "puntos-medida": [
    {
     "dir": "0251A",
     "nombre": "CT Connection",
     "seccion": "Power System Data 1"
    },
    {
     "dir": "0211A",
     "nombre": "Maximum Close Command Duration",
     "seccion": "Power System Data 1"
    }
   ],
   "matriz": [],
   "cierre-manual": [
    {
     "dir": "1213A",
     "nombre": "Manual Close Mode",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1313A",
     "nombre": "Manual Close Mode",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    }
   ],
   "inrush": [
    {
     "dir": "0122",
     "nombre": "2nd Harmonic Inrush Restraint",
     "seccion": "Device Configuration"
    }
   ],
   "cold-load": [
    {
     "dir": "0117",
     "nombre": "Cold Load Pickup",
     "seccion": "Device Configuration"
    }
   ],
   "ffm": [
    {
     "dir": "5301",
     "nombre": "Fuse Fail Monitor",
     "seccion": "Measurement Supervision"
    },
    {
     "dir": "5310",
     "nombre": "Block protection by FFM",
     "seccion": "Measurement Supervision"
    },
    {
     "dir": "5302",
     "nombre": "Zero Sequence Voltage",
     "seccion": "Measurement Supervision"
    },
    {
     "dir": "5303",
     "nombre": "Residual Current",
     "seccion": "Measurement Supervision"
    },
    {
     "dir": "5307",
     "nombre": "I> Pickup for block FFM",
     "seccion": "Measurement Supervision"
    }
   ],
   "51v": [
    {
     "dir": "1223",
     "nombre": "Voltage Influence",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1224",
     "nombre": "U< Threshold for Release Ip",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    }
   ],
   "etapa-activa": [
    {
     "dir": "1216A",
     "nombre": "I>>> active",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1214A",
     "nombre": "I>> active",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1316A",
     "nombre": "IE>>> active",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1314A",
     "nombre": "IE>> active",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    }
   ],
   "metodo-medida": [
    {
     "dir": "1219A",
     "nombre": "I>>> measurement of",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1319A",
     "nombre": "IE>>> measurement of",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1320A",
     "nombre": "IE>> measurement of",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1321A",
     "nombre": "IE> measurement of",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1322A",
     "nombre": "IEp measurement of",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    }
   ],
   "retardo-reposicion": [
    {
     "dir": "1215A",
     "nombre": "Dropout Time Delay DMT Phase",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1315A",
     "nombre": "Dropout Time Delay DMT Earth",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    }
   ],
   "tcs": [
    {
     "dir": "0182",
     "nombre": "Trip Circuit Supervision",
     "seccion": "Device Configuration"
    }
   ],
   "desgaste": [
    {
     "dir": "0172",
     "nombre": "Circuit Breaker Wear Monitoring",
     "seccion": "Device Configuration"
    }
   ],
   "falla-interruptor": [
    {
     "dir": "7004",
     "nombre": "Check Breaker contacts",
     "seccion": "Breaker Failure"
    }
   ],
   "frecuencia": [
    {
     "dir": "0214",
     "nombre": "Rated Frequency",
     "seccion": "Power System Data 1"
    }
   ],
   "display": [
    {
     "dir": "0611",
     "nombre": "Spontaneous display of flt.annunciations",
     "seccion": "Device"
    }
   ],
   "fondo-escala": [
    {
     "dir": "1101",
     "nombre": "Measurement: Full Scale Voltage (100%)",
     "seccion": "Power System Data 2"
    },
    {
     "dir": "1102",
     "nombre": "Measurement: Full Scale Current (100%)",
     "seccion": "Power System Data 2"
    }
   ],
   "signo-pq": [
    {
     "dir": "1108",
     "nombre": "P,Q operational measured values sign",
     "seccion": "Power System Data 2"
    }
   ],
   "dos-fases": [
    {
     "dir": "0250A",
     "nombre": "Time Overcurrent with 2 phase prot.",
     "seccion": "Power System Data 1"
    }
   ],
   "medida-tierra": [
    {
     "dir": "0613A",
     "nombre": "(I) DMT Earth Overcurrent with",
     "seccion": "Power System Data 1"
    }
   ],
   "memoria-termica": [
    {
     "dir": "0235A",
     "nombre": "Storage of th. Replicas w/o Power Supply",
     "seccion": "Power System Data 1"
    }
   ],
   "perturbografia": [
    {
     "dir": "0402",
     "nombre": "Scope of Waveform Data",
     "seccion": "Oscillographic Fault Records"
    }
   ],
   "resolucion-energia": [
    {
     "dir": "8315",
     "nombre": "Meter resolution",
     "seccion": "Energy"
    }
   ],
   "tp-monofasico": [
    {
     "dir": "0240",
     "nombre": "VT Connection, single-phase",
     "seccion": "Power System Data 1"
    }
   ],
   "cfc": []
  },
  "compacto": {
   "capacidad": [
    {
     "dir": "0115",
     "nombre": "DMT / IDMT Directional Phase",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0116",
     "nombre": "DMT / IDMT Directional Earth",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0117",
     "nombre": "Cold Load Pickup",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0122",
     "nombre": "2nd Harmonic Inrush Restraint",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0131",
     "nombre": "(sensitive) Earth fault",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0130",
     "nombre": "(sens.) Earth fault dir. characteristic",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0133",
     "nombre": "Intermittent earth fault protection",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0140",
     "nombre": "Unbalance Load (Negative Sequence)",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0142",
     "nombre": "Thermal Overload Protection",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0150",
     "nombre": "Under / Overvoltage Protection",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0154",
     "nombre": "Over / Underfrequency Protection",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0170",
     "nombre": "Breaker Failure Protection",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0172",
     "nombre": "Circuit Breaker Wear Monitoring",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0182",
     "nombre": "Trip Circuit Supervision",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0192",
     "nombre": "Capacitive voltage measurement",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0132",
     "nombre": "Earth CT",
     "seccion": "Device"
    }
   ],
   "infinito": [],
   "adicionales": [],
   "grupos": [],
   "puntos-medida": [
    {
     "dir": "0251A",
     "nombre": "CT Connection",
     "seccion": "Power System Data 1"
    },
    {
     "dir": "0211A",
     "nombre": "Maximum Close Command Duration",
     "seccion": "Power System Data 1"
    },
    {
     "dir": "0220",
     "nombre": "Threshold for Binary Input 1",
     "seccion": "Power System Data 1"
    },
    {
     "dir": "0221",
     "nombre": "Threshold for Binary Input 2",
     "seccion": "Power System Data 1"
    },
    {
     "dir": "0222",
     "nombre": "Threshold for Binary Input 3",
     "seccion": "Power System Data 1"
    },
    {
     "dir": "0223",
     "nombre": "Threshold for Binary Input 4",
     "seccion": "Power System Data 1"
    },
    {
     "dir": "0224",
     "nombre": "Threshold for Binary Input 5",
     "seccion": "Power System Data 1"
    },
    {
     "dir": "0225",
     "nombre": "Threshold for Binary Input 6",
     "seccion": "Power System Data 1"
    },
    {
     "dir": "0226",
     "nombre": "Threshold for Binary Input 7",
     "seccion": "Power System Data 1"
    }
   ],
   "matriz": [],
   "cierre-manual": [
    {
     "dir": "1213A",
     "nombre": "Manual Close Mode",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1313A",
     "nombre": "Manual Close Mode",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    }
   ],
   "inrush": [
    {
     "dir": "0122",
     "nombre": "2nd Harmonic Inrush Restraint",
     "seccion": "Device Configuration"
    }
   ],
   "cold-load": [
    {
     "dir": "0117",
     "nombre": "Cold Load Pickup",
     "seccion": "Device Configuration"
    }
   ],
   "direccional": [
    {
     "dir": "0115",
     "nombre": "DMT / IDMT Directional Phase",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0116",
     "nombre": "DMT / IDMT Directional Earth",
     "seccion": "Device Configuration"
    }
   ],
   "51v": [
    {
     "dir": "1223",
     "nombre": "Voltage Influence",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1224",
     "nombre": "U< Threshold for Release Ip",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    }
   ],
   "etapa-activa": [
    {
     "dir": "1216A",
     "nombre": "I>>> active",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1214A",
     "nombre": "I>> active",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1314A",
     "nombre": "IE>> active",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1316A",
     "nombre": "IE>>> active",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    }
   ],
   "metodo-medida": [
    {
     "dir": "1219A",
     "nombre": "I>>> measurement of",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1220A",
     "nombre": "I>> measurement of",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1319A",
     "nombre": "IE>>> measurement of",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1322A",
     "nombre": "IEp measurement of",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    }
   ],
   "retardo-reposicion": [
    {
     "dir": "1215A",
     "nombre": "Dropout Time Delay DMT Phase",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    },
    {
     "dir": "1315A",
     "nombre": "Dropout Time Delay DMT Earth",
     "seccion": "DMT / IDMT Phase/Earth Overcurrent"
    }
   ],
   "tcs": [
    {
     "dir": "0182",
     "nombre": "Trip Circuit Supervision",
     "seccion": "Device Configuration"
    }
   ],
   "desgaste": [
    {
     "dir": "0172",
     "nombre": "Circuit Breaker Wear Monitoring",
     "seccion": "Device Configuration"
    }
   ],
   "falla-interruptor": [
    {
     "dir": "0170",
     "nombre": "Breaker Failure Protection",
     "seccion": "Device Configuration"
    }
   ],
   "frecuencia": [
    {
     "dir": "0214",
     "nombre": "Rated Frequency",
     "seccion": "Power System Data 1"
    }
   ],
   "display": [
    {
     "dir": "0611",
     "nombre": "Spontaneous display of flt.annunciations",
     "seccion": "Device"
    },
    {
     "dir": "0640",
     "nombre": "Start image Default Display",
     "seccion": "Device"
    },
    {
     "dir": "0132",
     "nombre": "Earth CT",
     "seccion": "Device"
    },
    {
     "dir": "0700",
     "nombre": "GOOSE-Stop",
     "seccion": "Device"
    },
    {
     "dir": "0660",
     "nombre": "IP address [0] (NTP-Primary)",
     "seccion": "Device"
    },
    {
     "dir": "0661",
     "nombre": "IP address [1] (NTP-Primary)",
     "seccion": "Device"
    },
    {
     "dir": "0662",
     "nombre": "IP address [2] (NTP-Primary)",
     "seccion": "Device"
    },
    {
     "dir": "0663",
     "nombre": "IP address [3] (NTP-Primary)",
     "seccion": "Device"
    },
    {
     "dir": "0664",
     "nombre": "IP address [0] (NTP-Sekundary)",
     "seccion": "Device"
    },
    {
     "dir": "0665",
     "nombre": "IP address [1] (NTP-Sekundary)",
     "seccion": "Device"
    },
    {
     "dir": "0666",
     "nombre": "IP address [2] (NTP-Sekundary)",
     "seccion": "Device"
    },
    {
     "dir": "0667",
     "nombre": "IP address [3] (NTP-Sekundary)",
     "seccion": "Device"
    },
    {
     "dir": "0668",
     "nombre": "Client activ",
     "seccion": "Device"
    },
    {
     "dir": "0672",
     "nombre": "month of time set winter to summer",
     "seccion": "Device"
    },
    {
     "dir": "0673",
     "nombre": "week of time set winter to summer",
     "seccion": "Device"
    },
    {
     "dir": "0674",
     "nombre": "day of time set winter to summer",
     "seccion": "Device"
    },
    {
     "dir": "0675",
     "nombre": "hour of time set winter to summer",
     "seccion": "Device"
    },
    {
     "dir": "0676",
     "nombre": "month of time set summer to winter",
     "seccion": "Device"
    },
    {
     "dir": "0677",
     "nombre": "week of time set summer to winter",
     "seccion": "Device"
    },
    {
     "dir": "0678",
     "nombre": "day of time set summer to winter",
     "seccion": "Device"
    },
    {
     "dir": "0679",
     "nombre": "hour of time set summer to winter",
     "seccion": "Device"
    },
    {
     "dir": "0651",
     "nombre": "DIGSI-config. over EN100 (LC) blocked",
     "seccion": "Device"
    }
   ],
   "fondo-escala": [
    {
     "dir": "1101",
     "nombre": "Measurement: Full Scale Voltage (100%)",
     "seccion": "Power System Data 2"
    },
    {
     "dir": "1102",
     "nombre": "Measurement: Full Scale Current (100%)",
     "seccion": "Power System Data 2"
    }
   ],
   "signo-pq": [
    {
     "dir": "1107",
     "nombre": "Motor Start Current (BLK OVL,Start Mon.)",
     "seccion": "Power System Data 2"
    },
    {
     "dir": "1108",
     "nombre": "P,Q operational measured values sign",
     "seccion": "Power System Data 2"
    }
   ],
   "dos-fases": [
    {
     "dir": "0250A",
     "nombre": "Time Overcurrent with 2 phase prot.",
     "seccion": "Power System Data 1"
    }
   ],
   "medida-tierra": [
    {
     "dir": "0613A",
     "nombre": "(I) DMT Earth Overcurrent with",
     "seccion": "Power System Data 1"
    }
   ],
   "goose-ntp": [
    {
     "dir": "0700",
     "nombre": "GOOSE-Stop",
     "seccion": "Device"
    },
    {
     "dir": "0660",
     "nombre": "IP address [0] (NTP-Primary)",
     "seccion": "Device"
    },
    {
     "dir": "0661",
     "nombre": "IP address [1] (NTP-Primary)",
     "seccion": "Device"
    },
    {
     "dir": "0662",
     "nombre": "IP address [2] (NTP-Primary)",
     "seccion": "Device"
    },
    {
     "dir": "0663",
     "nombre": "IP address [3] (NTP-Primary)",
     "seccion": "Device"
    },
    {
     "dir": "0664",
     "nombre": "IP address [0] (NTP-Sekundary)",
     "seccion": "Device"
    },
    {
     "dir": "0665",
     "nombre": "IP address [1] (NTP-Sekundary)",
     "seccion": "Device"
    },
    {
     "dir": "0666",
     "nombre": "IP address [2] (NTP-Sekundary)",
     "seccion": "Device"
    },
    {
     "dir": "0667",
     "nombre": "IP address [3] (NTP-Sekundary)",
     "seccion": "Device"
    },
    {
     "dir": "0668",
     "nombre": "Client activ",
     "seccion": "Device"
    },
    {
     "dir": "0672",
     "nombre": "month of time set winter to summer",
     "seccion": "Device"
    },
    {
     "dir": "0673",
     "nombre": "week of time set winter to summer",
     "seccion": "Device"
    },
    {
     "dir": "0674",
     "nombre": "day of time set winter to summer",
     "seccion": "Device"
    },
    {
     "dir": "0675",
     "nombre": "hour of time set winter to summer",
     "seccion": "Device"
    },
    {
     "dir": "0676",
     "nombre": "month of time set summer to winter",
     "seccion": "Device"
    },
    {
     "dir": "0677",
     "nombre": "week of time set summer to winter",
     "seccion": "Device"
    },
    {
     "dir": "0678",
     "nombre": "day of time set summer to winter",
     "seccion": "Device"
    },
    {
     "dir": "0679",
     "nombre": "hour of time set summer to winter",
     "seccion": "Device"
    }
   ],
   "perturbografia": [
    {
     "dir": "0402",
     "nombre": "Scope of Waveform Data",
     "seccion": "Oscillographic Fault Records"
    }
   ],
   "resolucion-energia": [
    {
     "dir": "8315",
     "nombre": "Meter resolution",
     "seccion": "Energy"
    }
   ],
   "cfc": []
  },
  "transformador": {
   "capacidad": [
    {
     "dir": "0105",
     "nombre": "Protection Object",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0117",
     "nombre": "Cold Load Pickup",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0130",
     "nombre": "DMT / IDMT Phase 2",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0132",
     "nombre": "DMT / IDMT Phase 3",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0122",
     "nombre": "DMT / IDMT 3I0",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0134",
     "nombre": "DMT / IDMT 3I0 2",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0136",
     "nombre": "DMT / IDMT 3I0 3",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0138",
     "nombre": "DMT / IDMT Earth 2",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0143",
     "nombre": "Overexcitation Protection (U/f)",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0150",
     "nombre": "Reverse Power Protection",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0151",
     "nombre": "Forward Power Supervision",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0152",
     "nombre": "Undervoltage Protection",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0153",
     "nombre": "Overvoltage Protection",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0156",
     "nombre": "Over / Underfrequency Protection",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0180",
     "nombre": "Disconnect measurment location",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0181",
     "nombre": "Measured Values Supervision",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0186",
     "nombre": "External Trip Function 1",
     "seccion": "Device Configuration"
    },
    {
     "dir": "0187",
     "nombre": "External Trip Function 2",
     "seccion": "Device Configuration"
    }
   ],
   "infinito": [],
   "adicionales": [],
   "grupos": [],
   "puntos-medida": [
    {
     "dir": "0211",
     "nombre": "Number of connected Measuring Locations",
     "seccion": "Power System Data 1"
    },
    {
     "dir": "0212",
     "nombre": "Number of assigned Measuring Locations",
     "seccion": "Power System Data 1"
    },
    {
     "dir": "0213",
     "nombre": "Number of Sides",
     "seccion": "Power System Data 1"
    },
    {
     "dir": "0220",
     "nombre": "Assignment at 2 assig.Meas.Loc./ 2 Sides",
     "seccion": "Power System Data 1"
    },
    {
     "dir": "0251",
     "nombre": "Auxiliary CT IX1 is used as",
     "seccion": "Power System Data 1"
    },
    {
     "dir": "0252",
     "nombre": "Auxiliary CT IX2 is used as",
     "seccion": "Power System Data 1"
    }
   ],
   "objeto": [
    {
     "dir": "0105",
     "nombre": "Protection Object",
     "seccion": "Device Configuration"
    }
   ],
   "pendientes-87": [
    {
     "dir": "1241A",
     "nombre": "Slope 1 of Tripping Characteristic",
     "seccion": "Differential Protection"
    },
    {
     "dir": "1242A",
     "nombre": "Base Point for Slope 1 of Charac.",
     "seccion": "Differential Protection"
    },
    {
     "dir": "1243A",
     "nombre": "Slope 2 of Tripping Characteristic",
     "seccion": "Differential Protection"
    },
    {
     "dir": "1244A",
     "nombre": "Base Point for Slope 2 of Charac.",
     "seccion": "Differential Protection"
    }
   ],
   "matriz": [],
   "cierre-manual": [
    {
     "dir": "2008A",
     "nombre": "O/C Manual Close Mode",
     "seccion": "Time overcurrent Phase"
    },
    {
     "dir": "2408A",
     "nombre": "O/C IE Manual Close Mode",
     "seccion": "Time overcurrent Earth"
    }
   ],
   "inrush": [
    {
     "dir": "0122",
     "nombre": "DMT / IDMT 3I0",
     "seccion": "Device Configuration"
    },
    {
     "dir": "2002",
     "nombre": "InRush Restrained O/C Phase",
     "seccion": "Time overcurrent Phase"
    },
    {
     "dir": "2041",
     "nombre": "2nd harmonic O/C Ph. in % of fundamental",
     "seccion": "Time overcurrent Phase"
    },
    {
     "dir": "2042",
     "nombre": "Maximum Current for Inr. Rest. O/C Phase",
     "seccion": "Time overcurrent Phase"
    },
    {
     "dir": "2402",
     "nombre": "InRush Restrained O/C Earth",
     "seccion": "Time overcurrent Earth"
    },
    {
     "dir": "2441",
     "nombre": "2nd harmonic O/C E in % of fundamental",
     "seccion": "Time overcurrent Earth"
    },
    {
     "dir": "2442",
     "nombre": "Maximum Current for Inr. Rest. O/C Earth",
     "seccion": "Time overcurrent Earth"
    }
   ],
   "cold-load": [
    {
     "dir": "0117",
     "nombre": "Cold Load Pickup",
     "seccion": "Device Configuration"
    }
   ],
   "ffm": [
    {
     "dir": "8403",
     "nombre": "Fuse Failure Monitor",
     "seccion": "Supervision"
    },
    {
     "dir": "8422A",
     "nombre": "I< for FFM detection M1",
     "seccion": "Supervision"
    },
    {
     "dir": "8423A",
     "nombre": "I< for FFM detection M2",
     "seccion": "Supervision"
    },
    {
     "dir": "8424A",
     "nombre": "I< for FFM detection M3",
     "seccion": "Supervision"
    },
    {
     "dir": "2911A",
     "nombre": "Minimum Voltage Threshold U>",
     "seccion": "Supervision"
    },
    {
     "dir": "8426A",
     "nombre": "Maximum Voltage Threshold U< (3phase)",
     "seccion": "Supervision"
    }
   ],
   "simetria": [
    {
     "dir": "8133A",
     "nombre": "Symmetry Iph: Pick-up delay",
     "seccion": "Measurement Supervision"
    },
    {
     "dir": "8143A",
     "nombre": "Symmetry Iph: Pick-up delay",
     "seccion": "Measurement Supervision"
    },
    {
     "dir": "8153A",
     "nombre": "Symmetry Iph: Pick-up delay",
     "seccion": "Measurement Supervision"
    }
   ],
   "polo-abierto": [
    {
     "dir": "0212",
     "nombre": "Number of assigned Measuring Locations",
     "seccion": "Power System Data 1"
    },
    {
     "dir": "1111",
     "nombre": "Pole Open Current Threshold Side 1",
     "seccion": "Power System Data 2"
    },
    {
     "dir": "1112",
     "nombre": "Pole Open Current Threshold Side 2",
     "seccion": "Power System Data 2"
    },
    {
     "dir": "1121",
     "nombre": "Pole Open Current Threshold Meas.Loc. M1",
     "seccion": "Power System Data 2"
    },
    {
     "dir": "1122",
     "nombre": "Pole Open Current Threshold Meas.Loc. M2",
     "seccion": "Power System Data 2"
    }
   ],
   "desgaste": [
    {
     "dir": "0261",
     "nombre": "VT set UL1, UL2, UL3 is assigned",
     "seccion": "Power System Data 1"
    },
    {
     "dir": "0262",
     "nombre": "VT U4 is assigned",
     "seccion": "Power System Data 1"
    },
    {
     "dir": "0263",
     "nombre": "VT U4 is used as",
     "seccion": "Power System Data 1"
    }
   ],
   "display": [
    {
     "dir": "0202",
     "nombre": "Spontaneous display of flt.annunciations",
     "seccion": "Device"
    }
   ],
   "signo-pq": [
    {
     "dir": "1107",
     "nombre": "sign of P,Q",
     "seccion": "Power System Data 2"
    }
   ],
   "cfc": []
  }
 }
};
