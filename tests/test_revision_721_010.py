from copy import deepcopy
from pathlib import Path

import pytest

from digsi_tools import digsi4_csv, migracion_dex
from digsi_tools.cobertura_origen import construir, conflicto_conexion_vt
from digsi_tools.loaders import strip_ns
from digsi_tools.teax_writer import TeaxDoc

ROOT = Path(__file__).resolve().parents[1]


def caso():
    origen = ROOT / 'ejemplos/Resto de equipos/7SK82/721-PP-010-M.csv'
    teax = ROOT / 'trabajos/migraciones/721-PP-010-M_20261027-235654/721-PP-010-M_migrado.teax'
    if not origen.exists() or not teax.exists():
        pytest.skip('Faltan archivos de prueba locales')
    return digsi4_csv.load_csv_bytes(origen.read_bytes()), teax.read_bytes()


def test_conflicto_tp_se_cuenta_como_parcial_y_no_se_arregla_el_cableado():
    s4, base = caso()
    res = migracion_dex.migrar(s4, {}, base)
    conflicto = conflicto_conexion_vt(res.teax)
    assert 'punto de medida' in conflicto
    tabla = construir(s4, res)['Parámetros de origen'].set_index('dirección')
    assert tabla.loc['0213', 'estado'] == 'Aplicación parcial o fallida'
    assert 'canales' in tabla.loc['0213', 'detalle de reglas']
    doc = TeaxDoc(res.teax)
    f = doc.find_functions(r'^FNType_MUVoltage_3ph$')[0]
    punto = next(x for x in doc.root.iter() if strip_ns(x.tag) == 'MeasuringPoint' and x.get('fnRef') == f.el.get('id'))
    assert punto.get('connectionType') == '3 ph-to-gnd voltages'
    punto.set('connectionType', '2 ph-to-ph volt. + VN')
    assert conflicto_conexion_vt(doc.to_bytes()) == ''


def test_no_holmgreen_desactiva_supervision_suma_sin_inferir_yes():
    s4, base = caso()
    res = migracion_dex.migrar(s4, {}, base)
    doc = TeaxDoc(res.teax)
    el, _ = doc.find_setting('MUCurrent_3ph', 'Supv. sum I', 'Mode')
    assert doc.current(el) == 'Off'
    s4 = deepcopy(s4)
    s4.param('0280').value = 'YES'
    res = migracion_dex.migrar(s4, {}, base)
    assert any(p.origen == '0280' and p.estado == 'omitido' for p in res.pasos)
