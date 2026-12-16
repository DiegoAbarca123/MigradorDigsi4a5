"""Generador del diccionario del printout de DIGSI 5 (academia/generar_diccionario_s5.py)."""
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "academia"))

import generar_diccionario_s5 as g  # noqa: E402


def test_valores_por_grupo():
    assert g.valores_por_grupo("Todo:50 Hz") == {"*": "50 Hz"}
    assert g.valores_por_grupo("Grup. parámetros 1: 0,2 I/InObj") == {"1": "0,2 I/InObj"}
    assert g.valores_por_grupo("Grup. parámetros 1: sí Grup. parámetros 2: no") == {"1": "sí", "2": "no"}


def test_unidades_y_redondeo():
    assert g.a_unidad_base(15, "MVA", "VA") == 15e6
    assert g.a_unidad_base(3.4, "kV", "V") == 3400
    assert g.a_unidad_base(15, "%", "") == 0.15
    assert g.a_unidad_base(1, "min", "s") == 60
    assert g.a_unidad_base(2, "Períodos", "cycles") == 2
    assert g.a_unidad_base(1, "parsec", "s") is None
    assert g.resolucion("9.24") == 0.005
    assert g.numero_es("0,15 s") == ("0.15", "s")


def test_clave_bloque_por_dueno():
    a = {"id": "912.201.661.3", "fbId": "912.201.661", "duenoId": "912.201", "tipo": "FNType_3ph_overcurrent_3pol"}
    assert g.clave_bloque(a) == "FNType_3ph_overcurrent_3pol|661.3"
    app = {"id": "91.101", "fbId": "91", "duenoId": "", "tipo": "AppType_SP11#aplicacion"}
    assert g.clave_bloque(app) == "AppType_SP11#aplicacion|91.101"


def test_diccionario_generado_es_json_valido():
    texto = (RAIZ / "academia" / "diccionario-s5.js").read_text(encoding="utf-8")
    dic = json.loads(re.search(r"const diccionarioS5 = (\{.*\});", texto, re.S)[1])
    assert {"bloques", "duenos", "encabezados", "valores", "valoresGlobales"} <= set(dic)
    assert dic["bloques"]["FNType_MUCurrent_3ph|8881.101"][1] == "Rated primary current"


def test_sugerir_ruta_prefiere_lado_y_etapa():
    import shutil
    import subprocess
    import pytest
    if not shutil.which("node"):
        pytest.skip("node no está instalado")
    script = r"""
global.normalizarValorS4 = v => { const m = v.trim().match(/^(-?\d+(?:[.,]\d+)?)\s*(.*)$/); return m ? [m[1].replace(",", "."), m[2]] : [v.trim(), ""]; };
const r = require(process.argv[1]);
const aj = (grupo, funcion, bloque, ajuste, valor, unidad="") => ({grupo, funcion, bloque, ajuste, valor, unidad, owner: grupo+funcion, tipo: "", nombreOrigen: ""});
const s5 = {ajustes: [
  aj("Transformer side 1", "Transformer side 1", "General", "Rated apparent power", "15000000", "VA"),
  aj("Transformer side 2", "Transformer side 2", "General", "Rated apparent power", "15000000", "VA"),
  aj("Transformer side 2", "50/51 OC-3ph-A1", "Definite-T 1", "Threshold", "100", "A"),
  aj("Transformer side 2", "50/51 OC-3ph-A1", "Definite-T 2", "Threshold", "200", "A"),
]};
const a = r.sugerirRutaS5({nombre: "Potencia nom. aparente del lado 2", valor: "15,00 MVA", seccion: ""}, s5);
const b = r.sugerirRutaS5({nombre: "I>> Pickup", valor: "5 A", seccion: ""}, s5);
const c = r.sugerirRutaS5({nombre: "Protección de Sobretensión", valor: "Función no disponible", seccion: ""}, s5);
console.log(JSON.stringify([r.rutaLegibleS5(a.candidatos[0].ajuste), b.candidatos[0].ajuste.bloque, c.tipo]));
"""
    raiz = Path(__file__).resolve().parents[1]
    salida = subprocess.run(["node", "-e", script, str(raiz / "academia" / "sugerir-ruta.js")],
                            capture_output=True, text=True, encoding="utf-8", check=True).stdout
    assert json.loads(salida) == ["Transformer side 2 → General → Rated apparent power", "Definite-T 2", "configuracion"]
