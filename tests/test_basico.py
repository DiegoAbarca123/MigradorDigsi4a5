"""Pruebas con datos SINTÉTICOS. Reemplazar/ampliar con archivos reales en ejemplos/."""
import io
import zipfile

from digsi_tools import digsi4, export, planos, teax_diff
from digsi_tools.loaders import load_bytes
from digsi_tools.migration import migrate

XRIO = b"""<?xml version="1.0"?>
<XRio><Name>7SJ6225-5EB21-1FE0</Name><CUSTOM>
 <Block><Name>Power System Data 1</Name>
  <Parameter><Name>Vnom PRIMARY</Name><ForeignId>0202</ForeignId><Unit>kV</Unit><Value>13.8</Value></Parameter>
  <Parameter><Name>Vnom SECONDARY</Name><ForeignId>0203</ForeignId><Unit>V</Unit><Value>110</Value></Parameter>
  <Parameter><Name>CT PRIMARY</Name><ForeignId>0204</ForeignId><Unit>A</Unit><Value>400</Value></Parameter>
  <Parameter><Name>CT SECONDARY</Name><ForeignId>0205</ForeignId><Unit>A</Unit><Value>5</Value></Parameter>
 </Block>
 <Block><Name>50/51 Overcurrent</Name>
  <Parameter><Name>FCT 50/51</Name><ForeignId>1201</ForeignId><Value>ON</Value></Parameter>
  <Parameter><Name>50-2 PICKUP</Name><ForeignId>1202</ForeignId><Unit>A</Unit><Value>oo</Value></Parameter>
  <Parameter><Name>50-1 PICKUP</Name><ForeignId>1204</ForeignId><Unit>A</Unit><Value>10.00</Value></Parameter>
  <Parameter><Name>FCT 50N/51N</Name><ForeignId>1301</ForeignId><Value>OFF</Value></Parameter>
  <Parameter><Name>Something else</Name><ForeignId>9999</ForeignId><Value>1</Value></Parameter>
 </Block>
</CUSTOM></XRio>"""

PLANO = b"""UNIFILAR CELDA J05 - Rele 7SJ6225
TC 600/5 A 5P20   TP 13,8kV/3 / 110V/3
Funciones: 50/51 50N/51N 79
BI1 Posicion interruptor cerrado   BI2 Abierto   BO1 Disparo"""

TEAX_A = b"""<Device Name="J05"><Function Name="50/51 OC-3ph">
<Stage Name="Definite-T 1"><Parameter Id="_:1:3" Value="10"/><Parameter Id="_:1:6" Value="0.3"/></Stage>
<Stage Name="Definite-T 2"><Parameter Id="_:2:3" Value="20"/></Stage>
</Function><Info LastModified="2026-01-01"/></Device>"""

TEAX_B = b"""<Device Name="J05"><Function Name="50/51 OC-3ph">
<Stage Name="Definite-T 2"><Parameter Id="_:2:3" Value="20"/></Stage>
<Stage Name="Definite-T 1"><Parameter Id="_:1:3" Value="12"/><Parameter Id="_:1:6" Value="0.3"/></Stage>
<Stage Name="Inverse-T 1"><Parameter Id="_:3:3" Value="5"/><Parameter Id="_:3:8" Value="0.1"/></Stage>
</Function><Info LastModified="2026-05-05"/></Device>"""


def test_xrio_y_migracion():
    dev = digsi4.parse(load_bytes("equipo.xrio", XRIO))
    assert dev.model.startswith("7SJ6225")
    assert len(dev.settings) == 9
    info = planos.analyze([("plano.txt", PLANO)])
    res = migrate(dev, info)
    assert res.familia == "7SJ6"
    by = {f.s4_direccion: f for f in res.filas}
    assert by["1201"].s5_valor == "on"
    assert by["1202"].s5_valor == "—" and by["1202"].estado == "Revisar"
    assert by["9999"].estado == "Sin mapeo"
    temas = {(v.tema, v.severidad) for v in res.validaciones}
    assert ("TC", "Error") in temas          # 400 en ajustes vs 600 en plano
    assert ("TP", "OK") in temas
    assert ("Funciones", "Advertencia") in temas  # 50N/51N en plano pero OFF
    assert export.migration_excel(res, info)[:2] == b"PK"
    assert b"<ForeignId>1204</ForeignId>" in export.migration_xrio(res)


def test_txt_digsi4():
    txt = b"Addr.;Parameter;Setting\n0204;CT PRIMARY;400 A\n1204;50-1 PICKUP;10.00\n"
    dev = digsi4.parse(load_bytes("ajustes.csv", txt))
    assert [s.address for s in dev.settings] == ["0204", "1204"]


def test_diff_ignora_orden_y_ruido():
    rows = teax_diff.compare(load_bytes("a.teax", TEAX_A), load_bytes("b.teax", TEAX_B))
    s = teax_diff.summarize(rows)
    assert s == {"Modificado": 1, "Agregado": 1, "Eliminado": 0}, rows
    mod = next(r for r in rows if r.estado == "Modificado")
    assert "Definite-T 1" in mod.ruta and (mod.valor_a, mod.valor_b) == ("10", "12")


def test_diff_teax_zip():
    def z(data):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("device.xml", data)
        return buf.getvalue()
    rows = teax_diff.compare(load_bytes("a.teax", z(TEAX_A)), load_bytes("b.teax", z(TEAX_B)))
    assert teax_diff.summarize(rows)["Modificado"] == 1


TEAX_NS = 'xmlns:t="http://www.siemens.com/energy/2008/tea-x" xmlns:s5="http://www.siemens.com/energy/2008/tea-x/Siprotec5"'


def _teax(guid, thr, delay, bo_value, extra_vis="false"):
    return f"""<t:TEA-X_Document {TEAX_NS}><t:DocumentInfo created="{guid}"/>
<t:Applications><s5:Application displayName="dev {guid}">
 <s5:FunctionGroup id="{guid}-0000-0000-0000-000000000001" displayName="Motor 1" visibleUniqueId="1251">
  <s5:Function id="{guid}-0000-0000-0000-000000000002" displayName="50N/51N OC-gnd" visibleUniqueId="1251.1">
   <s5:Setting id="{guid}-0000-0000-0000-000000000003" displayName="Threshold" visibleUniqueId="1251.1.3"
       precision="3" visibleInIec61850="{extra_vis}"><s5:Group index="1" value="{thr}"/></s5:Setting>
   <s5:Setting id="{guid}-0000-0000-0000-000000000004" displayName="Operate delay" visibleUniqueId="1251.1.6"
       precision="2"><s5:Group index="1" value="{delay}"/></s5:Setting>
   <s5:Signal id="{guid}-0000-0000-0000-000000000005" displayName="Operate" visibleUniqueId="1251.1.300">
     <s5:SignalDestination internalName="1.3" ioType="BinaryOutput" value="{bo_value}"/></s5:Signal>
  </s5:Function></s5:FunctionGroup></s5:Application></t:Applications></t:TEA-X_Document>""".encode()


def test_teax_semantico():
    a = _teax("aaaaaaaa", "4.51", "0.3", "U")
    b = _teax("bbbbbbbb", "4.5099997294", "0.5", "TL", extra_vis="true")
    rows = teax_diff.compare(load_bytes("a.teax", a), load_bytes("b.teax", b))
    conf = [r for r in rows if r.relevancia == "Configuración" and r.categoria in ("Ajustes", "Enrutamiento")]
    # GUID distintos y ruido float32 no generan diferencias; sí el retardo y el enrutamiento.
    assert sorted((r.categoria, r.valor_a, r.valor_b) for r in conf) == [
        ("Ajustes", "0.3", "0.5"), ("Enrutamiento", "U", "TL")], conf
    assert conf[0].elemento.startswith("Motor 1 > 50N/51N OC-gnd > Operate delay")
    assert any(r.relevancia == "Metadato" and "visibleInIec61850" in r.elemento for r in rows)


def test_pretty_float32():
    assert teax_diff.pretty("0.099999994") == "0.1"
    assert teax_diff.pretty("7.5249995485") == "7.525"
    assert teax_diff.pretty("1905.256") == "1905.256"


import os
import pytest
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
_ARCHIVO = _ROOT / "trabajos/migraciones/721-PP-012-M_20261008-181627/entradas"
_EJEMPLOS = _ROOT / "ejemplos"
EJEMPLOS = os.environ.get("DIGSI_EJEMPLOS", str(
    _EJEMPLOS if list(_EJEMPLOS.glob("*.teax")) else _ARCHIVO))


@pytest.mark.skipif(not os.path.isdir(EJEMPLOS) or len([f for f in os.listdir(EJEMPLOS) if f.endswith(".teax")]) < 2,
                    reason="Sin .teax reales en ejemplos/ (o DIGSI_EJEMPLOS)")
def test_teax_reales():
    from digsi_tools.loaders import load_path
    fs = sorted(os.path.join(EJEMPLOS, f) for f in os.listdir(EJEMPLOS) if f.endswith(".teax"))[:2]
    rows = teax_diff.compare(load_path(fs[0]), load_path(fs[1]))
    assert rows and export.diff_excel(rows, "a", "b")[:2] == b"PK"


def test_informe_teax_sintetico():
    from digsi_tools import ia, report_render, teax_model, teax_report
    a = load_bytes("a.teax", _teax("aaaaaaaa", "4.51", "0.3", "U"))
    b = load_bytes("b.teax", _teax("bbbbbbbb", "4.5099997294", "0.5", "TL"))
    assert teax_model.is_teax(a)
    rep = teax_report.build_report(teax_model.build(a), teax_model.build(b))
    md = report_render.to_markdown(rep)
    detalle = md[md.index("## 8."):md.index("## 9.")]
    assert "| Operate delay | 0.3 | 0.5 |" in detalle      # ajuste distinto en la función común
    assert "Threshold" not in detalle                     # ruido float32 (4.51 vs 4.5099997) ignorado
    assert "BO 1.3" in md and "[TL]" in md                # matriz de E/S
    assert report_render.to_docx(rep)[:2] == b"PK"
    assert "<table>" in report_render.to_html(rep)
    sec = ia.markdown_to_section("IA", "### Título\n\nTexto **clave**.\n\n- uno\n- dos\n\n| a | b |\n|---|---|\n| 1 | 2 |")
    kinds = [k for k, _ in sec.blocks]
    assert kinds == ["note", "h3", "p", "ul", "table"]


@pytest.mark.skipif(not os.path.isdir(EJEMPLOS) or len([f for f in os.listdir(EJEMPLOS) if f.endswith(".teax")]) < 2,
                    reason="Sin .teax reales en ejemplos/ (o DIGSI_EJEMPLOS)")
def test_informe_teax_reales():
    from digsi_tools import report_render, teax_model, teax_report
    from digsi_tools.loaders import load_path
    fs = sorted(os.path.join(EJEMPLOS, f) for f in os.listdir(EJEMPLOS) if f.endswith(".teax"))[:2]
    rep = teax_report.build_report(*(teax_model.build(load_path(f)) for f in fs))
    titles = [s.title for s in rep.sections]
    assert "Matriz de entradas y salidas binarias" in titles and "Transformadores de medida (TC / TP)" in titles
    assert report_render.to_docx(rep)[:2] == b"PK"


DEX_DIR = os.environ.get("DIGSI_DEX", str(_ARCHIVO))


@pytest.mark.skipif(not os.path.isfile(os.path.join(DEX_DIR, "721-PP-012M.csv")), reason="Sin CSV/.dex de 721-PP-012")
def test_csv_y_dex_721():
    from digsi_tools import digsi4_csv
    c = digsi4_csv.load_csv_bytes(open(os.path.join(DEX_DIR, "721-PP-012M.csv"), "rb").read())
    assert c.device == "721-PP-012-M"
    assert (c.value("0204"), c.value("0205"), c.value("0202")) == ("600", "5", "3.30")
    assert c.value("1204") == "28.90" and c.value("1202") == "∞" and c.value("1211") == "Extremely Inverse"
    assert [(r.signal, r.code) for r in c.routes_to("Binary inputs")][:2] == [("INOpen", "H1"), ("INClose", "H2")]
    assert any(r.fno == "00511" and r.code == "L2" for r in c.routes_to("LEDs"))
    assert c.info["Ethernet on device"]["IP address"] == "192.168.86.104"
    dx = digsi4_csv.parse_dex(open(os.path.join(DEX_DIR, "721-PP-012-M.dex"), "rb").read())
    assert dx.mlfb.startswith("7SJ6215") and dx.firmware == "V4.71.04"


def test_planos_referencia_json():
    import json
    ref = json.load(open(os.path.join(os.path.dirname(__file__), "..", "ejemplos", "721-PP-012",
                                      "ingenieria_planos_referencia.json"), encoding="utf-8"))
    assert ref["tc_fases"]["primario_a"] == 600 and ref["tc_neutro"]["primario_a"] == 50
    assert {b["numero"] for b in ref["salidas_binarias"]} >= {1, 2}


@pytest.mark.skipif(not (os.path.isfile(os.path.join(DEX_DIR, "721-PP-012M.csv"))
                         and os.path.isdir(EJEMPLOS)
                         and os.path.isfile(os.path.join(EJEMPLOS, "EESS_Siprotec_7SK82 - 721-PP-012-M.teax"))),
                    reason="Sin archivos reales de 721-PP-012")
def test_aceptacion_dex_a_teax_721():
    """Prueba de aceptación: .dex/CSV + planos (referencia) sobre plantilla 'Siprotec_721' == EESS."""
    import json
    from digsi_tools import aceptacion, digsi4_csv, migracion_dex, teax_model
    from digsi_tools.loaders import load_bytes, load_path
    s4 = digsi4_csv.load_csv_bytes(open(os.path.join(DEX_DIR, "721-PP-012M.csv"), "rb").read())
    ing = json.load(open(os.path.join(os.path.dirname(__file__), "..", "ejemplos", "721-PP-012",
                                      "ingenieria_planos_referencia.json"), encoding="utf-8"))
    tpl = open(os.path.join(EJEMPLOS, "Siprotec_721-PP-012-M.teax"), "rb").read()
    res = migracion_dex.migrar(s4, ing, tpl, convenciones=migracion_dex.CONV, rutas=migracion_dex.CONV_RUTAS)
    gen = teax_model.build(load_bytes("gen.teax", res.teax))
    ref = teax_model.build(load_path(os.path.join(EJEMPLOS, "EESS_Siprotec_7SK82 - 721-PP-012-M.teax")))
    ac = aceptacion.evaluar(gen, ref, justificadas=aceptacion.cargar_justificadas())
    assert not ac.no_explicadas, [vars(i) for i in ac.no_explicadas]
    assert not ac.aprobada  # Persisten acciones estructurales, no es una migración terminada.
    assert ac.ajustes_iguales / ac.ajustes_comparados >= 0.95
    assert all(i.clase == "coincide" for i in ac.items if i.area == "Enrutamiento")
    # El .teax generado sigue siendo un TEA-X válido y relegible.
    assert teax_model.is_teax(load_bytes("gen.teax", res.teax))


@pytest.mark.skipif(not (os.path.isfile(os.path.join(DEX_DIR, "721-PP-012M.csv"))
                         and os.path.isfile(os.path.join(EJEMPLOS, "Siprotec_721-PP-012-M.teax"))),
                    reason="Sin archivos reales de 721-PP-012")
def test_reporte_pendientes_721():
    import json
    from digsi_tools import digsi4_csv, migracion_dex, report_render, reporte_pendientes, teax_model
    from digsi_tools.loaders import load_bytes
    s4 = digsi4_csv.load_csv_bytes(open(os.path.join(DEX_DIR, "721-PP-012M.csv"), "rb").read())
    ing = json.load(open(os.path.join(os.path.dirname(__file__), "..", "ejemplos", "721-PP-012",
                                      "ingenieria_planos_referencia.json"), encoding="utf-8"))
    res = migracion_dex.migrar(s4, ing, open(os.path.join(EJEMPLOS, "Siprotec_721-PP-012-M.teax"), "rb").read(),
                              convenciones=migracion_dex.CONV, rutas=migracion_dex.CONV_RUTAS)
    gen = teax_model.build(load_bytes("gen.teax", res.teax))
    md = report_render.to_markdown(reporte_pendientes.build(res, None, s4, ing, gen))
    # Hallazgos que los planos permiten detectar
    assert "Emergency start" in md and "04822" in md           # BI3: replica la lógica CFC del S4 (04822), con alcance mayor
    assert "UE sin cablear" in md                               # TP: .dex/informe dicen UE medida; el plano, sin cablear
    assert "banco de condensadores" in md.lower()               # BO3 del S4 sin equivalente
    assert "ANSI 46" in md and "ANSI 37" in md                  # funciones del plano no configuradas
    assert report_render.to_docx(reporte_pendientes.build(res, None, s4, ing, gen))[:2] == b"PK"


@pytest.mark.skipif(not (os.path.isfile(os.path.join(DEX_DIR, "721-PP-012M.csv"))
                         and os.path.isfile(os.path.join(EJEMPLOS, "Siprotec_721-PP-012-M.teax"))),
                    reason="Sin archivos reales de 721-PP-012")
def test_carpetas_de_trabajo(tmp_path, monkeypatch):
    import json
    from digsi_tools import flujos
    monkeypatch.setenv("DIGSI_TRABAJOS", str(tmp_path))
    rd = lambda p: (os.path.basename(p), open(p, "rb").read())
    ing = json.load(open(os.path.join(os.path.dirname(__file__), "..", "ejemplos", "721-PP-012",
                                      "ingenieria_planos_referencia.json"), encoding="utf-8"))
    tpl = os.path.join(EJEMPLOS, "Siprotec_721-PP-012-M.teax")
    m = flujos.ejecutar_migracion(rd(os.path.join(DEX_DIR, "721-PP-012M.csv")), rd(tpl), ing)
    nombres = {p.relative_to(m.carpeta).as_posix() for p in m.carpeta.rglob("*") if p.is_file()}
    assert m.carpeta.parent == tmp_path / "migraciones" and m.carpeta.name.startswith("721-PP-012-M_")
    assert {"721-PP-012-M_migrado.teax", "informe_migracion.xlsx", "pendientes_y_mejoras.docx", "LEEME.md",
            "resumen.json", "ingenieria_planos.json", "reglas/7SJ62_motor__7SK82.csv"} <= nombres
    c = flujos.ejecutar_comparacion(rd(tpl), rd(tpl))
    assert c.carpeta.parent == tmp_path / "comparaciones"
    assert (c.carpeta / "informe_comparacion.docx").exists() and (c.carpeta / "diferencias.xlsx").exists()


@pytest.mark.skipif(not (os.path.isfile(os.path.join(DEX_DIR, "721-PP-012M.csv"))
                         and os.path.isfile(os.path.join(EJEMPLOS, "EESS_Siprotec_7SK82 - 721-PP-012-M.teax"))),
                    reason="Sin archivos reales de 721-PP-012")
def test_auditoria_ajustes_721():
    """El recálculo sigue al S4; una referencia EESS no activa excepciones implícitas."""
    import json
    from digsi_tools import auditoria, digsi4_csv, migracion_dex, reporte_pendientes
    from digsi_tools.teax_writer import TeaxDoc
    s4 = digsi4_csv.load_csv_bytes(open(os.path.join(DEX_DIR, "721-PP-012M.csv"), "rb").read())
    ing = json.load(open(os.path.join(os.path.dirname(__file__), "..", "ejemplos", "721-PP-012",
                                      "ingenieria_planos_referencia.json"), encoding="utf-8"))
    tpl = open(os.path.join(EJEMPLOS, "Siprotec_721-PP-012-M.teax"), "rb").read()
    ref = open(os.path.join(EJEMPLOS, "EESS_Siprotec_7SK82 - 721-PP-012-M.teax"), "rb").read()
    res = migracion_dex.migrar(s4, ing, tpl)
    au = auditoria.auditar(s4, res, tpl, ref, {}, reporte_pendientes._origenes_mapeados())
    assert au.resumen["Escrito ≠ recalculado"] == 0
    h = au.hojas["Migrados vs referencia"]
    assert au.resumen["≠ referencia con justificación"] == 0
    assert not h.empty
    gen = TeaxDoc(res.teax)
    v = lambda fn, b, n: gen.current(gen.find_setting(fn, b, n)[0])
    assert v("FreqChgRte", "df/dt falling1", "Operate delay") == "3600"
    assert v("dir_sens_GFP", "3I0> 1", "Mode") == "Off" and v("dir_sens_GFP", "3I0> 1", "Threshold") == "0.1"
    assert v("Undervoltage", "General", "Threshold I>") == "0.2"
    assert gen.validar_rutas() == []                                                   # rutas aceptadas por DIGSI 5


DIR_724 = os.environ.get("DIGSI_724", str(
    _ROOT / "trabajos/migraciones/724-PP-033-M_20261009-102659/entradas"))
REF_724 = os.environ.get("DIGSI_724_REFERENCIA", str(
    _ROOT / "trabajos/migraciones/724-PP-033-M_20261009-153342/entradas/Siprotec_724-PP-033-M.teax"))


@pytest.mark.skipif(not os.path.isfile(os.path.join(DIR_724, "DigsiExp.csv")), reason="Sin CSV en español de 724-PP-033-M")
def test_csv_espanol_724():
    """CSV de DIGSI 4 en español: secciones, grupo A, matriz ('Ordenación') y opciones traducidas (verificadas con
    los códigos del .dex); la matriz no se mezcla con los parámetros (00203 no tapa 0203)."""
    from digsi_tools import digsi4_csv
    c = digsi4_csv.load_csv_bytes(open(os.path.join(DIR_724, "DigsiExp.csv"), "rb").read())
    assert c.idioma == "es" and c.device == "724-PP-033-M"
    assert c.value("0203") == "110" and c.value("1204") == "16.05" and c.param("1204").group == "A"
    assert (c.value("1201"), c.value("1211"), c.value("0235A"), c.value("9012A")) == ("ON", "Very Inverse", "YES", "Winding")
    assert c.value("0131") == "Disabled" and c.value("Flx 01:Trip Time Delay") == "3600.00"
    assert [(r.signal, r.code) for r in c.routes_to("Binary inputs")][:2] == [("K1", "H1"), ("RCL", "H2")]
    assert not any(p.section == "LEDs" for p in c.params)


@pytest.mark.skipif(not (os.path.isfile(os.path.join(DIR_724, "Siprotec_7SK82.teax"))
                         and os.path.isfile(os.path.join(EJEMPLOS, "Siprotec_721-PP-012-M.teax"))),
                    reason="Sin plantilla limpia 7SK82 o plantilla 721")
def test_plantilla_primaria_se_convierte():
    """Plantilla en valores primarios: cada umbral = valor secundario × relación del TC/TP que corresponde, y
    coincide con la misma migración sobre una plantilla en secundarios."""
    from digsi_tools import auditoria, digsi4_csv, migracion_dex, reporte_pendientes
    from digsi_tools.teax_writer import TeaxDoc
    tpl_p = open(os.path.join(DIR_724, "Siprotec_7SK82.teax"), "rb").read()
    tpl_s = open(os.path.join(EJEMPLOS, "Siprotec_721-PP-012-M.teax"), "rb").read()
    assert TeaxDoc(tpl_p).modo_valores()[0] == "primario" and TeaxDoc(tpl_s).modo_valores()[0] == "secundario"
    s4 = digsi4_csv.load_csv_bytes(open(os.path.join(DIR_724, "DigsiExp.csv"), "rb").read())
    rp = migracion_dex.migrar(s4, {}, tpl_p, convenciones=None, rutas=None)
    rs = migracion_dex.migrar(s4, {}, tpl_s, convenciones=None, rutas=None)
    assert rp.modo_valores == "primario"
    au = auditoria.auditar(s4, rp, tpl_p, None, {}, reporte_pendientes._origenes_mapeados())
    assert au.resumen["Escrito ≠ recalculado"] == 0
    gp, gs = TeaxDoc(rp.teax), TeaxDoc(rs.teax)
    v = lambda g, fn, b, n: float(g.current(g.find_setting(fn, b, n)[0]))
    assert v(gp, "3ph_overcurrent", "Definite-T 1", "Threshold") == 16.05 * 800 / 5          # 2568 A primarios
    assert v(gp, "Gnd_overcurrent", "Definite-T 1", "Threshold") == 0.76 * 10                 # TC de tierra 10/1
    assert v(gp, "MUVoltage_3ph", "VT 3-phase", "Rated secondary voltage") == 110             # datos de placa: sin convertir
    assert v(gp, "MUCurrent_3ph", "CT 3-phase", "Rated primary current") == 800
    def clave_equivalente(p):
        clave = p.clave
        if clave and clave[0] == "^FNType_3ph_overcurrent_3pol$":
            clave = ("3ph_overcurrent", *clave[1:])
        return clave, p.origen
    sec = {clave_equivalente(p): p for p in rs.pasos if p.estado == "aplicado"}
    comparados = 0
    for p in rp.pasos:
        q = sec.get(clave_equivalente(p))
        if p.estado == "aplicado" and q and p.factor != 1.0:
            comparados += 1
            assert abs(float(p.valor) / p.factor - float(q.valor)) <= 0.01 * max(1.0, abs(float(q.valor))), p.destino
    assert comparados >= 10


@pytest.mark.skipif(not (os.path.isfile(os.path.join(DIR_724, "DigsiExp.csv"))
                         and os.path.isfile(os.path.join(EJEMPLOS, "Siprotec_721-PP-012-M.teax"))),
                    reason="Sin archivos de 724-PP-033-M o plantilla 721")
def test_migracion_espanol_724_sobre_plantilla_secundaria():
    from digsi_tools import auditoria, digsi4_csv, migracion_dex, reporte_pendientes
    from digsi_tools.teax_writer import TeaxDoc
    s4 = digsi4_csv.load_csv_bytes(open(os.path.join(DIR_724, "DigsiExp.csv"), "rb").read())
    tpl = open(os.path.join(EJEMPLOS, "Siprotec_721-PP-012-M.teax"), "rb").read()
    res = migracion_dex.migrar(s4, {}, tpl, convenciones=None, rutas=None)
    au = auditoria.auditar(s4, res, tpl, None, {}, reporte_pendientes._origenes_mapeados())
    assert au.resumen["Escrito ≠ recalculado"] == 0
    gen = TeaxDoc(res.teax)
    v = lambda fn, b, n: gen.current(gen.find_setting(fn, b, n)[0])
    assert v("3ph_overcurrent", "Definite-T 1", "Threshold") == "16.05"
    assert v("TOLP", "49 Th.overl. 1", "Mode").lower() == "on"
    assert all(v("dir_sens_GFP", b, "Mode") == "Off" for b in ("3I0> 1", "V0> 1"))   # 0131 = Disabled
    assert any(p.estado == "no aplica" for p in res.pasos)


@pytest.mark.skipif(not (os.path.isfile(os.path.join(DIR_724, "DigsiExp.csv"))
                         and os.path.isfile(REF_724)),
                    reason="Sin archivos de 724-PP-033-M")
def test_724_monofasica_se_migra_a_vi_1ph_y_no_se_duplica():
    """La monofásica S4 corresponde al VI 1ph cuando existe ese punto independiente.
    La antigua prueba exigía apagarla por asumir erróneamente que solo OC-gnd podía recibirla."""
    from digsi_tools import digsi4_csv, migracion_dex
    from digsi_tools.teax_writer import TeaxDoc
    s4 = digsi4_csv.load_csv_bytes(open(os.path.join(DIR_724, "DigsiExp.csv"), "rb").read())
    tpl = open(REF_724, "rb").read()
    res = migracion_dex.migrar(s4, {}, tpl, convenciones=None, rutas=None)
    assert not any("OC-1ph" in fn for fn, _, _ in res.fuera_s4)
    g = TeaxDoc(res.teax)
    v = lambda fn, b, n: g.current(g.find_setting(fn, b, n)[0])
    assert v("^FNType_1ph_overcurrent$", "Definite-T 1", "Mode").lower() == "on"
    assert v("Gnd_overcurrent", "Definite-T 1", "Mode").lower() == "off"
    assert v("3ph_overcurrent", "Definite-T 1", "Mode").lower() == "on"
