"""Comparación estructural de archivos DIGSI 5 (.teax = XML TEA-X) u otros XML.

En lugar de comparar línea a línea, cada elemento se identifica por una clave
estable y el archivo se convierte en {ruta_lógica: valor}. Para TEA-X:
  * la clave es `visibleUniqueId` (estable entre proyectos); los GUID `id`
    cambian en cada proyecto y se descartan,
  * las referencias por GUID se traducen al nombre del elemento referenciado,
  * los números se comparan con tolerancia (DIGSI guarda float32: 4.51 == 4.5099997),
  * las extensiones embebidas (CFC, displays, SCD/IID, TCF) se descomprimen y comparan por dentro.
"""
from __future__ import annotations

import base64
import difflib
import gzip
import hashlib
import io
import math
import re
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass, field

import xml.etree.ElementTree as ET

from .loaders import LoadedFile, decode_text, strip_ns

GUID_RE = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")

DEFAULT_IGNORE = (
    r"(?i)@(LastModified|Modified|Timestamp|TimeStamp|CreationDate|CreatedOn|ChangeDate|SaveDate|Checksum|CRC|Hash)$",
    r"(?i)@(xmlns|schemaLocation)",
    r"/DocumentInfo@created$",
    r"/Users\[[^\]]*\]@(hmac|randomId)$",
)
MAX_EXT_ROWS = 400  # filas máximas por extensión embebida
# Caracteres reservados en las rutas lógicas -> equivalentes visuales seguros.
_SEG_SAFE = str.maketrans({"/": "∕", "@": "＠", "#": "＃", "[": "(", "]": ")", "!": "ǃ"})


@dataclass
class DiffRow:
    estado: str      # "Modificado" | "Agregado" | "Eliminado"
    categoria: str   # Ajustes, Enrutamiento, Hardware, ...
    elemento: str    # nombre legible (grupo funcional > función > ... > parámetro)
    ruta: str        # ruta técnica
    valor_a: str
    valor_b: str
    relevancia: str = "Configuración"  # "Configuración" | "Metadato"

    @property
    def seccion(self) -> str:  # compatibilidad
        return self.categoria


@dataclass
class Flat:
    values: dict[str, str] = field(default_factory=dict)
    elems: dict[str, tuple[str, str]] = field(default_factory=dict)  # ruta elemento -> (etiqueta, categoría)
    blobs: dict[str, tuple[str, bytes]] = field(default_factory=dict)  # ruta -> (tipo, contenido)
    meta_attrs: frozenset[str] = frozenset()
    meta_cats: frozenset[str] = frozenset()


# --------------------------------------------------------------------------- perfiles
class GenericProfile:
    ID_KEYS = ("Name", "name", "Uid", "UID", "Address", "address", "Addr", "Key", "key",
               "DisplayName", "displayName", "Path", "Ref", "ref", "Number", "No", "index",
               "Id", "ID", "id")

    META_ATTRS: frozenset[str] = frozenset()
    META_CATS: frozenset[str] = frozenset()

    def __init__(self, root: ET.Element):
        pass

    def ident(self, el: ET.Element, tag: str) -> str | None:
        for k in self.ID_KEYS:
            v = el.attrib.get(k)
            if v:
                return f"{k}={v}"
        for child in el:
            if strip_ns(child.tag) in self.ID_KEYS and len(child) == 0 and (child.text or "").strip():
                return f"{strip_ns(child.tag)}={child.text.strip()}"
        return None

    def value(self, tag: str, attr: str, v: str) -> str | None:
        return v

    def label(self, el: ET.Element, tag: str) -> str | None:
        return el.attrib.get("Name") or el.attrib.get("name") or el.attrib.get("displayName")

    def category(self, tags: list[str], el: ET.Element) -> str:
        return tags[1] if len(tags) > 1 else tags[0]

    def blob(self, el: ET.Element, tag: str) -> tuple[str, bytes] | None:
        return None


class TeaxProfile(GenericProfile):
    """Conocimiento del formato TEA-X de DIGSI 5."""

    HW_PREFIX = {"BinaryInput": "BI", "BinaryOutput": "BO", "Led": "LED", "FunctionKey": "Tecla F",
                 "CurrentInput": "Entrada I", "VoltageInput": "Entrada V"}
    IO_NAMES = {"BinaryOutput": "BO", "BinaryInput": "BI", "LED": "LED", "FunctionKey": "Tecla F"}
    # Atributos que cambian con la versión de DIGSI/firmware o la plantilla, no con la ingeniería.
    META_ATTRS = frozenset({
        "visibleInIec61850", "enumVersion", "version", "logicalDeviceInstance", "lnPrefix", "lnClass",
        "applicationLibItemVersion", "applicationLibItemName", "visibilityEnumValue", "precision",
        "isFavourite", "displayNameIsDefault", "applicationConfigVersion", "communicationConfigVersion",
        "originalApplicationTemplate", "created", "projectId", "projectName", "HierarchicalName",
        "partnerRef", "internalName", "maxValue", "minValue", "stepSize", "isSettingGroupSwitchable",
        "isReadOnly", "isSpecificSetting", "valImport", "aliasIec61850Name", "iecDataNamespace",
        "hmiTableName", "x", "y", "volatile", "isSectionReadOnly", "contenido", "isVisible",
    })
    META_CATS = frozenset({"Tipos/enumerados", "Proyecto/diagrama", "Extensión TCF"})
    SINGLETONS = {"Application", "HardwareUnit", "CommunicationUnit", "Project", "Substation", "Diagram",
                  "Source", "FolderHierarchyNode", "IecStation", "DeviceInformation", "ProjectRef",
                  "HardwareUnitRef", "TopologyRef", "CommunicationUnitRef"}
    LABEL_TAGS = {"FunctionGroup", "Function", "FunctionBlock", "Setting", "Signal", "SubSignal",
                  "LogicalDevice", "CommunicationModule", "HardwareUnit", "Interface", "EnumType",
                  "Protocol", "MeasuringPoint", "Extension", "CommunicationUnit", "Conversion"} | set(HW_PREFIX)

    def __init__(self, root: ET.Element):
        # GUID -> nombre legible, para traducir referencias
        self.refs: dict[str, str] = {}
        for el in root.iter():
            gid = el.attrib.get("id")
            if gid and GUID_RE.match(gid):
                tag = strip_ns(el.tag)
                name = el.attrib.get("displayName") or el.attrib.get("internalName") or tag
                if tag in self.HW_PREFIX and "displayName" not in el.attrib:
                    name = f"{self.HW_PREFIX[tag]} {el.attrib.get('internalName', '')}"
                vuid = el.attrib.get("visibleUniqueId")
                self.refs[gid] = f"{name} ({vuid})" if vuid else name

    def ident(self, el: ET.Element, tag: str) -> str | None:
        a = el.attrib
        if a.get("visibleUniqueId"):
            return a["visibleUniqueId"]
        if tag in self.SINGLETONS:
            return None  # contenedor único por archivo: su nombre cambia entre proyectos
        if tag == "Extension":
            return a.get("type")
        if tag in ("SignalDestination", "SignalSource"):
            return f"{a.get('ioType')}:{a.get('internalName')}" + (f":{a['channelId']}" if "channelId" in a else "")
        if tag in self.HW_PREFIX:
            return a.get("internalName")
        for k in ("internalName", "name", "index", "content", "interfaceInternalName", "folderName",
                  "fileName", "HierarchicalName", "displayName"):
            if a.get(k):
                return f"{k}={a[k]}"
        for k in ("fnRef", "fgRef", "fbRef", "targetID", "targetId", "partnerRef", "signalRef"):
            if a.get(k):
                return f"→{self.refs.get(a[k], 'ref')}"
        return f"type={a['type']}" if a.get("type") else None

    def value(self, tag: str, attr: str, v: str) -> str | None:
        if attr == "id" or (tag == "Extension" and attr in ("content", "fileName")):
            return None
        if GUID_RE.match(v):
            return self.refs.get(v)  # referencia sin resolver (externa) -> se descarta
        return v

    def label(self, el: ET.Element, tag: str) -> str | None:
        a = el.attrib
        if tag in self.HW_PREFIX and "displayName" not in a:
            return f"{self.HW_PREFIX[tag]} {a.get('internalName', '')}"
        if tag in ("SignalDestination", "SignalSource"):
            io_name = self.IO_NAMES.get(a.get("ioType", ""), a.get("ioType", ""))
            target = a.get("internalName", "")
            if target.startswith("DataSet_"):
                target = ""
            return f"{'→' if tag == 'SignalDestination' else '←'} {io_name} {target}".rstrip()
        if tag == "Group" and "index" in a:
            return f"grupo {a['index']}"
        if tag == "Extension":
            return f"Extensión {a.get('type')}"
        if tag in ("MeasuringPoint", "MeasuringPointRef") and a.get("fnRef"):
            return self.refs.get(a["fnRef"])
        if tag in self.LABEL_TAGS:
            return a.get("displayName") or a.get("internalName")
        return None

    def category(self, tags: list[str], el: ET.Element) -> str:
        t = set(tags)
        if "Extension" in t:
            return f"Extensión {el.attrib.get('type', '')}".strip() if tags[-1] == "Extension" else "Extensiones"
        if "SignalDestination" in t or "SignalSource" in t:
            return "Enrutamiento"
        if "Setting" in t:
            return "Ajustes"
        if "Signal" in t or "SubSignal" in t:
            return "Señales"
        if "Users" in t or "ConfirmationSection" in t:
            return "Seguridad"
        if "MeasuringPoints" in t or "MeasuringPoints2FunctionGroups" in t:
            return "Puntos de medida"
        if "HmiTable" in t or "FaultDisplayConfiguration" in t:
            return "HMI"
        if "IEC61850Structure" in t or "IecStation" in t:
            return "IEC 61850"
        if "Communication" in t:
            return "Comunicación"
        if "Hardware" in t:
            return "Hardware"
        if "EnumType" in t:
            return "Tipos/enumerados"
        if t & {"FunctionGroup", "Function", "FunctionBlock", "InteractionMatrix"}:
            return "Estructura funcional"
        if t & {"DocumentInfo", "Projects", "Diagrams", "Topology", "PrimaryTopology", "Sources", "ProjectRef"}:
            return "Proyecto/diagrama"
        return "Otros"

    def blob(self, el: ET.Element, tag: str) -> tuple[str, bytes] | None:
        if tag != "Extension" or "content" not in el.attrib:
            return None
        try:
            raw = base64.b64decode(el.attrib["content"])
        except ValueError:
            return None
        try:
            raw = gzip.decompress(raw)
        except OSError:
            pass
        return el.attrib.get("type", "?"), raw


class BlobProfile(GenericProfile):
    """Para XML embebidos (displays, SCD/IID): ObjectId se regenera en cada exportación."""
    META_ATTRS = frozenset({"ObjectId"})


META_BLOB_CATS = {"Extensión TCF"}


def make_profile(root: ET.Element) -> GenericProfile:
    return TeaxProfile(root) if strip_ns(root.tag) == "TEA-X_Document" else GenericProfile(root)


# --------------------------------------------------------------------------- aplanado
def flatten(root: ET.Element, prefix: str = "", profile: GenericProfile | None = None, flat: Flat | None = None) -> Flat:
    prof = profile or make_profile(root)
    flat = flat or Flat()
    flat.meta_attrs |= prof.META_ATTRS
    flat.meta_cats |= prof.META_CATS

    def walk(el: ET.Element, path: str, tags: list[str], labels: list[str]) -> None:
        tag = strip_ns(el.tag)
        tags = tags + [tag]
        lab = prof.label(el, tag)
        labels = labels + [lab] if lab else labels
        flat.elems[path] = (" > ".join(labels), prof.category(tags, el))

        for k, v in el.attrib.items():
            v2 = prof.value(tag, strip_ns(k), v)
            if v2 is not None:
                flat.values[f"{path}@{strip_ns(k)}"] = v2
        text = (el.text or "").strip()
        if text:
            flat.values[f"{path}#text"] = text
        b = prof.blob(el, tag)
        if b:
            flat.blobs[path] = b
            flat.values[f"{path}@contenido"] = f"{len(b[1])} bytes, sha1 {hashlib.sha1(b[1]).hexdigest()[:10]}"

        segs = []
        for child in el:
            ctag = strip_ns(child.tag)
            ident = prof.ident(child, ctag)
            segs.append(f"{ctag}[{ident.translate(_SEG_SAFE)}]" if ident else ctag)
        counts = Counter(segs)
        seen: Counter[str] = Counter()
        for child, seg in zip(el, segs):
            if counts[seg] > 1:  # clave repetida o ausente: desambiguar por orden
                seen[seg] += 1
                seg = f"{seg}[{seen[seg]}]"
            walk(child, f"{path}/{seg}", tags, labels)

    walk(root, f"{prefix}/{strip_ns(root.tag)}", [], [])
    return flat


def flatten_file(f: LoadedFile) -> Flat:
    flat = Flat()
    for part, root in f.xml_parts.items():
        flatten(root, prefix=f"[{part}]" if part else "", flat=flat)
    return flat


# --------------------------------------------------------------------------- comparación
def same_value(a: str, b: str, rel_tol: float = 5e-5) -> bool:
    if a == b:
        return True
    try:
        fa, fb = float(a), float(b)
    except ValueError:
        return False
    return math.isclose(fa, fb, rel_tol=rel_tol, abs_tol=1e-9)


def pretty(v: str) -> str:
    """Quita el ruido de float32: 0.099999994 -> 0.1, 7.5249995485 -> 7.525."""
    if not re.fullmatch(r"-?\d+\.\d{6,}", v):
        return v
    return f"{float(v):.6g}"  # float32 garantiza ~6 cifras significativas


def _attr_of(path: str) -> str:
    tail = re.split(r"/(?![^\[]*\])", path)[-1]
    m = re.search(r"[@#](?![^\[]*\])(.*)$", tail)
    if not m:
        return ""
    return "texto" if m.group(0).startswith("#") else m.group(1)


def _fallback_label(path: str) -> str:
    segs = [s for s in re.split(r"/(?![^\[]*\])", path) if s]
    return " > ".join(segs[-2:])


def _elem_of(path: str) -> str:
    return re.split(r"[@#](?![^\[]*\])", path, maxsplit=1)[0]


def compare(
    a: LoadedFile,
    b: LoadedFile,
    ignore_patterns: list[str] | tuple[str, ...] = DEFAULT_IGNORE,
    section_depth: int = 3,  # se mantiene por compatibilidad
    rel_tol: float = 5e-5,
) -> list[DiffRow]:
    if a.kind != "xml" or b.kind != "xml":
        return compare_text(a, b)
    return compare_flat(flatten_file(a), flatten_file(b), ignore_patterns, rel_tol)


def compare_flat(fa: Flat, fb: Flat, ignore_patterns=DEFAULT_IGNORE, rel_tol: float = 5e-5) -> list[DiffRow]:
    ignore = [re.compile(p) for p in ignore_patterns if p and p.strip()]

    def info(p: str) -> tuple[str, str]:
        e = _elem_of(p)
        return fa.elems.get(e) or fb.elems.get(e) or ("", "Otros")

    rows: list[DiffRow] = []
    for p in sorted(fa.values.keys() | fb.values.keys()):
        if any(rx.search(p) for rx in ignore):
            continue
        va, vb = fa.values.get(p), fb.values.get(p)
        if va is not None and vb is not None and same_value(va, vb, rel_tol):
            continue
        estado = "Agregado" if va is None else "Eliminado" if vb is None else "Modificado"
        label, cat = info(p)
        attr = _attr_of(p)
        if attr and attr != "value":
            label = f"{label} · {attr}"
        meta = attr in fa.meta_attrs or cat in fa.meta_cats
        rows.append(DiffRow(estado, cat, label, p, pretty(va or ""), pretty(vb or ""),
                            "Metadato" if meta else "Configuración"))

    rows = collapse_subtrees(rows, fa, fb)
    for path in sorted(fa.blobs.keys() & fb.blobs.keys()):
        if fa.blobs[path][1] != fb.blobs[path][1]:
            rows += compare_blob(path, fa.blobs[path], fb.blobs[path], ignore)
    for r in rows:
        if r.categoria in fa.meta_cats:
            r.relevancia = "Metadato"
    return rows


def collapse_subtrees(rows: list[DiffRow], fa: Flat, fb: Flat) -> list[DiffRow]:
    """Un elemento agregado/eliminado completo se informa en una sola fila."""
    result = [r for r in rows if r.estado == "Modificado"]
    groups: dict[tuple[str, str], list[DiffRow]] = defaultdict(list)
    for r in rows:
        if r.estado != "Modificado":
            groups[(r.estado, _elem_of(r.ruta))].append(r)

    # Elementos que existen solo en un lado.
    only_a = fa.elems.keys() - fb.elems.keys()
    only_b = fb.elems.keys() - fa.elems.keys()

    tops: dict[tuple[str, str], list[DiffRow]] = defaultdict(list)
    for (estado, elem), items in groups.items():
        only = only_b if estado == "Agregado" else only_a
        top = parent = elem
        while "/" in parent.strip("/"):
            parent = parent.rsplit("/", 1)[0]
            if parent in only:
                top = parent
            else:
                break
        tops[(estado, top)].extend(items)

    for (estado, top), items in tops.items():
        items.sort(key=lambda r: r.ruta)
        label, cat = fa.elems.get(top) or fb.elems.get(top) or (items[0].elemento, items[0].categoria)
        if top not in only_a and top not in only_b:
            result.extend(items)  # atributos sueltos en un elemento que existe en ambos
            continue
        label = label or _fallback_label(top)
        resumen = _summary(top, items, fa.meta_attrs)
        result.append(DiffRow(estado, cat, label, top,
                              resumen if estado == "Eliminado" else "",
                              resumen if estado == "Agregado" else "",
                              "Metadato" if cat in fa.meta_cats else "Configuración"))
    result.sort(key=lambda r: (r.categoria, r.elemento, r.ruta))
    return result


def _summary(top: str, items: list[DiffRow], meta_attrs: frozenset[str]) -> str:
    """Resumen legible de un elemento agregado/eliminado: prioriza valores y nombres."""
    parts = []
    for i in items:
        rel = i.ruta[len(top):]
        attr = _attr_of(i.ruta)
        if attr in meta_attrs or attr in ("index", "ioType", "channelId", "id"):
            continue
        val = i.valor_a or i.valor_b
        g = re.search(r"Group\[index=(\d+)\]@value$", rel)
        if g:
            parts.append(f"grupo {g.group(1)} = {val}")
        elif _elem_of(rel) == "":
            parts.append(f"{attr} = {val}")
        else:
            parts.append(f"{_fallback_label(_elem_of(rel))} {attr} = {val}")
    grupos = [x for x in parts if x.startswith("grupo ")]
    if grupos:
        unit = next((x.split(" = ", 1)[1] for x in parts if x.startswith("baseUnit = ")), "")
        parts = [f"{g} {unit}".rstrip() for g in grupos]
    out = "; ".join(parts[:6])
    if len(parts) > 6:
        out += f" … (+{len(parts) - 6})"
    return out or f"({len(items)} valores)"


def compare_blob(path: str, ba: tuple[str, bytes], bb: tuple[str, bytes], ignore) -> list[DiffRow]:
    """Compara el contenido de una extensión embebida (CFC, display, SCD/IID, TCF)."""
    tipo, da = ba
    db = bb[1]
    cat = f"Extensión {tipo}"
    rows: list[DiffRow] = []

    if zipfile.is_zipfile(io.BytesIO(da)) and zipfile.is_zipfile(io.BytesIO(db)):
        za, zb = zipfile.ZipFile(io.BytesIO(da)), zipfile.ZipFile(io.BytesIO(db))
        ha = {n: hashlib.sha1(za.read(n)).hexdigest()[:10] for n in za.namelist()}
        hb = {n: hashlib.sha1(zb.read(n)).hexdigest()[:10] for n in zb.namelist()}
        for n in sorted(ha.keys() | hb.keys()):
            if ha.get(n) != hb.get(n):
                estado = "Agregado" if n not in ha else "Eliminado" if n not in hb else "Modificado"
                rows.append(DiffRow(estado, cat, f"{cat} · {n}", f"{path}!{n}", ha.get(n, ""), hb.get(n, "")))
        return rows[:MAX_EXT_ROWS]

    ra, rb = _try_xml(da), _try_xml(db)
    if ra is not None and rb is not None:
        sub_a = flatten(ra, prefix=f"{path}!", profile=BlobProfile(ra))
        sub_b = flatten(rb, prefix=f"{path}!", profile=BlobProfile(rb))
        sub = compare_flat(sub_a, sub_b, [p.pattern for p in ignore])
        for r in sub:
            r.categoria, r.elemento = cat, f"{cat} · {r.elemento}" if r.elemento else cat
            if cat in META_BLOB_CATS:
                r.relevancia = "Metadato"
        return _cap(sub, cat, path)

    la, lb = decode_text(da).splitlines(), decode_text(db).splitlines()
    sm = difflib.SequenceMatcher(None, la, lb, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        estado = {"replace": "Modificado", "delete": "Eliminado", "insert": "Agregado"}[op]
        rows.append(DiffRow(estado, cat, f"{cat} · líneas {i1 + 1}-{i2} / {j1 + 1}-{j2}", f"{path}!L{i1 + 1}",
                            "\n".join(la[i1:i2]).strip(), "\n".join(lb[j1:j2]).strip()))
    return _cap(rows, cat, path)


def _cap(rows: list[DiffRow], cat: str, path: str) -> list[DiffRow]:
    if len(rows) <= MAX_EXT_ROWS:
        return rows
    extra = len(rows) - MAX_EXT_ROWS
    return rows[:MAX_EXT_ROWS] + [DiffRow("Modificado", cat, f"{cat} · (+{extra} diferencias más, no mostradas)", path, "", "")]


def _try_xml(data: bytes) -> ET.Element | None:
    try:
        return ET.fromstring(data.lstrip(b"\xef\xbb\xbf \r\n\t"))
    except ET.ParseError:
        return None


def compare_text(a: LoadedFile, b: LoadedFile) -> list[DiffRow]:
    """Respaldo para archivos que no son XML: diff línea a línea."""
    la = a.text.splitlines() if a.kind == "text" else []
    lb = b.text.splitlines() if b.kind == "text" else []
    rows: list[DiffRow] = []
    sm = difflib.SequenceMatcher(None, la, lb, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        estado = {"replace": "Modificado", "delete": "Eliminado", "insert": "Agregado"}[op]
        rows.append(DiffRow(estado, "Texto", f"líneas A {i1 + 1}-{i2} / B {j1 + 1}-{j2}", "",
                            "\n".join(la[i1:i2]), "\n".join(lb[j1:j2])))
    return rows


def summarize(rows: list[DiffRow]) -> dict[str, int]:
    c = Counter(r.estado for r in rows)
    return {"Modificado": c["Modificado"], "Agregado": c["Agregado"], "Eliminado": c["Eliminado"]}
