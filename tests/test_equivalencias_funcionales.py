from pathlib import Path
from copy import deepcopy

import pandas as pd
import pytest

from digsi_tools.digsi4_csv import load_csv_bytes
from digsi_tools.equivalencias_funcionales import revisar, COMPATIBLE, PARCIAL, PENDIENTE
from digsi_tools.migracion_dex import Resultado
from digsi_tools.teax_writer import TeaxDoc


@pytest.fixture
def revision_local():
    root = Path(__file__).resolve().parents[1]
    caso = root / "trabajos/migraciones/721-PP-012-M_20261026-150728"
    if not caso.exists():
        pytest.skip("Requiere la entrega local del caso 721")
    s4 = load_csv_bytes((caso / "entradas/721-PP-012M.csv").read_bytes())
    cobertura = pd.read_excel(caso / "cobertura_origen.xlsx", sheet_name="Parámetros de origen", dtype=str).fillna("")
    return s4, Resultado((caso / "721-PP-012-M_migrado.teax").read_bytes()), cobertura


def test_revision_no_confunde_indicios_con_cobertura(revision_local):
    s4, res, cobertura = revision_local
    antes, copia = res.teax, cobertura.copy(deep=True)
    hojas = revisar(s4, res, cobertura)
    df = hojas["Equivalencias pendientes"].set_index("dirección")
    assert len(df) == 23
    for direccion in ("0115", "0116", "0170", "0172", "0182", "0250A"):
        assert df.loc[direccion, "revisión"] == COMPATIBLE
    for direccion in ("0240", "0280", "0402", "8315"):
        assert df.loc[direccion, "revisión"] == PARCIAL
    assert df.loc["3130", "revisión"] == PENDIENTE
    assert "0 ajustes Setting" in df.loc["8315", "evidencia en archivo/manual"]
    assert len(hojas["Hallazgos equivalencias"]) == 1
    assert res.teax == antes
    pd.testing.assert_frame_equal(cobertura, copia)
    assert (cobertura.estado == "Escrito mediante reglas").sum() == 223


def test_no_declara_ausencia_si_funcion_sin_ajustes_existe(revision_local):
    s4, res, cobertura = revision_local
    doc = TeaxDoc(res.teax)
    # Energy no está indexada por TeaxDoc.functions porque no tiene Settings.
    energia = next(e for e in doc.root.iter() if e.get("applicationLibItemName") == "FNType_OMV_Energy_3ph")
    energia.set("applicationLibItemName", "FNType_TCS")
    res.teax = doc.to_bytes()
    df = revisar(s4, res, cobertura)["Equivalencias pendientes"].set_index("dirección")
    assert df.loc["0182", "revisión"] == PENDIENTE
    assert "FNType_TCS" in df.loc["0182", "evidencia en archivo/manual"]


def test_no_deduce_trifasica_sin_fase_b_ni_extiende_otro_perfil(revision_local):
    s4, res, cobertura = revision_local
    doc = TeaxDoc(res.teax)
    for e in list(doc.root.iter()):
        if e.tag.endswith("SourceRef") and e.get("content") == "IB":
            doc.parent[e].remove(e)
    res.teax = doc.to_bytes()
    df = revisar(s4, res, cobertura)["Equivalencias pendientes"].set_index("dirección")
    assert df.loc["0250A", "revisión"] == PENDIENTE
    s4 = deepcopy(s4)
    s4.mlfb = "7UT612"
    df = revisar(s4, res, cobertura)["Equivalencias pendientes"]
    assert set(df["revisión"]) == {PENDIENTE}
