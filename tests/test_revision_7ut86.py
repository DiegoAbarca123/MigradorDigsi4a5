from copy import deepcopy
from pathlib import Path

import pytest

from digsi_tools import digsi4_csv, migracion_dex
from digsi_tools.teax_writer import TeaxDoc

ROOT = Path(__file__).resolve().parents[1] / 'ejemplos/Resto de equipos/7UT86'


def caso():
    archivos = list(ROOT.glob('*.csv')), list(ROOT.glob('*.teax'))
    if any(len(x) != 1 for x in archivos):
        pytest.skip('Faltan entradas 7UT86')
    return digsi4_csv.load_csv_bytes(archivos[0][0].read_bytes()), archivos[1][0].read_bytes()


def leer(doc, fn, bloque, nombre):
    el, detalle = doc.find_setting(fn, bloque, nombre)
    assert el is not None, detalle
    return doc.current(el)


def test_tierra_ix1_escribe_ajustes_latentes_sin_inferir_activacion():
    s4, base = caso()
    s4.param('2413').value = '1.75'
    s4.param('2414').value = '0.4'
    s4.param('2412').value = '0.5'
    res = migracion_dex.migrar(s4, {}, base)
    doc = TeaxDoc(res.teax)
    fn = r'^FNType_1ph_overcurrent$@@^Transform\. neut\.p 1$'
    assert float(leer(doc, fn, 'Definite-T 1', 'Threshold')) == pytest.approx(1.75)
    assert float(leer(doc, fn, 'Definite-T 1', 'Operate delay')) == pytest.approx(.4)
    assert float(leer(doc, fn, 'Definite-T 2', 'Operate delay')) == pytest.approx(.5)
    assert leer(doc, fn, 'Definite-T 2', 'Mode') == 'Off'
    assert leer(doc, fn, 'Inverse-T 1', 'Mode') == 'Off'
    assert any('IX1' in x and 'cableado' in x for x in res.pendientes)
    assert not any(p.origen == '2401' and p.estado == 'aplicado' for p in res.pasos)


def test_rechaza_otro_origen_o_lado_y_punto_neutro_distinto():
    s4, base = caso()
    incorrecto = deepcopy(s4)
    incorrecto.param('0424').value = 'Measuring location 1'
    res = migracion_dex.migrar(incorrecto, {}, base)
    assert any(p.origen == '2413' and p.estado == 'error' for p in res.pasos)
    assert any(p.origen == '0712' and p.estado == 'error' for p in res.pasos)
    distinto = deepcopy(s4)
    distinto.param('0420').value = 'Measuring location 1'
    res = migracion_dex.migrar(distinto, {}, base)
    assert any(p.origen == '2021' and p.estado == 'error' for p in res.pasos)
    doc = TeaxDoc(base)
    el, _ = doc.find_setting('FGType_PowerTransformerStarpoint#grupo', 'General', 'M I-1ph uses MeasP with ID')
    assert doc.set_element(el, 'ID', '3').ok
    res = migracion_dex.migrar(s4, {}, doc.to_bytes())
    assert any(p.origen == '2413' and p.estado == 'error' for p in res.pasos)


def test_termica_solo_se_apaga_si_ambas_capacidades_estan_deshabilitadas():
    s4, base = caso()
    doc = TeaxDoc(base)
    fn = r'^FNType_TOLP_3ph_Adv$@@^Transformer side 1$'
    assert doc.set_setting(fn, '49 Th.overl. 1', 'Mode', 'On').ok
    res = migracion_dex.migrar(s4, {}, doc.to_bytes())
    assert leer(TeaxDoc(res.teax), fn, '49 Th.overl. 1', 'Mode') == 'Off'
    s4.param('0144').value = 'Enabled'
    res = migracion_dex.migrar(s4, {}, doc.to_bytes())
    assert any(p.origen == 'estado:0142&0144' and p.estado == 'omitido' for p in res.pasos)
    assert leer(TeaxDoc(res.teax), fn, '49 Th.overl. 1', 'Mode') == 'On'


def test_tierra_7ut_pasa_a_primario_con_el_tc_ix_asignado_en_0424():
    s4, _ = caso()
    p, s, nombre = migracion_dex.tc_tierra_s4(s4)
    assert (p, s) == ('0712', '0713') and 'IX1' in nombre
    factor, detalle = migracion_dex.factor_primario('2413', 'A', s4, 'Threshold')
    assert factor == float(s4.value('0712')) / float(s4.value('0713'))
    assert 'IX1' in detalle
    s4.param('0424').value = 'Auxiliary CT IX3'
    assert migracion_dex.tc_tierra_s4(s4)[:2] == ('0732', '0733')
