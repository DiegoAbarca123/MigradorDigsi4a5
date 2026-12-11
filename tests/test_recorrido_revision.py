"""Recorrido guiado «Revisar un equipo paso a paso» (academia/recorrido-revision.js y recorrido.js)."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ACADEMIA = Path(__file__).resolve().parents[1] / "academia"


def datos():
    texto = (ACADEMIA / "recorrido-revision.js").read_text(encoding="utf-8")
    return json.loads(re.search(r"const recorridoRevision = (\{.*\});", texto, re.S)[1])


def test_cada_perfil_tiene_pasos_con_ruta_en_los_dos_programas():
    d = datos()
    assert set(d) == {"motor", "alimentador", "compacto", "transformador"}
    for perfil, v in d.items():
        pasos = [p for t in v["temas"] for p in t["pasos"]]
        assert len(pasos) > 40, perfil
        for p in pasos:
            assert p["direcciones"] and all(x["dir"].strip() for x in p["direcciones"]), p
            assert p["destinos"] and all(x["ruta"] for x in p["destinos"]), p
        encontrados = sum(1 for p in pasos for x in p["destinos"] if x["id"])
        assert encontrados >= 0.95 * sum(len(p["destinos"]) for p in pasos), perfil


def test_referencias_al_manual_apuntan_a_manuales_del_catalogo():
    catalogo = set(re.findall(r"^\s+(\w+): \{titulo:", (ACADEMIA / "manuales.js").read_text(encoding="utf-8"), re.M))
    for perfil, v in datos().items():
        refs = [x["manual"] for t in v["temas"] for p in t["pasos"] for x in p["direcciones"] + p["destinos"] if x.get("manual")]
        assert len(refs) > 50, perfil
        for r in refs:
            assert r["m"] in catalogo and r["p"] > 0
            assert len(r["c"]) == 4 and 0 <= r["c"][1] < 1 and 0 < r["c"][3] <= 1


def test_no_lleva_valores_de_ajuste_ni_nombres_de_equipos():
    texto = (ACADEMIA / "recorrido-revision.js").read_text(encoding="utf-8")
    assert '"valor' not in texto and '"valorTexto"' not in texto
    for marca in ("INCOMING", "741-", "721-PP", "EB1", "Siprotec_"):
        assert marca not in texto


@pytest.mark.skipif(not shutil.which("node"), reason="node no está instalado")
def test_valor_esperado_segun_lo_anotado_en_digsi4():
    script = """
const vm=require('vm'),fs=require('fs'),path=require('path');
const ctx={console,localStorage:{getItem:()=>null,setItem(){}},document:{querySelector:()=>null},main:null};
vm.createContext(ctx);
for (const f of ['perfiles-revision.js','validacion.js','asistente-validacion.js','recorrido-revision.js','recorrido.js'])
  vm.runInContext(fs.readFileSync(path.join(process.argv[1],f),'utf8'),ctx,{filename:f});
const r=vm.runInContext(`(()=>{const ps=pasosRecorrido("transformador");const de=a=>ps.find(p=>p.ajuste===a);
 return [esperadoRecorrido(de("Threshold"),["0,3"]),esperadoRecorrido(de("Threshold"),["oo"]),
  esperadoRecorrido(de("Rated apparent power"),["25"]),esperadoRecorrido(de("Neutral point"),["Earthed"]),
  ps.length, ps.filter(p=>p.tipo==="param").length]})()`,ctx);
console.log(JSON.stringify(r));
"""
    salida = subprocess.run(["node", "-e", script, str(ACADEMIA)], capture_output=True, text=True, encoding="utf-8", check=True)
    umbral, infinito, potencia, neutro, total, parametros = json.loads(salida.stdout)
    assert umbral == "0,3"
    assert "Off" in infinito
    assert potencia.startswith("25 MVA") and "25000000 VA" in potencia
    assert neutro == "grounded"
    assert total > parametros > 80
