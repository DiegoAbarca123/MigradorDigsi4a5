"""Carpetas de trabajo: una por equipo migrado y una por comparación, con todo lo necesario adentro.

trabajos/
  migraciones/<equipo>_<AAAAMMDD-HHMMSS>/   .teax migrado, informes, ingeniería de planos, reglas usadas, entradas
  comparaciones/<A>_vs_<B>_<AAAAMMDD-HHMMSS>/ informes, diferencias, entradas
La ubicación base se puede cambiar con la variable DIGSI_TRABAJOS.
"""
from __future__ import annotations

import datetime as dt
import io
import json
import os
import re
import shutil
import zipfile
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def base() -> Path:
    return Path(os.environ.get("DIGSI_TRABAJOS", ROOT / "trabajos"))


def _slug(s: str, n: int = 50) -> str:
    s = re.sub(r"\.(teax|xml|csv|dex)$", "", s, flags=re.I)
    return re.sub(r"[^\w.\-]+", "_", s).strip("_")[:n] or "sin_nombre"


def nueva_carpeta(tipo: str, nombre: str) -> Path:
    d = base() / tipo / f"{_slug(nombre)}_{dt.datetime.now():%Y%m%d-%H%M%S}"
    d.mkdir(parents=True, exist_ok=False)
    return d


def zip_carpeta(d: Path) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(d.rglob("*")):
            if p.is_file():
                z.write(p, f"{d.name}/{p.relative_to(d).as_posix()}")
    return buf.getvalue()


def _write(d: Path, rel: str, data: bytes | str) -> Path:
    p = d / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, str):
        p.write_text(data, encoding="utf-8")
    else:
        p.write_bytes(data)
    return p


def _leeme(d: Path, titulo: str, resumen: dict, descripciones: dict[str, str]) -> None:
    lines = [f"# {titulo}", "", f"Generado: {dt.datetime.now():%Y-%m-%d %H:%M}", ""]
    lines += [f"- **{k}:** {v}" for k, v in resumen.items() if not isinstance(v, (dict, list))]
    lines += ["", "## Archivos", ""]
    for p in sorted(d.iterdir(), key=lambda x: (x.is_dir(), x.name.lower())):
        if p.name == "LEEME.md":
            continue
        rel = p.name + ("/" if p.is_dir() else "")
        desc = next((v for k, v in descripciones.items() if rel == k or rel.startswith(k)), "")
        if p.is_dir():
            files = sorted(x.relative_to(p).as_posix() for x in p.rglob("*") if x.is_file())
            lines.append(f"- `{rel}` ({len(files)} archivos)" + (f" — {desc}" if desc else ""))
            lines += [f"  - {f}" for f in files]
        else:
            lines.append(f"- `{rel}`" + (f" — {desc}" if desc else ""))
    (d / "LEEME.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- migración
def guardar_migracion(equipo: str, entradas: dict[str, bytes], ing: dict, res, ac=None, rep_comp=None,
                      rep_pend=None, info: dict | None = None, extracciones: list[dict] | None = None,
                      reglas: list[Path] | None = None, gemini_stats: list[dict] | None = None,
                      excel: bytes | None = None, au=None, rep_mig=None) -> Path:
    from . import report_render
    d = nueva_carpeta("migraciones", equipo)
    teax_name = f"{_slug(equipo)}_migrado.teax"
    _write(d, teax_name, res.teax)
    if rep_mig is not None:
        _write(d, "informe_migracion.docx", report_render.to_docx(rep_mig))
        _write(d, "informe_migracion.html", report_render.to_html(rep_mig))
    if excel:
        _write(d, "informe_migracion.xlsx", excel)
    if au is not None:
        from . import auditoria
        _write(d, "auditoria_ajustes.xlsx", auditoria.excel(au))
    if rep_pend is not None:
        _write(d, "pendientes_y_mejoras.docx", report_render.to_docx(rep_pend))
        _write(d, "pendientes_y_mejoras.html", report_render.to_html(rep_pend))
        _write(d, "pendientes_y_mejoras.md", report_render.to_markdown(rep_pend))
    if rep_comp is not None:
        _write(d, "comparacion_vs_referencia.docx", report_render.to_docx(rep_comp))
        _write(d, "comparacion_vs_referencia.html", report_render.to_html(rep_comp))
    _write(d, "ingenieria_planos.json", json.dumps(ing, ensure_ascii=False, indent=2))
    for e in extracciones or []:
        _write(d, f"planos_gemini/{_slug(e.get('plano', 'plano'))}.json", json.dumps(e, ensure_ascii=False, indent=2))
    for r in reglas or []:
        if r and Path(r).exists():
            _write(d, f"reglas/{Path(r).name}", Path(r).read_bytes())
    for name, data in entradas.items():
        if data:
            _write(d, f"entradas/{name}", data)
    resumen = {
        "Equipo": equipo, **(info or {}),
        "Ajustes escritos": sum(p.estado == "aplicado" for p in res.pasos),
        "Ajustes no aplicados": sum(p.estado not in ("aplicado", "no aplica") for p in res.pasos),
        "Rutas BI/BO/LED": sum(p.estado == "aplicado" for p in res.rutas),
    }
    if ac is not None:
        resumen["Aceptación"] = "APROBADA" if ac.aprobada else "NO APROBADA"
        resumen["Ajustes comunes iguales a la referencia"] = f"{ac.ajustes_iguales}/{ac.ajustes_comparados}"
        resumen["Clasificación de diferencias"] = ac.resumen()
    if au is not None:
        resumen["Auditoría de ajustes"] = au.resumen
    if gemini_stats:
        resumen["Gemini (requests)"] = len(gemini_stats)
        resumen["Gemini (requests OK)"] = sum(s["ok"] for s in gemini_stats)
        resumen["Gemini (modelos)"] = sorted({s["modelo"] for s in gemini_stats if s["ok"]})
        resumen["Gemini (detalle)"] = gemini_stats
    _write(d, "resumen.json", json.dumps(resumen, ensure_ascii=False, indent=2, default=str))
    _leeme(d, f"Migración {equipo} (SIPROTEC 4 → SIPROTEC 5)", resumen, {
        teax_name: "configuración SIPROTEC 5 generada: importar en DIGSI 5",
        "informe_migracion.docx / .html": "INFORME DE MIGRACIÓN: resumen, fuentes, ajustes migrados por función, adaptaciones, no migrados, rutas, comparación, acciones y hallazgos",
        "informe_migracion.xlsx": "origen de cada valor, pendientes, enrutamiento, aceptación, acciones en DIGSI 5",
        "auditoria_ajustes.xlsx": "auditoría de TODOS los ajustes: recalculado desde el .dex, frente a plantilla y referencia; cambios no cubiertos; valores heredados de la plantilla",
        "pendientes_y_mejoras": "pendientes con procedimiento, hallazgos planos vs configuración, mejoras y normas",
        "comparacion_vs_referencia": "informe comparativo del .teax generado frente a la referencia",
        "ingenieria_planos.json": "datos de ingeniería de los planos usados en la migración (revisados)",
        "planos_gemini/": "lectura cruda de cada plano con Gemini",
        "reglas/": "copia de las tablas de mapeo, descartes y convenciones usadas (reproducibilidad)",
        "entradas/": "archivos de entrada: CSV/.dex DIGSI 4, plantilla y referencia .teax, planos y documentos de referencia",
        "resumen.json": "resumen en formato máquina (incluye estadísticas de Gemini)",
    })
    return d


# --------------------------------------------------------------------------- comparación
def guardar_comparacion(name_a: str, data_a: bytes, name_b: str, data_b: bytes, rows, rep=None,
                        diff_xlsx: bytes | None = None) -> Path:
    from . import report_render, teax_diff
    d = nueva_carpeta("comparaciones", f"{_slug(name_a, 30)}_vs_{_slug(name_b, 30)}")
    if rep is not None:
        _write(d, "informe_comparacion.docx", report_render.to_docx(rep))
        _write(d, "informe_comparacion.html", report_render.to_html(rep))
        _write(d, "informe_comparacion.md", report_render.to_markdown(rep))
    if diff_xlsx:
        _write(d, "diferencias.xlsx", diff_xlsx)
    _write(d, f"entradas/A_{name_a}", data_a)
    _write(d, f"entradas/B_{name_b}", data_b)
    conf = [r for r in rows if getattr(r, "relevancia", "Configuración") == "Configuración"]
    resumen = {"Archivo A": name_a, "Archivo B": name_b,
               "Diferencias de configuración": len(conf), "Metadatos (versión/plantilla)": len(rows) - len(conf),
               "Por estado": teax_diff.summarize(conf)}
    _write(d, "resumen.json", json.dumps(resumen, ensure_ascii=False, indent=2))
    _leeme(d, f"Comparación {name_a} vs {name_b}", resumen, {
        "informe_comparacion": "informe completo por secciones (contexto, funciones, TC/TP, E/S, LEDs, IEC 61850…)",
        "diferencias.xlsx": "tabla detallada de diferencias (configuración y metadatos)",
        "entradas/": "los dos archivos comparados",
        "resumen.json": "resumen en formato máquina",
    })
    return d


# --------------------------------------------------------------------------- hoja de migración (XRIO/TXT)
def guardar_hoja(equipo: str, entradas: dict[str, bytes], excel: bytes, xrio: bytes) -> Path:
    d = nueva_carpeta("migraciones", f"{equipo}_hoja")
    _write(d, "hoja_migracion.xlsx", excel)
    _write(d, "valores_migrados.xrio", xrio)
    for name, data in entradas.items():
        if data:
            _write(d, f"entradas/{name}", data)
    resumen = {"Equipo": equipo, "Tipo": "hoja de migración (sin .teax)"}
    _write(d, "resumen.json", json.dumps(resumen, ensure_ascii=False, indent=2))
    _leeme(d, f"Hoja de migración {equipo}", resumen, {
        "hoja_migracion.xlsx": "ajustes S4 -> S5, sin mapeo, validaciones contra planos",
        "valores_migrados.xrio": "valores migrados en XRIO (OMICRON)",
        "entradas/": "archivos de entrada"})
    return d
