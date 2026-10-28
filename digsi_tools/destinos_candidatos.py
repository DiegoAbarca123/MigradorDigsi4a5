"""Hipótesis documentales del perfil 7SJ62 → 7SK82; nunca reglas de escritura."""

# Destinos descriptivos: no son rutas XML ni garantizan disponibilidad en otra plantilla.
_DATOS = """0103|Gestión de grupos de ajustes: habilitación y selección|Propuesta funcional|Verificar grupos disponibles, selección y bloqueo de cambio.
0112|Sobrecorriente de fase > etapas Definite-T e Inverse-T IEC|Estructura observada|Traducir la opción de disponibilidad y comprobar curva IEC y etapas habilitadas.
0113|Sobrecorriente residual > etapas Definite-T|Estructura observada|Separar residual de monofásica y excluir etapas inversas según la opción S4.
0115|Sobrecorriente direccional de fase > disponibilidad/habilitación|Propuesta funcional|Identificar función compatible y conservar Disabled; ausencia no acredita transferencia.
0116|Sobrecorriente direccional de tierra > disponibilidad/habilitación|Propuesta funcional|Distinguirla de tierra sensible y conservar Disabled.
0117|Función de arranque en frío (Cold Load Pickup) > habilitación|Propuesta funcional|Obtener estructura compatible y verificar condiciones y dependencias; conservar Disabled.
0122|Bloqueo por segundo armónico/inrush > habilitación|Propuesta funcional|Identificar bloqueo y etapas afectadas; conservar Disabled.
0170|Protección de fallo de interruptor > habilitación|Propuesta funcional|Identificar función, conexiones y temporizadores; conservar Disabled.
0172|Supervisión de desgaste del interruptor > habilitación|Propuesta funcional|Identificar función compatible y conservar Disabled.
0182|Supervisión del circuito de disparo > habilitación|Propuesta funcional|Verificar entradas, salidas y circuito de supervisión; conservar Disabled.
0190|Interfaz de adquisición de temperaturas externas/RTD|Propuesta funcional|Traducir Port C a hardware, interfaz y protocolo S5; no conservar solo el nombre del puerto.
0191|Interfaz RTD > número de sondas y modo de comunicación|Propuesta funcional|Verificar 12 sondas, half duplex, direccionamiento y asociación de canales.
0276|Localization > sistema de unidades (SI), candidato contextual|Propuesta funcional|Comprobar si afecta otras magnitudes; no cambiar todo el sistema solo por Celsius.
0280|Adquisición de corriente residual > conexión y supervisión de suma|Propuesta funcional|Verificar suma de fases frente a TC dedicado y significado exacto de Holmgreen NO.
0240|Adquisición de tensión > punto de medida monofásico y conexiones|Propuesta funcional|MUVoltage 1ph aparece activo en la referencia; NO en S4 no demuestra que deba apagarse.
0250A|Sobrecorriente de fase > selección de fases y lógica de operación|Propuesta funcional|Confirmar protección bifásica frente a trifásica; no confundir con operación monopolar.
0211A|Control del interruptor > duración máxima del pulso de cierre (por localizar)|Sin equivalente confirmado|Localizar un temporizador con esa semántica; Action time y feedback no están demostrados como equivalentes.
1213A|Sobrecorriente de fase > aceleración de I> al cierre manual|Propuesta funcional|Verificar señal de cierre, ventana de aceleración y puenteo del retardo; puede requerir CFC.
1301|Gnd_overcurrent > habilitación de etapas residuales independientes|Estructura observada|Crear/separar estructura residual y monofásica; conservar OFF sin apagar la protección 270x.
1313A|Sobrecorriente residual > aceleración de IE> al cierre manual|Propuesta funcional|Separar residual de 270x y verificar señal de cierre y lógica; conservar ajuste latente.
1315A|Sobrecorriente residual > retardo de reposición de etapas DMT|Propuesta funcional|El bloque básico disponible no expone el ajuste; verificar variante compatible o lógica equivalente.
1219A|Sobrecorriente de fase > tercera etapa > Method of measurement|Propuesta de etapa adicional|Obtener una tercera etapa válida; comprobar Fundamental component y dependencias.
1216A|Sobrecorriente de fase > tercera etapa > condición de habilitación|Propuesta de etapa adicional|Always describe una condición; no debe activar la etapa cuyo umbral es infinito.
1217|Sobrecorriente de fase > tercera etapa > umbral/Mode|Propuesta de etapa adicional|Obtener estructura válida; representar infinito como etapa inactiva, documentando la conversión.
1218|Sobrecorriente de fase > tercera etapa > Operate delay|Propuesta de etapa adicional|Agregar etapa válida y conservar retardo latente aunque esté inactiva.
1214A|Sobrecorriente de fase > segunda etapa > condición de habilitación|Propuesta funcional|Verificar Always frente a bloqueos y aceleración; no equivale por sí solo a Mode On.
1223|Sobrecorriente de fase > influencia/liberación por tensión|Propuesta funcional|Identificar característica dependiente de tensión y mantener NO sin introducir otra protección.
1224|Sobrecorriente de fase > umbral de liberación por subtensión|Propuesta funcional|Identificar la lógica de 1223, base de tensión y conversión; conservar 75 V como ajuste latente.
1319A|Sobrecorriente residual > tercera etapa > Method of measurement|Propuesta de etapa adicional|Obtener tercera etapa residual independiente de 270x y conservar Fundamental component.
1316A|Sobrecorriente residual > tercera etapa > condición de habilitación|Propuesta de etapa adicional|Always no anula OFF global ni infinito; comprobar lógica de bloqueos.
1317|Sobrecorriente residual > tercera etapa > umbral/Mode|Propuesta de etapa adicional|Crear etapa residual válida; infinito implica inactividad, no un número admisible.
1318|Sobrecorriente residual > tercera etapa > Operate delay|Propuesta de etapa adicional|Crear etapa residual válida y conservar tiempo latente con función OFF.
1320A|Gnd_overcurrent > Definite-T 2 > Method of measurement|Estructura observada|La base usa este bloque para 270x; separar funciones antes de escribir el valor residual.
1314A|Sobrecorriente residual > segunda etapa > condición de habilitación|Propuesta funcional|Separar residual de monofásica; Always no anula OFF global ni infinito.
1302|Gnd_overcurrent > Definite-T 2 > umbral/Mode|Estructura observada|Separar de 270x; conservar infinito como inactividad y respetar OFF residual.
1303|Gnd_overcurrent > Definite-T 2 > Operate delay|Estructura observada|Separar de 270x y conservar el tiempo residual latente.
1321A|Gnd_overcurrent > Definite-T 1 > Method of measurement|Estructura observada|Separar de 270x y conservar método residual sin activar la función.
1304|Gnd_overcurrent > Definite-T 1 > Threshold|Estructura observada|Separar de 270x, comprobar TC y unidades y conservar 0.25 A con función OFF.
1305|Gnd_overcurrent > Definite-T 1 > Operate delay|Estructura observada|Separar de 270x y conservar retardo residual con función OFF.
5412|OFQP_A > Stage 1 > Threshold|Estructura observada|La biblioteca 724 aporta OFQP_A; verificar incorporación y tensión de medida en el destino concreto. No usar UFQP.
5414|OFQP_A > Stage 1 > Operate delay|Estructura observada|La biblioteca 724 aporta OFQP_A; verificar incorporación y conservar 30 s con etapa OFF. No usar subfrecuencia.
3130|Tierra sensible > combinación OR de arranques de tensión residual y corriente|Propuesta funcional|Comprobar señales y lógica OR; tener etapas V0 y corriente no prueba la combinación requerida.
3122|Tierra sensible > etapa direccional IEE> independiente > Direction|Propuesta de etapa adicional|Identificar o añadir etapa IEE>; no escribir Forward sobre la etapa IEE>> ya utilizada.
3126|Tierra sensible > reposición de estabilización direccional (por localizar)|Sin equivalente confirmado|Demostrar la semántica de 1 s; no usar Dropout general ni tiempo de determinación direccional.
8315|Medición de energía > resolución del contador|Sin equivalente confirmado|Localizar resolución efectiva; restauración de energía y valores por defecto no prueban equivalencia.
0402|Registrador de perturbaciones > alcance/agrupación de la falta|Sin equivalente confirmado|Verificar alcance Power System fault; Start y Storage definen otros comportamientos.
0640|HMI > página inicial/predeterminada|Propuesta funcional|Identificar contenido de image 1 y reconstruir/asociar una página S5 equivalente.
Flx 01:Mode of Operation|FreqChgRte > df/dt falling 1 > referencia de medida|Propuesta funcional|Comprobar que la función no requiere referencia de fase; no se ha identificado un campo equivalente.
Flx 01:Selection of Measured Quantity|FreqChgRte > df/dt falling 1 > selección de función/etapa|Estructura observada|Formalizar la selección de df/dt descendente como traducción estructural trazable.
Flx 01A:Pickup Time Delay|FreqChgRte > df/dt falling 1 > temporización adicional de arranque|Sin equivalente confirmado|No se observa campo equivalente; distinguir este 0 s del Operate delay S4 de 3600 s ya tratado.
Flx 01A:Dropout Time Delay|FreqChgRte > df/dt falling 1 > temporización de reposición|Sin equivalente confirmado|No se observa campo equivalente; Dropout differential está en Hz y no equivale a segundos.
"""

_CATALOGO = {campos[0]: campos[1:] for linea in _DATOS.splitlines()
             if linea for campos in [linea.split("|")]}

_EVIDENCIA_MANUAL = {
    "0103": "Manual S4 cap.2.1.5.2 y S5 pp.178-180: grupo A único se representa como grupo 1 fijo. La regla exige un destino de un único grupo; el contador no se modifica.",
    "0276": "Manual 7SK82/85 V06, p.273: Celsius/Fahrenheit se selecciona en preferencias DIGSI mediante SI/US; no es un ajuste aislado de protección.",
    "5412": "Manual 7SK82/85 V06, pp.783-787, cap.6.35 y biblioteca 724 V11: OFQP_A propia. Verificar incorporación y medida de tensión en el destino concreto.",
    "5414": "Manual 7SK82/85 V06, pp.783-787, cap.6.35 y biblioteca 724 V11: retardo de OFQP_A. No sustituir por UFQP.",
    "0211A": "Manual 7SK82/85 V06, p.880: menciona duración máxima de orden de cierre en el bloque de interruptor; campo equivalente aún no localizado en TEA-X V11.",
    "1213A": "Manual 7SK82/85 V06, p.297: detección de cierre manual. Esta señal por sí sola no implementa la aceleración instantánea S4.",
    "1313A": "Manual 7SK82/85 V06, p.297: detección de cierre manual. Falta verificar la aceleración de la etapa residual independiente.",
    "1214A": "Manual 7SJ62/63/64 V4.6, p.85: Always es independencia de autorización de RE. No equivale a encender la etapa; falta destino en segunda etapa básica.",
    "Flx 01:Mode of Operation": "Manual 7SK82/85 V06, pp.794-795: medición por tensión de secuencia positiva y cálculo df/dt. No documenta un selector Without Phase Reference equivalente.",
    "Flx 01A:Pickup Time Delay": "Manual 7SK82/85 V06, pp.795-796: contador interno de estabilización y temporización de etapa. No confundir el contador interno con un retardo configurable S4.",
    "Flx 01A:Dropout Time Delay": "Manual 7SK82/85 V06, pp.795-796: reposición del contador y lógica de etapa. No demuestra un campo de retardo de reposición configurable equivalente.",
}

_OTROS = {
    "7SJ80": {
        a: ("Punto de medida de intensidad > CT conexión 3 fases + IN separado > " + destino,
            "Estructura a configurar en DIGSI 5",
            "S4 0613/0217/0218 y printout Incoming 52-3 pp.7 y 18: IE medida con TC 400/1 A; TEA-X declara tres fases sin IN.",
            "Agregar y conectar IN al canal correcto, configurar TC y validar la estructura y sus protecciones en DIGSI 5.")
        for a, destino in {"0613A": "fuente IE medida", "0217": "corriente primaria de IN",
                           "0218": "corriente secundaria de IN", "0251A": "conexiones de TC"}.items()
    },
    "7SJ64": {
        a: ("50N/51N > función de tierra con selector de valor de medida > " + destino,
            "Función avanzada por verificar", "7SJ82-85 V07, páginas PDF 379-380: la función básica no ofrece el selector IN/3I0.",
            "Comprobar 3I0 calculado, crear una función compatible y verificar conexiones y disparos en DIGSI 5.")
        for a, destino in {"1301": "habilitación", "1304": "umbral IE>", "1305": "retardo IE>",
                           "1307": "umbral IEp", "1308": "temporización IEp", "1311": "curva IEC",
                           "1321A": "método de medida IE>", "1322A": "método de medida IEp"}.items()
    },
    "7UT63": {
        a: ("87T > I-DIFF > " + destino, "Correspondencia funcional, conversión no validada",
            "7UT6x p.137 y 7UT8x V04 pp.374-375 y 392: diferente cálculo de corriente estabilizadora.",
            "Determinar la transformación de la característica y verificar curvas con inyección; no copiar por semejanza.")
        for a, destino in {"1241A": "Slope 1", "1242A": "Intersection 1 Irest", "1243A": "Slope 2",
                           "1244A": "Intersection 2 Irest", "1251A": "Thresh. startup detection",
                           "1261A": "Threshold add-on stabiliz."}.items()
    },
}


def candidato(direccion: str, mlfb: str) -> dict[str, str]:
    """El catálogo es orientativo para 7SJ62; nunca se extiende a otro equipo por dirección."""
    for prefijo, catalogo in _OTROS.items():
        if mlfb.upper().startswith(prefijo) and direccion in catalogo:
            destino, estado, evidencia, pendiente = catalogo[direccion]
            return {"destino candidato S5": destino, "estado de propuesta": estado,
                    "evidencia de propuesta": evidencia, "verificación pendiente": pendiente}
    datos = _CATALOGO.get(direccion) if mlfb.upper().startswith("7SJ62") else None
    documentado = datos is not None
    if datos is None:
        datos = ("Por investigar para este perfil", "Sin propuesta documentada",
                 "Identificar función, versión, unidades, conexiones y comportamiento equivalente.")
    destino, estado, pendiente = datos
    evidencia = ("Estructuras examinadas del caso 721: referencia no EESS y plantilla independiente 724. "
                 "Disponibilidad en el archivo actual no comprobada por esta tabla."
                 if estado == "Estructura observada" else
                 "Interpretación del parámetro S4 y análisis documental del caso 721; "
                 "no acredita un campo S5 equivalente." if documentado else
                 "Sin evidencia específica para este perfil.")
    if documentado and direccion in _EVIDENCIA_MANUAL:
        evidencia = _EVIDENCIA_MANUAL[direccion] + " Contrastar con firmware 11.05; manual V06 no certifica V11."
    return {"destino candidato S5": destino, "estado de propuesta": estado,
            "evidencia de propuesta": evidencia, "verificación pendiente": pendiente}
