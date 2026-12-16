"""Empaqueta un caso de migración como ejemplo de práctica del asistente de validación.

Uso: python academia/generar_ejemplo_validacion.py <carpeta del caso en trabajos/migraciones>

Escribe academia/ejemplo-validacion.js con el CSV de DIGSI 4, el TEA-X migrado y el TEA-X de
referencia (sin el bloque Extensions), comprimidos con gzip y en base64, para que la Academia los cargue sin servidor (file://).
"""

from __future__ import annotations

import base64
import gzip
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sin_extensiones(datos: bytes) -> bytes:
    """Quita el bloque Extensions (datos internos de DIGSI que la Academia no lee) para aligerar el ejemplo."""
    texto = datos.decode("utf-8")
    recortado, n = re.subn(r"(<([\w.-]+:)?Extensions\b[^>]*>).*?(</\2Extensions\s*>)", r"\1\3", texto, count=1, flags=re.S)
    if n != 1:
        raise SystemExit("No se encontró el bloque Extensions del TEA-X.")
    return recortado.encode("utf-8")


def empaquetar(ruta: Path, recortar: bool = False) -> dict:
    contenido = ruta.read_bytes()
    if recortar:
        contenido = sin_extensiones(contenido)
    datos = gzip.compress(contenido, compresslevel=9, mtime=0)
    return {"nombre": ruta.name, "tamano": ruta.stat().st_size, "gzip": base64.b64encode(datos).decode("ascii")}


def main(caso: Path) -> None:
    entradas = caso / "entradas"
    csv = next(entradas.glob("*.csv"))
    migrado = next(caso.glob("*_migrado.teax"))
    referencia = next(entradas.glob("referencia_*.teax"))
    ejemplo = {
        "equipo": migrado.name.removesuffix("_migrado.teax"),
        "csv": empaquetar(csv),
        "casos": {
            "migrado": {"titulo": "TEA-X migrado (debería coincidir)",
                        "explicacion": "El archivo que generó el migrador a partir del CSV. Sirve para ver cómo luce una validación sin diferencias.",
                        "teax": empaquetar(migrado, True)},
            "referencia": {"titulo": "TEA-X de otra revisión (tiene diferencias)",
                           "explicacion": "La configuración que hizo un ingeniero en otra revisión del mismo motor. Tiene diferencias reales (TC de tierra, conexión del TP, umbrales): sirve para practicar cómo investigarlas.",
                           "teax": empaquetar(referencia, True)},
        },
    }
    destino = ROOT / "academia" / "ejemplo-validacion.js"
    destino.write_text('"use strict";\n\n// Generado por academia/generar_ejemplo_validacion.py. Archivos comprimidos con gzip, en base64.\n'
                       "const ejemploValidacion = " + json.dumps(ejemplo, ensure_ascii=False) + ";\n",
                       encoding="utf-8", newline="\n")
    print(destino, f"{destino.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]))
