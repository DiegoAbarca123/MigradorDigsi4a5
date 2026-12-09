"use strict";

const estadosRevisionArchivos = ["Coincide con el criterio revisado","Discrepancia","Aplicación parcial","Cambio de ingeniería documentado","Falta evidencia"];
let entregaCargada;
// El asistente por etapas (revisarArchivosPropios) vive en asistente-validacion.js.

function perfilDeEntrega(s4,s5) {
  const combinaciones = [
    ["motor",/^7SJ62/i,/^7SK82/i],["alimentador",/^7SJ64/i,/^7SJ8[25]/i],
    ["compacto",/^7SJ80/i,/^7SX80/i],["transformador",/^7UT63/i,/^7UT8[567]/i],
  ];
  return combinaciones.find(([,origen,destino])=>origen.test(s4.modelo) && destino.test(s5.modelo))?.[0] || "";
}

function orientacionRevision(a) {
  const d = claveDireccionRevision(a.direccion);
  const tema = normalizarRevision(a.seccion+" "+a.nombre);
  if (["204","205","217","218"].includes(d)) {
    return "En el unifilar busca el símbolo del TC de la partida y los dos nominales en A. En el trifilar sigue polaridad y bornes. En S5 abre Datos de red y Asignación de puntos de medida. Identifica fase o tierra antes de aplicar la relación.";
  }
  if (["202","203","213"].includes(d)) {
    return "En el unifilar lee los nominales del TP de medida. Sigue sus pares de bornes en el trifilar y control. En S5 compara el ajuste con la conexión efectiva del punto. En ingeniería identifica fase-fase, fase-tierra o residual. El CPT puede tener otra relación.";
  }
  if (/differential|diferencial|bias|restrain/.test(tema)) {
    return "En el estudio busca la característica diferencial y su base. En el unifilar y trifilar identifica cada lado, sus TC y polaridades. En DIGSI 5 abre Conexiones de grupos funcionales y confirma qué punto alimenta cada lado antes de comparar pendientes, umbrales y bloqueos.";
  }
  if (/therm|termic|sobrecarga|temperature|temperatura|rtd/.test(tema)) {
    return "Busca el modelo térmico, el límite de aviso y el criterio de reposición en el estudio. Si el ajuste usa sensores, sigue sus canales en los esquemas. En S5 revisa el grupo del motor, la interfaz y la matriz de señales.";
  }
  if (/overcurrent|sobreintensidad|sobrecorriente|\bie>|\bi>{1,2}/.test(tema)) {
    return "Busca la tabla y curva tiempo-corriente del TAG en el estudio. Identifica fase o tierra, etapa, umbral, tiempo y base. En DIGSI 5 revisa el grupo protegido, la etapa y su modo. Usa el trifilar para confirmar el TC y si la tierra llega por entrada separada o suma de fases.";
  }
  return "Ubica el TAG, la función, la etapa y la base en la tabla del estudio de protecciones. Sigue el punto de medida en el unifilar, o la señal en el plano de mando si interviene una entrada o salida. Registra la hoja, revisión, página o borne que respalda tu conclusión.";
}

function normalizarRevision(texto) {
  return texto.toLowerCase().normalize("NFD").replace(/\p{M}/gu,"");
}

function pintarFilaRevision(panel,a,destinos,reglas,origenPorDireccion,documentos,guardado,guardarFila,automaticas=[]) {
  const texto = escaparTexto;
  const ids = new Map(destinos.map((d,i)=>[d,i]));
  const proximos = [...new Set(reglas.flatMap(r=>r.candidatos))];
  const opciones = list=>list.map(d=>`<option value="${ids.get(d)}">${texto(d.ruta+" · "+lecturaDestinoRevision(d))}</option>`).join("");
  const dependencias = r=>r.direcciones.map(d=>{
    const coincide = (origenPorDireccion.get(claveDireccionRevision(d)) || []).filter(p=>!p.grupo || p.grupo===a.grupo);
    return d+": "+(coincide.length ? coincide.map(p=>p.valor).join(" / ") : "buscar en el grupo aplicable");
  }).join(" · ");
  const tablaReglas = reglas.length ? tablaAcademia(["Origen y dependencias","Regla del perfil","Destino y hallazgo"], reglas.map(r=>[
    texto(r.origen+" · "+dependencias(r)),texto(describirReglaRevision(r.regla)),texto(r.candidatos.length ?
      r.candidatos.length+` candidato${r.candidatos.length===1 ? "" : "s"} · `+r.bloque+" → "+r.ajuste :
      "Sin campo localizado · "+[r.tipo,r.bloque,r.ajuste].join(" → "))
  ])) : "<p>Busca por función, etapa, nombre o ID visible. Si la relación depende de configuración, comprueba la estructura y déjala como pendiente con evidencia.</p>";
  panel.innerHTML = `<section class="panel seccion lectura-tecnica">
    <h2>${texto(a.direccion+" · "+a.nombre)}</h2>
    <div class="grid dos revision-evidencia"><article><h3>1. Lee el origen</h3>
    <p class="dato">${texto(a.valor)}</p><p>CSV · línea ${a.linea}${a.grupo ? " · Grupo "+a.grupo : ""}</p>
    <p class="ruta">DIGSI 4 → Ajustes${a.grupo ? " → Grupo "+a.grupo : ""}${a.seccion ? " → "+texto(a.seccion) : ""}</p>
    <p>${a.base ? "Base declarada en el CSV: "+texto(a.base)+"." : "Lee la unidad y la base en el bloque aplicable de DIGSI 4."}</p></article>
    <article><h3>2. Contrasta planos e ingeniería</h3><p>${orientacionRevision(a)}</p>${documentos}</article></div>
    ${automaticas.length ? `<div class="auto-fila"><h3>Comparación automática</h3>${automaticas.map(f=>`<p>${etiquetaEstado(f.estado)} ${texto(f.destino ? f.destino.ruta : f.bloque+" → "+f.ajuste)}:
      esperado <strong>${texto(f.esperado.estado==="calculado" ? String(f.esperado.valor) : "—")}</strong>, observado <strong>${texto(f.destino ? lecturaDestinoRevision(f.destino) : f.motivoDestino || "—")}</strong>${f.esperado.detalle ? ` <small>(${texto(f.esperado.detalle)})</small>` : ""}</p>`).join("")}
      <p class="ayuda-archivos">Es una propuesta calculada con la regla del perfil. El veredicto lo pones tú con la evidencia.</p>
      <div class="acciones"><button type="button" class="btn sec" id="usar-auto-archivos">Copiar esperado y observado al registro</button></div></div>` : ""}
    <details class="tabla-desplegable" open><summary>3. Examina las correspondencias del perfil</summary>${tablaReglas}</details>
    <div class="grid dos"><label class="control">Buscar campo en el TEA-X <input type="search" id="buscar-teax-archivos" placeholder="Nombre, etapa o ID visible"></label>
    <div class="control"><label for="campo-teax-archivos">Campo de destino para inspeccionar</label><select id="campo-teax-archivos"></select></div></div>
    <p class="ayuda-archivos" id="total-destinos-archivos"></p><div class="nota" id="observado-archivos" hidden></div>
    <div class="acciones"><button type="button" class="btn sec" id="usar-destino-archivos" disabled>Copiar campo al registro</button></div>
    </section>
    <section class="panel"><h2>4. Registra tu revisión</h2>
    <p>Confirma la base, unidades, modo y grupo. Registra la conversión si corresponde. Escribe qué evidencia respalda el veredicto y quién debe resolver una diferencia.</p>
    <form id="veredicto-archivos"><div class="grid dos">
    <label class="control">Valor esperado o criterio de ingeniería <input name="esperado"></label>
    <label class="control">Observado y ruta en DIGSI 5 <textarea name="observado" rows="2"></textarea></label>
    <label class="control">Documento, revisión, página o lámina <input name="evidencia"></label>
    <div class="control"><label for="estado-fila-archivos">Veredicto</label><select id="estado-fila-archivos" name="estado">
    <option value="">Sin revisar</option>${estadosRevisionArchivos.map(e=>`<option>${e}</option>`).join("")}</select></div>
    <label class="control">Acción pendiente y responsable <textarea name="accion" rows="2"></textarea></label></div>
    <p id="guardado-archivos" role="status" class="ayuda-archivos"></p></form></section>`;
  const buscar = panel.querySelector("#buscar-teax-archivos");
  const campo = panel.querySelector("#campo-teax-archivos");
  const observado = panel.querySelector("#observado-archivos");
  const copiar = panel.querySelector("#usar-destino-archivos");
  const form = panel.querySelector("#veredicto-archivos");
  if (guardado) for (const [k,v] of Object.entries(guardado)) form.elements[k].value = v;

  function mostrarCampo() {
    const elegido = campo.value === "" ? null : destinos[Number(campo.value)];
    observado.hidden = !elegido;
    copiar.disabled = !elegido;
    if (!elegido) return;
    observado.innerHTML = `<strong>${texto(elegido.ruta)}</strong><p>${texto(lecturaDestinoRevision(elegido))}</p>
      ${elegido.conexion ? '<p>Conexión declarada por el punto de medida: '+texto(elegido.conexion)+'.</p>' : ""}
      ${elegido.oculto ? "<p>Campo marcado como oculto en el TEA-X.</p>" : ""}`;
  }

  function buscarCampos() {
    const termino = normalizarRevision(buscar.value.trim());
    const lista = termino ? destinos.filter(d=>normalizarRevision(d.ruta+" "+d.id+" "+d.tipo).includes(termino)) : proximos;
    campo.innerHTML = `<option value="">Selecciona un campo</option>`+opciones(lista.slice(0,80));
    if (lista.length===1) campo.selectedIndex = 1;
    panel.querySelector("#total-destinos-archivos").textContent = !lista.length ?
      "Sin campos en esta lista. Busca otro término o ID visible en todo el TEA-X." :
      `${lista.length} campos${lista.length>80 ? ". Se muestran los primeros 80. Afina la búsqueda." : "."}`;
    mostrarCampo();
  }

  function registrar() {
    guardarFila(Object.fromEntries(new FormData(form)));
    panel.querySelector("#guardado-archivos").textContent = "Fila guardada en esta pestaña.";
  }

  buscar.oninput = buscarCampos;
  campo.onchange = mostrarCampo;
  copiar.onclick = ()=>{
    const elegido = destinos[Number(campo.value)];
    const valor = elegido.ruta+" · "+lecturaDestinoRevision(elegido)+(elegido.conexion ? " · Punto: "+elegido.conexion : "");
    const observaciones = form.elements.observado;
    if (!observaciones.value.split("\n").includes(valor)) {
      observaciones.value = [observaciones.value,valor].filter(Boolean).join("\n");
    }
    registrar();
  };
  panel.querySelector("#usar-auto-archivos")?.addEventListener("click",()=>{
    form.elements.esperado.value = automaticas.map(f=>f.esperado.estado==="calculado" ? String(f.esperado.valor) : "—").join(" / ");
    form.elements.observado.value = automaticas.map(f=>f.destino ? f.destino.ruta+" · "+lecturaDestinoRevision(f.destino) : f.motivoDestino || "").join("\n");
    if (!form.elements.evidencia.value) form.elements.evidencia.value = "Comparación automática de la Academia";
    registrar();
  });
  form.oninput = registrar;
  form.onsubmit = evento=>evento.preventDefault();
  buscarCampos();
}

function describirReglaRevision(regla) {
  const [tipo] = regla.split("(");
  const explicaciones = {
    directo:"Copia si coinciden unidad, base y semántica",
    kv_a_v:"Multiplica los kV por 1000 para comparar en V",
    min_a_s:"Multiplica los minutos por 60 para comparar en s",
    pct_a_pu:"Divide el porcentaje por 100 si usa la misma base",
    curva_iec:"Contrasta familia IEC y característica de la curva",
    habilitar_finito:"Comprueba disponibilidad, habilitación global y umbral finito",
    umbral_etapa:"Comprueba TC/TP y base de medida de la etapa",
    ciclos_a_s_cent:"Divide los ciclos por la frecuencia nominal y revisa la resolución",
  };
  return explicaciones[tipo] ? explicaciones[tipo]+" ("+regla+")" : regla;
}

function lecturaDestinoRevision(d) {
  return [d.valorMostrado,d.unidad,d.id && "ID "+d.id].filter(Boolean).join(" · ");
}

function columnasAutomaticas(a,porDireccion) {
  const filas = a.grupo && a.grupo!=="A" ? [] : porDireccion.get(claveDireccionRevision(a.clave)) || [];
  if (!filas.length) return [a.grupo && a.grupo!=="A" ? "Grupo no comparado" : "Sin regla en el perfil","",""];
  return [filas.map(f=>estadosAutomaticos[f.estado]).join(" / "),
    filas.map(f=>f.esperado.estado==="calculado" ? String(f.esperado.valor) : "—").join(" / "),
    filas.map(f=>f.destino ? f.destino.ruta+" = "+lecturaDestinoRevision(f.destino) : f.motivoDestino || "").join(" / ")];
}

function exportarRevisionArchivos(entrega) {
  const columnas = ["CSV origen","TEA-X destino","Dirección S4","Grupo S4","Sección S4","Base declarada","Línea CSV","Ajuste","Valor original","Esperado","Observado","Evidencia","Veredicto","Acción y responsable","Estado automático","Esperado automático","Observado automático"];
  const porDireccion = entrega.validacion ? reglasPorDireccion(entrega.validacion) : new Map();
  const filas = entrega.s4.ajustes.map((a,i)=>{
    const r = entrega.registros.get(i) || {};
    return [entrega.csv,entrega.teax,a.direccion,a.grupo,a.seccion,a.base,String(a.linea),a.nombre,a.valor,
      r.esperado,r.observado,r.evidencia,r.estado || "Sin revisar",r.accion,...columnasAutomaticas(a,porDireccion)];
  });
  const celda = valor=>{
    const s = valor || "";
    const texto = /^[\s\uFEFF]*[=+\-@]/.test(s) && !/^-?\d+(?:[.,]\d+)?(?: +[A-Za-z%]+)?$/.test(s) ? "'"+s : s;
    return '"'+texto.replaceAll('"','""')+'"';
  };
  const csv = [columnas,...filas].map(f=>f.map(celda).join(";")).join("\r\n");
  const url = URL.createObjectURL(new Blob(["\uFEFF",csv,"\r\n"],{type:"text/csv;charset=utf-8"}));
  const enlace = document.createElement("a");
  enlace.href = url;
  enlace.download = "validacion-"+(entrega.s4.equipo || "digsi").replace(/[^\w.-]+/g,"_")+".csv";
  enlace.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
}
