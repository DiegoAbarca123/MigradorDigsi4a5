"""Informe comparativo completo entre dos equipos SIPROTEC 5 (archivos TEA-X).

Todo el contenido sale de los archivos (generación determinística). Opcionalmente
se puede anteponer un resumen redactado por IA a partir de este mismo informe.
"""
from __future__ import annotations

import datetime as dt
import re
from collections import defaultdict
from dataclasses import dataclass, field

from .teax_diff import same_value
from .teax_model import DeviceModel, Function, Setting


# --------------------------------------------------------------------------- estructura del informe
@dataclass
class Table:
    headers: list[str]
    rows: list[list[str]]


@dataclass
class Section:
    title: str
    blocks: list[tuple[str, object]] = field(default_factory=list)

    def h3(self, t: str): self.blocks.append(("h3", t)); return self
    def p(self, t: str): self.blocks.append(("p", t)); return self
    def note(self, t: str): self.blocks.append(("note", t)); return self

    def ul(self, items: list[str]):
        if items:
            self.blocks.append(("ul", items))
        return self

    def table(self, headers: list[str], rows: list[list[str]]):
        if rows:
            self.blocks.append(("table", Table(headers, rows)))
        return self


@dataclass
class Report:
    title: str
    name_a: str
    name_b: str
    generated: str
    sections: list[Section] = field(default_factory=list)

    def add(self, title: str) -> Section:
        s = Section(title)
        self.sections.append(s)
        return s


# --------------------------------------------------------------------------- catálogo de funciones
CATALOG: list[tuple[str, str, str, str]] = [
    (r"dir_sens_GFP", "67Ns", "Falla a tierra direccional sensible", "Protección"),
    (r"1ph_overcurrent", "50N/51N", "Sobrecorriente monofásica / residual", "Protección"),
    (r"Gnd_overcurrent", "50N/51N", "Sobrecorriente de tierra", "Protección"),
    (r"[Dd]ir.*[Oo]vercurrent", "67/67N", "Sobrecorriente direccional", "Protección"),
    (r"3ph_overcurrent", "50/51", "Sobrecorriente de fases", "Protección"),
    (r"Undervoltage", "27", "Subtensión", "Protección"),
    (r"Overvoltage", "59", "Sobretensión", "Protección"),
    (r"UFQP", "81U", "Subfrecuencia", "Protección"),
    (r"OFQP", "81O", "Sobrefrecuencia", "Protección"),
    (r"FreqChgRte", "81R", "Tasa de cambio de frecuencia (ROCOF)", "Protección"),
    (r"TOLP", "49", "Sobrecarga térmica", "Protección"),
    (r"StartTimeSV", "48", "Supervisión de tiempo de arranque", "Protección"),
    (r"RestartInhibit", "66", "Bloqueo de rearranque", "Protección"),
    (r"TemperatureSup", "38/49 RTD", "Supervisión de temperatura (RTD)", "Protección"),
    (r"NegSeq|Unbalance", "46", "Desequilibrio / secuencia negativa", "Protección"),
    (r"CBF|BreakerFailure", "50BF", "Falla de interruptor", "Protección"),
    (r"External_Trip", "—", "Disparo externo", "Protección"),
    (r"Motor_Monitor", "—", "Supervisión de motor", "Supervisión"),
    (r"RTDbox", "—", "Unidad RTD externa", "Supervisión"),
    (r"GOOSE", "—", "Supervisión GOOSE", "Comunicación"),
    (r"RECORDER_DEF", "—", "Registrador de fallas", "Registro"),
    (r"RECORDER_FLEXIBLESLOW", "—", "Registrador lento (slow-scan)", "Registro"),
    (r"RecorderRouting", "—", "Enrutamiento al registrador", "Registro"),
    (r"MUCurrent_3ph", "—", "Punto de medida de corriente trifásico", "Medida"),
    (r"MUCurrent_1ph", "—", "Punto de medida de corriente monofásico", "Medida"),
    (r"MUVoltage_3ph", "—", "Punto de medida de tensión trifásico", "Medida"),
    (r"MUVoltage_1ph", "—", "Punto de medida de tensión monofásico", "Medida"),
    (r"OMV_|Energy", "—", "Valores de medida", "Medición"),
]
ANSI_RE = re.compile(r"^(\d{2}[A-Za-z]*(?:/\d{2}[A-Za-z]*)?)\s")
KEY_SETTINGS = ("Mode", "Threshold", "Operate delay", "Time dial", "Type of character. curve", "Characteristic curve",
                "Pickup delay", "Threshold V0>", "Threshold 3I0>", "Max.start.time,cold motor", "Max.str.time, warm motor",
                "Thermal time constant", "Cooling time constant", "K-factor")
CT_VT_KEYS = ("Rated primary current", "Rated secondary current", "Rated primary voltage", "Rated secondary voltage",
              "CT connection", "VT connection", "Current range", "Internal CT type", "Phase", "Inverted phases",
              "Rated normal current", "Rated voltage")
CODES = {"U": "no enclavado", "L": "enclavado", "H": "activo con tensión", "OH": "posición abierto (activo con tensión)",
         "CH": "posición cerrado (activo con tensión)", "X": "asignado"}


def classify(fn: Function) -> tuple[str, str, str]:
    """(ANSI, descripción, categoría)."""
    for rx, ansi, desc, cat in CATALOG:
        if re.search(rx, fn.type):
            m = ANSI_RE.match(fn.name)
            return (m.group(1) if m and ansi != "—" else ansi), desc, cat
    m = ANSI_RE.match(fn.name)
    if m:
        return m.group(1), fn.name, "Protección"
    if fn.type.startswith("FGType") or "#grupo" in fn.type:
        return "—", fn.name, "Grupo"
    return "—", fn.name, "Otros"


# --------------------------------------------------------------------------- emparejamiento
@dataclass
class Pair:
    a: Function | None
    b: Function | None
    kind: str  # "igual" | "movida" | "variante" | "solo A" | "solo B"
    diffs: list[tuple[str, str, str, str]] = field(default_factory=list)  # (etapa, ajuste, A, B) presentes en ambos
    only_a: dict[str, list[Setting]] = field(default_factory=dict)       # bloque -> ajustes que solo existen en A
    only_b: dict[str, list[Setting]] = field(default_factory=dict)

    @property
    def n_changes(self) -> int:
        return len(self.diffs) + len(self.only_a) + len(self.only_b)

    @property
    def any(self) -> Function:
        return self.a or self.b  # type: ignore[return-value]


def _inst(fn: Function) -> str:
    m = re.search(r"(\d+)\s*$", fn.name)
    return m.group(1) if m else ""


def pair_functions(ma: DeviceModel, mb: DeviceModel) -> list[Pair]:
    """Empareja funciones: 1) mismo tipo, instancia y grupo; 2) mismo tipo e instancia en otro grupo
    (movida); 3) misma función ANSI con otra variante de librería (p. ej. 50/51 OC-3ph-A1 vs -B1)."""
    pairs: list[Pair] = []
    rest_a, rest_b = list(ma.functions), list(mb.functions)
    stages = (
        ("igual", lambda f: (f.key, f.fg)),
        ("movida", lambda f: f.key),
        ("variante", lambda f: (classify(f)[0], _inst(f)) if classify(f)[0] != "—" else None),
    )
    for kind, keyf in stages:
        index: dict[object, list[Function]] = defaultdict(list)
        for fb in rest_b:
            k = keyf(fb)
            if k is not None:
                index[k].append(fb)
        still_a = []
        for fa in rest_a:
            k = keyf(fa)
            if k is not None and index.get(k):
                fb = index[k].pop(0)
                rest_b.remove(fb)
                pairs.append(Pair(fa, fb, kind))
            else:
                still_a.append(fa)
        rest_a = still_a
    pairs += [Pair(fa, None, "solo A") for fa in rest_a]
    pairs += [Pair(None, fb, "solo B") for fb in rest_b]
    for p in pairs:
        if p.a and p.b:
            p.diffs, p.only_a, p.only_b = setting_diffs(p.a, p.b, by_name=p.kind == "variante")
    return pairs


def setting_diffs(fa: Function, fb: Function, by_name: bool = False):
    """Devuelve (diferencias en ajustes comunes, ajustes solo en A por bloque, ajustes solo en B por bloque)."""
    key = (lambda s: (s.block, s.name)) if by_name else (lambda s: s.rel)
    # Por nombre: solo ajustes visibles (las copias ocultas comparten nombre) y el primero de cada nombre.
    pick = (lambda f: [s for s in f.settings.values() if s.visible]) if by_name else (lambda f: list(f.settings.values()))
    sa, sb = {}, {}
    for s in pick(fa):
        sa.setdefault(key(s), s)
    for s in pick(fb):
        sb.setdefault(key(s), s)
    diffs = []
    only_a: dict[str, list[Setting]] = defaultdict(list)
    only_b: dict[str, list[Setting]] = defaultdict(list)
    for k, x in sa.items():
        y = sb.get(k)
        if y is None:
            only_a[x.block].append(x)
        elif not all(same_value(x.values.get(g, ""), y.values.get(g, "")) for g in set(x.values) | set(y.values)):
            diffs.append((x.block, x.name, x.text(), y.text()))
    for k, y in sb.items():
        if k not in sa:
            only_b[y.block].append(y)
    return diffs, dict(only_a), dict(only_b)


# --------------------------------------------------------------------------- utilidades de texto
def fn_label(fn: Function | None) -> str:
    if fn is None:
        return "No existe"
    return f"{fn.name} (grupo {fn.fg})" if fn.fg and "#grupo" not in fn.type else fn.name


def stage_summary(fn: Function, limit: int = 8) -> list[str]:
    """Resumen de etapas: 'Definite-T 1: Mode=On, Threshold=0.1 A, Operate delay=0.1 s'."""
    by_block: dict[str, list[Setting]] = defaultdict(list)
    for s in fn.settings.values():
        by_block[s.block].append(s)
    out = []
    for block, sets in by_block.items():
        keys = [s for s in sets if s.name in KEY_SETTINGS or s.name.startswith("Threshold")]
        if not keys:
            continue
        mode = next((s for s in keys if s.name == "Mode"), None)
        if mode and mode.text().lower() == "off":
            out.append(f"{block or 'General'}: desactivada (Mode = Off)")
            continue
        uniq = list({s.name: s for s in reversed(keys)}.values())[::-1]
        out.append(f"{block or 'General'}: " + ", ".join(f"{s.name} = {s.text()}" for s in uniq[:6]))
    return out[:limit]


def _only_lines(p: Pair) -> list[str]:
    """Etapas o ajustes que existen en un solo archivo, agrupados por bloque."""
    out = []
    for side, only, fn, other in (("A", p.only_a, p.a, p.b), ("B", p.only_b, p.b, p.a)):
        for block, sets in only.items():
            label = block or "General"
            if block and block not in (other.blocks if other else []):
                keys = [s for s in sets if s.name in KEY_SETTINGS or s.name.startswith("Threshold")]
                uniq = list({s.name: s for s in reversed(keys)}.values())[::-1]
                det = ", ".join(f"{s.name} = {s.text()}" for s in uniq[:6])
                out.append(f"Etapa/bloque **{label}** solo en {side}" + (f": {det}" if det else f" ({len(sets)} ajustes)"))
            else:
                names = ", ".join(f"{s.name} = {s.text()}" for s in sets[:8]) + (" …" if len(sets) > 8 else "")
                out.append(f"Ajustes solo en {side} ({label}): {names}")
    return out


def _compress(labels: list[str]) -> list[str]:
    """'Point 1 > Pickup', 'Point 2 > Pickup'… -> 'Point 1–8 > Pickup'."""
    groups: dict[str, list[int]] = defaultdict(list)
    order: list[str] = []
    for lab in labels:
        ms = list(re.finditer(r"\b(\d+)(?= >)", lab))
        m = ms[-1] if ms else None  # el número más interno es el que varía (Point 1..8)
        pat = lab[:m.start()] + "{n}" + lab[m.end():] if m else lab
        if pat not in groups:
            order.append(pat)
        groups[pat].append(int(m.group(1)) if m else -1)
    out = []
    for pat in order:
        nums = sorted(n for n in groups[pat] if n >= 0)
        if "{n}" not in pat:
            out.append(pat)
        elif len(nums) == 1:
            out.append(pat.replace("{n}", str(nums[0])))
        else:
            rng = f"{nums[0]}–{nums[-1]}" if nums == list(range(nums[0], nums[-1] + 1)) else ", ".join(map(str, nums))
            out.append(pat.replace("{n}", rng))
    return out


def _same(a: str, b: str) -> str:
    return "=" if a == b else "≠"


# --------------------------------------------------------------------------- informe
def build_report(ma: DeviceModel, mb: DeviceModel, diff_counts: dict[str, int] | None = None) -> Report:
    A, B = ma.source, mb.source
    rep = Report("Informe comparativo de configuración SIPROTEC 5", A, B, dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
    pairs = pair_functions(ma, mb)
    prot = [p for p in pairs if classify(p.any)[2] in ("Protección", "Supervisión", "Registro", "Comunicación")]

    resumen = rep.add("Resumen ejecutivo")
    _context(rep, ma, mb)
    _communications(rep, ma, mb, pairs)
    _iec61850(rep, ma, mb)
    _versions(rep, ma, mb)
    _functions_table(rep, prot)
    _functions_detail(rep, prot)
    _functions_common(rep, prot)
    ctvt = _ct_vt(rep, ma, mb, pairs)
    _breaker(rep, pairs)
    _user_logic(rep, ma, mb, pairs)
    io = _io_matrix(rep, ma, mb)
    _recording(rep, pairs)
    _hmi_security(rep, ma, mb, pairs)
    _annex(rep, diff_counts)
    _executive(resumen, ma, mb, pairs, ctvt, io)
    return rep


def _executive(sec: Section, ma, mb, pairs: list[Pair], ctvt: list[str], io: dict[str, int]) -> None:
    A, B = ma.source, mb.source
    sec.p(f"**A:** {A} — equipo *{ma.info.get('Equipo')}*, proyecto *{ma.info.get('Proyecto')}*.  \n"
          f"**B:** {B} — equipo *{mb.info.get('Equipo')}*, proyecto *{mb.info.get('Proyecto')}*.")
    items = []
    prot = [p for p in pairs if classify(p.any)[2] == "Protección"]
    solo_a = [fn_label(p.a) for p in prot if p.kind == "solo A"]
    solo_b = [fn_label(p.b) for p in prot if p.kind == "solo B"]
    if solo_a:
        items.append(f"Funciones de protección **solo en A**: {', '.join(solo_a)}.")
    if solo_b:
        items.append(f"Funciones de protección **solo en B**: {', '.join(solo_b)}.")
    for p in prot:
        if p.kind == "variante":
            items.append(f"{classify(p.a)[1]} ({classify(p.a)[0]}): variante distinta — A usa *{p.a.name}*, B usa *{p.b.name}*.")
        elif p.kind == "movida":
            items.append(f"{p.a.name}: cambia de grupo funcional (A: {p.a.fg} → B: {p.b.fg}).")
    changed = [p for p in prot if p.a and p.b and p.n_changes]
    if changed:
        items.append(f"{sum(len(p.diffs) for p in changed)} ajustes distintos en {len(changed)} funciones de protección comunes: "
                     + ", ".join(p.a.name for p in changed[:8]) + (" …" if len(changed) > 8 else "") + ".")
    if ctvt:
        items.append("Transformadores de medida: " + "; ".join(ctvt[:6]) + ("; …" if len(ctvt) > 6 else "") + ".")
    pa = {p.position: p for p in ma.ports}
    for port in mb.ports:
        other = pa.get(port.position)
        if other and sorted(_proto_names(other)) != sorted(_proto_names(port)):
            items.append(f"Puerto {port.name}: protocolos A = {', '.join(_proto_names(other)) or 'ninguno'}; "
                         f"B = {', '.join(_proto_names(port)) or 'ninguno'}.")
    if any(io.values()):
        items.append("Matriz de E/S: canales con asignación distinta — " +
                     ", ".join(f"{k}: {v}" for k, v in io.items() if v) + ".")
    if ma.iec61850.get("Elementos ocultos en IEC 61850") != mb.iec61850.get("Elementos ocultos en IEC 61850"):
        items.append(f"Ingeniería IEC 61850: elementos ocultos A = {ma.iec61850.get('Elementos ocultos en IEC 61850')}, "
                     f"B = {mb.iec61850.get('Elementos ocultos en IEC 61850')}.")
    sec.ul(items or ["No se encontraron diferencias relevantes."])


def _row_table(sec: Section, da: dict[str, str], db: dict[str, str]) -> None:
    keys = list(da) + [k for k in db if k not in da]
    sec.table(["Campo", "A", "B", ""], [[k, da.get(k, "—") or "—", db.get(k, "—") or "—",
                                         _same(da.get(k, ""), db.get(k, ""))] for k in keys])


def _context(rep: Report, ma, mb) -> None:
    sec = rep.add("Contexto de proyecto e ingeniería")
    _row_table(sec, ma.info, mb.info)
    for m, lab in ((ma, "A"), (mb, "B")):
        if m.folders:
            uniq = list(dict.fromkeys(m.folders))
            sec.p(f"Jerarquía de carpetas de hardware en {lab}: {len(m.folders)} nodos "
                  f"({', '.join(uniq[:15])}{' …' if len(uniq) > 15 else ''}).")
        else:
            sec.p(f"{lab} no incluye jerarquía de carpetas de hardware (exportación individual del equipo).")
    sec2 = rep.add("Hardware")
    _row_table(sec2, ma.hardware, mb.hardware)


def _proto_names(port) -> list[str]:
    return [p.split(" (")[0] for p in port.protocols]


def _communications(rep: Report, ma, mb, pairs: list[Pair]) -> None:
    sec = rep.add("Comunicaciones")
    pa, pb = {p.position: p for p in ma.ports}, {p.position: p for p in mb.ports}
    rows = []
    for pos in list(pa) + [x for x in pb if x not in pa]:
        x, y = pa.get(pos), pb.get(pos)
        fmt = lambda p: ("<br>".join(p.access + [f"Protocolo: {q}" for q in p.protocols]) or "sin protocolos") if p else "No existe"
        rows.append([(x or y).name, fmt(x), fmt(y), _same(fmt(x), fmt(y))])
    sec.table(["Módulo / puerto", "A", "B", ""], rows)
    com = [p for p in pairs if p.any.fg_type == "FGType_ComModule" and p.n_changes]
    if com:
        sec.h3("Ajustes de comunicación distintos")
        sec.table(["Módulo", "Bloque", "Ajuste", "A", "B"],
                  [[p.any.fg, blk, name, va, vb] for p in com for blk, name, va, vb in p.diffs])
        sec.ul([f"{p.any.fg}: {x}" for p in com for x in _only_lines(p)])


def _iec61850(rep: Report, ma, mb) -> None:
    sec = rep.add("Ingeniería de datos IEC 61850")
    _row_table(sec, ma.iec61850, mb.iec61850)
    notes = []
    for m, lab in ((ma, "A"), (mb, "B")):
        hidden = int(m.iec61850.get("Elementos ocultos en IEC 61850", "0") or 0)
        if hidden == 0:
            notes.append(f"{lab}: configuración abierta/por defecto — todos los elementos son visibles en IEC 61850.")
        else:
            notes.append(f"{lab}: ingeniería de datos optimizada — {hidden} elementos ocultos al cliente IEC 61850 "
                         f"(ocultar ajustes: {m.iec61850.get('Ocultar ajustes (hideSettings)')}).")
    sec.ul(notes)


def _versions(rep: Report, ma, mb) -> None:
    sec = rep.add("Versiones de librería y herramienta")
    _row_table(sec, ma.versions, mb.versions)
    ext = lambda m: ", ".join(f"{t} ({fn})" for t, fn, _ in m.extensions) or "ninguna"
    sec.table(["Archivos embebidos", "A", "B", ""], [["Extensiones", ext(ma), ext(mb), _same(ext(ma), ext(mb))]])


STATUS = {"igual": "Presente en ambos", "movida": "Cambia de grupo", "variante": "Variante distinta",
          "solo A": "Solo en A", "solo B": "Solo en B"}


def _functions_table(rep: Report, prot: list[Pair]) -> None:
    sec = rep.add("Resumen comparativo de funciones")
    rows = []
    for p in sorted(prot, key=lambda p: (classify(p.any)[2], classify(p.any)[0], p.any.name)):
        ansi, desc, cat = classify(p.any)
        estado = STATUS[p.kind] + (f" · {len(p.diffs)} ajustes distintos" if p.diffs else "") + \
            (" · etapas/ajustes en un solo archivo" if (p.only_a or p.only_b) else "")
        rows.append([f"{ansi} — {desc}" if ansi != "—" else desc, cat, fn_label(p.a), fn_label(p.b), estado])
    sec.table(["Función", "Tipo", "A", "B", "Estado"], rows)


def _functions_detail(rep: Report, prot: list[Pair]) -> None:
    sec = rep.add("Diferencias funcionales detalladas")
    any_ = False
    for p in sorted(prot, key=lambda p: (["solo A", "solo B", "variante", "movida", "igual"].index(p.kind), p.any.name)):
        if p.kind == "igual" and not p.n_changes:
            continue
        ansi, desc, _ = classify(p.any)
        any_ = True
        sec.h3(f"{ansi} — {desc}" if ansi != "—" else desc)
        if p.kind in ("solo A", "solo B"):
            fn = p.a or p.b
            other = "B" if p.kind == "solo A" else "A"
            sec.p(f"Existe solo en **{p.kind[-1]}**: *{fn.name}* en el grupo *{fn.fg}*. No existe en {other}.")
            sec.ul(stage_summary(fn))
            continue
        if p.kind == "variante":
            sec.p(f"A usa *{p.a.name}* ({p.a.type}) en *{p.a.fg}*; B usa *{p.b.name}* ({p.b.type}) en *{p.b.fg}*.")
        elif p.kind == "movida":
            sec.p(f"*{p.a.name}* está en el grupo *{p.a.fg}* en A y en *{p.b.fg}* en B.")
        if p.diffs:
            sec.table(["Etapa / bloque", "Ajuste", "A", "B"], [list(d) for d in p.diffs[:60]])
            if len(p.diffs) > 60:
                sec.note(f"… y {len(p.diffs) - 60} ajustes más (ver Excel).")
        sec.ul(_only_lines(p))
    if not any_:
        sec.p("Las funciones de protección presentes en ambos archivos tienen los mismos ajustes.")


def _functions_common(rep: Report, prot: list[Pair]) -> None:
    sec = rep.add("Funciones comunes a ambos equipos")
    items = []
    for p in prot:
        if not (p.a and p.b) or classify(p.a)[2] != "Protección":
            continue
        ansi, desc, _ = classify(p.a)
        estado = "ajustes idénticos" if not p.n_changes else f"{len(p.diffs)} ajustes distintos (ver detalle)"
        summ = "; ".join(stage_summary(p.a, limit=4))
        items.append(f"**{ansi} {desc}** ({p.a.name}) — {estado}. {('Ajustes en A: ' + summ) if summ else ''}")
    sec.ul(items or ["No hay funciones de protección comunes."])


def _ct_vt(rep: Report, ma, mb, pairs: list[Pair]) -> list[str]:
    sec = rep.add("Transformadores de medida (TC / TP)")
    mpa = {m.function: m for m in ma.meas_points}
    mpb = {m.function: m for m in mb.meas_points}
    fmt = lambda m: (f"{m.connection}: " + ", ".join(f"{c} ({t})" for c, t, _ in m.sources)) if m else "No existe"
    sec.table(["Punto de medida", "A (conexión y bornes)", "B (conexión y bornes)", ""],
              [[k, fmt(mpa.get(k)), fmt(mpb.get(k)), _same(fmt(mpa.get(k)), fmt(mpb.get(k)))]
               for k in list(mpa) + [k for k in mpb if k not in mpa]])
    resumen = []
    for p in pairs:
        if not p.any.type.startswith(("FNType_MUCurrent", "FNType_MUVoltage")):
            continue
        if p.a is None or p.b is None:
            resumen.append(f"{p.any.name} solo en {'A' if p.a else 'B'}")
            continue
        keys = {(s.block, s.name): s for s in p.a.settings.values() if s.name in CT_VT_KEYS}
        keysb = {(s.block, s.name): s for s in p.b.settings.values() if s.name in CT_VT_KEYS}
        rows = []
        for k in list(keys) + [k for k in keysb if k not in keys]:
            va = keys[k].text() if k in keys else "—"
            vb = keysb[k].text() if k in keysb else "—"
            rows.append([k[0], k[1], va, vb, _same(va, vb)])
            if va != vb and k[1] in ("Rated primary current", "Rated secondary current", "Rated primary voltage",
                                    "Rated secondary voltage", "CT connection", "VT connection"):
                resumen.append(f"{p.a.name} / {k[0]} / {k[1]}: {va} → {vb}")
        extra = [d for d in p.diffs if d[1] not in CT_VT_KEYS]
        sec.h3(p.a.name)
        sec.table(["Bloque", "Ajuste", "A", "B", ""], rows)
        if extra:
            sec.p("Otros ajustes distintos:")
            sec.table(["Bloque", "Ajuste", "A", "B"], [list(d) for d in extra[:30]])
    return resumen


def _breaker(rep: Report, pairs: list[Pair]) -> None:
    cb = [p for p in pairs if p.any.fg_type.startswith("FGType_Breaker")]
    if not cb:
        return
    sec = rep.add("Interruptor de potencia")
    rows = [[p.any.fg, blk, name, va, vb] for p in cb for blk, name, va, vb in p.diffs]
    extra = [x for p in cb for x in _only_lines(p)]
    if rows:
        sec.table(["Grupo", "Bloque", "Ajuste", "A", "B"], rows)
    sec.ul(extra)
    if not rows and not extra:
        sec.p("Sin diferencias en los ajustes del interruptor.")


def _user_logic(rep: Report, ma, mb, pairs: list[Pair]) -> None:
    sec = rep.add("Lógica de usuario (grupos definidos por el usuario y CFC)")
    for m, lab in ((ma, "A"), (mb, "B")):
        ud = [f for f in m.functions if f.fg_type == "FGType_UserDef"]
        if not ud:
            sec.p(f"**{lab}:** no tiene grupos de función definidos por el usuario.")
            continue
        sec.h3(f"{lab}: {', '.join(sorted({f.fg for f in ud}))}")
        by_block = defaultdict(list)
        for f in ud:
            for blk, sig in f.signals:
                by_block[blk or f.name].append(sig)
        sec.ul([f"**{blk}**: {', '.join(sigs)}" for blk, sigs in by_block.items()])
    ca, cb = set(ma.cfc_charts), set(mb.cfc_charts)
    clean = lambda c: re.sub(r"^CHART_", "", c)
    sec.table(["Planos CFC", "A", "B"], [
        ["Cantidad", str(len(ca)), str(len(cb))],
        ["Solo en este archivo", ", ".join(clean(c) for c in sorted(ca - cb)) or "—", ", ".join(clean(c) for c in sorted(cb - ca)) or "—"],
        ["En ambos", ", ".join(clean(c) for c in sorted(ca & cb)) or "—", ""],
    ])


def _routes_table(ma, mb, kind: str) -> tuple[list[list[str]], int]:
    def group(m):
        d = defaultdict(list)
        for r in m.routes:
            if r.kind == kind:
                d[r.channel].append(f"{r.signal} [{r.code}]")
        return d
    ga, gb = group(ma), group(mb)

    def sort_key(ch):
        return [int(x) if x.isdigit() else x for x in re.split(r"[.]", ch)]
    rows, ndiff = [], 0
    for ch in sorted(set(ga) | set(gb), key=sort_key):
        a, b = sorted(ga.get(ch, [])), sorted(gb.get(ch, []))
        same = a == b
        ndiff += not same
        rows.append([f"{kind} {ch}", "<br>".join(_compress(a)) or "—", "<br>".join(_compress(b)) or "—", "=" if same else "≠"])
    return rows, ndiff


def _io_matrix(rep: Report, ma, mb) -> dict[str, int]:
    sec = rep.add("Matriz de entradas y salidas binarias")
    counts = {}
    for kind, title in (("BI", "Entradas binarias"), ("BO", "Salidas binarias")):
        rows, n = _routes_table(ma, mb, kind)
        counts[kind] = n
        sec.h3(title)
        sec.table(["Canal", "A", "B", ""], rows) if rows else sec.p("Sin asignaciones.")
    sec.note("Códigos DIGSI: " + "; ".join(f"{k} = {v}" for k, v in CODES.items()) + ". Otros códigos se muestran tal cual.")
    sec2 = rep.add("LEDs y teclas de función")
    for kind, title in (("LED", "LEDs"), ("Tecla F", "Teclas de función")):
        rows, n = _routes_table(ma, mb, kind)
        counts[kind] = n
        sec2.h3(title)
        sec2.table(["Canal", "A", "B", ""], rows) if rows else sec2.p("Sin asignaciones.")
    return counts


def _recording(rep: Report, pairs: list[Pair]) -> None:
    rec = [p for p in pairs if p.any.fg_type == "FGType_Recording"]
    if not rec:
        return
    sec = rep.add("Registro de perturbaciones (COMTRADE)")
    sec.ul([f"{p.any.name}: {STATUS[p.kind]}" for p in rec])
    for p in rec:
        if p.kind in ("solo A", "solo B"):
            fn = p.a or p.b
            sec.h3(f"{fn.name} (solo en {p.kind[-1]})")
            sec.table(["Bloque", "Ajuste", "Valor"], [[s.block, s.name, s.text()] for s in fn.settings.values()])
        elif p.n_changes:
            sec.h3(f"{p.any.name}: ajustes distintos")
            sec.table(["Bloque", "Ajuste", "A", "B"], [list(d) for d in p.diffs])
            sec.ul(_only_lines(p))


def _hmi_security(rep: Report, ma, mb, pairs: list[Pair]) -> None:
    sec = rep.add("Pantalla (HMI) y seguridad")
    pa, pb = ma.display_pages, mb.display_pages
    sec.table(["Páginas de display", "A", "B"], [
        ["Páginas", ", ".join(pa) or "—", ", ".join(pb) or "—"],
        ["Solo en este archivo", ", ".join(x for x in pa if x not in pb) or "—", ", ".join(x for x in pb if x not in pa) or "—"],
    ])
    secp = [p for p in pairs if p.any.fg_type == "FGType_Security"]
    if secp:
        blocks = lambda f: ", ".join(dict.fromkeys(f.blocks)) if f else "No existe"
        sec.h3("Funciones de seguridad")
        sec.table(["Función", "A (bloques)", "B (bloques)", ""],
                  [[p.any.name, blocks(p.a), blocks(p.b), _same(blocks(p.a), blocks(p.b))] for p in secp])
        diffs = [[p.any.name, *d] for p in secp for d in p.diffs]
        if diffs:
            sec.table(["Función", "Bloque", "Ajuste", "A", "B"], diffs)


def _annex(rep: Report, diff_counts: dict[str, int] | None) -> None:
    sec = rep.add("Anexo: tabla detallada de diferencias")
    sec.p("La tabla completa (cada atributo distinto, con su ruta técnica) se entrega en el Excel adjunto, "
          "con hojas por categoría y una hoja separada de metadatos de versión/plantilla.")
    if diff_counts:
        sec.table(["Categoría", "Diferencias de configuración"], [[k, str(v)] for k, v in diff_counts.items()])
