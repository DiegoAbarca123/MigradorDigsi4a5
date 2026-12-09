"use strict";

const main = document.querySelector("main");
const paginas = {inicio:"Inicio", ruta:"Ruta de aprendizaje", glosario:"Glosario", casos:"Casos guiados",
  simulador:"Laboratorio de TC", revision:"Lista de revisión", fuentes:"Fuentes"};
const clave = "academia-digsi-avance-v1";
let estado = {completados:[], revision:[]};
try {
  const guardado = JSON.parse(localStorage.getItem(clave));
  if (Array.isArray(guardado?.completados)) estado.completados = guardado.completados;
  if (Array.isArray(guardado?.revision)) estado.revision = guardado.revision;
} catch { /* La sesión funciona aunque el navegador no permita guardar estado local. */ }

function guardar() {
  try { localStorage.setItem(clave, JSON.stringify(estado)); } catch { /* Estado en memoria. */ }
  progreso();
}

function progreso() {
  const total = lecciones.length + casos.length;
  const ids = [...lecciones, ...casos].map(x => x.id);
  const hechos = ids.filter(id => estado.completados.includes(id)).length;
  document.querySelector("#avance").textContent = `${hechos} / ${total}`;
  const barra = document.querySelector("#barra");
  barra.max = total;
  barra.value = hechos;
}

function intro(etiqueta, titulo, resumen) {
  return `<div class="intro"><div class="etiqueta">${etiqueta}</div><h1>${titulo}</h1><p>${resumen}</p></div>`;
}

function refs(ids) {
  return `<aside class="nota"><strong>Consulta técnica</strong><ul>${ids.map(id => {
    const [nombre, detalle, url] = fuentes[id];
    return `<li><a href="${url}" target="_blank" rel="noopener noreferrer">${nombre}</a> · ${detalle}</li>`;
  }).join("")}</ul></aside>`;
}

function tarjetas(elementos, pagina) {
  return `<div class="grid">${elementos.map((item, i) => `<article class="card">
    <span class="etiqueta">${item.equipo || `Lección ${String(i+1).padStart(2,"0")}`}${estado.completados.includes(item.id) ? " · ✓" : ""}</span>
    <h3>${item.titulo}</h3><p>${item.resumen || item.tema}</p><a href="#${pagina}/${item.id}">${pagina === "ruta" ? "Abrir lección" : "Abrir caso"} →</a></article>`).join("")}</div>`;
}

function inicio() {
  main.innerHTML = `<section class="hero"><div><div class="etiqueta">CURSO DE INICIACIÓN · DIGSI 4 → 5</div>
    <h1>Aprende a migrar<br>protecciones eléctricas</h1><p>Entiende qué mide un relé, dónde vive cada ajuste y cómo comprobar que la migración conserva el comportamiento esperado.</p>
    <div class="acciones"><a class="btn" href="#ruta/electricidad">Empezar desde cero →</a><a class="btn sec" href="#casos">Ver casos</a></div></div>
    <div class="plano"><span>CADENA DE PROTECCIÓN</span><div class="circuito">
    <a href="#ruta/medida">TC / TP<small>Medir</small></a><i aria-hidden="true"></i><a href="#ruta/protecciones">Relé<small>Decidir</small></a><i aria-hidden="true"></i><a href="#ruta/electricidad">Interruptor<small>Abrir</small></a></div>
    <p class="leyenda">Sigue la señal desde la medida hasta la orden de apertura.</p></div></section>
    <section class="seccion"><h2>Tu ruta de aprendizaje</h2>${tarjetas(lecciones,"ruta")}</section>
    <section class="seccion"><h2>Práctica con equipos del proyecto</h2>${tarjetas(casos,"casos")}</section>`;
}

function pregunta(item) {
  const [enunciado, opciones] = item.quiz;
  return `<form id="pregunta" class="panel"><div class="etiqueta">COMPRUEBA LO APRENDIDO</div><h2 id="enunciado">${enunciado}</h2>
    <div class="opciones" role="radiogroup" aria-labelledby="enunciado">${opciones.map((x,i) =>
      `<label><input type="radio" name="respuesta" value="${i}" required> ${x}</label>`).join("")}</div>
    <button class="btn" type="submit">Comprobar respuesta</button> <small id="estado-leccion">${estado.completados.includes(item.id) ? "Completado anteriormente" : ""}</small>
    <div id="devolucion" class="respuesta" role="status" hidden></div></form>`;
}

function enlazarPregunta(item) {
  document.querySelector("#pregunta").addEventListener("submit", evento => {
    evento.preventDefault();
    const valor = new FormData(evento.currentTarget).get("respuesta");
    if (valor === null) return;
    const correcto = Number(valor) === item.quiz[2];
    const feedback = document.querySelector("#devolucion");
    feedback.hidden = false;
    feedback.classList.toggle("ok", correcto);
    feedback.textContent = correcto ? `Correcto. ${item.quiz[3]}` : "Revisa la explicación del módulo y vuelve a intentarlo.";
    if (correcto) {
      if (!estado.completados.includes(item.id)) estado.completados.push(item.id);
      document.querySelector("#estado-leccion").textContent = "Completado";
      guardar();
    }
  });
}

function material(pagina, id) {
  const items = pagina === "ruta" ? lecciones : casos;
  const indice = items.findIndex(x => x.id === id);
  if (indice === -1) {
    main.innerHTML = intro("Academia DIGSI", paginas[pagina], pagina === "ruta" ? "Avanza en orden o retoma cualquier lección." : "Practica cómo localizar el destino y qué hacer si la evidencia no coincide.") + tarjetas(items,pagina);
    return;
  }
  const item = items[indice];
  const caso = pagina === "casos";
  const contenido = caso ? item.pasos : item.bloques;
  const siguiente = items[indice+1];
  main.innerHTML = `<div class="subnav"><a href="#${pagina}">← ${paginas[pagina]}</a></div>` +
    intro(caso ? item.equipo : `Lección ${indice+1} de ${items.length}`, item.titulo, caso ? item.evidencia : item.resumen) +
    contenido.map(([titulo, texto, destino], i) => `<section class="panel"><h2>${i+1}. ${titulo}</h2><p>${texto}</p>${destino ? `<p class="ruta">${destino}</p>` : ""}</section>`).join("") +
    (caso ? ejercicioMapeo(practicas[item.id]) : "") + refs(item.refs) + `<div class="seccion">${pregunta(item)}</div>` + `<div class="acciones"><a class="btn sec" href="#${pagina}">Volver al índice</a>${siguiente ? `<a class="btn" href="#${pagina}/${siguiente.id}">${caso ? "Siguiente caso" : "Siguiente lección"} →</a>` : `<a class="btn" href="#${caso ? "revision" : "casos"}">${caso ? "Abrir lista de revisión" : "Ir a casos guiados"} →</a>`}</div>`;
  if (caso) enlazarMapeo(practicas[item.id]);
  enlazarPregunta(item);
}

function ejercicioMapeo([titulo, origen, destinos, , reglas]) {
  const opciones = lista => `<option value="">Selecciona una opción</option>${lista.map((x,i)=>`<option value="${i}">${x}</option>`).join("")}`;
  return `<form id="mapeo-practico" class="panel"><span class="etiqueta">TALLER DE MIGRACIÓN</span><h2>${titulo}</h2>
    <p><strong>${origen[0]}</strong> · ${origen[1]}</p><div class="grid dos">
    <label class="control">Destino en DIGSI 5<select name="destino" required>${opciones(destinos)}</select></label>
    <label class="control">Regla o acción<select name="regla" required>${opciones(reglas)}</select></label></div>
    <div class="acciones"><button type="submit" class="btn">Revisar el traspaso</button></div><div class="respuesta" role="status" hidden></div></form>`;
}

function enlazarMapeo([, , , esperadoDestino, , esperadaRegla, explicacion]) {
  const form = document.querySelector("#mapeo-practico");
  form.addEventListener("submit", evento => {
    evento.preventDefault();
    const datos = new FormData(form);
    const destino = datos.get("destino") === String(esperadoDestino);
    const regla = datos.get("regla") === String(esperadaRegla);
    const salida = form.querySelector('[role="status"]');
    salida.hidden = false;
    salida.classList.toggle("ok", destino && regla);
    salida.textContent = destino && regla ? `Traspaso bien planteado. ${explicacion}` :
      (destino ? "El destino es correcto. Revisa la regla o acción." : "Revisa la función, etapa y punto de medida del destino.");
  });
}

function diccionario() {
  const categorias = [...new Set(glosario.map(x => x[1]))].sort();
  main.innerHTML = intro("Biblioteca", "Glosario", "Busca una sigla o filtra por tema para encontrar su significado.") +
    `<div class="grid dos"><label class="control">Buscar término <input id="buscar" type="search" placeholder="Ej. neutro, CFC o disparo"></label><label class="control">Tema <select id="categoria"><option value="">Todos</option>${categorias.map(x=>`<option>${x}</option>`).join("")}</select></label></div><p id="resultados" class="sin-resultados" role="status"></p><div class="grid" id="terminos"></div>`;
  const input = document.querySelector("#buscar");
  const select = document.querySelector("#categoria");
  const normalizar = s => s.toLowerCase().normalize("NFKD").replace(/\p{M}/gu, "");
  function filtrar() {
    const consulta = normalizar(input.value.trim());
    const coincidencias = glosario.filter(x => (!select.value || select.value === x[1]) && normalizar(x.join(" ")).includes(consulta));
    document.querySelector("#terminos").innerHTML = coincidencias.map(([termino, tema, desc])=>`<article class="card"><span class="etiqueta">${tema}</span><h3>${termino}</h3><p>${desc}</p></article>`).join("");
    document.querySelector("#resultados").textContent = coincidencias.length ? `${coincidencias.length} términos` : "No se encontraron términos. Prueba otra palabra o tema.";
  }
  input.addEventListener("input", filtrar);
  select.addEventListener("change", filtrar);
  filtrar();
}

function laboratorio() {
  main.innerHTML = intro("Ejercicio interactivo", "Laboratorio de TC", "Convierte corriente primaria y secundaria en un ejemplo ideal, y observa qué pasa si usas el TC de fase en un circuito de neutro.") +
    `<section class="panel"><h2>Datos de medida</h2><div class="subnav"><button class="btn sec" id="ejFase">Ejemplo fase</button><button class="btn sec" id="ejNeutro">Ejemplo neutro</button></div>
    <div class="grid dos"><label class="control">Primario nominal del TC (A)<input type="number" id="primario" min="0.01" step="any" value="600"></label>
    <label class="control">Secundario nominal del TC (A)<input type="number" id="secundario" min="0.01" step="any" value="5"></label>
    <label class="control">Valor a convertir (A)<input type="number" id="valor" min="0" step="any" value="2.5"></label>
    <label class="control">Sentido<select id="sentido"><option value="primario">Secundario → primario</option><option value="secundario">Primario → secundario</option></select></label></div></section>
    <section class="panel" aria-live="polite"><h2>Resultado del ejercicio</h2><div class="dato" id="resultado"></div><p id="formula"></p><div class="nota">Usa siempre el TC del circuito que alimenta la función. Este cálculo ideal omite errores, saturación y tolerancias.</div></section>`;
  const [p,s,v,sentido] = ["primario","secundario","valor","sentido"].map(x=>document.getElementById(x));
  const formato = new Intl.NumberFormat("es-CL", {maximumSignificantDigits:8});
  function calcular() {
    const [prim, sec, valor] = [p,s,v].map(el=>el.valueAsNumber);
    const resultado = document.querySelector("#resultado");
    const formula = document.querySelector("#formula");
    const relacion = prim / sec;
    const aPrimario = sentido.value === "primario";
    const calculado = aPrimario ? valor * relacion : valor / relacion;
    if (![prim, sec, valor, relacion, calculado].every(Number.isFinite) || prim<=0 || sec<=0 || valor<0 || relacion<=0) {
      resultado.textContent = "Completa los valores";
      formula.textContent = "Las corrientes nominales deben ser positivas y el valor a convertir debe ser mayor o igual a cero.";
      return;
    }
    resultado.textContent = `${formato.format(calculado)} A ${aPrimario ? "primarios" : "secundarios"}`;
    formula.textContent = `Relación ${formato.format(prim)} / ${formato.format(sec)} = ${formato.format(relacion)}. Calcula ${formato.format(valor)} ${aPrimario ? "×" : "÷"} ${formato.format(relacion)}.`;
  }
  for (const el of [p,s,v,sentido]) el.addEventListener("input", calcular);
  function cargar(prim, sec, valor) { p.value=prim; s.value=sec; v.value=valor; sentido.value="primario"; calcular(); }
  document.querySelector("#ejFase").onclick = () => cargar(600,5,2.5);
  document.querySelector("#ejNeutro").onclick = () => cargar(400,1,2.5);
  calcular();
}

function checklist() {
  main.innerHTML = intro("Método de trabajo", "Lista de revisión", "Practica cómo registrar evidencia antes de liberar una migración. Las marcas se guardan en este navegador y puedes descargar tu registro.") +
    `<section class="panel"><h2>Evidencia por etapa</h2>${listaRevision.map(([etapa,titulo,detalle], i) => `<label class="check"><input type="checkbox" data-i="${i}" ${estado.revision.includes(i)?"checked":""}><span><small class="etiqueta">${etapa}</small><br><strong>${titulo}</strong><br>${detalle}</span></label>`).join("")}
    <div class="acciones"><button class="btn" id="descargar">Descargar registro</button><span id="conteo" role="status"></span></div></section>`;
  function actualizar() { document.querySelector("#conteo").textContent = `${listaRevision.filter((_,i)=>estado.revision.includes(i)).length} / ${listaRevision.length} revisados`; }
  main.querySelectorAll("input[data-i]").forEach(el => el.addEventListener("change", () => {
    const i = Number(el.dataset.i);
    estado.revision = estado.revision.filter(x => x !== i);
    if (el.checked) estado.revision.push(i);
    guardar();
    actualizar();
  }));
  document.querySelector("#descargar").onclick = () => {
    const lineas = ["Academia DIGSI · Registro de práctica", "", ...listaRevision.map(([etapa,titulo,detalle],i) => `${estado.revision.includes(i) ? "[x]" : "[ ]"} ${etapa} / ${titulo}\n    ${detalle}`), "", "Este registro es un ejercicio de formación."];
    const url = URL.createObjectURL(new Blob([lineas.join("\n")],{type:"text/plain;charset=utf-8"}));
    const a = document.createElement("a");
    a.href=url;
    a.download="revision-migracion-practica.txt";
    a.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  };
  actualizar();
}

function bibliografia() {
  main.innerHTML = intro("Biblioteca", "Fuentes y alcance", "Consulta la revisión del manual que corresponda al modelo y firmware. Las rutas de los ejercicios son orientativas y sus valores sirven para practicar.") +
    `<section class="panel"><h2>Guía de buenas prácticas</h2><p>Consulta el método completo desde el inventario hasta la revisión de señales y las pruebas.</p><a href="../docs/BUENAS_PRACTICAS_MIGRACION_DIGSI.md">Abrir la guía</a></section>` +
    refs(Object.keys(fuentes)) + `<section class="panel seccion fuentes"><h2>Estudios de caso en el repositorio</h2><ul>
    <li><a href="../docs/REVISION_DETALLADA_721_PP_010_M.md">7SK82 · 721-PP-010-M</a></li>
    <li><a href="../docs/REVISION_DETALLADA_7SJ64_7SJ85.md">7SJ85 · Alimentador</a></li>
    <li><a href="../docs/REVISION_DETALLADA_7SJ80_7SX800.md">7SX800 · Incoming 52-3</a></li>
    <li><a href="../docs/REVISION_DETALLADA_7UT63_7UT86.md">7UT86 · Incoming 52-1</a></li></ul>
    <p>El curso se ejecuta sin DIGSI. Los ensayos sobre equipos y la liberación de ajustes los realiza personal calificado conforme a la documentación y procedimientos del sitio.</p></section>`;
}

function navegar() {
  const [seccion,id] = location.hash.slice(1).split("/");
  if (seccion === "contenido") { main.focus(); return; }
  const pagina = Object.hasOwn(paginas,seccion) ? seccion : "inicio";
  document.querySelector("#miga").textContent = paginas[pagina];
  document.title = `${paginas[pagina]} · Academia DIGSI`;
  for (const enlace of document.querySelectorAll("nav a")) {
    if (enlace.getAttribute("href") === `#${pagina}`) enlace.setAttribute("aria-current","page");
    else enlace.removeAttribute("aria-current");
  }
  if (pagina === "ruta" || pagina === "casos") material(pagina,id);
  else ({inicio,glosario:diccionario,simulador:laboratorio,revision:checklist,fuentes:bibliografia})[pagina]();
  progreso();
  window.scrollTo(0,0);
  if (seccion) main.focus({preventScroll:true});
}

window.addEventListener("hashchange", navegar);
navegar();
