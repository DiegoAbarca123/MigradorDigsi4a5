"""Línea de comandos. Cada ejecución deja su carpeta en trabajos/.

  python -m digsi_tools.cli migrar --csv equipo.csv --plantilla base.teax [--dex equipo.dex]
         [--referencia manual.teax] [--planos P1.pdf P2.pdf ...] [--ingenieria revisada.json]
         [--objetivo 721-PP-012-M] [--sin-convenciones]
  python -m digsi_tools.cli comparar A.teax B.teax
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import flujos


def _f(path: str | None):
    return (Path(path).name, Path(path).read_bytes()) if path else None


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(prog="digsi_tools")
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("migrar", help="DIGSI 4 (CSV/.dex) + planos -> .teax DIGSI 5")
    m.add_argument("--csv", required=True)
    m.add_argument("--plantilla", required=True)
    m.add_argument("--dex")
    m.add_argument("--referencia")
    m.add_argument("--planos", nargs="*", default=[])
    m.add_argument("--ingenieria", help="JSON de ingeniería ya revisado (si no, se leen los planos con Gemini)")
    m.add_argument("--objetivo", default="", help="tag de la partida en los planos (por defecto, el del .dex)")
    m.add_argument("--modo-planos", default="fusionado", choices=["fusionado", "dos_pasos"])
    m.add_argument("--sin-convenciones", action="store_true")
    m.add_argument("--convenciones-eess", action="store_true",
                   help="Aplicar explícitamente las convenciones del caso EESS")
    m.add_argument("--docs", nargs="*", default=[], help="documentos de referencia (p. ej. informe de homologación)")
    m.add_argument("--fuentes-funciones", nargs="*", default=[],
                   help="EXPERIMENTAL: .teax de donde copiar funciones que la plantilla no tiene")
    m.add_argument("--funciones", nargs="*", default=[],
                   help="tipos de función a copiar (applicationLibItemName, p. ej. FNType_Overvoltage_3ph)")
    c = sub.add_parser("comparar", help="comparar dos archivos DIGSI 5")
    c.add_argument("a")
    c.add_argument("b")
    args = ap.parse_args(argv)

    if args.cmd == "comparar":
        r = flujos.ejecutar_comparacion(_f(args.a), _f(args.b))
        print(f"Comparación guardada en: {r.carpeta}")
        return 0

    csv = _f(args.csv)
    planos = [_f(p) for p in args.planos]
    ext = stats = None
    if args.ingenieria:
        ing = json.loads(Path(args.ingenieria).read_text(encoding="utf-8"))
    elif planos:
        from .digsi4_csv import load_csv_bytes
        objetivo = args.objetivo or load_csv_bytes(csv[1]).device
        ing, ext, stats = flujos.leer_planos(planos, objetivo, modo=args.modo_planos)
    else:
        ing = {}
    from .migracion_dex import ModoValoresDesconocido
    try:
        r = flujos.ejecutar_migracion(csv, _f(args.plantilla), ing, _f(args.dex), _f(args.referencia), planos,
                                      ext, stats, args.convenciones_eess and not args.sin_convenciones,
                                      documentos=[_f(d) for d in args.docs],
                                      fuentes_funciones=[_f(x) for x in args.fuentes_funciones],
                                      funciones_agregar=args.funciones)
    except (ModoValoresDesconocido, flujos.migracion_dex.EntradaNoCompatible) as exc:
        print(f"ERROR: {exc}")
        return 2
    print(f"Migración guardada en: {r.carpeta}")
    for fa in r.res.funciones_agregadas:
        print(f"  [EXPERIMENTAL] agregada {fa.nombre} desde {fa.origen}")
    for e in r.res.errores_funciones:
        print(f"  [EXPERIMENTAL] no agregada: {e}")
    if r.ac is not None:
        print(f"Aceptación: {'APROBADA' if r.ac.aprobada else 'NO APROBADA'} "
              f"({r.ac.ajustes_iguales}/{r.ac.ajustes_comparados} ajustes iguales)")
    for h in r.hallazgos_altos:
        print(f"  [{h[0]}] {h[1]}: {h[2]}")
    return 1 if r.res.errores_funciones or r.res.pendientes or (r.ac is not None and not r.ac.aprobada) or any(
        p.estado == "error" for p in r.res.pasos + r.res.rutas) else 0


if __name__ == "__main__":
    raise SystemExit(main())
