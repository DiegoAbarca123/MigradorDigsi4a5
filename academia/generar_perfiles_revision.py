"""Publica en la Academia los selectores de los perfiles del migrador."""

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from digsi_tools.migracion_dex import _rtd_rows  # noqa: E402  (filas RTD que el migrador genera por código)
PROFILES = {
    "motor": ("7SJ62 → 7SK82", "7SJ62_motor__7SK82"),
    "alimentador": ("7SJ64 → 7SJ85", "7SJ64__7SJ85"),
    "compacto": ("7SJ80 → 7SX800", "7SJ80__7SX80"),
    "transformador": ("7UT63 → 7UT86", "7UT63__7UT86"),
}


def read_rows(stem):
    with (ROOT / "mappings" / f"{stem}.csv").open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader((line for line in f if not line.startswith("#")), delimiter=";"))


def sources(expression):
    if expression.startswith("="):
        return re.findall(r"(?<![\w.])\d{4}[A-Z]?(?![\w.])", expression)
    if expression.startswith(("estado:", "ciclos:")):
        return expression.split(":", 1)[1].split("&")
    if expression.startswith("texto:"):
        return [expression.removeprefix("texto:")]
    if expression.startswith("plano:tc_neutro"):
        return ["0217", "0218"]  # sin planos, el migrador usa el TC de tierra del S4
    if re.fullmatch(r"\d{3,5}[A-Z]?|Flx \d+A?:.+", expression):
        return [expression]
    return []


def main():
    catalog = {}
    for pid, (label, stem) in PROFILES.items():
        rows = []
        extra = _rtd_rows() if pid == "motor" else []
        for rule in read_rows(stem) + extra:
            origin = rule["origen"]
            addresses = sources(origin)
            if addresses:
                rows.append([
                    addresses, origin, rule["regla"], rule["s5_funcion"],
                    rule["s5_bloque"], rule["s5_ajuste"], int(rule["n"] or 1),
                ])
        catalog[pid] = {"nombre": label, "reglas": rows}
    aliases = {}
    for row in read_rows("digsi4_textos_es"):
        aliases.setdefault(row["tipo"], {})[row["es"]] = row["en"]

    lines = ['"use strict";', "", "// Generado por academia/generar_perfiles_revision.py desde mappings/.",
             "const perfilesRevision = {"]
    for pid, profile in catalog.items():
        lines.append(f'  {pid}: {{nombre: {json.dumps(profile["nombre"], ensure_ascii=False)}, reglas: [')
        lines.extend("    " + json.dumps(row, ensure_ascii=False) + "," for row in profile["reglas"])
        lines.append("  ]},")
    lines.extend(["};", "const aliasRevisionS4 = " + json.dumps(aliases, ensure_ascii=False, indent=2) + ";", ""])
    (ROOT / "academia/perfiles-revision.js").write_text("\n".join(lines), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
