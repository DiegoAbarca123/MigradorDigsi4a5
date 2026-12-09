"""Paridad entre los chequeos automáticos de la Academia (JS) y el migrador Python.

El asistente «Validar un archivo migrado» recalcula en el navegador el valor que DIGSI 5 debería tener.
Estas pruebas ejecutan academia/validacion.js con Node y comparan cada resultado con
Evaluador.evaluar, aplicar_regla y factor_primario de digsi_tools/migracion_dex.py.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from digsi_tools.digsi4_csv import parse_csv
from digsi_tools.loaders import decode_text
from digsi_tools.migracion_dex import (Evaluador, aplicar_regla, factor_primario,
                                       funciones_deshabilitadas)
from digsi_tools.teax_writer import TeaxDoc

ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="Node.js no está instalado: se omite la paridad JS↔Python")


def perfiles() -> dict:
    texto = (ROOT / "academia" / "perfiles-revision.js").read_text(encoding="utf-8")
    cuerpo = texto.split("const perfilesRevision = ", 1)[1].split("\nconst aliasRevisionS4", 1)[0].rstrip().rstrip(";")
    cuerpo = re.sub(r"^\s+(\w+): \{nombre:", r'"\1": {"nombre":', cuerpo, flags=re.M)
    cuerpo = cuerpo.replace(", reglas: [", ', "reglas": [')
    cuerpo = re.sub(r",(\s*[\]}])", r"\1", cuerpo)
    return json.loads(cuerpo)


def ejecutar_js(entrada: dict) -> dict:
    r = subprocess.run([NODE, str(ROOT / "tests" / "academia_harness.js")], input=json.dumps(entrada),
                       capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(r.stdout)


def esperado_py(fila, s4, modo: str, unidad: str, perfil: str) -> str:
    _, origen, regla, tipo, _, ajuste, _ = fila
    if perfil == "motor" and any(re.search(rx, tipo) for rx in funciones_deshabilitadas(s4)):
        return "noAplica"
    valor, _ = Evaluador(s4, {}).evaluar(origen)
    if regla in ("demanda_periodo", "demanda_actualizacion") and s4.param(origen):
        p = s4.param(origen)
        valor = f"{p.value} {p.unit}"
    if valor is None:
        return "sinDato"
    try:
        v = aplicar_regla(regla, valor)
    except (ValueError, TypeError):
        return "revisar"
    if v is None:
        return "funcional"
    if regla.startswith("limitar") and v != "∞":
        lim = dict(re.findall(r"(min|max)=([-\d.]+)", regla))
        x = float(v)
        x = max(x, float(lim["min"])) if "min" in lim else x
        x = min(x, float(lim["max"])) if "max" in lim else x
        v = f"{x:.10g}"
    if modo == "primario" and v not in ("MAX", "∞"):
        try:
            float(v)
        except ValueError:
            return v
        factor, _ = factor_primario(origen, unidad, s4, ajuste)
        if factor is None:
            return "revisar"
        v = f"{float(v) * factor:.10g}" if factor != 1 else v
    return v


def casos() -> list[tuple[Path, Path]]:
    """Último caso archivado de cada equipo: (CSV DIGSI 4, TEA-X migrado)."""
    base = ROOT / "trabajos" / "migraciones"
    ultimos: dict[str, Path] = {}
    for carpeta in sorted(base.glob("*_2026*")) if base.exists() else []:
        ultimos[carpeta.name.rsplit("_", 1)[0]] = carpeta
    out = []
    for carpeta in ultimos.values():
        csvs = list((carpeta / "entradas").glob("*.csv"))
        teax = list(carpeta.glob("*_migrado.teax"))
        if csvs and teax:
            out.append((csvs[0], teax[0]))
    return out


def test_reglas_iguales_a_python():
    """Cada regla de los perfiles con valores representativos da el mismo resultado en JS y en Python."""
    reglas = sorted({f[2] for p in perfiles().values() for f in p["reglas"]})
    valores = ["ON", "OFF", "Disabled", "Enabled", "∞", "0.50", "12", "3.3", "Degree Celsius", "not connected",
               "15 Min per., 1 Sub.", "15 Min per., 3 Subs.", "Time Overcurrent Curve  IEC | Very Inverse",
               "ON | 1.20", "Enabled | ON | ∞", "Disabled | Disabled", "5", "1", "towards Line", "L1 L2 L3",
               "Definite Time only | ON | 2.0", "2 | 50", "ON | Rate of Frequency Change (df/dt) falling"]
    pares = [(r, v) for r in reglas for v in valores]
    js = ejecutar_js({"pares": pares})["reglas"]
    for (regla, valor), obtenido in zip(pares, js):
        try:
            esperado = aplicar_regla(regla, valor)
        except (ValueError, TypeError):
            esperado = "ERROR"
        assert obtenido == esperado, f"{regla!r} con {valor!r}: JS {obtenido!r} ≠ Python {esperado!r}"


@pytest.mark.parametrize("csv_path,teax_path", casos() or [pytest.param(None, None, marks=pytest.mark.skip(
    reason="Sin casos archivados en trabajos/migraciones"))])
def test_esperado_por_caso(csv_path, teax_path):
    """El valor esperado por regla coincide con el que calcula el migrador para el mismo CSV y TEA-X."""
    texto = decode_text(csv_path.read_bytes())
    s4 = parse_csv(texto)
    doc = TeaxDoc(teax_path.read_bytes())
    modo, _ = doc.modo_valores()
    perfil = next((pid for pid, rx in (("motor", "7SJ62"), ("alimentador", "7SJ64"), ("compacto", "7SJ80"),
                                       ("transformador", "7UT63")) if s4.mlfb.startswith(rx)), None)
    if perfil is None or modo == "desconocido":
        pytest.skip(f"{csv_path.name}: sin perfil o modo de valores desconocido")
    filas = []
    for fila in perfiles()[perfil]["reglas"]:
        unidad = doc.base_unit(fila[3], fila[4], fila[5], fila[6])
        filas.append({"fila": fila, "modo": modo, "unidad": unidad, "perfil": perfil})
    js = ejecutar_js({"csv": texto, "filas": filas})["filas"]
    assert len(js) == len(filas)
    for f, obtenido in zip(filas, js):
        esperado = esperado_py(f["fila"], s4, modo, f["unidad"], perfil)
        assert obtenido == esperado, f"{csv_path.parent.parent.name} {f['fila'][1]} → {f['fila'][5]}: JS {obtenido!r} ≠ Python {esperado!r}"
