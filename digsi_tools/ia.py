"""Análisis narrativo opcional con Google Gemini a partir del informe determinístico.

Gemini solo recibe el informe ya generado (texto), no los archivos .teax completos.
"""
from __future__ import annotations

import re

from .planos_ai import DEFAULT_MODEL, api_key
from .teax_report import Report, Section, Table

PROMPT = """Eres ingeniero especialista en protecciones eléctricas y DIGSI 5 (Siemens SIPROTEC 5).
A continuación tienes un informe comparativo ESTRUCTURADO, generado automáticamente desde dos archivos .teax
(A y B). Redacta en español un análisis narrativo de las diferencias clave para un ingeniero revisor:

- Organízalo en secciones con títulos '### ' (por ejemplo: contexto del proyecto, comunicaciones,
  ingeniería IEC 61850, funciones de protección, transformadores de medida, lógica de usuario y E/S,
  LEDs/HMI, registro), en el orden de importancia técnica.
- Explica el significado práctico de cada diferencia (p. ej. qué implica una conexión de TP fase-fase
  frente a fase-tierra, o una función que existe solo en un archivo).
- Usa ÚNICAMENTE datos presentes en el informe. No inventes valores, funciones ni causas; si interpretas,
  dilo explícitamente ("probablemente", "sugiere").
- Refiérete a los archivos como A y B (con su nombre la primera vez).
- Usa listas con '- ' y tablas Markdown solo si aportan. Sin introducción ni despedida.

INFORME:
"""


def narrative(report_markdown: str, model: str = DEFAULT_MODEL, key: str | None = None) -> str:
    from google import genai

    client = genai.Client(api_key=key or api_key())
    resp = client.models.generate_content(model=model, contents=[PROMPT + report_markdown])
    return resp.text or ""


def markdown_to_section(title: str, md: str) -> Section:
    """Convierte el Markdown devuelto por la IA en bloques del informe (títulos, párrafos, listas, tablas)."""
    sec = Section(title)
    sec.note("Texto redactado por IA (Google Gemini) a partir de este informe. Verificar contra las secciones siguientes.")
    lines = md.splitlines()
    i = 0
    para: list[str] = []

    def flush():
        if para:
            sec.p(" ".join(para).strip())
            para.clear()

    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            flush()
        elif re.match(r"^#{1,6}\s", line):
            flush()
            sec.h3(re.sub(r"^#{1,6}\s*", "", line).strip())
        elif re.match(r"^\s*[-*]\s+", line):
            flush()
            items = []
            while i < len(lines) and re.match(r"^\s*[-*]\s+", lines[i]):
                items.append(re.sub(r"^\s*[-*]\s+", "", lines[i]).strip())
                i += 1
            sec.ul(items)
            continue
        elif line.lstrip().startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                    rows.append(cells)
                i += 1
            if rows:
                sec.blocks.append(("table", Table(rows[0], rows[1:])))
            continue
        else:
            para.append(line.strip())
        i += 1
    flush()
    return sec


def add_narrative(rep: Report, report_markdown: str, model: str = DEFAULT_MODEL, key: str | None = None) -> None:
    sec = markdown_to_section("Análisis narrativo (IA)", narrative(report_markdown, model, key))
    rep.sections.insert(1, sec)
