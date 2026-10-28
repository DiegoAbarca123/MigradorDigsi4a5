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
from pathlib import Path

from .loaders import strip_ns
from .teax_writer import TeaxDoc

RUTAS_EXTERNAS = {"BinaryInput", "BinaryOutput", "LED", "FunctionKey"}
VARIANTES = {
    "FNType_Undervoltage_V1_3pol": "FNType_Undervoltage_3ph_3pol",
    "FNType_3ph_overcurrent_3pol_Bas": "FNType_3ph_overcurrent_3pol",
}


def fuentes_biblioteca():
    """Exportaciones locales revisadas, usadas como estructura y archivadas en cada ejecución."""
    carpeta = Path(__file__).resolve().parents[1] / "biblioteca" / "7SK82"
    archivo = carpeta / "724-PP-033-M_estructura.teax"
    return [(archivo.name, archivo.read_bytes())] if archivo.is_file() else []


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


def _copiar_enumerados(dst, src, fn, res):
    # Las listas de opciones forman parte de la dependencia de cada ajuste.
    for enum_name in sorted({e.get("enumName") for e in fn.iter() if e.get("enumName")}):
        source_enum = _find(src, "EnumType", name=enum_name)
        target_enum = _find(dst, "EnumType", name=enum_name)
        if not source_enum:
            raise ValueError(f"falta la definición del enumerado {enum_name} en la fuente")
        if target_enum:
            options = lambda e: [(v.get("internalName"), v.get("value")) for v in e]
            if options(source_enum[0]) != options(target_enum[0]):
                raise ValueError(f"enumerado incompatible entre fuente y plantilla: {enum_name}")
        else:
            application = list(dict.fromkeys(dst.parent[e] for e in _find(dst, "EnumType")))
            if len(application) != 1:
                raise ValueError("no hay una Application única donde incorporar los enumerados")
            enum = copy.deepcopy(source_enum[0])
            application[0].append(enum)
            dst.parent[enum] = application[0]
            res.copiado.append(f"enumerado {enum_name}")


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
    # El manual 7SK82 V06 cap.6.35 permite OFQP en grupos con tensión.
    # La biblioteca disponible la sitúa en VI-1ph; Motor aporta medida trifásica.
    reubicada = False
    if dst_fg is None and tipo == "FNType_OFQP_A":
        motores = _find(dst, "FunctionGroup", applicationLibItemName="FGType_Motor")
        if len(motores) == 1:
            conexiones = _find(dst, "MeasuringPointRef", interface="IF_MUVoltage_3ph")
            if any(c.get("targetId") == motores[0].get("id") for e in conexiones for c in e):
                dst_fg, reubicada = motores[0], True
    if dst_fg is None:
        raise ValueError(f"la plantilla no tiene el grupo de funciones '{res.grupo}' "
                         f"({src_fg.attrib.get('applicationLibItemName')}) donde va {res.nombre}")
    if reubicada:
        res.grupo = dst_fg.get("displayName", "")
    vuid = src_fn.attrib.get("visibleUniqueId")
    if reubicada:
        vuid = dst_fg.get("visibleUniqueId") + vuid[len(src_fg.get("visibleUniqueId")):]
    if _find(dst, "Function", visibleUniqueId=vuid):
        raise ValueError(f"la plantilla ya tiene {res.nombre} ({vuid})")
    lds = {e.attrib["logicalDeviceInstance"] for e in src_fn.iter() if e.attrib.get("logicalDeviceInstance")}
    for ld in lds:
        if _find(dst, "LogicalDevice", instance=ld):
            raise ValueError(f"la plantilla ya tiene el dispositivo lógico IEC 61850 '{ld}'")

    # 1. Función
    idmap: dict[str, str] = {}
    fn = copy.deepcopy(src_fn)
    if reubicada:
        prefijo = src_fg.get("visibleUniqueId") + "."
        for e in fn.iter():
            valor = e.get("visibleUniqueId", "")
            if valor.startswith(prefijo):
                e.set("visibleUniqueId", dst_fg.get("visibleUniqueId") + valor[len(prefijo)-1:])
        res.avisos.append("OFQP trasladada de VI-1ph a Motor con medida de tensión trifásica; "
                          "verificar algoritmo y conexiones en DIGSI 5.")
        existentes = {e.get("visibleUniqueId") for e in dst.root.iter() if e.get("visibleUniqueId")}
        if any(e.get("visibleUniqueId") in existentes for e in fn.iter() if e.get("visibleUniqueId")):
            raise ValueError("identificadores visibles de OFQP colisionan con la plantilla")
    _nuevos_ids(fn, idmap)
    _copiar_enumerados(dst, src, fn, res)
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
        dst.parent[l] = padre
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
        if dst_padre is None and reubicada:
            candidatos = [e for e in _find(dst, "HmiTableSubItems", targetId=dst_fg.get("id"))
                          if "Settings" in e.get("internalName", "")]
            if len(candidatos) == 1:
                dst_padre = candidatos[0]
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
        fallos = []
        for n, d in candidatas:
            try:
                # Una fuente con el mismo modo puede usar un grupo no disponible.
                # Probar la siguiente sin conservar cambios del intento fallido.
                candidato = TeaxDoc(dst.to_bytes())
                fa = agregar_funcion(candidato, d, tipo, n)
                if d.modo_valores()[0] != modo:
                    fa.avisos.append(f"el archivo de origen está en valores {d.modo_valores()[0]}s y la plantilla en "
                                     f"{modo}s: revisar los ajustes en A/V que la migración no sobrescribe")
                agregadas.append(fa)
                dst = TeaxDoc(candidato.to_bytes())
                break
            except ValueError as exc:
                fallos.append(f"{n}: {exc}")
        else:
            errores.append(f"{tipo}: " + " | ".join(fallos))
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


def completar_desde_necesidades(plantilla: bytes, fuentes: list[tuple[str, bytes]], pasos):
    """Incorpora tipos ausentes exigidos por reglas con dato de origen disponible.

    La referencia aporta estructura únicamente para reglas pendientes con dato
    de origen. Se agregan tipos y etapas ausentes; las variantes se incorporan
    solo cuando existe una correspondencia explícita en completar_etapas.
    """
    requeridos = [p.clave[0] for p in pasos
                  if p.estado == "error" and p.clave and p.valor_origen != ""]
    # No mezclar familias de equipos en la biblioteca de estructura.
    def productos(data):
        return {e.get("productCode", "")[:5] for e in TeaxDoc(data).root.iter()
                if _tag(e) == "HardwareUnit" and e.get("productCode")}
    familia = productos(plantilla)
    compatibles = [(n, b) for n, b in fuentes if familia and productos(b) == familia]
    if not compatibles:
        return plantilla, [], ["No hay fuente estructural con la misma familia de hardware que la plantilla."]
    tipos = tipos_faltantes(plantilla, compatibles, requeridos)
    ampliada, agregadas, errores = agregar_funciones(plantilla, compatibles, tipos) if tipos else (plantilla, [], [])
    return completar_etapas(ampliada, compatibles, pasos, agregadas, errores)


def _agregar_etapa(dst, src, destino, fuente, bloque, archivo):
    """Copia una etapa al mismo tipo de función, adaptando LD e interacciones."""
    originales = [e for e in fuente.el if _tag(e) == "FunctionBlock" and e.get("displayName") == bloque]
    if len(originales) != 1:
        raise ValueError(f"etapa ambigua o ausente: {bloque}")
    original = originales[0]
    lds = {e.get("logicalDeviceInstance") for e in destino.el.iter() if e.get("logicalDeviceInstance")}
    if len(lds) != 1:
        raise ValueError("la función destino no tiene un dispositivo lógico único")
    if _find(dst, "IEC61850Structure"):
        raise ValueError("incorporación de etapas con estructura IEC 61850 explícita pendiente de soporte")
    res = FuncionAgregada(destino.type, destino.name + " / " + bloque, destino.fg, archivo)
    nuevo = copy.deepcopy(original)
    idmap = {fuente.el.get("id"): destino.el.get("id")}
    _nuevos_ids(nuevo, idmap)
    prefijo = fuente.el.get("visibleUniqueId")
    for e in nuevo.iter():
        v = e.get("visibleUniqueId", "")
        if v.startswith(prefijo + "."):
            e.set("visibleUniqueId", destino.el.get("visibleUniqueId") + v[len(prefijo):])
        for attr in ("logicalDeviceInstance", "originalLogicalDeviceName"):
            if e.get(attr):
                e.set(attr, next(iter(lds)))
        for child in list(e):
            if _tag(child) in ("SignalSource", "SignalDestination") and child.get("ioType") in RUTAS_EXTERNAS:
                e.remove(child)
    existentes = {e.get("visibleUniqueId") for e in dst.root.iter() if e.get("visibleUniqueId")}
    if any(e.get("visibleUniqueId") in existentes for e in nuevo.iter() if e.get("visibleUniqueId")):
        raise ValueError("la etapa colisiona con identificadores visibles existentes")
    _copiar_enumerados(dst, src, nuevo, res)
    _remap(nuevo, idmap)
    # Conservar las conexiones existentes y agregar únicamente las de la etapa nueva.
    origenes = {e.get("id"): e for e in src.root.iter() if e.get("id")}
    for ifr in _find(src, "InteractionFunctionRef", fnRef=fuente.el.get("id")):
        conexiones = [e for e in ifr if e.get("fbRef") == original.get("id")]
        if not conexiones:
            continue
        grupo_src = src.parent[ifr]
        fg = dst.parent[destino.el]
        grupos = _find(dst, "InteractionFunctionGroupRef", fgRef=fg.get("id"),
                       interactionType=grupo_src.get("interactionType"))
        if len(grupos) != 1:
            raise ValueError("no existe una matriz de interacción equivalente para la etapa")
        refs = [e for e in grupos[0] if e.get("fnRef") == destino.el.get("id")]
        if len(refs) != 1:
            raise ValueError("no existe una interacción única para la función destino")
        for conexion in conexiones:
            copia = copy.deepcopy(conexion)
            for e in copia.iter():
                fb = e.get("fbRef")
                if fb and fb not in idmap:
                    original_dest = origenes.get(fb)
                    candidatos = ([] if original_dest is None else _find(
                        dst, _tag(original_dest), visibleUniqueId=original_dest.get("visibleUniqueId"),
                        applicationLibItemName=original_dest.get("applicationLibItemName")))
                    if len(candidatos) != 1:
                        raise ValueError("destino de interacción de etapa no resuelto")
                    idmap[fb] = candidatos[0].get("id")
            _remap(copia, idmap)
            refs[0].append(copia)
            res.copiado.append("interacción de etapa hacia el destino equivalente de la plantilla")
    if not res.copiado or not any("interacción" in c for c in res.copiado):
        raise ValueError("la etapa fuente no aporta una interacción verificable")
    _insertar_despues(destino.el, nuevo, "FunctionBlock")
    res.copiado.append(f"etapa {bloque}, dispositivo lógico {next(iter(lds))}, identificadores nuevos")
    res.avisos.append("Verificar rangos, medición y consistencia de la etapa incorporada en DIGSI 5.")
    return res


def _agregar_ajuste_general(dst, src, destino, fuente, bloque, nombre, archivo):
    """Completa ajustes generales verificados sin copiar toda la aplicación."""
    permitidos = {"Average calc. interval", "Average update interval", "Average synchroniz. time",
                  "Min/Max cyclic reset", "Min/Max reset each", "Min/Max reset minute",
                  "Min/Max days until start", "Fault-display"}
    if nombre not in permitidos or destino.type != "AppType_SP11#aplicacion":
        raise ValueError("ajuste general no autorizado por el perfil")
    versiones = [e.get("applicationLibItemVersion", "") for e in (destino.el, fuente.el)]
    if not all(re.fullmatch(r"V11\.\d+\.\d+", v) for v in versiones):
        raise ValueError("versión de aplicación general fuera del perfil V11")
    originales = [e for b, n, e in fuente.settings if b == bloque and n == nombre]
    if len(originales) != 1:
        raise ValueError("ajuste general ambiguo")
    original = originales[0]
    padre = src.parent[original]
    bloques = [e for e in destino.el if _tag(e) == "FunctionBlock"
               and e.get("applicationLibItemName") == padre.get("applicationLibItemName")
               and e.get("visibleUniqueId") == padre.get("visibleUniqueId")]
    if len(bloques) != 1:
        raise ValueError("bloque general destino ausente o ambiguo")
    if _find(dst, "Setting", visibleUniqueId=original.get("visibleUniqueId")):
        raise ValueError("identificador de ajuste general ya existente")
    if any(_tag(c) not in ("MetaData", "Group") for c in original):
        raise ValueError("dependencias del ajuste general no soportadas")
    nuevo = copy.deepcopy(original)
    _nuevos_ids(nuevo, {})
    res = FuncionAgregada(destino.type, f"General / {nombre}", "General", archivo)
    _copiar_enumerados(dst, src, nuevo, res)
    _insertar_despues(bloques[0], nuevo, "Setting")
    res.copiado.append(f"ajuste {nombre}, ID nuevo y enumerado compatible")
    res.avisos.append("Comprobar visibilidad y consistencia del ajuste general al importar en DIGSI 5.")
    if versiones[0] != versiones[1]:
        res.avisos.append(f"Ajuste tomado de {versiones[1]} para {versiones[0]}; "
                          "coinciden bloque e identificador, pero su soporte requiere validación en DIGSI 5.")
    return res


def completar_etapas(plantilla, fuentes, pasos, agregadas, errores):
    iniciales = len(agregadas)
    docs = [(n, TeaxDoc(b)) for n, b in fuentes]
    dst = TeaxDoc(plantilla)
    tratados = set()
    for p in pasos:
        if p.estado != "error" or not p.clave or not p.valor_origen:
            continue
        rx, bloque, nombre, n, _ = p.clave
        general = rx == "AppType_SP11#aplicacion"
        clave = (rx, bloque, nombre if general else "")
        if clave in tratados or dst.find_setting(rx, bloque, nombre, 1 if n == "*" else int(n or 1))[0] is not None:
            continue
        tratados.add(clave)
        destinos = dst.find_functions(rx)
        if len(destinos) != 1:
            continue
        for archivo, src in docs:
            candidatos = [f for f in src.find_functions(rx) if any(b == bloque and nm == nombre for b, nm, _ in f.settings)]
            if len(candidatos) != 1:
                continue
            fuente = candidatos[0]
            candidato = TeaxDoc(dst.to_bytes())
            try:
                if general and destinos[0].type == fuente.type:
                    fa = _agregar_ajuste_general(candidato, src, candidato.find_functions(rx)[0],
                                                fuente, bloque, nombre, archivo)
                elif destinos[0].type == fuente.type:
                    fa = _agregar_etapa(candidato, src, candidato.find_functions(rx)[0], fuente, bloque, archivo)
                elif VARIANTES.get(destinos[0].type) == fuente.type:
                    fa = agregar_funcion(candidato, src, fuente.type, archivo)
                    fa.avisos.append(f"Se conserva {destinos[0].type} desactivada; el mapeo dirige los ajustes a {fuente.type}.")
                else:
                    continue
                agregadas.append(fa)
                dst = TeaxDoc(candidato.to_bytes())
            except ValueError as exc:
                errores.append(f"{rx} / {bloque}: {exc}")
            break
    return (dst.to_bytes() if len(agregadas) > iniciales else plantilla), agregadas, errores
