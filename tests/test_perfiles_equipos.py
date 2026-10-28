from copy import deepcopy
from pathlib import Path

import pytest

from digsi_tools import digsi4_csv, migracion_dex
from digsi_tools.teax_writer import TeaxDoc

ROOT = Path(__file__).resolve().parents[1] / "ejemplos" / "Resto de equipos"


def caso(tipo):
    carpeta = ROOT / tipo
    archivos = list(carpeta.glob("*.csv")), list(carpeta.glob("*.teax"))
    if any(len(x) != 1 for x in archivos):
        pytest.skip("Faltan las entradas locales de " + tipo)
    return digsi4_csv.load_csv_bytes(archivos[0][0].read_bytes()), archivos[1][0].read_bytes()


def valor(doc, fn, bloque, nombre):
    el, detalle = doc.find_setting(fn, bloque, nombre)
    assert el is not None, detalle
    return doc.current(el)


def test_7sj64_seleccion_perfil_y_umbral_con_origen_distinto():
    s4, base = caso("7SJ85")
    assert s4.device == ""  # el CSV solo contiene el fragmento TAG)
    s4 = deepcopy(s4)
    s4.param("1204").value = "27"
    res = migracion_dex.migrar(s4, {}, base)
    doc = TeaxDoc(res.teax)
    fn = r"^FNType_3ph_overcurrent_3pol_Bas$"
    assert res.perfil == "7SJ64→7SJ85"
    assert float(valor(doc, fn, "Definite-T 1", "Threshold")) == 27
    assert valor(doc, fn, "Definite-T 1", "Mode") == "On"
    assert any("fallo de interruptor" in p for p in res.pendientes)
    s4.param("1201").value = "OFF"
    doc = TeaxDoc(migracion_dex.migrar(s4, {}, base).teax)
    assert valor(doc, fn, "Definite-T 1", "Mode") == "Off"
    assert valor(doc, fn, "Inverse-T 1", "Mode") == "Off"


def test_7sj80_no_activa_tierra_sin_conexion_demostrada():
    s4, base = caso("7SX800")
    res = migracion_dex.migrar(s4, {}, base)
    doc = TeaxDoc(res.teax)
    assert res.perfil == "7SJ80→7SX80"
    assert valor(doc, "FGType_PowerSystem#grupo", "General", "Phase sequence") == "ACB"
    assert valor(doc, "3ph_overcurrent", "Definite-T 1", "Mode") == "Off"
    assert float(valor(doc, "3ph_overcurrent", "Inverse-T 1", "Threshold")) == pytest.approx(5.03)
    assert valor(doc, "RECORDER_DEF", "Control", "Storage") == "Store without release"
    s4.param("1304").value = "2"
    res = migracion_dex.migrar(s4, {}, base)
    assert any(p.origen == "1304" and p.estado == "omitido" for p in res.pasos)
    assert valor(TeaxDoc(res.teax), "Gnd_overcurrent", "Definite-T 1", "Mode") == "Off"


def test_7ut63_lados_no_se_mezclan_y_off_global_domina_diferencial():
    s4, base = caso("7UT86")
    s4.param("0311").value = "115"
    s4.param("0321").value = "4.16"
    s4.param("0512").value = "120"
    s4.param("0522").value = "2400"
    res = migracion_dex.migrar(s4, {}, base)
    doc = TeaxDoc(res.teax)
    assert res.perfil == "7UT63→7UT86"
    for lado, esperado in (("1", 115000), ("2", 4160)):
        fn = rf"^FGType_PowerTransformerSide#grupo$@@^Transformer side {lado}$"
        assert float(valor(doc, fn, "General", "Rated voltage")) == esperado
    for punto, esperado in (("1", 120), ("2", 2400)):
        fn = rf"^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph {punto}$"
        assert float(valor(doc, fn, "CT 3-phase", "Rated primary current")) == esperado
    assert valor(doc, "TransformerDiff", "I-DIFF", "Mode") == "Off"
    assert valor(doc, "TransformerDiff", "I-DIFF fast", "Mode") == "Off"
    s4.param("1201").value = "ON"
    res = migracion_dex.migrar(s4, {}, base)
    assert any(p.origen == "estado:0112&1201" and p.estado == "omitido" for p in res.pasos)


def test_rechaza_plantilla_de_otra_familia_y_selector_ambiguo():
    s4, _ = caso("7UT86")
    _, otra = caso("7SJ85")
    with pytest.raises(migracion_dex.EntradaNoCompatible, match="7UT86"):
        migracion_dex.migrar(s4, {}, otra)
    _, base = caso("7UT86")
    doc = TeaxDoc(base)
    fn = r"^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph [12]$"
    el, detalle = doc.find_setting(fn, "CT 3-phase", "Rated primary current")
    assert el is None and "ambiguo" in detalle


def test_perfiles_nuevos_rechazan_primarios_y_convenciones_motor(monkeypatch):
    s4, base = caso("7SJ85")
    with pytest.raises(migracion_dex.EntradaNoCompatible, match="convenciones EESS"):
        migracion_dex.migrar(s4, {}, base, convenciones=migracion_dex.CONV)
    monkeypatch.setattr(TeaxDoc, "modo_valores", lambda self: ("primario", "prueba"))
    with pytest.raises(migracion_dex.ModoValoresDesconocido, match="secundarios"):
        migracion_dex.migrar(s4, {}, base)


def test_nuevas_reglas_escriben_valores_de_origen_y_conservan_lados():
    s4, base = caso("7SJ85")
    s4.param("7005").value = "0.35"
    s4.param("7006").value = "0.75"
    s4.param("1304").value = "4"
    res = migracion_dex.migrar(s4, {}, base)
    doc = TeaxDoc(res.teax)
    assert float(valor(doc, "FGType_Breaker_3pol#grupo", "50BF Ad.CBF 1", "Delay T2 for 3-pole trip")) == pytest.approx(.35)
    assert float(valor(doc, "FGType_Breaker_3pol#grupo", "50BF Ad.CBF 1", "Threshold phase current")) == pytest.approx(.75)
    assert float(valor(doc, "Gnd_overcurrent_Bas", "Definite-T 1", "Threshold")) != 4
    assert any("3I0 calculado" in p for p in res.pendientes)
    s4.param("7001").value = "OFF"
    doc = TeaxDoc(migracion_dex.migrar(s4, {}, base).teax)
    assert valor(doc, "FGType_Breaker_3pol#grupo", "50BF Ad.CBF 1", "Mode") == "Off"

    s4, base = caso("7SX800")
    s4.param("4203").value = "60"
    s4.param("8104").value = "1.25"
    doc = TeaxDoc(migracion_dex.migrar(s4, {}, base).teax)
    assert float(valor(doc, "TOLP_3ph_Adv", "49 Th.overl. 1", "Thermal time constant")) == 3600
    assert float(valor(doc, "MUCurrent_3ph", "Supv. balan. I", "Release threshold")) == pytest.approx(1.25)

    s4, base = caso("7UT86")
    s4.param("1271").value = "20"
    s4.param("1221").value = "0.4"
    s4.param("1231").value = "12"
    s4.param("8111").value = "0.75"
    s4.param("8121").value = "1.25"
    doc = TeaxDoc(migracion_dex.migrar(s4, {}, base).teax)
    assert float(valor(doc, "TransformerDiff", "I-DIFF", "2nd harmonic content")) == pytest.approx(.2)
    assert float(valor(doc, "TransformerDiff", "I-DIFF", "Threshold")) == pytest.approx(.4)
    assert float(valor(doc, "TransformerDiff", "I-DIFF fast", "Threshold")) == pytest.approx(12)
    assert float(valor(doc, "TransformerDiff", "I-DIFF", "Crossblock. time 2nd har.")) == pytest.approx(.06)
    for punto, esperado in ((1, .75), (2, 1.25)):
        fn = rf"^FNType_MUCurrent_3ph$@@^Power system$@@^Meas.point I-3ph {punto}$"
        assert float(valor(doc, fn, "Supv. balan. I", "Release threshold")) == pytest.approx(esperado)


def test_ciclos_sin_redondeo_y_frecuencia_como_dependencia():
    from digsi_tools.cobertura_origen import construir
    from digsi_tools.reporte_pendientes import _origenes_mapeados
    assert migracion_dex.aplicar_regla("ciclos_a_s_cent", "3 | 50") == "0.06"
    assert migracion_dex.aplicar_regla("ciclos_a_s_cent", "3 | 60") == "0.05"
    assert migracion_dex.aplicar_regla("ciclos_a_s_cent", "1 | 60") is None
    assert migracion_dex.aplicar_regla("ciclos_a_s_cent", "3 | 0") is None
    s4, base = caso("7UT86")
    res = migracion_dex.migrar(s4, {}, base)
    tabla = construir(s4, res)["Parámetros de origen"].set_index("dirección")
    assert tabla.loc["1272A", "estado"] == "Escrito mediante reglas"
    assert tabla.loc["0270", "estado"] != "Escrito mediante reglas"
    assert "270" not in _origenes_mapeados(mapping=Path(res.archivo_mapeo))


def test_7sj64_valores_medios_con_subperiodos_y_suma_no_conectada():
    from digsi_tools.cobertura_origen import construir
    s4, base = caso("7SJ85")
    res = migracion_dex.migrar(s4, {}, base)
    doc = TeaxDoc(res.teax)
    assert float(valor(doc, "AppType_SP11#aplicacion", "General", "Average calc. interval")) == 15
    assert valor(doc, "AppType_SP11#aplicacion", "General", "Average update interval") == "5 min"
    assert valor(doc, "AppType_SP11#aplicacion", "General", "Average synchroniz. time") == "hh:30"
    assert valor(doc, "MUCurrent_3ph", "Supv. sum I", "Mode") == "Off"
    assert valor(doc, "AppType_SP11#aplicacion", "General", "Min/Max cyclic reset") == "yes"
    s4.param("8312").value = "120"
    s4.param("8313").value = "3"
    s4.param("8314").value = "2"
    doc = TeaxDoc(migracion_dex.migrar(s4, {}, base).teax)
    assert float(valor(doc, "AppType_SP11#aplicacion", "General", "Min/Max reset minute")) == 120
    assert float(valor(doc, "AppType_SP11#aplicacion", "General", "Min/Max reset each")) == 3
    assert float(valor(doc, "AppType_SP11#aplicacion", "General", "Min/Max days until start")) == 2
    cobertura = construir(s4, res)["Parámetros de origen"].set_index("dirección")
    assert cobertura.loc["8301", "estado"] == "Escrito mediante reglas"
    assert migracion_dex.aplicar_regla("demanda_paso_raw", "15 Min per., 2 Subs") is None
    assert migracion_dex.aplicar_regla("demanda_paso_raw", "15 Min per., 3 Subs") == "5 min"
    s4.param("8301").raw = "15 Min per., 2 Subs"
    res = migracion_dex.migrar(s4, {}, base)
    assert all(p.estado == "omitido" for p in res.pasos if p.origen == "texto:8301")
