"use strict";

// Asistente «Validar un archivo migrado»: ocho etapas con procedimiento, referencias visuales al manual,
// chequeos automáticos (validacion.js) y registro firmado. La sesión se guarda en este navegador.

const claveSesionValidacion = "academia-digsi-validacion-v1";

const etapasValidacion = [
  {id:"evidencias", titulo:"Reúne las evidencias",
    objetivo:"Tener en la mesa todo lo necesario antes de empezar. Validar sin el origen es imposible: solo se puede comparar contra algo.",
    pasos:[
      "<strong>Origen (DIGSI 4):</strong> en DIGSI 4 Manager, clic derecho sobre el equipo → <em>Export device</em>. Elige el formato <strong>CSV</strong>. Es un texto con todas las direcciones (0204, 1202…) y sus valores. Si solo tienes el <strong>printout PDF de DIGSI 4</strong> (por ejemplo, en los antecedentes de la homologación), también sirve: la Academia lee sus tablas de ajustes.",
      "<strong>Destino (DIGSI 5):</strong> en el proyecto, clic derecho sobre el dispositivo migrado → <em>Export</em> → <strong>TEA-X</strong>. Exporta <strong>un solo dispositivo</strong>. El TEA-X es un XML con todos los ajustes de SIPROTEC 5.",
      "<strong>Ingeniería:</strong> unifilar y trifilar de la partida, estudio de protecciones (tabla de ajustes y curvas) y, si existe, el printout de DIGSI 5 o el informe de homologación.",
      "Anota en un papel o en la nota de abajo: TAG del equipo, revisión de cada plano y fecha del estudio. Sin versión, una evidencia no sirve.",
    ],
    refs:["d4-exportar-menu","d4-exportar","teax-exportar","teax-exportar-figura"],
    checklist:["Tengo el CSV o el printout PDF de DIGSI 4 del equipo correcto","Tengo el TEA-X de un único dispositivo exportado desde DIGSI 5","Tengo planos y estudio con su revisión anotada","Trabajo sobre una copia, no sobre el proyecto que va al equipo"]},
  {id:"identidad", titulo:"Comprueba la identidad",
    objetivo:"Asegurar que comparas el equipo correcto con su reemplazo correcto. Un 7SJ62 de otra celda puede tener ajustes parecidos y llevarte a aprobar algo equivocado.",
    pasos:[
      "El <strong>MLFB</strong> es el número de pedido del SIPROTEC 4 (por ejemplo 7SJ6215-…). Dice qué hardware y funciones tiene el equipo.",
      "El <strong>código de producto</strong> identifica el SIPROTEC 5 (por ejemplo 7SK82…). Comprueba que la familia es la prevista para el reemplazo.",
      "Compara el TAG del CSV con el nombre del dispositivo en DIGSI 5 y con el cajetín de los planos.",
      "Comprueba los <strong>grupos de ajustes</strong>: el asistente compara el grupo A con el grupo 1 de DIGSI 5. Si el origen usa B, C o D, revísalos aparte.",
    ],
    refs:["d4-mlfb","d5-codigo","sj62-grupos"],
    checklist:["El TAG coincide en CSV, DIGSI 5 y planos","El MLFB y el código de producto corresponden al reemplazo previsto","Sé qué grupo de ajustes está activo en el origen"],
    auto:"identidad"},
  {id:"bases", titulo:"Revisa las bases de medida (TC y TP)",
    objetivo:"Todos los umbrales de corriente y tensión dependen de las relaciones de los transformadores. Si la relación está mal, todo lo demás estará mal aunque los números «coincidan».",
    pasos:[
      "En DIGSI 4, <strong>0204/0205</strong> son la corriente primaria y secundaria del TC de fases (por ejemplo 600/5 A). <strong>0217/0218</strong> son las del TC de tierra.",
      "<strong>0202/0203</strong> son la tensión primaria (kV) y secundaria (V) del TP. <strong>0213</strong> dice cómo están conectados.",
      "En DIGSI 5 están en <em>Power-system data</em> → <em>CT 3-phase</em> / <em>VT 3-phase</em>. Las entradas físicas se ven en <em>Measuring-points routing</em>.",
      "Compara cada relación con la placa del transformador en el unifilar. Si el plano y el CSV no coinciden, no lo corrijas: regístralo como discrepancia.",
      "Decide en qué base comparas. DIGSI 4 exporta valores <strong>secundarios</strong>; el TEA-X puede estar en primarios. El asistente lo deduce y convierte por ti.",
    ],
    refs:["sj62-tc","sj62-tp","sk82-tc","d5-puntos-medida","d5-modo-edicion","d4-primarios"],
    checklist:["Relación TC de fases igual en CSV, TEA-X y unifilar","Relación TC de tierra (o toroidal) comprobada","Relación y conexión del TP comprobadas","Sé si el TEA-X está en primarios o en secundarios"],
    auto:"bases"},
  {id:"ajustes", titulo:"Compara ajuste por ajuste",
    objetivo:"Comprobar que cada valor de protección llegó a su sitio con la conversión correcta. El asistente propone un estado; tú confirmas con la evidencia.",
    pasos:[
      "Empieza por los estados <strong>Difiere</strong> y <strong>Fuera de rango</strong>: son los que pueden dejar un motor sin protección o disparando de más.",
      "<strong>Coincide al paso</strong> significa que DIGSI 5 redondeó al paso del campo (por ejemplo 0,01 s). Comprueba que la diferencia no cambie la coordinación.",
      "<strong>Equivalencia funcional</strong>: en DIGSI 4 un umbral ∞ apaga la etapa. En DIGSI 5 eso se hace con <em>Mode = Off</em>. Comprueba el Mode.",
      "Lee cada etapa como una frase: «si la corriente supera <em>Threshold</em> durante <em>Operate delay</em>, dispara».",
      "Un valor igual no basta: confirma también que la etapa está en el grupo funcional correcto y conectada al punto de medida correcto.",
    ],
    refs:["sk82-umbral","sk82-modo","sk82-50-51","sk82-49"],
    checklist:["Revisé todos los ajustes con estado Difiere o Fuera de rango","Comprobé el Mode de las etapas desactivadas con ∞","Comparé los ajustes clave contra el estudio de protecciones"],
    auto:"ajustes"},
  {id:"sin-destino", titulo:"Funciones sin destino y equivalencias",
    objetivo:"Lo que no tiene regla no está validado. Hay que decidir, con evidencia, si falta, si no aplica o si se resolvió de otra forma.",
    pasos:[
      "Revisa la lista de direcciones del CSV que no tienen correspondencia en el perfil. Para cada una, decide: no aplica, falta en DIGSI 5 o se resolvió con otra función.",
      "Si una función estaba <em>Disabled</em> en DIGSI 4 (por ejemplo 0142 = Disabled), en DIGSI 5 debe estar ausente o con todas sus etapas en <em>Mode Off</em>.",
      "Si DIGSI 5 trae funciones que el origen no tenía, deben quedar desactivadas salvo que el estudio diga lo contrario.",
    ],
    refs:["sk82-modo","d5-desde-d4"],
    checklist:["Cada dirección sin correspondencia tiene una decisión anotada","Las funciones deshabilitadas en el origen están desactivadas en DIGSI 5","Las funciones nuevas de DIGSI 5 están justificadas o desactivadas"],
    auto:"sinDestino"},
  {id:"senales", titulo:"Señales, disparos y lógica",
    objetivo:"Un ajuste perfecto no sirve si el disparo no llega a la bobina del interruptor. Esta parte no se puede comparar de forma automática: se revisa a mano.",
    pasos:[
      "En DIGSI 4, la <strong>matriz de configuración</strong> (Masking I/O) cruza cada señal con entradas binarias (BI), salidas binarias (BO) y LED.",
      "En DIGSI 5 lo mismo está en <strong>Information routing</strong>. Busca cada disparo de protección y confirma su salida binaria.",
      "Sigue cada disparo hasta el plano de mando: borne de la salida, contacto, bobina del interruptor.",
      "Si había <strong>CFC</strong> (lógica programada) en DIGSI 4, se puede importar en DIGSI 5, pero sus señales cambian de nombre y hay que reconectarlas a mano.",
      "Revisa también las entradas que bloquean o habilitan funciones (por ejemplo posición del interruptor).",
    ],
    refs:["d4-matriz","d5-routing","d5-routing-bo","d5-cfc-d4"],
    checklist:["Cada disparo de protección llega a la salida binaria correcta","Las entradas binarias de posición y bloqueo están asignadas","Los LED y alarmas siguen la filosofía de la planta","La lógica CFC está revisada o documentada como pendiente"]},
  {id:"digsi5", titulo:"Comprueba dentro de DIGSI 5",
    objetivo:"El archivo tiene que abrirse sin errores en DIGSI 5 y pasar la comprobación de consistencia. Luego se prueba con inyección antes de poner el equipo en servicio.",
    pasos:[
      "Importa el TEA-X en una <strong>copia</strong> del proyecto. Anota cualquier aviso de importación.",
      "Ejecuta la <strong>comprobación de consistencia</strong>. No se puede cargar al equipo con inconsistencias.",
      "Usa <strong>Compare devices</strong> contra la referencia o contra el equipo real (offline-online) para ver diferencias.",
      "Prepara <strong>secuencias de prueba</strong> para las funciones principales y realiza pruebas secundarias con una maleta de inyección.",
      "Antes de energizar: pruebas primarias o de puesta en servicio según el procedimiento de la planta.",
    ],
    refs:["d5-consistencia","d5-comparar","d5-comparar-menu","d5-secuencias","op-secundarias","op-primarias"],
    checklist:["El TEA-X se importa sin errores en una copia","La comprobación de consistencia no muestra errores","Compare devices no muestra diferencias sin explicar","Hay un plan de pruebas secundarias firmado"]},
  {id:"informe", titulo:"Informe y firmas",
    objetivo:"Dejar constancia de qué se revisó, con qué evidencia y quién lo hizo. Una segunda persona debe verificar la revisión (principio de cuatro ojos).",
    pasos:[
      "Completa el nombre de quien revisa y de quien verifica. No pueden ser la misma persona.",
      "Elige la conclusión. «Apto» solo si no quedan diferencias sin explicar ni etapas pendientes.",
      "Descarga el CSV con todas las filas y el informe imprimible. Guárdalos junto al proyecto con la fecha.",
    ],
    refs:[], checklist:[], auto:"informe"},
];

function cargarSesionValidacion() {
  try { return JSON.parse(localStorage.getItem(claveSesionValidacion)) || {}; } catch { return {}; }
}

function guardarSesionValidacion(sesion) {
  try { localStorage.setItem(claveSesionValidacion,JSON.stringify(sesion)); return true; } catch { return false; }
}

let sesionValidacion = cargarSesionValidacion();
sesionValidacion.checks ??= {};
sesionValidacion.notas ??= {};

function firmaEntrega(csv,teax) {
  return [csv.name,csv.size,teax.name,teax.size].join("|");
}

function persistirEntrega() {
  if (!entregaCargada) return;
  sesionValidacion.firma = entregaCargada.firma;
  sesionValidacion.registros = Object.fromEntries(entregaCargada.registros);
  guardarSesionValidacion(sesionValidacion);
}

function etiquetaEstado(estado) {
  return `<span class="estado-auto estado-${estado}">${escaparTexto(estadosAutomaticos[estado] || estado)}</span>`;
}

function revisarArchivosPropios() {
  const actual = Math.min(Math.max(Number(sesionValidacion.etapa) || 0,0),etapasValidacion.length-1);
  main.innerHTML = intro("Opcional","Comparación automática de archivos",
    "Ocho etapas para comprobar un TEA-X de DIGSI 5 contra la exportación de DIGSI 4, aunque nunca hayas trabajado con protecciones. Cada paso indica qué leer y dónde está en el manual. Los archivos se procesan solo en este navegador.") +
    `<nav class="etapas-validacion" aria-label="Etapas de la validación"><ol>${etapasValidacion.map((e,i)=>`<li><button type="button" data-etapa="${i}">
      <span class="num">${i+1}</span><span>${e.titulo}</span><span class="hecho" data-etapa-hecha="${i}"></span></button></li>`).join("")}</ol></nav>
    <div id="etapa-validacion"></div>`;
  main.querySelector(".etapas-validacion").onclick = e=>{
    const b = e.target.closest("[data-etapa]");
    if (b) mostrarEtapa(Number(b.dataset.etapa),true);
  };
  mostrarEtapa(actual,false);
}

function avanceEtapa(i) {
  const e = etapasValidacion[i];
  const marcados = Object.values(sesionValidacion.checks[e.id] || {}).filter(Boolean).length;
  return {marcados,total:e.checklist.length};
}

function pintarAvanceEtapas() {
  etapasValidacion.forEach((e,i)=>{
    const {marcados,total} = avanceEtapa(i);
    const celda = main.querySelector(`[data-etapa-hecha="${i}"]`);
    if (celda) celda.textContent = total ? (marcados===total ? "✓" : `${marcados}/${total}`) : "";
  });
}

// Páginas del manual propias de cada pareja de equipos. Sin entrega cargada se muestran las del caso motor.
const refsEquipoValidacion = {
  motor: {identidad:["sj62-grupos"], bases:["sj62-tc","sj62-tp","sj62-tabla","sk82-tc","sk82-tc-ejemplo"],
    ajustes:["sk82-umbral","sk82-modo","sk82-50-51","sk82-49"], "sin-destino":["sk82-modo"]},
  alimentador: {identidad:["sj62-grupos"], bases:["sj62-tc","sj62-tp","sj62-tabla","sj82-tc","sj82-tabla"],
    ajustes:["sj82-umbral","sj82-modo","sj82-50-51"], "sin-destino":["sj82-modo"]},
  compacto: {identidad:["sj80-grupos"], bases:["sj80-tc","sj80-tp","sj80-tabla","sx800-tc","sx800-tabla"],
    ajustes:["sx800-umbral","sx800-modo","sx800-50-51"], "sin-destino":["sx800-modo"]},
  transformador: {identidad:["ut6-grupos"], bases:["ut6-topologia","ut6-tc","ut6-tabla","ut6-grupo-vectorial","ut8-tc","ut8-tabla","ut8-grupo-vectorial"],
    ajustes:["ut6-diferencial","ut8-diferencial","ut8-umbral","ut8-modo"], "sin-destino":["ut8-modo"]},
};

function refsDeEtapa(e) {
  const propios = refsEquipoValidacion[entregaCargada?.perfil]?.[e.id];
  if (!propios) return e.refs;
  const deEquipo = /^(sj62|sk82)-/;
  return [...new Set([...propios,...e.refs.filter(r=>!deEquipo.test(r))])];
}

function mostrarEtapa(i,enfocar) {
  sesionValidacion.etapa = i;
  guardarSesionValidacion(sesionValidacion);
  const e = etapasValidacion[i];
  main.querySelectorAll("[data-etapa]").forEach(b=>b.toggleAttribute("aria-current",Number(b.dataset.etapa)===i));
  const contenedor = main.querySelector("#etapa-validacion");
  const checks = sesionValidacion.checks[e.id] || {};
  const refs = refsDeEtapa(e);
  const capturas = refs.map(capturaPropia).filter(Boolean).join("");
  const perfil = entregaCargada?.perfil && perfilesRevision[entregaCargada.perfil];
  const avisoEquipo = refsEquipoValidacion.motor[e.id] ? (perfil ?
    `Páginas de los manuales de tu entrega (${escaparTexto(perfil.nombre)}).` :
    "Mientras no cargues una entrega, se muestran las del caso motor (7SJ62 → 7SK82).") : "";
  contenedor.innerHTML = `<section class="panel etapa" aria-labelledby="titulo-etapa">
    <span class="etiqueta">Etapa ${i+1} de ${etapasValidacion.length}</span><h2 id="titulo-etapa" tabindex="-1">${e.titulo}</h2>
    <p class="objetivo"><strong>Para qué sirve:</strong> ${e.objetivo}</p>
    <ol class="pasos-etapa">${e.pasos.map(p=>`<li>${p}</li>`).join("")}</ol>
    ${refs.length ? `<h3>Dónde está en el manual</h3><p class="ayuda-archivos">${avisoEquipo} Cada botón abre la página exacta con la zona marcada. Si aún no cargaste el manual, te indica cómo descargarlo (<a href="#manuales">Mis manuales</a>).</p>${botonesManual(refs)}` : ""}
    ${capturas ? `<details class="tabla-desplegable"><summary>Capturas propias de DIGSI (opcionales)</summary><div class="grid dos">${capturas}</div></details>` : ""}
    </section>
    <div id="auto-etapa"></div>
    ${e.checklist.length ? `<section class="panel"><h2>Lista de comprobación</h2><p class="ayuda-archivos">Marca solo lo que comprobaste con evidencia. Se guarda en este navegador.</p>
      ${e.checklist.map((c,k)=>`<label class="check"><input type="checkbox" data-check="${k}" ${checks[k] ? "checked" : ""}> <span>${c}</span></label>`).join("")}
      <label class="control nota-etapa">Notas y evidencias de esta etapa <textarea rows="3" id="nota-etapa">${escaparTexto(sesionValidacion.notas[e.id] || "")}</textarea></label></section>` : ""}
    <div class="acciones"><button type="button" class="btn sec" data-mover="-1" ${i===0 ? "disabled" : ""}>← Etapa anterior</button>
    <button type="button" class="btn" data-mover="1" ${i===etapasValidacion.length-1 ? "disabled" : ""}>Siguiente etapa →</button></div>`;
  contenedor.querySelectorAll("[data-check]").forEach(c=>c.onchange = ()=>{
    sesionValidacion.checks[e.id] = {...(sesionValidacion.checks[e.id] || {}),[c.dataset.check]:c.checked};
    guardarSesionValidacion(sesionValidacion);
    pintarAvanceEtapas();
  });
  const nota = contenedor.querySelector("#nota-etapa");
  if (nota) nota.oninput = ()=>{ sesionValidacion.notas[e.id] = nota.value; guardarSesionValidacion(sesionValidacion); };
  contenedor.querySelectorAll("[data-mover]").forEach(b=>b.onclick = ()=>mostrarEtapa(i+Number(b.dataset.mover),true));
  pintarAvanceEtapas();
  const auto = contenedor.querySelector("#auto-etapa");
  if (i===0) pintarCargaEntrega(auto);
  else if (e.auto && !entregaCargada) auto.innerHTML = `<section class="panel nota"><p>Para ver los chequeos automáticos de esta etapa, carga el CSV y el TEA-X en la <button type="button" class="btn sec" data-ir-etapa>etapa 1</button>.</p></section>`;
  else if (e.auto) ({identidad:pintarIdentidad,bases:pintarBases,ajustes:pintarAjustes,sinDestino:pintarSinDestino,informe:pintarInforme})[e.auto](auto);
  if (e.auto==="informe" && !entregaCargada) pintarInforme(auto);
  auto.querySelector("[data-ir-etapa]")?.addEventListener("click",()=>mostrarEtapa(0,true));
  if (enfocar) contenedor.querySelector("#titulo-etapa").focus();
}

function pintarCargaEntrega(panel) {
  panel.innerHTML = `<section class="panel ejemplo-validacion"><h2>¿Primera vez? Practica con un ejemplo</h2>
    <p>Carga con un clic los archivos reales del motor 721-PP-012-M (7SJ62 → 7SK82): el CSV de DIGSI 4 y uno de estos TEA-X. Recorre las 8 etapas como si fuera tu entrega.</p>
    <div class="grid dos"><button type="button" class="btn sec ejemplo-boton" data-ejemplo="migrado"><strong>TEA-X migrado</strong><span>Debería coincidir: así luce una validación limpia.</span></button>
    <button type="button" class="btn sec ejemplo-boton" data-ejemplo="referencia"><strong>TEA-X de otra revisión</strong><span>Tiene diferencias reales para investigar (TC de tierra, TP, umbrales).</span></button></div>
    <p class="ayuda-archivos">Los TEA-X del ejemplo no traen el bloque interno «Extensions» de DIGSI, que la Academia no usa. Tus archivos se cargan completos.</p></section>
    <form id="cargar-revision-archivos" class="panel">
    <h2>Carga los archivos de la entrega</h2>
    ${entregaCargada ? `<p class="respuesta ok">Entrega cargada: ${escaparTexto(entregaCargada.csv)} y ${escaparTexto(entregaCargada.teax)}. Puedes seguir a la etapa 2 o cargar otra.</p>` : ""}
    ${!entregaCargada && sesionValidacion.firma ? `<p class="nota">Hay una revisión guardada de <strong>${escaparTexto(sesionValidacion.firma.split("|")[0])}</strong> y <strong>${escaparTexto(sesionValidacion.firma.split("|")[2])}</strong>. Vuelve a seleccionar los mismos archivos para continuarla.</p>` : ""}
    <div class="grid dos">
    <label class="control">DIGSI 4: CSV (.csv, .txt) o printout PDF <input type="file" name="csv" accept=".csv,.txt,.pdf,application/pdf" required></label>
    <label class="control">DIGSI 5: TEA-X (.teax, .xml) o printout PDF <input type="file" name="teax" accept=".teax,.xml,.pdf,application/pdf" required></label>
    <label class="control">Planos, estudio o printout (PDF, opcional) <input type="file" name="planos" accept="application/pdf,.pdf" multiple></label></div>
    <p class="ayuda-archivos">¿Qué archivos sirven? Consulta la tabla de <a href="#archivos">archivos que se pueden leer</a>. Los printouts PDF de DIGSI 4 (origen) y de DIGSI 5 (destino, sección «Parámetros») se leen como datos; los demás PDF se abren junto a cada ajuste.</p>
    <div class="acciones"><button class="btn" type="submit">Preparar la validación</button></div>
    <p class="respuesta" id="estado-carga-revision" role="status" hidden></p></form>`;
  const formulario = panel.querySelector("form");
  const aviso = panel.querySelector("#estado-carga-revision");
  panel.querySelectorAll("[data-ejemplo]").forEach(b=>b.onclick = async ()=>{
    aviso.hidden = false;
    aviso.classList.remove("ok");
    aviso.textContent = "Preparando el ejemplo…";
    try {
      const {csv,teax} = await archivosEjemploValidacion(b.dataset.ejemplo);
      for (const [nombre,archivo] of [["csv",csv],["teax",teax]]) {
        const lista = new DataTransfer();
        lista.items.add(archivo);
        formulario.elements[nombre].files = lista.files;
      }
      formulario.requestSubmit();
    } catch (error) {
      aviso.textContent = "No se pudo cargar el ejemplo: "+(error.message || error)+". Selecciona los archivos a mano.";
    }
  });
  formulario.onsubmit = async evento=>{
    evento.preventDefault();
    const boton = formulario.querySelector("button");
    const [csv,teax] = ["csv","teax"].map(n=>formulario.elements[n].files[0]);
    if (!csv || !teax) return;
    const firma = firmaEntrega(csv,teax);
    if (entregaCargada && entregaCargada.firma!==firma && entregaCargada.registros.size &&
        !window.confirm("Cargar otra entrega reemplaza la revisión actual. Descarga el CSV de la etapa 8 si quieres conservarla. ¿Continuar?")) return;
    boton.disabled = true;
    aviso.hidden = false;
    aviso.classList.remove("ok");
    aviso.textContent = "Leyendo y comparando los archivos… (un printout de 150 páginas tarda unos segundos)";
    try {
      const esPdf = (await csv.slice(0,1024).text()).includes("%PDF-");
      const esPdf5 = (await teax.slice(0,1024).text()).includes("%PDF-");
      if (csv.size > (esPdf ? 60 : 10)*1024**2 || teax.size > (esPdf5 ? 60 : 50)*1024**2) throw new Error("El CSV debe pesar hasta 10 MB, el TEA-X hasta 50 MB y cada printout PDF hasta 60 MB. Exporta solo el dispositivo que vas a revisar.");
      const planos = [...formulario.elements.planos.files];
      for (const plano of planos) {
        if (!(await plano.slice(0,1024).text()).includes("%PDF-")) throw new Error(`${plano.name} no es un PDF.`);
      }
      const [origen,destino] = await Promise.all([csv.arrayBuffer(),teax.arrayBuffer()]);
      const s4 = esPdf ? await leerPrintoutS4Revision(origen) : leerCsvRevision(leerTextoRevision(origen));
      const s5 = esPdf5 ? await leerPrintoutS5Revision(destino) : leerTeaxRevision(leerTextoRevision(destino));
      const perfil = perfilDeEntrega(s4,s5);
      const validacion = perfil ? validarEntrega(s4,s5,perfil) : null;
      const anterior = sesionValidacion.firma===firma ? sesionValidacion.registros || {} : {};
      if (sesionValidacion.firma!==firma) { sesionValidacion.checks = {}; sesionValidacion.notas = {}; }
      entregaCargada = {firma,csv:csv.name,teax:teax.name,s4,s5,planos,perfil,validacion,
        registros:new Map(Object.entries(anterior).map(([k,v])=>[Number(k),v])),posicion:0};
      persistirEntrega();
      aviso.classList.add("ok");
      aviso.textContent = perfil ?
        `Listo. ${s4.ajustes.length} ajustes en ${s4.origen==="printout" ? "el printout ("+s4.paginas+" páginas)" : "el CSV"}, ${s5.ajustes.length} en ${s5.origen==="printout" ? "el printout de DIGSI 5 ("+s5.paginas+" páginas)" : "el TEA-X"}. Perfil ${perfilesRevision[perfil].nombre}.${Object.keys(anterior).length ? " Se recuperaron "+Object.keys(anterior).length+" filas revisadas." : ""} Sigue a la etapa 2.` :
        `Archivos leídos, pero no hay un perfil para ${s4.modelo || "este origen"} → ${s5.modelo || "este destino"}. Podrás revisar a mano; no habrá comparación automática.`;
    } catch (error) {
      aviso.textContent = error.message || "No se pudieron leer los archivos.";
    } finally {
      boton.disabled = false;
    }
  };
}

// El ejemplo (ejemplo-validacion.js, ~0,5 MB) se carga solo cuando se pide. Sus archivos van en gzip + base64.
async function archivosEjemploValidacion(caso) {
  if (typeof ejemploValidacion==="undefined") await cargarScriptAcademia("ejemplo-validacion.js");
  if (typeof DecompressionStream==="undefined") throw new Error("este navegador no puede descomprimir el ejemplo");
  const abrir = async ({nombre,gzip})=>{
    const bytes = Uint8Array.from(atob(gzip),c=>c.charCodeAt(0));
    const flujo = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"));
    return new File([await new Response(flujo).blob()],nombre);
  };
  const {csv,casos} = ejemploValidacion;
  return {csv:await abrir(csv),teax:await abrir(casos[caso].teax)};
}

function tablaChequeos(filas) {
  return tablaAcademia(["Comprobación","DIGSI 4","DIGSI 5","Resultado"],filas.map(([a,b,c,d])=>[escaparTexto(a),escaparTexto(b),escaparTexto(c),d]));
}

function pintarIdentidad(panel) {
  const {s4,s5,perfil,validacion} = entregaCargada;
  const ok = t=>`<span class="estado-auto estado-coincide">${t}</span>`;
  const alerta = t=>`<span class="estado-auto estado-difiere">${t}</span>`;
  const otros = validacion?.gruposNoComparables || [...new Set(s4.ajustes.map(a=>a.grupo).filter(g=>g && g!=="A"))];
  const gruposS5 = Math.max(0,...s5.ajustes.map(a=>a.grupos || 1));
  panel.innerHTML = `<section class="panel"><h2>Chequeo automático de identidad</h2>${tablaChequeos([
    ["Archivo de origen",s4.origen==="printout" ? `Printout PDF (${s4.paginas} páginas)` : "CSV","—",s4.origen==="printout" ? alerta("Revisa los «Sin dato»") : ok("Exportación completa")],
    ["Archivo de destino","—",s5.origen==="printout" ? `Printout PDF de DIGSI 5 (${s5.paginas} páginas, ${s5.ajustes.length} parámetros)` : "TEA-X",
      s5.origen==="printout" ? alerta(s5.sinTraducir ? `${s5.sinTraducir} parámetros sin equivalente en inglés: revisa los «Sin destino»` : "Traducido con el diccionario: revisa los «Sin destino»") : ok("Exportación completa")],
    ["Equipo / TAG",s4.equipo || "sin TAG en el origen",s5.nombre || "—",s4.equipo && s5.nombre && normalizarRevision(s5.nombre).includes(normalizarRevision(s4.equipo)) ? ok("Coincide") : alerta("Compara a mano")],
    ["Modelo",s4.modelo || "sin MLFB",`${s5.modelo || "—"} · versión ${s5.version || "—"}`,perfil ? ok("Perfil "+perfilesRevision[perfil].nombre) : alerta("Sin perfil: revisión manual")],
    ["Idioma de la exportación",s4.idioma==="es" ? "Español (se traduce)" : "Inglés","—",ok("Legible")],
    ["Grupos de ajustes",[...new Set(s4.ajustes.map(a=>a.grupo).filter(Boolean))].join(", ") || "sin grupos",`${gruposS5} grupo(s) por ajuste`,otros.length ? alerta("Se compara solo A ↔ 1. Revisa "+otros.join(", ")+" aparte") : ok("Solo grupo A")],
  ])}</section>`;
}

function pintarBases(panel) {
  const {validacion} = entregaCargada;
  if (!validacion) { panel.innerHTML = `<section class="panel nota"><p>Sin perfil no hay comparación automática. Usa la tabla de la etapa para leer 0202–0218 a mano.</p></section>`; return; }
  const filas = validacion.filas.filter(f=>f.direcciones.some(d=>/^0?(20[2-5]|21[378]|251)$/.test(d)));
  panel.innerHTML = `<section class="panel"><h2>Chequeo automático de bases</h2>
    <p><strong>Base de DIGSI 5:</strong> ${validacion.modo==="desconocido" ? "no se pudo deducir" : "valores "+validacion.modo+"s"} <span class="muted">(${escaparTexto(validacion.evidencia)})</span>. Los ajustes del CSV de DIGSI 4 están en secundarios; si el TEA-X está en primarios, el asistente multiplica por la relación del TC o TP.</p>
    ${tablaAutomatica(filas,validacion.s4)}</section>`;
}

function tablaAutomatica(filas,s4) {
  return tablaAcademia(["Origen S4","Valor S4","Destino DIGSI 5","Esperado","Observado","Estado"],filas.map(f=>[
    escaparTexto(f.origen),escaparTexto(f.direcciones.map(d=>s4.value(d) || "—").join(" | ")),
    escaparTexto(f.destino ? f.destino.ruta : `${f.bloque} → ${f.ajuste}`),
    escaparTexto(f.esperado.estado==="calculado" ? f.esperado.valor : "—")+(f.esperado.detalle ? `<br><small>${escaparTexto(f.esperado.detalle)}</small>` : ""),
    escaparTexto(f.destino ? lecturaDestinoRevision(f.destino) : f.motivoDestino),etiquetaEstado(f.estado)]));
}

function pintarAjustes(panel) {
  const entrega = entregaCargada;
  const {validacion} = entrega;
  const orden = ["difiere","rango","revisar","sinDestino","funcional","paso","coincide","noAplica","sinDato"];
  const resumen = validacion ? orden.filter(k=>validacion.resumen[k]).map(k=>`<button type="button" class="chip-estado" data-filtro="${k}">${etiquetaEstado(k)} <strong>${validacion.resumen[k]}</strong></button>`).join("") : "";
  panel.innerHTML = `${validacion ? `<section class="panel"><h2>Resultado automático por regla</h2>
    <p>Se calcularon ${validacion.filas.length} reglas del perfil. Pulsa un estado para ver sus filas. <strong>Ningún estado es un veredicto</strong>: confírmalo con la evidencia en el panel de abajo.</p>
    <div class="chips-estado">${resumen}</div><div id="lista-automatica"></div>
    <details class="tabla-desplegable"><summary>Qué significa cada estado</summary><ul>
    <li><strong>Coincide:</strong> el valor del TEA-X es el que resulta del CSV con la regla del perfil.</li>
    <li><strong>Coincide al paso de DIGSI 5:</strong> la diferencia es menor que medio paso del campo; DIGSI 5 redondea.</li>
    <li><strong>Difiere:</strong> el valor no es el esperado. Busca la causa: error, cambio de ingeniería o regla que no aplica.</li>
    <li><strong>Fuera de rango:</strong> el valor esperado no cabe en el rango del campo de DIGSI 5.</li>
    <li><strong>Equivalencia funcional:</strong> el origen usa ∞ u otra forma de desactivar; comprueba Mode = Off.</li>
    <li><strong>No aplica en el origen:</strong> la función estaba deshabilitada en DIGSI 4.</li>
    <li><strong>Sin dato en el origen / Campo no encontrado / Revisar manualmente:</strong> falta información para decidir.</li></ul></details>
    <div class="acciones"><button type="button" class="btn sec" id="aceptar-coincidencias">Registrar como «Coincide» los ajustes que coinciden en todas sus reglas</button></div>
    <p class="ayuda-archivos" id="estado-aceptar" role="status"></p></section>` : `<section class="panel nota"><p>Sin perfil para este par de equipos: revisa cada ajuste a mano con el buscador de abajo.</p></section>`}
    <div id="revision-manual-archivos"></div>`;
  if (validacion) {
    const lista = panel.querySelector("#lista-automatica");
    panel.querySelector(".chips-estado").onclick = e=>{
      const b = e.target.closest("[data-filtro]");
      if (!b) return;
      const filas = validacion.filas.filter(f=>f.estado===b.dataset.filtro);
      lista.innerHTML = tablaAutomatica(filas.slice(0,150),validacion.s4)+(filas.length>150 ? `<p class="muted">Se muestran 150 de ${filas.length}.</p>` : "");
    };
    panel.querySelector("#aceptar-coincidencias").onclick = ()=>{
      const porDireccion = reglasPorDireccion(validacion);
      let n = 0;
      entrega.s4.ajustes.forEach((a,i)=>{
        const reglas = porDireccion.get(claveDireccionRevision(a.clave)) || [];
        if ((a.grupo && a.grupo!=="A") || !reglas.length || entrega.registros.get(i)?.estado) return;
        if (!reglas.every(f=>f.estado==="coincide" || f.estado==="paso")) return;
        entrega.registros.set(i,{esperado:reglas.map(f=>f.esperado.valor).join(" / "),
          observado:reglas.map(f=>f.destino.ruta+" · "+lecturaDestinoRevision(f.destino)).join("\n"),
          evidencia:"Comparación automática de la Academia (perfil "+perfilesRevision[entrega.perfil].nombre+")",
          estado:estadosRevisionArchivos[0],accion:""});
        n++;
      });
      persistirEntrega();
      panel.querySelector("#estado-aceptar").textContent = n ? `${n} ajustes registrados como coincidentes. Las filas que ya tenían veredicto no se tocaron.` : "No hay ajustes nuevos que coincidan en todas sus reglas.";
      pintarRevisionManual(panel.querySelector("#revision-manual-archivos"));
    };
  }
  pintarRevisionManual(panel.querySelector("#revision-manual-archivos"));
}

function reglasPorDireccion(validacion) {
  const mapa = new Map();
  for (const f of validacion.filas) for (const d of new Set(f.direcciones.map(claveDireccionRevision))) {
    if (!mapa.has(d)) mapa.set(d,[]);
    mapa.get(d).push(f);
  }
  return mapa;
}

function pintarSinDestino(panel) {
  const {s4,validacion} = entregaCargada;
  const porDireccion = validacion ? reglasPorDireccion(validacion) : new Map();
  // 1205A (dirección «avanzada» del CSV o del printout) es el mismo ajuste que 1205 de la regla.
  const conRegla = a=>{ const k = claveDireccionRevision(a.clave); return porDireccion.has(k) || porDireccion.has(k.replace(/(?<=\d)[a-z]$/,"")); };
  const sinRegla = s4.ajustes.filter(a=>(!a.grupo || a.grupo==="A") && !conRegla(a));
  const especiales = validacion ? validacion.filas.filter(f=>["funcional","noAplica","sinDestino"].includes(f.estado)) : [];
  // El printout de DIGSI 4 a veces pega a la sección la línea de puntos del índice: se corta ahí.
  const seccionCorta = t=>{ const x = String(t || "").split(/\s*\.{4,}/)[0].trim(); return x.length>70 ? x.slice(0,67)+"…" : x; };
  const usadas = new Set((validacion ? validacion.filas : []).map(f=>f.destino).filter(Boolean));
  const confianzas = {alta:"probable",media:"posible",baja:"dudosa"};
  const celdaRuta = a=>{
    if (typeof sugerirRutaS5!=="function") return "—";
    const s = sugerirRutaS5(a,entregaCargada.s5,usadas);
    if (s.tipo==="configuracion") return `<span class="muted">${escaparTexto(s.texto)}</span>`;
    if (!s.candidatos.length) return `<span class="muted">${escaparTexto(s.texto)}</span>`;
    const [m,...otros] = s.candidatos;
    const valor = c=>c.ajuste.valorTexto || c.ajuste.valor;
    return `<strong>${escaparTexto(rutaLegibleS5(m.ajuste))}</strong> <span class="sugerencia-${s.confianza}">${confianzas[s.confianza]}</span>`+
      `<br><span class="muted">En DIGSI 5: ${escaparTexto(String(valor(m)))}${m.ajuste.unidad ? " "+escaparTexto(m.ajuste.unidad) : ""}${m.ajuste.id ? " · ID "+escaparTexto(m.ajuste.id) : ""}</span>`+
      (otros.length ? `<br><span class="muted">También: ${otros.map(c=>escaparTexto(rutaLegibleS5(c.ajuste))).join(" · ")}</span>` : "");
  };
  panel.innerHTML = `<section class="panel"><h2>Direcciones del CSV sin regla en el perfil (${sinRegla.length})</h2>
    <p>Muchas son de configuración, registro o comunicación y no tienen un ajuste de protección equivalente. Anota una decisión para las que afectan a protección o disparo.</p>
    <p><strong>Dónde buscar en DIGSI 5</strong> es una sugerencia, no una regla: compara el nombre, la función, el número de lado o etapa y el valor con los ajustes de tu archivo de DIGSI 5. Con casos ya revisados acierta en la primera opción algo más de la mitad de las veces y en 3 de cada 4 entre las tres que muestra; cuando dice <span class="sugerencia-alta">probable</span> casi siempre es esa. Confírmalo abriendo la ruta en DIGSI 5.</p>
    <details class="tabla-desplegable" open><summary>Ver la lista</summary>${tablaAcademia(["Dirección","Parámetro y valor en DIGSI 4","Dónde buscar en DIGSI 5"],sinRegla.slice(0,400).map(a=>[escaparTexto(a.direccion),
      `${escaparTexto(a.nombre)} = <strong>${escaparTexto(a.valor)}</strong><br><span class="muted">${escaparTexto(seccionCorta(a.seccion))}</span>`,celdaRuta(a)]))}</details></section>
    ${especiales.length ? `<section class="panel"><h2>Equivalencias y funciones no aplicables (${especiales.length})</h2>${tablaAutomatica(especiales,validacion.s4)}</section>` : ""}`;
}

function pintarInforme(panel) {
  const s = sesionValidacion;
  const e = entregaCargada;
  const revisadas = e ? [...e.registros.values()].filter(r=>r.estado).length : 0;
  panel.innerHTML = `<section class="panel"><h2>Datos del informe</h2><form id="form-informe"><div class="grid dos">
    <label class="control">Revisó (nombre y cargo) <input name="revisor" value="${escaparTexto(s.revisor || "")}" autocomplete="off"></label>
    <label class="control">Verificó (otra persona) <input name="verificador" value="${escaparTexto(s.verificador || "")}" autocomplete="off"></label>
    <label class="control">Fecha <input name="fecha" type="date" value="${escaparTexto(s.fecha || new Date().toISOString().slice(0,10))}"></label>
    <div class="control"><label for="conclusion-informe">Conclusión</label><select id="conclusion-informe" name="conclusion">
    ${["","Apto","Apto con observaciones","No apto: requiere correcciones"].map(o=>`<option ${s.conclusion===o ? "selected" : ""}>${o}</option>`).join("")}</select></div></div>
    <label class="control">Observaciones generales <textarea name="observaciones" rows="3">${escaparTexto(s.observaciones || "")}</textarea></label></form>
    <p id="aviso-informe" class="ayuda-archivos" role="status"></p>
    <div class="acciones"><button type="button" class="btn" id="imprimir-informe" ${e ? "" : "disabled"}>Abrir informe imprimible</button>
    <button type="button" class="btn sec" id="exportar-archivos" ${e ? "" : "disabled"}>Descargar todas las filas (CSV)</button></div>
    ${e ? `<p>${revisadas} de ${e.s4.ajustes.length} ajustes con veredicto.</p>` : `<p class="nota">Carga la entrega en la etapa 1 para generar el informe.</p>`}</section>`;
  const form = panel.querySelector("#form-informe");
  const aviso = panel.querySelector("#aviso-informe");
  const revisar = ()=>{
    const datos = Object.fromEntries(new FormData(form));
    Object.assign(sesionValidacion,datos);
    guardarSesionValidacion(sesionValidacion);
    const iguales = datos.revisor.trim() && normalizarRevision(datos.revisor.trim())===normalizarRevision(datos.verificador.trim());
    const pendientes = e?.validacion ? (e.validacion.resumen.difiere || 0)+(e.validacion.resumen.rango || 0) : 0;
    aviso.textContent = [iguales && "Quien verifica debe ser otra persona.",
      datos.conclusion==="Apto" && pendientes && `Hay ${pendientes} reglas con «Difiere» o «Fuera de rango»: «Apto» exige explicarlas en sus filas.`].filter(Boolean).join(" ");
  };
  form.oninput = revisar;
  revisar();
  if (!e) return;
  panel.querySelector("#exportar-archivos").onclick = ()=>exportarRevisionArchivos(e);
  panel.querySelector("#imprimir-informe").onclick = ()=>abrirInformeValidacion(e);
}

function abrirInformeValidacion(e) {
  const s = sesionValidacion;
  const t = v=>escaparTexto(String(v ?? ""));
  const v = e.validacion;
  const conteo = {};
  for (const r of e.registros.values()) if (r.estado) conteo[r.estado] = (conteo[r.estado] || 0)+1;
  const etapas = etapasValidacion.filter(x=>x.checklist.length).map((x,i)=>{
    const c = s.checks[x.id] || {};
    return `<h3>${t(x.titulo)}</h3><ul>${x.checklist.map((item,k)=>`<li>${c[k] ? "☑" : "☐"} ${item}</li>`).join("")}</ul>${s.notas[x.id] ? `<p><em>Notas:</em> ${t(s.notas[x.id])}</p>` : ""}`;
  }).join("");
  const filas = [...e.registros.entries()].filter(([,r])=>r.estado).map(([i,r])=>{
    const a = e.s4.ajustes[i];
    return `<tr><td>${t(a.direccion)}</td><td>${t(a.nombre)}</td><td>${t(a.valor)}</td><td>${t(r.esperado)}</td><td>${t(r.observado).replaceAll("\n","<br>")}</td><td>${t(r.estado)}</td><td>${t(r.evidencia)}</td><td>${t(r.accion)}</td></tr>`;
  }).join("");
  const html = `<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Informe de validación · ${t(e.s4.equipo || e.csv)}</title>
    <style>body{font:12px/1.45 "Segoe UI",Arial,sans-serif;margin:24px;color:#152943}h1{font-size:22px;margin:0 0 4px}h2{font-size:16px;margin:22px 0 6px;border-bottom:1px solid #ccd}
    h3{font-size:13px;margin:12px 0 4px}table{border-collapse:collapse;width:100%}th,td{border:1px solid #ccd;padding:4px;vertical-align:top;text-align:left}th{background:#eef3fa}
    .firmas{display:grid;grid-template-columns:1fr 1fr;gap:40px;margin-top:40px}.firmas div{border-top:1px solid #333;padding-top:4px}@media print{button{display:none}}</style></head><body>
    <button onclick="print()">Imprimir o guardar como PDF</button>
    <h1>Informe de validación de migración DIGSI 4 → DIGSI 5</h1><p>Generado por la Academia DIGSI el ${t(new Date().toLocaleString("es"))}. Material de apoyo: no sustituye las pruebas del equipo.</p>
    <h2>Identificación</h2><table><tr><th>Origen (CSV)</th><td>${t(e.csv)} · ${t(e.s4.equipo)} · ${t(e.s4.modelo)}</td></tr>
    <tr><th>Destino (DIGSI 5)</th><td>${t(e.teax)} · ${t(e.s5.nombre)} · ${t(e.s5.modelo)} ${t(e.s5.version)}</td></tr>
    <tr><th>Perfil de comparación</th><td>${t(e.perfil ? perfilesRevision[e.perfil].nombre : "sin perfil (revisión manual)")}</td></tr>
    <tr><th>Base de DIGSI 5</th><td>${t(v ? v.modo+" · "+v.evidencia : "—")}</td></tr>
    <tr><th>Revisó / verificó / fecha</th><td>${t(s.revisor)} / ${t(s.verificador)} / ${t(s.fecha)}</td></tr>
    <tr><th>Conclusión</th><td><strong>${t(s.conclusion || "Sin conclusión")}</strong>${s.observaciones ? "<br>"+t(s.observaciones) : ""}</td></tr></table>
    ${v ? `<h2>Comparación automática</h2><table><tr><th>Estado automático</th><th>Reglas</th></tr>${Object.entries(v.resumen).map(([k,n])=>`<tr><td>${t(estadosAutomaticos[k])}</td><td>${n}</td></tr>`).join("")}</table>` : ""}
    <h2>Veredictos registrados</h2><table><tr><th>Veredicto</th><th>Ajustes</th></tr>${Object.entries(conteo).map(([k,n])=>`<tr><td>${t(k)}</td><td>${n}</td></tr>`).join("")}
    <tr><td>Sin revisar</td><td>${e.s4.ajustes.length-[...e.registros.values()].filter(r=>r.estado).length}</td></tr></table>
    <h2>Listas de comprobación</h2>${etapas}
    <h2>Detalle de ajustes revisados</h2><table><tr><th>Dir.</th><th>Ajuste</th><th>Valor S4</th><th>Esperado</th><th>Observado</th><th>Veredicto</th><th>Evidencia</th><th>Acción</th></tr>${filas}</table>
    <div class="firmas"><div>Revisó: ${t(s.revisor)}</div><div>Verificó: ${t(s.verificador)}</div></div></body></html>`;
  const ventana = window.open("","_blank");
  if (!ventana) { alert("El navegador bloqueó la ventana del informe. Permite ventanas emergentes para esta página."); return; }
  ventana.document.write(html);
  ventana.document.close();
}

// Revisión ajuste por ajuste (buscador, perfil, evidencias y veredicto).
function pintarRevisionManual(sesion) {
  const entrega = entregaCargada;
  const {s4,s5,registros} = entrega;
  const enlaces = entrega.planos.map(p=>URL.createObjectURL(p));
  window.addEventListener("hashchange",()=>enlaces.forEach(u=>URL.revokeObjectURL(u)),{once:true});
  const origenPorDireccion = new Map();
  for (const a of s4.ajustes) {
    const clave = claveDireccionRevision(a.clave);
    if (!origenPorDireccion.has(clave)) origenPorDireccion.set(clave,[]);
    origenPorDireccion.get(clave).push(a);
  }
  const automaticas = entrega.validacion ? reglasPorDireccion(entrega.validacion) : new Map();
  sesion.innerHTML = `<section class="panel seccion">
    <h2>Revisión ajuste por ajuste</h2>
    <div class="grid dos">
    <div class="control"><label for="perfil-archivos">Perfil para sugerir destinos</label><select id="perfil-archivos"><option value="">Búsqueda manual</option>
    ${Object.entries(perfilesRevision).map(([id,p])=>`<option value="${id}">${p.nombre}</option>`).join("")}</select></div>
    <label class="control">Buscar ajuste de origen <input type="search" id="buscar-s4-archivos" placeholder="Ej. 0203, retardo o Group A"></label>
    <div class="control"><label for="estado-s4-archivos">Mostrar</label><select id="estado-s4-archivos"><option value="">Todos los ajustes</option>
    <option value="pendiente">Sin veredicto</option><option value="atencion">Con «Difiere», «Fuera de rango» o «Revisar»</option></select></div>
    <div class="control"><label for="ajuste-archivos">Ajuste de origen</label><select id="ajuste-archivos"></select></div></div>
    <p class="ayuda-archivos" id="alcance-perfil-archivos" role="status"></p>
    <div class="acciones"><button class="btn sec" id="anterior-archivos" type="button">Anterior</button>
    <span id="posicion-archivos" role="status"></span><button class="btn sec" id="siguiente-archivos" type="button">Siguiente</button></div></section>
    <div id="detalle-archivos"></div><p id="avance-archivos" role="status" class="ayuda-archivos"></p>`;
  const el = id=>sesion.querySelector("#"+id);
  const perfil = el("perfil-archivos"), buscar = el("buscar-s4-archivos"), filtroEstado = el("estado-s4-archivos"), select = el("ajuste-archivos"), detalle = el("detalle-archivos");
  const anterior = el("anterior-archivos"), siguiente = el("siguiente-archivos");
  perfil.value = entrega.perfil;
  let sugerencias, filtrados = [];
  const documentos = entrega.planos.length ? `<ul>${entrega.planos.map((p,i)=>`<li><a href="${enlaces[i]}" target="_blank" rel="noopener">${escaparTexto(p.name)}</a></li>`).join("")}</ul>` :
    "<p>Agrega los PDF en la etapa 1 si necesitas comprobar láminas o valores del estudio.</p>";
  const atencion = a=>(automaticas.get(claveDireccionRevision(a.clave)) || []).some(f=>["difiere","rango","revisar"].includes(f.estado));

  function actualizarAvance() {
    const revisados = [...registros.values()].filter(r=>r.estado).length;
    el("avance-archivos").textContent = `${revisados} de ${s4.ajustes.length} ajustes con veredicto. Se guardan en este navegador; los que falten se exportan como «Sin revisar».`;
  }
  function filtrar() {
    const buscarPor = normalizarRevision(buscar.value.trim());
    filtrados = s4.ajustes.map((a,i)=>({a,i})).filter(({a,i})=>(filtroEstado.value!=="pendiente" || !registros.get(i)?.estado) && (filtroEstado.value!=="atencion" || atencion(a)) &&
      normalizarRevision([a.direccion,a.nombre,a.seccion,a.grupo && "Grupo "+a.grupo,a.grupo && "Group "+a.grupo,a.valor].join(" ")).includes(buscarPor));
    select.replaceChildren(...filtrados.map(({a,i})=>new Option(`${registros.get(i)?.estado ? "✓ " : ""}${a.direccion} · ${a.grupo ? "Grupo "+a.grupo+" · " : ""}${a.nombre}`,String(i))));
    if (filtrados.some(({i})=>i===entrega.posicion)) select.value = String(entrega.posicion);
    pintarAjuste();
  }
  function actualizarPerfil() {
    sugerencias = indexarSugerenciasRevision(perfil.value,s5.ajustes);
    const conCandidatos = s4.ajustes.filter(a=>sugerencias.get(claveDireccionRevision(a.clave))?.some(r=>r.candidatos.length)).length;
    el("alcance-perfil-archivos").textContent = perfil.value ?
      `${conCandidatos} de ${s4.ajustes.length} filas tienen al menos un campo sugerido. Para las demás puedes buscar en todo el TEA-X.` : "Búsqueda manual habilitada para todos los ajustes.";
  }
  function pintarAjuste() {
    const index = select.selectedIndex;
    anterior.disabled = index <= 0;
    siguiente.disabled = index < 0 || index >= filtrados.length-1;
    el("posicion-archivos").textContent = index < 0 ? "Sin coincidencias" : `${index+1} de ${filtrados.length}`;
    if (index < 0) { detalle.replaceChildren(); return; }
    const {a,i} = filtrados[index];
    entrega.posicion = i;
    const auto = (!a.grupo || a.grupo==="A") ? automaticas.get(claveDireccionRevision(a.clave)) || [] : [];
    pintarFilaRevision(detalle,a,s5.ajustes,sugerencias.get(claveDireccionRevision(a.clave)) || [],
      origenPorDireccion,documentos,registros.get(i),registro=>{
        if (Object.values(registro).some(v=>v.trim())) registros.set(i,registro);
        else registros.delete(i);
        persistirEntrega();
        actualizarAvance();
      },auto);
  }
  buscar.oninput = filtrar;
  filtroEstado.onchange = filtrar;
  select.onchange = pintarAjuste;
  perfil.onchange = ()=>{ entrega.perfil = perfil.value; actualizarPerfil(); pintarAjuste(); };
  anterior.onclick = ()=>{ select.selectedIndex--; pintarAjuste(); select.focus(); };
  siguiente.onclick = ()=>{ select.selectedIndex++; pintarAjuste(); select.focus(); };
  actualizarPerfil();
  filtrar();
  actualizarAvance();
}
