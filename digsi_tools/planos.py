"""Extracción de datos de ingeniería desde planos (PDF con texto, DXF, TXT).

Los planos escaneados (imagen) no tienen texto extraíble: requieren OCR.
"""
from __future__ import annotations

import glob
import io
import os
import re
import subprocess
import tempfile
from collections import Counter
from dataclasses import dataclass, field

from .loaders import decode_text


@dataclass
class Hallazgo:
    tipo: str      # "TC", "TP", "Función ANSI", "Equipo", "Entrada binaria", ...
    valor: str
    contexto: str
    archivo: str


@dataclass
class PlanosInfo:
    hallazgos: list[Hallazgo] = field(default_factory=list)
    sin_texto: list[str] = field(default_factory=list)  # PDFs sin texto (probablemente escaneados)

    def valores(self, tipo: str) -> Counter[str]:
        return Counter(h.valor for h in self.hallazgos if h.tipo == tipo)


def find_oda_converter() -> str | None:
    """Busca ODA File Converter (gratuito) para convertir DWG -> DXF."""
    env = os.environ.get("ODA_CONVERTER")
    if env and os.path.exists(env):
        return env
    for base in (os.environ.get("ProgramFiles", r"C:\Program Files"), os.environ.get("ProgramFiles(x86)", "")):
        hits = sorted(glob.glob(os.path.join(base, "ODA", "*", "ODAFileConverter.exe")))
        if hits:
            return hits[-1]
    return None


def dwg_to_dxf(name: str, data: bytes) -> bytes:
    exe = find_oda_converter()
    if not exe:
        raise RuntimeError("DWG requiere ODA File Converter instalado (o convierte a DXF/PDF antes).")
    with tempfile.TemporaryDirectory() as tin, tempfile.TemporaryDirectory() as tout:
        src = os.path.join(tin, os.path.basename(name))
        with open(src, "wb") as fh:
            fh.write(data)
        subprocess.run([exe, tin, tout, "ACAD2018", "DXF", "0", "1", "*.DWG"],
                       check=True, timeout=300, capture_output=True)
        outs = glob.glob(os.path.join(tout, "*.dxf"))
        if not outs:
            raise RuntimeError("ODA File Converter no generó el DXF.")
        with open(outs[0], "rb") as fh:
            return fh.read()


def extract_text(name: str, data: bytes) -> str:
    low = name.lower()
    if low.endswith(".dwg"):
        data, low = dwg_to_dxf(name, data), low[:-4] + ".dxf"
    if low.endswith(".pdf"):
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(data))
        return "\n".join((p.extract_text() or "") for p in reader.pages)
    if low.endswith(".dxf"):
        # En DXF los textos (TEXT/MTEXT/ATTRIB) van en el código de grupo 1.
        lines = decode_text(data).splitlines()
        vals = [lines[i + 1].strip() for i in range(len(lines) - 1) if lines[i].strip() == "1"]
        return "\n".join(re.sub(r"\\[A-Za-z][^;]*;|[{}]|\\P", " ", v) for v in vals)
    return decode_text(data)


_NUM = r"(\d+(?:[.,]\d+)?)"
PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    # TC: 600/5 A, 1200/1A, 400-5A, 2x600/1 A
    ("TC", re.compile(r"\b(\d{2,5})\s*[/:\-]\s*([15])\s*A\b", re.I)),
    # TP: 13.8kV/√3 / 110V/√3, 220000/110 V, 23/0.115 kV
    ("TP", re.compile(_NUM + r"\s*kV\s*(?:/\s*(?:√|V)?3)?\s*/\s*" + _NUM + r"\s*V\b", re.I)),
    ("TP", re.compile(r"\b(\d{4,6})\s*/\s*(1[01]0|100|115|120)\s*V\b", re.I)),
    ("Equipo", re.compile(r"\b(7[A-Z]{2}\d{2,3}[0-9A-Z\-]*)\b")),
    ("Función ANSI", re.compile(
        r"(?<![\d.,/])\b(21N?|25|27|32R?|46|47|49|50BF|50/51N?|50N?|51N?|51V|59N?|64|67/67N|67N?|79|81[OUR]?|86|87[TLBGNM]?)\b"
        r"(?![.,]\d|\s*(?:mm|kV|V|A|Hz|%|s\b|ms))"
    )),
    ("Entrada binaria", re.compile(r"\b(?:BI|BE|EB)\s?-?(\d{1,2})\b")),
    ("Salida binaria", re.compile(r"\b(?:BO|BA|SB)\s?-?(\d{1,2})\b")),
    ("LED", re.compile(r"\bLED\s?-?(\d{1,2})\b", re.I)),
]


IMAGE_EXT = (".png", ".jpg", ".jpeg", ".tif", ".tiff")
IO_PREFIX ={"Entrada binaria": "BI", "Salida binaria": "BO", "LED": "LED"}


def analyze(files: list[tuple[str, bytes]]) -> PlanosInfo:
    info = PlanosInfo()
    for name, data in files:
        if name.lower().endswith(IMAGE_EXT):
            info.sin_texto.append(name)  # imágenes: solo con IA
            continue
        try:
            text = extract_text(name, data)
        except Exception as exc:  # PDF dañado/cifrado: se informa y se sigue
            info.sin_texto.append(f"{name} (error: {exc})")
            continue
        if len(text.strip()) < 20:
            info.sin_texto.append(name)
            continue
        for tipo, rx in PATTERNS:
            for m in rx.finditer(text):
                if tipo == "TC":
                    valor = f"{m.group(1)}/{m.group(2)} A"
                elif tipo == "TP" and len(m.groups()) == 2 and "kv" in m.group(0).lower():
                    valor = f"{m.group(1).replace(',', '.')} kV / {m.group(2)} V"
                elif tipo == "TP":
                    valor = f"{int(m.group(1)) / 1000:g} kV / {m.group(2)} V"
                elif tipo in ("Entrada binaria", "Salida binaria", "LED"):
                    valor = f"{IO_PREFIX[tipo]}{int(m.group(1))}"
                else:
                    valor = m.group(1)
                s, e = max(0, m.start() - 40), min(len(text), m.end() + 40)
                ctx = " ".join(text[s:e].split())
                info.hallazgos.append(Hallazgo(tipo, valor, ctx, name))
    return info
