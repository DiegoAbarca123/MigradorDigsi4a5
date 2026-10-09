"""Informe de la migración .dex -> .teax: origen de cada valor, rutas, pendientes y aceptación."""
from __future__ import annotations

from dataclasses import asdict

import pandas as pd

from .aceptacion import Aceptacion
from .export import _write_sheets
from .migracion_dex import Resultado


def frames(res: Resultado, ac: Aceptacion | None, s4_info: dict[str, str], planos: dict) -> dict[str, pd.DataFrame]:
    pasos = pd.DataFrame([asdict(p) for p in res.pasos])
    rutas = pd.DataFrame([asdict(p) for p in res.rutas])
    resumen = [
        ("Equipo S4", s4_info.get("Equipo", "")), ("MLFB S4", s4_info.get("MLFB", "")),
        ("Firmware S4", s4_info.get("Firmware", "")),
        ("Ajustes escritos", int((pasos["estado"] == "aplicado").sum()) if not pasos.empty else 0),
        ("Ajustes no aplicados (ver hoja Pendientes)", int((~pasos["estado"].isin(["aplicado", "no aplica"])).sum()) if not pasos.empty else 0),
        ("Rutas escritas", int((rutas["estado"] == "aplicado").sum()) if not rutas.empty else 0),
    ]
    if not pasos.empty:
        for fuente, n in pasos[pasos["estado"] == "aplicado"]["fuente"].value_counts().items():
            resumen.append((f"  origen: {fuente}", int(n)))
    if ac is not None:
        resumen += [("Prueba de aceptación", "APROBADA" if ac.aprobada else "NO APROBADA"),
                    ("Ajustes comunes iguales a la referencia", f"{ac.ajustes_iguales} / {ac.ajustes_comparados}")]
        resumen += [(f"  {k}", v) for k, v in ac.resumen().items()]
    sheets = {"Resumen": pd.DataFrame(resumen, columns=["Campo", "Valor"])}
    sheets["Ajustes migrados"] = pasos[pasos["estado"] == "aplicado"] if not pasos.empty else pasos
    pend = pasos[~pasos["estado"].isin(["aplicado", "no aplica"])] if not pasos.empty else pasos
    sheets["No aplica (no disponible S4)"] = pasos[pasos["estado"] == "no aplica"] if not pasos.empty else pasos
    sheets["Pendientes"] = pend
    sheets["Enrutamiento"] = rutas
    if ac is not None:
        sheets["Aceptación"] = pd.DataFrame([asdict(i) for i in ac.items])
        estruct = [i for i in ac.items if i.clase == "estructural"]
        sheets["Acciones en DIGSI 5"] = pd.DataFrame(
            [(i.elemento, i.generado, i.referencia, i.detalle) for i in estruct],
            columns=["Elemento", "Generado", "Referencia", "Acción"])
    flat = [(k, str(v)) for k, v in planos.items() if not k.startswith("_")]
    sheets["Ingeniería planos"] = pd.DataFrame(flat, columns=["Dato", "Valor"])
    return sheets


def excel(res: Resultado, ac: Aceptacion | None, s4_info: dict[str, str], planos: dict) -> bytes:
    return _write_sheets(frames(res, ac, s4_info, planos))
