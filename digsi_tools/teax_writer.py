"""Edición de un TEA-X (plantilla del equipo destino): ajustes y enrutamiento.

Los ajustes se ubican por (tipo de función, bloque, nombre, ocurrencia), igual que los muestra DIGSI 5,
y se validan contra la propia plantilla: valores permitidos del enumerado (EnumType), rango
(MetaData minValue/maxValue) y paso (stepSize).
"""
from __future__ import annotations

import io
import math
import re
from dataclasses import dataclass, field

import xml.etree.ElementTree as ET

from .loaders import strip_ns

IO_TYPES = {"BI": "BinaryInput", "BO": "BinaryOutput", "LED": "LED"}
LABEL_TAGS = ("FunctionGroup", "Function", "FunctionBlock", "Signal", "SubSignal", "Conversion")


@dataclass
class FnRef:
    el: ET.Element
    type: str      # FNType_... o FGType_...#grupo
    name: str
    fg: str
    settings: list[tuple[str, str, ET.Element]] = field(default_factory=list)  # (bloque, nombre, Setting)


@dataclass
class Result:
    ok: bool
    detalle: str
    valor_anterior: str = ""
    valor_nuevo: str = ""


def _mas_cercano(rel_sec: float, rel_pri: float, objetivo: float) -> str | None:
    """'secundario' o 'primario' según qué relación (máximo del rango / nominal) queda más cerca del objetivo, con
    margen ×2: tolera rangos desactualizados (la plantilla conserva los del TC/TP anterior hasta que DIGSI 5 los
    recalcula al importar un TC/TP migrado)."""
    import math
    d_sec, d_pri = abs(math.log(rel_sec / objetivo)), abs(math.log(rel_pri / objetivo))
    if min(d_sec, d_pri) > math.log(2):
        return None
    return "secundario" if d_sec < d_pri else "primario"


class TeaxDoc:
    def __init__(self, data: bytes):
        for _, (prefix, uri) in ET.iterparse(io.BytesIO(data), events=("start-ns",)):
            try:
                ET.register_namespace(prefix, uri)
            except ValueError:
                pass
        self.tree = ET.ElementTree(ET.fromstring(data))
        self.root = self.tree.getroot()
        self.parent = {c: p for p in self.root.iter() for c in p}
        # enumerado -> [(internalName (lo que se guarda), displayName (lo que muestra DIGSI))]
        self.enums: dict[str, list[tuple[str, str]]] = {}
        for e in self.root.iter():
            if strip_ns(e.tag) == "EnumType":
                self.enums[e.attrib.get("name", "")] = [
                    (v.attrib.get("internalName", ""), v.attrib.get("displayName", "")) for v in e
                    if strip_ns(v.tag) == "EnumValue"]
        self.functions: list[FnRef] = []
        self.escritos: set[str] = set()  # visibleUniqueId de los ajustes escritos por la migración
        self._index()

    # ------------------------------------------------------------------ índice
    def _owner(self, e: ET.Element) -> tuple[ET.Element | None, ET.Element | None]:
        fg = fn = None
        p = e
        while p is not None:
            t = strip_ns(p.tag)
            if t == "Function" and fn is None:
                fn = p
            if t == "FunctionGroup":
                fg = p
                break
            p = self.parent.get(p)
        return fg, fn

    def _index(self) -> None:
        refs: dict[ET.Element, FnRef] = {}
        for e in self.root.iter():
            if strip_ns(e.tag) != "Setting":
                continue
            fg, fn = self._owner(e)
            owner = fn if fn is not None else fg
            if owner is None:
                parent = self.parent.get(e)
                owner = self.parent.get(parent)
                if owner is None or strip_ns(owner.tag) != "FunctionalApplication":
                    continue
            if owner not in refs:
                fgname = fg.attrib.get("displayName", "") if fg is not None else ""
                if fn is not None:
                    typ = fn.attrib.get("applicationLibItemName", "")
                elif fg is not None:
                    typ = f"{fg.attrib.get('applicationLibItemName', '')}#grupo"
                else:
                    typ = f"{owner.attrib.get('applicationLibItemName', '')}#aplicacion"
                refs[owner] = FnRef(owner, typ, owner.attrib.get("displayName", ""), fgname)
                self.functions.append(refs[owner])
            blk = self.parent.get(e)
            block = blk.attrib.get("displayName", "") if blk is not None and strip_ns(blk.tag) == "FunctionBlock" else ""
            refs[owner].settings.append((block, e.attrib.get("displayName", ""), e))

    def find_functions(self, fn_regex: str) -> list[FnRef]:
        partes = fn_regex.split("@@")
        if len(partes) > 3:
            raise ValueError("selector de función no válido")
        return [f for f in self.functions if re.search(partes[0], f.type)
                and (len(partes) < 2 or re.search(partes[1], f.fg))
                and (len(partes) < 3 or re.search(partes[2], f.name))]

    def find_setting(self, fn_regex: str, block: str, name: str, n: int = 1) -> tuple[ET.Element | None, str]:
        fns = self.find_functions(fn_regex)
        if not fns:
            return None, f"la plantilla no tiene una función '{fn_regex}'"
        if "@@" in fn_regex and len(fns) != 1:
            return None, f"selector ambiguo '{fn_regex}': {len(fns)} funciones; no se escribió"
        for f in fns:
            hits = [el for b, nm, el in f.settings if b == block and nm == name]
            # Preferir los ajustes visibles (hay copias ocultas para ajustes dinámicos con el mismo nombre).
            hits = ([el for el in hits if el.attrib.get("isVisible") != "false"]
                    + [el for el in hits if el.attrib.get("isVisible") == "false"])
            if len(hits) >= n:
                return hits[n - 1], f"{f.fg} > {f.name}"
        return None, f"no existe '{block} > {name}' en {', '.join(f.name for f in fns)}"

    # ------------------------------------------------------------------ ajustes
    def modo_valores(self) -> tuple[str, str]:
        """('secundario' | 'primario' | 'desconocido', evidencia).

        TEA-X no indica si los ajustes se exportaron en valores primarios o secundarios (depende del modo de
        edición del proyecto DIGSI 5). Se deduce del rango del umbral de 50/51 frente al TC de la plantilla:
        el máximo es 40 × In, en A secundarios (p. ej. 200 con 5 A) o en A primarios (p. ej. 40000 con 1000 A).
        """
        votos: list[tuple[str, str]] = []
        # 1) Corriente: máximo del umbral 50/51 = 40 × In (A secundarios o primarios del TC de fases).
        thr, _ = self.find_setting("3ph_overcurrent", "Definite-T 1", "Threshold")
        pri, _ = self.find_setting("MUCurrent_3ph", "CT 3-phase", "Rated primary current")
        sec, _ = self.find_setting("MUCurrent_3ph", "CT 3-phase", "Rated secondary current")
        try:
            vmax = float(self._meta(thr)["maxValue"])
            i_pri = float(self.current(pri))
            i_sec = 5.0 if "5" in self.current(sec) else 1.0
            ev = f"máximo del umbral 50/51 = {vmax:g} A con TC {i_pri:g}/{i_sec:g} A"
            m = _mas_cercano(vmax / i_sec, vmax / i_pri, 40)
            if m:
                votos.append((m, ev))
        except (TypeError, KeyError, ValueError):
            pass
        # 2) Tensión: máximo del umbral de 27/59 ≈ 1,75-2 × tensión nominal del TP (secundaria o primaria).
        up, _ = self.find_setting("MUVoltage_3ph", "VT 3-phase", "Rated primary voltage")
        us, _ = self.find_setting("MUVoltage_3ph", "VT 3-phase", "Rated secondary voltage")
        try:
            u_pri, u_sec = float(self.current(up)), float(self.current(us))
            for f in self.find_functions(r"Undervoltage|Overvoltage"):
                vth = next((el for b, n, el in f.settings if n == "Threshold" and el.attrib.get("baseUnit") == "V"
                            and el.attrib.get("isVisible") != "false"), None)
                if vth is None:
                    continue
                vmax = float(self._meta(vth)["maxValue"])
                ev = f"máximo del umbral de {f.name} = {vmax:g} V con TP {u_pri:g}/{u_sec:g} V"
                m = _mas_cercano(vmax / u_sec, vmax / u_pri, 2)
                if m:
                    votos.append((m, ev))
                break
        except (TypeError, KeyError, ValueError):
            pass
        modos = {m for m, _ in votos}
        ev = "; ".join(e for _, e in votos) or "sin 50/51 ni 27/59 con rango en la plantilla"
        return (modos.pop() if len(modos) == 1 else "desconocido"), ev

    def base_unit(self, fn_regex: str, block: str, name: str, n: int = 1) -> str:
        s, _ = self.find_setting(fn_regex, block, name, n)
        return s.attrib.get("baseUnit", "") if s is not None else ""

    def _meta(self, s: ET.Element) -> dict[str, str]:
        m = next((c for c in s if strip_ns(c.tag) == "MetaData"), None)
        return dict(m.attrib) if m is not None else {}

    def current(self, s: ET.Element) -> str:
        g = next((c for c in s if strip_ns(c.tag) == "Group"), None)
        return g.attrib.get("value", "") if g is not None else ""

    def set_setting(self, fn_regex: str, block: str, name: str, value: str, n: int = 1,
                    round_step: bool = True, clamp: bool = False) -> Result:
        s, where = self.find_setting(fn_regex, block, name, n)
        if s is None:
            return Result(False, where)
        return self.set_element(s, where, value, round_step, clamp)

    def funciones_con_disparo(self) -> set[str]:
        """id de las funciones conectadas a la lógica de disparo del interruptor (InteractionMatrix)."""
        return {e.attrib["fnRef"] for e in self.root.iter()
                if strip_ns(e.tag) == "InteractionFunctionRef" and e.attrib.get("fnRef")}

    def set_element(self, s: ET.Element, where: str, value: str, round_step: bool = True,
                    clamp: bool = False) -> Result:
        """Escribe un ajuste ya localizado (mismas reglas que set_setting)."""
        groups = [g for g in s if strip_ns(g.tag) == "Group"]
        if not groups:
            return Result(False, f"{where}: ajuste sin grupo de valores")
        if len(groups) != 1 or groups[0].get("index") != "1":
            return Result(False, f"{where}: grupos de destino no soportados; no se modificaron")
        meta = self._meta(s)
        before = self.current(s)
        enum = meta.get("enumName")
        if enum:
            allowed = self.enums.get(enum, [])
            v = str(value).strip().lower()
            match = (next((i for i, d in allowed if i.lower() == v), None)
                     or next((i for i, d in allowed if d.lower() == v), None))
            if match is None:
                opts = ", ".join(i for i, _ in allowed[:14])
                return Result(False, f"'{value}' no es válido; permitidos: {opts}", before)
            value = match
        elif value == "MAX":
            value = meta.get("maxValue", "")
            if not value:
                return Result(False, "sin máximo en la plantilla", before)
        aviso = ""
        if not enum and value != "MAX" and meta.get("maxValue") != value:
            try:
                x = float(value)
            except ValueError:
                x = None
            if x is not None:
                step = float(meta["stepSize"]) if meta.get("stepSize") else None
                if step and round_step:
                    x = round(round(x / step) * step, 10)
                lo, hi = meta.get("minValue"), meta.get("maxValue")
                if clamp and lo and x < float(lo):
                    aviso, x = f" · ajustado al mínimo del rango ({lo})", float(lo)
                elif clamp and hi and x > float(hi):
                    aviso, x = f" · ajustado al máximo del rango ({hi})", float(hi)
                elif lo and x < float(lo) - 1e-9 or hi and x > float(hi) + 1e-9:
                    # Los rangos de la plantilla dependen de la configuración (p. ej. TC 1 A / 5 A) y DIGSI
                    # los recalcula: se aplica igual y se advierte para revisarlo al importar.
                    aviso = f" · advertencia: {x:g} fuera del rango de la plantilla [{lo}, {hi}]"
                value = f"{x:.10g}"
        for g in s:
            if strip_ns(g.tag) == "Group":
                g.set("value", str(value))
        self.escritos.add(s.attrib.get("visibleUniqueId", ""))
        return Result(True, where + aviso, before, str(value))

    # ------------------------------------------------------------------ enrutamiento
    def _label(self, e: ET.Element) -> str:
        chain, p = [], e
        while p is not None:
            if strip_ns(p.tag) in LABEL_TAGS and p.attrib.get("displayName") not in (None, "", "general"):
                chain.append(p.attrib["displayName"])
            p = self.parent.get(p)
        return " > ".join(reversed(chain))

    def signals(self) -> dict[str, ET.Element]:
        out = {}
        for e in self.root.iter():
            if strip_ns(e.tag) in ("Signal", "SubSignal", "Conversion"):
                out.setdefault(self._label(e), e)
        return out

    def clear_routes(self, kinds=("BI", "BO", "LED")) -> int:
        types = {IO_TYPES[k] for k in kinds}
        n = 0
        for e in list(self.root.iter()):
            for c in list(e):
                if strip_ns(c.tag) in ("SignalDestination", "SignalSource") and c.attrib.get("ioType") in types:
                    e.remove(c)
                    n += 1
        return n

    @staticmethod
    def _general(sig: ET.Element) -> ET.Element | None:
        return next((c for c in sig if strip_ns(c.tag) == "Conversion" and c.attrib.get("displayName") == "general"), None)

    def add_route(self, target: ET.Element, kind: str, channel: str, code: str) -> None:
        # Señales de protección (DOType ACD/ACT: Pickup, Operate) no aceptan rutas en la señal: DIGSI 5 exige
        # rutearlas en un componente ('general' o una fase). Si se pidió la señal, se usa su componente 'general'.
        if strip_ns(target.tag) in ("Signal", "SubSignal") and self._general(target) is not None:
            target = self._general(target)
        ns = target.tag[: target.tag.index("}") + 1] if target.tag.startswith("{") else ""
        tag = "SignalSource" if kind == "BI" else "SignalDestination"
        new = ET.Element(f"{ns}{tag}", {"internalName": channel, "ioType": IO_TYPES[kind], "value": code})
        # Después de propiedades y rutas existentes, antes de Conversion/SubSignal.
        pos = 0
        for i, c in enumerate(list(target)):
            if strip_ns(c.tag) in ("InputProperties", "CommandProperties", "InitializationProperties",
                                   "DeadbandProperties", "SignalDestination", "SignalSource"):
                pos = i + 1
        target.insert(pos, new)
        self.parent[new] = target

    def validar_rutas(self) -> list[str]:
        """Rutas BI/BO/LED que DIGSI 5 rechazaría: en una señal de protección (ACD/ACT, con componente 'general').
        Otras señales con componentes (p. ej. posición DPC) sí se rutean en la señal."""
        problemas = []
        for e in self.root.iter():
            if strip_ns(e.tag) not in ("Signal", "SubSignal") or self._general(e) is None:
                continue
            for c in e:
                if strip_ns(c.tag) in ("SignalDestination", "SignalSource") and c.attrib.get("ioType") in IO_TYPES.values():
                    problemas.append(f"{self._label(e)}: ruta {c.attrib.get('ioType')} {c.attrib.get('internalName')} "
                                     f"[{c.attrib.get('value')}] en la señal; debe ir en un componente (general/fase)")
        return problemas

    def to_bytes(self) -> bytes:
        return ET.tostring(self.root, encoding="unicode").encode("utf-8")


def fmt_num(x: float) -> str:
    return f"{x:.10g}" if math.isfinite(x) else "∞"
