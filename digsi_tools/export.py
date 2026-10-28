"""Exportación a Excel y XRIO."""
from __future__ import annotations

import io
import xml.etree.ElementTree as ET
from dataclasses import asdict
from itertools import groupby

import pandas as pd

from .migration import MigrationResult
from .planos import PlanosInfo
from .teax_diff import DiffRow

EXCEL_CELL_MAX = 32000


def _write_sheets(sheets: dict[str, pd.DataFrame]) -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as xw:
        for name, df in sheets.items():
            df = df.map(lambda v: v[:EXCEL_CELL_MAX] if isinstance(v, str) else v)
            df.to_excel(xw, sheet_name=name[:31], index=False)
            ws = xw.sheets[name[:31]]
            # Son datos de auditoría, no fórmulas de Excel. Preservar expresiones
            # de mapeo como "=0204/0205" y textos de archivos externos literalmente.
            for row in ws:
                for cell in row:
                    if cell.data_type == "f":
                        cell.data_type = "s"
            ws.freeze_panes = "A2"
            if len(df.columns):
                ws.auto_filter.ref = ws.dimensions
            for i, col in enumerate(df.columns, start=1):
                width = max([len(str(col))] + [len(str(v)) for v in df[col].head(500)])
                ws.column_dimensions[ws.cell(1, i).column_letter].width = min(max(10, width + 2), 70)
    return buf.getvalue()


def migration_frames(res: MigrationResult, planos: PlanosInfo | None) -> dict[str, pd.DataFrame]:
    filas = pd.DataFrame([asdict(f) for f in res.filas])
    if filas.empty:
        filas = pd.DataFrame(columns=["s4_direccion", "s4_parametro", "s4_valor", "unidad", "s5_funcion",
                                      "s5_parametro", "s5_valor", "estado", "observaciones"])
    resumen = pd.DataFrame([
        ("Archivo origen", res.device.source),
        ("Equipo SIPROTEC 4", res.device.model or "(no identificado)"),
        ("Familia de mapeo", res.familia or "(ninguna)"),
        ("Equipo SIPROTEC 5 sugerido", res.sugerencia_s5),
        ("Ajustes leídos", len(res.filas)),
        ("Mapeados", int((filas["estado"] == "Mapeado").sum())),
        ("A revisar", int((filas["estado"] == "Revisar").sum())),
        ("Sin mapeo", int((filas["estado"] == "Sin mapeo").sum())),
    ], columns=["Campo", "Valor"])
    sheets = {
        "Resumen": resumen,
        "Ajustes migrados": filas[filas["estado"] != "Sin mapeo"],
        "Sin mapeo": filas[filas["estado"] == "Sin mapeo"][["s4_direccion", "s4_parametro", "s4_valor", "unidad", "observaciones"]],
        "Validaciones": pd.DataFrame([asdict(v) for v in res.validaciones], columns=["severidad", "tema", "detalle"]),
    }
    if planos is not None:
        sheets["Hallazgos planos"] = pd.DataFrame([asdict(h) for h in planos.hallazgos],
                                                  columns=["tipo", "valor", "contexto", "archivo"])
    return sheets


def migration_excel(res: MigrationResult, planos: PlanosInfo | None) -> bytes:
    return _write_sheets(migration_frames(res, planos))


def migration_xrio(res: MigrationResult) -> bytes:
    """XRIO con los valores migrados, agrupados por función S5. ForeignId = dirección S4."""
    root = ET.Element("XRio")
    ET.SubElement(root, "Name").text = f"Migración {res.device.model} -> {res.sugerencia_s5}"
    custom = ET.SubElement(root, "CUSTOM")
    rows = sorted((f for f in res.filas if f.estado != "Sin mapeo"), key=lambda f: f.s5_funcion)
    for func, items in groupby(rows, key=lambda f: f.s5_funcion):
        block = ET.SubElement(custom, "Block")
        ET.SubElement(block, "Name").text = func
        for f in items:
            p = ET.SubElement(block, "Parameter")
            ET.SubElement(p, "Name").text = f.s5_parametro
            ET.SubElement(p, "Description").text = f"S4 {f.s4_direccion} {f.s4_parametro}"
            ET.SubElement(p, "ForeignId").text = f.s4_direccion
            ET.SubElement(p, "Unit").text = f.unidad
            ET.SubElement(p, "Value").text = f.s5_valor
    ET.indent(root)
    return b'<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(root, encoding="utf-8")


def diff_frame(rows: list[DiffRow]) -> pd.DataFrame:
    return pd.DataFrame([asdict(r) for r in rows],
                        columns=["estado", "categoria", "elemento", "valor_a", "valor_b", "relevancia", "ruta"])


def diff_excel(rows: list[DiffRow], name_a: str, name_b: str) -> bytes:
    df = diff_frame(rows)
    conf = df[df["relevancia"] == "Configuración"]
    resumen = (conf.groupby(["categoria", "estado"]).size().unstack(fill_value=0).reset_index()
               if not conf.empty else pd.DataFrame(columns=["categoria"]))
    info = pd.DataFrame([("Archivo A", name_a), ("Archivo B", name_b),
                         ("Cambios de configuración", len(conf)), ("Metadatos (versión/plantilla)", len(df) - len(conf))],
                        columns=["Campo", "Valor"])
    cols = {"valor_a": f"A: {name_a}"[:60], "valor_b": f"B: {name_b}"[:60]}
    sheets = {"Info": info, "Resumen por categoría": resumen}
    for cat in ("Ajustes", "Enrutamiento"):
        sheets[cat] = conf[conf["categoria"] == cat].drop(columns=["relevancia"]).rename(columns=cols)
    sheets["Configuración (todo)"] = conf.drop(columns=["relevancia"]).rename(columns=cols)
    sheets["Metadatos"] = df[df["relevancia"] == "Metadato"].drop(columns=["relevancia"]).rename(columns=cols)
    return _write_sheets(sheets)
