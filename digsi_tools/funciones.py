"""Agregar a una plantilla .teax funciones SIPROTEC 5 tomadas de otro .teax (EXPERIMENTAL).

DIGSI 5 instancia las funciones desde su librería, que no viene en el .teax. Como alternativa se copia la función
de otro .teax real del mismo tipo de equipo, con todo lo que la conecta al resto del archivo:

  1. la función (Function) dentro del grupo de funciones equivalente (p. ej. FGType_Motor), con GUID nuevos;
  2. el bloque LLN0 de su dispositivo lógico IEC 61850 (FunctionalApplication), con número visible libre;
  3. el LogicalDevice de la estructura IEC 61850 (IEC61850Structure);
  4. su menú del display (HmiTableSubItems bajo el menú del grupo de funciones);
  5. sus interacciones (InteractionMatrix): p. ej. Operate -> "Trip logic" del interruptor. El destino se busca
     en la plantilla por visibleUniqueId (los GUID cambian entre archivos; los visibleUniqueId vienen de la
     librería y son estables).

Se conservan las rutas a registros (EventLog/FaultLog) y se quitan las rutas a BI/BO/LED/teclas del archivo de
origen. Los modelos IEC 61850 exportables guardados como extensión (SCD/IID comprimidos) no se modifican: DIGSI 5
los regenera. Todo lo que no se pudo resolver queda en la lista de avisos. El resultado debe importarse en DIGSI 5
y revisarse (Check consistency) antes de usarlo.
"""
from __future__ import annotations

import copy
import re
import uuid
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

from .loaders import strip_ns
from .teax_writer import TeaxDoc

RUTAS_EXTERNAS = {"BinaryInput", "BinaryOutput", "LED", "FunctionKey"}


@dataclass
class FuncionAgregada:
    tipo: str                 # applicationLibItemName, p. ej. FNType_Overvoltage_3ph
    nombre: str               # displayName, p. ej. "59 Overvolt.-3ph 1"
    grupo: str                # grupo de funciones destino, p. ej. "Motor 1"
    origen: str               # archivo de donde se copió
    copiado: list[str] = field(default_factory=list)
    avisos: list[str] = field(default_factory=list)


def _tag(e: ET.Element) -> str:
    return strip_ns(e.tag)


def _find(doc: TeaxDoc, tag: str, **attrs) -> list[ET.Element]:
    return [e for e in doc.root.iter() if _tag(e) == tag and all(e.attrib.get(k) == v for k, v in attrs.items())]


def _nuevos_ids(sub: ET.Element, idmap: dict[str, str]) -> None:
    for e in sub.iter():
        if "id" in e.attrib:
            nuevo = str(uuid.uuid4())
            idmap[e.attrib["id"]] = nuevo
            e.set("id", nuevo)


def _remap(sub: ET.Element, idmap: dict[str, str], attrs=("targetId", "targetID", "fnRef", "fbRef", "fgRef")) -> None:
    for e in sub.iter():
        for k in attrs:
            if e.attrib.get(k) in idmap:
                e.set(k, idmap[e.attrib[k]])


def _insertar_despues(padre: ET.Element, nuevo: ET.Element, tag: str) -> None:
    hijos = list(padre)
    idx = max((i for i, c in enumerate(hijos) if _tag(c) == tag), default=len(hijos) - 1)
    padre.insert(idx + 1, nuevo)


def agregar_funcion(dst: TeaxDoc, src: TeaxDoc, tipo: str, nombre_origen: str = "") -> FuncionAgregada:
    """Copia la función `tipo` (applicationLibItemName) de `src` a `dst` (modifica `dst`)."""
    src_fn = next((f.el for f in src.functions if f.el.attrib.get("applicationLibItemName") == tipo
                   and _tag(f.el) == "Function"), None)
    if src_fn is None:
        raise ValueError(f"'{nombre_origen}' no tiene una función {tipo}")
    src_fg = src.parent[src_fn]
    res = FuncionAgregada(tipo, src_fn.attrib.get("displayName", ""), src_fg.attrib.get("displayName", ""),
                          nombre_origen)
    dst_fg = next((e for e in _find(dst, "FunctionGroup", applicationLibItemName=src_fg.attrib.get("applicationLibItemName"))
                   if e.attrib.get("visibleUniqueId") == src_fg.attrib.get("visibleUniqueId")), None)
    if dst_fg is None:
        raise ValueError(f"la plantilla no tiene el grupo de funciones '{res.grupo}' "
                         f"({src_fg.attrib.get('applicationLibItemName')}) donde va {res.nombre}")
    vuid = src_fn.attrib.get("visibleUniqueId")
    if _find(dst, "Function", visibleUniqueId=vuid):
        raise ValueError(f"la plantilla ya tiene {res.nombre} ({vuid})")
    lds = {e.attrib["logicalDeviceInstance"] for e in src_fn.iter() if e.attrib.get("logicalDeviceInstance")}
    for ld in lds:
        if _find(dst, "LogicalDevice", instance=ld):
            raise ValueError(f"la plantilla ya tiene el dispositivo lógico IEC 61850 '{ld}'")

    # 1. Función
    idmap: dict[str, str] = {}
    fn = copy.deepcopy(src_fn)
    _nuevos_ids(fn, idmap)
    quitadas = 0
    for e in list(fn.iter()):
        for c in list(e):
            if _tag(c) in ("SignalDestination", "SignalSource") and c.attrib.get("ioType") in RUTAS_EXTERNAS:
                e.remove(c)
                quitadas += 1
    _insertar_despues(dst_fg, fn, "Function")
    res.copiado.append(f"función {res.nombre} ({vuid}) en '{dst_fg.attrib.get('displayName')}'"
                       + (f"; {quitadas} rutas a BI/BO/LED del archivo de origen quitadas" if quitadas else ""))

    # 2. LLN0 de cada dispositivo lógico
    dst_lln0 = _find(dst, "FunctionBlock", applicationLibItemName="FBType_LLN0_LDevice")
    for ld in sorted(lds):
        src_l = next((e for e in _find(src, "FunctionBlock", applicationLibItemName="FBType_LLN0_LDevice")
                      if e.attrib.get("logicalDeviceInstance") == ld), None)
        if src_l is None:
            res.avisos.append(f"sin bloque LLN0 para '{ld}' en el archivo de origen")
            continue
        if not dst_lln0:
            res.avisos.append("la plantilla no tiene bloques LLN0: no se agregó el de " + ld)
            continue
        nuevo_v = max(int(e.attrib.get("visibleUniqueId", "0")) for e in dst_lln0) + 1
        nuevo_n = max(int(e.attrib.get("instanceNumber", "0")) for e in dst_lln0) + 1
        viejo_v = src_l.attrib.get("visibleUniqueId", "")
        l = copy.deepcopy(src_l)
        _nuevos_ids(l, idmap)
        for e in l.iter():
            v = e.attrib.get("visibleUniqueId", "")
            if v == viejo_v or v.startswith(viejo_v + "."):
                e.set("visibleUniqueId", str(nuevo_v) + v[len(viejo_v):])
        l.set("instanceNumber", str(nuevo_n))
        padre = dst.parent[dst_lln0[-1]]
        padre.insert(list(padre).index(dst_lln0[-1]) + 1, l)
        dst_lln0.append(l)
        res.copiado.append(f"bloque LLN0 de '{ld}' (visibleUniqueId {nuevo_v}, instancia {nuevo_n})")

    # 3. LogicalDevice IEC 61850
    dst_iec = next(iter(_find(dst, "IEC61850Structure")), None)
    if dst_iec is None:
        res.copiado.append("IEC 61850: la plantilla no tiene estructura IEC 61850 configurada (no corresponde)")
    for ld in sorted(lds) if dst_iec is not None else []:
        src_ld = next(iter(_find(src, "LogicalDevice", instance=ld)), None)
        if src_ld is None:
            res.avisos.append(f"no se pudo agregar el LogicalDevice '{ld}' (falta en el archivo de origen)")
            continue
        n = copy.deepcopy(src_ld)
        _remap(n, idmap)
        dst_iec.append(n)
        res.copiado.append(f"LogicalDevice IEC 61850 '{ld}'")

    # 4. Menú del display
    src_fn_id = next(k for k, v in idmap.items() if v == fn.attrib["id"])
    for hmi in _find(src, "HmiTableSubItems", targetId=src_fn_id):
        src_padre = src.parent[hmi]
        dst_padre = next((e for e in _find(dst, "HmiTableSubItems", internalName=src_padre.attrib.get("internalName"))
                          if e.attrib.get("targetId") == dst_fg.attrib.get("id")), None)
        if dst_padre is None:
            res.avisos.append(f"no se encontró el menú '{src_padre.attrib.get('internalName')}' en la plantilla")
            continue
        h = copy.deepcopy(hmi)
        _remap(h, idmap)
        dst_padre.append(h)
        res.copiado.append(f"menú del display '{hmi.attrib.get('internalName')}'")

    # 5. Interacciones (p. ej. Operate -> Trip logic del interruptor)
    src_por_id = {e.attrib["id"]: e for e in src.root.iter() if "id" in e.attrib}
    dst_por_vuid = {e.attrib["visibleUniqueId"]: e for e in dst.root.iter()
                    if "visibleUniqueId" in e.attrib and "id" in e.attrib}
    for ifr in _find(src, "InteractionFunctionRef", fnRef=src_fn_id):
        src_grp = src.parent[ifr]
        n = copy.deepcopy(ifr)
        _remap(n, idmap)
        for d in list(n.iter()):
            if _tag(d) == "InteractionDestinationRef" and d.attrib.get("fbRef") not in idmap.values():
                destino = src_por_id.get(d.attrib.get("fbRef"))
                equivalente = dst_por_vuid.get(destino.attrib.get("visibleUniqueId")) if destino is not None else None
                if equivalente is None:
                    res.avisos.append("interacción sin destino equivalente en la plantilla: "
                                      + (destino.attrib.get("displayName", "?") if destino is not None else "?"))
                    for p in n.iter():
                        if d in list(p):
                            p.remove(d)
                    continue
                d.set("fbRef", equivalente.attrib["id"])
                res.copiado.append(f"interacción {ifr.attrib.get('fnRef') and res.nombre} -> "
                                   f"{equivalente.attrib.get('displayName')} ({equivalente.attrib.get('visibleUniqueId')})")
        dst_grp = next((e for e in _find(dst, "InteractionFunctionGroupRef", fgRef=dst_fg.attrib.get("id"))
                        if e.attrib.get("interactionType") == src_grp.attrib.get("interactionType")), None)
        if dst_grp is None:
            matriz = next(iter(_find(dst, "InteractionMatrix")), None)
            if matriz is None:
                res.avisos.append("la plantilla no tiene matriz de interacciones: la función no queda conectada al disparo")
                continue
            dst_grp = ET.SubElement(matriz, src_grp.tag, {**src_grp.attrib, "fgRef": dst_fg.attrib["id"]})
        dst_grp.append(n)

    if not any(c.startswith("interacción") for c in res.copiado):
        res.avisos.append("la función no tiene interacciones copiadas: verificar en DIGSI 5 que su Operate dispare")
    if dst_iec is not None:
        res.avisos.append("modelo IEC 61850 exportable (SCD/IID) no actualizado: DIGSI 5 lo regenera al importar")
    return res


def agregar_funciones(plantilla: bytes, fuentes: list[tuple[str, bytes]], tipos: list[str]) -> tuple[bytes, list[FuncionAgregada], list[str]]:
    """Agrega a `plantilla` cada tipo de función de `tipos` tomándolo de la primera fuente que lo tenga, de
    preferencia una con el mismo modo de valores (primario/secundario). Devuelve (teax, agregadas, errores)."""
    dst = TeaxDoc(plantilla)
    modo = dst.modo_valores()[0]
    docs = [(n, TeaxDoc(b)) for n, b in fuentes]
    docs.sort(key=lambda x: x[1].modo_valores()[0] != modo)
    agregadas, errores = [], []
    for tipo in tipos:
        candidatas = [(n, d) for n, d in docs if any(f.el.attrib.get("applicationLibItemName") == tipo for f in d.functions)]
        if not candidatas:
            errores.append(f"{tipo}: ninguna fuente la tiene")
            continue
        n, d = candidatas[0]
        try:
            fa = agregar_funcion(dst, d, tipo, n)
            if d.modo_valores()[0] != modo:
                fa.avisos.append(f"el archivo de origen está en valores {d.modo_valores()[0]}s y la plantilla en "
                                 f"{modo}s: revisar los ajustes en A/V que la migración no sobrescribe")
            agregadas.append(fa)
        except ValueError as exc:
            errores.append(f"{tipo}: {exc}")
    return dst.to_bytes(), agregadas, errores


def tipos_faltantes(plantilla: bytes, fuentes: list[tuple[str, bytes]], regex_requeridos: list[str]) -> list[str]:
    """Tipos de función (applicationLibItemName) de las fuentes que cumplen alguna regex requerida y que la
    plantilla no tiene."""
    dst = TeaxDoc(plantilla)
    tiene = {f.el.attrib.get("applicationLibItemName") for f in dst.functions}
    out = []
    for rx in regex_requeridos:
        if any(re.search(rx, t or "") for t in tiene):
            continue
        for _, b in fuentes:
            t = next((f.el.attrib.get("applicationLibItemName") for f in TeaxDoc(b).functions
                      if re.search(rx, f.el.attrib.get("applicationLibItemName") or "")), None)
            if t:
                out.append(t)
                break
    return list(dict.fromkeys(out))
