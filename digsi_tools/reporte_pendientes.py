"""Reporte de pendientes, hallazgos y mejoras de una migración .dex + planos -> .teax.

Secciones:
  1. Estado de la migración
  2. Pendientes (acciones en DIGSI 5, ajustes no aplicados, parámetros S4 sin regla, lógica CFC, comunicaciones)
     con el procedimiento para resolver cada uno
  3. Hallazgos: discrepancias entre planos, .dex y configuración final, con severidad
  4. Mejoras recomendadas para la configuración final (funciones indicadas en planos, buenas prácticas)
  5. Normas de referencia
Todas las verificaciones se calculan con los datos de entrada; no hay texto específico de un equipo.
"""
from __future__ import annotations

import datetime as dt
import math
import re
from collections import defaultdict

from .aceptacion import Aceptacion
from .digsi4_csv import S4Csv
from .migracion_dex import CONV, MAPPING, Resultado, _rows

DESCARTES = MAPPING.with_name(MAPPING.stem + "_descartes.csv")
from .teax_model import DeviceModel
from .teax_report import Report, classify

SEV_ORDEN = {"Crítico": 0, "Alto": 1, "Medio": 2, "Bajo": 3, "Info": 4}

COMO = {
    "agregar": "En DIGSI 5, abrir *Settings* del equipo y, desde la biblioteca global (*Global DIGSI 5 library*), "
               "arrastrar la función al grupo de funciones indicado. Luego ajustar, rutear sus señales (matriz de "
               "información) y verificar con *Check consistency*.",
    "eliminar": "Si la función no se usa: borrarla del grupo de funciones (o dejar *Mode = off* si se quiere "
                "conservar para el futuro). Antes, revisar la matriz y el CFC que la referencian.",
    "variante": "Insertar la variante indicada desde la biblioteca global, cargar los ajustes migrados (hoja "
                "'Ajustes migrados' del Excel), mover el enrutamiento y borrar la variante anterior. La variante "
                "avanzada (A) es un superconjunto de la básica (B): mantenerla es válido si se documenta.",
    "mover": "Borrar la función del grupo actual e insertarla en el grupo destino; en *Function group connections* "
             "asignar al grupo los puntos de medida que la función necesita (corriente IN, tensión).",
    "etapa": "Agregar o quitar etapas desde la biblioteca (por ejemplo, *Definite-T 2*) dentro de la función, o "
             "dejarlas con *Mode = off*.",
    "lln0": "No requiere acción: DIGSI 5 crea los LLN0 al instanciar las funciones; revisar el modelo IEC 61850 "
            "en el *IEC 61850 Structure Editor* si se publica a un sistema SCADA.",
    "topologia": "El ajuste solo existe con otra topología de medida: en *Power system > Meas.point I-3ph 1* "
                 "cambiar *CT connection* (por ejemplo, a *3-phase + IN-separate*), conectar el TC 4 en "
                 "*Function group connections* y volver a aplicar el valor.",
}

NORMAS = [
    ("IEEE C37.96", "Guide for AC Motor Protection: funciones recomendadas para motores de MT (49, 46, 50/51, 50N/51N, 27, 37, 48, 66)."),
    ("IEEE C37.2", "Números de función ANSI usados en planos y configuración."),
    ("IEC 60255-149", "Relés térmicos (49): modelo térmico, constantes de tiempo y curvas."),
    ("IEC 60255-151", "Funciones de sobre/baja corriente (50/51, 50N/51N, 37)."),
    ("IEC 60255-127", "Funciones de sobre/baja tensión (27, 59)."),
    ("IEC 60255-181", "Funciones de frecuencia (81U/O, 81R)."),
    ("IEC 62271-106", "Contactores de MT y coordinación contactor-fusible (capacidad de corte del contactor)."),
    ("IEC 61850-6 / 61850-7", "Ingeniería SCL (SCD/IID) y modelo de datos para integración al SCADA."),
    ("IEC 62443 / IEC 62351", "Ciberseguridad: control de acceso basado en roles, registro de seguridad, servicios habilitados."),
    ("IEC 60255-1", "Requisitos comunes y ensayos de relés: base para pruebas FAT/SAT de la nueva configuración."),
]


def _sev_row(sev: str, tema: str, hallazgo: str, evidencia: str, recomendacion: str) -> list[str]:
    return [sev, tema, hallazgo, evidencia, recomendacion]


def _ansi_presentes(m: DeviceModel) -> set[str]:
    out = set()
    for f in m.functions:
        ansi, _, cat = classify(f)
        if cat == "Protección" and ansi != "—":
            out |= {a.strip() for a in re.split(r"[/ ]", ansi) if a.strip()}
    return out


def _routes(m: DeviceModel, kind: str) -> dict[str, list[str]]:
    d = defaultdict(list)
    for r in m.routes:
        if r.kind == kind:
            d[r.channel].append(f"{r.signal} [{r.code}]")
    return d


def _origenes_mapeados(usar_convenciones: bool = False, mapping=MAPPING) -> set[str]:
    addrs = set()
    for path in ((mapping, CONV) if usar_convenciones else (mapping,)):
        for r in _rows(path):
            origen = r["origen"]
            if origen.startswith("ciclos:"):
                origen = origen[7:].split("&", 1)[0]
            addrs |= set(re.findall(r"\b\d{4}\b", origen))
    for n in (range(1, 13) if mapping == MAPPING else []):  # RTD del perfil motor
        b = 9000 + 10 * n
        addrs |= {f"{b + k:04d}" for k in (1, 2, 3, 5)}
    return {a.lstrip("0") for a in addrs}


def _hallazgos(s4: S4Csv, ing: dict, gen: DeviceModel) -> list[list[str]]:
    h = []
    v = lambda a: s4.value(a)
    fnum = lambda a: float(v(a)) if re.fullmatch(r"-?\d+(\.\d+)?", v(a) or "") else None
    vt_conn = next((s.text() for f in gen.functions if f.type.endswith("MUVoltage_3ph")
                    for s in f.settings.values() if s.name == "VT connection"), "")

    # --- TP: conexión del plano vs configuración
    tp = ing.get("tp") or {}
    conn_pl = (tp.get("conexion") or "").lower()
    if conn_pl and ("fase-fase" in conn_pl or "delta" in conn_pl) and "gnd" in vt_conn.lower():
        h.append(_sev_row("Alto", "Transformadores de tensión",
                          f"La configuración mide '{vt_conn}' pero los planos muestran TP en conexión {tp.get('conexion')}.",
                          tp.get("fuente", ""),
                          "Con TP fase-fase (V-V) no hay referencia a tierra: configurar *VT connection = 2 ph-to-ph voltages* "
                          f"(como el .dex: {v('0213')}) con *Rated primary voltage = {tp.get('primario_v', '')} V*. "
                          "Las funciones 27/59 deben medir fase-fase. Si se requiere medir fase-tierra, cambiar los TP."))
    if "+ vn" in vt_conn.lower() and tp.get("tension_residual", "").lower().startswith("no disponible"):
        h.append(_sev_row("Medio", "Transformadores de tensión (tensión residual)",
                          f"La configuración usa '{vt_conn}' (UE medida), como indican el .dex ({v('0213')}) y el informe "
                          "de homologación, pero los planos muestran la entrada UE sin cablear.",
                          tp.get("fuente", ""),
                          "Verificar en terreno si existe el triángulo abierto cableado a la entrada de tensión residual. "
                          "Si no existe, V0 se calcula sin referencia válida y 59N/67Ns no funcionan: cablearlo o "
                          "cambiar a '2 ph-to-ph voltages' y desactivar las funciones que usan V0."))
    if tp.get("tension_residual", "").lower().startswith("no disponible"):
        tiene_67ns = any("dir_sens_GFP" in f.type and any(
            s.name == "Mode" and s.visible and any(v.lower() == "on" for v in s.values.values())
            for s in f.settings.values()) for f in gen.functions)
        h.append(_sev_row("Alto" if tiene_67ns else "Medio", "Falla a tierra direccional (67Ns)",
                          "La función direccional de tierra sensible necesita V0, pero según los planos no hay tensión "
                          "residual disponible." + (" La configuración tiene 67Ns activa." if tiene_67ns else ""),
                          tp.get("tension_residual", ""),
                          "Opciones: (a) cablear una tensión residual (TP en estrella con delta abierto) a la entrada UE; "
                          "(b) desactivar 67Ns y proteger la falla a tierra con 50N/51N no direccional sobre el toroidal "
                          "(sistema radial: suficiente según IEEE C37.96). Documentar la decisión."))
    sec_pl, sec_s4 = tp.get("secundario_v"), fnum("0203")
    if sec_pl and sec_s4 and abs(sec_pl - sec_s4) > 0.5:
        h.append(_sev_row("Medio", "Transformadores de tensión",
                          f"Secundario del TP: el plano indica {sec_pl:g} V y el .dex/configuración {sec_s4:g} V.",
                          tp.get("fuente", ""),
                          "Verificar la placa del TP. Un error del 10 % desplaza todos los umbrales de 27/59 en la misma proporción."))

    # --- TC de fases y primario del TP: plano vs .dex (se migra el .dex; el plano solo se contrasta)
    tf = ing.get("tc_fases") or {}
    p04, p05 = fnum("0204"), fnum("0205")
    if tf.get("primario_a") and p04 and (tf["primario_a"], tf.get("secundario_a") or p05) != (p04, p05):
        h.append(_sev_row("Alto", "TC de fases",
                          f"El plano indica {tf['primario_a']:g}/{tf.get('secundario_a') or '?'} A y el .dex {p04:g}/{p05:g} A. "
                          "Se migró el valor del .dex.", tf.get("fuente", ""),
                          "Verificar la placa del TC. Si el plano es correcto, todos los umbrales de 50/51, 49, 48 y 66 "
                          "quedan referidos a otra corriente primaria. Si la lectura del plano fue automática (IA), "
                          "revisar primero esa lectura."))
    pri_pl, pri_s4 = tp.get("primario_v"), fnum("0202")
    if pri_pl and pri_s4 and abs(pri_pl - pri_s4 * 1000) > 1:
        h.append(_sev_row("Alto", "Transformadores de tensión",
                          f"Primario del TP: el plano indica {pri_pl:g} V y el .dex {pri_s4 * 1000:g} V. Se migró el .dex.",
                          tp.get("fuente", ""), "Verificar la placa del TP y la tensión nominal del motor."))

    # --- TC de neutro: plano vs .dex
    tn = ing.get("tc_neutro") or {}
    p17, p18 = fnum("0217"), fnum("0218")
    if tn.get("primario_a") and p17 and p18 and (tn["primario_a"], tn.get("secundario_a")) != (p17, p18):
        mismo = math.isclose(tn["primario_a"] / tn["secundario_a"], p17 / p18)
        h.append(_sev_row("Medio" if mismo else "Alto", "TC de neutro (toroidal)",
                          f"El .dex usa {p17:g}/{p18:g} A y el plano {tn['primario_a']:g}/{tn['secundario_a']:g} A. "
                          "La política de migración conserva el valor del DIGSI 4; el plano no lo sobrescribe. "
                          "Comprobar en la auditoría si el destino pudo escribirse.",
                          tn.get("fuente", ""),
                          ("La relación es la misma, así que los umbrales primarios no cambian (p. ej. 50N 0.1 A sec = "
                           f"{0.1 * tn['primario_a'] / tn['secundario_a']:g} A prim). " if mismo else
                           "La relación cambia: recalcular TODOS los umbrales de tierra en A secundarios. ")
                          + "Con entrada de 5 A, verificar que el umbral mínimo cumpla la precisión del relé."))

    # --- Entradas binarias: plano vs configuración
    bi_cfg = _routes(gen, "BI")
    for b in ing.get("entradas_binarias", []):
        ch = f"1.{b['numero']}"
        cfg = bi_cfg.get(ch, [])
        sen = b["senal"].lower()
        cfc_04822 = any(r.fno.lstrip("0") == "4822" for r in s4.routes_to("CFC-Destination"))
        if any("emergency start" in c.lower() for c in cfg) and "emergen" not in sen and cfc_04822:
            h.append(_sev_row("Medio", f"Entrada binaria BI {ch}",
                              f"El plano cablea '{b['senal']}' y la configuración la usa como '>Emergency start'. En S4 esa "
                              "entrada iba a un plano CFC que actuaba sobre 04822 '>BLOCK Motor Startup counter' "
                              "(anulación del bloqueo de rearranque), según el informe de homologación.",
                              b.get("fuente", "") + "; CSV DIGSI 4 (CFC-Destination 04822)",
                              "La migración replica la intención del S4, pero con un alcance mayor: en SIPROTEC 5 "
                              "'>Emergency start' actúa sobre 66 y TAMBIÉN sobre la réplica térmica del 49 (S4 solo "
                              "bloqueaba el contador de arranques). Verificar con el plano CFC original si el permiso de "
                              "partida debe anular el bloqueo; si no, rutear solo a 66 o a una señal de usuario."))
        elif any("emergency start" in c.lower() for c in cfg) and "emergen" not in sen:
            h.append(_sev_row("Crítico", f"Entrada binaria BI {ch}",
                              f"El plano cablea '{b['senal']}', pero la configuración la usa como '>Emergency start'.",
                              b.get("fuente", ""),
                              "'>Emergency start' anula el bloqueo térmico de rearranque (49/66): con el partidor listo "
                              "siempre activo, el motor podría arrancar con la réplica térmica caliente. Rutear BI "
                              f"{ch} a una indicación propia (p. ej. señal de usuario 'Partidor listo') y asignar Emergency "
                              "start solo a un contacto dedicado si el proceso lo requiere."))
        elif not cfg:
            h.append(_sev_row("Medio", f"Entrada binaria BI {ch}",
                              f"El plano cablea '{b['senal']}' a BI{b['numero']} pero la configuración no la usa.",
                              b.get("fuente", ""),
                              "Rutear la entrada a una señal (indicación de usuario o posición del equipo asociado); si es "
                              "estado del banco de condensadores, usarla en la lógica de conexión del banco."))

    # --- Salidas binarias: lo que el S4 hacía y ya no se hace
    bo_cfg = _routes(gen, "BO")
    s4_bo = defaultdict(list)
    for r in s4.routes_to("Binary outputs"):
        s4_bo[r.channel].append(r.signal)
    notas = " ".join(ing.get("notas_plano", []) + ing.get("observaciones", [])).lower()
    for ch, sigs in s4_bo.items():
        cfg = " ".join(bo_cfg.get(f"1.{ch}", [])).lower()
        if any("condens" in s.lower() for s in sigs) and "condens" not in cfg:
            h.append(_sev_row("Alto", f"Salida binaria BO 1.{ch} (banco de condensadores)",
                              f"En S4 la BO{ch} conectaba el banco de condensadores ({', '.join(sigs)}, lógica CFC). En la "
                              f"configuración final la BO 1.{ch} hace: {', '.join(bo_cfg.get(f'1.{ch}', [])) or 'nada'}.",
                              "CSV DIGSI 4 (matriz) y nota de planos: " + ("conectar el banco cuando la bomba alcance su corriente nominal"
                                                                          if "condens" in notas else ""),
                              "Implementar en CFC de SIPROTEC 5: motor en marcha (Motor monitor) Y corriente ≥ I nominal "
                              "durante t → pulso de cierre del contactor del banco por una BO libre (o la indicada en el plano); "
                              "bloquear con el estado MXA (BI7/BI8) y con el disparo del motor."))
        if any("trip rtd" in s.lower() for s in sigs):
            # La referencia puede disparar mediante señales de usuario con nombres
            # heredados de S4, no necesariamente mediante "Temperature Sup".
            normal = lambda s: re.sub(r"\s+", "", s).casefold()
            esperadas = {normal(s) for s in sigs if "rtd" in s.lower()}
            enrutadas = {normal(r.signal.split(" > ")[-1]) for r in gen.routes
                        if r.kind == "BO" and r.channel == f"1.{ch}"}
            if esperadas and esperadas <= enrutadas:
                h.append(_sev_row("Medio", "Disparo por temperatura (RTD)",
                                  "Se encontraron las señales de usuario Trip RTD del S4 enrutadas a la BO esperada. "
                                  "El nombre distinto no significa ausencia de disparo.",
                                  f"CSV S4 y rutas del TEA-X: BO 1.{ch}",
                                  "Verificar las conexiones internas y la ejecución de CFC: la presencia de rutas "
                                  "no demuestra por sí sola la lógica de disparo."))
                continue
            rtd_trip = any("Temperature Sup" in r.signal and "Operate stage 2" in r.signal and r.kind == "BO"
                           for r in gen.routes) or (any("External_Trip" in f.type for f in gen.functions)
                                                    and any("RTD" in c.upper() for c in gen.cfc_charts))
            if not rtd_trip:
                h.append(_sev_row("Alto", "Disparo por temperatura (RTD)",
                                  f"En S4 la etapa 2 de los RTD disparaba el motor por CFC ({', '.join(s for s in sigs if 'rtd' in s.lower())} → BO{ch}). "
                                  "En la configuración final la etapa 2 solo enciende un LED y no hay ruta a disparo.",
                                  "CSV DIGSI 4: matriz BO y CFC-Source 'Trip RTD n'",
                                  "En SIPROTEC 5 la supervisión de temperatura no dispara por sí sola. Solución usada en la "
                                  "homologación de EESS (informe §3.14): plano CFC 'RTD_DISPARO' con OR de 'Operate stage 2' de "
                                  "los puntos 1–8 → función 'External trip 1' (Mode on, retardo 0 s) → disparo del interruptor "
                                  "(BO 1.1 y enclavamiento BO 1.3) con registro de falla."))

    # --- Datos de motor vs corriente nominal
    mot = ing.get("motor") or {}
    ir_sec, r_tc = fnum("4305"), (fnum("0204") or 0) / (fnum("0205") or 1)
    if mot.get("potencia_kw") and ir_sec and r_tc:
        u = (fnum("0202") or 0) * 1000 or mot.get("tension_v", 0)
        i_est = mot["potencia_kw"] * 1000 / (math.sqrt(3) * u * 0.88 * 0.96) if u else 0
        i_cfg = ir_sec * r_tc
        if i_est:
            dif = abs(i_cfg - i_est) / i_est
            h.append(_sev_row("Info" if dif < 0.1 else "Medio", "Datos del motor",
                              f"I nominal configurada {i_cfg:.1f} A; estimada desde el plano ({mot['potencia_kw']:g} kW, "
                              f"{u / 1000:g} kV, cosφ·η ≈ 0.85) ≈ {i_est:.0f} A (diferencia {dif:.0%}).",
                              "Plano (motor) y .dex 4305",
                              "Confirmar con la placa del motor: la corriente nominal es la base de 49, 48, 66 y load-jam."))
    tau = fnum("4203")
    if tau and mot.get("potencia_kw", 0) >= 1000 and tau < 10:
        h.append(_sev_row("Medio", "Sobrecarga térmica (49)",
                          f"Constante térmica de {tau:g} min para un motor de {mot['potencia_kw']:g} kW.",
                          ".dex 4203",
                          "Es baja para motores de MT de este tamaño (típico 20–60 min): validar con la curva de "
                          "límite térmico del fabricante (IEC 60255-149). Si es intencional, documentarlo."))

    # --- Contactor / fusible y sobrecorriente instantánea
    cont = ing.get("contactor") or {}
    i_gt = fnum("1204")
    if cont and i_gt and r_tc:
        h.append(_sev_row("Medio", "Coordinación contactor-fusible",
                          f"50/51 I> = {i_gt:g} A sec = {i_gt * r_tc:.0f} A prim, {v('1205')} s. Arranque: contactor "
                          f"{cont.get('tipo', '')} {cont.get('corriente_a', '')} A, fusible {cont.get('fusible', '')}.",
                          "Plano (contactor/fusible) y .dex 1204/1205",
                          "Con arranque por contactor, el relé no debe ordenar apertura con corrientes mayores a la capacidad "
                          "de corte del contactor: verificar que el fusible despeje antes (IEC 62271-106). Si no, bloquear "
                          "el disparo por encima de ese valor o subir el retardo."))

    # --- Comunicaciones / sincronización
    sync = s4.info.get("Time Synchronization", {}).get("Source of time synchronization", "")
    tiene_sntp = any("SNTP" in p for port in gen.ports for p in port.protocols)
    if "ntp" in sync.lower() and not tiene_sntp:
        h.append(_sev_row("Medio", "Sincronización horaria",
                          f"El S4 se sincronizaba por '{sync}', pero la configuración final no tiene SNTP.",
                          "CSV DIGSI 4 (Time Synchronization)",
                          "Configurar SNTP en el puerto Ethernet de estación (servidor de tiempo del sistema) para "
                          "registros y oscilografías con estampa de tiempo correcta."))
    for c in ing.get("comunicaciones", []):
        if "profibus" in c.lower():
            h.append(_sev_row("Medio", "Integración al SCADA",
                              f"El plano indica: {c}.",
                              "Plano unifilar",
                              "Definir el protocolo final hacia el PCS (IEC 61850 en el módulo Ethernet o Profibus DP con el "
                              "módulo correspondiente) y generar el mapa de señales; el .dex tenía EN100 (IEC 61850)."))
    h.sort(key=lambda r: SEV_ORDEN.get(r[0], 9))
    return h


def _mejoras(s4: S4Csv, ing: dict, gen: DeviceModel) -> list[list[str]]:
    presentes = _ansi_presentes(gen)
    pres_txt = lambda a: a in presentes or any(p.startswith(a) for p in presentes)
    sugerencias = {
        "46": ("Desequilibrio / secuencia negativa", "Protege el rotor de calentamiento por desequilibrio de tensiones/fases (IEEE C37.96). En S5: función 'Negative-sequence protection' en el grupo Motor."),
        "47": ("Secuencia de fases de tensión", "Evita arranques con rotación invertida. En S5: supervisión de secuencia de fases de tensión o 47."),
        "37": ("Subcorriente / pérdida de carga", "Detecta bomba en vacío o funcionamiento en seco. En S5: 'Undercurrent protection' (el S4 tenía 'Set Point I< alarm' en CFC)."),
        "27": ("Subtensión", "Disparo del motor por hueco de tensión prolongado para evitar la re-aceleración simultánea de motores (IEEE C37.96)."),
        "50N": ("Sobrecorriente de tierra", "Ya cubierta si existe 50N/51N sobre el toroidal."),
        "87N": ("Diferencial de tierra restringida", "No disponible en este equipo/aplicación de motor: confirmar con el diseño si corresponde a otro relé."),
    }
    out = []
    # Funciones del plano presentes en la configuración pero con todas sus etapas desactivadas.
    for f in gen.functions:
        ansi, desc, cat = classify(f)
        modos = [st.text().lower() for st in f.settings.values() if st.name == "Mode" and st.visible]
        if cat == "Protección" and modos and all(m == "off" for m in modos) and \
                any(a == ansi or ansi.startswith(a) for a in ing.get("funciones_en_plano", [])):
            out.append([f"ANSI {ansi} — {desc}", "Indicada en el plano; configurada pero con todas sus etapas desactivadas",
                        f"Evaluar activarla ({f.name}). Los umbrales del S4 ya quedaron migrados en las etapas; "
                        "revisar coordinación con el proceso (IEEE C37.96)."])
    for a in ing.get("funciones_en_plano", []):
        if a not in sugerencias or pres_txt(a):
            continue
        if a == "50N" and (pres_txt("50N") or any("Gnd_overcurrent" in f.type or "1ph_overcurrent" in f.type
                                                  for f in gen.functions)):
            continue
        if True:
            nombre, detalle = sugerencias[a]
            out.append([f"ANSI {a} — {nombre}", "Indicada en el plano unifilar y no configurada", detalle])
    reservas = (ing.get("reservas") or {})
    if s4.value("0182") in ("Disabled", "") and reservas.get("entradas_binarias"):
        out.append(["Supervisión del circuito de disparo (74TC)", "Deshabilitada en S4; hay BI de reserva "
                    f"({', '.join(f'BI{n}' for n in reservas['entradas_binarias'])})",
                    "Con 1 o 2 BI libres se puede supervisar la bobina/circuito de disparo (Trip-circuit supervision)."])
    out += [
        ["Estadística y monitoreo del motor", "Disponible en S5", "Activar contadores de arranques, tiempo de operación y registro de arranques (Motor statistics) para mantenimiento predictivo."],
        ["Ciberseguridad", "S5 incluye RBAC y registro de seguridad", "Activar control de acceso por roles y deshabilitar servicios no usados en los puertos Ethernet (IEC 62443/62351)."],
        ["Etiquetas de LED y pantalla", "Panel de LEDs definido por convención", "Imprimir las etiquetas de LED según la asignación final y revisar las páginas de pantalla del motor."],
    ]
    return out


def _cfc(s4: S4Csv) -> list[list[str]]:
    rows = []
    for tgt in ("CFC-Source", "CFC-Destination"):
        user = [r.signal for r in s4.routes_to(tgt) if not r.fno]
        if user:
            rows.append([tgt, ", ".join(dict.fromkeys(user))])
    return rows


def build(res: Resultado, ac: Aceptacion | None, s4: S4Csv, ing: dict, gen: DeviceModel,
          estado_gemini: str = "") -> Report:
    rep = Report("Pendientes, hallazgos y mejoras de la migración", f"{s4.device} (SIPROTEC 4)",
                 "Configuración SIPROTEC 5 generada", dt.datetime.now().strftime("%Y-%m-%d %H:%M"))

    s = rep.add("Estado de la migración")
    aplic = sum(p.estado == "aplicado" for p in res.pasos)
    items = [f"Ajustes escritos: **{aplic}** de {len(res.pasos)} reglas; rutas BI/BO/LED: **{sum(p.estado == 'aplicado' for p in res.rutas)}**."]
    if ac is not None:
        items.append(f"Prueba de aceptación frente a la referencia: **{'APROBADA' if ac.aprobada else 'NO APROBADA'}** — "
                     f"{ac.ajustes_iguales}/{ac.ajustes_comparados} ajustes comunes iguales; " +
                     ", ".join(f"{k}: {v}" for k, v in ac.resumen().items()) + ".")
    if estado_gemini:
        items.append(f"Lectura de planos: {estado_gemini}")
    s.ul(items)
    if ac is not None:
        for item in ac.items:
            if item.clase == "no comparable":
                s.note(item.detalle)
    s.note("Una configuración que coincide con la referencia no es necesariamente correcta: la sección de hallazgos "
           "compara contra los planos y el .dex, no contra la referencia.")

    s = rep.add("Pendientes para completar la configuración")
    if res.pendientes:
        s.ul(res.pendientes)
    if ac is not None:
        est = [i for i in ac.items if i.clase == "estructural"]
        grupos = defaultdict(list)
        for i in est:
            d = i.detalle.lower()
            k = ("lln0" if "lln0" in i.elemento.lower() else "agregar" if "agregar" in d else
                 "variante" if "variante" in d else "mover" if "grupo" in d else
                 "eliminar" if "eliminar" in d else "etapa")
            grupos[k].append(i)
        titulos = {"agregar": "Funciones a agregar", "eliminar": "Funciones a quitar o desactivar",
                   "variante": "Funciones con otra variante de librería", "mover": "Funciones a mover de grupo",
                   "etapa": "Etapas o bloques distintos", "lln0": "Estructura IEC 61850"}
        for k in ("agregar", "eliminar", "variante", "mover", "etapa", "lln0"):
            if grupos.get(k):
                s.h3(titulos[k])
                s.table(["Elemento", "Generado", "Referencia", "Acción"],
                        [[i.elemento, i.generado, i.referencia, i.detalle] for i in grupos[k]])
                s.p(f"**Cómo hacerlo:** {COMO[k]}")
    errores = [p for p in res.pasos if p.estado not in ("aplicado", "no aplica")]
    if errores:
        s.h3("Ajustes que no se pudieron aplicar")
        s.table(["Origen", "Valor", "Destino", "Motivo"],
                [[p.origen, p.valor_origen, p.destino, p.detalle] for p in errores])
        if any("no existe" in p.detalle for p in errores):
            s.p(f"**Cómo hacerlo:** {COMO['topologia']}" if res.perfil == "7SJ62→7SK82" else
                "**Cómo hacerlo:** verificar la función, el lado, la etapa y el punto de medida en la biblioteca del equipo destino.")
    from pathlib import Path
    mapping = Path(res.archivo_mapeo) if res.archivo_mapeo else MAPPING
    motor = res.perfil == "7SJ62→7SK82"
    usados = _origenes_mapeados(any(p.fuente == "convención" for p in res.pasos), mapping)
    descartes = {r["direccion"].lstrip("0"): r["motivo"] for r in _rows(DESCARTES)} if motor and DESCARTES.exists() else {}
    sin_regla = [p for p in s4.params if p.base not in usados and not p.address.startswith("Flx")
                 and p.section not in ("Device Configuration",)]
    revisar = [p for p in sin_regla if p.base not in descartes]
    descart = [p for p in sin_regla if p.base in descartes]
    if revisar:
        s.h3("Parámetros del .dex a revisar (sin regla ni motivo de descarte)")
        s.p(f"Quedan con el valor de la plantilla. Revisar cada parámetro y el perfil {mapping.name}; "
            "su ausencia de regla no demuestra ausencia de equivalente.")
        s.table(["Dirección", "Parámetro", "Valor S4", "Sección"],
                [[p.address, p.name, f"{p.value} {p.unit}".strip(), p.section] for p in revisar])
    if descart:
        s.h3("Parámetros del .dex descartados (con motivo)")
        s.table(["Dirección", "Parámetro", "Valor S4", "Motivo"],
                [[p.address, p.name, f"{p.value} {p.unit}".strip(), descartes[p.base]] for p in descart])
    flx = [p for p in s4.params if p.address.startswith("Flx")]
    if flx:
        s.h3("Funciones flexibles del S4")
        s.table(["Función", "Parámetro", "Valor"], [[p.section, p.name, f"{p.value} {p.unit}".strip()] for p in flx])
        s.p("**Cómo hacerlo:** reemplazar por la función nativa equivalente de SIPROTEC 5 (p. ej. df/dt → *81R Rate of "
            "frequency change*) o por una función flexible de S5; validar umbral y retardo.")
    cfc = _cfc(s4)
    if cfc:
        s.h3("Lógica CFC del S4 (no se migra automáticamente)")
        s.table(["Tipo", "Señales de usuario"], cfc)
        s.p("**Cómo hacerlo:** recuperar bloques, conexiones y orden de ejecución del CFC S4; reconstruirlos en "
            "DIGSI 5 o verificar una función nativa equivalente. Probar cada lógica con el modo test del equipo.")
    s.h3("Validación final")
    s.ul(["Importar el .teax en DIGSI 5 y ejecutar *Check consistency*; corregir advertencias de rango (los rangos dependen "
          "del TC y de la tensión nominal).",
          "Revisar los valores que DIGSI recalcula (relaciones, límites de recorte, números de secuencia).",
          "Prueba funcional con inyección secundaria de las funciones y matriz BI/BO/LED aplicables a este equipo contra los planos."])

    s = rep.add("Hallazgos: planos frente a .dex y configuración")
    h = _hallazgos(s4, ing, gen) if motor else []
    if h:
        s.table(["Severidad", "Tema", "Hallazgo", "Evidencia", "Recomendación"], h)
    else:
        s.p("No se han evaluado discrepancias de planos para este perfil." if not motor else
            "Sin discrepancias entre los planos y la configuración.")

    s = rep.add("Mejoras recomendadas para la configuración final")
    if motor:
        s.table(["Mejora", "Situación", "Detalle"], _mejoras(s4, ing, gen))
    else:
        s.p("Validar el perfil específico, los ajustes heredados, las conexiones, los rangos y la lógica de este equipo.")

    s = rep.add("Normas y guías de referencia")
    s.table(["Norma", "Uso en esta migración"], [list(n) for n in NORMAS] if motor else
            [["IEC 60255-1", "Requisitos comunes y ensayos de relés"],
             ["IEC 61850", "Ingeniería de modelo y comunicaciones, cuando corresponda"]])
    return rep
