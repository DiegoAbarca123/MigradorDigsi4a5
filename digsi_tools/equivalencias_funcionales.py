"""Revisión de correspondencias múltiples sin confundir indicios con transferencia."""
from __future__ import annotations

import re

import pandas as pd

from .loaders import strip_ns
from .teax_writer import TeaxDoc

COMPATIBLE = "Compatible por estructura (alcance limitado)"
PARCIAL = "Indicio parcial; equivalencia no demostrada"
PENDIENTE = "Equivalencia no demostrada"

_DESHABILITADAS = {
    "115": (r"(?:dir.*(?:3ph|phase)|(?:3ph|phase).*dir).*overcurrent|dir.*(?:ocp|oc_3ph)",
            "Sobrecorriente direccional de fase no instanciada; se usa sobrecorriente de fase no direccional."),
    "116": (r"dir.*(?:gnd_overcurrent|earth_overcurrent|oc_gnd)|(?:gnd_overcurrent|earth_overcurrent).*dir",
            "Sobrecorriente direccional de tierra convencional no instanciada. La función sensible 67Ns es otra función y conserva su estado S4."),
    "170": (r"CBF|BFP|BreakerFailure|Breaker_Failure|RBRF", "Protección de fallo de interruptor no identificada como función/bloque instanciado."),
    "172": (r"Wear|CB_Duty|BreakerDuty|SCBR", "Supervisión de desgaste no identificada como función/bloque instanciado."),
    "182": (r"TCS|TripCircuit|Trip_Circuit", "Supervisión del circuito de disparo no identificada como función/bloque instanciado."),
}


def _valor(doc, funcion, bloque, nombre):
    el, _ = doc.find_setting(funcion, bloque, nombre)
    return doc.current(el) if el is not None else "no localizado"


def revisar(s4, res, cobertura):
    """Devuelve evidencias del archivo, no una aceptación funcional del equipo."""
    combinaciones = [{"orígenes S4": p.origen[7:].replace("&", " + "),
                      "valores S4": p.valor_origen, "destino S5": p.destino,
                      "valor escrito": p.valor, "regla": p.clave[4] if p.clave else ""}
                     for p in res.pasos if p.estado == "aplicado" and p.origen.startswith("estado:")
                     and len(p.origen[7:].split("&")) > 1]
    pendientes = cobertura[cobertura["estado"] != "Escrito mediante reglas"] if not cobertura.empty else cobertura
    doc = TeaxDoc(res.teax) if res.teax else None
    # Funciones sin Setting (p. ej. Energy) no figuran en TeaxDoc.functions.
    estructuras = ([e for e in doc.root.iter() if strip_ns(e.tag) in {"Function", "FunctionBlock"}]
                   if doc is not None else [])
    tipos = {e.get("applicationLibItemName", "") for e in estructuras}
    perfil = (doc is not None and s4.mlfb.startswith("7SJ62") and any(
        strip_ns(e.tag) == "HardwareUnit" and e.get("productCode", "").startswith("7SK82") for e in doc.root.iter()))
    filas = []
    for _, r in pendientes.iterrows():
        p = s4.param(str(r["dirección"]))
        estado, evidencia = PENDIENTE, "No se ha demostrado que otro ajuste reproduzca el comportamiento completo."
        limite = str(r.get("verificación pendiente", "Requiere evidencia adicional."))
        if perfil and p is not None:
            if p.base in _DESHABILITADAS and p.value == "Disabled":
                patron, descripcion = _DESHABILITADAS[p.base]
                coincidencias = [e.get("applicationLibItemName", "") for e in estructuras
                                 if re.search(patron, e.get("applicationLibItemName", ""), re.I)]
                ancla = ("FNType_3ph_overcurrent_3pol" in tipos if p.base == "115" else
                         "FNType_Gnd_overcurrent" in tipos if p.base == "116" else
                         "FNType_FN0_FGMotor" in tipos)
                if not coincidencias and ancla:
                    estado, evidencia = COMPATIBLE, descripcion
                    limite = ("Compatibilidad de disponibilidad en el inventario exportado, usando identificadores del perfil. "
                              "No acredita un campo escrito, no cubre lógica CFC equivalente ni valida todas las denominaciones de otra versión.")
                else:
                    evidencia = "Instancias a revisar: " + ", ".join(coincidencias) if coincidencias else "Falta la estructura de anclaje del perfil."
            elif p.base == "250" and p.value == "OFF":
                fns = doc.find_functions(r"^FNType_MUCurrent_3ph$")
                puntos = [e for e in doc.root.iter() if strip_ns(e.tag) == "MeasuringPoint"
                          and len(fns) == 1 and e.get("fnRef") == fns[0].el.get("id")]
                fases = {c.get("content") for e in puntos for c in e if strip_ns(c.tag) == "SourceRef" and c.get("targetId")}
                if {"IA", "IB", "IC"} <= fases and "FNType_3ph_overcurrent_3pol" in tipos:
                    estado = COMPATIBLE
                    evidencia = "Función 3ph_overcurrent_3pol con punto I-3ph que recibe IA, IB e IC. S4 0250 OFF conserva las tres fases, incluida L2 (manual S4 pp.47 y 74)."
                    limite = "Selección trifásica representada por tipo de función y entradas; comprobar bloqueos/interacciones e inyección. No es una escritura individual de 0250."
            elif p.base == "240" and p.value == "NO":
                if "FNType_MUVoltage_1ph" not in tipos and "FNType_MUVoltage_3ph" in tipos:
                    estado, evidencia = PARCIAL, "No se instancia MUVoltage_1ph y existe MUVoltage_3ph. Esto respalda la selección de medición, pero no demuestra por sí solo las conexiones."
            elif p.base == "280" and p.value == "NO":
                conexion = _valor(doc, "MUCurrent_3ph", "CT 3-phase", "CT connection")
                if conexion == "3-phase + IN-separate":
                    estado, evidencia = PARCIAL, "CT connection = 3-phase + IN-separate. Un IN separado no demuestra por sí solo equivalencia de la supervisión rápida de suma Holmgreen."
            elif p.base == "8315":
                energias = [e for e in estructuras if e.get("applicationLibItemName") == "FNType_OMV_Energy_3ph"]
                if energias:
                    n = sum(strip_ns(e.tag) == "Setting" for e in energias[0].iter())
                    estado, evidencia = PARCIAL, f"Existe FNType_OMV_Energy_3ph, con {n} ajustes Setting. Su presencia no prueba la escala Standard del contador S4."
                    limite = "S4 p.357 distingue Standard, 10 y 100. S5 p.1139 describe contadores y transmisión; no confundir resolución con Energy restore/interval."
            elif p.base == "402" and "FNType_RECORDER_DEF" in tipos:
                estado, evidencia = PARCIAL, "Hay un registrador central y ajustes de inicio/almacenamiento. El manual S5 pp.105-109 los distingue del alcance y de los canales registrados."
                limite = "Verificar agrupación de eventos y señales de registro; Start with pickup y Store with trip no prueban el alcance Power System fault."
        filas.append({"dirección": r["dirección"], "parámetro S4": r["parámetro"],
                      "valor S4": r["valor S4"], "revisión": estado,
                      "evidencia en archivo/manual": evidencia, "límite o comprobación pendiente": limite})
    hallazgos = []
    if perfil:
        for fn in doc.find_functions(r"^FNType_MUVoltage_3ph$"):
            ajuste = _valor(doc, r"^FNType_MUVoltage_3ph$", "VT 3-phase", "VT connection")
            for punto in doc.root.iter():
                if strip_ns(punto.tag) == "MeasuringPoint" and punto.get("fnRef") == fn.el.get("id"):
                    declarado = punto.get("connectionType", "")
                    normal = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
                    if declarado and ajuste != "no localizado" and normal(declarado) != normal(ajuste):
                        hallazgos.append({"tema": "Coherencia de conexión TP en el TEA-X",
                                          "ajuste VT connection": ajuste, "MeasuringPoint connectionType": declarado,
                                          "conclusión": "Declaraciones diferentes en el archivo. Comprobar su resolución al importar en DIGSI 5 antes de acreditar equivalencia de conexiones."})
    return {"Equivalencias pendientes": pd.DataFrame(filas),
            "Combinaciones S4 a S5": pd.DataFrame(combinaciones),
            "Hallazgos equivalencias": pd.DataFrame(hallazgos)}


def agregar_al_informe(rep, hojas):
    s = rep.add("Revisión de equivalencias múltiples y estructurales")
    s.p("Varios parámetros S4 pueden determinar un ajuste S5; otras opciones se representan por estructuras. "
        "Esta revisión conserva el conteo de escritura y los pendientes. Compatible por estructura es una "
        "observación limitada del archivo, no una equivalencia funcional validada en DIGSI 5 ni mediante inyección.")
    for titulo, frame in hojas.items():
        if frame.empty:
            continue
        s.h3(titulo)
        if titulo == "Equivalencias pendientes":
            s.ul([f"{estado}: {n}" for estado, n in frame["revisión"].value_counts().items()])
        s.table(list(frame.columns), frame.fillna("").astype(str).values.tolist())
