"use strict";

// Biblioteca local de manuales y visor de páginas con zona resaltada.
// Los PDF se guardan en IndexedDB de este navegador; nunca salen del equipo.

const visorManual = {db:null, memoria:new Map(), pdfs:new Map(), pdfjs:null};

function abrirBaseManuales() {
  if (visorManual.db) return Promise.resolve(visorManual.db);
  return new Promise(resolve=>{
    try {
      const pedido = indexedDB.open("academia-digsi-manuales",1);
      pedido.onupgradeneeded = ()=>pedido.result.createObjectStore("manuales");
      pedido.onsuccess = ()=>resolve(visorManual.db = pedido.result);
      pedido.onerror = ()=>resolve(null);
    } catch { resolve(null); }
  });
}

async function leerManualGuardado(id) {
  if (visorManual.memoria.has(id)) return visorManual.memoria.get(id);
  const db = await abrirBaseManuales();
  if (!db) return null;
  return new Promise(resolve=>{
    const pedido = db.transaction("manuales").objectStore("manuales").get(id);
    pedido.onsuccess = ()=>{ if (pedido.result) visorManual.memoria.set(id,pedido.result); resolve(pedido.result || null); };
    pedido.onerror = ()=>resolve(null);
  });
}

async function guardarManual(id, archivo) {
  visorManual.memoria.set(id,{nombre:archivo.name,tamano:archivo.size,datos:archivo});
  visorManual.pdfs.delete(id);
  const db = await abrirBaseManuales();
  if (!db) return false;
  return new Promise(resolve=>{
    const tx = db.transaction("manuales","readwrite");
    tx.objectStore("manuales").put({nombre:archivo.name,tamano:archivo.size,datos:archivo},id);
    tx.oncomplete = ()=>resolve(true);
    tx.onerror = ()=>resolve(false);
  });
}

async function borrarManual(id) {
  visorManual.memoria.delete(id);
  visorManual.pdfs.delete(id);
  const db = await abrirBaseManuales();
  if (db) db.transaction("manuales","readwrite").objectStore("manuales").delete(id);
}

// Asocia un PDF con el catálogo por nombre exacto o por la familia del archivo (otra edición).
function identificarManual(nombre) {
  const exacto = Object.entries(manualesOficiales).find(([,m])=>m.archivo.toLowerCase()===nombre.toLowerCase());
  if (exacto) return {id:exacto[0],otraEdicion:false};
  const familia = n=>n.toLowerCase().replace(/_v?\d[\d.]*.*$/,"").replace(/[-_ ]+/g,"");
  const parecido = Object.entries(manualesOficiales).find(([,m])=>familia(m.archivo)===familia(nombre));
  return parecido ? {id:parecido[0],otraEdicion:true} : null;
}

function cargarScriptAcademia(src) {
  return new Promise((resolve,reject)=>{
    const s = document.createElement("script");
    s.src = src;
    s.onload = resolve;
    s.onerror = ()=>reject(new Error("No se pudo cargar "+src));
    document.head.append(s);
  });
}

async function pdfjsAcademia() {
  if (visorManual.pdfjs) return visorManual.pdfjs;
  // En file:// el navegador no permite workers: el worker se carga en el hilo principal.
  await cargarScriptAcademia("vendor/pdfjs/pdf.min.js");
  await cargarScriptAcademia("vendor/pdfjs/pdf.worker.min.js");
  globalThis.pdfjsLib.GlobalWorkerOptions.workerSrc = "vendor/pdfjs/pdf.worker.min.js";
  return visorManual.pdfjs = globalThis.pdfjsLib;
}

async function documentoManual(id) {
  if (visorManual.pdfs.has(id)) return visorManual.pdfs.get(id);
  const guardado = await leerManualGuardado(id);
  if (!guardado) return null;
  const pdfjs = await pdfjsAcademia();
  const datos = new Uint8Array(await guardado.datos.arrayBuffer());
  const doc = await pdfjs.getDocument({data:datos,isEvalSupported:false}).promise;
  visorManual.pdfs.set(id,doc);
  return doc;
}

// Botón que abre una referencia visual. ids: una o varias claves de referenciasManual.
function botonManual(id, texto) {
  const r = referenciasManual[id];
  if (!r) return "";
  const m = manualesOficiales[r.manual];
  return `<button type="button" class="btn sec ver-manual" data-manual-ref="${id}" title="${escaparTexto(m.titulo)}, página ${r.pagina}">
    <span aria-hidden="true">▣</span> ${texto || "Ver en el manual"} <small>· ${escaparTexto(m.documento)} p. ${r.pagina}</small></button>`;
}

function botonesManual(ids) {
  return `<div class="refs-manual">${ids.map(id=>botonManual(id)).join("")}</div>`;
}

function capturaPropia(id) {
  const c = capturasAcademia[id];
  if (!c) return "";
  return `<figure class="captura-propia"><img src="capturas/${c.archivo}" alt="${escaparTexto(c.descripcion)}" loading="lazy"
    onerror="this.closest('figure').classList.add('sin-captura');this.remove()">
    <figcaption>${escaparTexto(c.descripcion)}<span class="sin-captura-texto"> · Captura opcional: guarda una imagen tuya como <code>academia/capturas/${c.archivo}</code>. ${escaparTexto(c.como)}</span></figcaption></figure>`;
}

function dialogoManual() {
  let d = document.querySelector("#visor-manual");
  if (d) return d;
  d = document.createElement("dialog");
  d.id = "visor-manual";
  d.className = "visor-manual";
  d.setAttribute("aria-labelledby","visor-manual-titulo");
  d.innerHTML = `<div class="visor-cabecera"><div><span class="etiqueta" id="visor-manual-doc"></span><h2 id="visor-manual-titulo"></h2></div>
    <button type="button" class="btn sec" data-cerrar-visor aria-label="Cerrar visor">Cerrar ✕</button></div>
    <p id="visor-manual-pie" class="visor-pie"></p>
    <div class="visor-controles"><button type="button" class="btn sec" data-visor-pagina="-1">◀ Página anterior</button>
    <span id="visor-manual-pagina" role="status"></span><button type="button" class="btn sec" data-visor-pagina="1">Página siguiente ▶</button>
    <a class="btn sec" id="visor-manual-completo" target="_blank" rel="noopener">Abrir el PDF completo</a></div>
    <div id="visor-manual-cuerpo" class="visor-cuerpo"></div>`;
  document.body.append(d);
  d.addEventListener("click",e=>{
    if (e.target===d || e.target.closest("[data-cerrar-visor]")) d.close();
    const mover = e.target.closest("[data-visor-pagina]");
    if (mover) pintarPaginaManual(d.dataset.manual,Number(d.dataset.pagina)+Number(mover.dataset.visorPagina),null);
  });
  return d;
}

async function abrirReferenciaManual(id) {
  const r = referenciasManual[id];
  const m = manualesOficiales[r.manual];
  const d = dialogoManual();
  d.querySelector("#visor-manual-doc").textContent = `${m.documento} · edición ${m.edicion}`;
  d.querySelector("#visor-manual-titulo").textContent = m.titulo;
  d.querySelector("#visor-manual-pie").innerHTML = `<strong>Qué buscar:</strong> ${escaparTexto(r.pie)} <span class="muted">Texto en inglés en el manual: «${escaparTexto(r.ancla)}».</span>`;
  if (!d.open) d.showModal();
  await pintarPaginaManual(r.manual,r.pagina,r.caja,id);
}

async function pintarPaginaManual(manual, pagina, caja, refId) {
  const d = dialogoManual();
  const cuerpo = d.querySelector("#visor-manual-cuerpo");
  const m = manualesOficiales[manual];
  d.dataset.manual = manual;
  cuerpo.innerHTML = `<p class="muted">Abriendo la página ${pagina}…</p>`;
  let doc;
  try { doc = await documentoManual(manual); }
  catch (error) { doc = null; cuerpo.innerHTML = `<p class="respuesta">No se pudo leer el PDF guardado (${escaparTexto(error.message)}). Vuelve a cargarlo en <a href="#manuales">Mis manuales</a>.</p>`; return; }
  const completo = d.querySelector("#visor-manual-completo");
  d.querySelectorAll("[data-visor-pagina]").forEach(b=>b.hidden = !doc);
  if (!doc) {
    completo.href = urlManual(manual);
    completo.textContent = "Abrir en Siemens (en línea)";
    d.querySelector("#visor-manual-pagina").textContent = `Página ${pagina} del PDF`;
    cuerpo.innerHTML = `<div class="nota"><p><strong>Este manual aún no está en tu biblioteca.</strong> Descárgalo una vez desde Siemens y cárgalo aquí. Desde ese momento verás la página con la zona marcada, sin conexión.</p>
      <ol><li>Descarga <a href="${urlManual(manual)}" target="_blank" rel="noopener">${escaparTexto(m.archivo)}</a> (ficha oficial: <a href="${fichaManual(manual)}" target="_blank" rel="noopener">entrada ${m.entrada}</a>).</li>
      <li>Selecciónalo aquí: <input type="file" accept="application/pdf,.pdf" id="visor-cargar-manual"></li>
      <li>Si no puedes cargarlo, abre el PDF y ve a la <strong>página ${pagina}</strong> (número de página del visor de PDF, no el impreso).</li></ol></div>
      ${refId ? capturaPropia(refId) : ""}`;
    cuerpo.querySelector("#visor-cargar-manual").onchange = async e=>{
      const archivo = e.target.files[0];
      if (!archivo) return;
      await guardarManual(manual,archivo);
      pintarPaginaManual(manual,pagina,caja,refId);
    };
    return;
  }
  const n = Math.min(Math.max(pagina,1),doc.numPages);
  d.dataset.pagina = n;
  d.querySelector("#visor-manual-pagina").textContent = `Página ${n} de ${doc.numPages}`;
  const guardado = await leerManualGuardado(manual);
  if (completo.dataset.url) URL.revokeObjectURL(completo.dataset.url);
  completo.dataset.url = URL.createObjectURL(guardado.datos);
  completo.href = completo.dataset.url+"#page="+n;
  completo.textContent = "Abrir el PDF completo en esta página";
  const pag = await doc.getPage(n);
  const ancho = Math.min(cuerpo.clientWidth || 800,900);
  const escala = ancho/pag.getViewport({scale:1}).width;
  const vista = pag.getViewport({scale:escala*(window.devicePixelRatio || 1)});
  const lienzo = document.createElement("canvas");
  lienzo.width = vista.width;
  lienzo.height = vista.height;
  lienzo.style.width = "100%";
  lienzo.setAttribute("role","img");
  lienzo.setAttribute("aria-label",`${m.titulo}, página ${n}`);
  const marco = document.createElement("div");
  marco.className = "visor-pagina";
  marco.append(lienzo);
  if (caja && n===pagina) {
    const [x,y,w,h] = caja;
    const zona = document.createElement("div");
    zona.className = "visor-zona";
    Object.assign(zona.style,{left:x*100+"%",top:y*100+"%",width:w*100+"%",height:h*100+"%"});
    zona.innerHTML = '<span>Lee aquí</span>';
    marco.append(zona);
  }
  cuerpo.replaceChildren(marco);
  if (refId) cuerpo.insertAdjacentHTML("beforeend",capturaPropia(refId));
  await pag.render({canvasContext:lienzo.getContext("2d"),viewport:vista}).promise;
  cuerpo.querySelector(".visor-zona")?.scrollIntoView({block:"center"});
}

document.addEventListener("click",e=>{
  const boton = e.target.closest("[data-manual-ref]");
  if (boton) abrirReferenciaManual(boton.dataset.manualRef);
});

async function misManuales() {
  main.innerHTML = intro("Biblioteca local","Mis manuales",
    "Los procedimientos señalan la página exacta de cada manual oficial. Descarga cada PDF una vez y cárgalo aquí: se guarda en este navegador y ya no tendrás que buscar en cientos de páginas.") +
    `<section class="panel"><h2>Cómo funciona</h2><ol>
    <li>Descarga los manuales desde Siemens con los enlaces de la tabla. Son gratuitos y no requieren cuenta.</li>
    <li>Selecciónalos todos juntos en el botón de abajo. La Academia reconoce cada archivo por su nombre.</li>
    <li>En cualquier paso, pulsa <strong>Ver en el manual</strong>: se abre la página con un recuadro sobre lo que debes leer.</li></ol>
    <p class="nota">Los PDF no se suben a ningún sitio ni se copian al repositorio: quedan en el almacenamiento de este navegador. Si borras los datos del navegador, vuelve a cargarlos.</p>
    <label class="control">Cargar manuales en PDF <input type="file" id="cargar-manuales" accept="application/pdf,.pdf" multiple></label>
    <p id="estado-manuales" role="status" class="ayuda-archivos"></p></section>
    <section class="panel"><h2>Manuales que usa la Academia</h2><div id="tabla-manuales"></div></section>`;
  const estado = document.querySelector("#estado-manuales");
  async function pintar() {
    const filas = [];
    for (const [id,m] of Object.entries(manualesOficiales)) {
      const g = await leerManualGuardado(id);
      const usos = Object.values(referenciasManual).filter(r=>r.manual===id).length;
      filas.push([escaparTexto(m.titulo),`${escaparTexto(m.documento)}<br><small>Edición ${escaparTexto(m.edicion)}</small>`,
        `<a href="${urlManual(id)}" target="_blank" rel="noopener">Descargar PDF</a> · <a href="${fichaManual(id)}" target="_blank" rel="noopener">Ficha ${m.entrada}</a>`,
        g ? `✓ Cargado<br><small>${escaparTexto(g.nombre)}</small> <button type="button" class="btn sec" data-quitar-manual="${id}">Quitar</button>` : "Pendiente",
        String(usos)]);
    }
    document.querySelector("#tabla-manuales").innerHTML = tablaAcademia(["Manual","Documento","Descarga oficial","En este navegador","Referencias"],filas);
  }
  document.querySelector("#tabla-manuales").addEventListener("click",async e=>{
    const b = e.target.closest("[data-quitar-manual]");
    if (b) { await borrarManual(b.dataset.quitarManual); pintar(); }
  });
  document.querySelector("#cargar-manuales").onchange = async e=>{
    const mensajes = [];
    for (const archivo of e.target.files) {
      const cabecera = await archivo.slice(0,1024).text();
      if (!cabecera.includes("%PDF-")) { mensajes.push(`${archivo.name}: no es un PDF.`); continue; }
      const hit = identificarManual(archivo.name);
      if (!hit) { mensajes.push(`${archivo.name}: no corresponde a ningún manual del catálogo.`); continue; }
      const ok = await guardarManual(hit.id,archivo);
      mensajes.push(`${archivo.name} → ${manualesOficiales[hit.id].titulo}${hit.otraEdicion ? ". Atención: es otra edición; las páginas pueden no coincidir" : ""}${ok ? "" : ". Solo para esta sesión: el navegador no permite guardarlo"}.`);
    }
    estado.textContent = mensajes.join(" ");
    pintar();
  };
  pintar();
}
