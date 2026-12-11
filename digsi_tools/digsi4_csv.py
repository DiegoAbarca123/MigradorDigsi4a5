"""Lector de la exportación CSV de DIGSI 4 (Imprimir/Exportar equipo) y del contenedor .dex.

El CSV trae en texto todo lo que el .dex guarda en binario (PARA/par.psp):
configuración de funciones, ajustes por grupo, interfaces y la matriz de asignación.
Exportaciones en español: títulos de sección, nombres de funciones flexibles y textos de opciones se traducen
al inglés con mappings/digsi4_textos_es.csv (equivalencias verificadas); lo que no está en el diccionario queda
tal cual y se lista en S4Csv.sin_traducir.
"""
from __future__ import annotations

import io
import re
import zipfile
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import xml.etree.ElementTree as ET

from .loaders import decode_text, strip_ns

MATRIX_HEADER = "Masking I/O (Configuration Matrix)"
TEXTOS_ES = Path(__file__).resolve().parent.parent / "mappings" / "digsi4_textos_es.csv"


@lru_cache(maxsize=1)
def textos_es() -> dict[str, dict[str, str]]:
    """{'valor'|'seccion'|'flx'|'unidad': {texto en español: texto en inglés}}."""
    out: dict[str, dict[str, str]] = {"valor": {}, "seccion": {}, "flx": {}, "unidad": {}}
    if TEXTOS_ES.exists():
        for line in TEXTOS_ES.read_text(encoding="utf-8-sig").splitlines()[1:]:
            if line.strip() and not line.startswith("#"):
                tipo, es, en = (line.split(";") + ["", ""])[:3]
                out.setdefault(tipo.strip(), {})[es.strip()] = en.strip()
    return out


@dataclass
class S4Param:
    address: str        # "0204", "1204", "0251A", "Flx 01"
    name: str
    value: str          # valor normalizado: punto decimal, "∞" para oo
    unit: str
    section: str        # "Power System Data 1", "DMT / IDMT Phase/Earth Overcurrent", ...
    group: str = ""     # grupo de ajustes (A-D) o "" si no aplica
    raw: str = ""

    @property
    def base(self) -> str:
        return re.sub(r"[A-Z]$", "", self.address).lstrip("0") or "0"

    @property
    def advanced(self) -> bool:
        return self.address[-1:] == "A" and self.address[:-1].isdigit()


@dataclass
class S4Route:
    target: str      # "Binary inputs", "Binary outputs", "LEDs", "Function keys", "CFC-Source", ...
    fno: str         # número de información DIGSI 4 ("00511") o "" si es una señal de usuario
    signal: str
    code: str        # "H1", "U1", "L2", "X", "IO"...

    @property
    def channel(self) -> str:
        m = re.search(r"(\d+)$", self.code)
        return m.group(1) if m else ""

    @property
    def mode(self) -> str:
        m = re.match(r"([A-Za-z]+)", self.code)
        return m.group(1) if m else self.code


@dataclass
class S4Csv:
    device: str = ""
    mlfb: str = ""
    exported: str = ""
    params: list[S4Param] = field(default_factory=list)
    routes: list[S4Route] = field(default_factory=list)
    info: dict[str, dict[str, str]] = field(default_factory=dict)  # sección -> {clave: valor} (interfaces, tiempo...)
    idioma: str = "en"
    sin_traducir: list[tuple[str, str]] = field(default_factory=list)  # (dirección, texto) en español sin equivalencia

    def param(self, address: str) -> S4Param | None:
        base = re.sub(r"(?<=\d)[A-Z]$", "", address).lstrip("0")
        return next((p for p in self.params if p.base == base), None)

    def value(self, address: str, default: str = "") -> str:
        p = self.param(address)
        return p.value if p else default

    def routes_to(self, target: str) -> list[S4Route]:
        return [r for r in self.routes if r.target == target]


def normalize(raw: str) -> tuple[str, str]:
    """'3,30 kV' -> ('3.30', 'kV'); 'oo A' -> ('∞', 'A'); 'ON' -> ('ON', '')."""
    v = raw.strip()
    m = re.fullmatch(r"(oo|∞|-?\d+(?:[.,]\d+)?)\s*([^\d\s].*)?", v)
    if m:
        num = "∞" if m.group(1) in ("oo", "∞") else m.group(1).replace(",", ".")
        return num, (m.group(2) or "").strip()
    return v, ""


_NO_TRADUCIR = re.compile(r"^(-?[\d.]+|∞|[A-Z]?\d[\w ,/()<>.-]*|U\w{1,4}(, \w+)*|L1 L2 L3|L1 L3 L2|Pt \d+ Ohm|Ni \d+ Ohm|"
                          r"Uph-ph|Uph-e|U1|[\d\s:.]+|IL1, IL2, IL3.*)$")


def parse_csv(text: str) -> S4Csv:
    out = S4Csv()
    tr = textos_es()
    if re.search(r"^(Grupo [A-D] de par|Ordenaci|Capacidad de funci)", text, re.M):
        out.idioma = "es"
    section, group, in_matrix, expect_title = "", "", False, False
    for line in text.splitlines():
        if not line.strip() or line.startswith("%"):
            continue
        if not line.startswith(";"):
            title = line.strip()
            if out.idioma == "es":
                base = re.sub(r"\s*\((Secondary|Primary) Values\)$", "", title)
                sufijo = title[len(base):]
                title = tr["seccion"].get(base, base) + sufijo
                m = re.fullmatch(r"Grupo ([A-D]) de parámetros", title)
                if m:
                    title = f"Setting Group {m.group(1)}"
            if title.startswith("Device:"):
                out.device = title.split(";")[1].strip() if ";" in title else ""
                if re.fullmatch(r"TAG\W*", out.device, re.I):
                    out.device = ""  # el propio CSV declara un TAG incompleto
                continue
            if re.search(r"\d{4} at \d", title):
                out.exported = title
                continue
            if title == MATRIX_HEADER:
                in_matrix, expect_title, group = True, True, ""
                continue
            m = re.fullmatch(r"Setting Group ([A-D])", title)
            if m:
                in_matrix, expect_title, group = False, True, m.group(1)
                continue
            if title in ("Interfaces", "Additional Functions"):
                in_matrix, expect_title, group = False, True, ""
                section = title
                continue
            if not expect_title:  # un título suelto cierra la matriz (p. ej. "Power System Data 1")
                in_matrix, group = False, ""
            section = re.sub(r"\s*\((Secondary|Primary) Values\)$", "", title)
            expect_title = False
            continue

        cells = line.split(";")[1:]
        cells += [""] * (3 - len(cells))
        a, b, c = (x.strip() for x in cells[:3])
        if in_matrix:
            out.routes.append(S4Route(section, a, b, c))
        elif a and b and re.match(r"^(\d{3,5}[A-Z]?|Flx \d+A?)$", a):
            if section in ("Power System Data 1", "Oscillographic Fault Records", "Device", "Device Configuration"):
                g = ""
            else:
                g = group
            if not c and section.startswith("Setting Group"):
                continue
            val, unit = normalize(c)
            if out.idioma == "es" and not unit:
                if val in tr["valor"]:
                    val = tr["valor"][val]
                elif val and not _NO_TRADUCIR.match(val):
                    out.sin_traducir.append((a, val))
            elif out.idioma == "es" and unit in tr["unidad"]:  # '60 minutos periodo, 1 subperiodo' (8301)
                unit = tr["unidad"][unit]
            if a.startswith("Flx"):  # funciones flexibles: la "dirección" se repite, la clave es la descripción
                b = tr["flx"].get(b, b) if out.idioma == "es" else b
                a = f"{a}:{b}"
            out.params.append(S4Param(a, b, val, unit, section, g, c))
        else:
            key = (b or a).rstrip(":").strip()
            if key and key != "MLFB":
                out.info.setdefault(section, {})[key] = c
            elif key == "MLFB":
                out.mlfb = c
    # Filas "lista de bloques" del grupo (p. ej. ';0004;Power System Data 2;') no son ajustes.
    out.params = [p for p in out.params if p.raw or p.value]
    return out


# --------------------------------------------------------------------------- .dex
@dataclass
class DexInfo:
    mlfb: str = ""
    firmware: str = ""
    files: list[str] = field(default_factory=list)
    iec61850: dict[str, str] = field(default_factory=dict)
    raw_header: str = ""


def parse_dex(data: bytes) -> DexInfo:
    info = DexInfo()
    off = data.find(b"PK\x03\x04")
    head = data[:off if off > 0 else 200]
    parts = [p.decode("latin-1") for p in head.split(b"\x00") if p.strip()]
    info.raw_header = " | ".join(parts)
    m = re.search(rb"(7[A-Z]{2}\d{3,5}[0-9A-Z\-]+)", head)
    info.mlfb = m.group(1).decode() if m else ""
    m = re.search(rb"V\d+\.\d+\.\d+", head)
    info.firmware = m.group(0).decode() if m else ""
    if off < 0:
        return info
    zf = zipfile.ZipFile(io.BytesIO(data[off:]))
    info.files = zf.namelist()
    icd = next((n for n in info.files if n.lower().endswith(("par.icd", "par.iid"))), None)
    if icd:
        try:
            root = ET.fromstring(zf.read(icd))
            ied = next((e for e in root.iter() if strip_ns(e.tag) == "IED"), None)
            if ied is not None:
                info.iec61850["IED"] = ied.attrib.get("name", "")
                info.iec61850["Tipo"] = ied.attrib.get("type", "")
            for p in root.iter():
                if strip_ns(p.tag) == "P" and p.attrib.get("type") in ("IP", "IP-SUBNET", "IP-GATEWAY"):
                    info.iec61850[p.attrib["type"]] = (p.text or "").strip()
            info.iec61850["Logical devices"] = str(sum(1 for e in root.iter() if strip_ns(e.tag) == "LDevice"))
            info.iec61850["GOOSE (GSEControl)"] = str(sum(1 for e in root.iter() if strip_ns(e.tag) == "GSEControl"))
            info.iec61850["Datasets"] = str(sum(1 for e in root.iter() if strip_ns(e.tag) == "DataSet"))
        except ET.ParseError:
            pass
    return info


def load_csv_bytes(data: bytes) -> S4Csv:
    return parse_csv(decode_text(data))


def is_digsi4_csv(text: str) -> bool:
    return MATRIX_HEADER in text or text.lstrip().startswith("Device:")
