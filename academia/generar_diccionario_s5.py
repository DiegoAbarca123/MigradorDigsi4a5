"""Genera academia/diccionario-s5.js: lo que la Academia necesita para leer un printout PDF de DIGSI 5.

El printout de DIGSI 5 (TIA Portal, "Parámetros") trae cada ajuste con su número completo
(visibleUniqueId: <id del bloque>.<parámetro>), su nombre y su valor, pero en el idioma de DIGSI.
Los perfiles de validación buscan el destino por los nombres en inglés y el tipo de función del TEA-X.

Este script aprende la traducción de dos fuentes:
  * TEA-X de referencia (cualquier equipo): tipo, nombres en inglés, unidad y rango de cada ajuste,
    indexados por el tipo del dueño + número de bloque + número de parámetro, y por el id del dueño.
  * Pares printout DIGSI 5 + TEA-X del MISMO equipo: nombres en español de grupos y funciones, y los
    textos de los valores (sí → yes, activo → active…) con sus unidades.

Uso:
  .venv/Scripts/python academia/generar_diccionario_s5.py --teax <TEA-X>... --par <printout.pdf>=<TEA-X>...

El diccionario actual se generó con el Anexo III de EB1 (26046-INF-TUN-002, extraído a una carpeta temporal) y
--teax biblioteca/7SK82/724-PP-033-M_estructura.teax, con estos pares printout=TEA-X:
  EB1-7UT86_INCOMING_52-1 = ejemplos 7UT86 y trabajos/migraciones/INCOMING_3000A_52-1_20261028-003435
  EB1-7SX800_INCOMING_52-3 = ejemplos 7SX800 y INCOMING_52-3_20261028-002537
  EB1-7SK82_721-PP-010-M = ejemplos 7SK82 y 721-PP-010-M_20261028-001414
  EB1-7SK82_721-PP-012-M = 721-PP-012-M_20261026-150728
  EB1-7SJ85_742-RP-001_SIN_TAG = ejemplos 7SJ85 y el último 7SJ642_V4.7_Var_S_TAG_*
Más pares (otros equipos, otras versiones) amplían los textos de valores que se traducen.

Los archivos de entrada (del cliente) no se copian: el diccionario solo guarda estructura de Siemens
(números, nombres por defecto, unidades, rangos) y textos de valores.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SALIDA = RAIZ / "diccionario-s5.js"
ID_RX = re.compile(r"^\d+(\.\d+)+$")
GRUPO_RX = re.compile(r"(Todo|Grup\. parámetros (\d+))\s*:\s*")


def _ln(e):
    return e.tag.split("}")[-1]


def leer_teax(ruta: Path) -> dict:
    """Ajustes de un TEA-X con la misma forma que leerTeaxRevision (lectura-revision.js)."""
    raiz = ET.parse(ruta).getroot()
    padre = {c: p for p in raiz.iter() for c in p}
    enums = {e.get("name"): {v.get("internalName"): v.get("displayName") for v in e if _ln(v) == "EnumValue"}
             for e in raiz.iter() if _ln(e) == "EnumType"}
    apps = [e for e in raiz.iter() if _ln(e) == "FunctionalApplication"]
    equipo = next((e for e in raiz.iter() if _ln(e) == "HardwareUnit"
                   and re.match(r"^7[A-Z]{2}\d", e.get("productCode") or "", re.I)), None)
    ajustes = []
    for s in raiz.iter():
        if _ln(s) != "Setting":
            continue
        grupos = [g for g in s if _ln(g) == "Group"]
        if not grupos:
            continue
        fb = fn = fg = app = None
        p = padre.get(s)
        while p is not None:
            t = _ln(p)
            if t == "FunctionBlock" and fb is None:
                fb = p
            if t == "Function" and fn is None:
                fn = p
            if t == "FunctionGroup" and fg is None:
                fg = p
            if t == "FunctionalApplication":
                app = p
                break
            p = padre.get(p)
        if app is None:
            continue
        dueno = fn if fn is not None else fg if fg is not None else app
        tipo = (dueno.get("applicationLibItemName") or "") + ("" if fn is not None else "#grupo" if fg is not None else "#aplicacion")
        meta = next((dict(c.attrib) for c in s if _ln(c) == "MetaData"), {})
        enum = enums.get(s.get("type"), {})
        valor = grupos[0].get("value") or ""
        ajustes.append({
            "id": s.get("visibleUniqueId") or "", "fbId": (fb.get("visibleUniqueId") if fb is not None else "") or "",
            "duenoId": (dueno.get("visibleUniqueId") or "") if dueno is not app else "",
            "tipo": tipo, "funcion": (fn if fn is not None else dueno).get("displayName") or "",
            "grupo": fg.get("displayName") if fg is not None else "",
            "tipoGrupo": fg.get("applicationLibItemName") if fg is not None else "",
            "bloque": fb.get("displayName") if fb is not None else "", "ajuste": s.get("displayName") or "",
            "unidad": s.get("baseUnit") or "", "oculto": s.get("isVisible") == "false", "meta": meta,
            "valor": valor, "valorTexto": enum.get(valor, "") if enum.get(valor) != valor else "",
            "enum": bool(enum), "opciones": list(dict.fromkeys(enum.values())),
            "owner": id(dueno),
        })
    modelo = (equipo.get("productCode") or "").split("-")[0] if equipo is not None else ""
    return {"ajustes": ajustes, "modelo": modelo, "version": apps[0].get("applicationLibItemVersion") if apps else ""}


def clave_bloque(a: dict) -> str:
    """Tipo del dueño + número del bloque dentro del dueño + número del parámetro."""
    fb = a["fbId"][len(a["duenoId"]) + 1:] if a["duenoId"] and a["fbId"].startswith(a["duenoId"] + ".") else a["fbId"]
    return f'{a["tipo"]}|{fb}.{a["id"].rsplit(".", 1)[-1]}'


def leer_printout_s5(ruta: Path) -> dict:
    """Parámetros de un printout de DIGSI 5 (mismo algoritmo que leerPrintoutS5Revision en JS)."""
    import pymupdf
    doc = pymupdf.open(ruta)
    filas, info, nivel1, nivel2 = [], {}, "", ""
    for pagina in doc:
        lineas = []
        for b in pagina.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                t = " ".join(s["text"] for s in l["spans"]).strip()
                if t:
                    lineas.append((round(l["bbox"][1], 1), l["bbox"][0], bool(l["spans"][0]["flags"] & 16), l["spans"][0]["size"], t))
        lineas.sort()
        textos = [x[4] for x in lineas]
        for clave in ("Tipo", "Versión de configuración", "Código de producto"):
            if clave in textos and clave not in info:
                info[clave] = textos[textos.index(clave) + 1]
        # Sin depender de la negrita (pdf.js no la da): cabecera de tabla = "Número/Parámetros/Valor"
        # en la misma línea; título = texto a la izquierda sin nada más en su línea (11 pt: grupo \ función).
        por_y = collections.defaultdict(list)
        for y, x, negrita, tam, t in lineas:
            por_y[y].append((x, t))
        tabla, ultima = None, ""
        for y, x, negrita, tam, t in lineas:
            if y < 70 or tam > 12.5:
                continue
            fila = por_y[y]
            cab = {tt: xx for xx, tt in fila if tt in ("Número", "Parámetros", "Valor")}
            if len(cab) >= 2 and len(cab) == len(fila):
                if x == min(xx for xx, _ in fila):
                    tabla = ({"nombre": cab["Parámetros"], "valor": cab["Valor"]} if "Número" in cab
                             else {"ajustes": cab["Valor"]} if set(cab) == {"Parámetros", "Valor"} else None)
                continue
            if x < 100 and len(fila) == 1 and not ID_RX.match(t):
                if tam > 10.5:
                    nivel1, nivel2 = t, ""
                else:
                    nivel2 = t
                tabla = None
                continue
            if not tabla:
                continue
            if "ajustes" in tabla:
                if x < tabla["ajustes"] - 5:
                    valor = [tt for xx, tt in fila if xx >= tabla["ajustes"] - 5]
                    if valor:
                        info.setdefault(t, valor[0])
                continue
            if x < tabla["nombre"] - 5 and ID_RX.match(t):
                filas.append({"id": t, "nombre": "", "valor": "", "y": y, "n1": nivel1, "n2": nivel2})
            elif filas and y - filas[-1]["y"] < 30 and x >= tabla["nombre"] - 5:
                campo = "nombre" if x < tabla["valor"] - 5 else "valor"
                filas[-1][campo] = (filas[-1][campo] + " " + t).strip()
    for f in filas:
        f["grupos"] = valores_por_grupo(f.pop("valor"))
        f.pop("y")
    return {"filas": filas, "modelo": info.get("Tipo", ""), "version": info.get("Versión de configuración", ""),
            "codigo": info.get("Código de producto", ""), "modo": info.get("Modo", "")}


def valores_por_grupo(texto: str) -> dict:
    partes = GRUPO_RX.split(texto)
    if len(partes) == 1:
        return {"*": texto.strip()}
    out = {}
    for i in range(1, len(partes), 3):
        out["*" if partes[i] == "Todo" else partes[i + 1]] = partes[i + 2].strip()
    return out


NUM_RX = re.compile(r"^(-?\d+(?:[.,]\d+)?)\s*(.*)$")
NUM_ESTRICTO = re.compile(r"-?\d+(\.\d+)?")


def numero_es(texto: str):
    m = NUM_RX.match(texto.replace(" ", " ").strip())
    if not m:
        return None, None
    return m[1].replace(".", "").replace(",", ".") if "," in m[1] else m[1], m[2].strip()


PREFIJOS = {"k": 1e3, "M": 1e6, "G": 1e9, "m": 1e-3, "µ": 1e-6}
ALIAS_UNIDAD = {"I/InObj": ["I/IrObj"], "día(s)": ["day(s)"], "Períodos": ["periods", "cycles"], "Baud": [""]}
TIEMPOS = {("min", "s"): 60, ("h", "s"): 3600, ("ms", "s"): 1e-3, ("s", "ms"): 1e3, ("min", "ms"): 6e4}


def resolucion(numero: str) -> float:
    """Media unidad de la última cifra mostrada: '9.24' → 0.005 (el printout redondea)."""
    return 0.5 * 10 ** -len(numero.split(".")[1]) if "." in numero else 0.5


def a_unidad_base(n: float, unidad: str, base: str):
    """Pasa un número mostrado en el printout (MVA, kV, %, min) a la unidad base del TEA-X."""
    if unidad == base or not unidad or base in ALIAS_UNIDAD.get(unidad, []):
        return n
    if base and unidad.endswith(base) and unidad[:-len(base)] in PREFIJOS:
        return n * PREFIJOS[unidad[:-len(base)]]
    if unidad == "%" and base == "":
        return n / 100
    if (unidad, base) in TIEMPOS:
        return n * TIEMPOS[(unidad, base)]
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--teax", nargs="*", default=[], help="TEA-X de referencia (estructura)")
    ap.add_argument("--salida", default=str(SALIDA), help="archivo .js a escribir")
    ap.add_argument("--par", nargs="*", default=[], help="printout.pdf=TEA-X del mismo equipo")
    args = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")

    bloques, duenos = {}, {}
    pares = [p.split("=", 1) for p in args.par]
    teaxs = {Path(t) for t in args.teax} | {Path(t) for _, t in pares}
    leidos = {}
    for ruta in sorted(teaxs):
        t = leer_teax(ruta)
        leidos[ruta] = t
        familia = t["modelo"][:4]
        for a in t["ajustes"]:
            bloques.setdefault(clave_bloque(a), [a["bloque"], a["ajuste"], a["unidad"], a["meta"], int(a["oculto"])])
            duenos.setdefault(f'{familia}|{a["duenoId"]}', [a["tipo"], a["funcion"], a["grupo"], a["tipoGrupo"]])
        print(f"TEA-X {ruta.name}: {t['modelo']} {t['version']}, {len(t['ajustes'])} ajustes")

    nombres = collections.defaultdict(collections.Counter)      # encabezado español → id dueño relativo
    valores = collections.defaultdict(collections.Counter)      # clave bloque|texto es → (valor, texto)
    globales = collections.defaultdict(collections.Counter)     # texto es → (valor, texto) de enumerados
    unidades = collections.defaultdict(collections.Counter)     # unidad es → unidad base TEA-X
    for pdf, teax in pares:
        p = leer_printout_s5(Path(pdf))
        t = leidos[Path(teax)]
        por_id = {a["id"]: a for a in t["ajustes"]}
        comunes = [f for f in p["filas"] if f["id"] in por_id]
        iguales = 0
        for f in comunes:
            a = por_id[f["id"]]
            nombres[f["n1"]][(t["modelo"][:4], a["duenoId"])] += 1
            es = f["grupos"].get("1", f["grupos"].get("*", ""))
            if not NUM_ESTRICTO.fullmatch(a["valor"]):
                k = clave_bloque(a)
                valores[k + "|" + es][(a["valor"], a["valorTexto"])] += 1
                if a["enum"] or a["meta"].get("enumName") or a["valor"] in ("true", "false"):
                    globales[es][(a["valor"], a["valorTexto"])] += 1
            else:
                n, u = numero_es(es)
                x = a_unidad_base(float(n), u, a["unidad"]) if n is not None else None
                if x is None:
                    if n is not None:
                        unidades[u][a["unidad"]] += 1
                elif abs(x - float(a["valor"])) <= resolucion(n) * (abs(x / float(n)) if float(n) else 1) + 1e-9:
                    iguales += 1
        print(f"Par {Path(pdf).name}: {len(p['filas'])} filas, {len(comunes)} con el mismo id, {iguales} números iguales")

    def mayoria(c, minimo=1):
        (v, n), *resto = c.most_common()
        return v if n >= minimo and (not resto or n > resto[0][1]) else None

    dic = {
        "bloques": bloques,
        "duenos": {k: v for k, v in duenos.items()},
        "encabezados": {k: list(v) for k, c in nombres.items() if (v := mayoria(c))},
        "valores": {k: list(v) for k, c in valores.items() if (v := mayoria(c))},
        "valoresGlobales": {k: list(v) for k, c in globales.items() if (v := mayoria(c, 2))},
    }
    texto = json.dumps(dic, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    salida = Path(args.salida)
    salida.write_text("// Generado por academia/generar_diccionario_s5.py. No editar a mano.\n"
                      "// Traduce el printout PDF de DIGSI 5 (en español) a la estructura del TEA-X.\n"
                      f"const diccionarioS5 = {texto};\n", encoding="utf-8")
    print(f"{salida.name}: {len(bloques)} parámetros por tipo, {len(duenos)} dueños, {len(dic['encabezados'])} encabezados, "
          f"{len(dic['valores'])} valores, {len(dic['valoresGlobales'])} globales, "
          f"{salida.stat().st_size // 1024} KB")
    if unidades:
        print("Unidades sin conversión:", dict(unidades))
    print(end="")


if __name__ == "__main__":
    main()
