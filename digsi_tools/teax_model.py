"""Modelo semántico de un equipo SIPROTEC 5 a partir de un archivo TEA-X (.teax).

Extrae lo que un ingeniero revisa: proyecto, hardware, comunicaciones, funciones
(con etapas y ajustes), puntos de medida, matriz de E/S, LEDs/teclas, registro,
lógica de usuario (CFC), displays, seguridad e IEC 61850.
"""
from __future__ import annotations

import base64
import gzip
import re
from collections import Counter
from dataclasses import dataclass, field

import xml.etree.ElementTree as ET

from .loaders import LoadedFile, decode_text, strip_ns
from .teax_diff import pretty


def ns_of(tag: str) -> str:
    return tag[1:].split("}", 1)[0] if tag.startswith("{") else ""


# --------------------------------------------------------------------------- estructuras
@dataclass
class Setting:
    name: str
    rel: str                    # visibleUniqueId relativo a la función (estable si la función cambia de grupo)
    block: str                  # bloque/etapa a la que pertenece
    values: dict[str, str]      # grupo de ajustes -> valor mostrado
    unit: str = ""
    visible: bool = True

    def text(self) -> str:
        vals = list(self.values.values())
        if not vals:
            return ""
        txt = vals[0] if len(set(vals)) == 1 else " / ".join(f"G{g}: {v}" for g, v in self.values.items())
        return f"{txt} {self.unit}".strip() if self.unit and len(set(vals)) == 1 else txt


@dataclass
class Function:
    name: str
    type: str                   # applicationLibItemName (FNType_...)
    vuid: str
    fg: str
    fg_type: str
    blocks: list[str] = field(default_factory=list)
    settings: dict[str, Setting] = field(default_factory=dict)
    signals: list[tuple[str, str]] = field(default_factory=list)  # (bloque, señal)

    @property
    def key(self) -> str:
        """Clave para emparejar entre archivos: tipo + número de instancia en el nombre."""
        inst = re.search(r"(\d+)\s*$", self.name)
        return f"{self.type}#{inst.group(1) if inst else ''}"

    def setting(self, *names: str) -> Setting | None:
        for s in self.settings.values():
            if s.name in names:
                return s
        return None


@dataclass
class Route:
    kind: str     # BI | BO | LED | Tecla F
    channel: str  # 1.1, 1.2...
    code: str     # U, L, H, X...
    signal: str   # ruta legible de la señal


@dataclass
class MeasPoint:
    function: str
    type: str
    connection: str
    sources: list[tuple[str, str, str]]  # (contenido, borne, entrada)


@dataclass
class ComPort:
    position: str
    name: str
    access: list[str]      # descripción de puntos de acceso (IP, tipo de enlace)
    protocols: list[str]


@dataclass
class DeviceModel:
    source: str
    info: dict[str, str] = field(default_factory=dict)
    versions: dict[str, str] = field(default_factory=dict)
    hardware: dict[str, str] = field(default_factory=dict)
    functions: list[Function] = field(default_factory=list)
    routes: list[Route] = field(default_factory=list)
    meas_points: list[MeasPoint] = field(default_factory=list)
    ports: list[ComPort] = field(default_factory=list)
    iec61850: dict[str, str] = field(default_factory=dict)
    extensions: list[tuple[str, str, int]] = field(default_factory=list)  # tipo, archivo, bytes
    cfc_charts: list[str] = field(default_factory=list)
    display_pages: list[str] = field(default_factory=list)
    folders: list[str] = field(default_factory=list)

    def by_fg_type(self, prefix: str) -> list[Function]:
        return [f for f in self.functions if f.fg_type.startswith(prefix)]


# --------------------------------------------------------------------------- parser
PROTOCOL_NAMES = {
    "SNTPSettings": "SNTP", "LineModeProtocol": "Line mode (redundancia)", "AccessPointSettings": "IEC 61850 (servidor MMS)",
    "PRPSettings": "PRP", "HSRSettings": "HSR", "RSTPSettings": "RSTP",
}
IO_KIND = {"BinaryInput": "BI", "BinaryOutput": "BO", "LED": "LED", "FunctionKey": "Tecla F"}


def _fmt_value(v: str) -> str:
    # Los valores vienen en la unidad base; "precision" no es confiable para redondear
    # (el mismo ajuste tiene precision distinta según el TC), así que solo se limpia el ruido float32.
    return pretty(v)


def is_teax(f: LoadedFile) -> bool:
    return f.kind == "xml" and any(strip_ns(r.tag) == "TEA-X_Document" for r in f.xml_parts.values())


def build(f: LoadedFile) -> DeviceModel:
    root = next(iter(f.xml_parts.values()))
    m = DeviceModel(source=f.name)
    parent = {c: p for p in root.iter() for c in p}
    by_id = {e.attrib["id"]: e for e in root.iter() if "id" in e.attrib}

    def tag(e: ET.Element) -> str:
        return strip_ns(e.tag)

    def first(t: str) -> ET.Element | None:
        return next((e for e in root.iter() if tag(e) == t), None)

    def all_(t: str) -> list[ET.Element]:
        return [e for e in root.iter() if tag(e) == t]

    # ---- proyecto / versiones / hardware
    hu, src, prj, sub = first("HardwareUnit"), first("Source"), first("Project"), first("Substation")
    fa, doc, dsp = first("FunctionalApplication"), first("DocumentInfo"), first("DeviceSettingProperties")
    app = next((e for e in all_("Application") if e.attrib.get("originalApplicationTemplate")), None)
    a = lambda e, k: (e.attrib.get(k, "") if e is not None else "")
    m.info = {
        "Equipo": a(hu, "displayName"),
        "Código de producto (MLFB)": a(hu, "productCode"),
        "Proyecto": a(prj, "displayName") or a(src, "projectName"),
        "Subestación": a(sub, "displayName"),
        "Proyecto creado": a(src, "created").replace("T", " "),
        "Exportado": a(doc, "created").replace("T", " "),
        "Modo de ajuste": a(app, "settingMode"),
        "Idioma del panel": a(dsp, "operationPanelLanguage"),
        "IP conexión DIGSI": a(first("IpAddressForDigsiConnection"), "ipAdr"),
    }
    enum_versions = Counter(e.attrib["enumVersion"] for e in all_("MetaData") if "enumVersion" in e.attrib)
    m.versions = {
        "DIGSI 5": a(src, "toolVersion"),
        "Formato TEA-X": a(doc, "formatVersion"),
        "Versión de aplicación (librería)": a(fa, "applicationLibItemVersion"),
        "Config. de aplicación": a(app, "applicationConfigVersion"),
        "Config. de comunicación": a(app, "communicationConfigVersion"),
        "Plantilla de origen": a(app, "originalApplicationTemplate"),
        "Versión de textos/enumerados (más usada)": enum_versions.most_common(1)[0][0] if enum_versions else "",
    }
    hw = Counter(IO_KIND.get(tag(e).replace("Led", "LED"), tag(e)) for e in root.iter()
                 if tag(e) in ("BinaryInput", "BinaryOutput", "Led", "FunctionKey", "CurrentInput", "VoltageInput"))
    m.hardware = {
        "Módulos": ", ".join(f"slot {e.attrib.get('slot')}: {e.attrib.get('type')}" for e in all_("tHardwareModule")),
        "Entradas binarias": str(hw.get("BI", 0)), "Salidas binarias": str(hw.get("BO", 0)),
        "LEDs": str(hw.get("LED", 0)), "Teclas de función": str(hw.get("Tecla F", 0)),
        "Entradas de corriente": ", ".join(e.attrib.get("displayName", "") for e in all_("CurrentInput")),
        "Entradas de tensión": ", ".join(e.attrib.get("displayName", "") for e in all_("VoltageInput")),
        "Umbral de entradas binarias": a(dsp, "binaryInputChannelThreshold"),
    }
    m.folders = [e.attrib["folderName"] for e in all_("FolderHierarchyChildNode") if e.attrib.get("folderName")]

    # ---- funciones, etapas y ajustes
    fn_of: dict[ET.Element, Function] = {}

    def context(e: ET.Element) -> tuple[ET.Element | None, ET.Element | None]:
        fg = fn = None
        p = e
        while p is not None:
            t = tag(p)
            if t == "Function" and fn is None:
                fn = p
            if t == "FunctionGroup":
                fg = p
                break
            p = parent.get(p)
        return fg, fn

    def function_for(e: ET.Element) -> Function:
        fg, fn = context(e)
        owner = fn if fn is not None else fg if fg is not None else root
        if owner not in fn_of:
            if owner is root:
                obj = Function("Dispositivo (general)", "FNType_Device", "", "Dispositivo", "Device")
            elif tag(owner) == "FunctionGroup":
                obj = Function(f"{owner.attrib.get('displayName')} (bloques del grupo)",
                               f"{owner.attrib.get('applicationLibItemName')}#grupo", owner.attrib.get("visibleUniqueId", ""),
                               owner.attrib.get("displayName", ""), owner.attrib.get("applicationLibItemName", ""))
            else:
                obj = Function(owner.attrib.get("displayName", ""), owner.attrib.get("applicationLibItemName", ""),
                               owner.attrib.get("visibleUniqueId", ""),
                               fg.attrib.get("displayName", "") if fg is not None else "Dispositivo",
                               fg.attrib.get("applicationLibItemName", "") if fg is not None else "Device")
            fn_of[owner] = obj
            m.functions.append(obj)
        return fn_of[owner]

    for e in root.iter():
        t = tag(e)
        if t == "Function":
            function_for(e)
        elif t == "FunctionBlock":
            fobj = function_for(e)
            name = e.attrib.get("displayName", "")
            if "/LLN0" not in name and name != "LLN0":
                fobj.blocks.append(name)
        elif t == "Signal":
            fobj = function_for(e)
            blk = parent.get(e)
            fobj.signals.append((blk.attrib.get("displayName", "") if blk is not None and tag(blk) == "FunctionBlock" else "",
                                 e.attrib.get("displayName", "")))
        elif t == "Setting":
            fobj = function_for(e)
            blk = parent.get(e)
            block = blk.attrib.get("displayName", "") if blk is not None and tag(blk) == "FunctionBlock" else ""
            vuid = e.attrib.get("visibleUniqueId", "")
            rel = vuid[len(fobj.vuid) + 1:] if fobj.vuid and vuid.startswith(fobj.vuid + ".") else vuid
            values = {g.attrib.get("index", "1"): _fmt_value(g.attrib.get("value", ""))
                      for g in e if tag(g) == "Group"}
            rel = rel if rel not in fobj.settings else f"{rel}#{len(fobj.settings)}"
            fobj.settings[rel] = Setting(e.attrib.get("displayName", ""), rel, block, values, e.attrib.get("baseUnit", ""),
                                         e.attrib.get("isVisible") != "false")

    # ---- enrutamiento (BI / BO / LED / teclas F)
    LABEL_TAGS = ("FunctionGroup", "Function", "FunctionBlock", "Signal", "SubSignal", "Conversion")
    for e in root.iter():
        t = tag(e)
        if t not in ("SignalDestination", "SignalSource") or e.attrib.get("ioType") not in IO_KIND:
            continue
        chain, p = [], parent.get(e)
        hmi = None
        while p is not None:
            if tag(p) in LABEL_TAGS and p.attrib.get("displayName") not in (None, "", "general"):
                chain.append(p.attrib["displayName"])
            if hmi is None and tag(p) in ("LogHmiTableItem", "HmiTableSubItems"):
                hmi = p.attrib.get("internalName")
            p = parent.get(p)
        label = " > ".join(reversed(chain)) or (f"Menú HMI: {hmi}" if hmi else "")
        m.routes.append(Route(IO_KIND[e.attrib["ioType"]], e.attrib.get("internalName", ""), e.attrib.get("value", ""), label))

    # ---- puntos de medida
    def ref_name(gid: str) -> str:
        el = by_id.get(gid)
        return el.attrib.get("displayName") or el.attrib.get("internalName", "") if el is not None else ""

    for mp in all_("MeasuringPoint"):
        srcs = [(s.attrib.get("content", ""), s.attrib.get("terminal", ""), ref_name(s.attrib.get("targetId", "")))
                for s in mp if tag(s) == "SourceRef"]
        m.meas_points.append(MeasPoint(ref_name(mp.attrib.get("fnRef", "")), mp.attrib.get("type", ""),
                                       mp.attrib.get("connectionType", ""), srcs))

    # ---- comunicaciones
    for mod in all_("CommunicationModule"):
        access, protos = [], []
        for ap in mod:
            ta = tag(ap)
            if ta == "EthernetAccessPoint":
                ip = next((c for c in ap if tag(c) == "IPV4"), None)
                if ip is not None:
                    access.append(f"Ethernet {ap.attrib.get('displayName', '')}: {ip.attrib.get('address')} / {ip.attrib.get('subnetMask')}")
                for ref in ap:
                    if tag(ref) == "ProtocolSettingsRef":
                        target = by_id.get(ref.attrib.get("targetID", ""))
                        if target is None:
                            continue
                        name = PROTOCOL_NAMES.get(tag(target)) or ns_of(target.tag).rsplit("/", 1)[-1]
                        extra = ", ".join(f"{k}={v}" for k, v in target.attrib.items() if k != "id")
                        protos.append(f"{name} ({extra})" if extra else name)
            elif ta == "SerialAccessPoint":
                link = next((c.attrib.get("value") for c in ap if tag(c) == "LinkType"), "")
                access.append(f"Serial {ap.attrib.get('displayName', '')}: {link}")
        m.ports.append(ComPort(mod.attrib.get("position", ""), mod.attrib.get("displayName", ""), access, protos))

    # ---- IEC 61850
    vis = Counter(e.attrib.get("visibleInIec61850") for e in root.iter() if "visibleInIec61850" in e.attrib)
    st = first("IEC61850Structure")
    ied = first("IecStation")
    lln0 = [e.attrib.get("displayName", "") for e in all_("FunctionBlock") if "LLN0" in e.attrib.get("displayName", "")]
    m.iec61850 = {
        "Elementos visibles en IEC 61850": str(vis.get("true", 0)),
        "Elementos ocultos en IEC 61850": str(vis.get("false", 0)),
        "Ocultar ajustes (hideSettings)": a(st, "hideSettingsV2") or a(st, "hideSettings") or "no definido",
        "Ocultar extensiones SIPROTEC": a(st, "hideSiprotecExtensionsV2") or a(st, "hideSiprotecExtensions") or "no definido",
        "Dispositivos lógicos (LD)": str(len(all_("LogicalDevice"))),
        "Estación IEC": f"{a(ied, 'name')} ({a(ied, 'edition')})" if ied is not None else "no definida",
        "Nomenclatura LLN0": (f"con prefijo del LD (ej. {next((x for x in lln0 if '/' in x), '')})"
                              if any("/" in x for x in lln0) else "LLN0 sin prefijo") if lln0 else "",
    }

    # ---- extensiones: CFC, displays, SCD/IID
    for e in all_("Extension"):
        try:
            raw = base64.b64decode(e.attrib.get("content", ""))
            try:
                raw = gzip.decompress(raw)
            except OSError:
                pass
        except ValueError:
            raw = b""
        typ = e.attrib.get("type", "")
        m.extensions.append((typ, e.attrib.get("fileName", ""), len(raw)))
        if typ == "CFC":
            m.cfc_charts += re.findall(r"Program\s*:\s*(\S+)", decode_text(raw))
        if typ == "dsp5":
            m.display_pages += re.findall(r'<DisplayPageData Name="([^"]*)"', decode_text(raw))
    if any(t == "SCD" for t, _, _ in m.extensions) or any(t == "IID" for t, _, _ in m.extensions):
        m.iec61850["Archivos SCL embebidos"] = ", ".join(fn for t, fn, _ in m.extensions if t in ("SCD", "IID"))
    else:
        m.iec61850["Archivos SCL embebidos"] = "ninguno"
    return m
