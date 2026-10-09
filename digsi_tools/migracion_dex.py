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
    factor: float = 1.0  # conversión secundario -> primario aplicada (plantilla en valores primarios)


@dataclass
class Resultado:
    teax: bytes
    pasos: list[Paso] = field(default_factory=list)
    rutas: list[Paso] = field(default_factory=list)
    pendientes: list[str] = field(default_factory=list)
    escritos: set[str] = field(default_factory=set)  # visibleUniqueId de los ajustes escritos
    modo_valores: str = "secundario"  # cómo guarda la plantilla los ajustes (los del CSV S4 son secundarios)
    funciones_agregadas: list = field(default_factory=list)  # funciones.FuncionAgregada (experimental)
    fuera_s4: list[tuple[str, str, str]] = field(default_factory=list)  # (función, etapa, Mode antes) apagadas
    errores_funciones: list[str] = field(default_factory=list)
    evidencia_modo: str = ""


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


# Alcance funcional del S4 (Device Configuration) -> funciones S5. Si el S4 la tiene "Disabled" y la plantilla
# la trae, todas sus etapas quedan en Mode = Off (regla "deshabilitada") y sus reglas sin dato no son pendientes.
FUNCIONES_CONFIG = [
    ("0131", "dir_sens_GFP"),            # falla a tierra sensible (67Ns)
    ("0140", "NSP_DefTime"),             # carga desequilibrada (46)
    ("0154", "UFQP|FreqChgRte"),         # frecuencia (81 / 81R)
    ("0141", "StartTimeSV"),             # tiempo de arranque (48)
    ("0143", "Motor_RestartInhibit"),    # bloqueo de rearranque (66)
    ("0142", "TOLP"),                    # sobrecarga térmica (49)
    ("0182", "TCS"),                     # supervisión del circuito de disparo (74TC)
]


def funciones_deshabilitadas(s4: S4Csv) -> dict[str, str]:
    """{regex de función S5: dirección de configuración S4} para las funciones 'Disabled' en el S4."""
    return {rx: a for a, rx in FUNCIONES_CONFIG if s4.value(a) == "Disabled"}


class ModoValoresDesconocido(ValueError):
    """No se pudo determinar si la plantilla guarda los ajustes en valores primarios o secundarios."""


# Direcciones S4 nominales de TC/TP y de la planta: son datos de placa, iguales en ambos modos (no se convierten).
PRIMARIOS_S4 = {"204", "205", "217", "218", "202", "203", "1101", "1102"}
# Ajustes S4 de corriente medidos en la entrada de tierra IE/IEE (relación 0217/0218 en vez de 0204/0205).
TIERRA_S4 = re.compile(r"^(13\d\d|27\d\d|31\d\d)$")


def factor_primario(origen: str, unidad: str, s4: S4Csv, ajuste: str = "") -> tuple[float | None, str]:
    """Factor secundario -> primario para un valor del S4 que se escribe en un ajuste de unidad 'A' o 'V'.
    (1.0, '') si el valor ya es primario o no depende de un TC/TP; (None, motivo) si no se puede convertir con
    certeza (se deja para revisar)."""
    if unidad not in ("A", "V") or origen.startswith(("lit:", "plano:")) or ajuste.startswith("Rated"):
        return 1.0, ""
    dirs = [d.lstrip("0") for d in re.findall(r"\b\d{4}\b", origen) if s4.param(d) is not None]
    if not dirs or any(d in PRIMARIOS_S4 for d in dirs):
        return 1.0, ""
    unidades = {s4.param(d).unit for d in dirs}
    f = lambda a: float(s4.value(a))
    try:
        if unidad == "A" and "A" in unidades:
            if any(TIERRA_S4.match(d) for d in dirs):
                return f("0217") / f("0218"), f"× {s4.value('0217')}/{s4.value('0218')} (TC de tierra)"
            return f("0204") / f("0205"), f"× {s4.value('0204')}/{s4.value('0205')} (TC de fases)"
        if unidad == "V" and "V" in unidades:
            if any(d.startswith("31") for d in dirs):
                return None, "tensión residual (Uen): conversión a primario no automatizada, revisar"
            return f("0202") * 1000 / f("0203"), f"× {f('0202') * 1000:g}/{s4.value('0203')} (TP)"
    except (TypeError, ValueError):
        return None, "faltan datos de TC/TP para convertir a primario"
    return 1.0, ""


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
    if regla in ("deshabilitada", "fuera_s4"):  # función no disponible en el S4 / etapa que el S4 no tiene
        return "Off"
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
    modo, evidencia = doc.modo_valores()
    if modo == "desconocido":
        raise ModoValoresDesconocido(
            "No se pudo determinar si la plantilla .teax guarda los ajustes en valores primarios o secundarios ("
            + evidencia + "). Usa una plantilla que tenga 50/51 o 27/59 y el TC/TP de fases.")
    ev = Evaluador(s4, planos)
    res = Resultado(b"", modo_valores=modo, evidencia_modo=evidencia)
    deshab = funciones_deshabilitadas(s4)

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
        off = next((a for rx, a in deshab.items() if re.search(rx, r["s5_funcion"])), None)
        if off:  # el CSV puede traer valores ocultos de funciones deshabilitadas: no se migran
            add(Paso(fuente, r["origen"], valor_o or "", destino, "", "no aplica",
                     f"función no disponible en S4 ({off} = Disabled)", r.get("notas", "")))
            continue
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
        factor, nota_f = 1.0, ""
        if modo == "primario" and v not in ("MAX", "∞"):
            try:
                float(v)
                numerico = True
            except ValueError:
                numerico = False
            if numerico:
                n0 = 1 if r.get("n") in ("*", "", None) else int(r["n"])
                factor, nota_f = factor_primario(r["origen"], doc.base_unit(r["s5_funcion"], r["s5_bloque"],
                                                                            r["s5_ajuste"], n0), s4, r["s5_ajuste"])
                if factor is None:
                    add(Paso(fuente, r["origen"], valor_o, destino, "", "error", "REVISAR: " + nota_f,
                             r.get("notas", "")))
                    continue
                # Sin redondear al paso de la plantilla: en primarios el paso depende del TC/TP de la plantilla, que
                # cambia con la migración (DIGSI 5 lo recalcula al importar).
                v = f"{float(v) * factor:.10g}"
        if r.get("n") == "*":  # todas las ocurrencias del nombre en el bloque
            outs = []
            for k in range(1, 20):
                o = doc.set_setting(r["s5_funcion"], r["s5_bloque"], r["s5_ajuste"], v, k, round_step=r["regla"] != "exacto" and factor == 1.0)
                if not o.ok:
                    break
                outs.append(o)
            out = outs[0] if outs else o
        else:
            out = doc.set_setting(r["s5_funcion"], r["s5_bloque"], r["s5_ajuste"], v, int(r.get("n") or 1),
                                  round_step=r["regla"] != "exacto" and factor == 1.0, clamp=r["regla"] == "limitar")
        p = Paso(fuente, r["origen"], valor_o, destino, out.valor_nuevo or v, "aplicado" if out.ok else "error",
                 out.detalle + (f" · primario {nota_f}" if nota_f else ""), r.get("notas", ""))
        p.factor = factor
        add(p)

    # Funciones que el S4 no tenía: si la plantilla las trae, todas sus etapas en Off.
    for rx, a in deshab.items():
        for f in doc.find_functions(rx):
            for b, n, el in f.settings:
                if n == "Mode" and el.attrib.get("isVisible") != "false":
                    out = doc.set_setting(rx, b, "Mode", "Off")
                    p = Paso("dex", a, "Disabled", f"{rx} > {b} > Mode", out.valor_nuevo or "Off",
                             "aplicado" if out.ok else "error", out.detalle,
                             f"función no disponible en S4 ({a}); la plantilla la trae: queda desactivada")
                    p.clave = (rx, b, "Mode", "1", "deshabilitada")
                    res.pasos.append(p)

    # Lo que manda es el .dex + CSV: etapas de protección de la plantilla que la migración no tocó (ningún ajuste
    # de la etapa vino del S4) quedan en Off. Solo funciones que disparan al interruptor; registros, mediciones y
    # supervisiones se mantienen. Si se escribió algún ajuste de la etapa, no se apaga (el S4 la tiene).
    con_disparo = doc.funciones_con_disparo()
    tipos = [f.type for f in doc.functions]
    for f in doc.functions:
        if f.el.attrib.get("id") not in con_disparo:
            continue
        bloques: dict[str, list] = {}
        for b, n, el in f.settings:
            bloques.setdefault(b, []).append((n, el))
        for b, items in bloques.items():
            modo = next((el for n, el in items if n == "Mode" and el.attrib.get("isVisible") != "false"), None)
            if modo is None or any(el.attrib.get("visibleUniqueId") in doc.escritos for _, el in items):
                continue
            antes = doc.current(modo)
            where = f"{f.fg} > {f.name}"
            out = doc.set_element(modo, where, "Off")
            p = Paso("dex", "no está en el S4", antes, f"{f.type} > {b} > Mode", out.valor_nuevo or "Off",
                     "aplicado" if out.ok else "error", where,
                     f"Etapa de la plantilla sin equivalente en el S4 (estaba en '{antes}'): queda desactivada. "
                     "Borrarla en DIGSI 5 si no se usa.")
            if tipos.count(f.type) == 1:  # auditable solo si el tipo de función es único en la plantilla
                p.clave = (f"^{re.escape(f.type)}$", b, "Mode", "1", "fuera_s4")
            res.pasos.append(p)
            res.fuera_s4.append((where, b, antes))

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
