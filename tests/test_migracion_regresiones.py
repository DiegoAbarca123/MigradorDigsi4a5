"""Regresiones sintéticas y caso local independiente de EESS."""
from pathlib import Path
import json
import xml.etree.ElementTree as ET

import pytest

from digsi_tools import aceptacion, auditoria, digsi4_csv, migracion_dex
from digsi_tools.teax_writer import TeaxDoc


def _fuentes_estructura(ref):
    from digsi_tools.funciones import fuentes_biblioteca
    return [("ref", ref)] + fuentes_biblioteca()


def test_excel_preserva_expresiones_como_datos():
    import io
    import pandas as pd
    import openpyxl
    from digsi_tools.export import _write_sheets
    expression = "=0204/0205"
    data = _write_sheets({"Auditoría": pd.DataFrame({"origen": [expression]})})
    for data_only in (False, True):
        wb = openpyxl.load_workbook(io.BytesIO(data), data_only=data_only)
        assert wb.active["A2"].value == expression
        assert wb.active["A2"].data_type == "s"


def test_completar_funciones_desde_necesidades_reales(caso_local):
    from digsi_tools import funciones
    s4, base, referencia, inicial = caso_local
    nueva, agregadas, errores = funciones.completar_desde_necesidades(
        base, [("referencia.teax", referencia)], inicial.pasos)
    assert not errores
    tipos = {a.tipo for a in agregadas}
    assert "FNType_Overvoltage_3ph" in tipos
    assert "FNType_FreqChgRte" in tipos
    assert "FNType_UFQP_A" in tipos
    assert nueva != referencia
    doc = TeaxDoc(nueva)
    from collections import Counter
    counts = lambda d: Counter(e.get("id") for e in d.root.iter() if e.get("id"))
    duplicados = lambda d: {k: v for k, v in counts(d).items() if v > 1}
    # El TEAX original reutiliza un ID entre sus dos secciones Application.
    assert duplicados(doc) == duplicados(TeaxDoc(base))
    ajuste, _ = doc.find_setting("Overvoltage_3ph", "Definite-T 1", "Measured value", 1)
    assert ajuste is not None
    assert doc.set_element(ajuste, "Measured value", "PhaseToPhase").ok
    # No volver a agregar funciones que ya existen ni funciones de reglas inactivas.
    segunda, repetidas, errores = funciones.completar_desde_necesidades(
        nueva, [("referencia.teax", referencia)], inicial.pasos)
    assert not repetidas and not errores
    assert segunda == nueva
    vacia, agregadas, errores = funciones.completar_desde_necesidades(base, [("ref", referencia)], [])
    assert vacia == base and not agregadas and not errores


def test_etapas_variantes_y_tension_residual(caso_local):
    from digsi_tools import funciones
    s4, base, ref, inicial = caso_local
    ampliada, agregadas, errores = funciones.completar_desde_necesidades(base, _fuentes_estructura(ref), inicial.pasos)
    assert not errores
    doc = TeaxDoc(ampliada)
    fn = doc.find_functions("dir_sens_GFP")[0]
    for nombre in ("3I0> cos/sinφ1", "3I0> 1"):
        bloque = next(e for e in fn.el if e.get("displayName") == nombre)
        assert bloque.get("logicalDeviceInstance") == "Mt1_67NsDirSensGFP1"
        assert bloque.get("visibleUniqueId").startswith("1251.1861.")
        refs = [e for e in doc.root.iter() if e.tag.endswith("InteractionFunctionBlockRef")
                and e.get("fbRef") == bloque.get("id")]
        assert len(refs) == 1
        ids = {e.get("id") for e in doc.root.iter() if e.get("id")}
        assert all(e.get("fbRef") in ids for e in refs[0].iter() if e.get("fbRef"))
    res = migracion_dex.migrar(s4, {}, ampliada)
    assert not [p for p in res.pasos if p.estado == "error"]
    final = TeaxDoc(res.teax)
    for name, expected in (("Average calc. interval", "60"), ("Average update interval", "60 min"),
                           ("Min/Max reset each", "7")):
        el, _ = final.find_setting("AppType_SP11#aplicacion", "General", name)
        assert el is not None and final.current(el) == expected
    assert all(final.current(e) == "Off" for f in final.find_functions("Undervoltage_V1")
               for _, n, e in f.settings if n == "Mode" and e.get("isVisible") != "false")
    v0 = [p for p in res.pasos if p.origen == "=3109*0206/3"]
    assert len(v0) == 2
    assert all(float(p.valor) == pytest.approx(692, abs=0.01) for p in v0)
    fases = [p for p in res.pasos if p.origen in ("3106", "3107")]
    assert [float(p.valor) for p in fases] == [1200, 2250]


def test_etapa_sin_interaccion_no_deja_copia_parcial(caso_local):
    from digsi_tools import funciones
    _, base, ref, _ = caso_local
    src = TeaxDoc(ref)
    fn = src.find_functions("dir_sens_GFP")[0]
    for e in list(src.root.iter()):
        if e.get("fnRef") == fn.el.get("id"):
            src.parent[e].remove(e)
    p = migracion_dex.Paso("dex", "3117", "0.1", "", "", "error",
                           clave=("dir_sens_GFP", "3I0> 1", "Threshold", "1", "directo"))
    result, added, errors = funciones.completar_desde_necesidades(base, [("ref", src.to_bytes())], [p])
    assert errors and not added
    assert TeaxDoc(result).find_setting("dir_sens_GFP", "3I0> 1", "Threshold")[0] is None


def test_tension_residual_usa_factor_real_y_tensiones_de_fase(caso_local):
    import copy
    s4 = copy.deepcopy(caso_local[0])
    s4.param("0206").value = "3"
    v0, _ = migracion_dex.Evaluador(s4, {}).evaluar("=3109*0206/3")
    assert float(v0) == 40  # VN=40, adaptación 3: V0 secundario=40 V.
    factor, _ = migracion_dex.factor_primario("=3109*0206/3", "V", s4)
    assert float(v0) * factor == 1200
    for direccion in ("3106", "3107"):
        assert migracion_dex.factor_primario(direccion, "V", s4)[0] == 30


def test_ajustes_antes_heredados_se_escriben_desde_s4(caso_local):
    import copy
    from digsi_tools import funciones
    s4, base, ref, inicial = caso_local
    ampliada, _, errores = funciones.completar_desde_necesidades(base, _fuentes_estructura(ref), inicial.pasos)
    assert not errores
    s4 = copy.deepcopy(s4)
    s4.param("0214").value = "60"
    s4.param("1215").value = "0.12"
    s4.param("3103").value = "1.2"
    s4.param("0615").value = "Uph-e"
    res = migracion_dex.migrar(s4, {}, ampliada)
    for direccion, esperado, numero in [("0214", "60", 9), ("1215", "0.12", 1), ("3103", "1.2", 1)]:
        pasos = [p for p in res.pasos if p.origen == direccion]
        assert len(pasos) == numero
        assert all(p.estado == "aplicado" and p.valor == esperado for p in pasos)
    assert all(p.valor == "PhaseToGround" for p in res.pasos if p.origen == "0615")
    doc = TeaxDoc(res.teax)
    assert all(doc.current(e) == "Off" for f in doc.find_functions("3ph_overcurrent_3pol_Bas")
               for _, n, e in f.settings if n == "Mode" and e.get("isVisible") != "false")


def test_cobertura_no_confunde_justificacion_con_transferencia():
    from digsi_tools.cobertura_origen import construir
    s4 = digsi4_csv.S4Csv(params=[digsi4_csv.S4Param("0214", "Frequency", "50", "Hz", "System")])
    hojas = construir(s4, migracion_dex.Resultado(b""), {"214": "plantilla en 50 Hz"})
    assert hojas["Parámetros de origen"].iloc[0]["estado"] == "Sin transferencia directa"
    p = migracion_dex.Paso("dex", "0214", "50", "Rated frequency", "50", "aplicado")
    hojas = construir(s4, migracion_dex.Resultado(b"", pasos=[p]))
    assert hojas["Parámetros de origen"].iloc[0]["estado"] == "Escrito mediante reglas"


def test_incorporacion_rechaza_otra_familia(caso_local):
    from digsi_tools import funciones
    _, base, referencia, inicial = caso_local
    otra = referencia.replace(b'productCode="7SK82', b'productCode="7SA82')
    nueva, agregadas, errores = funciones.completar_desde_necesidades(base, [("otra", otra)], inicial.pasos)
    assert nueva == base and not agregadas and errores


def test_no_aprobar_vacio_ni_estructura_pendiente():
    assert not aceptacion.Aceptacion().aprobada
    ac = aceptacion.Aceptacion(ajustes_comparados=100, ajustes_iguales=94)
    assert not ac.aprobada
    ac.ajustes_iguales = 95
    assert ac.aprobada
    ac.items.append(aceptacion.Item("Funciones", "50/51", "", "", "estructural"))
    assert not ac.aprobada


def test_escritor_no_sobrescribe_grupos_distintos():
    doc = TeaxDoc(b"<root/>")
    el = ET.fromstring('<Setting><Group index="1" value="10"/><Group index="2" value="20"/></Setting>')
    original = ET.tostring(el)
    assert not doc.set_element(el, "Threshold", "30").ok
    assert ET.tostring(el) == original
    assert not doc.set_element(ET.fromstring("<Setting/>"), "Threshold", "30").ok


def test_rechaza_grupos_s4_no_soportados_y_otras_familias():
    s4 = digsi4_csv.S4Csv(mlfb="7SJ6215", params=[
        digsi4_csv.S4Param("1204", "Threshold", "20", "A", "OC", group="B")])
    with pytest.raises(migracion_dex.EntradaNoCompatible, match="grupo A"):
        migracion_dex.migrar(s4, {}, b"<root/>")
    s4.mlfb = "7UT612"
    with pytest.raises(migracion_dex.EntradaNoCompatible, match="mapeo específico"):
        migracion_dex.migrar(s4, {}, b"<root/>")


def _ct_doc(primary, secondary):
    return TeaxDoc(f"""<root><FunctionGroup displayName="Power system">
      <Function applicationLibItemName="MUCurrent_3ph">
        <FunctionBlock displayName="CT 3-phase">
          <Setting displayName="Rated primary current"><Group index="1" value="{primary}"/></Setting>
          <Setting displayName="Rated secondary current"><Group index="1" value="{secondary}A"/></Setting>
        </FunctionBlock>
      </Function>
      <Function applicationLibItemName="3ph_overcurrent">
        <FunctionBlock displayName="DT1">
          <Setting displayName="Threshold" baseUnit="A"><Group index="1" value="3468"/></Setting>
        </FunctionBlock>
      </Function>
    </FunctionGroup></root>""".encode())


def test_normalizacion_usa_tc_de_referencia_y_no_el_del_origen():
    s4 = digsi4_csv.S4Csv(params=[
        digsi4_csv.S4Param(a, "", v, "A", "") for a, v in
        [("0204", "600"), ("0205", "5"), ("1204", "28.9")]])
    p = migracion_dex.Paso("dex", "1204", "28.9", "", "3468", "aplicado",
                          clave=("3ph_overcurrent", "DT1", "Threshold", "1", "directo"), factor=120)
    gen = _ct_doc(600, 5)
    ref = _ct_doc(600, 5)
    v, note = auditoria._referencia_en_modo_generado(p, s4, gen, ref, "28.9", "primario", "secundario")
    assert float(v) == 3468 and "120" in note
    # Una referencia con TC distinto no es equivalente aunque tenga el mismo umbral secundario.
    v, _ = auditoria._referencia_en_modo_generado(p, s4, gen, _ct_doc(600, 1), "28.9", "primario", "secundario")
    assert float(v) == 17340


@pytest.fixture(scope="module")
def caso_local():
    root = Path(__file__).resolve().parents[1] / "trabajos/migraciones"
    caso = root / "721-PP-012-M_20261008-181627"
    base = root / "724-PP-033-M_20261009-102659/entradas/Siprotec_7SK82.teax"
    if not base.exists() or not caso.exists():
        pytest.skip("Faltan los archivos locales archivados del caso 721; ver docs/PRUEBA_721.md")
    s4 = digsi4_csv.load_csv_bytes((caso / "entradas/721-PP-012M.csv").read_bytes())
    ing = json.loads((caso / "ingenieria_planos.json").read_text(encoding="utf-8"))
    tpl = base.read_bytes()
    ref = (caso / "entradas/Siprotec_721-PP-012-M.teax").read_bytes()
    assert tpl != ref
    res = migracion_dex.migrar(s4, ing, tpl)
    return s4, tpl, ref, res


def test_correspondencias_manuales_y_seleccion_flx(caso_local):
    from digsi_tools import funciones
    from digsi_tools.cobertura_origen import construir
    s4, base, ref, inicial = caso_local
    ampliada, _, errores = funciones.completar_desde_necesidades(base, _fuentes_estructura(ref), inicial.pasos)
    assert not errores
    doc = TeaxDoc(ampliada)
    for bloque in ("Definite-T 1", "Inverse-T 1"):
        el, _ = doc.find_setting(r"^FNType_3ph_overcurrent_3pol$", bloque, "Effect. b. cold-load pickup")
        assert doc.set_element(el, "Effect. b. cold-load pickup", "yes").ok
    # Usar la serialización XML para introducir valores de plantilla adversos.
    res = migracion_dex.migrar(s4, {}, ET.tostring(doc.root))
    generado = TeaxDoc(res.teax)
    for bloque in ("Definite-T 1", "Inverse-T 1"):
        el, _ = generado.find_setting(r"^FNType_3ph_overcurrent_3pol$", bloque, "Effect. b. cold-load pickup")
        assert generado.current(el) == "no"
    el, _ = generado.find_setting("FGType_Motor#grupo", "Inrush detect.", "Mode")
    assert generado.current(el) == "Off"
    cobertura = construir(s4, res)["Parámetros de origen"].set_index("dirección")
    for direccion in ("0112", "0117", "0122", "Flx 01:Selection of Measured Quantity"):
        assert cobertura.loc[direccion, "estado"] == "Escrito mediante reglas"
    assert migracion_dex.aplicar_regla("curva_iec", "Time Overcurrent Curve  ANSI | Normal Inverse") is None
    assert migracion_dex.aplicar_regla("dfdt_descendente", "OFF | Rate of Frequency Change (df/dt) falling") == "Off"
    assert migracion_dex.aplicar_regla("dfdt_descendente", "ON | Rate of Frequency Change (df/dt) rising") is None
    assert migracion_dex.aplicar_regla("enum(Disabled=no)", "Enabled") is None


def test_grupo_unico_y_celsius_rechazan_contextos_incompatibles(caso_local):
    s4, base, _, _ = caso_local
    doc = TeaxDoc(base)
    activacion, _ = doc.find_setting("AppType_SP11#aplicacion", "General", "Activat. of settings group")
    assert doc.set_element(activacion, "Activat. of settings group", "over control").ok
    original_numero, _ = doc.find_setting("AppType_SP11#aplicacion", "General", "Number settings groups")
    assert original_numero.get("isReadOnly") == "true"
    res = migracion_dex.migrar(s4, {}, doc.to_bytes())
    generado = TeaxDoc(res.teax)
    activacion, _ = generado.find_setting("AppType_SP11#aplicacion", "General", "Activat. of settings group")
    assert generado.current(activacion) == "settingsGroup1"
    assert all(any(p.origen == a and p.estado == "aplicado" for p in res.pasos) for a in ("0103", "0276"))
    # Plantilla con dos grupos: no ocultar ni descartar el segundo.
    next(e for e in original_numero if e.tag.endswith("}Group")).set("value", "2")
    unidades, _ = doc.find_setting("AppType_SP11#aplicacion", "Localization", "Unit system")
    assert doc.set_element(unidades, "Unit system", "UnitUS").ok
    res = migracion_dex.migrar(s4, {}, doc.to_bytes())
    for a in ("0103", "0276"):
        assert any(p.origen == a and p.estado == "error" for p in res.pasos)
        assert not any(p.origen == a and p.estado == "aplicado" for p in res.pasos)
    generado = TeaxDoc(res.teax)
    assert generado.current(generado.find_setting("AppType_SP11#aplicacion", "General", "Number settings groups")[0]) == "2"
    assert generado.current(generado.find_setting("AppType_SP11#aplicacion", "Localization", "Unit system")[0]) == "UnitUS"
    assert migracion_dex.aplicar_regla("grupo_unico", "Enabled") is None
    assert migracion_dex.aplicar_regla("celsius_si", "Degree Fahrenheit") is None


def test_721_migra_desde_base_independiente_sin_eess(caso_local):
    s4, tpl, ref, res = caso_local
    gen = TeaxDoc(res.teax)
    el, _ = gen.find_setting("3ph_overcurrent", "Definite-T 1", "Threshold")
    assert float(gen.current(el)) == 28.9 * 600 / 5
    assert not res.rutas  # No se aplican rutas EESS por defecto.
    au = auditoria.auditar(s4, res, tpl, ref)
    row = au.hojas["Migrados vs referencia"]
    row = row[(row["origen"] == "1204") & row["destino"].str.contains("Threshold")].iloc[0]
    assert row["vs referencia"] == "= referencia"
    assert row["conversión referencia"]
    assert au.resumen["Escrito ≠ recalculado"] == 0


def test_error_de_conversion_no_apaga_una_etapa_presente_en_s4(caso_local, monkeypatch):
    s4, tpl, _, _ = caso_local
    from digsi_tools.teax_writer import Result
    original = TeaxDoc.set_setting

    def fail_stage(self, fn, block, *args, **kwargs):
        if fn == "dir_sens_GFP" and block == "V0> 1":
            return Result(False, "fallo de escritura de la etapa")
        return original(self, fn, block, *args, **kwargs)

    monkeypatch.setattr(TeaxDoc, "set_setting", fail_stage)
    res = migracion_dex.migrar(s4, {}, tpl)
    assert any(p.origen == "=3109*0206/3" and p.estado == "error" for p in res.pasos)
    assert not any("67Ns" in fn and block == "V0> 1" for fn, block, _ in res.fuera_s4)
    assert any("V0> 1" in p for p in res.pendientes)


def test_diagnostico_distingue_variante_y_funcion_no_instanciada(caso_local):
    from digsi_tools.diagnostico_mapeo import diagnosticar
    _, tpl, ref, res = caso_local
    df = diagnosticar(res, tpl, ref)
    over = df[df["destino buscado"].str.contains("Overvoltage")]
    assert set(over["diagnóstico"]) == {"Disponible en referencia, no instanciado en plantilla"}
    under = df[df["destino buscado"].str.contains("Undervoltage.*Definite-T", regex=True)]
    assert set(under["diagnóstico"]) == {"Función presente; etapa o variante distinta en plantilla"}
    assert under["tipos en plantilla"].str.contains("Undervoltage_V1").all()
    assert under["tipos en referencia"].str.contains("Undervoltage_3ph").all()


def test_rtd_con_nombre_de_usuario_no_se_declara_ausente(caso_local):
    from digsi_tools import teax_model, reporte_pendientes
    from digsi_tools.loaders import load_bytes
    s4, _, ref, _ = caso_local
    model = teax_model.build(load_bytes("referencia.teax", ref))
    rows = reporte_pendientes._hallazgos(s4, {}, model)
    rtd = [r for r in rows if r[1] == "Disparo por temperatura (RTD)"]
    assert rtd and all(r[0] == "Medio" for r in rtd)
    assert any("señales de usuario" in r[2] for r in rtd)


def test_721_toroidal_independiente_y_equivalencia_monofasica(caso_local):
    s4, _, ref, _ = caso_local
    res = migracion_dex.migrar(s4, {"tc_neutro": {"primario_a": 50, "secundario_a": 5}}, ref)
    doc = TeaxDoc(res.teax)
    def v(fn, block, name):
        return doc.current(doc.find_setting(fn, block, name)[0])
    assert v("1ph_overcurrent", "Definite-T 1", "Mode").lower() == "on"
    assert float(v("1ph_overcurrent", "Definite-T 1", "Threshold")) == 0.1
    assert v("Gnd_overcurrent", "Definite-T 1", "Mode").lower() == "off"
    assert v("MUCurrent_3ph", "CT 3-phase", "CT connection") == "3-phase"
    assert float(v("MUCurrent_1ph", "General", "Rated primary current")) == 10
    assert v("MUCurrent_1ph", "General", "Rated secondary current") == "1A"
    # La referencia sola no contiene las nuevas estructuras de biblioteca.
    pendientes = [p for p in res.pasos if p.estado not in ("aplicado", "no aplica")]
    assert {"2704", "0122", "5412", "5414"} <= {p.origen for p in pendientes}
    for p in pendientes:
        fn, bloque = p.clave[:2]
        assert (fn in {"^FNType_Gnd_overcurrent$", "^FNType_OFQP_A$",
                       "^FNType_3ph_overcurrent_3pol_Vol_Dep$"}
                or (fn == "FGType_Motor#grupo" and bloque == "Inrush detect.")
                or (fn == "^FNType_3ph_overcurrent_3pol$" and bloque in {"Definite-T 2", "Definite-T 3"})
                or (fn == "^FNType_1ph_overcurrent_Bas$" and bloque == "Definite-T 2"))


def test_valores_s4_prevalecen_sobre_planos_y_limites(caso_local):
    from copy import deepcopy
    from digsi_tools import teax_model, reporte_pendientes
    from digsi_tools.loaders import load_bytes
    s4, _, ref, _ = caso_local
    s4 = deepcopy(s4)
    # Valor diferente del heredado y fuera del paso de la plantilla: no redondear.
    s4.param("1204").value = "28.901"
    s4.param("8313").value = "9"
    ing = {"tc_neutro": {"primario_a": 50, "secundario_a": 5, "fuente": "Plano prueba"},
           "tp": {"secundario_v": 100, "fuente": "Plano prueba"}}
    res = migracion_dex.migrar(s4, ing, ref)
    doc = TeaxDoc(res.teax)
    def value(fn, block, name):
        return doc.current(doc.find_setting(fn, block, name)[0])
    assert float(value("MUCurrent_1ph", "General", "Rated primary current")) == 10
    assert value("MUCurrent_1ph", "General", "Rated secondary current") == "1A"
    assert float(value("MUVoltage_3ph", "VT 3-phase", "Rated secondary voltage")) == 110
    assert float(value("3ph_overcurrent", "Definite-T 1", "Threshold")) == 28.901
    assert float(value("FN0_FGMotor", "Th.repli.rotor", "Starting time")) == 2
    assert float(value("dir_sens_GFP", "3I0> cos/sinφ1", "Min.polar.3I0> for dir.det.")) == .01
    assert float(value("FreqChgRte", "df/dt falling1", "Operate delay")) == 3600
    assert float(value("AppType_SP11#aplicacion", "General", "Min/Max reset each")) == 9
    assert value("AppType_SP11#aplicacion", "General", "Average update interval") == "60 min"
    assert any("4303" in p and "admisibilidad" in p for p in res.pendientes)
    model = teax_model.build(load_bytes("generado.teax", res.teax))
    rows = reporte_pendientes._hallazgos(s4, ing, model)
    assert any("10/1" in r[2] and "50/5" in r[2] and "no lo sobrescribe" in r[2] for r in rows)
    assert any("100 V" in r[2] and "110 V" in r[2] for r in rows)


def test_demanda_no_infiere_subperiodos_no_verificados():
    assert migracion_dex.aplicar_regla("demanda_actualizacion", "60 Min per., 1 Sub.") == "60 min"
    assert migracion_dex.aplicar_regla("demanda_actualizacion", "60 Min per., 4 Sub.") is None


def test_ajuste_general_version_no_soportada_no_deja_copia_parcial(caso_local):
    from digsi_tools import funciones
    _, base, ref, _ = caso_local
    src = TeaxDoc(ref)
    src.find_functions("AppType_SP11#aplicacion")[0].el.set("applicationLibItemVersion", "V12.00.01")
    paso = migracion_dex.Paso("dex", "8313", "7", "", "", "error",
                             clave=("AppType_SP11#aplicacion", "General", "Min/Max reset each", "1", "directo"))
    result, added, errors = funciones.completar_desde_necesidades(base, [("ref", src.to_bytes())], [paso])
    assert errors and not added and result == base


def test_habilitadores_globales_dominan_sin_activar_etapas_off(caso_local):
    from copy import deepcopy
    from digsi_tools.cobertura_origen import construir
    from digsi_tools import funciones
    s4, base, ref, inicial = caso_local
    plantilla, _, errores = funciones.completar_desde_necesidades(base, _fuentes_estructura(ref), inicial.pasos)
    assert not errores
    s4 = deepcopy(s4)
    for a in ("1201", "5401", "3101"):
        s4.param(a).value = "OFF"
    res = migracion_dex.migrar(s4, {}, plantilla)
    doc = TeaxDoc(res.teax)
    for fn, block in (("3ph_overcurrent", "Definite-T 1"), ("UFQP", "Stage 1"),
                      ("dir_sens_GFP", "V0> 1"), ("dir_sens_GFP", "3I0> cos/sinφ1")):
        assert doc.current(doc.find_setting(fn, block, "Mode")[0]).lower() == "off"
    s4.param("5401").value = "ON"
    s4.param("3101").value = "ON"
    res = migracion_dex.migrar(s4, {}, plantilla)
    doc = TeaxDoc(res.teax)
    assert doc.current(doc.find_setting("UFQP", "Stage 1", "Mode")[0]).lower() == "on"
    assert doc.current(doc.find_setting("UFQP", "Stage 2", "Mode")[0]).lower() == "off"
    assert doc.current(doc.find_setting("dir_sens_GFP", "V0> 1", "Mode")[0]).lower() == "on"
    cov = construir(s4, res)["Parámetros de origen"]
    assert cov[cov['dirección'] == '5401'].iloc[0]['estado'] == 'Escrito mediante reglas'
    assert migracion_dex.aplicar_regla("habilitar", "opción desconocida | ON") is None
    assert migracion_dex.aplicar_regla("habilitar", "Enabled | ON | ON - overfrequency stage") is None


def test_escala_y_ajustes_latentes_no_se_heredan(caso_local):
    from copy import deepcopy
    s4, base, _, _ = caso_local
    s4 = deepcopy(s4)
    s4.param("1101").value = "4.16"
    s4.param("1203").value = "0.23"
    s4.param("1220").value = "True RMS"
    s4.param("0127").value = "Disabled"
    s4.param("2703").value = "5"
    res = migracion_dex.migrar(s4, {}, base)
    doc = TeaxDoc(res.teax)
    def v(fn, block, name):
        return doc.current(doc.find_setting(fn, block, name)[0])
    assert float(v("FGType_Breaker_3pol#grupo", "General", "Rated voltage")) == 4160
    assert float(v("MUVoltage_3ph", "VT 3-phase", "Rated primary voltage")) == 3300
    assert float(v("3ph_overcurrent", "Definite-T 2", "Operate delay")) == .23
    assert v("3ph_overcurrent", "Definite-T 2", "Method of measurement") == "TrueRMS"
    assert v("3ph_overcurrent", "Definite-T 2", "Mode").lower() == "off"
    assert v("Gnd_overcurrent", "Definite-T 2", "Mode").lower() == "off"
