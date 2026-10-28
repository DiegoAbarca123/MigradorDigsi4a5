"""Informe de migración (Word / HTML): qué se migró, desde dónde, cómo se verificó y qué falta.

Es el documento de entrega de cada migración. Resume en lenguaje de ingeniería lo que está en detalle en
informe_migracion.xlsx (origen de cada valor), auditoria_ajustes.xlsx (verificación) y pendientes_y_mejoras.
"""
from __future__ import annotations

import datetime as dt
from collections import defaultdict

from .aceptacion import Aceptacion
from .digsi4_csv import S4Csv
from .migracion_dex import Resultado
from .teax_report import Report

# Regla de la tabla de mapeo -> descripción para el informe
REGLAS = {
    "directo": "copia directa", "exacto": "cálculo exacto", "enum": "equivalencia de opción",
    "onoff": "on/off", "limitar": "ajustado al rango S5", "inf_si": "∞ → operación bloqueada",
    "finito": "valor finito", "inf_max": "∞ → máximo del rango", "kv_a_v": "kV → V", "min_a_s": "min → s",
    "pct_a_pu": "% → p.u.", "div_sqrt3": "÷ √3", "si_existe": "si existe en S4", "enum_rtd_mode": "tipo de RTD",
    "habilitar": "habilitadores globales y estado de etapa",
    "habilitar_finito": "habilitadores globales y umbral finito",
    "metodo_direccional": "característica y método direccional",
    "solo_inactivo": "umbral infinito → etapa inactiva",
    "curva_iec": "selección de familia IEC y curva S4",
    "dfdt_descendente": "selección de df/dt descendente y habilitación S4",
    "grupo_unico": "grupo A único → grupo 1 fijo",
    "celsius_si": "Celsius en contexto de unidades SI verificado",
    "umbral_etapa": "umbral finito; infinito representado mediante etapa Off",
    "habilitar_sobrefrecuencia": "habilitación global y selección de etapa de sobrefrecuencia",
    "habilitar_subfrecuencia": "habilitación global y selección de etapa de subfrecuencia",
    "habilitar_inversa_iec": "habilitación de etapa inversa para familia IEC",
}

FUENTES = {"dex": ".dex / CSV DIGSI 4", "plano": "planos", "derivado": "derivado de otros ajustes",
           "convención": "convención EESS"}


def _regla(r: str) -> str:
    base = r.split("(")[0]
    return REGLAS.get(base, r if len(r) < 30 else base)


def _clave_regla(p) -> str:
    return p.clave[4] if p.clave and len(p.clave) > 4 else ""


def _partes(destino: str) -> tuple[str, str]:
    """'MUCurrent_3ph > CT 3-phase > Rated primary current' -> ('CT 3-phase', 'Rated primary current')."""
    xs = [x.strip() for x in destino.split(">")]
    return (xs[-2] if len(xs) > 2 else "", xs[-1])


def _origen(o: str) -> str:
    """Origen legible: 'lit:0.3' -> 'valor fijo 0.3'; '*' -> '×' (evita que se lea como cursiva)."""
    if o.startswith("lit:"):
        return f"valor fijo {o[4:]}"
    if o.startswith("estado:"):
        return "Combinación S4: " + o[7:].replace("&", " + ")
    return o.replace("*", "×")


def _destino_legible(p) -> str:
    """'Motor 1 > 49 Th.overl.-A 1 > Thermal time constant' en vez del tipo interno de la función."""
    blk, ajuste = _partes(p.destino)
    fn = (p.detalle or "").split(" · ")[0].strip()
    return " > ".join(x for x in (fn, blk, ajuste) if x)


def _ing_rows(ing: dict) -> list[list[str]]:
    rows = []
    nombres = {"tc_fases": "TC de fases", "tc_neutro": "TC de neutro / toroidal", "tp": "Transformadores de tensión",
               "motor": "Motor", "contactor": "Contactor", "fusible": "Fusibles"}
    for k, v in ing.items():
        if k.startswith("_") or not isinstance(v, dict):
            continue
        datos = "; ".join(f"{a.replace('_', ' ')}: {b}" for a, b in v.items() if a != "fuente" and b not in (None, ""))
        rows.append([nombres.get(k, k.replace("_", " ")), datos, str(v.get("fuente", ""))])
    return rows


def build(res: Resultado, ac: Aceptacion | None, s4: S4Csv, info: dict, ing: dict, au=None, rep_pend=None,
          gemini_stats: list[dict] | None = None, planos: list[str] | None = None,
          documentos: list[str] | None = None, teax_name: str = "") -> Report:
    equipo = s4.device or "equipo"
    rep = Report(f"Informe de migración {equipo}: SIPROTEC 4 → SIPROTEC 5",
                 f"{equipo} — {info.get('MLFB', '')} {info.get('Firmware', '')} (DIGSI 4)".strip(),
                 f"{teax_name or 'configuración generada'} (DIGSI 5, plantilla {info.get('Plantilla', '')})",
                 dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
    nombres_s4 = {p.base: p.name for p in s4.params}
    aplic = [p for p in res.pasos if p.estado == "aplicado"]
    no_aplic = [p for p in res.pasos if p.estado not in ("aplicado", "no aplica")]
    rutas = [p for p in res.rutas if p.estado == "aplicado"]
    ar = au.resumen if au is not None else {}
    h1 = au.hojas.get("Migrados vs referencia") if au is not None else None
    control = {}
    if h1 is not None and not h1.empty:
        for _, r in h1.iterrows():
            control[(str(r["origen"]), str(r["destino"]))] = (str(r["control vs CSV"]), str(r["vs referencia"]))
    hallazgos = []
    if rep_pend is not None:
        hallazgos = [h for sec in rep_pend.sections if sec.title.startswith("Hallazgos")
                     for k, t in sec.blocks if k == "table" for h in t.rows]
    criticos = [h for h in hallazgos if h[0] in ("Crítico", "Alto")]
    estructurales = [i for i in ac.items if i.clase == "estructural"] if ac is not None else []
    sin_motivo = ar.get("  de ellos sin motivo (revisar)", 0)
    distintos = ar.get("Escrito ≠ recalculado", 0)
    from .cobertura_origen import construir
    hojas_cobertura = construir(s4, res)
    cobertura = hojas_cobertura["Parámetros de origen"]
    escritos_origen = (int((cobertura["estado"] == "Escrito mediante reglas").sum())
                       if not cobertura.empty else 0)
    pendientes_origen = len(s4.params) - escritos_origen

    # ------------------------------------------------------------------ 1. Resumen
    s = rep.add("Resumen ejecutivo")
    por_fuente = defaultdict(int)
    for p in aplic:
        por_fuente[p.fuente] += 1
    s.ul([
        f"Equipo de origen: **{equipo}**, {info.get('MLFB', '')}, firmware {info.get('Firmware', '') or 'no indicado'}.",
        f"Plantilla SIPROTEC 5: **{info.get('Plantilla', '')}**" +
        (f"; referencia de comparación: {info.get('Referencia')}" if info.get("Referencia") else "") + ".",
        f"Ajustes escritos: **{len(aplic)}** (" + ", ".join(f"{FUENTES.get(k, k)}: {v}" for k, v in
                                                       sorted(por_fuente.items(), key=lambda x: -x[1])) + ").",
        f"Rutas de entradas, salidas y LED escritas: **{len(rutas)}**.",
        f"Inventario completo de origen: **{len(s4.params)} parámetros**, "
        f"**{escritos_origen}** con reglas de escritura y **{pendientes_origen}** sin transferencia completa "
        "mediante reglas. Incluye parámetros que solo intervienen como condición en una regla conjunta; "
        "no acredita transferencia individual completa, equivalencia funcional ni admisibilidad de rangos.",
        (f"Cobertura de parámetros mediante reglas: **{100 * escritos_origen / len(s4.params):.1f} %**. "
         "Mide participación en reglas aplicadas, no el porcentaje de migración completa; "
         "no incluye la validación integral de rutas, CFC ni importación en DIGSI 5."
         if s4.params else "Cobertura de parámetros: sin inventario de origen."),
        (f"Verificación: **{ar.get('OK frente al CSV (recalculado)', 0)}/{ar.get('Reglas auditadas', 0)}** ajustes "
         f"coinciden con el valor recalculado desde el CSV de DIGSI 4; **{distintos}** distintos." if ar else
         "Verificación: sin auditoría."),
        *([f"Comparación con la referencia: **{'APROBADA' if ac.aprobada else 'NO APROBADA'}** "
           f"({ac.ajustes_iguales}/{ac.ajustes_comparados} ajustes comunes iguales; las diferencias están "
           f"clasificadas en «Comparación con la configuración de referencia»)."] if ac is not None else []),
        f"Hallazgos críticos o altos para revisar: **{len(criticos)}**; acciones estructurales en DIGSI 5: "
        f"**{len(estructurales)}**; parámetros del inventario sin transferencia completa: **{pendientes_origen}**.",
    ])
    if ac is not None:
        for item in ac.items:
            if item.clase == "no comparable":
                s.note(item.detalle)
    lista = (distintos == 0 and sin_motivo == 0 and pendientes_origen == 0 and not criticos and not estructurales
             and not res.pendientes and not res.errores_funciones
             and all(p.estado in ("aplicado", "no aplica") for p in res.pasos + res.rutas)
             and (ac is None or ac.aprobada))
    s.p("**Conclusión:** " + (
        "las verificaciones automáticas no detectaron pendientes. Falta comprobar la importación y el funcionamiento "
        "en DIGSI 5; este informe no confirma esa validación."
        if lista else
        "la migración está incompleta o tiene diferencias, hallazgos o comparaciones pendientes. "
        "Los ajustes escritos y verificados no acreditan la configuración completa. Revisar los pendientes, "
        "las acciones estructurales y la auditoría antes de realizar una importación de prueba en DIGSI 5."))

    # ------------------------------------------------------------------ 2. Fuentes
    s = rep.add("Fuentes de información")
    filas = [["Configuración DIGSI 4", "CSV de ajustes y matriz" + (" + .dex" if info.get("Firmware") else ""),
              "El CSV aporta ajustes y matriz; el DEX aporta metadatos. Las rutas de la matriz no se traducen automáticamente."],
             ["Plantilla DIGSI 5", info.get("Plantilla", ""),
              f"Estructura del equipo SIPROTEC 5 (funciones, E/S). Valores {res.modo_valores}s"
              + (" (umbrales convertidos con la relación de cada TC/TP)" if res.modo_valores == "primario" else "")
              + (f": {res.evidencia_modo}" if res.evidencia_modo else "")]]
    if info.get("MLFB DEX") and info.get("MLFB DEX") != info.get("MLFB"):
        filas.append(["Identidad de origen", f"CSV: {info.get('MLFB')} / DEX: {info.get('MLFB DEX')}",
                      "Diferencia de MLFB: comprobar que se trate del mismo equipo y revisión."])
    if info.get("Referencia"):
        filas.append(["Referencia", info["Referencia"],
                      "Comparación y fuente de estructura cuando falta; los valores escritos proceden de S4. "
                      "Los valores heredados no sobrescritos requieren revisión."])
    fuentes_estructura = sorted({f.origen for f in res.funciones_agregadas
                                if f.origen and f.origen != info.get("Referencia")})
    if fuentes_estructura:
        filas.append(["Biblioteca estructural", ", ".join(fuentes_estructura),
                      "Exportaciones reales archivadas en entradas/biblioteca_estructura; "
                      "aportan funciones y etapas, no sustituyen los valores S4 ni la referencia de comparación."])
    if planos:
        filas.append(["Planos", ", ".join(planos), "TC, TP, entradas/salidas cableadas, datos del motor"])
    if documentos:
        filas.append(["Documentos", ", ".join(documentos), "Adjuntos de referencia; su contenido no se compara automáticamente en esta ejecución"])
    if info.get("Convenciones") == "sí":
        filas.append(["Convenciones", "convenciones/EESS_7SK82_motor*.csv",
                      "Decisiones que no salen del .dex (estándar de EESS); cada una queda marcada"])
    s.table(["Fuente", "Archivo", "Uso"], filas)
    if gemini_stats:
        ok = [g for g in gemini_stats if g["ok"]]
        s.p(f"Lectura de planos con IA: {len(gemini_stats)} requests, {len(ok)} correctas; modelos: "
            f"{', '.join(sorted({g['modelo'] for g in ok})) or 'ninguno'}. El resultado está en ingenieria_planos.json.")

    # ------------------------------------------------------------------ funciones copiadas (experimental)
    if getattr(res, "funciones_agregadas", None) or getattr(res, "errores_funciones", None):
        s = rep.add("Funciones agregadas desde otros .teax (EXPERIMENTAL)")
        s.p("La plantilla no tenía estas funciones. Se copiaron de otro .teax real con sus interacciones (disparo), "
            "menú del display y bloque LLN0, con identificadores nuevos. **Antes de usar el archivo:** importarlo en "
            "DIGSI 5, ejecutar *Check consistency* y verificar que cada función aparezca y que su *Operate* esté "
            "conectado a la lógica de disparo del interruptor.")
        for fa in res.funciones_agregadas:
            s.h3(f"{fa.nombre} (desde {fa.origen})")
            s.ul([f"Copiado: {c}" for c in fa.copiado] + [f"**Revisar:** {w}" for w in fa.avisos])
        if res.errores_funciones:
            s.h3("No agregadas")
            s.ul(res.errores_funciones)

    # ------------------------------------------------------------------ etapas de la plantilla fuera del S4
    if getattr(res, "fuera_s4", None):
        s = rep.add("Protecciones de la plantilla que no están en el S4")
        s.p("Lo que manda es la configuración del equipo en servicio (.dex + CSV). Estas etapas de protección venían "
            "en la plantilla pero no tienen equivalente en el S4 (la migración no escribió ningún ajuste de ellas): "
            "quedan en **Off**. Si no se van a usar, borrarlas en DIGSI 5.")
        s.table(["Función", "Etapa", "Mode en la plantilla", "Mode migrado"],
                [[fn, b, antes, "Off"] for fn, b, antes in res.fuera_s4])

    # ------------------------------------------------------------------ 3. Datos del sistema
    filas = _ing_rows(ing)
    if filas:
        s = rep.add("Datos del sistema (planos)")
        s.p("Los planos se utilizan para contrastar y documentar discrepancias. Los ajustes de origen "
            "DIGSI 4 tienen prioridad; estos datos de planos no sustituyen automáticamente los valores migrados.")
        s.table(["Elemento", "Datos", "Fuente en planos"], filas)
        for k, titulo in (("entradas_binarias", "Entradas binarias cableadas"), ("salidas_binarias", "Salidas binarias cableadas")):
            if ing.get(k):
                s.h3(titulo)
                s.table(["N°", "Señal", "Fuente"], [[str(x.get("numero", "")), x.get("senal", ""), x.get("fuente", "")]
                                                     for x in ing[k]])

    # ------------------------------------------------------------------ 4. Ajustes migrados
    s = rep.add("Ajustes migrados por función")
    s.p("Cada fila indica la dirección de origen en DIGSI 4, la regla de conversión y el valor escrito. "
        "*Control* compara lo escrito con el valor recalculado desde el CSV de DIGSI 4.")
    grupos: dict[str, list] = defaultdict(list)
    for p in aplic:
        grupos[(p.detalle or p.destino.split(">")[0]).split(" · ")[0].strip()].append(p)
    for fn in sorted(grupos):
        s.h3(fn)
        rows = []
        for p in grupos[fn]:
            blk, ajuste = _partes(p.destino)
            orig = _origen(p.origen)
            nombre = nombres_s4.get(p.origen.lstrip("0").rstrip("A"), "") if p.fuente == "dex" else FUENTES.get(p.fuente, p.fuente)
            aviso = p.detalle.split(" · ", 1)[1] if " · " in p.detalle else ""
            ctl = control.get((p.origen, p.destino), ("", ""))[0]
            rows.append([f"{orig} {nombre}".strip(), p.valor_origen, f"{blk} > {ajuste}" if blk else ajuste, p.valor,
                         _regla(_clave_regla(p)), ctl or "—", "; ".join(x for x in (p.nota, aviso) if x)])
        s.table(["Origen S4", "Valor S4", "Ajuste S5", "Valor escrito", "Regla", "Control", "Nota"], rows)

    # ------------------------------------------------------------------ 5. Adaptaciones
    s = rep.add("Ajustes adaptados a SIPROTEC 5")
    s.p("Valores que no se copian tal cual: cambios de unidad, ∞, límites de rango y equivalencias de opciones.")
    adapt = [p for p in aplic if _clave_regla(p).split("(")[0] not in ("directo", "", "exacto", "onoff")
             or "ajustado" in control.get((p.origen, p.destino), ("", ""))[0]]
    s.table(["Origen S4", "Valor S4", "Ajuste S5", "Valor escrito", "Conversión"],
            [[_origen(p.origen), p.valor_origen, _destino_legible(p), p.valor,
              control.get((p.origen, p.destino), ("", ""))[0] if "ajustado" in
              control.get((p.origen, p.destino), ("", ""))[0] else _regla(_clave_regla(p))] for p in adapt])
    conv = [p for p in aplic if p.fuente == "convención"]
    if conv:
        s.h3("Convenciones aplicadas (no provienen del .dex)")
        s.table(["Ajuste S5", "Valor", "Motivo"], [[p.destino, p.valor, p.nota] for p in conv])

    # ------------------------------------------------------------------ 6. No migrados
    s = rep.add("Parámetros DIGSI 4 no migrados")
    if pendientes_origen:
        sin_transferir = cobertura[cobertura["estado"] != "Escrito mediante reglas"]
        if s4.mlfb.startswith("7SJ62"):
            s.p("Revisión del perfil con manuales Siemens: 7SJ62/63/64 V4.6 y 7SK82/85 V06.00. "
                "Las reglas de grupo único, Celsius en SI, familia IEC, selección df/dt descendente y opciones deshabilitadas de "
                "carga en frío e inrush están documentadas en docs/MIGRACION_CON_MANUALES_721.md. "
                "El manual V06 respalda la interpretación funcional; no acredita compatibilidad ni "
                "validación de importación en firmware V11.")
        s.h3("Inventario completo pendiente (incluye configuración y funciones flexibles)")
        s.table(["Dirección", "Parámetro", "Valor S4", "Unidad", "Estado"],
                [[str(r[c]) for c in ("dirección", "parámetro", "valor S4", "unidad", "estado")]
                 for _, r in sin_transferir.iterrows()])
        s.h3("Destinos candidatos de los parámetros pendientes")
        if res.perfil == "7SJ62→7SK82":
            s.p("Propuestas de investigación, no reglas aplicadas ni equivalencias confirmadas. "
                "El catálogo se basa en el caso 721 y su plantilla independiente 724; "
                "la disponibilidad y aplicabilidad deben comprobarse para cada equipo. "
                "No se modifica el TEA-X ni se reduce el número de pendientes por incluir esta tabla. "
                "Base documental: docs/INCORPORACION_PENDIENTES_721.md y "
                "docs/VERIFICACION_DOCUMENTAL_EESS_721.md.")
        else:
            s.p("Los pendientes requieren estudiar la función y los ajustes disponibles en este equipo. "
                "No se extrapola el catálogo del motor 7SJ62 a este perfil. "
                "Las propuestas no acreditan una equivalencia ni modifican el TEA-X.")
        s.table(["Dirección", "Parámetro S4", "Valor S4", "Unidad", "Destino candidato S5",
                 "Estado de propuesta", "Evidencia", "Qué falta verificar o agregar"],
                [[str(r[c]) for c in ("dirección", "parámetro", "valor S4", "unidad",
                  "destino candidato S5", "estado de propuesta", "evidencia de propuesta",
                  "verificación pendiente")] for _, r in sin_transferir.iterrows()])
    if no_aplic:
        s.h3("Reglas que no se pudieron aplicar")
        s.table(["Origen", "Valor", "Destino", "Motivo"], [[p.origen, p.valor_origen, p.destino, p.detalle] for p in no_aplic])
    sin = au.hojas.get("Parámetros S4 no migrados") if au is not None else None
    if sin is not None and not sin.empty:
        rev = sin[sin["motivo"].astype(str).str.startswith("REVISAR")]
        s.p(f"El subconjunto de ajustes sin escritura registrada en la auditoría incluye {len(sin)} parámetros; "
            "el inventario completo anterior incluye además configuración y funciones flexibles. "
            "esto no demuestra que carezcan de equivalente en SIPROTEC 5. "
            f"{len(rev)} quedan sin decisión.")
        s.p("Las justificaciones previas siguientes se conservan como antecedentes: las menciones a "
            "valores por defecto o equivalencia funcional no acreditan transferencia ni validación. "
            "Consultar la tabla de destinos candidatos para las verificaciones pendientes.")
        s.table(["Dirección", "Parámetro", "Valor S4", "Justificación previa (no acredita transferencia)"],
                [[str(r["dirección"]), str(r["parámetro"]), str(r["valor S4"]), str(r["motivo"])] for _, r in sin.iterrows()])

    # ------------------------------------------------------------------ 7. Rutas
    s = rep.add("Enrutamiento de entradas, salidas y LED")
    s.table(["Señal SIPROTEC 5", "Destino", "Fuente", "Justificación"],
            [[p.origen, p.destino, FUENTES.get(p.fuente, p.fuente), p.nota] for p in rutas])
    err_r = [p for p in res.rutas if p.estado != "aplicado"]
    if err_r:
        s.h3("Rutas no aplicadas")
        s.table(["Señal", "Destino", "Motivo"], [[p.origen, p.destino, p.detalle] for p in err_r])

    # ------------------------------------------------------------------ 8. Referencia
    if ac is not None:
        s = rep.add("Comparación con la configuración de referencia")
        res_ac = ac.resumen()
        s.ul([f"{k}: **{v}**" for k, v in res_ac.items()])
        s.p("*calculado por DIGSI*: valores derivados de solo lectura que DIGSI recalcula al importar. "
            "*estructural*: la función o etapa existe en un archivo y no en el otro (acción manual en DIGSI 5). "
            "*justificada*: diferencia aceptada con su motivo.")
        just = [i for i in ac.items if i.clase == "justificada"]
        if just:
            s.h3("Diferencias justificadas")
            s.table(["Elemento", "Generado", "Referencia", "Motivo"],
                    [[i.elemento, i.generado, i.referencia, i.detalle] for i in just])
        noexp = ac.no_explicadas
        if noexp:
            s.h3("Diferencias sin explicar")
            s.table(["Elemento", "Generado", "Referencia"], [[i.elemento, i.generado, i.referencia] for i in noexp])
        h2 = au.hojas.get("Cambios referencia (cobertura)") if au is not None else None
        if h2 is not None and not h2.empty:
            nc = h2[~h2["estado"].astype(str).str.startswith("cubierto")]
            if not nc.empty:
                s.h3("Cambios de la referencia que la migración no reproduce")
                s.table(list(map(str, h2.columns)), [[str(x) for x in r] for _, r in nc.iterrows()])

    # ------------------------------------------------------------------ 9. Acciones y pendientes
    s = rep.add("Acciones manuales en DIGSI 5")
    if res.pendientes:
        s.ul(res.pendientes)
    if estructurales:
        s.table(["Elemento", "Generado", "Referencia", "Acción"],
                [[i.elemento, i.generado, i.referencia, i.detalle] for i in estructurales])
    else:
        s.p("Sin acciones estructurales detectadas.")
    s = rep.add("Hallazgos para revisar")
    if hallazgos:
        s.table(["Severidad", "Tema", "Hallazgo", "Fuente", "Recomendación"],
                [[h[0], h[1], h[2], h[3], h[4]] for h in hallazgos])
        s.p("El procedimiento de cada punto, las mejoras y las normas aplicables están en *pendientes_y_mejoras*.")
    else:
        s.p("Sin hallazgos.")

    s = rep.add("Verificación antes de la puesta en servicio")
    s.ul(["Importar el .teax en DIGSI 5 y ejecutar *Check consistency*; no deben quedar errores ni advertencias de rutas.",
          "Completar las acciones manuales y la lógica CFC indicadas.",
          "Confirmar en terreno los datos marcados en los hallazgos (cableado de TP/TC, entradas sin uso).",
          "Prueba con inyección secundaria de todas las funciones activas y de la matriz BI/BO/LED contra los planos."])
    from .equivalencias_funcionales import agregar_al_informe
    agregar_al_informe(rep, {k: v for k, v in hojas_cobertura.items()
                            if k not in {"Parámetros de origen", "Asignaciones de origen"}})
    return rep
