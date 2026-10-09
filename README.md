# Herramientas DIGSI 4 → DIGSI 5

App local (se abre en el navegador; todo se procesa en el PC salvo la opción Gemini).

## Uso
Doble clic en **`Iniciar_App.bat`**:
- La primera vez crea el entorno virtual (`.venv`) e instala las dependencias.
- Si después cambia `requirements.txt`, las actualiza.
- Abre la app en el navegador (http://localhost:8501); cerrar la ventana negra detiene la app.
- Requiere Python 3.11+ instalado con la opción "Add python.exe to PATH".
- Las claves de IA (opcional) van en el archivo `.env` de la carpeta: `GOOGLE_API_KEY=...` y/o `MISTRAL_API_KEY=...`.

### 1. Migración DIGSI 4 → DIGSI 5
- Entrada: XRIO, XML o TXT/CSV de ajustes exportados desde DIGSI 4.
- Planos: PDF con texto, DXF, DWG (requiere [ODA File Converter](https://www.opendesign.com/guestfiles/oda_file_converter) gratuito) e imágenes/PDF escaneados (con Gemini).
- Salida: Excel (Resumen, Ajustes migrados, Sin mapeo, Validaciones, Hallazgos planos) y XRIO con los valores migrados.
- Gemini (opcional): definir `GOOGLE_API_KEY` o ingresarla en *Opciones*. Modelo por defecto `gemini-flash-latest` (variable `GEMINI_MODEL`).

### 2. Comparar archivos DIGSI 5 (.teax)
El `.teax` es XML TEA-X (esquema Siemens Energy-TEA-X v02.03). El comparador:
- Identifica cada elemento por `visibleUniqueId` (estable entre proyectos); los GUID `id` cambian en cada proyecto y se ignoran.
- Traduce referencias por GUID al nombre del elemento (p. ej. `Meas.point I-3ph 1 (11.931)`).
- Compara números con tolerancia y con la `precision` del ajuste (float32: `4.51` = `4.5099997`).
- Clasifica: Ajustes, Enrutamiento (BO/LED/BI/registros), Puntos de medida, Hardware, Comunicación, Señales, HMI, CFC, displays, SCD/IID.
- Separa **Configuración** de **Metadatos** (versión de enumerados, visibilidad IEC 61850, plantilla, TCF compilado).
- Descomprime extensiones embebidas (CFC, display dsp5, SCD/IID, TCF) y compara su contenido.
- Excel: Resumen por categoría, Ajustes, Enrutamiento, Configuración (todo), Metadatos.

**Informe completo** (pestaña *Informe*, descargable en Word, HTML y Markdown), generado de forma
determinística desde los archivos: resumen ejecutivo, contexto del proyecto, hardware, comunicaciones
(puertos, IP, protocolos), IEC 61850, versiones, tabla comparativa de funciones (ANSI), diferencias
detalladas por etapa, funciones comunes, TC/TP con bornes, interruptor, lógica de usuario y CFC, matriz
BI/BO, LEDs y teclas F, registrador, displays y seguridad. Las funciones se emparejan por tipo de
librería, así se detectan las que cambian de grupo o de variante (p. ej. 50/51 OC-3ph-A1 vs B1).
Opcional: análisis narrativo de Gemini, que recibe solo el informe (no los .teax).

## Tablas de mapeo
`mappings/s4_to_s5_<familia>.csv` (separador `;`). Conversiones: `same`, `onoff`, `inf_off` (∞ = etapa desactivada),
`enum:A=x|B=y`, `scale:factor`. Las filas marcadas *VERIFICAR* son una base inicial y deben revisarse.
Para otra familia (7SA, 7UT…), crear un nuevo CSV con el mismo formato.

## Pendiente (requiere archivos reales)
- CFC: hoy se compara como texto; un parser por chart/bloque daría diferencias más limpias.
- Lector `.DEX` y matriz de asignación de E/S (Etapa 3).
- Archivo importable directo a DIGSI 5 (Etapa 4).

## Pruebas
`.venv\Scripts\python -m pytest tests`
(con `.teax` reales: definir `DIGSI_EJEMPLOS=<carpeta>` o copiarlos a `ejemplos/`)
