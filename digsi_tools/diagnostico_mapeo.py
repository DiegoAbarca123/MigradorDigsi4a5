"""Distingue ausencia en la plantilla de una función disponible en la referencia."""
from __future__ import annotations

import pandas as pd

from .teax_writer import TeaxDoc


def diagnosticar(res, plantilla: bytes, referencia: bytes) -> pd.DataFrame:
    base, ref = TeaxDoc(plantilla), TeaxDoc(referencia)
    filas = []
    for p in res.pasos:
        if p.estado in ("aplicado", "no aplica") or not p.clave:
            continue
        fn, block, name, n, _ = p.clave
        n = 1 if n == "*" else int(n or 1)
        a, _ = base.find_setting(fn, block, name, n)
        b, where = ref.find_setting(fn, block, name, n)
        fa, fb = base.find_functions(fn), ref.find_functions(fn)
        if a is not None:
            estado = "Ajuste localizado: revisar conversión o validación"
        elif b is not None and fa:
            estado = "Función presente; etapa o variante distinta en plantilla"
        elif b is not None:
            estado = "Disponible en referencia, no instanciado en plantilla"
        elif fa or fb:
            estado = "Función localizada; ajuste sin correspondencia demostrada"
        else:
            estado = "Sin función correspondiente en estos dos archivos"
        filas.append({
            "origen S4": p.origen, "destino buscado": p.destino, "diagnóstico": estado,
            "tipos en plantilla": "; ".join(f.type for f in fa),
            "tipos en referencia": "; ".join(f.type for f in fb),
            "grupos en referencia": "; ".join(sorted({f.fg for f in fb})),
            "ubicación en referencia": where if b is not None else "",
            "motivo original": p.detalle,
        })
    return pd.DataFrame(filas)
