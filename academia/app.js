"use strict";

const main = document.querySelector("main");
const paginas = {inicio:"Inicio", ruta:"Ruta de aprendizaje", glosario:"Glosario", casos:"Casos guiados",
  manual:"Manual de migración", "buenas-practicas":"Guía de buenas prácticas", planos:"Taller de planos",
  "revisar-entrega":"Revisar una entrega", simulador:"Laboratorio de TC", revision:"Lista de revisión", fuentes:"Fuentes"};
const clave = "academia-digsi-avance-v1";
let estado = {completados:[], revision:[]};
try {
  const guardado = JSON.parse(localStorage.getItem(clave));
  if (Array.isArray(guardado?.completados)) estado.completados = guardado.completados;
  if (Array.isArray(guardado?.revision)) estado.revision = guardado.revision;
  if (Array.isArray(guardado?.planos)) estado.planos = guardado.planos;
  if (Array.isArray(guardado?.revisionEntrega)) estado.revisionEntrega = guardado.revisionEntrega;
} catch { /* La sesión funciona aunque el navegador no permita guardar estado local. */ }

function guardar() {
  try { localStorage.setItem(clave, JSON.stringify(estado)); } catch { /* Estado en memoria. */ }
  progreso();
}

function progreso() {
  const ids = [...lecciones, ...casos].map(x => x.id).concat("planos-721-012");
  const total = ids.length;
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
  return `<details class="panel respaldo"><summary>Fuentes y ediciones utilizadas</summary><ul>${ids.map(id => {
    const [nombre, detalle, url] = fuentes[id];
    return `<li><a href="${url}" target="_blank" rel="noopener noreferrer">${nombre}</a> · ${detalle}</li>`;
  }).join("")}</ul></details>`;
}

function tablaAcademia(columnas, filas) {
  return `<div class="tabla" tabindex="0" role="region" aria-label="Tabla desplazable"><table><thead><tr>${columnas.map(c=>`<th scope="col">${c}</th>`).join("")}</tr></thead><tbody>${filas.map(f=>`<tr>${f.map((v,i)=>i === 0 ? `<th scope="row">${v}</th>` : `<td>${v}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
}

function escaparTexto(texto) {
  return texto.replace(/[&<>]/g, c=>({"&":"&amp;","<":"&lt;",">":"&gt;"})[c]);
}

function accesosSeccion(enlaces) {
  return `<div class="salto-seccion" role="group" aria-label="En esta página">${enlaces.map(([id,rotulo])=>`<button type="button" class="btn sec" data-saltar="${id}">${rotulo} ↓</button>`).join("")}</div>`;
}

main.addEventListener("click", evento => {
  const acceso = evento.target.closest("[data-saltar]");
  if (!acceso) return;
  const destino = document.getElementById(acceso.dataset.saltar);
  destino.tabIndex = -1;
  destino.focus();
  destino.scrollIntoView({block:"start"});
});

function explicar(id) {
  return (manualAcademia[id] || []).map(({titulo, parrafos, pasos, tabla})=>`<section class="panel lectura-tecnica">
    <h2>${titulo}</h2>${(parrafos || []).map(p=>`<p>${p}</p>`).join("")}
    ${pasos ? `<ol>${pasos.map(p=>`<li>${p}</li>`).join("")}</ol>` : ""}
    ${tabla ? tablaAcademia(tabla.columnas, tabla.filas) : ""}</section>`).join("");
}

function manualMigracion() {
  const capitulos = [
    ["01", "Fundamentos eléctricos", "Tensión, corriente, fases y el recorrido de una falla.", "#ruta/electricidad"],
    ["02", "Medida y protecciones", "TC, TP, bases, polaridad, fuente de tierra y funciones ANSI.", "#ruta/medida"],
    ["03", "Evidencia e identificación", "CSV, DEX, TEA-X, printout y revisión de planos.", "#ruta/archivos"],
    ["04", "Correspondencias y conversiones", "Rutas completas, reglas, ajustes agrupados, estructuras y pendientes.", "#ruta/mapeo"],
    ["05", "Validación y puesta en servicio", "Revisión offline, puntos de medida, señales, lógica y ensayos.", "#ruta/validacion"],
    ["06", "Expedientes de los equipos", "Casos resueltos e inventarios de cada revisión.", "#casos"]
  ];
  main.innerHTML = intro("Material de consulta", "Manual de migración", "Lee el método completo dentro de la Academia y vuelve a cada capítulo cuando lo necesites.") +
    `<div class="grid dos">${capitulos.map(([num,titulo,detalle,url])=>`<article class="card"><span class="etiqueta">Capítulo ${num}</span><h2>${titulo}</h2><p>${detalle}</p><a href="${url}">Leer capítulo →</a></article>`).join("")}</div>` +
    `<div class="acciones"><a class="btn sec" href="#ruta/protecciones">Abrir tabla de funciones de protección</a><a class="btn sec" href="#planos">Taller y expediente 721-PP-012-M</a><a class="btn sec" href="#buenas-practicas">Guía de buenas prácticas</a></div>`;
}

function inventarioCaso(id) {
  const filas = inventariosAcademia[id];
  const estados = [...new Set(filas.map(f=>f[3]))].sort();
  return `<section class="panel" id="inventario"><h2>Inventario completo del caso</h2>
    <p>Registro de la revisión documentada. Una regla aplicada acredita una escritura y requiere las comprobaciones funcionales que correspondan.</p>
    <div class="grid dos"><label class="control">Buscar ajuste <input type="search" id="buscar-ajuste" placeholder="Ej. 0213, curva o tierra"></label>
    <div class="control"><label for="estado-ajuste">Estado</label><select id="estado-ajuste"><option value="">Todos</option>${estados.map(s=>`<option>${escaparTexto(s)}</option>`).join("")}</select></div></div>
    <p id="total-ajustes" class="sin-resultados" role="status"></p><div id="filas-ajustes"></div>
    <div class="acciones" id="paginas-ajustes"><button class="btn sec" type="button" id="ajustes-prev">Anterior</button><span id="ajustes-pagina"></span><button class="btn sec" type="button" id="ajustes-next">Siguiente</button></div></section>`;
}

function enlazarInventario(id) {
  const buscar = document.querySelector("#buscar-ajuste");
  const estadoAjuste = document.querySelector("#estado-ajuste");
  const anterior = document.querySelector("#ajustes-prev");
  const siguiente = document.querySelector("#ajustes-next");
  const normalizar = s => s.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "");
  const porPagina = 20;
  let pagina = 0;
  function mostrar() {
    const consulta = normalizar(buscar.value.trim());
    const filas = inventariosAcademia[id].filter(f => (!estadoAjuste.value || f[3] === estadoAjuste.value) && normalizar(f.join(" ")).includes(consulta));
    const paginas = Math.ceil(filas.length / porPagina);
    document.querySelector("#total-ajustes").textContent = `${filas.length} de ${inventariosAcademia[id].length} ajustes`;
    document.querySelector("#filas-ajustes").innerHTML = filas.length ? tablaAcademia(["Dirección S4", "Parámetro", "Valor original", "Estado", "Destino o comprobación"], filas.slice(pagina*porPagina,(pagina+1)*porPagina).map(f=>f.map(escaparTexto))) : '<p class="muted">Prueba otra dirección, palabra o estado.</p>';
    document.querySelector("#ajustes-pagina").textContent = paginas ? `Página ${pagina+1} de ${paginas}` : "";
    anterior.disabled = pagina === 0;
    siguiente.disabled = pagina+1 >= paginas;
  }
  function filtrar() { pagina = 0; mostrar(); }
  buscar.addEventListener("input", filtrar);
  estadoAjuste.addEventListener("change", filtrar);
  anterior.onclick = () => { pagina--; mostrar(); };
  siguiente.onclick = () => { pagina++; mostrar(); };
  mostrar();
}

function tarjetas(elementos, pagina) {
  return `<div class="grid">${elementos.map((item, i) => `<article class="card">
    <span class="etiqueta">${item.equipo || `Lección ${String(i+1).padStart(2,"0")}`}${estado.completados.includes(item.id) ? " · ✓" : ""}</span>
    <h3>${item.titulo}</h3><p>${item.resumen || item.tema}</p><a href="#${pagina}/${item.id}">${pagina === "ruta" ? "Abrir lección" : "Abrir caso"} →</a></article>`).join("")}</div>`;
}

function inicio() {
  main.innerHTML = `<section class="hero"><div><div class="etiqueta">CURSO DE INICIACIÓN · DIGSI 4 → 5</div>
    <h1>Aprende a migrar<br>protecciones eléctricas</h1><p>Entiende qué mide un relé, dónde vive cada ajuste y cómo comprobar que la migración conserva el comportamiento esperado.</p>
    <div class="acciones"><a class="btn" href="#ruta/electricidad">Empezar desde cero →</a><a class="btn sec" href="#revisar-entrega">Revisar una entrega</a></div></div>
    <div class="plano"><span>CADENA DE PROTECCIÓN</span><div class="circuito">
    <a href="#ruta/medida">TC / TP<small>Medir</small></a><i aria-hidden="true"></i><a href="#ruta/protecciones">Relé<small>Decidir</small></a><i aria-hidden="true"></i><a href="#ruta/electricidad">Interruptor<small>Abrir</small></a></div>
    <p class="leyenda">Sigue la señal desde la medida hasta la orden de apertura.</p></div></section>
    <section class="seccion"><h2>Tu ruta de aprendizaje</h2>${tarjetas(lecciones,"ruta")}</section>
    <section class="seccion"><h2>Práctica con equipos del proyecto</h2><div class="grid">${tarjetaTallerPlanos()}</div>${tarjetas(casos,"casos")}</section>`;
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
    if (pagina === "casos") main.insertAdjacentHTML("beforeend", `<div class="grid">${tarjetaTallerPlanos()}</div>`);
    return;
  }
  const item = items[indice];
  const caso = pagina === "casos";
  const esMapeo = item.id === "mapeo";
  const contenido = caso ? item.pasos : item.bloques;
  const siguiente = items[indice+1];
  const accesos = caso ? [["detalle","Análisis técnico"],["mapeo-practico","Practicar"],["inventario","Buscar un ajuste"]] :
    [["detalle","Explicación detallada"],...(esMapeo ? [["traspaso","Simular una migración"]] : []),["pregunta","Ejercicio"]];
  main.innerHTML = `<div class="subnav"><a href="#${pagina}">← ${paginas[pagina]}</a></div>` +
    intro(caso ? item.equipo : `Lección ${indice+1} de ${items.length}`, item.titulo, caso ? item.evidencia : item.resumen) +
    accesosSeccion(accesos) +
    contenido.map(([titulo, texto, destino], i) => `<section class="panel"><h2>${i+1}. ${titulo}</h2><p>${texto}</p>${destino ? `<p class="ruta">${destino}</p>` : ""}</section>`).join("") +
    `<div class="seccion" id="detalle">${explicar(item.id)}</div>` +
    (caso ? `<div class="seccion">${ejercicioMapeo(practicas[item.id]) + inventarioCaso(item.id)}</div><div class="acciones"><a class="btn sec" href="#revisar-entrega">Ver dónde leer estos ajustes</a></div>` : "") +
    (esMapeo ? simulacionTraspaso() : "") +
    `<div class="seccion">${pregunta(item)}</div>` + `<div class="acciones"><a class="btn sec" href="#${pagina}">Volver al índice</a>${siguiente ? `<a class="btn" href="#${pagina}/${siguiente.id}">${caso ? "Siguiente caso" : "Siguiente lección"} →</a>` : `<a class="btn" href="#${caso ? "revision" : "casos"}">${caso ? "Abrir lista de revisión" : "Ir a casos guiados"} →</a>`}</div>` + refs(item.refs);
  if (caso) {
    enlazarMapeo(practicas[item.id]);
    enlazarInventario(item.id);
  }
  if (esMapeo) enlazarSimulacionTraspaso();
  enlazarPregunta(item);
}

function simulacionTraspaso() {
  return `<form class="panel seccion lectura-tecnica" id="traspaso">
    <h2>Simulación del CSV a la auditoría</h2>
    <p>La exportación de práctica trae dos umbrales iguales en amperios secundarios. La plantilla S5 usa amperios primarios y ya tiene activas las etapas de fase y tierra. Identifica primero la medida que alimenta cada etapa y aplica su relación.</p>
    ${tablaAcademia(["Fila del CSV de práctica","Valor de origen","Medida y destino"],[
      ["I&gt; · Sobrecorriente de fase","2,5 A secundarios","TC de fase 600/5 A → 50/51 fase → umbral I&gt;"],
      ["IE&gt; · Sobrecorriente de tierra","2,5 A secundarios","TC toroidal 50/5 A → 50N/51N medida → umbral IE&gt;"]
    ])}
    <div class="grid dos"><label class="control">Umbral de fase en A primarios <input name="fase" required inputmode="decimal"></label>
    <label class="control">Umbral de tierra en A primarios <input name="tierra" required inputmode="decimal"></label></div>
    <div class="acciones"><button type="submit" class="btn">Comprobar y ver auditoría</button></div>
    <p class="respuesta" id="respuesta-traspaso" role="status" hidden></p>
    <div id="auditoria-traspaso" hidden></div></form>`;
}

function enlazarSimulacionTraspaso() {
  const form = document.querySelector("#traspaso");
  const respuesta = form.querySelector("#respuesta-traspaso");
  const auditoria = form.querySelector("#auditoria-traspaso");
  form.addEventListener("submit", evento => {
    evento.preventDefault();
    const datos = new FormData(form);
    const amperios = campo => Number(datos.get(campo).trim().replace(",","."));
    const faseCorrecta = amperios("fase") === 300;
    const tierraCorrecta = amperios("tierra") === 25;
    const correcto = faseCorrecta && tierraCorrecta;
    respuesta.hidden = false;
    respuesta.classList.toggle("ok",correcto);
    respuesta.textContent = correcto ? "Trasladado en la simulación. La auditoría registra qué vino del CSV y qué decía la referencia." :
      [faseCorrecta ? "" : "Para fase, multiplica 2,5 A por 600 ÷ 5.", tierraCorrecta ? "" : "Para tierra, multiplica 2,5 A por 50 ÷ 5."].filter(Boolean).join(" ");
    auditoria.hidden = !correcto;
    if (correcto) auditoria.innerHTML = tablaAcademia(["Destino S5","Cálculo desde S4","Simulado","Referencia del ejercicio","Resultado"],[
      ["50/51 fase · I&gt;","2,5 × 120 = 300 A","300 A","300 A","Coincide con el recálculo y la referencia."],
      ["50N/51N medida · IE&gt;","2,5 × 10 = 25 A","25 A","30 A","Coincide con el recálculo. Registrar diferencia de 5 A frente a la referencia."]
    ]);
  });
  form.addEventListener("input", () => {
    respuesta.hidden = true;
    auditoria.hidden = true;
  });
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
    `<div class="subnav"><a href="#revisar-entrega">Paso a paso de una revisión</a><a href="#buenas-practicas">Guía de buenas prácticas</a></div>` +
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
  main.innerHTML = intro("Biblioteca", "Fuentes y alcance", "Aquí puedes comprobar de dónde salen las explicaciones y qué edición se usó.") +
    `<section class="panel"><h2>Material de la Academia</h2><p>La <a href="#buenas-practicas">guía de buenas prácticas</a>, el <a href="#manual">manual de migración</a> y el <a href="#revisar-entrega">taller de revisión</a> se leen completos dentro de la app.</p>
    <p>Para validar una migración de terreno, aplica el manual de la revisión correspondiente al hardware y firmware. Los ensayos y la liberación de ajustes corresponden a personal calificado conforme a los procedimientos del sitio.</p></section>` + refs(Object.keys(fuentes));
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
  else ({
    inicio,glosario:diccionario,manual:manualMigracion,"buenas-practicas":guiaBuenasPracticas,
    planos:tallerPlanos,"revisar-entrega":revisarEntrega,simulador:laboratorio,revision:checklist,fuentes:bibliografia
  })[pagina]();
  progreso();
  window.scrollTo(0,0);
  if (seccion) main.focus({preventScroll:true});
}

window.addEventListener("hashchange", navegar);
navegar();
