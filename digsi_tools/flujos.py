"""Flujos completos (usados por la interfaz y por la línea de comandos).

Cada ejecución deja una carpeta autocontenida en trabajos/ (ver trabajos.py).
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from . import (aceptacion, auditoria, digsi4_csv, export, gemini, informe_migracion, migracion_dex, migracion_export, planos_vision,
               reporte_pendientes, teax_diff, teax_model, teax_report, trabajos)
from .loaders import load_bytes

Archivo = tuple[str, bytes]


@dataclass
class Migracion:
    carpeta: Path
    res: migracion_dex.Resultado
    ac: aceptacion.Aceptacion | None
    rep_comp: teax_report.Report | None
    rep_pend: teax_report.Report
    rep_mig: teax_report.Report | None
    excel: bytes
    equipo: str
    auditoria: auditoria.Auditoria | None = None
    hallazgos_altos: list[list[str]] = field(default_factory=list)


def leer_planos(planos: list[Archivo], objetivo: str, rele: str = "", log=print, modo: str = "fusionado"):
    """Devuelve (ingeniería consolidada, extracciones por plano, estadísticas de Gemini)."""
    gemini.reset_stats()
    cons, ext = planos_vision.analyze(planos, objetivo, rele, log=log, modo=modo)
    return cons, ext, list(gemini.STATS)


def ejecutar_migracion(csv: Archivo, plantilla: Archivo, ing: dict, dex: Archivo | None = None,
                       referencia: Archivo | None = None, planos: list[Archivo] | None = None,
                       extracciones: list[dict] | None = None, gemini_stats: list[dict] | None = None,
                       usar_convenciones: bool = True, estado_planos: str = "",
                       documentos: list[Archivo] | None = None,
                       fuentes_funciones: list[Archivo] | None = None,
                       funciones_agregar: list[str] | None = None) -> Migracion:
    s4 = digsi4_csv.load_csv_bytes(csv[1])
    dx = digsi4_csv.parse_dex(dex[1]) if dex else None
    conv = migracion_dex.CONV if usar_convenciones else None
    rutas = migracion_dex.CONV_RUTAS if usar_convenciones else None
    agregadas, errores_fn = [], []
    tpl_bytes = plantilla[1]
    if fuentes_funciones and funciones_agregar:  # EXPERIMENTAL: funciones copiadas de otros .teax
        from . import funciones
        tpl_bytes, agregadas, errores_fn = funciones.agregar_funciones(tpl_bytes, fuentes_funciones, funciones_agregar)
    res = migracion_dex.migrar(s4, ing, tpl_bytes, convenciones=conv, rutas=rutas)
    res.funciones_agregadas, res.errores_funciones = agregadas, errores_fn
    equipo = s4.device or Path(csv[0]).stem
    gen = teax_model.build(load_bytes(f"{equipo}_migrado.teax", res.teax))
    ac = rep_comp = None
    if referencia:
        ref = teax_model.build(load_bytes(referencia[0], referencia[1]))
        ac = aceptacion.evaluar(gen, ref)
        rep_comp = teax_report.build_report(gen, ref)
    info = {"MLFB": dx.mlfb if dx else s4.mlfb, "Firmware": dx.firmware if dx else "",
            "Plantilla": plantilla[0], "Referencia": referencia[0] if referencia else "",
            "Convenciones": "sí" if usar_convenciones else "no"}
    if not estado_planos:
        estado_planos = (f"{len(extracciones)} planos leídos con Gemini" if extracciones else
                         "ingeniería de planos cargada desde JSON")
    rep_pend = reporte_pendientes.build(res, ac, s4, ing, gen, estado_planos)
    excel = migracion_export.excel(res, ac, {"Equipo": equipo, **info}, ing)
    descartes = ({r["direccion"].lstrip("0"): r["motivo"] for r in migracion_dex._rows(reporte_pendientes.DESCARTES)}
                 if reporte_pendientes.DESCARTES.exists() else {})
    au = auditoria.auditar(s4, res, plantilla[1], referencia[1] if referencia else None, descartes,
                           reporte_pendientes._origenes_mapeados())
    entradas = {csv[0]: csv[1], plantilla[0]: plantilla[1]}
    if dex:
        entradas[dex[0]] = dex[1]
    if referencia:
        entradas[f"referencia_{referencia[0]}"] = referencia[1]
    for n, b in planos or []:
        entradas[f"planos/{n}"] = b
    for n, b in documentos or []:  # p. ej. informe de homologación de la referencia
        entradas[f"documentos/{n}"] = b
    for n, b in fuentes_funciones or []:
        entradas[f"fuentes_funciones/{n}"] = b
    reglas = [migracion_dex.MAPPING, migracion_dex.MAPPING.with_name(migracion_dex.MAPPING.stem + "_descartes.csv")]
    if usar_convenciones:
        reglas += [migracion_dex.CONV, migracion_dex.CONV_RUTAS,
                   migracion_dex.CONV.with_name(migracion_dex.CONV.stem + "_diferencias_justificadas.csv")]
    rep_mig = informe_migracion.build(res, ac, s4, info, ing, au, rep_pend, gemini_stats,
                                      [n for n, _ in planos or []], [n for n, _ in documentos or []],
                                      f"{trabajos._slug(equipo)}_migrado.teax")
    carpeta = trabajos.guardar_migracion(equipo, entradas, ing, res, ac, rep_comp, rep_pend, info, extracciones,
                                         reglas, gemini_stats, excel, au, rep_mig)
    altos = [h for sec in rep_pend.sections if sec.title.startswith("Hallazgos")
             for k, t in sec.blocks if k == "table" for h in t.rows if h[0] in ("Crítico", "Alto")]
    return Migracion(carpeta, res, ac, rep_comp, rep_pend, rep_mig, excel, equipo, hallazgos_altos=altos, auditoria=au)


@dataclass
class Comparacion:
    carpeta: Path
    rows: list
    rep: teax_report.Report | None
    kind: str


def ejecutar_comparacion(a: Archivo, b: Archivo, ignore=teax_diff.DEFAULT_IGNORE, rel_tol: float = 5e-5,
                         narrativa=None) -> Comparacion:
    """narrativa: función opcional (rep, markdown) -> None que agrega el análisis de IA al informe."""
    from . import report_render
    fa, fb = load_bytes(*a), load_bytes(*b)
    rows = teax_diff.compare(fa, fb, list(ignore), rel_tol=rel_tol)
    rep = None
    if teax_model.is_teax(fa) and teax_model.is_teax(fb):
        conf = [r for r in rows if r.relevancia == "Configuración"]
        rep = teax_report.build_report(teax_model.build(fa), teax_model.build(fb),
                                       dict(Counter(r.categoria for r in conf).most_common()))
        if narrativa:
            narrativa(rep, report_render.to_markdown(rep))
    carpeta = trabajos.guardar_comparacion(a[0], a[1], b[0], b[1], rows, rep, export.diff_excel(rows, a[0], b[0]))
    return Comparacion(carpeta, rows, rep, fa.kind)
