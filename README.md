# Herramientas DIGSI 4 → DIGSI 5

App local (se abre en el navegador; todo se procesa en el PC salvo la opción Gemini).

## Academia interactiva

En Windows, [descarga la Academia DIGSI](https://github.com/DiegoAbarca123/MigradorDigsi4a5/raw/refs/heads/main/distribucion/Academia-DIGSI-Windows.zip),
extrae el ZIP completo y abre **`Academia DIGSI.exe`**. El ejecutable abre la Academia en el navegador
predeterminado. Si descargaste el repositorio completo, puedes usar **`Iniciar_Academia.bat`**
o abrir [`academia/index.html`](academia/index.html) directamente. Las lecciones, el manual, los casos
y los ejercicios funcionan sin servidor y sin conexión.

La ruta incluye diez lecciones con ejercicios (cuatro de ellas para quien empieza de cero: qué es un relé y SIPROTEC/DIGSI, grupos de ajustes, asignación de señales e IEC 61850/CFC), un manual de migración paso a paso, un glosario
con búsqueda, un laboratorio de TC y una lista de revisión descargable. Hay cinco expedientes
con inventarios consultables por dirección y estado. El avance se guarda localmente y la sección
**Fuentes** reúne las referencias opcionales para ampliar el estudio.

La **Guía de buenas prácticas** cubre la preparación, equivalencias, auditoría y validación.
En **Revisar una entrega** encuentras las rutas para leer ajustes y señales en DIGSI 4, DIGSI 5,
planos y estudio de protecciones. Puedes practicar con evidencias del 721-PP-012-M y descargar
una plantilla CSV para documentar tus propias revisiones.
En **Validar un archivo migrado** un asistente de ocho etapas guía la validación de un TEA-X contra el
CSV de DIGSI 4: evidencias, identidad, bases de medida (TC/TP), ajuste por ajuste, funciones sin destino,
señales y lógica, comprobaciones dentro de DIGSI 5 e informe firmado por dos personas. La comparación
automática ([`academia/validacion.js`](academia/validacion.js)) aplica las mismas reglas que el migrador en Python
(`tests/test_paridad_academia.py` lo comprueba con Node) y propone un estado por regla: coincide, coincide al paso,
difiere, fuera de rango, equivalencia funcional, no aplica o revisar. El veredicto sigue siendo humano. La sesión
se guarda en el navegador y se exporta a CSV o a un informe imprimible. **Qué archivos se pueden leer**
resume cada formato y qué herramienta lo abre.

**Mis manuales** guarda en el navegador (IndexedDB) los PDF oficiales de Siemens que descargues una vez
(enlaces en la propia página). Cada procedimiento tiene botones «Ver en el manual» que abren la página exacta
con la zona marcada, usando pdf.js incluido en `academia/vendor/pdfjs/` (Apache 2.0). Las páginas y zonas
se miden con `academia/generar_referencias_manual.py <carpeta con los PDF>`, que regenera
`academia/referencias-manual.js`. Los PDF de Siemens no se versionan ni se empaquetan.
Si quieres capturas propias de DIGSI, guárdalas en `academia/capturas/` con los nombres de
[`academia/capturas.js`](academia/capturas.js); esa carpeta está en `.gitignore`.

En **Taller de planos**, sigue las láminas del motor 721-PP-012-M desde la identificación de la
partida hasta la revisión de medidas y señales. Dentro del taller están las lecturas documentadas,
el inventario y las equivalencias de la migración. También puedes abrir tus copias locales de los PDF
y descargar un registro de las lecturas realizadas.
La [guía de buenas prácticas](docs/BUENAS_PRACTICAS_MIGRACION_DIGSI.md) describe el flujo de ingeniería y revisión.

Para volver a crear el ZIP en Windows, ejecuta `py academia/windows/crear_paquete.py` desde la raíz del repositorio.
La compilación usa Python y el compilador de .NET Framework de Windows.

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

El generador `.dex + CSV → .teax` utiliza actualmente el perfil **7SJ62 motor → 7SK82**.
Las convenciones EESS son opcionales y están desactivadas por defecto (`--convenciones-eess` para activarlas).

La migración predeterminada conserva los valores de DIGSI 4, incluidas las relaciones TC/TP. Los planos se
contrastan en el informe y no sobrescriben los ajustes del origen. Se mantienen las conversiones necesarias
de unidades y bases, pero no se redondean al paso de la plantilla ni se sustituyen 2 s por 3 s o 0,010 A por 0,150 A.
Un valor conservado fuera del rango de la plantilla queda señalado para comprobar su admisibilidad en
DIGSI 5; escribirlo no acredita que sea válido. Las equivalencias funcionales, como infinito y bloqueo de
operación, se documentan aparte y no representan igualdad numérica. El inventario de cobertura conserva
también los parámetros todavía sin transferencia, con su valor original.
No se reutilizan automáticamente sus excepciones al comparar con otra referencia.
Las entradas con grupos distintos de A y los destinos con múltiples grupos se rechazan hasta implementar
su correspondencia explícita; no se replica un mismo valor entre grupos.

La aprobación exige ajustes comparables, al menos un 95 % de coincidencia y ausencia de diferencias
sin explicar o pendientes estructurales. Si generado y referencia usan primarios/secundarios distintos,
el conteo global se señala como no comparable; la auditoría normaliza las reglas con circuito TC/TP conocido.
La importación real en DIGSI 5 sigue siendo una comprobación independiente.

## Pendiente (requiere archivos reales)
- CFC: hoy se compara como texto; un parser por chart/bloque daría diferencias más limpias.
- El lector `.dex` y CSV y el escritor `.teax` ya están implementados. El `.dex` aporta metadatos;
  el CSV es necesario para recuperar los ajustes.
- Traducción general de E/S y CFC, soporte multigrupo y validación de importación en DIGSI 5.
- Perfiles adicionales de equipos: requieren pares S4/S5 y reglas verificadas, no basta reutilizar el perfil motor.

## Pruebas
`.venv\Scripts\python -m pytest tests`
(con `.teax` reales: definir `DIGSI_EJEMPLOS=<carpeta>` o copiarlos a `ejemplos/`)

Las pruebas también encuentran los casos archivados en `trabajos/migraciones/` cuando no hay `.teax`
en `ejemplos/`. No requieren rutas personales en Downloads. Estas entradas locales no están versionadas.
La prueba independiente contra la referencia que no es EESS se documenta en [docs/PRUEBA_721.md](docs/PRUEBA_721.md).

Con una referencia terminada, el flujo incorpora automáticamente funciones ausentes,
etapas compatibles y la variante de subtensión trifásica cuando las reglas de origen
las requieren. La prueba actualizada y sus límites están en
[docs/AMPLIACION_AUTOMATICA_PLANTILLA.md](docs/AMPLIACION_AUTOMATICA_PLANTILLA.md).
La incorporación no equivale a aprobar los valores heredados ni a validar la importación.
