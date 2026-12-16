"use strict";

// Diccionario de conceptos de DIGSI 4 que no tienen un ajuste igual en DIGSI 5 (datos: equivalencias-d4-d5.js).

const estadosEquivalencia = {
  "confirmado": ["Confirmado en los manuales", "estado-coincide"],
  "deducido": ["Deducido de los manuales", "estado-funcional"],
  "sin-equivalente": ["Sin equivalente directo", "estado-revisar"]
};

const nombresPerfilEquivalencia = () => Object.fromEntries(Object.entries(recorridoRevision).map(([k,v])=>[k,v.nombre]));

// Registra cada fuente en referenciasManual para que la abra el visor de manuales.
function idsFuentesEquivalencia(e) {
  return e.fuentes.map((f,k)=>{
    const id = `eq-${e.id}-${k}`;
    if (manualesOficiales[f.manual]) referenciasManual[id] ||= {manual:f.manual,pagina:f.pagina,caja:f.caja,pie:f.pie,ancla:f.ancla};
    return id;
  });
}

function insigniaEquivalencia(e) {
  const [texto, clase] = estadosEquivalencia[e.estado];
  return `<span class="estado-auto ${clase}">${texto}</span>`;
}

function cuerpoEquivalencia(e, filas) {
  const ids = idsFuentesEquivalencia(e);
  return `<div class="grid dos equivalencia-lados">
      <div class="lado-d4"><h4>En DIGSI 4</h4><p>${escaparTexto(e.d4)}</p></div>
      <div class="lado-d5"><h4>En DIGSI 5</h4><p>${escaparTexto(e.d5)}</p></div></div>
    <p><strong>Qué es:</strong> ${escaparTexto(e.significado)}</p>
    ${filas?.length ? `<h4>Direcciones de tu equipo que caen aquí</h4><ul class="dirs-equivalencia">${filas.map(f=>`<li><code>${escaparTexto(f.dir)}</code> ${escaparTexto(f.nombre)}</li>`).join("")}</ul>` : ""}
    ${e.herramienta ? `<p><a class="btn" href="${e.herramienta[0]}">${escaparTexto(e.herramienta[1])} →</a></p>` : ""}
    <h4>Dónde está escrito</h4>${botonesManual(ids)}
    <ul class="pies-equivalencia">${e.fuentes.map(f=>`<li>${escaparTexto(f.pie)}</li>`).join("")}</ul>`;
}

function paginaEquivalencias() {
  const perfiles = nombresPerfilEquivalencia();
  main.innerHTML = intro("Biblioteca", "Lo que cambia de DIGSI 4 a DIGSI 5",
    "Conceptos de DIGSI 4 que no tienen un ajuste con el mismo nombre en DIGSI 5: qué significan, qué los reemplaza y dónde se revisan. Cada uno abre la página del manual oficial donde está escrito.") +
    `<section class="panel nota"><p><strong>Cómo leer el estado.</strong> «Confirmado»: el manual de SIPROTEC 5 describe el reemplazo. «Deducido»: los dos lados están en los manuales, pero ninguno dice con todas las letras que uno reemplaza al otro; revísalo con más cuidado. «Sin equivalente directo»: no se encontró nada que haga lo mismo; anota en el informe cómo se resolvió.</p>
      <p>Siemens no publica una tabla oficial de SIPROTEC 4 a SIPROTEC 5. Lo más cercano es el capítulo «Switching from DIGSI 4 to DIGSI 5» de la ayuda de DIGSI 5, que está citado aquí. Una búsqueda en la web (foros de Siemens y copias públicas de los manuales) no encontró nada más explícito, por eso los casos sin texto directo quedan como «deducido».</p></section>
    <div class="grid dos"><label class="control">Buscar <input id="buscar-eq" type="search" placeholder="Ej. inrush, cierre manual, 1213"></label>
      <label class="control">Solo lo que aparece en <select id="perfil-eq"><option value="">Todos los equipos</option>${Object.entries(perfiles).map(([k,v])=>`<option value="${k}">${escaparTexto(v)}</option>`).join("")}</select></label></div>
    <p id="resultados-eq" class="sin-resultados" role="status"></p><div id="lista-eq"></div>`;
  const input = main.querySelector("#buscar-eq"), sel = main.querySelector("#perfil-eq");
  const normalizar = s => s.toLowerCase().normalize("NFKD").replace(/\p{M}/gu, "");
  function filtrar() {
    const q = normalizar(input.value.trim());
    const porPerfil = sel.value ? equivalenciasD4D5.porPerfil[sel.value] : null;
    const lista = equivalenciasD4D5.entradas.filter(e=>{
      if (porPerfil && !(e.id in porPerfil)) return false;
      const filas = Object.values(equivalenciasD4D5.porPerfil).flatMap(p=>p[e.id] || []);
      return normalizar([e.termino,e.d4,e.d5,e.significado,...filas.map(f=>f.dir+" "+f.nombre)].join(" ")).includes(q);
    });
    main.querySelector("#lista-eq").innerHTML = lista.map(e=>`<details class="panel equivalencia" id="eq-${e.id}">
        <summary><span class="equivalencia-titulo">${escaparTexto(e.termino)}</span> ${insigniaEquivalencia(e)}</summary>
        ${cuerpoEquivalencia(e, porPerfil?.[e.id])}
        <h4>Qué revisar</h4><ul>${e.revisar.map(r=>`<li>${escaparTexto(r)}</li>`).join("")}</ul></details>`).join("");
    main.querySelector("#resultados-eq").textContent = lista.length ? `${lista.length} conceptos` : "No hay conceptos con ese texto.";
  }
  input.addEventListener("input", filtrar);
  sel.addEventListener("change", filtrar);
  filtrar();
}

// Pasos para el recorrido guiado: uno por concepto que aparece en el equipo de referencia del perfil.
function pasosEquivalencias(perfil) {
  const porPerfil = equivalenciasD4D5.porPerfil[perfil] || {};
  return equivalenciasD4D5.entradas.filter(e=>e.id in porPerfil).map(e=>({
    id:"eq-"+e.id, tipo:"guia", tema:"Lo que cambia de DIGSI 4 a DIGSI 5", titulo:e.termino,
    texto:`<p>${insigniaEquivalencia(e)} <a href="#equivalencias">Ver todos los conceptos</a></p>${cuerpoEquivalencia(e, porPerfil[e.id])}`,
    checks:e.revisar
  }));
}
