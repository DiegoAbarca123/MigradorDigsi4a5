"""Genera academia/recorrido-revision.js: el recorrido guiado «Revisar un equipo paso a paso».

Para cada perfil de migración (perfiles-revision.js) arma una lista de temas y pasos. Cada paso dice dónde está el
parámetro en DIGSI 4 (dirección, nombre, cuadro de parámetros) y dónde está en DIGSI 5 (grupo de funciones →
función → etapa → ajuste, número del ajuste, unidad y valores posibles), en inglés y, si hay printout de DIGSI 5 del
equipo de referencia, en español. No copia ningún valor de ajuste: solo la estructura y los textos de Siemens.

Uso (desde la raíz del proyecto):
  .venv\\Scripts\\python academia\\generar_recorrido.py
  .venv\\Scripts\\python academia\\generar_recorrido.py --manuales "Información Proyecto\\Manuales pedidos por Claude" --printout transformador=tmp\\po5\\eb1_ut86_inc521.pdf \\
      --printout compacto=tmp\\po5\\eb1_sx800_523.pdf --printout motor=tmp\\po5\\eb1_sk82_010.pdf
Primero el printout del mismo equipo que el TEA-X de referencia (los números se emparejan tal cual); se pueden
añadir más printouts del mismo modelo (--printout transformador=otro.pdf) para traducir funciones que el primero no tiene.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "academia"))

from digsi_tools.digsi4_csv import load_csv_bytes, textos_es  # noqa: E402
from generar_diccionario_s5 import leer_printout_s5, leer_teax  # noqa: E402
from ubicar_en_manual import Manual, ubicar_s4, ubicar_s5  # noqa: E402

# Manual de cada lado (claves de academia/manuales.js).
MANUALES_PERFIL = {"motor": ("sj62", "sk82"), "alimentador": ("sj62", "sj82"), "compacto": ("sj80", "sx800"),
                   "transformador": ("ut6", "ut8")}


def archivos_manuales() -> dict:
    texto = (RAIZ / "academia" / "manuales.js").read_text(encoding="utf-8")
    return dict(re.findall(r'^\s+(\w+): \{titulo:.*?archivo:"([^"]+)"', texto, re.M))


_cache_manuales: dict = {}


def manual(carpeta: Path | None, clave: str):
    if carpeta is None:
        return None
    if clave not in _cache_manuales:
        ruta = carpeta / archivos_manuales().get(clave, "-")
        _cache_manuales[clave] = Manual(ruta) if ruta.exists() else None
        if _cache_manuales[clave] is None:
            print(f"aviso: no está el manual {clave} ({ruta.name})")
    return _cache_manuales[clave]

EJ = RAIZ / "ejemplos" / "Resto de equipos"
# Equipo de referencia de cada perfil: CSV de DIGSI 4 y TEA-X de DIGSI 5 del mismo equipo, y su mapeo.
PERFILES = {
    "motor": (EJ / "7SK82" / "721-PP-010-M.csv", EJ / "7SK82" / "Siprotec_721-PP-010-M.teax", "7SJ62_motor__7SK82.csv"),
    "alimentador": (EJ / "7SJ85" / "7SJ642 V4.7 Var (S_TAG).csv", EJ / "7SJ85" / "Siprotec_742-RP-001 SIN TAG 7SJ85.teax", "7SJ64__7SJ85.csv"),
    "compacto": (EJ / "7SX800" / "INCOMING 52-3.csv", EJ / "7SX800" / "Siprotec_EB1_INCOMING 52-3.teax", "7SJ80__7SX80.csv"),
    "transformador": (EJ / "7UT86" / "INCOMING 3000A 52-1.csv", EJ / "7UT86" / "Siprotec_INCOMING 3000A 52-1.teax", "7UT63__7UT86.csv"),
}
# El TEA-X del 721-PP-010-M no tiene varias funciones del perfil motor (50N, 46, etapas 2…). Si existe la migración
# local del 721-PP-012-M (trabajos/, fuera del repositorio), se usa esa: trae todas las funciones del perfil.
_MOTOR = sorted((RAIZ / "trabajos" / "migraciones").glob("721-PP-012-M_*/721-PP-012-M_migrado.teax"))
if _MOTOR:
    PERFILES["motor"] = (_MOTOR[-1].parent / "entradas" / "721-PP-012M.csv", _MOTOR[-1], "7SJ62_motor__7SK82.csv")

# Orden de los temas para alguien que empieza: identidad y medida primero, protecciones después, registro al final.
ORDEN_TEMAS = [
    (r"#aplicacion$", 0), (r"PowerSystem|MUCurrent|MUVoltage|MeasPoint", 1), (r"PowerTransformerSide|TransformerSide", 2),
    (r"Motor|Thermal|TOLP|RTD|Thermobox", 4), (r"Diff", 3), (r"overcurrent|OC", 5), (r"Overvoltage|Undervoltage", 6),
    (r"Freq", 7), (r"Breaker|CB", 8), (r"RECORDER|Recording", 9),
]


def reglas_perfiles() -> dict:
    """Lee perfiles-revision.js: {perfil: {nombre, reglas:[[dirs, origen, regla, selector, bloque, ajuste, n]]}}."""
    out, actual = {}, None
    for linea in (RAIZ / "academia" / "perfiles-revision.js").read_text(encoding="utf-8").splitlines():
        m = re.match(r'\s+(\w+): \{nombre: "([^"]+)", reglas: \[', linea)
        if m:
            actual = out.setdefault(m[1], {"nombre": m[2], "reglas": []})
            linea = linea[m.end():]
        if actual is not None and linea.strip().startswith("[["):
            actual["reglas"].append(json.loads(linea.strip().rstrip(",").removesuffix("]}").rstrip(",")))
    return out


def notas_mapeo(archivo: str) -> dict:
    notas = {}
    with open(RAIZ / "mappings" / archivo, encoding="utf-8") as f:
        for fila in csv.DictReader((l for l in f if not l.startswith("#")), delimiter=";"):
            if (fila.get("notas") or "").strip():
                notas[(fila["s5_bloque"], fila["s5_ajuste"], fila["origen"])] = fila["notas"].strip()
    return notas


def buscar(ajustes: list, selector: str, bloque: str, nombre: str, n: int = 1):
    """Igual que buscarAjusteTeax (validacion.js) y TeaxDoc.find_setting."""
    partes = selector.split("@@")
    rx_tipo = re.compile(partes[0])
    rx_grupo = re.compile(partes[1]) if len(partes) > 1 and partes[1] else None
    rx_nombre = re.compile(partes[2]) if len(partes) > 2 and partes[2] else None
    por_dueno: dict = {}
    for a in ajustes:
        por_dueno.setdefault(a["owner"], []).append(a)
    funciones = [l for l in por_dueno.values() if rx_tipo.search(l[0]["tipo"])
                 and (not rx_grupo or rx_grupo.search(l[0]["grupo"])) and (not rx_nombre or rx_nombre.search(l[0]["funcion"]))]
    if rx_grupo and len(funciones) != 1:
        return None
    for lista in funciones:
        hits = [a for a in lista if a["bloque"] == bloque and a["ajuste"] == nombre]
        orden = [a for a in hits if not a["oculto"]] + [a for a in hits if a["oculto"]]
        if len(orden) >= n:
            return orden[n - 1]
    return None


def ruta_es(fila: dict | None) -> list[str]:
    """Ruta en español desde un printout: «Grupo \\Función» → «Subfunción \\Etapa» → nombre."""
    if not fila:
        return []
    partes = []
    for nivel in (fila["n1"], fila["n2"]):
        partes += [p.strip() for p in nivel.split("\\") if p.strip()]
    sin_repetir = [p for i, p in enumerate(partes) if i == 0 or p != partes[i - 1]]
    return sin_repetir + [fila["nombre"]]


def corto(identificador: str) -> str:
    """Bloque y ajuste del número (los dos últimos tramos): no cambian entre lados o instancias."""
    return ".".join(identificador.split(".")[-2:])


def ruta_es_destino(destino: dict, es: dict, es_corto: dict, grupos_es: dict) -> list[str]:
    """Ruta en español: por número exacto o, si el printout es de otro equipo, por bloque+ajuste con el
    grupo de funciones traducido desde otro ajuste del mismo grupo (el lado o instancia del equipo de referencia)."""
    fila = es.get(destino["id"])
    if fila:
        ruta = ruta_es(fila)
        grupos_es.setdefault(destino["grupo"], ruta[0])
        return ruta
    candidatas = [f for f in es_corto.get(corto(destino["id"]), []) if f["id"].split(".")[-3:] == destino["id"].split(".")[-3:]]
    candidatas = candidatas or es_corto.get(corto(destino["id"]), [])
    if len({tuple(ruta_es(f)[1:]) for f in candidatas}) != 1 or destino["grupo"] not in grupos_es:
        return []
    return [grupos_es[destino["grupo"]]] + ruta_es(candidatas[0])[1:]


def orden_tema(tipo: str) -> int:
    return next((o for rx, o in ORDEN_TEMAS if re.search(rx, tipo, re.I)), 10)


def generar(printouts: dict, carpeta_manuales: Path | None = None) -> dict:
    perfiles = reglas_perfiles()
    # Cuadros de DIGSI 4 que textos_es no trae, tal como los nombra DIGSI 4 en español (printout de un 7UT63).
    seccion_es = {"Differential Protection": "Protección diferencial", "Overvoltage Protection": "Protección de sobretensión",
                  "Time overcurrent Phase": "Protección sobreint. de fases TDef/TInv",
                  "Time overcurrent Earth": "Protección sobreint. de tierra TDef/TInv"}
    for es, en in textos_es()["seccion"].items():
        seccion_es.setdefault(en, es)
    salida = {}
    for clave, (ruta_csv, ruta_teax, archivo_mapeo) in PERFILES.items():
        s4 = load_csv_bytes(ruta_csv.read_bytes())
        ajustes = leer_teax(ruta_teax)["ajustes"]
        notas = notas_mapeo(archivo_mapeo)
        m4, m5 = (manual(carpeta_manuales, c) for c in MANUALES_PERFIL[clave])
        es, es_corto = {}, {}
        for ruta_po in printouts.get(clave, []):
            for f in leer_printout_s5(Path(ruta_po))["filas"]:
                es.setdefault(f["id"], f)
                es_corto.setdefault(corto(f["id"]), []).append(f)
        grupos_es = {a["grupo"]: ruta_es(es[a["id"]])[0] for a in ajustes if a["id"] in es}
        pasos: dict = {}
        for dirs, origen, regla, selector, bloque, ajuste, n in perfiles[clave]["reglas"]:
            destino = buscar(ajustes, selector, bloque, ajuste, n)
            k = (tuple(dirs), regla, ajuste, destino["funcion"] if destino else selector)
            paso = pasos.get(k)
            if paso is None:
                direcciones = []
                for d in dirs:
                    p = s4.param(d)
                    seccion = p.section if p else ""
                    direcciones.append({"dir": d, "nombre": p.name if p else "", "unidad": p.unit if p else "",
                                        "seccion": seccion, "seccionEs": " → ".join(seccion_es.get(x.strip(), x.strip()) for x in seccion.split("→")) if seccion else "",
                                        "adicional": bool(p and p.address.endswith("A")), "grupoA": bool(p and p.group),
                                        "manual": ({"m": MANUALES_PERFIL[clave][0], **r} if m4 and (r := ubicar_s4(m4, d)) else None)})
                paso = pasos[k] = {"direcciones": direcciones, "regla": regla, "bloque": bloque, "ajuste": ajuste,
                                   "notas": notas.get((bloque, ajuste, origen), ""), "destinos": [],
                                   "tipo": destino["tipo"] if destino else selector.split("@@")[0].strip("^$"),
                                   "grupo": destino["grupo"] if destino else "", "funcion": destino["funcion"] if destino else ""}
            if destino:
                meta = destino["meta"]
                paso["destinos"].append({
                    "id": destino["id"], "ruta": [x for x in (destino["grupo"], destino["funcion"] if destino["funcion"] != destino["grupo"] else "", destino["bloque"], destino["ajuste"]) if x],
                    "rutaEs": ruta_es_destino(destino, es, es_corto, grupos_es), "unidad": destino["unidad"], "opciones": destino["opciones"],
                    "min": meta.get("minValue", ""), "max": meta.get("maxValue", ""), "paso": meta.get("stepSize", ""),
                    "oculto": destino["oculto"],
                    "manual": ({"m": MANUALES_PERFIL[clave][1], **r} if m5 and (r := ubicar_s5(
                        m5, destino["id"], " ".join([destino["tipo"], destino["grupo"], destino["funcion"], bloque]), bloque, ajuste)) else None)})
            else:
                paso["destinos"].append({"id": "", "ruta": [selector.split("@@")[-1].strip("^$").replace("\\", ""), bloque, ajuste],
                                         "rutaEs": [], "unidad": "", "opciones": [], "min": "", "max": "", "paso": "",
                                         "oculto": False, "noEncontrado": True})
        temas: dict = {}
        for paso in pasos.values():
            titulo = paso["grupo"] if paso["grupo"] == paso["funcion"] or not paso["funcion"] else f'{paso["grupo"]} → {paso["funcion"]}' if paso["grupo"] else paso["funcion"]
            titulo = titulo or "General del equipo"
            primero = next((d for d in paso["destinos"] if d["rutaEs"]), None)
            tema = temas.setdefault(titulo, {"titulo": titulo, "tituloEs": " → ".join(primero["rutaEs"][:-2]) if primero else "",
                                             "tipo": paso["tipo"], "orden": orden_tema(paso["tipo"]), "pasos": []})
            if not tema["tituloEs"] and primero:
                tema["tituloEs"] = " → ".join(primero["rutaEs"][:-2])
            tema["pasos"].append({k: v for k, v in paso.items() if k not in ("tipo", "grupo", "funcion")})
        lista = sorted(temas.values(), key=lambda t: t["orden"])
        for t in lista:
            t.pop("orden")
        salida[clave] = {"nombre": perfiles[clave]["nombre"], "espanol": clave in printouts, "temas": lista}
    return salida


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--printout", action="append", default=[], help="perfil=ruta del printout de DIGSI 5 del equipo de referencia")
    ap.add_argument("--manuales", help="carpeta con los PDF oficiales (nombres de academia/manuales.js)")
    ap.add_argument("--salida", default=str(RAIZ / "academia" / "recorrido-revision.js"))
    args = ap.parse_args(argv)
    printouts = {}
    for p in args.printout:
        perfil, ruta = p.split("=", 1)
        printouts.setdefault(perfil, []).append(ruta)
    datos = generar(printouts, Path(args.manuales) if args.manuales else None)
    texto = ('"use strict";\n\n// Generado por academia/generar_recorrido.py. Solo estructura y textos de Siemens: sin valores de ajuste.\n'
             f"const recorridoRevision = {json.dumps(datos, ensure_ascii=False, separators=(',', ':'))};\n")
    Path(args.salida).write_text(texto, encoding="utf-8")
    for k, v in datos.items():
        n = sum(len(t["pasos"]) for t in v["temas"])
        con4 = sum(1 for t in v["temas"] for p in t["pasos"] for d in p["direcciones"] if d["manual"])
        tot4 = sum(len(p["direcciones"]) for t in v["temas"] for p in t["pasos"])
        con5 = sum(1 for t in v["temas"] for p in t["pasos"] for d in p["destinos"] if d.get("manual"))
        tot5 = sum(len(p["destinos"]) for t in v["temas"] for p in t["pasos"])
        print(f"  en el manual: DIGSI 4 {con4}/{tot4}, DIGSI 5 {con5}/{tot5}")
        sin = sum(1 for t in v["temas"] for p in t["pasos"] for d in p["destinos"] if d.get("noEncontrado"))
        print(f"{k}: {len(v['temas'])} temas, {n} pasos, {sin} destinos sin encontrar, español={v['espanol']}")


if __name__ == "__main__":
    main()
