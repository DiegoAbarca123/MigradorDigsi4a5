"""Migración SIPROTEC 4 -> SIPROTEC 5: aplica el mapeo y valida contra los planos."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import mapping
from .digsi4 import S4Device
from .planos import PlanosInfo


@dataclass
class MigRow:
    s4_direccion: str
    s4_parametro: str
    s4_valor: str
    unidad: str
    s5_funcion: str
    s5_parametro: str
    s5_valor: str
    estado: str  # "Mapeado" | "Revisar" | "Sin mapeo"
    observaciones: str


@dataclass
class Validacion:
    severidad: str  # "OK" | "Advertencia" | "Error" | "Info"
    tema: str
    detalle: str


@dataclass
class MigrationResult:
    device: S4Device
    familia: str
    sugerencia_s5: str
    filas: list[MigRow] = field(default_factory=list)
    validaciones: list[Validacion] = field(default_factory=list)


def _num(s: str) -> float | None:
    m = re.search(r"-?\d+(?:[.,]\d+)?", s or "")
    return float(m.group(0).replace(",", ".")) if m else None


def migrate(device: S4Device, planos: PlanosInfo | None, familia: str | None = None) -> MigrationResult:
    sug = mapping.suggest_device(device.model)
    familia = familia or (sug.familia if sug else "")
    rules = mapping.load_rules(familia)
    res = MigrationResult(device, familia, sug.sugerencia_s5 if sug else "(no identificado)")

    if not rules:
        res.validaciones.append(Validacion(
            "Advertencia", "Mapeo", f"No hay tabla de mapeo para la familia '{familia or '?'}'. "
            f"Disponibles: {', '.join(mapping.available_families())}"))

    by_addr = {}
    for s in device.settings:
        by_addr.setdefault(s.base_address, s)
        rule = rules.get(s.base_address)
        if rule is None:
            res.filas.append(MigRow(s.address, s.name, s.value, s.unit, "", "", "", "Sin mapeo", s.block))
            continue
        val, obs = mapping.convert(s.value, rule.conversion)
        notas = " | ".join(x for x in (obs, rule.notas) if x)
        estado = "Revisar" if (obs or "VERIFICAR" in rule.notas.upper()) else "Mapeado"
        res.filas.append(MigRow(s.address, s.name or rule.s4_name, s.value, s.unit,
                                rule.s5_funcion, rule.s5_parametro, val, estado, notas))

    if planos is not None:
        res.validaciones += _validar_planos(by_addr, rules, planos)
    return res


def _validar_planos(by_addr, rules, planos: PlanosInfo) -> list[Validacion]:
    out: list[Validacion] = []
    if planos.sin_texto:
        out.append(Validacion("Advertencia", "Planos",
                              "Sin texto extraíble (¿escaneados? usar IA): " + ", ".join(planos.sin_texto)))

    # TC: 0204 primario / 0205 secundario
    tcs = planos.valores("TC")
    if tcs and "204" in by_addr:
        prim = _num(by_addr["204"].value)
        sec = _num(by_addr["205"].value) if "205" in by_addr else None
        plano_prims = {_num(t.split("/")[0]): t for t in tcs}
        if prim in plano_prims:
            t = plano_prims[prim]
            ok_sec = sec is None or _num(t.split("/")[1]) == sec
            out.append(Validacion("OK" if ok_sec else "Error", "TC",
                                  f"Ajuste {prim:g}/{sec if sec is not None else '?'} A; plano: {t}"
                                  + ("" if ok_sec else " → secundario distinto")))
        else:
            out.append(Validacion("Error", "TC",
                                  f"Primario TC en ajustes = {by_addr['204'].value} A, en planos: {', '.join(tcs)}"))

    # TP: 0202 primario kV / 0203 secundario V
    tps = planos.valores("TP")
    if tps and "202" in by_addr:
        prim = _num(by_addr["202"].value)
        match = [t for t in tps if _num(t) is not None and prim is not None and abs(_num(t) - prim) < 0.01]
        out.append(Validacion("OK" if match else "Error", "TP",
                              f"Primario TP en ajustes = {by_addr['202'].value} kV; planos: {', '.join(tps)}"))

    # Funciones: FCT activas vs funciones ANSI en plano
    ansi_plano = {a for a in planos.valores("Función ANSI")}
    ansi_plano_norm = {p for a in ansi_plano for p in re.split(r"/", a)}
    for addr, rule in rules.items():
        if rule.conversion != "onoff" or addr not in by_addr or not rule.ansi:
            continue
        enabled = mapping.is_function_enabled(by_addr[addr].value)
        partes = set(rule.ansi.split("/"))
        en_plano = bool(partes & ansi_plano_norm)
        if enabled and not en_plano and ansi_plano:
            out.append(Validacion("Info", "Funciones", f"{rule.ansi} activa en ajustes pero no aparece en planos"))
        elif enabled is False and en_plano:
            out.append(Validacion("Advertencia", "Funciones", f"{rule.ansi} aparece en planos pero está desactivada en ajustes"))

    modelos = planos.valores("Equipo")
    if modelos:
        out.append(Validacion("Info", "Equipo", "Modelos en planos: " + ", ".join(modelos)))
    bis, bos = planos.valores("Entrada binaria"), planos.valores("Salida binaria")
    if bis or bos:
        out.append(Validacion("Info", "E/S",
                              f"Planos usan {len(bis)} entradas binarias y {len(bos)} salidas binarias "
                              "(cruce con la matriz de asignación: requiere .DEX, Etapa 3)"))
    return out
