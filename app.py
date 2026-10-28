"""Interfaz: streamlit run app.py"""
from __future__ import annotations

import json
import time
from collections import Counter

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from digsi_tools import (aceptacion, auditoria, digsi4, digsi4_csv, export, flujos, gemini, ia, mapping, migracion_dex, trabajos,
                         migracion_export, planos, planos_ai, planos_vision, report_render, reporte_pendientes,
                         teax_diff,
                         teax_model, teax_report)
from digsi_tools.loaders import load_bytes
from digsi_tools.migration import migrate

st.set_page_config(page_title="DIGSI 4 → 5 | Comparador", page_icon="⚡", layout="wide")
st.title("⚡ Herramientas DIGSI")

tab_mig, tab_diff = st.tabs(["Migración DIGSI 4 → DIGSI 5", "Comparar archivos DIGSI 5 (.teax)"])

# --------------------------------------------------------------------------- Migración
def ui_hoja() -> None:
    c1, c2 = st.columns(2)
    with c1:
        f_s4 = st.file_uploader("Ajustes SIPROTEC 4 (XRIO, XML, TXT, CSV)",
                                type=["xrio", "xml", "txt", "csv", "tsv"], key="s4")
    with c2:
        f_planos = st.file_uploader("Planos (PDF, DXF, DWG, imágenes)", accept_multiple_files=True,
                                    type=["pdf", "dxf", "dwg", "txt", "png", "jpg", "jpeg", "tif", "tiff"],
                                    key="planos")

    with st.expander("Opciones"):
        familias = mapping.available_families()
        familia_sel = st.selectbox("Familia de mapeo", ["(automática)"] + familias)
        usar_ia = st.checkbox("Interpretar planos con Google Gemini (los planos se envían a Google)",
                              value=False)
        ia_todos = st.radio("Archivos a enviar a Gemini", ["Solo los que no tienen texto (escaneados)", "Todos"],
                            horizontal=True, disabled=not usar_ia)
        ia_key = st.text_input("GOOGLE_API_KEY", type="password", value="",
                               help="Vacío = usar la variable de entorno GOOGLE_API_KEY / GEMINI_API_KEY",
                               disabled=not usar_ia)
        ia_model = st.text_input("Modelo Gemini", value=planos_ai.DEFAULT_MODEL, disabled=not usar_ia)

    if st.button("Migrar", type="primary", disabled=f_s4 is None):
        with st.spinner("Leyendo ajustes y planos…"):
            device = digsi4.parse(load_bytes(f_s4.name, f_s4.getvalue()))
            files = [(f.name, f.getvalue()) for f in (f_planos or [])]
            info = planos.analyze(files) if files else None
            errores_ia = []
            if info is not None and usar_ia:
                if not (ia_key or planos_ai.api_key()):
                    st.warning("Falta GOOGLE_API_KEY: se usan solo las reglas locales.")
                else:
                    errores_ia = planos_ai.enrich(info, files, ia_model, ia_key or None,
                                                  only_without_text=ia_todos.startswith("Solo"))
            res = migrate(device, info, None if familia_sel.startswith("(") else familia_sel)
            st.session_state["mig"] = (res, info, errores_ia)
            entradas = {f_s4.name: f_s4.getvalue(), **{f'planos/{n}': d for n, d in files}}
            st.session_state["mig_carpeta"] = trabajos.guardar_hoja(
                res.device.model or f_s4.name, entradas, export.migration_excel(res, info), export.migration_xrio(res))

    if "mig" in st.session_state:
        res, info, errores_ia = st.session_state["mig"]
        if st.session_state.get("mig_carpeta"):
            mostrar_carpeta(st.session_state["mig_carpeta"])
        for e in errores_ia:
            st.error(f"Gemini: {e}")
        if not res.filas:
            st.error("No se encontraron ajustes en el archivo. Si es un formato distinto, envía un ejemplo.")
        frames = export.migration_frames(res, info)
        filas = pd.DataFrame([vars(f) for f in res.filas])
        m = st.columns(5)
        m[0].metric("Equipo S4", res.device.model or "?")
        m[1].metric("Sugerencia S5", res.sugerencia_s5)
        m[2].metric("Mapeados", int((filas.get("estado") == "Mapeado").sum()) if not filas.empty else 0)
        m[3].metric("A revisar", int((filas.get("estado") == "Revisar").sum()) if not filas.empty else 0)
        m[4].metric("Sin mapeo", int((filas.get("estado") == "Sin mapeo").sum()) if not filas.empty else 0)

        val = frames["Validaciones"]
        if not val.empty:
            st.subheader("Validaciones")
            icon = {"OK": "✅", "Error": "❌", "Advertencia": "⚠️", "Info": "ℹ️"}
            for _, v in val.iterrows():
                st.write(f"{icon.get(v.severidad, '')} **{v.tema}** — {v.detalle}")

        for name in ("Ajustes migrados", "Sin mapeo", "Hallazgos planos"):
            if name in frames:
                with st.expander(f"{name} ({len(frames[name])})", expanded=name == "Ajustes migrados"):
                    st.dataframe(frames[name], use_container_width=True, hide_index=True)

        base = (res.device.model or "equipo").replace("/", "_")
        d1, d2 = st.columns(2)
        d1.download_button("⬇ Hoja de migración (Excel)", export.migration_excel(res, info),
                           f"migracion_{base}.xlsx", type="primary")
        d2.download_button("⬇ XRIO con valores migrados", export.migration_xrio(res), f"migracion_{base}.xrio")
        st.caption("Las tablas de mapeo están en la carpeta `mappings/` y se pueden editar con Excel (separador `;`).")



def mostrar_carpeta(carpeta) -> None:
    st.success(f"📁 Todo quedó guardado en: `{carpeta}`")
    st.download_button("⬇ Descargar la carpeta completa (.zip)", trabajos.zip_carpeta(carpeta),
                       f"{carpeta.name}.zip", type="primary", key=f"zip_{carpeta.name}")


@st.cache_data(show_spinner=False)
def _modo_plantilla(data: bytes) -> tuple[str, str]:
    from digsi_tools.teax_writer import TeaxDoc
    return TeaxDoc(data).modo_valores()


def ui_dex() -> None:
    st.caption("Lee el CSV exportado por DIGSI 4 (y el .dex), extrae la ingeniería de los planos con Gemini y "
               "escribe los ajustes y el enrutamiento sobre una plantilla .teax del equipo SIPROTEC 5. "
               "Opcional: compara el resultado con un .teax de referencia (prueba de aceptación). "
               "Cada migración crea su carpeta en `trabajos/migraciones/`.")
    c1, c2 = st.columns(2)
    f_csv = c1.file_uploader("Exportación DIGSI 4 (.csv) — obligatoria: ajustes y matriz", type=["csv", "txt"], key="d_csv")
    f_dex = c1.file_uploader(".dex del equipo (opcional: MLFB, firmware, IEC 61850)", type=["dex"], key="d_dex")
    f_tpl = c2.file_uploader("Plantilla SIPROTEC 5 (.teax)", type=["teax", "xml"], key="d_tpl")
    f_ref = c2.file_uploader("Referencia terminada: estructura y comparación (.teax, opcional)", type=["teax", "xml"], key="d_ref")
    st.caption("Con una referencia, se incorporan automáticamente las funciones ausentes que necesitan los "
               "ajustes de origen. Las etapas o variantes que aún no pueden incorporarse se detallan en el informe.")
    f_pl = st.file_uploader("Planos (PDF)", type=["pdf"], accept_multiple_files=True, key="d_pl")
    f_js = st.file_uploader("…o ingeniería ya revisada (.json)", type=["json"], key="d_js")
    f_docs = st.file_uploader("Documentos de referencia (opcional: informe de homologación, etc.)",
                              type=["pdf", "docx", "xlsx"], accept_multiple_files=True, key="d_docs")
    if f_tpl:
        modo, evid = _modo_plantilla(f_tpl.getvalue())
        msg = {"secundario": "Plantilla en **valores secundarios**: los ajustes del S4 se escriben tal cual.",
               "primario": "Plantilla en **valores primarios**: cada umbral se convierte con la relación de su "
                           "TC/TP (fases 0204/0205, tierra 0217/0218, TP 0202/0203).",
               "desconocido": "No se pudo determinar si la plantilla está en valores primarios o secundarios."}[modo]
        (st.warning if modo == "desconocido" else st.caption)(f"{msg} ({evid})")
    with st.expander("Opciones"):
        objetivo = st.text_input("Partida / equipo objetivo en los planos", value="")
        usar_conv = st.checkbox("Aplicar convenciones EESS (solo para ese caso de ingeniería)", value=False)
        st.caption("Por defecto se conservan los valores de DIGSI 4. Las diferencias con los planos se registran "
                   "en el informe. Activar convenciones EESS puede sustituir valores de origen.")

    # Paso 1: ingeniería de planos (Gemini o JSON) -> revisable
    if st.button("1 · Leer planos", disabled=not (f_pl or f_js)):
        st.session_state.pop("ing_ext", None)
        if f_js:
            st.session_state["ing"] = f_js.getvalue().decode("utf-8")
        else:
            if not gemini.api_key():
                st.error("Falta GOOGLE_API_KEY (archivo .env o variable de entorno).")
                return
            s4tmp = digsi4_csv.load_csv_bytes(f_csv.getvalue()) if f_csv else None
            obj = objetivo or (s4tmp.device if s4tmp else "")
            with st.status("Leyendo planos con Gemini…", expanded=True) as status:
                try:
                    cons, ext, stats = flujos.leer_planos([(f.name, f.getvalue()) for f in f_pl], obj, log=st.write)
                    st.session_state["ing"] = json.dumps(cons, ensure_ascii=False, indent=2)
                    st.session_state["ing_ext"] = (ext, stats)
                    status.update(label=f"Planos leídos ({len(stats)} requests a Gemini)", state="complete")
                except Exception as exc:
                    status.update(label="Error al leer planos", state="error")
                    st.error(str(exc))
                    return
    ing_txt = st.text_area("Ingeniería extraída de los planos (revisar y corregir antes de migrar)",
                           st.session_state.get("ing", "{}"), height=260)

    # Paso 2: generar .teax + carpeta de la migración
    if not f_csv:
        st.info("Para migrar falta la **exportación CSV de DIGSI 4** del equipo (ajustes de todos los grupos y la "
                "matriz de configuración). El .dex guarda los ajustes en un formato binario cuyos decimales y textos "
                "de opciones están en el driver del equipo de DIGSI 4, no en el archivo; por eso solo se usa para "
                "MLFB, firmware e IEC 61850. Exporta el CSV desde DIGSI 4 con el equipo abierto, igual que "
                "721-PP-012M.csv." + (" Ya cargaste el .dex: con el CSV se completa." if f_dex else ""))
    elif not f_tpl:
        st.info("Falta la plantilla SIPROTEC 5 (.teax) del equipo destino.")
    if st.button("2 · Generar .teax", type="primary", disabled=not (f_csv and f_tpl)):
        try:
            ing = json.loads(ing_txt or "{}")
        except json.JSONDecodeError as exc:
            st.error(f"JSON de ingeniería inválido: {exc}")
            return
        ext, stats = st.session_state.get("ing_ext", (None, None))
        f = lambda u: (u.name, u.getvalue()) if u else None
        with st.spinner("Migrando y generando informes…"):
            try:
                st.session_state["mig_dex"] = flujos.ejecutar_migracion(
                    f(f_csv), f(f_tpl), ing, f(f_dex), f(f_ref), [f(x) for x in (f_pl or [])], ext, stats, usar_conv,
                    documentos=[f(x) for x in (f_docs or [])])
            except (migracion_dex.ModoValoresDesconocido, migracion_dex.EntradaNoCompatible) as exc:
                st.session_state.pop("mig_dex", None)
                st.error(str(exc))
                return

    if "mig_dex" in st.session_state:
        r = st.session_state["mig_dex"]
        res, ac = r.res, r.ac
        mostrar_carpeta(r.carpeta)
        if res.funciones_agregadas:
            st.info("Funciones incorporadas desde la referencia: "
                    + ", ".join(a.nombre for a in res.funciones_agregadas))
        for error in res.errores_funciones:
            st.error("No se pudo completar la estructura: " + error)
        aplic = sum(p.estado == "aplicado" for p in res.pasos)
        m = st.columns(4)
        m[0].metric("Ajustes escritos", aplic)
        m[1].metric("No aplicados", sum(p.estado not in ("aplicado", "no aplica") for p in res.pasos))
        m[2].metric("Rutas BI/BO/LED", sum(p.estado == "aplicado" for p in res.rutas))
        if ac is not None:
            m[3].metric("Aceptación", "APROBADA" if ac.aprobada else "NO APROBADA",
                        f"{ac.ajustes_iguales}/{ac.ajustes_comparados} ajustes iguales")
            for item in ac.items:
                if item.clase == "no comparable":
                    st.warning(item.detalle)
        d0, d1, d2, d3 = st.columns(4)
        d0.download_button("⬇ Informe de migración (Word)", report_render.to_docx(r.rep_mig),
                           f"informe_migracion_{r.equipo}.docx", type="primary")
        d1.download_button("⬇ .teax generado", res.teax, f"{r.equipo}_migrado.teax")
        d2.download_button("⬇ Detalle de migración (Excel)", r.excel, f"informe_migracion_{r.equipo}.xlsx")
        d3.download_button("⬇ Pendientes, hallazgos y mejoras (Word)", report_render.to_docx(r.rep_pend),
                           f"pendientes_y_mejoras_{r.equipo}.docx")
        if r.auditoria is not None:
            ra = r.auditoria.resumen
            if ra.get("Escrito ≠ recalculado", 0) or ra.get("Cambios de la referencia no cubiertos", 0):
                st.warning("La auditoría encontró ajustes a revisar (ver auditoria_ajustes.xlsx en la carpeta).")
            with st.expander("🔎 Auditoría de ajustes", expanded=False):
                st.dataframe(pd.DataFrame(list(ra.items()), columns=["Control", "Cantidad"]),
                             use_container_width=True, hide_index=True)
                st.download_button("⬇ Auditoría de ajustes (Excel)", auditoria.excel(r.auditoria),
                                   f"auditoria_ajustes_{r.equipo}.xlsx")
        if r.hallazgos_altos:
            st.warning(f"{len(r.hallazgos_altos)} hallazgos críticos/altos entre planos y configuración (ver reporte):")
            st.dataframe(pd.DataFrame(r.hallazgos_altos, columns=["Severidad", "Tema", "Hallazgo", "Evidencia", "Recomendación"]),
                         use_container_width=True, hide_index=True)
        if ac is not None and ac.no_explicadas:
            st.error(f"{len(ac.no_explicadas)} diferencias sin explicar frente a la referencia:")
            st.dataframe(pd.DataFrame([vars(i) for i in ac.no_explicadas]), use_container_width=True, hide_index=True)
        sh = migracion_export.frames(res, ac, {"Equipo": r.equipo}, {})
        for name in ("Acciones en DIGSI 5", "Pendientes", "Ajustes migrados", "Enrutamiento"):
            if name in sh:
                with st.expander(f"{name} ({len(sh[name])})", expanded=name == "Acciones en DIGSI 5"):
                    st.dataframe(sh[name], use_container_width=True, hide_index=True)
        st.caption("Importar el .teax en DIGSI 5 y revisar las 'Acciones en DIGSI 5' (funciones a agregar, quitar o reemplazar).")


with tab_mig:
    modo = st.radio("Modo", ["DIGSI 4 (.dex + CSV) + planos → .teax DIGSI 5", "Hoja de migración (XRIO / TXT / CSV)"],
                    horizontal=True)
    if modo.startswith("DIGSI 4 (.dex"):
        ui_dex()
    else:
        ui_hoja()

# --------------------------------------------------------------------------- Comparador
with tab_diff:
    c1, c2 = st.columns(2)
    fa = c1.file_uploader("Archivo A (referencia)", key="a")
    fb = c2.file_uploader("Archivo B (a comparar)", key="b")

    with st.expander("Opciones"):
        ignore_txt = st.text_area("Ignorar rutas que coincidan con (una expresión regular por línea)",
                                  "\n".join(teax_diff.DEFAULT_IGNORE), height=100)
        tol = st.number_input("Tolerancia relativa para números", value=5e-5, format="%.0e",
                              help="DIGSI guarda float32 y algunos valores calculados: 4.51 = 4.5099997; 23.093 = 23.0933.")
        cmp_ia = st.checkbox("Agregar análisis narrativo con Google Gemini (se envía el informe, no los archivos)")
        cmp_key = st.text_input("GOOGLE_API_KEY ", type="password", disabled=not cmp_ia,
                                help="Vacío = usar la variable de entorno GOOGLE_API_KEY / GEMINI_API_KEY")
        cmp_model = st.text_input("Modelo Gemini ", value=planos_ai.DEFAULT_MODEL, disabled=not cmp_ia)

    if st.button("Comparar", type="primary", disabled=not (fa and fb)):
        t0 = time.time()
        narrativa = None
        if cmp_ia:
            if not (cmp_key or planos_ai.api_key()):
                st.warning("Falta GOOGLE_API_KEY: el informe se genera sin análisis narrativo.")
            else:
                def narrativa(rep, md):
                    try:
                        ia.add_narrative(rep, md, cmp_model, cmp_key or None)
                    except Exception as exc:
                        st.error(f"Gemini: {exc}")
        with st.spinner("Comparando… (archivos grandes pueden tardar)"):
            cr = flujos.ejecutar_comparacion((fa.name, fa.getvalue()), (fb.name, fb.getvalue()),
                                             ignore_txt.splitlines(), tol, narrativa)
        st.session_state["diff"] = (cr.rows, fa.name, fb.name, cr.kind, time.time() - t0, cr.rep, cr.carpeta)

    if "diff" in st.session_state:
        rows, na, nb, kind, secs, rep, carpeta = st.session_state["diff"]
        mostrar_carpeta(carpeta)
        if kind != "xml":
            st.info("Los archivos no son XML: se usó comparación de texto línea a línea.")
        t_inf, t_tab = st.tabs(["📄 Informe", "📊 Tabla de diferencias"])

        with t_inf:
            if rep is None:
                st.info("El informe completo está disponible para archivos DIGSI 5 (.teax / TEA-X). "
                        "Para otros formatos usa la tabla de diferencias.")
            else:
                base_name = f"informe_{nb.rsplit('.', 1)[0]}".replace(" ", "_")
                d1, d2, d3 = st.columns(3)
                d1.download_button("⬇ Word (.docx)", report_render.to_docx(rep), f"{base_name}.docx", type="primary")
                d2.download_button("⬇ HTML", report_render.to_html(rep).encode("utf-8"), f"{base_name}.html")
                d3.download_button("⬇ Markdown", report_render.to_markdown(rep).encode("utf-8"), f"{base_name}.md")
                components.html(report_render.to_html(rep), height=900, scrolling=True)

        with t_tab:
            if not rows:
                st.success("Sin diferencias.")
            else:
                df = export.diff_frame(rows)
                solo_conf = st.toggle("Solo cambios de configuración (ocultar metadatos de versión/plantilla)", value=True)
                base = df[df["relevancia"] == "Configuración"] if solo_conf else df

                cnt = base.groupby(["estado"]).size()
                m = st.columns(4)
                m[0].metric("Modificados", int(cnt.get("Modificado", 0)))
                m[1].metric("Agregados (en B)", int(cnt.get("Agregado", 0)))
                m[2].metric("Eliminados (de A)", int(cnt.get("Eliminado", 0)))
                m[3].metric("Ocultos (metadatos)", int((df["relevancia"] == "Metadato").sum()) if solo_conf else 0,
                            help=f"Tiempo de comparación: {secs:.1f} s")

                resumen = base.groupby(["categoria", "estado"]).size().unstack(fill_value=0)
                orden = ["Ajustes", "Enrutamiento", "Puntos de medida", "Hardware", "Comunicación", "Señales",
                         "Estructura funcional", "HMI", "IEC 61850"]
                resumen = resumen.reindex([c for c in orden if c in resumen.index] +
                                          sorted(c for c in resumen.index if c not in orden))
                st.dataframe(resumen, use_container_width=True)

                f1, f2, f3 = st.columns([1, 2, 2])
                estados = f1.multiselect("Estado", ["Modificado", "Agregado", "Eliminado"],
                                         ["Modificado", "Agregado", "Eliminado"])
                cats = list(resumen.index)
                sel = f2.multiselect("Categoría", cats, [c for c in ("Ajustes", "Enrutamiento") if c in cats])
                buscar = f3.text_input("Buscar (elemento o valor)")
                view = base[base["estado"].isin(estados)]
                if sel:
                    view = view[view["categoria"].isin(sel)]
                if buscar:
                    mask = view.apply(lambda r: buscar.lower() in " ".join(map(str, r.values)).lower(), axis=1)
                    view = view[mask]
                st.caption(f"{len(view)} de {len(df)} diferencias" + (" (se muestran 5000)" if len(view) > 5000 else ""))
                st.dataframe(view.head(5000), use_container_width=True, hide_index=True,
                             column_config={"elemento": st.column_config.TextColumn(width="large"),
                                            "valor_a": st.column_config.TextColumn(f"A: {na}"),
                                            "valor_b": st.column_config.TextColumn(f"B: {nb}"),
                                            "ruta": st.column_config.TextColumn("ruta técnica")})
                st.download_button("⬇ Exportar diferencias (Excel)", export.diff_excel(rows, na, nb),
                                   "diferencias.xlsx", type="primary")
