"""Prueba de aceptación: .teax generado frente a un .teax de referencia (migración hecha a mano).

Cada diferencia se clasifica:
  - "calculado por DIGSI": valores que DIGSI 5 recalcula al importar (no se migran)
  - "metadato de proyecto": nombres de proyecto/estación
  - "estructural": función/etapa/ajuste que no existe en la plantilla o en la referencia (acción manual en DIGSI 5)
  - "no explicada": la que hace fallar la prueba
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field

from .teax_model import DeviceModel
from .teax_report import classify, pair_functions

CALCULADOS = {"Ratio of clipping limit", "Sequence number device", "Num. binary inputs", "Num. binary outputs",
              "Size SMV chn. local", "Size SMV chn. sum"}
METADATOS = {"Station name"}
# Ajustes que dependen de una función que solo existe en uno de los archivos.
DEPENDIENTES = {"Flash memory total": "memoria del registrador lento (Slow-scan), que solo existe en uno de los archivos"}


@dataclass
class Item:
    area: str        # Ajustes | Funciones | Enrutamiento
    elemento: str
    generado: str
    referencia: str
    clase: str       # coincide | calculado por DIGSI | metadato de proyecto | estructural | justificada | no explicada
    detalle: str = ""


@dataclass
class Aceptacion:
    items: list[Item] = field(default_factory=list)
    ajustes_comparados: int = 0
    ajustes_iguales: int = 0

    @property
    def no_explicadas(self) -> list[Item]:
        return [i for i in self.items if i.clase == "no explicada"]

    @property
    def aprobada(self) -> bool:
        return (self.ajustes_comparados > 0
                and self.ajustes_iguales / self.ajustes_comparados >= 0.95
                and not self.no_explicadas
                and not any(i.clase in ("estructural", "no comparable") for i in self.items))

    def resumen(self) -> dict[str, int]:
        return dict(Counter(i.clase for i in self.items))


def _routes(m: DeviceModel) -> dict[str, set[str]]:
    d: dict[str, set[str]] = defaultdict(set)
    for r in m.routes:
        d[f"{r.kind} {r.channel}"].add(f"{r.signal} [{r.code}]")
    return d


def cargar_justificadas(path=None) -> list[tuple]:
    """Diferencias aceptadas frente a la referencia: [(regex sobre el elemento, motivo)].
    Archivo CSV 'patron;motivo' (por defecto convenciones/EESS_7SK82_motor_diferencias_justificadas.csv)."""
    import re
    from pathlib import Path
    p = Path(path) if path else Path(__file__).resolve().parent.parent / "convenciones" / \
        "EESS_7SK82_motor_diferencias_justificadas.csv"
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8-sig").splitlines()[1:]:
        if line.strip() and not line.startswith("#"):
            patron, _, motivo = line.partition(";")
            out.append((re.compile(patron.strip()), motivo.strip()))
    return out


def justificacion(elemento: str, justificadas: list[tuple]) -> str | None:
    return next((m for rx, m in justificadas if rx.search(elemento)), None)


def evaluar(gen: DeviceModel, ref: DeviceModel, justificadas: list[tuple] | None = None) -> Aceptacion:
    ac = Aceptacion()
    # Las excepciones EESS no son válidas para cualquier referencia.
    justificadas = [] if justificadas is None else justificadas
    lln0 = Counter()
    for p in pair_functions(gen, ref):
        name = (p.a or p.b).name
        if p.kind in ("solo A", "solo B"):
            ansi, desc, cat = classify(p.a or p.b)
            if cat in ("Medición",):
                continue
            ac.items.append(Item("Funciones", f"{name} ({p.any.fg})",
                                 "existe" if p.a else "no existe", "existe" if p.b else "no existe", "estructural",
                                 "agregar en DIGSI 5" if p.b else "eliminar o desactivar en DIGSI 5"))
            continue
        if p.kind == "variante":
            ac.items.append(Item("Funciones", name, p.a.name, p.b.name, "estructural",
                                 "variante de librería distinta: reemplazar en DIGSI 5 (los ajustes se migraron por nombre)"))
        elif p.kind == "movida":
            ac.items.append(Item("Funciones", name, p.a.fg, p.b.fg, "estructural", "cambiar de grupo funcional en DIGSI 5"))
        comunes = set(p.a.settings) & set(p.b.settings) if p.kind != "variante" else set()
        if p.kind != "variante":
            ac.ajustes_comparados += len(comunes)
            ac.ajustes_iguales += len(comunes) - len(p.diffs)
        for blk, sname, va, vb in p.diffs:
            elemento = f"{p.a.fg} > {p.a.name} > {blk} > {sname}"
            motivo = justificacion(elemento, justificadas)
            clase = ("calculado por DIGSI" if sname in CALCULADOS else
                     "metadato de proyecto" if sname in METADATOS else
                     "estructural" if sname in DEPENDIENTES else
                     "justificada" if motivo else "no explicada")
            ac.items.append(Item("Ajustes", elemento, va, vb, clase, motivo or DEPENDIENTES.get(sname, "")))
        for side, only in (("generado", p.only_a), ("referencia", p.only_b)):
            for blk, sets in only.items():
                if "LLN0" in blk:  # estructura de dispositivos lógicos IEC 61850
                    lln0[side] += 1
                    continue
                ac.items.append(Item("Ajustes", f"{p.any.name} > {blk or 'General'}", "" if side == "referencia" else
                                     f"{len(sets)} ajustes", "" if side == "generado" else f"{len(sets)} ajustes",
                                     "estructural", f"etapa/bloque solo en {side}"))

    if lln0:
        ac.items.append(Item("Funciones", "Nodos LLN0 (estructura IEC 61850)", f"{lln0['generado']} solo en generado",
                             f"{lln0['referencia']} solo en referencia", "estructural",
                             "los define DIGSI 5 según las funciones instanciadas"))
    rg, rr = _routes(gen), _routes(ref)
    for ch in sorted(set(rg) | set(rr)):
        a, b = rg.get(ch, set()), rr.get(ch, set())
        ac.items.append(Item("Enrutamiento", ch, "; ".join(sorted(a)) or "—", "; ".join(sorted(b)) or "—",
                             "coincide" if a == b else "no explicada"))
    return ac
