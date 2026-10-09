"""Lectura de ajustes SIPROTEC 4 exportados desde DIGSI 4.

Formatos soportados:
  * XRIO (.xrio, exportación para OMICRON Test Universe): Parameter con ForeignId = dirección DIGSI.
  * XML genérico con elementos que tengan atributo/hijo Address/Addr/Adresse.
  * Texto/CSV/TSV de "Exportar/Imprimir ajustes": filas que empiezan con la dirección (p.ej. 1202 o 1202A).
"""
from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass

import xml.etree.ElementTree as ET

from .loaders import LoadedFile, strip_ns

ADDR_RE = re.compile(r"^\s*(\d{3,5}[A-Z]?)\b")
MODEL_RE = re.compile(r"\b(7[A-Z]{2}\d{2,3}[0-9A-Z\-\+]*)\b")


@dataclass
class S4Setting:
    address: str
    name: str
    value: str
    unit: str = ""
    block: str = ""  # bloque/función/grupo de ajustes de origen

    @property
    def base_address(self) -> str:
        """Dirección sin el sufijo 'A' (parámetro avanzado) ni ceros a la izquierda."""
        return re.sub(r"[A-Z]$", "", self.address).lstrip("0") or "0"


@dataclass
class S4Device:
    source: str
    model: str
    settings: list[S4Setting]


def _child_text(el: ET.Element, *names: str) -> str:
    for c in el:
        if strip_ns(c.tag) in names:
            return (c.text or "").strip()
    return ""


def _parse_xrio(root: ET.Element) -> list[S4Setting]:
    out: list[S4Setting] = []

    def walk(el: ET.Element, blocks: list[str]) -> None:
        tag = strip_ns(el.tag)
        if tag == "Block":
            blocks = blocks + [_child_text(el, "Name") or _child_text(el, "ForeignId")]
        if tag == "Parameter":
            fid = _child_text(el, "ForeignId")
            if ADDR_RE.match(fid or ""):
                out.append(S4Setting(
                    address=fid.strip(),
                    name=_child_text(el, "Name", "Description"),
                    value=_child_text(el, "Value"),
                    unit=_child_text(el, "Unit"),
                    block=" / ".join(b for b in blocks if b),
                ))
        for c in el:
            walk(c, blocks)

    walk(root, [])
    return out


def _parse_generic_xml(root: ET.Element) -> list[S4Setting]:
    out: list[S4Setting] = []
    keys = ("Address", "Addr", "Adresse", "Adr", "ForeignId", "Direccion", "Dirección")
    for el in root.iter():
        addr = next((el.attrib[k] for k in keys if k in el.attrib), "") or _child_text(el, *keys)
        if not addr or not ADDR_RE.match(addr):
            continue
        name = el.attrib.get("Name") or el.attrib.get("Text") or _child_text(el, "Name", "Text", "Description")
        value = el.attrib.get("Value") or el.attrib.get("Setting") or _child_text(el, "Value", "Setting", "Wert")
        unit = el.attrib.get("Unit") or _child_text(el, "Unit", "Einheit")
        out.append(S4Setting(addr.strip(), name, value, unit))
    return out


_HEADER_ALIASES = {
    "address": ("addr", "adr", "dirección", "direccion", "adresse", "address"),
    "name": ("parameter", "parámetro", "parametro", "name", "nombre", "texto"),
    "value": ("setting", "value", "valor", "ajuste", "wert", "einstellung"),
    "unit": ("unit", "unidad", "einheit"),
}


def _parse_text(text: str) -> list[S4Setting]:
    lines = [l for l in text.splitlines() if l.strip()]
    if not lines:
        return []

    # 1) Tabla delimitada con encabezado reconocible.
    sample = "\n".join(lines[:50])
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=";\t,|")
        rows = list(csv.reader(io.StringIO("\n".join(lines)), dialect))
    except csv.Error:
        rows = []
    for hi, header in enumerate(rows[:30]):
        cols = [h.strip().lower() for h in header]
        idx = {}
        for key, aliases in _HEADER_ALIASES.items():
            for i, c in enumerate(cols):
                if any(c.startswith(a) for a in aliases) and key not in idx:
                    idx[key] = i
        if "address" in idx and "value" in idx:
            out = []
            for r in rows[hi + 1:]:
                get = lambda k: r[idx[k]].strip() if k in idx and idx[k] < len(r) else ""
                if ADDR_RE.match(get("address")):
                    out.append(S4Setting(get("address"), get("name"), get("value"), get("unit")))
            if out:
                return out

    # 2) Texto de ancho fijo: "1202   50-2 PICKUP     2.00 A"
    out = []
    for l in lines:
        m = re.match(r"^\s*(\d{3,5}[A-Z]?)\s+(.+?)\s{2,}(.+?)\s*$", l)
        if not m:
            continue
        addr, name, rest = m.groups()
        parts = re.split(r"\s{2,}", rest)
        value = parts[-1]
        unit = ""
        um = re.match(r"^(-?[\d.,]+)\s*([A-Za-zΩ°%/]+)$", value)
        if um:
            value, unit = um.groups()
        out.append(S4Setting(addr, name.strip(), value.strip(), unit))
    return out


def parse(f: LoadedFile) -> S4Device:
    settings: list[S4Setting] = []
    raw = ""
    if f.kind == "xml":
        for root in f.xml_parts.values():
            s = _parse_xrio(root)
            settings += s or _parse_generic_xml(root)
            raw += ET.tostring(root, encoding="unicode")[:20000]
    else:
        settings = _parse_text(f.text)
        raw = f.text[:20000]

    m = MODEL_RE.search(raw) or MODEL_RE.search(f.name)
    return S4Device(source=f.name, model=m.group(1) if m else "", settings=settings)
