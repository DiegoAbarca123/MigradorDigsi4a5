"""Auditoría completa de ajustes de una migración (.dex -> .teax), con o sin referencia.

Hojas:
  1. Migrados vs referencia: cada regla aplicada -> valor S4, valor esperado (recalculado), valor escrito, valor de la
     plantilla y valor de la referencia en el MISMO ajuste.
  2. Cambios de la referencia no cubiertos: ajustes que el ingeniero cambió en la referencia respecto de la plantilla
     y que el .teax generado todavía no tiene (lo "pasado por alto").
  3. Solo en la referencia: ajustes/etapas/funciones que la referencia tiene y el generado no (a crear en DIGSI 5),
     con su valor.
  4. Solo en el generado: ajustes migrados en etapas/funciones que la referencia no tiene (no comparables; se
     validan solo contra el .dex).
  5. Parámetros S4 no migrados: con el motivo de descarte o "revisar".
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import pandas as pd

from .aceptacion import CALCULADOS, METADATOS
from .digsi4_csv import S4Csv
from .loaders import load_bytes
from .migracion_dex import Resultado, aplicar_regla, factor_primario, TIERRA_S4
from .teax_diff import same_value
from .teax_model import build
from .teax_report import pair_functions
from .teax_writer import TeaxDoc


@dataclass
class Auditoria:
    hojas: dict[str, pd.DataFrame] = field(default_factory=dict)
    resumen: dict[str, int] = field(default_factory=dict)

    @property
    def problemas(self) -> int:
        return self.resumen.get("Escrito ≠ recalculado", 0) + self.resumen.get("Escrito ≠ referencia", 0) + \
            self.resumen.get("Cambios de la referencia no cubiertos", 0)


def _val(doc: TeaxDoc | None, clave: tuple) -> tuple[str | None, dict]:
    if doc is None:
        return None, {}
    fn, blk, name, n, _ = clave
    el, _ = doc.find_setting(fn, blk, name, 1 if n == "*" else int(n or 1))
    if el is None:
        return None, {}
    return doc.current(el), doc._meta(el)


def _igual(a: str | None, b: str | None) -> bool:
    if a is None or b is None:
        return False
    return a.strip().lower() == b.strip().lower() or same_value(a, b)


def _texto_enum(doc: TeaxDoc, meta: dict, v: str | None) -> str | None:
    """Nombre interno -> el que muestra DIGSI (para que la tabla se lea como en pantalla)."""
    if v is None or not meta.get("enumName"):
        return v
    disp = next((d for i, d in doc.enums.get(meta["enumName"], []) if i == v), None)
    return f"{v} ({disp})" if disp and disp != v else v


def _referencia_en_modo_generado(p, s4: S4Csv, gen: TeaxDoc, ref: TeaxDoc,
                                valor: str, modo_gen: str, modo_ref: str) -> tuple[str | None, str]:
    """Normaliza solo reglas dimensionales cuyo circuito se conoce desde el origen S4.

    Usa el TC/TP del archivo en secundarios; nunca la relación del otro equipo.
    Los ajustes heredados y las tensiones residuales quedan fuera de este cálculo.
    """
    if modo_gen == modo_ref and modo_gen != "desconocido":
        return valor, ""
    fn, blk, name, n, _ = p.clave
    unit = gen.base_unit(fn, blk, name, 1 if n == "*" else int(n or 1))
    if unit not in ("A", "V") or name.startswith("Rated"):
        return valor, ""
    if "desconocido" in (modo_gen, modo_ref):
        return None, "modo de valores desconocido"
    factor, _ = factor_primario(p.origen, unit, s4, name)
    # No asumir que literales, datos derivados de placa o valores MAX son umbrales.
    if factor is None or factor == 1.0:
        return None, "conversión de unidad no demostrada para esta regla"
    import re
    dirs = [d.lstrip("0") for d in re.findall(r"\b\d{4}\b", p.origen)]
    doc = ref if modo_ref == "secundario" else gen
    if unit == "A":
        ground = any(TIERRA_S4.match(d) for d in dirs)
        independiente = ground and any(
            doc.parent[f.el].get("applicationLibItemName") == "FGType_StandardUI_1ph"
            for f in doc.find_functions(fn))
        if independiente:
            a, _ = doc.find_setting("MUCurrent_1ph", "General", "Rated primary current")
            b, _ = doc.find_setting("MUCurrent_1ph", "General", "Rated secondary current")
        else:
            a, _ = doc.find_setting("MUCurrent_3ph", "CT 4" if ground else "CT 3-phase",
                                    "Rated primary current")
            b, _ = doc.find_setting("MUCurrent_3ph", "CT 3-phase", "Rated secondary current", 2 if ground else 1)
    else:
        a, _ = doc.find_setting("MUVoltage_3ph", "VT 3-phase", "Rated primary voltage")
        b, _ = doc.find_setting("MUVoltage_3ph", "VT 3-phase", "Rated secondary voltage")
    try:
        ratio = float(doc.current(a)) / float(doc.current(b).removesuffix("A"))
        if ratio <= 0:
            raise ValueError("relación no positiva")
        v = float(valor) * ratio if modo_ref == "secundario" else float(valor) / ratio
        return f"{v:.10g}", f"{modo_ref} → {modo_gen}, relación TC/TP {ratio:g}"
    except (TypeError, ValueError, ZeroDivisionError):
        return None, "no se pudo determinar la relación TC/TP del archivo en secundarios"


def auditar(s4: S4Csv, res: Resultado, plantilla: bytes, referencia: bytes | None = None,
            motivos_descarte: dict[str, str] | None = None, mapeados: set[str] | None = None) -> Auditoria:
    from .aceptacion import justificacion
    justificadas = []  # No heredar excepciones específicas de EESS.
    gen, tpl = TeaxDoc(res.teax), TeaxDoc(plantilla)
    ref = TeaxDoc(referencia) if referencia else None
    modo_gen = res.modo_valores
    modo_ref = ref.modo_valores()[0] if ref else ""
    au = Auditoria()

    # ---- 1. Cada regla: esperado (recalculado desde el CSV) vs escrito vs plantilla vs referencia
    filas = []
    conv_dest = {}
    for p in res.pasos:
        if p.clave and p.fuente == "convención" and p.estado == "aplicado":
            conv_dest[p.clave[:3]] = p.valor
    for p in res.pasos:
        if not p.clave:
            continue
        fn, blk, name, n, regla = p.clave
        esperado = None
        if p.valor_origen not in ("", None):
            try:
                esperado = aplicar_regla(regla, p.valor_origen)
                if p.factor != 1.0 and esperado not in (None, "MAX", "∞"):
                    esperado = f"{float(esperado) * p.factor:.10g}"  # plantilla en valores primarios
            except Exception:
                esperado = None
        v_gen, meta = _val(gen, p.clave)
        v_tpl, _ = _val(tpl, p.clave)
        v_ref, meta_ref = _val(ref, p.clave)
        if p.estado == "no aplica":
            control = "no aplica: " + p.detalle
        elif p.estado != "aplicado":
            control = "no aplicado: " + p.detalle
        elif p.fuente != "convención" and p.clave[:3] in conv_dest and not _igual(v_gen, esperado):
            control = f"sobrescrito por convención ({conv_dest[p.clave[:3]]})"
        elif esperado == "MAX":
            control = "OK (∞ → máximo del rango)" if _igual(v_gen, meta.get("maxValue")) else "Escrito ≠ recalculado"
        elif esperado is None or _igual(v_gen, esperado):
            control = "OK"
        elif regla.startswith("limitar"):
            control = f"OK (ajustado al rango: {p.valor_origen} → {v_gen})"
        else:
            # Diferencia por redondeo al paso del ajuste (stepSize): se informa pero no es error.
            try:
                step = float(meta.get("stepSize") or 0)
                ok_step = step and abs(float(v_gen) - float(esperado)) <= step / 2 + 1e-9
            except (TypeError, ValueError):
                ok_step = False
            control = (f"OK (redondeado al paso {meta.get('stepSize')})" if ok_step else "Escrito ≠ recalculado")
        normalizado, conversion = v_ref, ""
        if ref is not None and v_ref is not None:
            normalizado, conversion = _referencia_en_modo_generado(p, s4, gen, ref, v_ref, modo_gen, modo_ref)
        if ref is None:
            vs_ref = "sin referencia"
        elif v_ref is None:
            vs_ref = "la referencia no tiene este ajuste"
        elif normalizado is None:
            vs_ref = "no comparable: " + conversion
        else:
            motivo = justificacion(f"{fn} > {blk} > {name}", justificadas)
            vs_ref = ("= referencia" if _igual(v_gen, normalizado) else
                      f"≠ referencia (justificado: {motivo})" if motivo else "Escrito ≠ referencia")
        filas.append({
            "fuente": p.fuente, "origen": p.origen, "valor S4 / origen": p.valor_origen, "regla": regla,
            "destino": f"{fn} > {blk} > {name}" + (f" [{n}]" if n not in ("1", "") else ""),
            "esperado": esperado, "escrito": _texto_enum(gen, meta, v_gen), "plantilla (antes)": _texto_enum(tpl, meta, v_tpl),
            "referencia": _texto_enum(ref, meta_ref, v_ref) if ref else "", "control vs CSV": control,
            "referencia en modo generado": normalizado, "conversión referencia": conversion,
            "vs referencia": vs_ref, "nota": p.nota,
        })
    h1 = pd.DataFrame(filas)
    au.hojas["Migrados vs referencia"] = h1

    # ---- 2-4. Comparación estructural generado / plantilla / referencia
    mg = build(load_bytes("generado.teax", res.teax))
    mt = build(load_bytes("plantilla.teax", plantilla))
    no_cubiertos, solo_ref, solo_gen = [], [], []
    if ref is not None:
        mr = build(load_bytes("referencia.teax", referencia))
        # Diferencias que siguen entre generado y referencia, indexadas por (función ref, bloque, ajuste)
        pendientes = {}
        for p in pair_functions(mg, mr):
            if p.a and p.b:
                for blk, name, va, vb in p.diffs:
                    pendientes[(p.b.name, blk, name)] = (va, vb)
            if p.b is not None:
                for blk, sets in (p.only_b.items() if p.a else
                                  [(s.block, [s]) for s in p.b.settings.values()]):
                    for s in sets:
                        solo_ref.append({"función (referencia)": f"{p.b.fg} > {p.b.name}", "bloque": blk or "General",
                                         "ajuste": s.name, "valor en la referencia": s.text(),
                                         "situación": "la función no existe en el generado" if p.a is None
                                         else "la etapa/ajuste no existe en el generado"})
            if p.a is not None:
                for blk, sets in (p.only_a.items() if p.b else
                                  [(s.block, [s]) for s in p.a.settings.values()]):
                    for s in sets:
                        vuid = f"{p.a.vuid}.{s.rel}" if p.a.vuid and not s.rel.startswith(p.a.vuid) else s.rel
                        origen = ("migración (.dex/plano/convención)" if vuid.split("#")[0] in res.escritos
                                  else "plantilla (sin verificar contra el .dex)")
                        solo_gen.append({"función (generado)": f"{p.a.fg} > {p.a.name}", "bloque": blk or "General",
                                         "ajuste": s.name, "valor generado": s.text(), "origen del valor": origen,
                                         "situación": "la función no existe en la referencia" if p.b is None
                                         else "la etapa/ajuste no existe en la referencia"})
        # Cambios del ingeniero (plantilla -> referencia) y si el generado los tiene
        for p in pair_functions(mt, mr):
            if not (p.a and p.b):
                continue
            for blk, name, vt, vr in p.diffs:
                if name in CALCULADOS or name in METADATOS:
                    continue
                sigue = pendientes.get((p.b.name, blk, name))
                motivo = justificacion(f"{p.b.fg} > {p.b.name} > {blk} > {name}", justificadas) if sigue else None
                no_cubiertos.append({
                    "función": f"{p.b.fg} > {p.b.name}", "bloque": blk or "General", "ajuste": name,
                    "plantilla": vt, "referencia (ingeniero)": vr, "generado": sigue[0] if sigue else vr,
                    "estado": ("REVISAR: modos distintos, comparación sin normalizar" if modo_gen != modo_ref else
                               f"distinto, justificado: {motivo}" if motivo else "NO CUBIERTO") if sigue
                    else "cubierto por la migración"})
    h2 = pd.DataFrame(no_cubiertos)
    au.hojas["Cambios referencia (cobertura)"] = h2
    au.hojas["Solo en la referencia"] = pd.DataFrame(solo_ref)
    au.hojas["Solo en el generado"] = pd.DataFrame(solo_gen)

    # ---- 5. Parámetros S4 no migrados
    mapeados = mapeados or set()
    motivos = motivos_descarte or {}
    sin = [{"dirección": p.address, "parámetro": p.name, "valor S4": f"{p.value} {p.unit}".strip(),
            "sección": p.section, "motivo": motivos.get(p.base, "REVISAR: sin regla ni motivo")}
           for p in s4.params if p.base not in mapeados and not p.address.startswith("Flx")
           and p.section != "Device Configuration"]
    au.hojas["Parámetros S4 no migrados"] = pd.DataFrame(sin)

    # ---- Resumen
    cnt = lambda df, col, val: int((df[col] == val).sum()) if not df.empty and col in df else 0
    pre = lambda df, col, pref: int(df[col].astype(str).str.startswith(pref).sum()) if not df.empty and col in df else 0
    au.resumen = {
        "Reglas auditadas": len(h1),
        "Reglas aplicadas equivalentes a referencia": sum(
            p.estado == "aplicado" and row["vs referencia"] == "= referencia"
            for p, row in zip((p for p in res.pasos if p.clave), filas)),
        "OK frente al CSV (recalculado)": pre(h1, "control vs CSV", "OK"),
        "Escrito ≠ recalculado": cnt(h1, "control vs CSV", "Escrito ≠ recalculado"),
        "No aplicados": pre(h1, "control vs CSV", "no aplicado"),
        "= referencia": cnt(h1, "vs referencia", "= referencia"),
        "Escrito ≠ referencia": cnt(h1, "vs referencia", "Escrito ≠ referencia"),
        "Reglas no comparables con referencia": pre(h1, "vs referencia", "no comparable:"),
        "Diferencias globales pendientes de normalizar": pre(h2, "estado", "REVISAR: modos distintos"),
        "≠ referencia con justificación": pre(h1, "vs referencia", "≠ referencia (justificado"),
        "Sin ajuste equivalente en la referencia": cnt(h1, "vs referencia", "la referencia no tiene este ajuste"),
        "Cambios de la referencia cubiertos": cnt(h2, "estado", "cubierto por la migración"),
        "Cambios de la referencia no cubiertos": cnt(h2, "estado", "NO CUBIERTO"),
        "Cambios de la referencia no aplicados con justificación": pre(h2, "estado", "distinto, justificado"),
        "Ajustes solo en la referencia (crear en DIGSI 5)": len(solo_ref),
        "Ajustes solo en el generado (sin referencia)": len(solo_gen),
        "  de ellos con valor migrado": sum(1 for x in solo_gen if x["origen del valor"].startswith("migración")),
        "  de ellos con valor de plantilla (sin verificar)": sum(1 for x in solo_gen if x["origen del valor"].startswith("plantilla")),
        "Parámetros S4 no migrados": len(sin),
        "  de ellos sin motivo (revisar)": sum(1 for x in sin if x["motivo"].startswith("REVISAR")),
    }
    return au


def excel(au: Auditoria) -> bytes:
    from .export import _write_sheets
    res = pd.DataFrame(list(au.resumen.items()), columns=["Control", "Cantidad"])
    return _write_sheets({"Resumen": res, **au.hojas})
