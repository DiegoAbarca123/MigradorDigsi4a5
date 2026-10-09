"""Migración SIPROTEC 4 (.dex + CSV) + ingeniería de planos -> TEA-X SIPROTEC 5.

Orden de aplicación: mapeo (dex / planos / derivados) -> convenciones (sobrescriben y quedan marcadas)
-> enrutamiento (planos, convenciones y S4). Cada valor escrito queda registrado con su origen.
"""
from __future__ import annotations

import csv
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

from .digsi4_csv import S4Csv
from .teax_writer import TeaxDoc

ROOT = Path(__file__).resolve().parent.parent
MAPPING = ROOT / "mappings" / "7SJ62_motor__7SK82.csv"
CONV = ROOT / "convenciones" / "EESS_7SK82_motor.csv"
CONV_RUTAS = ROOT / "convenciones" / "EESS_7SK82_motor_rutas.csv"


@dataclass
class Paso:
    fuente: str      # dex | plano | derivado | convención
    origen: str      # dirección, expresión o dato de plano
    valor_origen: str
    destino: str     # función > bloque > ajuste
    valor: str
    estado: str      # aplicado | omitido | error
    detalle: str = ""
    nota: str = ""
    clave: tuple = ()  # (regex de función, bloque, ajuste, ocurrencia, regla) para auditar el destino exacto


@dataclass
class Resultado:
    teax: bytes
    pasos: list[Paso] = field(default_factory=list)
    rutas: list[Paso] = field(default_factory=list)
    pendientes: list[str] = field(default_factory=list)
    escritos: set[str] = field(default_factory=set)  # visibleUniqueId de los ajustes escritos


def _rows(path: Path) -> list[dict[str, str]]:
    lines = [l for l in path.read_text(encoding="utf-8-sig").splitlines() if l.strip() and not l.startswith("#")]
    out = []
    for r in csv.DictReader(lines, delimiter=";"):
        extra = r.pop(None, None)  # ';' dentro de las notas
        row = {k: (v or "").strip() for k, v in r.items()}
        if extra:
            row["notas"] = "; ".join([row.get("notas", "")] + [e.strip() for e in extra]).strip("; ")
        out.append(row)
    return out


def _rtd_rows() -> list[dict[str, str]]:
    """RTD 1-12 (direcciones 9011..9125) -> Temperature Sup, Point n."""
    rows = []
    for n in range(1, 13):
        b = 9000 + 10 * n
        base = dict(s5_funcion="TemperatureSup", s5_bloque=f"Point {n}", n="1", notas=f"RTD {n}")
        rows += [
            {**base, "origen": f"{b + 1:04d}", "regla": "enum_rtd_mode", "s5_ajuste": "Mode"},
            {**base, "origen": f"{b + 2:04d}", "regla": "enum(Winding=Winding|Bearing=Bearing|Other=Other|Ambient=Ambient)",
             "s5_ajuste": "Sensor location"},
            {**base, "origen": f"{b + 3:04d}", "regla": "directo", "s5_ajuste": "Threshold stage 1"},
            {**base, "origen": f"{b + 5:04d}", "regla": "directo", "s5_ajuste": "Threshold stage 2"},
        ]
    return rows


class Evaluador:
    def __init__(self, s4: S4Csv, planos: dict):
        self.s4, self.planos = s4, dict(planos)
        self.respaldo_dex: set[str] = set()  # datos de plano tomados del .dex porque no hay plano
        tn = dict(self.planos.get("tc_neutro") or {})
        if not tn.get("primario_a"):  # sin plano: TC de tierra del S4 (0217 primario, 0218 secundario)
            try:
                tn = {"primario_a": float(s4.value("0217")), "secundario_a": float(s4.value("0218")),
                      "fuente": ".dex 0217/0218 (sin dato de planos)"}
                self.respaldo_dex |= {"tc_neutro.primario_a", "tc_neutro.secundario_a", "tc_neutro.rat"}
            except (TypeError, ValueError):
                tn = {}
        if tn.get("primario_a") and tn.get("secundario_a"):
            tn["rat"] = tn["primario_a"] / tn["secundario_a"]  # relación del TC de neutro
            self.planos["tc_neutro"] = tn

    def plano(self, path: str):
        cur = self.planos
        for k in path.split("."):
            if not isinstance(cur, dict) or k not in cur:
                return None
            cur = cur[k]
        return cur if cur not in ("", 0, None) else None

    def evaluar(self, origen: str) -> tuple[str | None, str]:
        """Devuelve (valor, fuente)."""
        if origen.startswith("lit:"):
            return origen[4:], "convención"
        if origen.startswith("plano:"):
            v = self.plano(origen[6:])
            fuente = "dex" if origen[6:] in self.respaldo_dex else "plano"
            return (None if v is None else f"{v:g}" if isinstance(v, (int, float)) else str(v)), fuente
        if origen.startswith("="):
            expr = origen[1:]
            faltan = []

            def sub(m):
                if self.s4.param(m.group(0)) is None:
                    return m.group(0)  # número literal (p. ej. 1000), no es una dirección S4
                v = self.s4.value(m.group(0))
                try:
                    float(v)
                    return v
                except ValueError:
                    faltan.append(m.group(0))
                    return "0"
            py = re.sub(r"\b\d{4}\b", sub, expr).replace("sqrt3", str(math.sqrt(3)))
            if faltan:
                return None, f"faltan {', '.join(faltan)}"
            if not re.fullmatch(r"[\d.+\-*/() eE]+", py):
                return None, "expresión no válida"
            return f"{eval(py):.10g}", "derivado"  # solo números y operadores (validado arriba)
        v = self.s4.value(origen)
        return (v if v != "" else None), "dex"


def aplicar_regla(regla: str, v: str) -> str | None:
    if regla in ("directo", "exacto") or regla.startswith("limitar"):
        return v
    if regla == "inf_si":  # T = ∞ en S4 = solo aviso -> 'Operate & flt.rec. blocked'
        return "yes" if v == "∞" else "no"
    if regla == "onoff":
        return {"ON": "On", "OFF": "Off"}.get(v.upper(), v)
    if regla == "finito":
        return "Off" if v == "∞" else "On"
    if regla == "inf_max":
        return "MAX" if v == "∞" else v
    if regla == "enum_rtd_mode":
        return "Off" if v.lower() == "not connected" else "On"
    if v == "∞":
        return None
    if regla == "kv_a_v":
        return f"{float(v) * 1000:.10g}"
    if regla == "min_a_s":
        return f"{float(v) * 60:.10g}"
    if regla == "pct_a_pu":
        return f"{float(v) / 100:.10g}"
    if regla == "div_sqrt3":
        return f"{float(v) / math.sqrt(3):.10g}"
    m = re.fullmatch(r"si_existe\((.*)\)", regla)
    if m:
        return m.group(1)
    m = re.fullmatch(r"enum\((.*)\)", regla)
    if m:
        table = dict(p.split("=", 1) for p in m.group(1).split("|"))
        key = next((k for k in table if k.strip().lower() == v.strip().lower()), None)
        return table[key] if key is not None else None
    raise ValueError(f"regla desconocida: {regla}")


def _expand(path: str) -> list[str]:
    m = re.search(r"\{(\d+)-(\d+)\}", path)
    if not m:
        return [path]
    return [path[:m.start()] + str(i) + path[m.end():] for i in range(int(m.group(1)), int(m.group(2)) + 1)]


def migrar(s4: S4Csv, planos: dict, plantilla: bytes, mapping: Path = MAPPING,
           convenciones: Path | None = CONV, rutas: Path | None = CONV_RUTAS) -> Resultado:
    doc = TeaxDoc(plantilla)
    ev = Evaluador(s4, planos)
    res = Resultado(b"")

    filas = [(r, False) for r in _rows(mapping) + _rtd_rows()]
    if convenciones:
        filas += [(r, True) for r in _rows(convenciones)]
    for r, es_conv in filas:
        clave = (r["s5_funcion"], r["s5_bloque"], r["s5_ajuste"], r.get("n") or "1", r["regla"])

        def add(p, clave=clave):
            p.clave = clave
            res.pasos.append(p)
        destino = f"{r['s5_funcion']} > {r['s5_bloque']} > {r['s5_ajuste']}" + (f" [{r['n']}]" if r.get("n") not in ("1", "", None) else "")
        valor_o, fuente = ev.evaluar(r["origen"])
        if es_conv:
            fuente = "convención"
        if valor_o is None:
            add(Paso(fuente, r["origen"], "", destino, "", "omitido",
                                  "sin dato de origen" if fuente in ("dex", "plano") else fuente, r.get("notas", "")))
            continue
        try:
            v = aplicar_regla(r["regla"], valor_o)
        except (ValueError, TypeError) as exc:
            add(Paso(fuente, r["origen"], valor_o, destino, "", "error", str(exc), r.get("notas", "")))
            continue
        if v is None:
            add(Paso(fuente, r["origen"], valor_o, destino, "", "omitido",
                                  "∞ o valor sin equivalencia", r.get("notas", "")))
            continue
        if r["regla"].startswith("limitar") and v not in (None, "∞"):
            # Ajuste al rango: límites explícitos en la regla (limitar(min=..,max=..)) o el rango de la plantilla.
            lim = dict(re.findall(r"(min|max)=([-\d.]+)", r["regla"]))
            x = float(v)
            if "min" in lim and x < float(lim["min"]):
                x = float(lim["min"])
            if "max" in lim and x > float(lim["max"]):
                x = float(lim["max"])
            v = f"{x:.10g}"
        if r.get("n") == "*":  # todas las ocurrencias del nombre en el bloque
            outs = []
            for k in range(1, 20):
                o = doc.set_setting(r["s5_funcion"], r["s5_bloque"], r["s5_ajuste"], v, k, round_step=r["regla"] != "exacto")
                if not o.ok:
                    break
                outs.append(o)
            out = outs[0] if outs else o
        else:
            out = doc.set_setting(r["s5_funcion"], r["s5_bloque"], r["s5_ajuste"], v, int(r.get("n") or 1),
                                  round_step=r["regla"] != "exacto", clamp=r["regla"] == "limitar")
        add(Paso(fuente, r["origen"], valor_o, destino, out.valor_nuevo or v,
                              "aplicado" if out.ok else "error", out.detalle, r.get("notas", "")))

    if rutas:
        sig = doc.signals()
        doc.clear_routes()
        for r in _rows(rutas):
            for path in _expand(r["senal_s5"]):
                target = sig.get(path)
                destino = f"{r['io']} {r['canal']} [{r['codigo']}]"
                fuente = {"plano": "plano", "conv": "convención", "s4": "dex"}.get(r["origen"], r["origen"])
                if target is None:
                    res.rutas.append(Paso(fuente, path, "", destino, "", "error",
                                          "la señal no existe en la plantilla", r.get("notas", "")))
                    continue
                doc.add_route(target, r["io"], r["canal"], r["codigo"])
                res.rutas.append(Paso(fuente, path, "", destino, r["codigo"], "aplicado", "", r.get("notas", "")))

        for problema in doc.validar_rutas():
            res.rutas.append(Paso("validación", problema.split(":")[0], "", "", "", "error", problema,
                                  "DIGSI 5 lo informaría como 'Routing … not supported for signal …'"))

    res.teax = doc.to_bytes()
    res.escritos = set(doc.escritos)
    return res
