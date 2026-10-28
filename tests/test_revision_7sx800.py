from pathlib import Path

import pytest

from digsi_tools import digsi4_csv, migracion_dex
from digsi_tools.teax_writer import TeaxDoc

ROOT = Path(__file__).resolve().parents[1] / 'ejemplos/Resto de equipos/7SX800'


def caso():
    archivos = list(ROOT.glob('*.csv')), list(ROOT.glob('*.teax'))
    if any(len(xs) != 1 for xs in archivos):
        pytest.skip('Faltan entradas 7SX800')
    return digsi4_csv.load_csv_bytes(archivos[0][0].read_bytes()), archivos[1][0].read_bytes()


def leer(doc, fn, bloque, nombre):
    el, razon = doc.find_setting(fn, bloque, nombre)
    assert el is not None, razon
    return doc.current(el)


def test_termica_reparte_alarma_y_convierte_factor_enfriamiento():
    s4, base = caso()
    s4.param('4204').value = '80'
    s4.param('4203').value = '20'
    s4.param('4207').value = '2'
    s4.param('0212').value = '0.6'
    s4.param('4208').value = '120'
    res = migracion_dex.migrar(s4, {}, base)
    doc = TeaxDoc(res.teax)
    fn, bloque = 'TOLP_3ph_Adv', '49 Th.overl. 1'
    assert float(leer(doc, fn, bloque, 'Threshold thermal warn.')) == pytest.approx(.8)
    assert float(leer(doc, fn, bloque, 'Dropout threshold operate')) == pytest.approx(.8)
    assert float(leer(doc, fn, bloque, 'Thermal time constant')) == 1200
    assert float(leer(doc, fn, bloque, 'Cooling time constant')) == 2400
    assert float(leer(doc, fn, bloque, 'Imin cooling')) == pytest.approx(.6)
    assert float(leer(doc, fn, bloque, 'Emerg. start T overtravel')) == 120
    assert leer(doc, fn, bloque, 'Storage of thermal replica') == 'yes'
    assert leer(doc, fn, bloque, 'Mode') == 'Off'
    assert any('500 minutos' in x for x in res.pendientes)
    assert any('IE medida' in x and '0217/0218' in x for x in res.pendientes)


def test_minmax_y_supervision_suma_desde_datos_s4():
    s4, base = caso()
    s4.param('8312').value = '100'
    s4.param('8313').value = '3'
    s4.param('8314').value = '2'
    doc = TeaxDoc(migracion_dex.migrar(s4, {}, base).teax)
    assert leer(doc, 'MUCurrent_3ph', 'Supv. sum I', 'Mode') == 'Off'
    assert leer(doc, 'Gnd_overcurrent_Bas', 'Inverse-T 1', 'Mode') == 'Off'
    for nombre, esperado in [('Min/Max reset minute', 100), ('Min/Max reset each', 3), ('Min/Max days until start', 2)]:
        assert float(leer(doc, 'AppType_SP11#aplicacion', 'General', nombre)) == esperado
