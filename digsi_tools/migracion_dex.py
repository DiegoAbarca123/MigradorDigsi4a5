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
PERFILES = {
    "7SJ62": ("7SK82", MAPPING),
    "7SJ64": ("7SJ85", ROOT / "mappings" / "7SJ64__7SJ85.csv"),
    "7SJ80": ("7SX80", ROOT / "mappings" / "7SJ80__7SX80.csv"),
    "7UT63": ("7UT86", ROOT / "mappings" / "7UT63__7UT86.csv"),
}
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
    perfil: str = "7SJ62→7SK82"
    archivo_mapeo: str = ""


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
    ("0154", "UFQP|OFQP|FreqChgRte"),    # frecuencia (81 / 81R)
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


class EntradaNoCompatible(ValueError):
    """La entrada requiere un perfil o un tratamiento aún no implementado."""


# Direcciones S4 nominales de TC/TP y de la planta: son datos de placa, iguales en ambos modos (no se convierten).
PRIMARIOS_S4 = {"204", "205", "217", "218", "202", "203", "1101", "1102"}
# Ajustes S4 de corriente medidos en la entrada de tierra IE/IEE (relación 0217/0218 en vez de 0204/0205).
TIERRA_S4 = re.compile(r"^(13\d\d|27\d\d|31\d\d)$")


def tc_tierra_s4(s4: S4Csv) -> tuple[str, str, str]:
    """Direcciones del TC de tierra (primario, secundario) y su nombre. 7SJ: 0217/0218. 7UT: el transformador
    anexo IXn (07n2/07n3) al que 0424 asigna la protección de sobreintensidad de tierra (24xx)."""
    if s4.param("0217") is not None or s4.param("0712") is None:
        return "0217", "0218", "TC de tierra"
    m = re.search(r"IX\s*([123])", s4.value("0424") or "", re.I)
    n = m.group(1) if m else "1"
    return f"07{n}2", f"07{n}3", f"TC de tierra IX{n}"


def es_tierra_s4(d: str, s4: S4Csv) -> bool:
    """Ajuste de corriente medido en la entrada de tierra. En el 7UT, 24xx es la sobreintensidad de tierra (IX)."""
    return bool(TIERRA_S4.match(d)) or (d.startswith("24") and len(d) == 4 and s4.param("0712") is not None)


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
            if any(es_tierra_s4(d, s4) for d in dirs):
                p, sec, nombre = tc_tierra_s4(s4)
                return f(p) / f(sec), f"× {s4.value(p)}/{s4.value(sec)} ({nombre})"
            return f("0204") / f("0205"), f"× {s4.value('0204')}/{s4.value('0205')} (TC de fases)"
        if unidad == "V" and "V" in unidades:
            if any(d.startswith("31") and d not in {"3106", "3107", "3109"} for d in dirs):
                return None, "magnitud de tensión de tierra sin conversión definida"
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
        if origen.startswith("texto:"):
            direccion = origen[6:]
            if not re.fullmatch(r"\d{4}", direccion):
                return None, "dirección de texto no válida"
            parametro = self.s4.param(direccion)
            return (parametro.raw if parametro and parametro.raw else None), "dex"
        if origen.startswith("ciclos:"):
            direcciones = origen[7:].split("&")
            if len(direcciones) != 2 or not all(re.fullmatch(r"\d{4}", a) for a in direcciones):
                return None, "dependencia de frecuencia no válida"
            valores = [self.s4.value(a) for a in direcciones]
            return (" | ".join(valores) if all(valores) else None), "dex"
        if origen.startswith("estado:"):
            direcciones = origen[7:].split("&")
            if not all(re.fullmatch(r"\d{4}", a) or
                       (a.startswith("Flx ") and self.s4.param(a) is not None) for a in direcciones):
                return None, "combinación de habilitadores no válida"
            valores = [self.s4.value(a) for a in direcciones]
            return (" | ".join(valores) if all(valores) else None), "dex"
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
    if regla == "ambas_deshabilitadas":
        valores = [x.strip() for x in v.split("|")]
        return "Off" if valores == ["Disabled", "Disabled"] else None
    if regla in ("demanda_ventana_raw", "demanda_paso_raw"):
        m = re.fullmatch(r"\s*(\d+)\s+Min per\.,\s*(\d+)\s+Subs?\.?\s*", v, re.I)
        if not m:
            return None
        ventana, subperiodos = map(int, m.groups())
        if not (1 <= ventana <= 60 and subperiodos > 0 and ventana % subperiodos == 0):
            return None
        return str(ventana) if regla == "demanda_ventana_raw" else f"{ventana // subperiodos} min"
    if regla == "ciclos_a_s_cent":
        try:
            ciclos, frecuencia = (float(x.strip()) for x in v.split("|"))
            if not math.isfinite(ciclos) or not math.isfinite(frecuencia) or ciclos < 0 or frecuencia <= 0:
                return None
            segundos = ciclos / frecuencia
            if abs(segundos * 100 - round(segundos * 100)) > 1e-8:
                return None  # paso del campo S5: 0,01 s; no redondear silenciosamente
            return f"{segundos:.10g}"
        except (ValueError, OverflowError):
            return None
    if regla == "solo_off":
        valores = [x.strip() for x in v.split("|")]
        return "Off" if valores and valores[-1] == "OFF" else None
    if regla == "mva_a_va":
        return f"{float(v) * 1000000:.10g}"
    if regla == "habilitar_inversa_iec":
        valores = [x.strip() for x in v.split("|")]
        if len(valores) != 3:
            return None
        if valores[0] == "Definite Time only" and valores[1] in {"ON", "OFF"}:
            return "Off"
        if valores[0] != "Time Overcurrent Curve  IEC":
            return None
        return aplicar_regla("habilitar_finito", v)
    if regla == "habilitar_subfrecuencia":
        valores = [x.strip() for x in v.split("|")]
        if len(valores) != 3:
            return None
        if valores[-1] == "ON - overfrequency stage":
            valores[-1] = "OFF"
        return aplicar_regla("habilitar", " | ".join(valores))
    if regla == "umbral_etapa":
        return None if v == "∞" else v
    if regla == "habilitar_sobrefrecuencia":
        valores = [x.strip() for x in v.split("|")]
        if len(valores) != 3 or any(x not in {"Enabled", "Disabled", "ON", "OFF"} for x in valores[:-1]):
            return None
        if any(x in {"Disabled", "OFF"} for x in valores[:-1]):
            return "Off"
        return {"OFF": "Off", "ON - overfrequency stage": "On"}.get(valores[-1])
    if regla == "grupo_unico":
        return "settingsGroup1" if v == "Disabled" else None
    if regla == "celsius_si":
        return "UnitSI" if v == "Degree Celsius" else None
    if regla == "dfdt_descendente":
        valores = [x.strip() for x in v.split("|")]
        if len(valores) != 2 or valores[1] != "Rate of Frequency Change (df/dt) falling":
            return None
        return {"ON": "On", "OFF": "Off"}.get(valores[0])
    if regla == "curva_iec":
        valores = [x.strip() for x in v.split("|")]
        if len(valores) != 2 or valores[0] != "Time Overcurrent Curve  IEC":
            return None
        return {"Normal Inverse": "IEC Normal Inverse", "Very Inverse": "IEC Very Inverse",
                "Extremely Inverse": "IEC Extremely Inverse", "Long Inverse": "IEC Long Inverse"}.get(valores[1])
    if regla in ("habilitar", "habilitar_finito", "metodo_direccional"):
        valores = [x.strip() for x in v.split("|")]
        if len(valores) < 2:
            return None
        if regla == "metodo_direccional":
            if valores[0] != "cos phi / sin phi measurement (standard)":
                return None
            return {"COS phi": "CosPhi", "SIN phi": "SinPhi"}.get(valores[1])
        activos = {"ON", "Enabled", "Time Overcurrent Curve  IEC", "Definite Time only",
                   "Without ambient temperature measurement"}
        inactivos = {"OFF", "Disabled"}
        # No interpretar opciones desconocidas como Enabled.
        if any(x not in activos | inactivos for x in valores[:-1]):
            return None
        if any(x in inactivos for x in valores[:-1]):
            return "Off"
        ultimo = valores[-1]
        if regla == "habilitar_finito":
            if ultimo == "∞":
                return "Off"
            try:
                return "On" if math.isfinite(float(ultimo)) else None
            except ValueError:
                return None
        return {"ON": "On", "OFF": "Off", "ON - underfrequency stage": "On"}.get(ultimo)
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
    if regla == "solo_inactivo":
        return "Off" if v == "∞" else None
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
    if regla in ("demanda_periodo", "demanda_actualizacion"):
        # Solo está verificada la ventana con un subperiodo; no inferir
        # otras ventanas a partir del número normalizado por el lector CSV.
        m = re.fullmatch(r"([\d.]+)\s+Min per\.,\s*1 Sub\.", v)
        if not m:
            return None
        return m[1] if regla == "demanda_periodo" else f"{float(m[1]):g} min"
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


def _restriccion_contexto(regla: str, doc: TeaxDoc) -> str:
    """Limita equivalencias de alcance global al contexto que está demostrado."""
    if regla == "grupo_unico":
        el, _ = doc.find_setting("AppType_SP11#aplicacion", "General", "Number settings groups")
        if el is None or doc.current(el) != "1":
            return "Se requiere una plantilla con un único grupo de ajustes; no se reducen ni descartan grupos."
    if regla == "celsius_si":
        el, _ = doc.find_setting("AppType_SP11#aplicacion", "Localization", "Unit system")
        if el is None or doc.current(el) != "UnitSI":
            return "El destino no está en SI; cambiar el sistema global requiere revisar las demás magnitudes."
    return ""


def _restriccion_7ut(s4, doc: TeaxDoc, fila: dict) -> str:
    """Evita asignar valores a otro lado o punto de medida por semejanza de nombres."""
    if not s4.mlfb.startswith("7UT63"):
        return ""
    fn, origen = fila.get("s5_funcion", ""), fila.get("origen", "")
    if "FNType_3ph_overcurrent_3pol" in fn and "Transformer side 2" in fn:
        if s4.value("0420") != "Measuring location 2" or re.sub(r"\s+", "", s4.value("0220")) != "S1:M1,S2:M2":
            return "La sobrecorriente de fase no está demostrada en M2/lado 2 para este origen."
    if "FNType_1ph_overcurrent" in fn or ("FNType_MUCurrent_1ph" in fn and origen in {"0712", "0713"}):
        if s4.value("0251") != "Side 2 earth" or s4.value("0424") != "Auxiliary CT IX1":
            return "IX1 no está declarado como tierra del lado 2 y entrada de la sobrecorriente en el origen."
        a, _ = doc.find_setting(r"^FNType_MUCurrent_1ph$@@^Power system$@@^Meas.point I-1ph 1$",
                                "General", "Measuring-point ID")
        b, _ = doc.find_setting(r"^FGType_PowerTransformerStarpoint#grupo$@@^Transform\. neut\.p 1$",
                                "General", "M I-1ph uses MeasP with ID")
        if a is None or b is None or doc.current(a) != doc.current(b):
            return "La función de neutro no está vinculada inequívocamente al punto de medida I-1ph 1."
    return ""


def migrar(s4: S4Csv, planos: dict, plantilla: bytes, mapping: Path = MAPPING,
           convenciones: Path | None = None, rutas: Path | None = None) -> Resultado:
    perfil = next(((origen, destino, archivo) for origen, (destino, archivo) in PERFILES.items()
                   if s4.mlfb.startswith(origen)), None)
    if mapping == MAPPING and perfil is None:
        raise EntradaNoCompatible(
            f"No hay perfil para MLFB {s4.mlfb or 'desconocido'}. "
            "Se requiere un mapeo específico y validado para este equipo.")
    if mapping == MAPPING and perfil:
        mapping = perfil[2]
    motor = perfil is not None and perfil[0] == "7SJ62"
    grupos = {p.group for p in s4.params if p.group}
    if grupos - {"A"}:
        raise EntradaNoCompatible(
            "La migración actual solo admite el grupo A. Se detectaron grupos "
            + ", ".join(sorted(grupos)) + "; no se genera el archivo para evitar sobrescribir grupos distintos.")
    doc = TeaxDoc(plantilla)
    if perfil is not None:
        products = [e.get("productCode", "") for e in doc.root.iter()
                    if e.tag.split("}")[-1] == "HardwareUnit" and e.get("productCode")]
        if not any(p.startswith(perfil[1]) for p in products):
            raise EntradaNoCompatible(
                f"El perfil {perfil[0]} requiere una plantilla {perfil[1]} con identificación de hardware.")
    modo, evidencia = doc.modo_valores()
    if modo == "desconocido":
        raise ModoValoresDesconocido(
            "No se pudo determinar si la plantilla .teax guarda los ajustes en valores primarios o secundarios ("
            + evidencia + "). Usa una plantilla que tenga 50/51 o 27/59 y el TC/TP de fases.")
    if not motor and modo != "secundario":
        raise ModoValoresDesconocido("Este perfil en desarrollo solo admite plantillas en valores secundarios; "
                                     "faltan reglas verificadas de conversión por lado y TC/TP.")
    if not motor and (convenciones or rutas):
        raise EntradaNoCompatible("Las convenciones EESS del motor no se aplican a otros perfiles.")
    ev = Evaluador(s4, planos)
    res = Resultado(b"", modo_valores=modo, evidencia_modo=evidencia,
                    perfil=f"{perfil[0]}→{perfil[1]}" if perfil else "personalizado",
                    archivo_mapeo=str(mapping))
    deshab = funciones_deshabilitadas(s4) if motor else {}
    if not motor:
        res.pendientes.append("Perfil en desarrollo: solo se escriben correspondencias específicas comprobadas; "
                              "los ajustes, rutas, funciones y lógica no cubiertos permanecen sin validar.")
        if s4.mlfb.startswith("7SJ64") and s4.value("0170") == "Enabled" and s4.value("7001") == "ON":
            res.pendientes.append("La protección de fallo de interruptor está habilitada en S4 (0170/7001). "
                                  "Se han identificado parámetros del bloque 50BF, pero deben verificarse "
                                  "la activación, los contactos, las señales de arranque y el disparo.")
        seleccion_tierra = s4.param("0613")
        if (s4.mlfb.startswith("7SJ64") and seleccion_tierra is not None
                and "calculated" in seleccion_tierra.raw.lower()):
            res.pendientes.append("La sobrecorriente de tierra usa 3I0 calculado en S4; el manual 7SJ82-85 V07, "
                                  "páginas 379-380, indica que la función básica no ofrece el selector IN/3I0. "
                                  "Verificar la fuente efectiva y sustituir o configurar la función adecuada en DIGSI 5 "
                                  "antes de habilitarla. No se trasladan automáticamente sus umbrales.")
        elif s4.mlfb.startswith("7SJ64"):
            res.pendientes.append("No se trasladan los umbrales de sobrecorriente de tierra hasta verificar "
                                  "la fuente de medida y la función S5 compatible para este equipo.")
        if s4.mlfb.startswith("7SJ80") and s4.value("4201") == "ON":
            res.pendientes.append("La protección térmica está ON en S4 (4201). Su réplica y habilitación "
                                  "aún no se han traducido ni verificado en el destino.")
        if (s4.mlfb.startswith("7SJ80") and seleccion_tierra is not None
                and "measured" in seleccion_tierra.raw.lower()):
            el_ct, _ = doc.find_setting(r"^FNType_MUCurrent_3ph$", "CT 3-phase", "CT connection")
            tipo_ct = doc.current(el_ct) if el_ct is not None else "no identificado"
            res.pendientes.append("El origen selecciona IE medida (0613); el punto de corriente S5 declara "
                                  f"{tipo_ct}. Comprobar entrada de neutro, relación TC 0217/0218 y cableado "
                                  "antes de validar la sobrecorriente de tierra, incluso si las etapas están OFF.")
        if s4.mlfb.startswith("7SJ80") and s4.value("0235") == "YES":
            res.pendientes.append("La conservación de la imagen térmica S5 tiene un límite documentado de 500 minutos "
                                  "sin alimentación (manual 7SX800 V08.70, p. 698). Verificar su equivalencia "
                                  "con la memoria no volátil del origen y la versión real del equipo.")
        if s4.mlfb.startswith("7UT63"):
            res.pendientes.append("La protección diferencial y sus lados requieren validar toda la característica, "
                                  "las conexiones, las relaciones de TC y los límites de estabilización.")
            res.pendientes.append("Los ajustes monofásicos de tierra requieren verificar el canal IX1, su lado y "
                                  "la asignación física en DIGSI 5; un ID coincidente dentro del TEA-X no prueba "
                                  "el cableado. La habilitación y el bloqueo inrush no se consideran migrados.")
    etapas_s4: set[tuple[str, str]] = set()

    filas = [(r, False) for r in _rows(mapping) + (_rtd_rows() if motor else [])]
    if convenciones:
        filas += [(r, True) for r in _rows(convenciones)]
    # Perfil motor: S4 270x es sobrecorriente monofásica. Si el destino
    # instancia un punto I-1ph y una única protección 1ph, conservar esa
    # arquitectura en lugar de duplicar el toroidal en el punto trifásico.
    monofasicas = [f for f in doc.find_functions(r"^FNType_1ph_overcurrent")
                  if doc.parent[f.el].get("applicationLibItemName") == "FGType_StandardUI_1ph"]
    entrada_1ph = doc.find_functions(r"^FNType_MUCurrent_1ph$")
    topologia_1ph = motor and len(monofasicas) == 1 and len(entrada_1ph) == 1
    for r, es_conv in filas:
        r = dict(r)
        if not es_conv and r["s5_funcion"] == "Undervoltage" and doc.find_functions(r"^FNType_Undervoltage_3ph_3pol$"):
            r["s5_funcion"] = r"^FNType_Undervoltage_3ph_3pol$"
        if not es_conv and r["s5_funcion"] == "3ph_overcurrent" and doc.find_functions(r"^FNType_3ph_overcurrent_3pol$"):
            r["s5_funcion"] = r"^FNType_3ph_overcurrent_3pol$"
        if (topologia_1ph and not es_conv and r["s5_funcion"] == "Gnd_overcurrent"
                and re.search(r"\b27\d\d\b", r["origen"])):
            r["s5_funcion"] = "^" + re.escape(monofasicas[0].type) + "$"
            r["notas"] = r.get("notas", "") + " · S4 monofásico → función 1ph del destino con punto I-1ph independiente"
        elif (motor and not es_conv and r["s5_funcion"] == "Gnd_overcurrent"
              and re.search(r"\b27\d\d\b", r["origen"])
              and doc.find_functions(r"^FNType_Gnd_overcurrent$")):
            r["s5_funcion"] = r"^FNType_Gnd_overcurrent_Bas$"
            r["notas"] = r.get("notas", "") + " · 270x conserva función básica independiente; 130x usa función de tierra ampliada"
        clave = (r["s5_funcion"], r["s5_bloque"], r["s5_ajuste"], r.get("n") or "1", r["regla"])

        def add(p, clave=clave):
            p.clave = clave
            res.pasos.append(p)
        destino = f"{r['s5_funcion']} > {r['s5_bloque']} > {r['s5_ajuste']}" + (f" [{r['n']}]" if r.get("n") not in ("1", "", None) else "")
        valor_o, fuente = ev.evaluar(r["origen"])
        if r["regla"] in ("demanda_periodo", "demanda_actualizacion") and s4.param(r["origen"]):
            param = s4.param(r["origen"])
            valor_o = f"{param.value} {param.unit}"
        if (topologia_1ph and not es_conv and r["origen"] in ("0217", "0218", "=0217/0218", "0251")
                and r["s5_funcion"] == "MUCurrent_3ph"):
            add(Paso(fuente, r["origen"], valor_o or "", destino, "", "no aplica",
                     "El toroidal se migra al punto I-1ph independiente; no se duplica en I-3ph."))
            continue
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
        if not es_conv:
            for fn in doc.find_functions(r["s5_funcion"]):
                etapas_s4.add((fn.el.get("id", ""), r["s5_bloque"]))
        try:
            v = aplicar_regla(r["regla"], valor_o)
        except (ValueError, TypeError) as exc:
            add(Paso(fuente, r["origen"], valor_o, destino, "", "error", str(exc), r.get("notas", "")))
            continue
        if v is None:
            if r["regla"] == "umbral_etapa" and valor_o == "∞":
                add(Paso(fuente, r["origen"], valor_o, destino, "", "no aplica",
                         "Umbral infinito representado mediante Mode Off; no se escribe un infinito numérico."))
                continue
            add(Paso(fuente, r["origen"], valor_o, destino, "", "omitido",
                                  "∞ o valor sin equivalencia", r.get("notas", "")))
            continue
        restriccion = _restriccion_contexto(r["regla"], doc) or _restriccion_7ut(s4, doc, r)
        if restriccion:
            add(Paso(fuente, r["origen"], valor_o, destino, "", "error", restriccion, r.get("notas", "")))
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
                o = doc.set_setting(r["s5_funcion"], r["s5_bloque"], r["s5_ajuste"], v, k, round_step=False)
                if not o.ok:
                    break
                outs.append(o)
            out = outs[0] if outs else o
        else:
            out = doc.set_setting(r["s5_funcion"], r["s5_bloque"], r["s5_ajuste"], v, int(r.get("n") or 1),
                                  round_step=False, clamp=False)
        if (not out.ok and r["s5_ajuste"] == "Mode" and v.lower() == "off" and valor_o.split(" | ")[-1] == "∞"
                and doc.find_functions(r["s5_funcion"])
                and not any(b == r["s5_bloque"] for f in doc.find_functions(r["s5_funcion"])
                            for b, _, _ in f.settings)):
            add(Paso(fuente, r["origen"], valor_o, destino, v, "no aplica",
                     "Etapa deshabilitada en S4 (∞) y no instanciada en destino."))
            continue
        p = Paso(fuente, r["origen"], valor_o, destino, out.valor_nuevo or v, "aplicado" if out.ok else "error",
                 out.detalle + (f" · primario {nota_f}" if nota_f else ""), r.get("notas", ""))
        p.factor = factor
        add(p)
        if out.ok and "fuera del rango" in out.detalle:
            res.pendientes.append(
                f"{r['origen']} → {destino}: se conservó el valor de origen ({v}) "
                f"sin limitarlo. {out.detalle}. Su admisibilidad en DIGSI 5 queda pendiente.")

    # No conservar activas las variantes sustituidas por funciones más completas.
    from .funciones import VARIANTES
    for antigua, nueva in (VARIANTES.items() if motor else []):
        if not doc.find_functions("^" + nueva + "$"):
            continue
        for f in doc.find_functions("^" + antigua + "$"):
            for b, n, el in f.settings:
                if n == "Mode" and el.get("isVisible") != "false":
                    out = doc.set_element(el, f.name, "Off")
                    p = Paso("dex", "variante sustituida", "", f"{f.type} > {b} > Mode", "Off",
                             "aplicado" if out.ok else "error", out.detalle,
                             f"Los ajustes S4 se aplican a la variante {nueva} incorporada.")
                    p.clave = ("^" + f.type + "$", b, n, "1", "fuera_s4")
                    res.pasos.append(p)

    # Funciones que el S4 no tenía: si la plantilla las trae, todas sus etapas en Off.
    for rx, a in deshab.items():
        for f in doc.find_functions(rx):
            for b, n, el in f.settings:
                if n == "Mode" and el.attrib.get("isVisible") != "false":
                    out = doc.set_element(el, f"{f.fg} > {f.name}", "Off")
                    p = Paso("dex", a, "Disabled", f"{rx} > {b} > Mode", out.valor_nuevo or "Off",
                             "aplicado" if out.ok else "error", out.detalle,
                             f"función no disponible en S4 ({a}); la plantilla la trae: queda desactivada")
                    p.clave = (rx, b, "Mode", "1", "deshabilitada")
                    res.pasos.append(p)

    # Lo que manda es el .dex + CSV: etapas de protección de la plantilla que la migración no tocó (ningún ajuste
    # de la etapa vino del S4) quedan en Off. Solo funciones que disparan al interruptor; registros, mediciones y
    # supervisiones se mantienen. Si se escribió algún ajuste de la etapa, no se apaga (el S4 la tiene).
    con_disparo = doc.funciones_con_disparo() if motor else set()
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
            if (f.el.get("id", ""), b) in etapas_s4:
                res.pendientes.append(
                    f"{f.fg} > {f.name} > {b}: existe en S4 pero no se pudo migrar; "
                    "se conserva el modo de la plantilla y requiere revisión.")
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

    if s4.routes and not rutas:
        res.pendientes.append(
            f"El CSV contiene {len(s4.routes)} asignaciones de señales. No se ha ejecutado una traducción "
            "individual de la matriz S4 a S5; las rutas heredadas de la plantilla no acreditan su migración.")
    if any("CFC" in r.target.upper() for r in s4.routes):
        res.pendientes.append(
            "El CSV contiene señales CFC, pero sus asignaciones no describen los bloques, conexiones internas "
            "ni orden de ejecución del programa. La lógica CFC no está traducida desde el origen.")
    res.teax = doc.to_bytes()
    res.escritos = set(doc.escritos)
    return res
