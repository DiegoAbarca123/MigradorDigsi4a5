# Herramientas DIGSI 4 → DIGSI 5

App local (se abre en el navegador; todo se procesa en el PC salvo la opción Gemini).

## Academia interactiva

En Windows, [descarga la Academia DIGSI](https://github.com/DiegoAbarca123/MigradorDigsi4a5/raw/refs/heads/main/distribucion/Academia-DIGSI-Windows.zip),
extrae el ZIP completo y abre **`Academia DIGSI.exe`**. El ejecutable abre la Academia en el navegador
predeterminado. Si descargaste el repositorio completo, usa **`Academia DIGSI.exe`** de la carpeta raíz, **`Iniciar_Academia.bat`**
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
En **Revisar un equipo paso a paso** la revisión de un equipo homologado se hace a mano, con DIGSI 4 y DIGSI 5
abiertos: el recorrido va parámetro por parámetro y dice qué es (en palabras simples), dónde abrirlo en DIGSI 4
(cuadro y dirección, parámetros adicionales), dónde está en DIGSI 5 (grupo de funciones → función → etapa → ajuste,
en español y en inglés, con su número `_:bloque:ajuste`, rango y opciones) y cómo compararlo. Cada paso trae visuales: un esquema de las pantallas de DIGSI 4 y DIGSI 5 con
los clics numerados y la fila a revisar resaltada, y botones que abren el manual oficial de cada equipo en la página
exacta del parámetro con la zona marcada (en DIGSI 4, 545 de 551 direcciones; en DIGSI 5, 315 de 501 ajustes, en sus
notas de ajuste o en la tabla «Settings»; `academia/ubicar_en_manual.py`, con `--manuales` en el generador). Con el valor que anotas
de DIGSI 4 calcula lo que deberías ver en DIGSI 5 (kV↔V, MVA↔VA, ∞ → etapa en Off, textos de listas). Tú decides
cada resultado (coincide, distinto, no aplica, no lo encuentro) y al final sale un CSV y un informe imprimible con firmas.
**Lo que cambia de DIGSI 4 a DIGSI 5** es un diccionario de unos 35 conceptos de DIGSI 4 que no tienen un ajuste
con el mismo nombre en DIGSI 5: capacidad de función, ∞, parámetros adicionales, grupos A–D, puntos de medida 7UT,
cierre manual, inrush, cold load, FFM, funciones flexibles, 0250A y otros. Para cada uno dice qué significa, qué lo
reemplaza, qué revisar y su estado (confirmado, deducido o sin equivalente directo), con botones al manual oficial en
la página donde está escrito. Los conceptos que aparecen en el equipo de referencia de cada perfil se agregan también
como pasos del recorrido («Lo que cambia de DIGSI 4 a DIGSI 5»). Lo genera `academia/generar_equivalencias.py`, que
mide cada página en los PDF y falla si una frase de referencia no está:
`.venv\Scripts\python academia\generar_equivalencias.py "Información Proyecto\Manuales pedidos por Claude"`.
**Calcular la diferencial 7UT** calcula la característica de la 87T para el 7UT8x (Threshold, Intersection 1 y 2,
Slope 1 y 2) con las reglas de las notas de ajuste del manual: rango del cambiador de tomas, si DIGSI 5 sigue su
posición y las condiciones para usar umbral 0,3. Dibuja la curva del 7UT6x llevada a los mismos ejes (SIPROTEC 4
estabiliza con la suma de corrientes, SIPROTEC 5 con la mayor) y, si se ingresan, los valores que ya tiene el archivo
de DIGSI 5. Es la recomendación general del manual; el estudio de protecciones manda.
La calculadora puede leer los valores del CSV o printout de DIGSI 4 (también printouts en español) y del TEA-X o
printout de DIGSI 5, y anota de dónde salió cada dato. Comprueba la curva propuesta con criterios numéricos (estabilidad
ante falla externa con el error de los TC y el cambiador, saturación según el ALF, sensibilidad ante falla interna) y
arma una memoria de cálculo imprimible con datos, fórmulas, comprobaciones, conclusión y espacio para firmas.
**Probar el equipo homologado** ordena las pruebas después de revisar el archivo: preparación, prueba sin riesgo en
SIPROTEC DigitalTwin (archivo SIM exportado de DIGSI 5), seguridad y pruebas con maleta OMICRON CMC 500 en Test Universe,
y registro final. Marca qué partes puede hacer un principiante y cuáles necesitan un supervisor, y genera los puntos de
prueba de la 87T (en × IrObj y en amperes secundarios) a partir de la calculadora de la diferencial. Los checks quedan
en el navegador y la página se puede imprimir.
Lo anotado queda en el navegador. Los datos de cada paso salen de `academia/generar_recorrido.py`, que resuelve las
reglas de cada perfil contra un TEA-X de referencia y toma los nombres en español de printouts de DIGSI 5; solo guarda
estructura y textos de Siemens, sin valores. Probado con el printout del 741-TF-003 (7UT86): 92 de 95 ajustes del
recorrido están en ese equipo (19 en otro lado del transformador, cosa que el paso advierte; 3 funciones no las usa).
La **Comparación automática (opcional)** es el asistente de ocho etapas que compara un TEA-X contra el
CSV (o el printout PDF) de DIGSI 4: evidencias, identidad, bases de medida (TC/TP), ajuste por ajuste, funciones sin destino,
señales y lógica, comprobaciones dentro de DIGSI 5 e informe firmado por dos personas. La comparación
automática ([`academia/validacion.js`](academia/validacion.js)) aplica las mismas reglas que el migrador en Python
(`tests/test_paridad_academia.py` lo comprueba con Node) y propone un estado por regla: coincide, coincide al paso,
difiere, fuera de rango, equivalencia funcional, no aplica o revisar. El veredicto sigue siendo humano. La sesión
se guarda en el navegador y se exporta a CSV o a un informe imprimible. **Qué archivos se pueden leer**
resume cada formato y qué herramienta lo abre.
En la etapa 1 hay un **ejemplo para practicar** que se carga con un clic: el CSV del motor 721-PP-012-M con
el TEA-X migrado (sin diferencias) o con el TEA-X de otra revisión (con diferencias reales). Se genera con
`academia/generar_ejemplo_validacion.py <carpeta del caso>`, que quita el bloque «Extensions» de los TEA-X
(la Academia no lo usa) y los guarda comprimidos en `academia/ejemplo-validacion.js` (~0,5 MB).
Si no tienes el CSV, el origen puede ser el **printout PDF de DIGSI 4** (impresión de ajustes con texto, como
los de los antecedentes de cada homologación). [`academia/lectura-printout.js`](academia/lectura-printout.js)
reconstruye las tablas «No. / Settings / Value / Group» por la posición de cada palabra con pdf.js, quita la
cabecera y el pie de página y traduce los textos en español con `mappings/digsi4_textos_es.csv`. Con el printout
del 721-PP-012-M la validación da lo mismo que con el CSV, salvo los ajustes de la función flexible, que ese
printout no imprime y quedan «Sin dato en el origen». Un printout de unas 170 páginas se lee en 2 a 4 segundos.

Si no tienes el TEA-X, el destino puede ser el **printout PDF de DIGSI 5** (Anexo III de cada homologación).
Su sección «Parámetros» trae el número completo de cada ajuste (el `visibleUniqueId` del TEA-X), el nombre y el
valor en el idioma de DIGSI. [`academia/diccionario-s5.js`](academia/diccionario-s5.js) traduce número, nombres y
valores a la estructura en inglés del TEA-X; lo genera
[`academia/generar_diccionario_s5.py`](academia/generar_diccionario_s5.py) a partir de TEA-X de referencia y de pares
«printout DIGSI 5 + TEA-X del mismo equipo» (no copia valores del cliente, solo estructura de Siemens y textos).
El printout no trae rangos ni pasos, solo las funciones instanciadas, y DIGSI redondea al imprimir: la comparación
acepta la última cifra mostrada. El proyecto DIGSI 5 (`.dp5v110`, `System/PEData.plf`) no se puede leer: es una base de
datos cerrada; solo sus `Logs` son texto.

Las direcciones de DIGSI 4 que el perfil no cubre (etapa 5) llevan una sugerencia de **dónde buscar en DIGSI 5**
([`academia/sugerir-ruta.js`](academia/sugerir-ruta.js)). No es una regla: compara conceptos del nombre en español o
inglés (umbral, retardo, reposición, tierra…), el tema de la función (50/51, 59, 87…), el número de lado, puesto de
medida o etapa (I> = Definite-T 1, I>> = Definite-T 2) y el valor convertido a la unidad de DIGSI 5. Medida contra
las reglas de los perfiles en 5 casos (319 direcciones con destino conocido): la primera opción acierta el 57 %, una
de las tres mostradas el 75 %, y la marcada «probable» el 98 % (55 de 56).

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
