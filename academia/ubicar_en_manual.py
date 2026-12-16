"""Ubica cada parámetro del recorrido guiado en el manual oficial del equipo (página y zona).

DIGSI 4 (SIPROTEC 4): las notas de ajuste citan la dirección («At address 1221 I-DIFF>…») y la tabla de parámetros
la lista en la columna «Addr.». DIGSI 5 (SIPROTEC 5): las notas de ajuste dicen «Default setting (_:11041:3) Threshold
= …», con el bloque y el ajuste del número del parámetro. Un mismo «_:bloque:ajuste» se repite en varias funciones,
así que se elige la aparición cuyo capítulo (índice del PDF) se parece más a la función del TEA-X.

Lo usa generar_recorrido.py con --manuales <carpeta con los PDF>. Los PDF no se guardan en el repositorio.
"""
from __future__ import annotations

import re
from pathlib import Path

import pymupdf

# Palabras del TEA-X → palabras de los títulos del manual.
SINONIMOS = [
    (r"diff", "differential"), (r"\boc\b|overcurrent|S-int", "overcurrent"), (r"3ph|3-ph|phase", "phases"),
    (r"1ph|gnd|ground|neut|N/51N|50N", "ground"), (r"overvolt|59", "overvoltage"), (r"undervolt|27", "undervoltage"),
    (r"th\.?overl|thermal|49", "thermal"), (r"freq|81", "frequency"), (r"recorder|recording", "recorder"),
    (r"breaker|\bcb\b", "breaker"), (r"meas\.?point|MUCurrent|MUVoltage|CT |VT ", "measuring"), (r"MUCurrent|I-3ph|I-1ph|CT", "current"),
    (r"MUVoltage|V-3ph|VT", "voltage"), (r"transformer side|TransformerSide", "side"), (r"transform", "transformer"),
    (r"motor", "motor"), (r"start", "starting"), (r"unbal|NSP|negative", "negative"), (r"RTD|temperature|sensor", "temperature"),
    (r"inverse-t|inverse", "inverse"), (r"definite-t|definite", "definite"), (r"power system|PowerSystem", "power system"),
    (r"#aplicacion|General$|settings group|Device", "device"),
]


class Manual:
    def __init__(self, ruta: Path):
        self.doc = pymupdf.open(ruta)
        self.textos = [p.get_text() for p in self.doc]
        toc = self.doc.get_toc()
        self.capitulos = []  # por página: títulos vigentes
        actual: dict[int, str] = {}
        indice = 0
        for n in range(1, self.doc.page_count + 1):
            while indice < len(toc) and toc[indice][2] <= n:
                nivel, titulo, _ = toc[indice]
                actual = {k: v for k, v in actual.items() if k < nivel}
                actual[nivel] = titulo
                indice += 1
            self.capitulos.append(" / ".join(actual[k] for k in sorted(actual)))

    def caja(self, pagina: int, texto: str, alto: float = 0.22):
        p = self.doc[pagina - 1]
        r = p.search_for(texto)
        if not r:
            return None
        h = p.rect.height
        y0 = max(0.0, r[0].y0 / h - 0.04)
        return [0.04, round(y0, 3), 0.92, round(min(alto, 1 - y0), 3)]


def palabras(texto: str) -> set[str]:
    claves = set()
    for rx, palabra in SINONIMOS:
        if re.search(rx, texto, re.I):
            claves.add(palabra)
    return claves


def _flexible(texto: str) -> str:
    """Regex que tolera cortes de línea y espacios dentro de un nombre de ajuste."""
    return r"\s*".join(re.escape(c) for c in re.sub(r"\s+", "", texto))


def ubicar_s5(manual: Manual, identificador: str, contexto: str, bloque: str = "", ajuste: str = ""):
    """Página de las notas de ajuste (o, si no hay, de la tabla «Settings») del parámetro."""
    partes = identificador.split(".")
    if len(partes) < 2 or not ajuste:
        return None
    bloque_id, param = partes[-2], partes[-1]
    corto = f"_:{bloque_id}:{param}"
    nombre = _flexible(ajuste)
    etapa = re.sub(r"\s*\d+$", "", bloque)
    rx_nota = re.compile(r"Default setting \(" + re.escape(corto) + r"\)\s*" + nombre + r"\s*=")
    rx_tabla = re.compile(r"(" + re.escape(corto) + r")\s*\n\s*[^\n:]{0,40}:\s*" + nombre + r"(?![\w.])")
    # Otra etapa del mismo tipo (el manual suele listar solo «Definite-T 1»): mismo ajuste, bloque distinto.
    rx_otra = re.compile(r"(_:\d+:" + param + r")\s*\n\s*" + _flexible(etapa) + r"\s*\d*\s*:\s*" + nombre + r"(?![\w.])") if etapa else None
    deseadas = palabras(contexto)
    for prioridad, rx in enumerate([rx_nota, rx_tabla, rx_otra]):
        if rx is None:
            continue
        candidatas = []
        for i, t in enumerate(manual.textos):
            m = rx.search(t)
            if m:
                capitulo = manual.capitulos[i]
                candidatas.append((len(deseadas & palabras(capitulo)), -i, i + 1, capitulo, m))
        if not candidatas:
            continue
        candidatas.sort(key=lambda c: c[:2], reverse=True)
        puntos, _, pagina, capitulo, m = candidatas[0]
        if len(candidatas) > 1 and candidatas[1][0] == puntos:
            continue  # empate: no se sabe de qué función es
        texto = f"({corto})" if prioridad == 0 else m.group(1)
        caja = manual.caja(pagina, texto, 0.22 if prioridad == 0 else 0.14)
        if caja:
            return {"p": pagina, "c": caja, "cap": capitulo.split(" / ")[-1],
                    "tipo": ["notas", "tabla", "tabla de otra etapa"][prioridad]}
    return None


def ubicar_s4(manual: Manual, direccion: str):
    base = re.sub(r"[A-Z]$", "", direccion).lstrip("0") or "0"
    if not base.isdigit():
        return None
    rx_nota = re.compile(r"\baddress(?:es)?\s+" + base + r"[A\s]", re.I)
    for i, t in enumerate(manual.textos):
        if rx_nota.search(t):
            p = manual.doc[i]
            for linea in t.splitlines():
                if rx_nota.search(linea + " "):
                    caja = manual.caja(i + 1, linea.strip()[:60])
                    if caja:
                        return {"p": i + 1, "c": caja, "cap": manual.capitulos[i].split(" / ")[-1]}
    # Tabla de parámetros: la dirección sola en una línea.
    rx_tabla = re.compile(r"^" + base + r"A?\s*$", re.M)
    for i, t in enumerate(manual.textos):
        if "Addr." in t and rx_tabla.search(t):
            caja = manual.caja(i + 1, rx_tabla.search(t).group(0).strip(), 0.12)
            if caja:
                return {"p": i + 1, "c": caja, "cap": manual.capitulos[i].split(" / ")[-1]}
    return None
