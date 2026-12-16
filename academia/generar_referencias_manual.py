"""Mide en los manuales oficiales la página y la zona de cada referencia visual de la Academia.

Uso (los PDF no se guardan en el repositorio; descárgalos desde las entradas de academia/manuales.js):
    py academia/generar_referencias_manual.py <carpeta con los PDF>

Para cada referencia se comprueba que la frase ancla aparece en la página indicada y se calcula
la franja vertical donde empieza, en proporción a la altura de la página (0 = arriba, 1 = abajo).
El resultado se escribe en academia/referencias-manual.js. Si una frase no se encuentra, el script
falla: así una nueva edición del manual no deja referencias apuntando a otra página sin avisar.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pymupdf
ROOT = Path(__file__).resolve().parent.parent

# id: (manual, página PDF, frase ancla (regex), alto de la franja (fracción de página), pie en español)
REFERENCIAS = {
    # ---- DIGSI 4 / SIPROTEC 4
    "d4-exportar": ("sip4sistema", 152, r"ELCAD, CSV, XML",
                    0.32, "Exportar un equipo de DIGSI 4: formatos ELCAD, CSV, XML o XRIO. Elige CSV para la Academia."),
    "d4-exportar-menu": ("sip4sistema", 151, r"Export device context menu",
                         0.35, "Menú contextual «Export device» sobre el equipo en DIGSI 4 Manager."),
    "d4-mlfb": ("sip4sistema", 172, r"5\.2\.1 MLFB Tab",
                0.35, "Pestaña MLFB: número de pedido que identifica exactamente el equipo SIPROTEC 4."),
    "d4-comparar": ("sip4sistema", 130, r"Online / Offline Comparison",
                    0.4, "Comparación de ajustes en DIGSI 4: online contra offline y offline contra offline."),
    "d4-matriz": ("sip4sistema", 181, r"configuration matrix is opened",
                  0.35, "Matriz de configuración (Masking I/O): cruza señales con entradas, salidas y LED."),
    "d4-grupos": ("sip4sistema", 295, r"Setting Group dialog",
                  0.35, "Grupos de ajustes A, B, C, D en DIGSI 4: abre cada grupo para ver sus funciones."),
    "d4-primarios": ("sip4sistema", 298, r"primary or secondary values",
                     0.3, "En DIGSI 4 los ajustes se pueden ver en valores primarios o secundarios (Options)."),
    "sj62-tc": ("sj62", 44, r"At addresses 204 CT PRIMARY",
                0.3, "7SJ62: direcciones 0204/0205 = corriente nominal primaria y secundaria del TC de fases."),
    "sj62-tp": ("sj62", 43, r"213 determines how the voltage",
                0.3, "7SJ62: dirección 0213 = cómo están conectados los TP (estrella, triángulo…)."),
    "sj62-tabla": ("sj62", 46, r"204 CT PRIMARY",
                   0.45, "7SJ62: tabla de Power System Data 1 con rango y valor por defecto de cada dirección."),
    "sj62-grupos": ("sj62", 50, r"Group A is the default",
                    0.3, "7SJ62: si no se usa el cambio de grupo, el grupo A es el que actúa."),
    # ---- TEA-X
    "teax-exportar": ("teax", 4, r"1\.3 Export from DIGSI",
                      0.45, "APN-C.005: exportar desde DIGSI 5 a un archivo TEA-X (un dispositivo del proyecto)."),
    "teax-exportar-figura": ("teax", 5, r"Figure 5",
                             0.5, "Exportar un dispositivo concreto: es lo que pide la Academia (un solo equipo)."),
    "teax-importar": ("teax", 11, r"1\.7 TEA-X Import into DIGSI 5",
                      0.45, "Importar un TEA-X de vuelta en DIGSI 5: el proyecto debe existir."),
    # ---- DIGSI 5
    "d5-desde-d4": ("digsi5", 64, r"Switching from DIGSI 4 to DIGSI 5",
                    0.35, "Ayuda de DIGSI 5: qué sustituye al DIGSI 4 Manager (árbol del proyecto)."),
    "d5-codigo": ("digsi5", 64, r"Product Code",
                  0.3, "Código de producto de SIPROTEC 5: identifica el equipo como el MLFB en SIPROTEC 4."),
    "d5-modo-edicion": ("digsi5", 349, r"Edit Mode list box",
                        0.2, "Edit mode: Primary, Secondary o Percent. Anota en cuál revisas los valores."),
    "d5-comparar": ("digsi5", 357, r"offline-offline, offline-online",
                    0.3, "Comparar dispositivos en DIGSI 5: offline-offline, offline-online y online-online."),
    "d5-comparar-menu": ("digsi5", 358, r"Compare devices",
                         0.35, "Menú contextual del dispositivo → Compare devices."),
    "d5-consistencia": ("digsi5", 113, r"Identifying and eliminating inconsistencies",
                        0.35, "Comprobación de consistencia: hay que eliminar las inconsistencias antes de cargar."),
    "d5-puntos-medida": ("digsi5", 333, r"Opening the Measuring-P",
                         0.4, "Editor Measuring-points routing: une los puntos de medida con las entradas físicas."),
    "d5-routing": ("digsi5", 399, r"Overview for Information routing",
                   0.35, "Information routing: el equivalente a la matriz de DIGSI 4."),
    "d5-routing-bo": ("digsi5", 411, r"Routing to Binary Outputs",
                      0.35, "Asignar señales a salidas binarias (disparos, alarmas)."),
    "d5-secuencias": ("digsi5", 638, r"Overview of Test Sequences",
                      0.35, "Secuencias de prueba de DIGSI 5 para probar las funciones de protección."),
    "d5-cfc-d4": ("digsi5", 959, r"Configuring the DIGSI 4 CFC Import",
                  0.35, "Importar CFC de DIGSI 4: luego hay que reconectar las señales a mano."),
    # ---- SIPROTEC 5 operación
    "op-secundarias": ("operacion", 240, r"secondary test described",
                       0.3, "Pruebas secundarias: comprueban ajustes, entradas y salidas con inyección."),
    "op-primarias": ("operacion", 257, r"Testing System Integration",
                     0.3, "Pruebas primarias: con corriente real de la instalación, solo personal cualificado."),
    # ---- 7SK82
    "sk82-tc": ("sk82", 560, r"Rated secon",
                0.25, "7SK82: Power-system data → CT 3-phase: corriente nominal secundaria (1 A o 5 A)."),
    "sk82-tc-ejemplo": ("sk82", 1999, r"CT 3-phase :Rated primary current",
                        0.3, "7SK82: ejemplo de dónde se ven las corrientes nominales primaria y secundaria."),
    "sk82-modo": ("sk82", 61, r"function mode to On, Off, Test",
                  0.3, "7SK82: cada función o etapa tiene Mode = On, Off o Test. Off equivale a «no usar»."),
    "sk82-50-51": ("sk82", 571, r"Overview of Functions",
                   0.35, "7SK82: sobrecorriente de fases (50/51), descripción de la función."),
    "sk82-umbral": ("sk82", 581, r"Parameter: Threshold, Operate delay",
                    0.35, "7SK82: cómo se ajustan Threshold (umbral) y Operate delay (retardo) de una etapa."),
    "sk82-49": ("sk82", 1060, r"Thermal overload protection, 3-phase - advanced",
                0.35, "7SK82: protección térmica 49 (réplica térmica del motor)."),
    # ---- 7SJ80 (origen de alimentadores, acopladores e incoming)
    "sj80-tc": ("sj80", 42, r"At addresses 204 CT PRIMARY",
                0.3, "7SJ80: direcciones 0204/0205 = corriente nominal primaria y secundaria del TC de fases."),
    "sj80-tp": ("sj80", 40, r"Address 213 specifies how the voltage",
                0.3, "7SJ80: dirección 0213 = cómo están conectados los TP."),
    "sj80-tabla": ("sj80", 44, r"^Addr\.$",
                   0.45, "7SJ80: tabla de Power System Data 1 con rango y valor por defecto de cada dirección."),
    "sj80-grupos": ("sj80", 49, r"Group A is the default",
                    0.3, "7SJ80: si no se usa el cambio de grupo, el grupo A es el que actúa."),
    # ---- 7UT6x (origen de transformadores)
    "ut6-topologia": ("ut6", 40, r"Topology of the Protected Object",
                      0.4, "7UT6x: topología del objeto protegido (lados, puntos de medida). Se define antes que los TC."),
    "ut6-grupo-vectorial": ("ut6", 57, r"VECTOR GRP S2 \(address 325\)",
                            0.3, "7UT6x: conexión y grupo vectorial de cada lado (direcciones 324/325…)."),
    "ut6-tc": ("ut6", 61, r"In address 512 IN-PRI CT M1",
               0.3, "7UT6x: 512/513 = corriente nominal primaria y secundaria del TC de cada punto de medida."),
    "ut6-tabla": ("ut6", 81, r"IN-PRI CT M1",
                  0.4, "7UT6x: tabla de Power System Data 1 con los TC de cada punto de medida."),
    "ut6-diferencial": ("ut6", 117, r"I-DIFF> \(address 1221\) is the pickup value",
                        0.35, "7UT6x: 1221 I-DIFF> = umbral de la diferencial, referido a la corriente nominal del objeto."),
    "ut6-grupos": ("ut6", 85, r"Group A is the default",
                   0.3, "7UT6x: si no se usa el cambio de grupo, el grupo A es el que actúa."),
    # ---- 7SX800 (destino del 7SJ80)
    "sx800-tc": ("sx800", 379, r"Parameter: Rated secondary current",
                 0.25, "7SX800: Power-system data → CT 3-phase: corriente nominal secundaria (1 A o 5 A)."),
    "sx800-tabla": ("sx800", 392, r"^Addr\.$",
                    0.25, "7SX800: tabla de datos del TC trifásico (primario y secundario)."),
    "sx800-modo": ("sx800", 58, r"function mode to On, Off, Test",
                   0.3, "7SX800: cada función o etapa tiene Mode = On, Off o Test. Off equivale a «no usar»."),
    "sx800-50-51": ("sx800", 404, r"Overview of Functions",
                    0.35, "7SX800: sobrecorriente de fases (50/51), descripción de la función."),
    "sx800-umbral": ("sx800", 414, r"Parameter: Threshold, Operate delay",
                     0.35, "7SX800: cómo se ajustan Threshold (umbral) y Operate delay (retardo) de una etapa."),
    # ---- 7SJ82/85 (destino del 7SJ64)
    "sj82-tc": ("sj82", 548, r"Parameter: Rated secondary current",
                0.25, "7SJ85: Power-system data → CT 3-phase: corriente nominal secundaria (1 A o 5 A)."),
    "sj82-tabla": ("sj82", 561, r"^Addr\.$",
                   0.2, "7SJ85: tabla de datos del TC trifásico (primario y secundario)."),
    "sj82-modo": ("sj82", 65, r"function mode to On, Off, Test",
                  0.3, "7SJ85: cada función o etapa tiene Mode = On, Off o Test. Off equivale a «no usar»."),
    "sj82-50-51": ("sj82", 572, r"Overview of Functions",
                   0.35, "7SJ85: sobrecorriente de fases (50/51), descripción de la función."),
    "sj82-umbral": ("sj82", 582, r"Parameter: Threshold, Operate delay",
                    0.35, "7SJ85: cómo se ajustan Threshold (umbral) y Operate delay (retardo) de una etapa."),
    # ---- 7UT82/85/86/87 (destino del 7UT63)
    "ut8-tc": ("ut8", 601, r"Parameter: Rated secondary current",
               0.25, "7UT8x: Power-system data → CT 3-phase: corriente nominal secundaria (1 A o 5 A)."),
    "ut8-tabla": ("ut8", 611, r"_:8881:101",
                  0.12, "7UT8x: tabla de datos del TC trifásico (primario y secundario)."),
    "ut8-grupo-vectorial": ("ut8", 333, r"Parameter: Vector group numeral",
                            0.3, "7UT8x: grupo vectorial del lado del transformador (Vector group numeral)."),
    "ut8-modo": ("ut8", 75, r"function mode to On, Off, Test",
                 0.3, "7UT8x: cada función o etapa tiene Mode = On, Off o Test. Off equivale a «no usar»."),
    "ut8-diferencial": ("ut8", 674, r"Transformer differential protection",
                        0.35, "7UT8x: protección diferencial de transformador (87T), descripción de la función."),
    "ut8-umbral": ("ut8", 721, r"Setting the Characteristic Curve",
                   0.35, "7UT8x: Threshold de la etapa I-DIFF, en I/IrObj (como 1221 I-DIFF> del 7UT6x)."),
}


def franja(pagina, patron: str) -> tuple[float, str]:
    """Posición relativa (0 = arriba) de la primera línea donde empieza la frase ancla (PyMuPDF)."""
    alto = float(pagina.rect.height)
    lineas: list[tuple[float, str]] = []
    for bloque in pagina.get_text("dict")["blocks"]:
        for linea in bloque.get("lines", []):
            texto = " ".join(s["text"] for s in linea["spans"]).strip()
            if texto:
                lineas.append((linea["bbox"][1], re.sub(r"\s+", " ", texto)))
    lineas.sort()
    rx = re.compile(patron, re.I)
    compacta = re.compile(re.sub(r"\s+", "", patron), re.I)  # tolera espacios distintos entre extractores
    coincide = lambda t: rx.search(t) or compacta.search(re.sub(r"\s+", "", t))
    # La frase puede quedar partida en dos o tres líneas consecutivas.
    for ventana in (1, 2, 3):
        for i in range(len(lineas)):
            if coincide(" ".join(t for _, t in lineas[i:i + ventana])):
                return min(max(lineas[i][0] / alto, 0.0), 0.95), "medida"
    if coincide(re.sub(r"\s+", " ", pagina.get_text())):
        return 0.12, "aproximada"
    raise LookupError(f"la frase «{patron}» no aparece en la página")


def main(carpeta: Path) -> None:
    catalogo = (ROOT / "academia" / "manuales.js").read_text(encoding="utf-8")
    archivos = dict(re.findall(r'^\s+(\w+): \{[^\n]*?archivo:"([^"]+)"', catalogo, re.M))
    lectores: dict[str, pymupdf.Document] = {}
    salida = {}
    for rid, (manual, pagina, patron, alto, pie) in REFERENCIAS.items():
        if manual not in lectores:
            lectores[manual] = pymupdf.open(str(carpeta / archivos[manual]))
        try:
            y, como = franja(lectores[manual][pagina - 1], patron)
        except LookupError as exc:
            raise SystemExit(f"{rid}: {exc} ({archivos[manual]}, p. {pagina})")
        arriba = max(y - 0.03, 0.0)
        salida[rid] = {"manual": manual, "pagina": pagina,
                       "caja": [0.04, round(arriba, 3), 0.92, round(min(alto, 0.98 - arriba), 3)],
                       "pie": pie, "ancla": re.sub(r"\\", "", patron), "medida": como}
        print(f"{rid:22} {manual:12} p.{pagina:<5} y={y:.2f} ({como})")
    destino = ROOT / "academia" / "referencias-manual.js"
    destino.write_text('"use strict";\n\n// Generado por academia/generar_referencias_manual.py: página y zona medidas en cada PDF.\n'
                       "const referenciasManual = " + json.dumps(salida, ensure_ascii=False, indent=1) + ";\n",
                       encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]))
