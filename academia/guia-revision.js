"use strict";

const ubicacionesRevision = [
  ["Identidad y alcance","DIGSI Manager: estación → equipo → propiedades. En Ajustes (Settings), revisa Configuración del equipo y los grupos disponibles. En el CSV usa la cabecera.","Árbol del proyecto → equipo → Información del dispositivo y Hardware y protocolos. Identifica también el grupo de ajustes en Settings.","Cajetín, unifilar y lista de equipos para TAG y ubicación. Portada y tabla de revisión para saber qué estudio aplica."],
  ["TC de fases y de tierra","Ajustes → Datos de red 1 (Power System Data 1). En el 7SJ62 del caso, 0204/0205 son primario/secundario de fase y 0217/0218 son los de tierra. Busca por dirección en el CSV o el printout S4.","Datos de red (Power system) → punto I trifásico o monofásico. En Asignación de puntos de medida (Measuring-point routing), lee bornes y conexión. En Conexiones de grupos funcionales, confirma a qué protección va el punto.","Unifilar: relación junto al símbolo del TC. Trifilar: polaridad, fases, circuito toroidal y sus bornes. Estudio: base usada para calcular los umbrales."],
  ["TP, conexión y V₀","Ajustes → Datos de red 1. En este equipo, 0202/0203 dan kV primarios y V secundarios fase-fase. 0213 indica qué tensiones están declaradas. Anota las tres filas.","Datos de red → punto de medida U → relación y ajuste VT connection. Abre además Asignación de puntos de medida y confirma tipo de conexión y pares de bornes. Luego sigue el punto al grupo que lo consume.","Unifilar: relación de TP. Trifilar y control: pares de bornes, continuidad y circuito residual. Distingue el CPT de mando. En el estudio revisa si la función usa U fase-fase, fase-tierra, secuencia positiva o residual."],
  ["Umbral, retardo y curva 50/51","Ajustes → Grupo de ajustes A/B/C/D → sobrecorriente de fase. Ejemplos S4 del motor: 1202/1203 para I>> y su retardo, 1211 para curva IEC. En Configuración del equipo, 0112 declara la familia de curva disponible.","Ajustes → grupo funcional y lado → 50/51 fase → etapa de tiempo definido o inverso → umbral, tiempo, curva, multiplicador y modo. Confirma el punto I vinculado.","Estudio: tabla por TAG y curva tiempo-corriente. Revisa base, multiplicador y coordinación con elementos aguas arriba y aguas abajo. El plano identifica el circuito y el TC."],
  ["Fuente de tierra y estado 50N/51N","Datos de red 1 para TC de tierra. Configuración del equipo para 0113. En el grupo de ajustes correspondiente, lee 1301 (habilitación) y 1304 (umbral IE>) del 721-PP-012-M.","Grupo funcional → protección de tierra → etapa → Mode y Threshold. En la conexión del grupo verifica si consume 3I₀ calculada o IN/IE medida. Comprueba por separado la escala y el modo.","Trifilar y borneras: de dónde sale la medida. Estudio: tipo de falla, criterio, magnitud y base. Un umbral finito puede estar guardado en una etapa apagada."],
  ["Disparo, permisos y confirmaciones","Ajustes → Masking I/O (Configuration Matrix) y CFC. Ubica cada señal de arranque, disparo o entrada auxiliar y su destino.","Asignación de información (Information routing) → fila de señal → BI, BO, LED, registro o comunicación. Para CFC sigue entradas, condiciones, bloques y salidas.","Mando y contactos: rótulo de borne, NA/NC, bobina y equipo accionado. Matriz de señales y filosofía de control: qué condición ordena, bloquea o confirma. Registra ambos extremos."],
  ["Térmica y sensores RTD","Grupo de ajustes → sobrecarga térmica y ajustes de temperatura. En el 721-PP-012-M revisa 0190/0191 para la interfaz y la matriz/CFC para alarmas y disparos.","Grupo del motor → térmica/temperatura. Comprueba módulos o interfaz, canal y lógica. En Information routing, sigue la alarma o disparo a su destino.","Esquema de sensores: elemento, caja y enlace. Estudio o especificación: umbrales, constantes y acción esperada por canal."],
  ["87T y lados del transformador","Ajustes → Datos de red y grupo de ajustes → diferencial. Anota TC y polaridad por lado, grupo vectorial, modo, bases, pendientes y bloqueos.","Conexiones de grupos funcionales → puntos por lado. Ajustes → diferencial → etapa normal o rápida y sus bloqueos.","Unifilar, trifilar y placa: lados, tensiones, grupo vectorial y TC. Estudio: característica diferencial y estabilización en una base común antes de comparar pendientes."],
  ["Comunicaciones y registros","Ajustes → matriz y configuración de comunicación. Si aplica, contrasta con la configuración IEC 61850 del proyecto.","Árbol del proyecto → Hardware y protocolos, Comunicación, Asignación de información y CFC, según la señal. Comprueba publicador, suscriptor, señal consumida y registro.","Arquitectura de red, lista de señales, configuración de estación y matriz de pruebas. Revisa destino, dirección y comportamiento ante pérdida de señal."]
];

const situacionesRevision = [
  {
    titulo:"0204 / 0205 · TC de fase",
    origen:"CSV del 721-PP-012-M → 0204 = 600 A y 0205 = 5 A. En DIGSI 4: Ajustes → Datos de red 1.",
    archivo:"Migrado archivado → Power system → I trifásico → CT 3-phase: 600/5 A. Verifica aparte bornes y vínculo a la función.",
    documentos:"E-02, partida 721-PP-012-M → TC1/2/3 de 600/5 A. E-04 permite seguir el circuito de medida por fase.",
    pregunta:"¿Qué puedes registrar con esta evidencia?",
    opciones:["Coincide la relación de TC de fase en las tres fuentes","Queda validado el disparo y su circuito","El secundario de fase debe ser de 1 A"], correcta:0,
    razon:"Los valores nominales coinciden. Para validar la medición y el disparo todavía se revisan polaridad, bornes, asignación y pruebas.",
    fila:["0204 / 0205","600/5 A","600/5 A · TC fase","600/5 A · TC fase","E-02/E-04 · 600/5 A","Coincide en valores nominales","Comprobar polaridad y rutas de medida."]
  },
  {
    titulo:"0203 · TP secundario",
    origen:"CSV del 721-PP-012-M → 0202 = 3,30 kV y 0203 = 110 V fase-fase. En DIGSI 4: Ajustes → Datos de red 1.",
    archivo:"Migrado archivado → Power system → U trifásico → VT 3-phase → Rated secondary voltage = 110 V. Revisa también el tipo de conexión y la matriz de bornes.",
    documentos:"E-02 → TP1/2 3,3/0,1 kV, es decir 100 V secundarios. E-08 → CPT 3300/110 V, que alimenta el mando.",
    pregunta:"¿Cómo documentas el ajuste de 110 V del archivo recibido?",
    opciones:["Coincide con el plano de medida porque el CPT es de 110 V","Coincide con DIGSI 4 y discrepa del TP de medida del plano","Se corrige de inmediato a 100 V y se cierra"], correcta:1,
    razon:"Se conservaron los 110 V del origen. Registra los 100 V de E-02 por separado. La revisión y placa del TP, el circuito real y el estudio aplicable permiten resolver la diferencia.",
    fila:["0203","110 V fase-fase","110 V fase-fase","110 V · Rated secondary voltage","E-02 · TP 100 V. E-08 · CPT 110 V","Discrepancia documental","Confirmar revisión, placa, bornes y estudio."]
  },
  {
    titulo:"0213 · Conexión del TP",
    origen:"CSV → 0213 = U12, U23, UE. Lee esos tres canales en Ajustes → Datos de red 1.",
    archivo:"En el TEA-X recibido del caso, VT connection muestra «2 ph-to-ph volt. + VN». El tipo de punto declara «3 ph-to-gnd voltages». En DIGSI 5, abre el punto U y Measuring-point routing.",
    documentos:"E-02 muestra dos TP fase-fase. E-08/E-09 dibujan conexiones externas R14, R15 y R16. Sigue las referencias para saber si hay un circuito residual hacia R17/R18.",
    pregunta:"¿Qué debes revisar después de encontrar el texto equivalente al CSV?",
    opciones:["Aceptar el ajuste por coincidencia del nombre","Buscar solo una etapa de sobretensión","Dejar parcial y revisar el tipo de punto, los bornes y la función que lo consume"], correcta:2,
    razon:"El ajuste escrito y el tipo de punto discrepan. Registra ambos y comprueba cómo aparecen después de importar en una copia offline. Sigue el circuito hasta las funciones que consumen la medida.",
    fila:["0213","U12, U23, UE","Tipo de punto y cableado coherentes","VT connection indica fase-fase + VN. Punto declara fase-tierra.","E-02 / E-08 / E-09 · circuito de tensión","Aplicación parcial","Comprobar importación, tipo de punto, bornes y consumo de medida."]
  },
  {
    titulo:"0113 + 1301 + 1304 · Tierra",
    origen:"CSV → 0113 = tiempo definido, 1301 = OFF y 1304 = 0,25 A. Lee 0113 en Configuración del equipo y 1301/1304 en Grupo A → sobrecorriente de tierra.",
    archivo:"Migrado → sobrecorriente de tierra → Definite-T 1 → Mode Off. El umbral 2,5 A primarios sigue guardado. La auditoría usa el TC de tierra S4 de 10/1 A.",
    documentos:"E-02 rotula el toroidal 50/5 A. Su relación también da 10 y los nominales difieren. Revisa el canal disponible, su escala y el estudio de tierra.",
    pregunta:"¿Qué te dice el umbral de 2,5 A guardado en DIGSI 5?",
    opciones:["El umbral quedó disponible y la etapa sigue apagada","Un umbral finito prueba que la etapa está activa","El toroidal está confirmado porque las dos relaciones dan 10"], correcta:0,
    razon:"0,25 × (10 ÷ 1) = 2,5 A primarios. El modo depende de los tres ajustes y queda Off. La corriente secundaria nominal del canal se verifica aunque ambas relaciones sean 10.",
    fila:["0113 + 1301 + 1304","Tiempo definido / OFF / 0,25 A secundarios","Off y 2,5 A primarios","Off y 2,5 A primarios · Definite-T 1","E-02 · 50/5 A vs S4 10/1 A","Modo y umbral coherentes con S4","Comprobar nominales, canal y variante de tierra."]
  },
  {
    titulo:"4303 · Cambio de ingeniería",
    origen:"CSV → 4303 = 2 s en la supervisión del tiempo de arranque del motor. Busca 4303 en el Grupo A o en el printout S4.",
    archivo:"Ejemplo con la entrega EESS. Printout DIGSI 5, p. 26 PDF: 3 s (ID 1251.1781.11161.108). En DIGSI 5, localiza el grupo motor y la función de supervisión de arranque.",
    documentos:"Informe de homologación 26046-INF-TUN-002-RA, pp. 12 y 20 PDF: documenta el cambio a 3 s por rango. Verifica que la revisión del estudio aplicable respalde el valor de destino.",
    pregunta:"¿Cómo clasificas 3 s frente a 2 s en este ejemplo?",
    opciones:["Es una conversión de segundos a segundos","Es una equivalencia exacta porque figura en el printout","Es una desviación de ingeniería documentada que requiere verificar aprobación"], correcta:2,
    razon:"El valor escrito cambia respecto de S4. Vincula el ajuste al límite de la variante, la justificación y la aprobación aplicable. El caso publicado como referencia de comparación puede ser de otra revisión.",
    fila:["4303","2 s","2 s si es representable y se mantiene el criterio de origen","3 s · ID 1251.1781.11161.108 en EESS","Homologación RA pp. 12 y 20. Printout EESS p. 26.","Desviación de ingeniería documentada","Verificar aprobación y criterio de prueba."]
  },
  {
    titulo:"Trip RTD · Disparo y lógica",
    origen:"En DIGSI 4 revisa la matriz, CFC y 0190/0191 para ubicar interfaz e indicaciones de temperatura. Sigue las señales de alarma y disparo desde su condición hasta la salida.",
    archivo:"En el TEA-X de la prueba se localizaron señales Trip RTD asignadas a BO1. Lee Information routing y abre el CFC del dispositivo para determinar origen y condición de esas señales. El printout EESS p. 60 muestra una lógica OR de ocho avisos hacia Disparo externo 1 para esa otra revisión.",
    documentos:"E-09 identifica dos cajas 7XV5662 y E-08/E-09 muestran el circuito típico de disparo en F6–F7. Contrasta el plano de la partida, la matriz implementada y el ensayo.",
    pregunta:"¿Qué acredita que Trip RTD aparezca asignada a BO1?",
    opciones:["La asignación de la señal a esa salida. Falta verificar lógica, borne y actuación","El CFC del origen quedó reproducido íntegramente","Se comprobó el disparo para los ocho sensores"], correcta:0,
    razon:"Una matriz muestra el vínculo lógico con la salida. La prueba desde el sensor o su señal simulada permite comprobar los bloques, el destino físico y la actuación esperada.",
    fila:["Trip RTD","Interfaz y señales de temperatura","Alarma y disparo según lógica aprobada","Trip RTD → BO1 en el archivo revisado","E-08 / E-09 y matriz. EESS p. 60 como contraste de otra revisión.","Ruta identificada","Comprobar CFC, borne y actuación de extremo a extremo."]
  }
];

const controlesRevision = [
  ["Identidad y versiones","Inventario de archivos con TAG, MLFB, firmware, grupo de ajustes, fecha/revisión y responsable. Conserva el archivo recibido y trabaja sobre una copia."],
  ["Configuración y medidas","Rutas completas de funciones y puntos de medida. Registra fuentes de fase, neutro y tensión, nominales y polaridad. Una consistencia sin alertas solo acredita las comprobaciones internas que efectúa el software."],
  ["Ajustes y cambios de ingeniería","Origen, recálculo, observado y fuente de respaldo por cada fila. Registra también valores latentes, dependencias y qué venía en la plantilla. Los cambios de rango, curva o tiempo requieren justificación y aprobación."],
  ["Señales y lógica","Traza arranques, bloqueos, disparos, posiciones, enclavamientos, CFC, LED/HMI y registrador. En IEC 61850, revisa publicadores, suscriptores, reportes y GOOSE según el alcance."],
  ["Pruebas y liberación","Plan aprobado, archivo ensayado, precondición, esperado, observado, tiempo, veredicto y responsable. Incluye operación, no operación, bloqueo, reposición y comprobación de extremo a extremo. Conserva respaldos, desviaciones y plan de reversión."]
];

function guiaBuenasPracticas() {
  main.innerHTML = intro("Guía de consulta", "Buenas prácticas de migración", "Aplica estos controles desde que recibes el respaldo hasta que entregas el informe de revisión.") +
    accesosSeccion([["guia-evidencia","Reunir evidencias"],["guia-correspondencia","Construir correspondencias"],["guia-controles","Revisar y cerrar"],["guia-validar","Validar un archivo"]]) +
    `<section class="panel lectura-tecnica" id="guia-evidencia"><h2>Reúne las evidencias de la misma revisión</h2>
    <p>En una sustitución se traslada el comportamiento previsto de la protección. Antes de revisar valores, identifica el equipo, qué mide, qué funciones protegen el circuito y qué señales intercambia con otros equipos.</p>
    ${tablaAcademia(["Evidencia","Qué puedes afirmar","Qué haces si discrepa"],[
      ["CSV, DEX y printout S4","El CSV y printout documentan valores y grupos. El DEX aporta identificación y metadatos al migrador.","Contrasta TAG, MLFB, revisión, versión y grupos. Solicita la fuente concordante y conserva ambas lecturas."],
      ["Plantilla, TEA-X migrado y referencia","La plantilla muestra la estructura disponible. El migrado muestra lo entregado. La referencia describe cómo se configuró otra revisión.","Identifica qué se heredó y qué provino de una regla. Conserva el origen de cada dato aunque los valores coincidan."],
      ["Planos y matriz de señalización","Muestran circuito, relaciones, polaridad, bornes, mando y señalización según su revisión.","Verifica aplicabilidad, últimas revisiones y continuidad entre láminas. Anota el número de hoja y el circuito."],
      ["Estudio de protecciones y homologación","El estudio aprobado fija el criterio y los valores de ingeniería. La homologación documenta el tratamiento de los cambios.","Identifica si la diferencia es una conversión, una desviación de rango, un rediseño o un pendiente. Vincula los cambios a su aprobación."]
    ])}</section>
    <section class="panel lectura-tecnica" id="guia-correspondencia"><h2>Construye una correspondencia que se pueda repetir</h2>
    <ol><li>Desde el origen, anota dirección, grupo, valor y unidad. Localiza en el destino el objeto, lado, función, variante, etapa y punto de medida.</li>
    <li>Compara qué inicia, bloquea y repone la función. Lee modo global y modo de etapa. Un umbral infinito, un retardo infinito y un bloqueo pueden tener efectos diferentes.</li>
    <li>Recalcula en la base del campo S5. Registra fórmula, frecuencia, precisión, rango y paso. Si el ajuste queda fuera de rango, registra la alternativa y quién debe resolverla.</li>
    <li>Compara esperado y observado en una copia offline. Si hace falta demostrar una regla del migrador, genera otra copia de prueba con un valor de origen distinto al de plantilla.</li></ol>
    ${tablaAcademia(["Patrón","Ejemplo","Qué compruebas"],[
      ["Directo","0,20 s en una etapa equivalente.","Mismo significado, modo y unidad."],
      ["Conversión","2,5 A secundarios con TC 600/5 A equivalen a 300 A primarios.","Circuito, base y relación empleados."],
      ["Uno a varios","15 min y tres subperíodos → ventana de 15 min y actualización cada 5 min.","Ambos campos y sincronización."],
      ["Varios a uno","Tiempo térmico y factor de enfriamiento → constante de enfriamiento.","Conversión, unidad, condiciones y variante."],
      ["Estructural","Tierra por suma calculada 3I₀ o por entrada IN.","Hardware, bornes, punto, vínculo al grupo y fuente usada por la etapa."],
      ["Requiere ingeniería","Diferencial con otro cálculo de estabilización.","Curvas, bases, límites y ensayo de operación y restricción."]
    ])}</section>
    <section class="panel lectura-tecnica" id="guia-controles"><h2>Revisa y cierra con evidencia</h2>
    ${tablaAcademia(["Control","Evidencia que debes conservar"],controlesRevision)}
    <div class="nota">La revisión documental deja una trazabilidad. La aceptación funcional requiere el plan de ensayo, sus resultados y la aprobación correspondiente. Las pruebas sobre equipos las ejecuta personal calificado.</div></section>
    <section class="panel lectura-tecnica" id="guia-validar"><h2>Buenas prácticas al validar un archivo migrado</h2>
    ${tablaAcademia(["Práctica","Por qué"],[
      ["Cuatro ojos: quien migra no aprueba su propio trabajo","Una segunda persona con las mismas evidencias detecta errores que el autor ya no ve. Los informes de incidentes de NERC y WPRC atribuyen muchos disparos indebidos a errores de ajuste no revisados."],
      ["Importar no es validar","DIGSI 5 acepta valores dentro de rango aunque no sean los del estudio. La consistencia solo prueba que el archivo es coherente."],
      ["Relaciones TC/TP según placa y unifilar","Un error de relación multiplica el error en todos los umbrales. Es una de las causas más comunes de operación incorrecta."],
      ["Declara la base: primarios o secundarios","DIGSI 4 exporta secundarios y DIGSI 5 puede mostrar primarios. Comparar sin convertir da diferencias falsas o esconde las reales."],
      ["Un grupo de ajustes cada vez","Mezclar grupos A y B lleva a aprobar valores de otro escenario de operación."],
      ["Lo que no tiene regla no está validado","Cada dirección sin correspondencia necesita una decisión escrita."],
      ["Sigue cada disparo hasta la bobina","Un ajuste correcto sin salida asignada no protege."],
      ["Compara offline contra online antes de energizar","Compare devices detecta cambios hechos en el equipo después de la revisión."],
      ["Prueba con inyección y documenta","Los ensayos secundarios y primarios son la única prueba de comportamiento. Guarda resultado esperado y obtenido."],
      ["Conserva la evidencia firmada","El informe, el CSV de la revisión y los archivos usados permiten auditar la decisión años después."],
    ])}
    <div class="acciones"><a class="btn" href="#mis-archivos">Abrir el asistente de validación →</a></div></section>
    <div class="acciones"><a class="btn" href="#revisar-entrega">Practicar con una entrega recibida →</a><a class="btn sec" href="#revision">Abrir lista de revisión</a></div>` +
    refs(["retrofit","digsi4sistema","digsi5ayuda","teax","ingenieria","bornes","cfc","protocolos","servicio","residual","ut4","ut5"]);
}

const columnasRegistroRevision = ["Dirección S4 o señal","Valor original y unidad","Valor esperado o criterio","Observado y ruta S5","Documento, revisión y página/lámina","Estado","Acción pendiente y responsable"];

function revisarEntrega() {
  main.innerHTML = intro("Taller de revisión · 721-PP-012-M", "Revisa una migración recibida", "Busca el valor de origen, localiza el campo de destino, contrasta la evidencia y registra tu veredicto.") +
    `<div class="subnav"><a href="#mis-archivos">Revisar mis propios archivos →</a></div>` +
    accesosSeccion([["recepcion","Recibir y abrir"],["donde-leer","Dónde leer cada ajuste"],["practica-revision","Practicar"],["registro-entrega","Exportar registro"]]) +
    `<section class="panel lectura-tecnica" id="recepcion"><h2>Qué haces cuando te llega un TEA-X</h2>
    <ol>
    <li><strong>Identifica la entrega.</strong> Guarda una copia intacta del archivo recibido. Pide el CSV S4 con todos los grupos exportados y la matriz, el DEX o respaldo DIGSI 4, el informe de migración, el printout S5 de la misma entrega, los planos aplicables, el estudio aprobado y las desviaciones autorizadas. Si te entregan solo el TEA-X, registra qué fuentes faltan y limita la conclusión a lo visible en destino.</li>
    <li><strong>Abre el origen en modo offline.</strong> En DIGSI Manager ubica la estación y el equipo. Abre Ajustes (Settings). Para cada fila copia dirección, grupo, unidad y base. El CSV o printout sirve para buscar el número exacto. Conserva las direcciones como texto para leer los ceros iniciales. Si el grupo requerido falta en la exportación, revisa el respaldo aplicable.</li>
    <li><strong>Lee el destino en una copia offline.</strong> Confirma en Información del dispositivo y Hardware y protocolos el equipo y variante. Si tu edición y el archivo permiten importar, usa Importar TEA-X desde el proyecto o dispositivo compatible del árbol. Revisa los mensajes y registra cómo quedan la estructura, las asignaciones y el grupo. Genera un nuevo printout si necesitas fijar lo que DIGSI 5 interpretó.</li>
    <li><strong>Busca primero el circuito y después el campo.</strong> Abre el unifilar, ubica el TAG y pasa al trifilar, borneras o mando. Registra hoja, revisión, borne, sentido y equipos involucrados. Ubica en el estudio la fila por TAG y función, su base, curva y tiempos, y en la homologación cualquier cambio autorizado.</li>
    <li><strong>Recalcula y clasifica.</strong> Compara esperado desde S4, observado en S5 y criterio de ingeniería. Registra por separado coincidencia, discrepancia documental, aplicación parcial, cambio de ingeniería o falta de evidencia. Si el resultado depende de una lógica o una prueba, escribe específicamente qué falta comprobar.</li>
    </ol></section>
    <section class="panel lectura-tecnica" id="donde-leer"><h2>Dónde leer cada tipo de ajuste</h2>
    <p>Las rutas nombran los editores o secciones que debes abrir. El nombre y la disponibilidad de las funciones varían con el idioma, la versión y el equipo. Las direcciones de ejemplo corresponden al caso indicado.</p>
    ${tablaAcademia(["Dato a revisar","DIGSI 4 / respaldo","DIGSI 5 / printout","Planos e ingeniería"],ubicacionesRevision)}
    <div class="acciones"><a class="btn sec" href="#casos">Buscar una dirección en los expedientes</a><a class="btn sec" href="#planos">Leer los planos del 721-PP-012-M</a></div></section>
    <section class="panel seccion" id="practica-revision"><h2>Practica con la evidencia del caso</h2>
    <p>Elige un ajuste, abre las tres fuentes y decide qué anotar. Cada respuesta correcta agrega una fila a tu registro de práctica.</p>
    <div class="control elegir-revision"><label for="tema-revision">Ajuste a revisar</label><select id="tema-revision">${situacionesRevision.map((s,i)=>`<option value="${i}">${escaparTexto(s.titulo)}</option>`).join("")}</select></div>
    <div id="paso-revision"></div></section>
    <section class="panel seccion lectura-tecnica" id="registro-entrega"><h2>Registro que puedes aplicar a otra entrega</h2>
    <p>Descarga una plantilla para registrar una fila por dirección o señal. Guarda las referencias a versiones, láminas o páginas junto al valor observado. Las filas de práctica se exportan en un archivo separado.</p>
    <p id="avance-revision" class="muted" role="status"></p><div id="filas-revision"></div>
    <div class="acciones"><button class="btn" type="button" id="descargar-plantilla-revision">Descargar plantilla CSV</button><button class="btn sec" type="button" id="descargar-practica-revision" disabled>Descargar práctica CSV</button></div></section>` +
    refs(["digsi4sistema","sj4","digsi5ayuda","teax","bornes","servicio"]);
  enlazarRevisionEntrega();
}

function enlazarRevisionEntrega() {
  const temas = document.querySelector("#tema-revision");
  const paso = document.querySelector("#paso-revision");
  const registro = document.querySelector("#filas-revision");
  const descargarPractica = document.querySelector("#descargar-practica-revision");
  estado.revisionEntrega ??= [];
  const revisadas = estado.revisionEntrega;
  const filas = () => situacionesRevision.filter((_, i)=>revisadas.includes(i)).map(s=>s.fila);
  const siguiente = situacionesRevision.findIndex((_, i)=>!revisadas.includes(i));
  if (siguiente !== -1) temas.value = String(siguiente);

  function pintarRegistro() {
    const evidencia = filas();
    document.querySelector("#avance-revision").textContent = `${evidencia.length} de ${situacionesRevision.length} comprobaciones registradas`;
    registro.innerHTML = evidencia.length ? tablaAcademia(columnasRegistroRevision,evidencia.map(f=>f.map(escaparTexto))) : "";
    descargarPractica.disabled = !evidencia.length;
  }

  function pintarPaso() {
    const actual = Number(temas.value);
    const s = situacionesRevision[actual];
    const fuentes = [["Origen · DIGSI 4",s.origen],["Destino · archivo recibido",s.archivo],["Planos e ingeniería",s.documentos]];
    paso.innerHTML = `<div class="evidencias-revision">${fuentes.map(([titulo,texto])=>`<details class="tabla-desplegable"><summary>${titulo}</summary><p>${escaparTexto(texto)}</p></details>`).join("")}</div>
      <form id="form-revision"><h3 id="pregunta-revision">${s.pregunta}</h3>
      <div class="opciones" role="radiogroup" aria-labelledby="pregunta-revision">${s.opciones.map((o,i)=>`<label><input type="radio" name="veredicto" value="${i}" required>${o}</label>`).join("")}</div>
      <button class="btn" type="submit">Comprobar veredicto</button><p class="respuesta" role="status" hidden></p></form>`;
    const abiertas = new Set();
    const paneles = [...paso.querySelectorAll("details")];
    paneles.forEach(d=>d.addEventListener("toggle",()=>{ if(d.open) abiertas.add(d); }));
    paso.querySelector("form").onsubmit = evento => {
      evento.preventDefault();
      const respuesta = paso.querySelector("[role='status']");
      const checked = new FormData(evento.currentTarget).get("veredicto");
      const consultadas = paneles.every(d=>d.open || abiertas.has(d));
      const correcto = consultadas && checked === String(s.correcta);
      respuesta.hidden = false;
      respuesta.classList.toggle("ok",correcto);
      respuesta.textContent = correcto ? s.razon : consultadas ? "Vuelve a contrastar las tres lecturas y comprueba qué evidencia respalda tu decisión." : "Abre las tres fuentes antes de comprobar el veredicto.";
      if (correcto && !revisadas.includes(actual)) {
        revisadas.push(actual);
        guardar();
        pintarRegistro();
      }
    };
  }

  function descargar(nombre, datos) {
    const csv = [columnasRegistroRevision,...datos].map(f=>f.map(c=>`"${c.replaceAll('"','""')}"`).join(";")).join("\r\n");
    const url = URL.createObjectURL(new Blob(["\uFEFF",csv,"\r\n"],{type:"text/csv;charset=utf-8"}));
    const enlace = document.createElement("a");
    enlace.href = url;
    enlace.download = nombre;
    enlace.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  }

  temas.onchange = pintarPaso;
  document.querySelector("#descargar-plantilla-revision").onclick = ()=>descargar("plantilla-revision-digsi.csv",[columnasRegistroRevision.map(()=>"")]);
  descargarPractica.onclick = ()=>descargar("practica-revision-721-PP-012-M.csv",filas());
  pintarPaso();
  pintarRegistro();
}
