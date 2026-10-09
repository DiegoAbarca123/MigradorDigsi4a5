"""Tablas de mapeo SIPROTEC 4 -> SIPROTEC 5 (CSV editables en mappings/)."""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path

MAPPINGS_DIR = Path(__file__).resolve().parent.parent / "mappings"
INF_VALUES = {"∞", "oo", "inf", "infinite", "infinito", "unendlich"}
ON_VALUES = {"on", "ein", "enabled", "activo", "activ", "1", "yes", "si", "sí"}
OFF_VALUES = {"off", "aus", "disabled", "inactivo", "0", "no"}


@dataclass
class MapRule:
    s4_address: str
    s4_name: str
    ansi: str
    s5_funcion: str
    s5_parametro: str
    conversion: str
    notas: str


@dataclass
class DeviceSuggestion:
    familia: str
    sugerencia_s5: str
    notas: str


def _read_csv(path: Path) -> list[dict[str, str]]:
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return [{k: (v or "").strip() for k, v in r.items()} for r in csv.DictReader(fh, delimiter=";")]


def suggest_device(model: str) -> DeviceSuggestion | None:
    for r in _read_csv(MAPPINGS_DIR / "equipos.csv"):
        if model and re.search(r["patron_s4"], model, re.I):
            return DeviceSuggestion(r["familia"], r["sugerencia_s5"], r["notas"])
    return None


def available_families() -> list[str]:
    return sorted(p.stem.removeprefix("s4_to_s5_") for p in MAPPINGS_DIR.glob("s4_to_s5_*.csv"))


def load_rules(familia: str) -> dict[str, MapRule]:
    path = MAPPINGS_DIR / f"s4_to_s5_{familia}.csv"
    if not path.exists():
        return {}
    rules = {}
    for r in _read_csv(path):
        addr = r["s4_address"].lstrip("0") or "0"
        rules[addr] = MapRule(addr, r["s4_name"], r["ansi"], r["s5_funcion"],
                              r["s5_parametro"], r["conversion"] or "same", r["notas"])
    return rules


def convert(value: str, conversion: str) -> tuple[str, str]:
    """Devuelve (valor_s5, observación)."""
    v = value.strip()
    low = v.lower()
    kind, _, arg = conversion.partition(":")

    if kind == "inf_off":
        if low in INF_VALUES:
            return "—", "Etapa deshabilitada en S4 (∞): desactivar la etapa en S5"
        return v, ""
    if kind == "onoff":
        if low in ON_VALUES:
            return "on", ""
        if low in OFF_VALUES:
            return "off", ""
        return v, "Valor de modo no reconocido"
    if kind == "enum":
        table = dict(pair.split("=", 1) for pair in arg.split("|") if "=" in pair)
        for k, out in table.items():
            if k.strip().lower() == low:
                return out.strip(), ""
        return v, "Valor fuera de la tabla de conversión"
    if kind == "scale":
        try:
            num = float(v.replace(",", "."))
            return f"{num * float(arg):g}", ""
        except ValueError:
            return v, "No numérico: no se pudo escalar"
    return v, ""


def is_function_enabled(value: str) -> bool | None:
    low = value.strip().lower()
    if low in ON_VALUES:
        return True
    if low in OFF_VALUES:
        return False
    return None
