"use strict";

// Lecciones, términos y páginas pensadas para quien empieza sin saber de protecciones.
// Se cargan después de contenido.js y manual.js y antes de app.js.

const leccionesPrincipiantes = {
  siprotec:{ id:"siprotec", titulo:"Qué es un relé, SIPROTEC y DIGSI", resumen:"El equipo, el software y por qué hay que migrar.", manual:["d4-mlfb","d5-codigo","d5-desde-d4"], bloques:[
    ["El relé de protección", "Es un computador industrial que vigila corrientes y tensiones de un motor, transformador o línea. Si detecta una falla, ordena abrir el interruptor en milisegundos. No corta la corriente por sí mismo: da la orden."],
    ["SIPROTEC 4 y SIPROTEC 5", "SIPROTEC es la familia de relés de Siemens. SIPROTEC 4 (S4) es la generación anterior, por ejemplo el 7SJ62. SIPROTEC 5 (S5) es la actual, por ejemplo el 7SK82. Cuando un S4 se reemplaza, sus ajustes deben pasar al S5 sin cambiar cómo protege."],
    ["DIGSI 4 y DIGSI 5", "DIGSI es el programa de ingeniería con que se configuran los relés. DIGSI 4 trabaja con S4 y DIGSI 5 con S5. No son compatibles: no hay un botón que convierta un proyecto entero. Por eso se exporta el CSV de DIGSI 4, se traducen los ajustes y se importa un TEA-X en DIGSI 5."],
    ["Dirección, función y etapa", "En DIGSI 4 cada ajuste tiene una <strong>dirección</strong> de 4 cifras (por ejemplo 1202 = umbral de la etapa I>). En DIGSI 5 no hay direcciones: se navega por <em>grupo funcional → función → etapa → ajuste</em>. Migrar es encontrar, para cada dirección, su lugar en ese árbol."]],
    refs:["digsi4","digsi5","retrofit"], quiz:["¿Qué hace un relé cuando detecta una falla?", ["Corta la corriente con sus contactos de potencia", "Ordena abrir al interruptor", "Apaga DIGSI"], 1, "El relé decide y ordena. El interruptor es quien abre el circuito de potencia."]},
  grupos:{ id:"grupos", titulo:"Grupos de ajustes", resumen:"Por qué un relé puede tener varios juegos de valores.", manual:["d4-grupos","sj62-grupos"], bloques:[
    ["Qué es un grupo", "Un grupo de ajustes es un juego completo de valores de protección. SIPROTEC 4 permite hasta cuatro (A, B, C y D). Se usan, por ejemplo, para operar con otro transformador o con una configuración de red distinta."],
    ["Cuál está activo", "Solo un grupo protege en cada momento. Se elige por ajuste, por entrada binaria o por comunicación. Antes de migrar, averigua cuál está activo y cuáles exige el proyecto."],
    ["Cómo se migra", "En el CSV de DIGSI 4 cada grupo aparece en su propia sección. En DIGSI 5 los grupos se numeran 1, 2, 3… La Academia compara el grupo A con el grupo 1; los demás se revisan por separado."]],
    refs:["digsi4sistema"], quiz:["El CSV trae grupos A y B. ¿Qué compara de forma automática la Academia?", ["Ambos a la vez", "El grupo A contra el grupo 1 de DIGSI 5", "Solo el grupo B"], 1, "El grupo B se revisa aparte, con el mismo método."]},
  senales:{ id:"senales", titulo:"Asignación de señales", resumen:"Entradas, salidas, LED y cómo llega el disparo al interruptor.", manual:["d4-matriz","d5-routing","d5-routing-bo"], bloques:[
    ["Entradas y salidas binarias", "Una entrada binaria (BI) le dice al relé el estado de algo externo, por ejemplo si el interruptor está cerrado. Una salida binaria (BO) es un contacto que el relé cierra para dar una orden, como disparar. Los LED muestran avisos en el frente."],
    ["La matriz de DIGSI 4", "En DIGSI 4 una tabla llamada <em>matriz de configuración</em> (Masking I/O) cruza cada señal interna con BI, BO y LED. Una X indica la conexión."],
    ["Information routing en DIGSI 5", "DIGSI 5 hace lo mismo en el editor <em>Information routing</em>. Hay que comprobar que cada disparo de protección vaya a la salida binaria que acciona la bobina del interruptor, según el plano de mando."]],
    refs:["digsi5ayuda","digsi4sistema"], quiz:["Los ajustes coinciden, pero el disparo no está asignado a ninguna salida. ¿El relé protege?", ["Sí, los ajustes bastan", "No: detecta la falla pero no puede abrir el interruptor", "Sí, DIGSI lo asigna solo"], 1, "Sin una salida asignada, la orden de disparo no sale del relé."]},
  iec61850:{ id:"iec61850", titulo:"IEC 61850 y lógica CFC", resumen:"Comunicaciones y lógica programada, en lo básico.", manual:["d5-cfc-d4"], bloques:[
    ["Qué es IEC 61850", "Es una norma de comunicación entre equipos de una subestación. Describe cada relé en archivos XML (ICD, IID, SCD) y permite enviar señales rápidas entre relés por red con mensajes GOOSE."],
    ["Qué cambia al migrar", "Los nombres de los datos y su estructura cambian entre SIPROTEC 4 y 5. Si la instalación usa IEC 61850, hay que actualizar el proyecto de la subestación (SCD) y probar cada GOOSE. La Academia no lee estos archivos como datos."],
    ["Lógica CFC", "CFC es lógica programada con bloques (Y, O, temporizadores). DIGSI 5 puede importar el CFC de DIGSI 4, pero las señales de entrada y salida cambian de nombre y hay que reconectarlas y probarlas a mano."]],
    refs:["cfc","protocolos"], quiz:["Se importó el CFC de DIGSI 4. ¿Qué falta?", ["Nada, ya funciona", "Reconectar sus señales y probar la lógica", "Borrarlo"], 1, "La importación trae los bloques, no las conexiones con las nuevas señales."]},
};

const manualPrincipiantes = {
  siprotec:[{titulo:"Mapa rápido", tabla:{columnas:["Concepto","SIPROTEC 4 / DIGSI 4","SIPROTEC 5 / DIGSI 5"],filas:[
    ["Ejemplo de equipo","7SJ62 (motor)","7SK82 (motor)"],["Cómo se identifica un ajuste","Dirección de 4 cifras: 1202","Ruta: Motor → 50/51 → Definite-T 1 → Threshold"],
    ["Archivo para migrar","CSV exportado (texto)","TEA-X importado (XML)"],["Identidad del hardware","MLFB (número de pedido)","Código de producto"],
    ["Desactivar una etapa","Umbral = ∞ o función Disabled","Mode = Off"]]}}],
  grupos:[{titulo:"Ejemplo", parrafos:["Un motor que arranca con red débil puede usar el grupo B con un umbral de arranque más alto. Si migras solo el grupo A y el B se activa por una entrada binaria, el motor quedará con valores sin revisar."]}],
  senales:[{titulo:"Recorrido de un disparo", pasos:["La función 50/51 detecta sobrecorriente y emite «Operate».","Information routing envía «Operate» a la salida binaria BO1.","BO1 cierra su contacto entre los bornes indicados en el plano de mando.","La corriente llega a la bobina de apertura y el interruptor abre.","El contacto auxiliar del interruptor llega a una BI y el relé ve «abierto»."]}],
  iec61850:[{titulo:"Qué revisar", tabla:{columnas:["Elemento","Pregunta","Dónde"],filas:[
    ["GOOSE","¿Publica y recibe las mismas señales que antes?","Proyecto IEC 61850 / SCD"],["Reportes","¿El SCADA recibe los mismos avisos?","Ingeniería de comunicaciones"],
    ["CFC","¿Cada bloque tiene sus entradas y salidas conectadas?","DIGSI 5 → Charts"]]}}],
};

(function insertarLecciones() {
  const posicion = id=>lecciones.findIndex(l=>l.id===id);
  lecciones.splice(0,0,leccionesPrincipiantes.siprotec);
  lecciones.splice(posicion("protecciones")+1,0,leccionesPrincipiantes.grupos);
  lecciones.splice(posicion("validacion"),0,leccionesPrincipiantes.senales,leccionesPrincipiantes.iec61850);
  Object.assign(manualAcademia,manualPrincipiantes);
  // Botones de manual para lecciones que ya existían.
  const extra = {medida:["sj62-tc","sk82-tc","d5-puntos-medida"],protecciones:["sk82-50-51","sk82-umbral"],archivos:["d4-exportar","teax-exportar"],
    mapeo:["d5-desde-d4","sk82-modo"],validacion:["d5-consistencia","d5-comparar","op-secundarias"]};
  for (const l of lecciones) if (extra[l.id]) l.manual = extra[l.id];
})();

glosario.push(
  ["ANSI (códigos)", "Protección", "Números normalizados que identifican funciones: 50/51 sobrecorriente, 49 térmica, 27/59 sub y sobretensión, 87 diferencial."],
  ["Compare devices", "Validación", "Función de DIGSI 5 que muestra las diferencias de ajustes entre dos dispositivos, por ejemplo el proyecto offline y el equipo real."],
  ["Comprobación de consistencia", "Validación", "Revisión que hace DIGSI 5 del proyecto. Con errores de consistencia no se puede cargar al equipo."],
  ["Cuatro ojos", "Validación", "Principio por el que una segunda persona revisa y firma el trabajo de quien migró."],
  ["DMT / IDMT", "Protección", "Tiempo definido (retardo fijo) y tiempo inverso (más corriente, menos tiempo). IDMT sigue una curva normalizada IEC o ANSI."],
  ["Dirección de parámetro", "Migración", "Número de 4 cifras con que DIGSI 4 identifica cada ajuste, por ejemplo 0204 = corriente primaria del TC."],
  ["EESS (entrega)", "Migración", "Nombre de la entrega de referencia usada en los ejemplos (printout y homologación de otra revisión del mismo motor). Sirve de contraste, no de origen."],
  ["Firmware", "Migración", "Programa interno del relé. Su versión define qué funciones y rangos están disponibles."],
  ["HMI", "Señales", "Panel frontal del relé: pantalla, teclas y LED con que se opera localmente."],
  ["Information routing", "Señales", "Editor de DIGSI 5 que asigna señales a entradas, salidas, LED, registros y comunicaciones. Equivale a la matriz de DIGSI 4."],
  ["Inyección secundaria", "Validación", "Prueba en que una maleta aplica corrientes y tensiones al relé por sus bornes secundarios para comprobar arranques, tiempos y disparos."],
  ["Masking I/O (matriz)", "Señales", "Matriz de configuración de DIGSI 4 que cruza señales con entradas, salidas y LED."],
  ["Measuring-point routing", "Señales", "Editor de DIGSI 5 que conecta los bornes físicos de corriente y tensión con los puntos de medida."],
  ["Mode (On / Off / Test)", "Protección", "Estado de una función o etapa en DIGSI 5. Off la desactiva; equivale al ∞ o Disabled de DIGSI 4."],
  ["Offline / online", "Migración", "Offline es el proyecto en el PC; online es el equipo real conectado. Se comparan antes de la puesta en servicio."],
  ["Plugin TEA-X", "Migración", "Complemento de DIGSI 5 que exporta e importa dispositivos en formato TEA-X."],
  ["S4 / S5", "Migración", "Abreviaturas de SIPROTEC 4 y SIPROTEC 5."],
  ["Secundario / primario (valores)", "Electricidad", "Un ajuste en secundarios está referido a la salida del TC o TP (por ejemplo 5 A); en primarios, a la red (por ejemplo 600 A)."],
  ["TMS / multiplicador", "Protección", "Factor que desplaza en el tiempo una curva inversa. Mismo umbral con otro TMS da otro tiempo de disparo."],
  ["Toroidal (TC)", "Electricidad", "TC en forma de anillo que abraza los tres conductores y mide directamente la corriente residual a tierra."],
  ["Homologación", "Migración", "Documento que justifica la equivalencia entre la función antigua y la nueva cuando no son idénticas."],
  ["Paso (stepSize)", "Validación", "Resolución de un campo en DIGSI 5. Un valor puede redondearse al paso; la Academia lo marca como «Coincide al paso»."]
);
glosario.sort((a,b)=>a[0].localeCompare(b[0],"es"));

function archivosLegibles() {
  const filas = [
    ["CSV de DIGSI 4 (.csv, .txt)","DIGSI 4 Manager → clic derecho en el equipo → Export device","Academia y Migrador","Origen de todos los ajustes y la matriz. Es el archivo principal para validar."],
    ["TEA-X (.teax, .xml)","DIGSI 5 → clic derecho en el dispositivo → Export → TEA-X","Academia y Migrador","Destino: ajustes de SIPROTEC 5 con rangos y pasos."],
    ["DEX de DIGSI 4 (.dex)","DIGSI 4 → exportación de dispositivo","Migrador (solo metadatos)","Identidad: MLFB, versión. Los ajustes binarios no se leen."],
    ["XRIO / XML / TXT","Software de pruebas o exportaciones","Migrador","Referencia de ajustes en formatos alternativos."],
    ["Printout PDF de DIGSI 4 (impresión de ajustes)","DIGSI 4 → equipo abierto → Archivo → Imprimir (Print) → ajustes, con texto (no escaneado)","Academia","Alternativa al CSV como origen: se leen dirección, valor y grupo de cada tabla. Solo trae lo que se imprimió (por ejemplo, puede faltar la función flexible)."],
    ["Printout PDF de DIGSI 5 (impresión del equipo)","DIGSI 5 → dispositivo → Imprimir, con la sección «Parámetros» (en español o inglés)","Academia","Alternativa al TEA-X como destino: se lee el número, el nombre y el valor de cada parámetro y se traduce a la estructura del TEA-X con un diccionario aprendido de equipos de la obra. Trae solo las funciones instanciadas, sin rangos ni pasos; lo que no se pueda traducir queda «Sin destino»."],
    ["PDF de planos o estudio","Ingeniería del proyecto","Academia (se ven junto a cada ajuste)","Evidencia para el veredicto. No se leen como datos."],
    ["DXF / DWG","CAD de ingeniería","Migrador","Planos en formato CAD."],
    ["Imágenes (fotos de placas, capturas)","Terreno o pantalla","Migrador con IA","Lectura asistida de placas o pantallas; siempre se revisa a mano."],
    ["Proyecto DIGSI 5 (.dp5v110 y carpeta System/PEData.plf)","DIGSI 5","Nadie","Base de datos cerrada: los valores de ajuste no se pueden extraer. Exporta un TEA-X o imprime el printout. Sus Logs (.log) sí se leen como texto: muestran desde qué TEA-X se creó y qué se cambió a mano."],
    ["SCD / ICD / IID","Ingeniería IEC 61850","Nadie (como datos)","Se revisan en la herramienta IEC 61850."],
  ];
  main.innerHTML = intro("Referencia","Qué archivos se pueden leer",
    "Qué formato sirve para qué, de dónde se saca y qué herramienta lo lee. El «Migrador» es la aplicación aparte que se abre con Iniciar_App.bat; la Academia es esta página.") +
    `<section class="panel">${tablaAcademia(["Formato","De dónde sale","Quién lo lee","Para qué sirve"],filas)}</section>
    <section class="panel"><h2>Cómo exportar los dos archivos principales</h2>
    <p>Los botones abren la página exacta del manual con la zona marcada.</p>${botonesManual(["d4-exportar-menu","d4-exportar","teax-exportar","teax-exportar-figura","teax-importar"])}</section>
    <section class="panel nota"><h2>Recomendaciones</h2><ul>
    <li>Exporta el CSV en inglés o en español; la Academia reconoce ambos.</li>
    <li>Exporta el TEA-X de <strong>un solo dispositivo</strong>. Un proyecto completo pesa mucho y mezcla equipos.</li>
    <li>Nombra los archivos con TAG y fecha, por ejemplo <code>721-PP-012-M_2026-12-09.csv</code>.</li>
    <li>Nunca valides contra el mismo archivo que se usó como plantilla: compara siempre contra el origen.</li></ul>
    <div class="acciones"><a class="btn" href="#recorrido">Revisar un equipo paso a paso →</a></div></section>`;
}

function manualMigracion() {
  const fases = [
    ["Antes de empezar","Reúne el CSV de DIGSI 4, el TEA-X o plantilla de destino, planos y estudio. Haz una copia de todo.",["d4-exportar-menu","d4-exportar","teax-exportar"],"#ruta/archivos"],
    ["Identifica el equipo","Comprueba MLFB, firmware, TAG y grupo activo. Elige el equipo SIPROTEC 5 equivalente.",["d4-mlfb","d5-codigo","d4-grupos"],"#ruta/siprotec"],
    ["Bases de medida","Copia relaciones de TC y TP según la placa. Decide si trabajas en primarios o secundarios.",["sj62-tc","sj62-tp","sk82-tc","d5-puntos-medida","d4-primarios","op-primarias"],"#ruta/medida"],
    ["Traslada las funciones","Para cada dirección S4, ubica función, etapa y ajuste en S5. Convierte unidades y desactiva con Mode = Off lo que estaba en ∞.",["sj62-tabla","sk82-50-51","sk82-umbral","sk82-modo","sk82-49"],"#ruta/mapeo"],
    ["Señales y lógica","Rehace la matriz en Information routing y revisa el CFC importado.",["d4-matriz","d5-routing","d5-routing-bo","d5-cfc-d4"],"#ruta/senales"],
    ["Importa y comprueba","Importa el TEA-X en una copia, revisa la consistencia y compara dispositivos.",["teax-importar","d5-modo-edicion","d5-consistencia","d5-comparar","d5-comparar-menu"],"#ruta/validacion"],
    ["Valida y prueba","Usa el asistente de validación, firma con un segundo revisor y prueba con inyección.",["d5-secuencias","op-secundarias","op-primarias"],"#recorrido"],
  ];
  main.innerHTML = intro("Material de consulta","Manual de migración",
    "El proceso completo en siete fases. Cada fase indica qué hacer, qué lección la explica y dónde está en el manual oficial (la página exacta, con la zona marcada). Carga los manuales una vez en «Mis manuales».") +
    `<div class="acciones"><a class="btn sec" href="#manuales">Mis manuales</a><a class="btn sec" href="#archivos">Qué archivos se pueden leer</a><a class="btn sec" href="#buenas-practicas">Buenas prácticas</a></div>` +
    fases.map(([titulo,texto,refsManual,leccion],i)=>`<section class="panel"><span class="etiqueta">Fase ${i+1}</span><h2>${titulo}</h2><p>${texto}</p>
      ${botonesManual(refsManual)}<p><a href="${leccion}">Leer la explicación →</a></p></section>`).join("") +
    `<section class="panel nota"><h2>Casos resueltos</h2><p>Los <a href="#casos">casos guiados</a> aplican estas fases a equipos reales. El caso del motor (721-PP-010-M) y el del taller de planos (721-PP-012-M) son <strong>equipos distintos</strong>; no mezcles sus valores.</p></section>`;
}
