"""Fidelidad de las estructuras incorporadas desde una exportación real distinta."""
from collections import Counter
from copy import deepcopy
from pathlib import Path

import pytest

from digsi_tools import digsi4_csv, funciones, migracion_dex
from digsi_tools.teax_writer import TeaxDoc


@pytest.fixture(scope="module")
def estructura():
    carpeta = Path(__file__).resolve().parents[1] / "trabajos/migraciones"
    base = carpeta / "724-PP-033-M_20261009-102659/entradas/Siprotec_7SK82.teax"
    entradas = carpeta / "721-PP-012-M_20261008-181627/entradas"
    if not base.is_file() or not (entradas / "721-PP-012M.csv").is_file() or not funciones.fuentes_biblioteca():
        pytest.skip("Requiere las exportaciones locales y la biblioteca 7SK82")
    s4 = digsi4_csv.load_csv_bytes((entradas / "721-PP-012M.csv").read_bytes())
    inicial = migracion_dex.migrar(s4, {}, base.read_bytes())
    fuentes = [("ref", (entradas / "Siprotec_721-PP-012-M.teax").read_bytes())] + funciones.fuentes_biblioteca()
    ampliada, agregadas, errores = funciones.completar_desde_necesidades(base.read_bytes(), fuentes, inicial.pasos)
    assert not errores
    assert any(a.tipo == "FNType_OFQP_A" for a in agregadas)
    return s4, base.read_bytes(), ampliada


def test_separacion_residual_monofasica_y_frecuencia_con_valores_distintos(estructura):
    s4, _, ampliada = estructura
    s4 = deepcopy(s4)
    for direccion, valor in {"1304": "0.31", "2706": "0.17", "1217": "6", "1218": "0.17",
                             "1219": "True RMS", "1303": "0.29", "1320": "True RMS",
                             "5412": "52.1", "5414": "12.34", "5424": "ON - overfrequency stage"}.items():
        s4.param(direccion).value = valor
    adversa = TeaxDoc(ampliada)
    for f in adversa.find_functions(r"^FNType_(3ph_overcurrent_3pol|Gnd_overcurrent)$"):
        for bloque, nombre, el in f.settings:
            if bloque in {"Definite-T 2", "Definite-T 3"} and (nombre.startswith("Effected by AR") or nombre == "Effect. by AR off/n.ready"):
                assert adversa.set_element(el, nombre, "yes").ok
    res = migracion_dex.migrar(s4, {}, adversa.to_bytes())
    assert not [p for p in res.pasos if p.estado not in {"aplicado", "no aplica"}]
    doc = TeaxDoc(res.teax)

    def valor(fn, bloque, nombre):
        el, _ = doc.find_setting(fn, bloque, nombre)
        assert el is not None
        return doc.current(el)

    residual = r"^FNType_Gnd_overcurrent$"
    monofasica = r"^FNType_Gnd_overcurrent_Bas$"
    fases = r"^FNType_3ph_overcurrent_3pol$"
    assert valor(residual, "General", "Measured value") == "IN (measured)"
    assert float(valor(residual, "Definite-T 1", "Threshold")) == pytest.approx(3.1)
    assert float(valor(monofasica, "Definite-T 1", "Threshold")) == pytest.approx(1.7)
    assert valor(residual, "Definite-T 1", "Mode") == "Off"  # 1301 global OFF
    assert valor(monofasica, "Definite-T 1", "Mode") == "On"  # 2701 ON
    assert float(valor(residual, "Definite-T 2", "Operate delay")) == .29
    assert valor(residual, "Definite-T 2", "Method of measurement") == "TrueRMS"
    assert valor(fases, "Definite-T 2", "Mode") == "Off"  # I>> infinito
    assert valor(fases, "Definite-T 3", "Mode") == "On"  # I>>> finito, global ON
    assert float(valor(fases, "Definite-T 3", "Threshold")) == 720
    assert float(valor(fases, "Definite-T 3", "Operate delay")) == .17
    assert valor(fases, "Definite-T 3", "Method of measurement") == "TrueRMS"
    assert valor("OFQP_A", "Stage 1", "Mode") == "On"
    assert float(valor("OFQP_A", "Stage 1", "Threshold")) == 52.1
    assert float(valor("OFQP_A", "Stage 1", "Operate delay")) == 12.34
    assert valor("UFQP", "Stage 4", "Mode") == "Off"
    for f in doc.find_functions(r"^FNType_(3ph_overcurrent_3pol|Gnd_overcurrent)$"):
        for bloque, nombre, el in f.settings:
            if bloque in {"Definite-T 2", "Definite-T 3"} and (nombre.startswith("Effected by AR") or nombre == "Effect. by AR off/n.ready"):
                assert doc.current(el) == "no"


def test_biblioteca_no_introduce_ids_duplicados_referencias_rotas_ni_rutas_fisicas(estructura):
    _, base, ampliada = estructura
    antes, despues = TeaxDoc(base), TeaxDoc(ampliada)
    for atributo in ("id", "visibleUniqueId"):
        contar = lambda d: Counter(e.get(atributo) for e in d.root.iter() if e.get(atributo))
        original, nuevo = contar(antes), contar(despues)
        assert not {k for k, n in nuevo.items() if n > 1 and n > original[k]}

    def rotas(d):
        ids = {e.get("id") for e in d.root.iter() if e.get("id")}
        return {(e.tag, k, v) for e in d.root.iter() for k, v in e.attrib.items()
                if k in {"targetId", "targetID", "fnRef", "fbRef", "fgRef"} and v not in ids}

    assert not rotas(despues) - rotas(antes)
    fisicas = lambda d: sum(e.get("ioType") in funciones.RUTAS_EXTERNAS
                           for e in d.root.iter() if e.tag.endswith(("SignalSource", "SignalDestination")))
    assert fisicas(despues) == fisicas(antes)
    ofqp = despues.find_functions("^FNType_OFQP_A$")
    assert len(ofqp) == 1 and despues.parent[ofqp[0].el].get("applicationLibItemName") == "FGType_Motor"
    assert ofqp[0].el.get("visibleUniqueId").startswith("1251.")


def test_sobrefrecuencia_no_se_reubica_sin_tension_en_motor(estructura):
    _, base, _ = estructura
    doc = TeaxDoc(base)
    for e in list(doc.root.iter()):
        if e.tag.endswith("MeasuringPointRef") and e.get("interface") == "IF_MUVoltage_3ph":
            doc.parent[e].remove(e)
    original = doc.to_bytes()
    resultado, agregadas, errores = funciones.agregar_funciones(
        original, funciones.fuentes_biblioteca(), ["FNType_OFQP_A"])
    assert errores and not agregadas
    assert resultado == original
