"""Diccionario de conceptos DIGSI 4 → DIGSI 5 de la Academia (academia/equivalencias-d4-d5.js)."""
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ACADEMIA = RAIZ / "academia"


def _datos():
    texto = (ACADEMIA / "equivalencias-d4-d5.js").read_text(encoding="utf-8")
    return json.loads(texto[texto.index("{"):texto.rindex("}") + 1])


def _manuales():
    texto = (ACADEMIA / "manuales.js").read_text(encoding="utf-8")
    return set(re.findall(r"^\s+(\w+): \{titulo:", texto, re.M))


def test_entradas_completas_y_con_fuente():
    datos, manuales = _datos(), _manuales()
    ids = [e["id"] for e in datos["entradas"]]
    assert len(ids) == len(set(ids)) and len(ids) >= 25
    for e in datos["entradas"]:
        assert e["estado"] in {"confirmado", "deducido", "sin-equivalente"}, e["id"]
        for campo in ("termino", "d4", "d5", "significado"):
            assert e[campo].strip(), (e["id"], campo)
        assert e["revisar"], e["id"]
        assert e["fuentes"], e["id"]
        for f in e["fuentes"]:
            assert f["manual"] in manuales, (e["id"], f["manual"])
            assert f["pagina"] > 0 and f["pie"] and f["ancla"]
            x0, y0, x1, h = f["caja"]
            assert 0 <= x0 < x1 <= 1 and 0 <= y0 < 1 and 0 < h <= 1


def test_cada_perfil_usa_conceptos_existentes():
    datos = _datos()
    ids = {e["id"] for e in datos["entradas"]}
    assert set(datos["porPerfil"]) == {"motor", "alimentador", "compacto", "transformador"}
    for perfil, conceptos in datos["porPerfil"].items():
        assert conceptos and set(conceptos) <= ids, perfil
        for filas in conceptos.values():
            for f in filas:
                assert re.fullmatch(r"\d{4}A?|Flx \d\dA?:.+", f["dir"]), f


def test_sin_datos_de_clientes():
    texto = (ACADEMIA / "equivalencias-d4-d5.js").read_text(encoding="utf-8")
    for prohibido in ("INCOMING", "741-", "721-PP", "EB1", "Siprotec_"):
        assert prohibido not in texto
    assert '"valor"' not in texto


def test_pagina_y_paquete_cargan_los_archivos():
    index = (ACADEMIA / "index.html").read_text(encoding="utf-8")
    paquete = (ACADEMIA / "windows" / "crear_paquete.py").read_text(encoding="utf-8")
    for archivo in ("equivalencias-d4-d5.js", "equivalencias.js", "calculo-diferencial.js"):
        assert f'src="{archivo}"' in index
        assert f'"{archivo}"' in paquete
    assert 'href="#equivalencias"' in index
    assert "equivalencias:paginaEquivalencias" in (ACADEMIA / "app.js").read_text(encoding="utf-8")


def test_calculo_diferencial_sigue_el_ejemplo_del_manual():
    """Ejemplo del manual 7UT8x p. 721-722: cambiador ±12 % que no se sigue → umbral ≈ 0,28, pendiente 1 = 0,3."""
    import shutil
    import subprocess
    import pytest
    if not shutil.which("node"):
        pytest.skip("node no está instalado")
    script = r"""
const fs=require('fs'),vm=require('vm');const c={};vm.createContext(c);
const s=fs.readFileSync(process.argv[1],'utf-8').split('\nfunction graficoDiferencial')[0];
vm.runInContext(s+'\nthis.calc=calcularDiferencial;this.c5=curvaS5;this.c4=curvaS4;',c);
const base={S:10,U1:66,U2:13.8,tc1:100,tc2:500,motivo03:false};
const a=c.calc({...base,tap:'no',rango:12}), b=c.calc({...base,tap:'si',rango:12}), m=c.calc({...base,tap:'no',rango:20,motivo03:true});
const d4={thr4:0.3,s14:0.25,bp14:0,s24:0.5,bp24:1.59};
console.log(JSON.stringify([a.umbral,a.pendiente1,a.pendiente2,b.umbral,b.pendiente1,m.umbral,m.pendiente1,m.pendiente2,c.c5(a,2.5),c.c4(d4,1)]));
"""
    salida = subprocess.run(["node", "-e", script, str(ACADEMIA / "calculo-diferencial.js")],
                            capture_output=True, text=True, encoding="utf-8", check=True)
    valores = json.loads(salida.stdout)
    assert valores[:5] == [0.28, 0.3, 0.7, 0.2, 0.3]
    assert valores[5:8] == [0.43, 0.48, 0.96]
    assert abs(valores[8] - (0.28 + 0.3 * (2.5 - 0.67))) < 1e-9
    assert valores[9] == 0.5
