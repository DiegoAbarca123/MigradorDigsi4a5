"""Inventario del origen: una justificación no se cuenta como escritura realizada."""
from __future__ import annotations

import re
import pandas as pd
from .destinos_candidatos import candidato


def conflicto_conexion_vt(teax):
    if teax:
        from .teax_writer import TeaxDoc
        from .loaders import strip_ns
        doc = TeaxDoc(teax)
        funciones_vt = doc.find_functions(r"^FNType_MUVoltage_3ph$")
        ajuste, _ = doc.find_setting(r"^FNType_MUVoltage_3ph$", "VT 3-phase", "VT connection")
        if len(funciones_vt) == 1 and ajuste is not None:
            puntos = [x for x in doc.root.iter() if strip_ns(x.tag) == "MeasuringPoint"
                      and x.get("fnRef") == funciones_vt[0].el.get("id")]
            if len(puntos) == 1 and puntos[0].get("connectionType"):
                declarado = puntos[0].get("connectionType")
                escrito = doc.current(ajuste)
                normal = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
                if normal(declarado) != normal(escrito):
                    return (f"El ajuste VT connection es {escrito}, pero el punto de medida declara "
                            f"{declarado}; también deben verificarse canales y conexiones.")
    return ""


def construir(s4, res, motivos=None):
    motivos = motivos or {}
    filas = []
    conflicto_vt = conflicto_conexion_vt(res.teax)
    for parametro in s4.params:
        relacionados = []
        for p in res.pasos:
            origenes = ([p.origen[6:]] if p.origen.startswith("texto:") else
                        [p.origen[7:].split("&")[0]] if p.origen.startswith("ciclos:") else
                        p.origen[7:].split("&") if p.origen.startswith("estado:") else
                        re.findall(r"\b\d{4}\b", p.origen) if p.origen.startswith("=") else [p.origen])
            if any(s4.param(o) is parametro for o in origenes):
                relacionados.append(p)
        aplicados = [p for p in relacionados if p.estado == "aplicado"]
        fallidos = [p for p in relacionados if p.estado not in ("aplicado", "no aplica")]
        estado = ("Aplicación parcial o fallida" if fallidos else "Escrito mediante reglas" if aplicados
                  else "No aplicable según reglas" if relacionados else "Sin transferencia directa")
        if parametro.base == "213" and conflicto_vt and aplicados:
            estado = "Aplicación parcial o fallida"
        filas.append({"dirección": parametro.address, "grupo": parametro.group,
                      "parámetro": parametro.name, "valor S4": parametro.value, "unidad": parametro.unit,
                      "estado": estado, "destinos escritos": " | ".join(p.destino for p in aplicados),
                      "detalle de reglas": " | ".join([p.detalle for p in relacionados] +
                                                        ([conflicto_vt] if parametro.base == "213" and conflicto_vt else [])),
                      "justificación previa (no acredita transferencia)": motivos.get(parametro.base, ""),
                      **(candidato(parametro.address, s4.mlfb)
                         if estado != "Escrito mediante reglas" else {})})
    # No inferir correspondencia de señales por parecido de nombres o número de canal.
    rutas = [{"tipo S4": r.target, "señal S4": r.signal, "número S4": r.fno, "asignación S4": r.code,
              "estado": "Sin trazabilidad individual de transferencia S4 → S5"} for r in s4.routes]
    hojas = {"Parámetros de origen": pd.DataFrame(filas), "Asignaciones de origen": pd.DataFrame(rutas)}
    from .equivalencias_funcionales import revisar
    hojas.update(revisar(s4, res, hojas["Parámetros de origen"]))
    return hojas
