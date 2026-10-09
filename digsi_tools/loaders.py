"""Carga de archivos: XML plano, contenedores ZIP con XML dentro, o texto."""
from __future__ import annotations

import io
import re
import zipfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

TEXT_ENCODINGS = ("utf-8-sig", "utf-16", "cp1252", "latin-1")


@dataclass
class LoadedFile:
    name: str
    kind: str  # "xml" | "text"
    # Para "xml": nombre de parte -> raíz. Un XML plano tiene una sola parte "".
    xml_parts: dict[str, ET.Element] = field(default_factory=dict)
    text: str = ""


def strip_ns(tag: str) -> str:
    return tag.split("}", 1)[1] if tag.startswith("{") else tag


def decode_text(data: bytes) -> str:
    for enc in TEXT_ENCODINGS:
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("latin-1", errors="replace")


def _try_parse_xml(data: bytes) -> ET.Element | None:
    head = data[:2048].lstrip(b"\xef\xbb\xbf\xff\xfe\x00 \r\n\t")
    if not head.startswith(b"<"):
        return None
    try:
        return ET.parse(io.BytesIO(data)).getroot()
    except ET.ParseError:
        return None


def load_bytes(name: str, data: bytes) -> LoadedFile:
    """Detecta el formato: ZIP (con XML adentro), XML o texto."""
    if zipfile.is_zipfile(io.BytesIO(data)):
        parts: dict[str, ET.Element] = {}
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                root = _try_parse_xml(zf.read(info))
                if root is not None:
                    parts[info.filename] = root
        if parts:
            return LoadedFile(name, "xml", xml_parts=parts)

    root = _try_parse_xml(data)
    if root is not None:
        return LoadedFile(name, "xml", xml_parts={"": root})

    return LoadedFile(name, "text", text=decode_text(data))


def load_path(path: str) -> LoadedFile:
    with open(path, "rb") as fh:
        return load_bytes(re.split(r"[\\/]", path)[-1], fh.read())
