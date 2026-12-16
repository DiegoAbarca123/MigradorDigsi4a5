"use strict";

// «Revisar un equipo paso a paso»: recorrido guiado y manual para revisar un equipo ya homologado.
// La persona abre DIGSI 4 y DIGSI 5, va a donde le indica cada paso, anota lo que ve y decide. Nada se compara
// solo: la Academia dice dónde mirar, qué significa el parámetro y qué debería ver según lo que anotó.
// Datos de cada paso: recorrido-revision.js (generar_recorrido.py). La sesión se guarda en este navegador.

const claveRecorrido = "academia-digsi-recorrido-v1";

function cargarRecorrido() {
  try { return JSON.parse(localStorage.getItem(claveRecorrido)) || {}; } catch { return {}; }
}
let estadoRecorrido = cargarRecorrido();
function guardarRecorrido() { localStorage.setItem(claveRecorrido,JSON.stringify(estadoRecorrido)); }

const veredictosRecorrido = [
  ["igual","Coincide","Lo que veo en DIGSI 5 es lo que debería ver"],
  ["distinto","Es distinto","Hay que explicarlo o corregirlo"],
  ["noaplica","No aplica","La función no se usa en este equipo (con evidencia)"],
  ["noencuentro","No lo encuentro","Pide ayuda: anota dónde buscaste"],
];

// Qué es cada ajuste de DIGSI 5, en palabras simples. Se busca por el nombre en inglés del TEA-X.
const explicacionesAjuste = [
  [/^Mode$/,"Enciende o apaga esta función o etapa. <strong>On</strong> = funciona y puede disparar; <strong>Off</strong> = apagada; <strong>Test</strong> = prueba. En DIGSI 4 lo mismo se hacía con «Enabled/Disabled», con ON/OFF o poniendo el umbral en ∞."],
  [/^Threshold$|Pickup/,"Es el <strong>umbral de arranque</strong>: el valor a partir del cual la protección «se despierta». Si la magnitud medida (corriente, tensión…) supera este valor, empieza a contar el retardo."],
  [/^Operate delay$|Time delay/,"Es el <strong>retardo de disparo</strong>: cuánto tiempo tiene que durar la falta, por encima del umbral, antes de mandar a abrir el interruptor. 0 s = instantáneo."],
  [/^Dropout ratio$/,"Es la <strong>relación de reposición</strong>: para que la protección «se calme», la magnitud tiene que bajar hasta umbral × este número (por ejemplo 0,95)."],
  [/^Dropout delay$/,"Tiempo que la protección espera antes de reponerse cuando la magnitud vuelve a ser normal."],
  [/Type of character|curve/i,"Es la <strong>forma de la curva</strong> de tiempo inverso: con más corriente, dispara más rápido. IEC normal inversa, muy inversa, extremadamente inversa… tienen que ser la misma curva en los dos equipos."],
  [/^Time dial$/,"Es el <strong>multiplicador de tiempo</strong> (TMS o dial) de la curva inversa: mueve la curva hacia arriba o abajo. Mismo número que en DIGSI 4."],
  [/^Reset$/,"Cómo se repone la curva inversa: al instante o siguiendo una curva de reposición (disco)."],
  [/^Rated primary current$/,"Corriente <strong>primaria</strong> nominal del transformador de corriente (TC): el número grande de la placa, por ejemplo 600 en un TC 600/5 A."],
  [/^Rated secondary current$/,"Corriente <strong>secundaria</strong> nominal del TC: 1 A o 5 A, el número chico de la placa."],
  [/^Rated primary voltage$/,"Tensión <strong>primaria</strong> nominal del transformador de tensión (TP), por ejemplo 6,6 kV. DIGSI 5 la muestra en kV o en V según la vista."],
  [/^Rated secondary voltage$/,"Tensión <strong>secundaria</strong> nominal del TP: normalmente 100, 110 o 120 V entre fases."],
  [/^Rated voltage$/,"Tensión nominal del objeto protegido (lado del transformador, motor, línea)."],
  [/^Rated apparent power$/,"Potencia aparente nominal del transformador (MVA). DIGSI 4 la da en MVA; DIGSI 5 puede mostrarla en MVA o en VA (1 MVA = 1 000 000 VA)."],
  [/^Rated normal current$|Rated current/,"Corriente nominal del objeto protegido (interruptor, motor, lado del transformador)."],
  [/^Neutral point$|Neutr/,"Cómo está el <strong>neutro</strong> (punto estrella): aislado, puesto a tierra o hacia qué lado mira el TC. Cambiar esto invierte direcciones o falsea la tierra."],
  [/^Winding configuration$/,"Tipo de <strong>conexión del devanado</strong> del transformador: estrella (Y), triángulo (D) o zigzag (Z)."],
  [/Vector group|Clock/i,"<strong>Grupo vectorial</strong> del transformador: el desfase entre lados expresado en «horas de reloj» (Dyn11 = 11)."],
  [/CT connection|VT connection/,"Cómo están <strong>cableados</strong> los transformadores de medida al relé (tres fases, fase-fase, con o sin neutro)."],
  [/^Phase$/,"Qué fase (A, B, C / L1, L2, L3) llega por esta entrada de medida."],
  [/^Phase sequence$/,"Sentido de giro de las fases: ABC (L1 L2 L3) o ACB."],
  [/harm/i,"Bloqueo por <strong>armónicos</strong>: evita disparos falsos al energizar el transformador (2.º armónico, inrush) o con sobreexcitación (5.º)."],
  [/^Slope|Intersection|Base point/,"Punto o pendiente de la <strong>característica diferencial</strong>: cuánto se «endurece» la diferencial cuando la corriente que pasa es grande."],
  [/Storage|Fault recording/,"Cuándo se guarda un <strong>registro de falta</strong> (oscilografía): al disparar, al arrancar, siempre…"],
  [/Pre-trigger|Post-trigger|Maximum record/,"Duración del <strong>registro de falta</strong>: cuánto se guarda antes y después del evento."],
  [/Output time/,"Tiempo mínimo que se mantiene la <strong>orden de disparo</strong> al interruptor."],
  [/Unit system/,"Unidades que usa el equipo (sistema internacional, °C)."],
  [/Activat\. of settings group/,"Qué <strong>grupo de parámetros</strong> está activo. DIGSI 4 tiene A, B, C, D; DIGSI 5 numera 1, 2, 3, 4. Se revisa el grupo A contra el grupo 1."],
  [/RTD|Sensor|temperature/i,"Ajuste de las <strong>sondas de temperatura</strong> (RTD / Thermobox) que miden el motor."],
  [/Starting time|start/i,"Ajuste del <strong>arranque del motor</strong>: tiempos y corrientes de arranque permitidos."],
  [/K-factor|Time constant|thermal/i,"Ajuste de la <strong>imagen térmica</strong>: cuánto se calienta el equipo con la corriente y cuánto tarda en enfriarse."],
];

// Qué hace cada función de DIGSI 5, para el encabezado del tema.
const explicacionesTema = [
  [/#aplicacion$/,"Ajustes generales del equipo: grupo de parámetros activo, unidades, hora."],
  [/PowerSystem#grupo/,"Datos de planta: lo que el relé sabe de la red (frecuencia, secuencia de fases)."],
  [/MUCurrent/,"Punto de medida de <strong>corriente</strong>: aquí se declara el TC (relación, conexión, neutro). Si esto está mal, todos los umbrales de corriente están mal."],
  [/MUVoltage/,"Punto de medida de <strong>tensión</strong>: aquí se declara el TP (relación y conexión)."],
  [/TransformerSide/,"Datos de un <strong>lado del transformador</strong> de potencia: tensión, potencia, conexión del devanado y neutro."],
  [/TransformerDiff/,"Protección <strong>diferencial del transformador (87T)</strong>: compara la corriente que entra con la que sale; si no cuadran, hay falta interna."],
  [/Gnd_overcurrent|1ph_overcurrent|_N\b/,"Protección de <strong>sobreintensidad de tierra (50N/51N)</strong>: dispara por fallas a tierra."],
  [/overcurrent/i,"Protección de <strong>sobreintensidad de fases (50/51)</strong>: dispara si la corriente supera un umbral durante un tiempo. «Definite-T» = tiempo definido; «Inverse-T» = curva inversa."],
  [/Overvoltage/,"Protección de <strong>sobretensión (59)</strong>."],
  [/Undervoltage/,"Protección de <strong>subtensión (27)</strong>."],
  [/Freq/,"Protección de <strong>frecuencia (81)</strong>."],
  [/Thermal|TOLP|Overload/,"Protección de <strong>sobrecarga térmica (49)</strong>: imagen del calentamiento del equipo protegido."],
  [/Motor|Start/,"Funciones del <strong>motor</strong>: arranque, rotor bloqueado, rearranques."],
  [/NSP|Unbalance|NegSeq/,"Protección de <strong>desequilibrio / secuencia negativa (46)</strong>."],
  [/Breaker|CB/,"Datos del <strong>interruptor</strong>: tiempos de la orden de disparo y supervisión."],
  [/RECORDER|Recording/,"<strong>Registro de faltas</strong> (oscilografía): qué y cuánto se guarda."],
  [/RTD|Thermobox/,"<strong>Sondas de temperatura</strong> (RTD / Thermobox)."],
];

// Cuadros de DIGSI 4 que están directamente en «Parámetros» (no dentro de un grupo A-D).
const cuadrosGeneralesD4 = /^(Device Configuration|Power System Data 1|Oscillographic Fault Records|Device|Min\/Max Measurement Setup|Demand Measurement Setup|Flx)/;

const pasosIntroRecorrido = [
  {id:"preparar", titulo:"Prepara lo que necesitas",
    texto:`<p>Vas a revisar a mano que el equipo nuevo (SIPROTEC 5, programado con <strong>DIGSI 5</strong>) quedó igual que el antiguo (SIPROTEC 4, programado con <strong>DIGSI 4</strong>). La Academia no decide por ti: te dice dónde mirar, qué significa cada número y qué deberías ver.</p>
      <ol><li>Ten abiertos en el computador <strong>DIGSI 4</strong> con el proyecto del equipo antiguo y <strong>DIGSI 5</strong> con el proyecto del equipo nuevo. Si no tienes DIGSI 4, sirve el <strong>printout PDF de DIGSI 4</strong> (impresión de parámetros).</li>
      <li>Ten a mano el <strong>unifilar</strong> (para las relaciones de TC y TP) y el <strong>estudio de protecciones</strong> (tabla de ajustes).</li>
      <li>Trabaja sobre una <strong>copia</strong> del proyecto de DIGSI 5. En esta revisión no se cambia nada: solo se mira.</li>
      <li>Escribe abajo el TAG del equipo: aparecerá en el informe.</li></ol>`,
    checks:["Tengo DIGSI 4 (o su printout) y DIGSI 5 abiertos","Tengo unifilar y estudio de protecciones","Trabajo sobre una copia del proyecto de DIGSI 5"], refs:[]},
  {id:"abrir-d4", titulo:"Cómo se abre un parámetro en DIGSI 4",
    texto:`<ol><li>Abre <strong>DIGSI Manager</strong> y el proyecto (<em>Archivo → Abrir</em>).</li>
      <li>En el árbol de la izquierda baja hasta la celda; en el panel derecho aparece el equipo (icono SIPROTEC).</li>
      <li>Clic derecho sobre el equipo → <strong>Abrir objeto</strong> (<em>Open Object</em>) → elige <strong>Offline</strong> (trabajar sin conectarse al relé).</li>
      <li>En la ventana del equipo, a la izquierda, haz clic en <strong>Parámetros</strong> (<em>Settings</em>). A la derecha ves los cuadros: <em>Datos de la planta 1</em> (<em>Power System Data 1</em>), <em>Grupo de parámetros A</em> (<em>Setting Group A</em>), <em>Perturbografía</em>…</li>
      <li>Doble clic en un cuadro abre una tabla con tres columnas: <strong>N.º</strong> (la dirección, por ejemplo 1202), <strong>Parámetro</strong> y <strong>Valor</strong>. Las funciones de protección están dentro de <em>Grupo de parámetros A</em>.</li>
      <li>Algunas direcciones terminan en <strong>A</strong> (por ejemplo 0851A): son <strong>parámetros adicionales</strong> y solo se ven si marcas la casilla <em>Mostrar parámetros adicionales</em> (<em>Display additional settings</em>).</li>
      <li>Al cerrar, si pregunta, elige <strong>No guardar</strong>.</li></ol>
      <p>Con el <strong>printout de DIGSI 4</strong>: busca la dirección en la columna <em>N.º</em> de las tablas; el título de la tabla es el cuadro.</p>`,
    checks:["Abrí el equipo en DIGSI 4 en modo Offline (o tengo el printout)","Encontré la tabla N.º / Parámetro / Valor","Sé mostrar los parámetros adicionales (los que terminan en A)"], refs:["d4-grupos","d4-primarios"]},
  {id:"abrir-d5", titulo:"Cómo se abre un parámetro en DIGSI 5",
    texto:`<ol><li>Abre <strong>DIGSI 5</strong> y el proyecto (<em>Proyecto → Abrir</em>).</li>
      <li>En el <strong>árbol del proyecto</strong> (izquierda) despliega el dispositivo y luego <strong>Parámetros</strong> (<em>Settings</em>).</li>
      <li>Ahí están los <strong>grupos de funciones</strong>: <em>Datos de planta</em> (<em>Power system</em>), <em>Lado del transf. 1</em>, <em>Interruptor 1</em>, <em>Registro</em>… Doble clic abre el <strong>editor de parámetros</strong>.</li>
      <li>Dentro del editor bajas por niveles: <strong>función</strong> (por ejemplo <em>50/51 S-int. 3f</em>) → <strong>etapa</strong> (por ejemplo <em>T-def. 1</em> / <em>Definite-T 1</em>) → <strong>ajuste</strong> (por ejemplo <em>Valor umbral</em> / <em>Threshold</em>).</li>
      <li>Cada ajuste tiene un <strong>número</strong>. En los manuales aparece abreviado como <code>_:661:3</code>; en el printout de DIGSI 5, completo, como <code>911.201.661.3</code>. Te sirve para estar seguro de que miras el ajuste correcto.</li>
      <li>Si DIGSI 5 está en inglés, cada paso te muestra también la ruta en inglés.</li></ol>`,
    checks:["Abrí la copia del proyecto en DIGSI 5","Encontré «Parámetros» bajo el dispositivo","Sé bajar de grupo de funciones a función, etapa y ajuste"], refs:["d5-puntos-medida"]},
  {id:"base", titulo:"Mira los dos programas en la misma base (secundarios)",
    texto:`<p>Un umbral de corriente se puede escribir en <strong>primarios</strong> (lo que circula por la red, por ejemplo 600 A) o en <strong>secundarios</strong> (lo que llega al relé, por ejemplo 5 A con un TC 600/5). Son el mismo ajuste en dos escalas.</p>
      <ol><li><strong>DIGSI 4</strong> muestra normalmente secundarios. Si ves amperes muy grandes, está en primarios (se cambia en <em>Opciones</em>).</li>
      <li>En <strong>DIGSI 5</strong>, en el dispositivo abre <strong>Ajustes del equipo</strong> (<em>Device settings</em>) y busca el <strong>modo de edición</strong> (<em>Edit mode</em>): <em>Primario</em>, <em>Secundario</em> o <em>Porcentaje</em>. Pon <strong>Secundario</strong> en la copia: así los números se leen igual que en DIGSI 4.</li>
      <li>Si prefieres primarios, multiplica lo de DIGSI 4 por la relación del TC (o del TP) que anotes en los pasos de puntos de medida.</li></ol>`,
    checks:["DIGSI 4 y DIGSI 5 muestran la misma base (o sé convertir)"], refs:["d5-modo-edicion","d4-primarios"]},
  {id:"grupo", titulo:"Revisa siempre el mismo grupo de parámetros",
    texto:`<p>Los dos equipos pueden guardar varios juegos de ajustes. En DIGSI 4 se llaman <strong>A, B, C y D</strong>; en DIGSI 5, <strong>1, 2, 3, 4</strong>. Este recorrido compara el <strong>grupo A</strong> de DIGSI 4 con el <strong>grupo 1</strong> de DIGSI 5.</p>
      <ol><li>En DIGSI 4, los ajustes de protección están en <em>Parámetros → Grupo de parámetros A</em>.</li>
      <li>En DIGSI 5, el editor muestra una columna por grupo de parámetros cuando hay más de uno: lee la del <strong>grupo 1</strong>.</li>
      <li>Si el equipo antiguo usaba B, C o D, repite el recorrido para cada grupo y anótalo.</li></ol>`,
    checks:["Sé qué grupo de parámetros reviso en cada programa"], refs:["d4-grupos"]},
];

function explicarAjuste(nombre) {
  return explicacionesAjuste.find(([rx])=>rx.test(nombre))?.[1] || "";
}

function explicarTema(tipo) {
  return explicacionesTema.find(([rx])=>rx.test(tipo))?.[1] || "";
}

// Explicación de la regla de comparación del perfil, en palabras.
function explicarRegla(regla, paso) {
  let m = regla.match(/^enum\((.*)\)$/s);
  if (m) {
    const pares = m[1].split("|").map(p=>{ const i = p.indexOf("="); return [p.slice(0,i),p.slice(i+1)]; });
    return `Es una lista de opciones con otro texto en cada programa. Equivalencias:<ul>${pares.map(([a,b])=>`<li>DIGSI 4 «${escaparTexto(a)}» → DIGSI 5 «${escaparTexto(b)}»</li>`).join("")}</ul>`;
  }
  const textos = {
    directo:"Debe ser el <strong>mismo número</strong> en los dos programas (en la misma base y unidad).",
    exacto:"Debe ser exactamente el mismo valor.",
    umbral_etapa:"Debe ser el <strong>mismo número</strong>. Si en DIGSI 4 el umbral es <strong>∞</strong> (o «oo»), la etapa no se usaba: en DIGSI 5 no hay infinito, y la etapa debe estar con <em>Mode = Off</em>.",
    onoff:"ON en DIGSI 4 → <em>On</em> en DIGSI 5; OFF → <em>Off</em>.",
    habilitar_finito:"Este <em>Mode</em> resume varias direcciones de DIGSI 4: si la función estaba disponible y habilitada y su umbral <strong>no</strong> es ∞, en DIGSI 5 debe ser <em>On</em>; si alguna dice no disponible/deshabilitada o el umbral es ∞, debe ser <em>Off</em>.",
    habilitar:"Si en DIGSI 4 la función está habilitada, en DIGSI 5 <em>Mode = On</em>; si no, <em>Off</em>.",
    habilitar_inversa_iec:"Si DIGSI 4 usa curva inversa IEC (y la etapa está habilitada), en DIGSI 5 la etapa <em>Inverse-T</em> debe estar <em>On</em>; si no, <em>Off</em>.",
    habilitar_subfrecuencia:"Si en DIGSI 4 la etapa de frecuencia está habilitada y es de subfrecuencia, en DIGSI 5 <em>Mode = On</em>.",
    habilitar_sobrefrecuencia:"Si en DIGSI 4 la etapa de frecuencia está habilitada y es de sobrefrecuencia, en DIGSI 5 <em>Mode = On</em>.",
    solo_off:"Solo se revisa si en DIGSI 4 está en OFF: entonces en DIGSI 5 debe estar <em>Off</em>. Si estaba ON, compruébalo con el estudio.",
    solo_inactivo:"Si en DIGSI 4 el valor es ∞, en DIGSI 5 la etapa debe estar <em>Off</em>.",
    finito:"Si en DIGSI 4 el valor es ∞, en DIGSI 5 <em>Off</em>; si es un número, <em>On</em>.",
    inf_max:"Mismo número; si en DIGSI 4 es ∞, en DIGSI 5 se pone el máximo permitido.",
    inf_si:"Si en DIGSI 4 el valor es ∞, en DIGSI 5 «yes»; si es un número, «no».",
    kv_a_v:"DIGSI 4 da kV y el archivo de DIGSI 5 guarda V: <strong>kV × 1000 = V</strong>. En pantalla DIGSI 5 suele mostrar kV: entonces debe ser el mismo número.",
    mva_a_va:"DIGSI 4 da MVA; DIGSI 5 puede mostrar MVA (mismo número) o VA (× 1 000 000).",
    pct_a_pu:"DIGSI 4 da %; DIGSI 5 puede pedir por unidad: <strong>% ÷ 100</strong> (por ejemplo 15 % = 0,15).",
    min_a_s:"DIGSI 4 da minutos; DIGSI 5 segundos: <strong>min × 60</strong>.",
    ciclos_a_s_cent:"DIGSI 4 da períodos (ciclos de red); DIGSI 5 segundos: a 50 Hz, <strong>1 período = 0,02 s</strong>.",
    curva_iec:"El tipo de curva IEC debe ser el mismo (normal inversa, muy inversa, extremadamente inversa…).",
    grupo_unico:"Si DIGSI 4 no usa cambio de grupos, DIGSI 5 debe tener activo el grupo de parámetros 1.",
    celsius_si:"Si DIGSI 4 usa grados Celsius, DIGSI 5 usa el sistema de unidades SI.",
    enum_rtd_mode:"Si en DIGSI 4 la sonda está «Not connected», en DIGSI 5 su <em>Mode</em> debe ser <em>Off</em>; si está conectada, <em>On</em>.",
    ambas_deshabilitadas:"Si las dos direcciones de DIGSI 4 están deshabilitadas, en DIGSI 5 <em>Off</em>.",
    demanda_periodo:"Período de los valores medios: el mismo intervalo en los dos programas.",
    demanda_actualizacion:"Actualización de los valores medios: el mismo intervalo en los dos programas.",
  };
  const base = textos[regla.replace(/\(.*$/s,"")] || "Compara el valor con el criterio del estudio y anótalo.";
  const unidad = paso.destinos[0]?.unidad;
  const extra = ["A","V"].includes(unidad) && /directo|umbral|inf_max/.test(regla) && !/^Rated/.test(paso.ajuste)
    ? ` <br><span class="muted">Es un valor de ${unidad==="A" ? "corriente" : "tensión"}: compáralo en la misma base (paso «Mira los dos programas en la misma base»).</span>` : "";
  return base+extra;
}

// Lo que debería verse en DIGSI 5 según lo que la persona anotó en DIGSI 4 (no lee ningún archivo).
function esperadoRecorrido(paso, valores4) {
  if (!valores4.length || valores4.some(v=>!String(v || "").trim()) || typeof aplicarReglaValidacion!=="function") return "";
  try {
    const traducir = v=>{
      let [n,u] = normalizarValorS4(String(v));
      if (Object.hasOwn(aliasRevisionS4.valor || {},n)) n = aliasRevisionS4.valor[n];
      return n==="oo" ? "∞" : n;
    };
    const valor = valores4.map(traducir).join(" | ");
    const r = aplicarReglaValidacion(paso.regla,valor);
    if (r===null || r===undefined || r==="") return /umbral_etapa|solo_inactivo|finito/.test(paso.regla) && /∞/.test(valor)
      ? "la etapa en Off (DIGSI 4 tenía ∞)" : "";
    if (r==="MAX") return "el máximo permitido";
    const coma = x=>String(x).replace(/^(-?\d+)\.(\d+)$/,"$1,$2");
    const original = coma(valores4.map(traducir).join(" | "));
    if (paso.regla==="kv_a_v") return `${original} kV (si DIGSI 5 lo muestra en V: ${coma(r)} V)`;
    if (paso.regla==="mva_a_va") return `${original} MVA (si DIGSI 5 lo muestra en VA: ${coma(r)} VA)`;
    return coma(r);
  } catch { return ""; }
}

function textoEsperado(paso, valores4) {
  const e = esperadoRecorrido(paso,valores4);
  if (e) return `Con lo que anotaste en DIGSI 4, en DIGSI 5 deberías ver: <strong>${escaparTexto(e)}</strong>`;
  if (valores4.length && valores4.every(v=>String(v || "").trim()) && /^enum/.test(paso.regla))
    return "Ese texto no está en la tabla de equivalencias de arriba. Revisa que lo copiaste igual que en DIGSI 4 (en inglés o en español) o compáralo a mano con la lista.";
  return "Anota el valor de DIGSI 4 y aquí verás qué debería mostrar DIGSI 5.";
}

function pasosRecorrido(perfil) {
  const datos = recorridoRevision[perfil];
  const lista = pasosIntroRecorrido.map(p=>({...p,tipo:"guia",tema:"Antes de empezar"}));
  datos.temas.forEach((t,it)=>t.pasos.forEach((p,ip)=>lista.push({...p,tipo:"param",tema:t.tituloEs || t.titulo,temaEn:t.titulo,tipoTema:t.tipo,
    id:`${it}.${ip}.${p.direcciones.map(d=>d.dir).join("+")}.${p.ajuste}`,primeroDelTema:ip===0,totalTema:t.pasos.length,nTema:ip+1})));
  if (typeof pasosEquivalencias==="function") lista.push(...pasosEquivalencias(perfil));
  for (const e of etapasValidacion.filter(e=>["senales","digsi5"].includes(e.id)))
    lista.push({id:"cierre-"+e.id,tipo:"guia",tema:"Para terminar",titulo:e.titulo,texto:`<p><strong>Para qué sirve:</strong> ${e.objetivo}</p><ol>${e.pasos.map(p=>`<li>${p}</li>`).join("")}</ol>`,checks:e.checklist,refs:e.refs});
  lista.push({id:"informe",tipo:"informe",tema:"Para terminar",titulo:"Resumen, informe y firmas"});
  return lista;
}

function respuestaRecorrido(id) {
  estadoRecorrido.respuestas ||= {};
  return estadoRecorrido.respuestas[id] ||= {};
}

function hecho(p) {
  const r = estadoRecorrido.respuestas?.[p.id];
  if (!r) return false;
  if (p.tipo==="param") return !!r.veredicto;
  if (p.tipo==="guia") return (p.checks || []).every((_,k)=>r.checks?.[k]);
  return false;
}

function revisarPasoAPaso() {
  estadoRecorrido = cargarRecorrido();
  const opciones = Object.entries(recorridoRevision).map(([k,v])=>`<option value="${k}" ${estadoRecorrido.perfil===k ? "selected" : ""}>${escaparTexto(v.nombre)}</option>`).join("");
  main.innerHTML = intro("Procedimiento guiado","Revisar un equipo paso a paso",
    "Te lleva parámetro por parámetro: dónde abrirlo en DIGSI 4, dónde está en DIGSI 5, qué significa y qué deberías ver. Tú miras, anotas y decides; la Academia no compara archivos por ti.") +
    `<section class="panel recorrido-inicio"><div class="grid dos">
      <label class="control">Equipo antiguo → equipo nuevo <select id="perfil-recorrido"><option value="">Elige el par de equipos…</option>${opciones}</select></label>
      <label class="control">TAG del equipo que revisas <input id="tag-recorrido" value="${escaparTexto(estadoRecorrido.tag || "")}" placeholder="por ejemplo 7XX-TF-001"></label></div>
      <p class="ayuda-archivos">Todo lo que anotes se guarda en este navegador. Para empezar de cero con otro equipo, usa «Borrar lo anotado». ¿Prefieres que la Academia compare los archivos sola? Está en <a href="#mis-archivos">Comparación automática</a> (opcional).</p>
      <div class="acciones"><button type="button" class="btn sec" id="borrar-recorrido">Borrar lo anotado</button></div></section>
    <div class="recorrido" id="recorrido"></div>`;
  const sel = main.querySelector("#perfil-recorrido");
  sel.onchange = ()=>{ estadoRecorrido.perfil = sel.value; estadoRecorrido.paso = 0; guardarRecorrido(); pintarRecorrido(); };
  const tag = main.querySelector("#tag-recorrido");
  tag.oninput = ()=>{ estadoRecorrido.tag = tag.value; guardarRecorrido(); };
  main.querySelector("#borrar-recorrido").onclick = ()=>{
    if (!confirm("¿Borrar todo lo anotado en este recorrido? No se puede deshacer.")) return;
    estadoRecorrido = {perfil:estadoRecorrido.perfil}; guardarRecorrido(); revisarPasoAPaso();
  };
  pintarRecorrido();
}

function pintarRecorrido() {
  const cont = main.querySelector("#recorrido");
  if (!estadoRecorrido.perfil || !recorridoRevision[estadoRecorrido.perfil]) {
    cont.innerHTML = `<section class="panel nota"><p>Elige arriba el par de equipos para ver el recorrido. Si tu equipo no está en la lista, el recorrido no sabe todavía dónde está cada parámetro: usa la <a href="#manual">guía general</a>.</p></section>`;
    return;
  }
  const pasos = pasosRecorrido(estadoRecorrido.perfil);
  const i = Math.min(Math.max(estadoRecorrido.paso || 0,0),pasos.length-1);
  const temas = [];
  pasos.forEach((p,k)=>{ const t = temas.at(-1); if (t && t.nombre===p.tema) t.pasos.push(k); else temas.push({nombre:p.tema,pasos:[k]}); });
  const hechos = pasos.filter(hecho).length;
  cont.innerHTML = `<nav class="recorrido-indice panel" aria-label="Temas del recorrido">
      <p class="etiqueta">Avance ${hechos} / ${pasos.length}</p><div class="barra-avance"><span style="width:${Math.round(100*hechos/pasos.length)}%"></span></div>
      <ol>${temas.map(t=>{ const n = t.pasos.filter(k=>hecho(pasos[k])).length;
        return `<li><button type="button" data-ir="${t.pasos[0]}" ${t.pasos.includes(i) ? 'aria-current="step"' : ""}><span>${escaparTexto(t.nombre)}</span><small>${n}/${t.pasos.length}</small></button></li>`; }).join("")}</ol></nav>
    <div class="recorrido-paso" id="recorrido-paso"></div>`;
  cont.querySelectorAll("[data-ir]").forEach(b=>b.onclick = ()=>irPaso(Number(b.dataset.ir)));
  const p = pasos[i];
  const zona = cont.querySelector("#recorrido-paso");
  const cabecera = `<span class="etiqueta">Paso ${i+1} de ${pasos.length} · ${escaparTexto(p.tema)}</span>`;
  const navegar = `<div class="acciones"><button type="button" class="btn sec" data-mover="-1" ${i===0 ? "disabled" : ""}>← Anterior</button>
    <button type="button" class="btn" data-mover="1" ${i===pasos.length-1 ? "disabled" : ""}>Siguiente →</button></div>`;
  if (p.tipo==="guia") zona.innerHTML = pasoGuia(p,cabecera)+navegar;
  else if (p.tipo==="param") zona.innerHTML = pasoParametro(p,cabecera)+navegar;
  else zona.innerHTML = pasoInforme(pasos,cabecera)+navegar;
  zona.querySelectorAll("[data-mover]").forEach(b=>b.onclick = ()=>irPaso(i+Number(b.dataset.mover)));
  conectarPaso(p,zona);
}

function irPaso(i) {
  estadoRecorrido.paso = i; guardarRecorrido(); pintarRecorrido();
  main.querySelector("#recorrido-paso h2")?.focus();
}

function ejemploRecorrido() {
  const pasos = recorridoRevision[estadoRecorrido.perfil].temas.flatMap(t=>t.pasos);
  return pasos.find(p=>p.ajuste==="Threshold" && p.destinos[0]?.id) || pasos.find(p=>p.destinos[0]?.id);
}

function pasoGuia(p,cabecera) {
  const r = respuestaRecorrido(p.id);
  const ej = ["abrir-d4","abrir-d5"].includes(p.id) ? ejemploRecorrido() : null;
  const esquema = !ej ? "" : p.id==="abrir-d4"
    ? `<h3>Así se ve (ejemplo: dirección ${escaparTexto(ej.direcciones[0].dir)})</h3>${esquemaD4(ej.direcciones[0],"",estadoRecorrido.perfil)}`
    : `<h3>Así se ve (ejemplo: ${escaparTexto((ej.destinos[0].rutaEs?.length ? ej.destinos[0].rutaEs : ej.destinos[0].ruta).at(-1))})</h3>${esquemaD5(ej.destinos[0],ej,"",estadoRecorrido.perfil)}`;
  return `<section class="panel"><span>${cabecera}</span><h2 tabindex="-1">${escaparTexto(p.titulo)}</h2>${p.texto}${esquema}
    ${p.refs?.length ? `<h3>Dónde está en el manual</h3>${botonesManual(p.refs)}` : ""}</section>
    ${p.checks?.length ? `<section class="panel"><h3>Antes de seguir, comprueba</h3>${p.checks.map((c,k)=>`<label class="check"><input type="checkbox" data-check="${k}" ${r.checks?.[k] ? "checked" : ""}> <span>${escaparTexto(c)}</span></label>`).join("")}
      <label class="control">Notas <textarea rows="2" data-campo="nota">${escaparTexto(r.nota || "")}</textarea></label></section>` : ""}`;
}

function rutaD5Html(d) {
  const es = d.rutaEs?.length ? d.rutaEs : null;
  const migas = (es || d.ruta).map(x=>`<span>${escaparTexto(x)}</span>`).join("<i>→</i>");
  return `<div class="ruta-digsi"><span>Parámetros</span><i>→</i>${migas}</div>
    ${es ? `<p class="muted">En inglés: Settings → ${d.ruta.map(escaparTexto).join(" → ")}</p>` : `<p class="muted">Nombres en inglés (como en el TEA-X). Si tu DIGSI 5 está en español, el texto cambia pero el orden y el número son los mismos.</p>`}`;
}

function numeroCorto(id) {
  const partes = id.split(".");
  return partes.length>=2 ? `_:${partes.at(-2)}:${partes.at(-1)}` : id;
}

// ---- Visuales: página del manual con la zona marcada y esquema de cada pantalla ----

// Registra la referencia al manual de un ajuste para que la abra el visor (visor-manual.js).
function refManualRecorrido(r, pie, ancla) {
  if (!r || !r.c || typeof referenciasManual==="undefined" || !manualesOficiales[r.m]) return "";
  const id = `rec-${r.m}-${r.p}-${r.c[1]}`;
  referenciasManual[id] ||= {manual:r.m,pagina:r.p,caja:r.c,pie,ancla};
  return id;
}

function botonManualRecorrido(r, pie, ancla, texto) {
  const id = refManualRecorrido(r,pie,ancla);
  return id ? botonManual(id,texto) : "";
}

// Otras filas del mismo cuadro o etapa, para que el esquema se parezca a lo que se ve en pantalla.
function vecinosRecorrido(perfil, filtro, clave, cuantos=2) {
  const todos = [];
  for (const t of recorridoRevision[perfil].temas) for (const p of t.pasos) todos.push(...filtro(p));
  const unicos = [...new Map(todos.map(x=>[x.clave,x])).values()].sort((a,b)=>a.orden<b.orden ? -1 : a.orden>b.orden ? 1 : 0);
  const i = unicos.findIndex(x=>x.clave===clave);
  if (i<0) return {antes:[],despues:[]};
  return {antes:unicos.slice(Math.max(0,i-cuantos),i),despues:unicos.slice(i+1,i+1+cuantos)};
}

function esquemaD4(d, valor, perfil) {
  const general = d.seccion && cuadrosGeneralesD4.test(d.seccion);
  const cuadro = d.seccionEs || d.seccion || "Cuadro de la función";
  const v = vecinosRecorrido(perfil,p=>p.direcciones.filter(x=>x.seccion===d.seccion).map(x=>({clave:x.dir,orden:x.dir.padStart(6,"0"),dir:x.dir,nombre:x.nombre})),d.dir);
  const fila = (x,marcada)=>`<tr${marcada ? ' class="marcado"' : ""}><td>${escaparTexto(x.dir)}</td><td>${escaparTexto(x.nombre || "")}</td><td>${marcada ? escaparTexto(valor || "¿?") : "…"}</td></tr>`;
  const cuadros = general ? [cuadro,"Grupo de parámetros A","Perturbografía"] : ["Datos de la planta 1","Grupo de parámetros A","Perturbografía"];
  return `<figure class="esquema" aria-label="Esquema de DIGSI 4: dónde está la dirección ${escaparTexto(d.dir)}">
    <div class="esq-ventana"><div class="esq-barra">DIGSI 4 · equipo (Offline)</div><div class="esq-cuerpo">
      <ul class="esq-arbol"><li>Online / Offline</li><li class="marcado"><b>①</b> Parámetros</li><li>Anunciaciones</li><li>Valores de medida</li></ul>
      <ul class="esq-lista">${[...new Set(cuadros)].map(c=>`<li${(general ? c===cuadro : c==="Grupo de parámetros A") ? ' class="marcado"' : ""}>${(general ? c===cuadro : c==="Grupo de parámetros A") ? "<b>②</b> " : ""}${escaparTexto(c)}</li>`).join("")}</ul></div></div>
    ${general ? "" : `<div class="esq-ventana"><div class="esq-barra">Grupo de parámetros A</div><div class="esq-cuerpo"><ul class="esq-lista ancho"><li>…</li><li class="marcado"><b>③</b> ${escaparTexto(cuadro)}</li><li>…</li></ul></div></div>`}
    <div class="esq-ventana"><div class="esq-barra">${escaparTexto(cuadro)}</div><div class="esq-cuerpo columna">
      <table class="esq-tabla"><thead><tr><th>N.º</th><th>Parámetro</th><th>Valor</th></tr></thead><tbody>
      ${v.antes.map(x=>fila(x,false)).join("")}${fila({dir:d.dir,nombre:d.nombre},true)}${v.despues.map(x=>fila(x,false)).join("")}</tbody></table>
      <p class="esq-check${d.adicional ? " marcado" : ""}">${d.adicional ? "☑" : "☐"} Mostrar parámetros adicionales</p></div></div>
    <figcaption>Esquema, no es una captura: los números ①②③ marcan dónde hacer clic. La fila resaltada es la dirección ${escaparTexto(d.dir)}.</figcaption></figure>`;
}

function esquemaD5(dest, paso, valor, perfil) {
  const ruta = dest.rutaEs?.length ? dest.rutaEs : dest.ruta;
  const grupo = ruta[0], medio = ruta.slice(1,-1), nombre = ruta.at(-1);
  const otrosGrupos = [...new Set(recorridoRevision[perfil].temas.map(t=>{
    const p = t.pasos[0]?.destinos[0]; return p ? (p.rutaEs?.length ? p.rutaEs[0] : p.ruta[0]) : ""; }).filter(Boolean))].filter(g=>g!==grupo).slice(0,3);
  const prefijo = dest.id.split(".").slice(0,-1).join(".");
  const v = vecinosRecorrido(perfil,p=>p.destinos.filter(x=>x.id && x.id.split(".").slice(0,-1).join(".")===prefijo)
    .map(x=>({clave:x.id,orden:x.id.split(".").at(-1).padStart(5,"0"),nombre:(x.rutaEs?.length ? x.rutaEs : x.ruta).at(-1),id:x.id})),dest.id);
  const fila = (x,marcada)=>`<tr${marcada ? ' class="marcado"' : ""}><td>${escaparTexto(x.nombre)}</td><td>${marcada ? escaparTexto(valor || "¿?") : "…"}</td><td><code>${escaparTexto(numeroCorto(x.id || ""))}</code></td></tr>`;
  return `<figure class="esquema" aria-label="Esquema de DIGSI 5: dónde está ${escaparTexto(nombre)}">
    <div class="esq-ventana ancha"><div class="esq-barra">DIGSI 5 · proyecto</div><div class="esq-cuerpo">
      <ul class="esq-arbol"><li>Proyecto</li><li class="nivel1">Equipo (dispositivo)</li><li class="nivel2 marcado"><b>①</b> Parámetros</li>
        ${[grupo,...otrosGrupos].sort().map(g=>`<li class="nivel3${g===grupo ? " marcado" : ""}">${g===grupo ? "<b>②</b> " : ""}${escaparTexto(g)}</li>`).join("")}</ul>
      <div class="esq-editor"><p class="esq-migas"><b>③</b> ${medio.map(escaparTexto).join(" › ") || escaparTexto(grupo)}</p>
        <table class="esq-tabla"><thead><tr><th>Ajuste</th><th>Valor</th><th>N.º</th></tr></thead><tbody>
        ${v.antes.map(x=>fila(x,false)).join("")}${fila({nombre,id:dest.id},true)}${v.despues.map(x=>fila(x,false)).join("")}</tbody></table></div></div></div>
    <figcaption>Esquema, no es una captura: ① abre «Parámetros» en el árbol, ② doble clic en el grupo de funciones, ③ despliega la función y la etapa. La fila resaltada es el ajuste a revisar.</figcaption></figure>`;
}

function pasoParametro(p,cabecera) {
  const r = respuestaRecorrido(p.id);
  const v4 = r.v4 || [];
  const d0 = p.destinos[0];
  const nombreEs = d0?.rutaEs?.at(-1);
  const titulo = nombreEs ? `${nombreEs} <span class="muted">(${escaparTexto(p.ajuste)})</span>` : escaparTexto(p.ajuste);
  const etapa = p.bloque && !["General"].includes(p.bloque) ? ` · ${escaparTexto(d0?.rutaEs?.at(-2) || p.bloque)}` : "";
  const tema = p.primeroDelTema && explicarTema(p.tipoTema) ? `<p class="objetivo"><strong>Esta función:</strong> ${explicarTema(p.tipoTema)}</p>` : "";
  const que = explicarAjuste(p.ajuste);
  const instancias = p.destinos.some(d=>/\b(side|Lado|lado|Meas\.point|Punto Med|Interruptor|Circuit breaker)\b.*\d/.test(d.ruta.join(" ")+" "+(d.rutaEs || []).join(" ")));
  return `<section class="panel"><span>${cabecera} · ${p.nTema} de ${p.totalTema}</span>
    <h2 tabindex="-1">${titulo}${etapa}</h2>${tema}
    ${que ? `<p><strong>Qué es:</strong> ${que}</p>` : ""}
    ${p.notas ? `<p class="nota-perfil"><strong>Ojo:</strong> ${escaparTexto(p.notas)}</p>` : ""}
    ${p.destinos.some(d=>/\.11041\.(3|10[0-3])$/.test(d.id || "")) ? `<p class="nota-perfil"><strong>Este valor no se copia de DIGSI 4:</strong> el 7UT8x estabiliza la diferencial de otra forma. Calcula el valor que corresponde en <a href="#diferencial">Calcular la diferencial 7UT</a> y compara contra ese.</p>` : ""}</section>
  <div class="grid dos recorrido-lados">
    <section class="panel lado-d4"><h3>1 · En DIGSI 4 (equipo antiguo)</h3>
      ${p.direcciones.map((d,k)=>`<div class="direccion-d4">
        <p>Abre <strong>Parámetros</strong> → ${d.seccion && cuadrosGeneralesD4.test(d.seccion) ? "" : "<strong>Grupo de parámetros A</strong> → "}<strong>${escaparTexto(d.seccionEs || d.seccion || "el cuadro de esta función")}</strong>${d.seccionEs && d.seccionEs!==d.seccion ? ` <span class="muted">(${escaparTexto(d.seccion)})</span>` : ""}.</p>
        <p>Busca la dirección <strong class="dir">${escaparTexto(d.dir)}</strong>${d.nombre ? ` «${escaparTexto(d.nombre)}»` : ""}${d.unidad ? ` <span class="muted">(${escaparTexto(d.unidad)})</span>` : ""}.
          ${d.adicional ? `<br><span class="muted">Termina en A: marca «Mostrar parámetros adicionales».</span>` : ""}</p>
        <label class="control">Valor que ves en DIGSI 4 <input data-v4="${k}" value="${escaparTexto(v4[k] || "")}" placeholder="tal como aparece"></label>
        ${botonManualRecorrido(d.manual,`Dirección ${d.dir} en el manual del equipo antiguo: qué hace y qué rango admite.`,d.dir,`Ver ${d.dir} en el manual`)}</div>`).join("")}
      <p class="muted">En el printout de DIGSI 4: busca ${p.direcciones.map(d=>d.dir).join(", ")} en la columna N.º.</p></section>
    <section class="panel lado-d5"><h3>2 · En DIGSI 5 (equipo nuevo)</h3>
      ${p.destinos.map((d,k)=>`<div class="destino-d5">
        ${rutaD5Html(d)}
        ${d.id ? `<p>Número del ajuste: <code>${escaparTexto(d.id)}</code> <span class="muted">(en el manual, ${escaparTexto(numeroCorto(d.id))})</span></p>` : `<p class="muted">El equipo de referencia no tiene este ajuste: búscalo por el nombre.</p>`}
        ${d.opciones?.length ? `<p class="muted">Opciones posibles: ${d.opciones.map(escaparTexto).join(" · ")}</p>` : d.min!=="" ? `<p class="muted">Rango ${escaparTexto(d.min)} a ${escaparTexto(d.max)}${d.unidad ? " "+escaparTexto(d.unidad) : ""}, paso ${escaparTexto(d.paso)}.</p>` : ""}
        ${d.oculto ? `<p class="muted">Este ajuste puede no verse hasta que la función o etapa esté activa.</p>` : ""}
        <label class="control">Valor que ves en DIGSI 5 <input data-v5="${k}" value="${escaparTexto((r.v5 || [])[k] || "")}" placeholder="tal como aparece"></label>
        ${botonManualRecorrido(d.manual,`${p.bloque}: ${p.ajuste} en el manual del equipo nuevo${d.manual?.tipo==="notas" ? " (explicación del ajuste)" : " (tabla de ajustes: rango y valor por defecto)"}.`,d.id ? numeroCorto(d.id) : p.ajuste,"Ver este ajuste en el manual")}</div>`).join("")}
      ${instancias ? `<p class="muted">Si tu equipo tiene la función en otro lado, punto de medida o interruptor (por ejemplo «Lado 1» en vez de «Lado 2»), búscala allí: lo que importa es la función y el ajuste.</p>` : ""}</section>
  </div>
  <details class="panel esquema-desplegable" open><summary>Así se ve en pantalla (esquema de dónde hacer clic)</summary>
    <div class="grid dos esquemas-paso"><div><h4>DIGSI 4</h4>${p.direcciones.map((d,k)=>esquemaD4(d,v4[k],estadoRecorrido.perfil)).join("")}</div>
    <div><h4>DIGSI 5</h4>${p.destinos.filter(d=>d.id).map((d,k)=>esquemaD5(d,p,(r.v5 || [])[k],estadoRecorrido.perfil)).join("") || '<p class="muted">El equipo de referencia no tiene este ajuste.</p>'}</div></div></details>
  <section class="panel"><h3>3 · Compara</h3><p>${explicarRegla(p.regla,p)}</p>
    <p class="esperado-recorrido" aria-live="polite">${textoEsperado(p,v4)}</p>
    <fieldset class="veredicto-recorrido"><legend>¿Qué encontraste?</legend>
      ${veredictosRecorrido.map(([v,t,ayuda])=>`<label class="check"><input type="radio" name="veredicto-${escaparTexto(p.id)}" value="${v}" ${r.veredicto===v ? "checked" : ""}> <span><strong>${t}</strong> <span class="muted">${ayuda}</span></span></label>`).join("")}</fieldset>
    <label class="control">Nota (obligatoria si es distinto o no aplica) <textarea rows="2" data-campo="nota">${escaparTexto(r.nota || "")}</textarea></label></section>`;
}

function filasInforme(pasos) {
  return pasos.filter(p=>p.tipo==="param").map(p=>{
    const r = estadoRecorrido.respuestas?.[p.id] || {};
    return {p,r,veredicto:veredictosRecorrido.find(v=>v[0]===r.veredicto)?.[1] || "Sin revisar"};
  });
}

function pasoInforme(pasos,cabecera) {
  const filas = filasInforme(pasos);
  const cuenta = {};
  filas.forEach(f=>cuenta[f.veredicto]=(cuenta[f.veredicto]||0)+1);
  const pendientes = filas.filter(f=>["Es distinto","No lo encuentro","Sin revisar"].includes(f.veredicto));
  const r = respuestaRecorrido("informe");
  return `<section class="panel"><span>${cabecera}</span><h2 tabindex="-1">Resumen, informe y firmas</h2>
    <p>${Object.entries(cuenta).map(([k,n])=>`<strong>${n}</strong> ${escaparTexto(k.toLowerCase())}`).join(" · ")}</p>
    ${pendientes.length ? `<h3>Pendientes (${pendientes.length})</h3>${tablaAcademia(["Tema","Parámetro","DIGSI 4","DIGSI 5","Estado","Nota"],pendientes.slice(0,300).map(({p,r,veredicto})=>[
      escaparTexto(p.tema),`${escaparTexto(p.direcciones.map(d=>d.dir).join("/"))} · ${escaparTexto(p.destinos[0]?.rutaEs?.at(-1) || p.ajuste)}`,
      escaparTexto((r.v4 || []).join(" | ")),escaparTexto((r.v5 || []).join(" | ")),escaparTexto(veredicto),escaparTexto(r.nota || "")]))}` : "<p>No quedan pendientes.</p>"}
    <div class="grid dos"><label class="control">Revisó <input data-campo="revisor" value="${escaparTexto(r.revisor || "")}"></label>
      <label class="control">Verificó (otra persona) <input data-campo="verificador" value="${escaparTexto(r.verificador || "")}"></label></div>
    <label class="control">Conclusión <textarea rows="3" data-campo="nota">${escaparTexto(r.nota || "")}</textarea></label>
    <div class="acciones"><button type="button" class="btn" id="csv-recorrido">Descargar todo (CSV)</button><button type="button" class="btn sec" id="imprimir-recorrido">Informe imprimible</button></div></section>`;
}

function csvRecorrido(pasos) {
  const q = v=>`"${String(v ?? "").replace(/"/g,'""')}"`;
  const filas = [["Tema","Direcciones DIGSI 4","Parámetro DIGSI 4","Ruta DIGSI 5","Número DIGSI 5","Valor DIGSI 4","Valor DIGSI 5","Resultado","Nota"]];
  for (const {p,r,veredicto} of filasInforme(pasos))
    filas.push([p.tema,p.direcciones.map(d=>d.dir).join("/"),p.direcciones.map(d=>d.nombre).join(" / "),
      (p.destinos[0]?.rutaEs?.length ? p.destinos[0].rutaEs : p.destinos[0]?.ruta || []).join(" > "),p.destinos.map(d=>d.id).join(" / "),
      (r.v4 || []).join(" | "),(r.v5 || []).join(" | "),veredicto,r.nota || ""]);
  return "﻿"+filas.map(f=>f.map(q).join(";")).join("\r\n");
}

function conectarPaso(p,zona) {
  const r = respuestaRecorrido(p.id);
  const guardar = ()=>{ guardarRecorrido(); };
  zona.querySelectorAll("[data-check]").forEach(c=>c.onchange = ()=>{ (r.checks ||= {})[c.dataset.check] = c.checked; guardar(); refrescarIndice(); });
  zona.querySelectorAll("[data-campo]").forEach(c=>c.oninput = ()=>{ r[c.dataset.campo] = c.value; guardar(); });
  zona.querySelectorAll("[data-v4]").forEach(c=>c.oninput = ()=>{
    (r.v4 ||= [])[Number(c.dataset.v4)] = c.value; guardar();
    zona.querySelector(".esperado-recorrido").innerHTML = textoEsperado(p,r.v4);
  });
  zona.querySelectorAll("[data-v5]").forEach(c=>c.oninput = ()=>{ (r.v5 ||= [])[Number(c.dataset.v5)] = c.value; guardar(); });
  zona.querySelectorAll('input[type="radio"]').forEach(c=>c.onchange = ()=>{ r.veredicto = c.value; guardar(); refrescarIndice(); });
  const pasos = ()=>pasosRecorrido(estadoRecorrido.perfil);
  zona.querySelector("#csv-recorrido")?.addEventListener("click",()=>{
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([csvRecorrido(pasos())],{type:"text/csv"}));
    a.download = `revision-${(estadoRecorrido.tag || "equipo").replace(/[^\w.-]+/g,"_")}.csv`; a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  });
  zona.querySelector("#imprimir-recorrido")?.addEventListener("click",()=>imprimirRecorrido(pasos()));
}

function refrescarIndice() {
  const pasos = pasosRecorrido(estadoRecorrido.perfil);
  const hechos = pasos.filter(hecho).length;
  const indice = main.querySelector(".recorrido-indice");
  if (!indice) return;
  indice.querySelector(".etiqueta").textContent = `Avance ${hechos} / ${pasos.length}`;
  indice.querySelector(".barra-avance span").style.width = Math.round(100*hechos/pasos.length)+"%";
  const temas = [];
  pasos.forEach((p,k)=>{ const t = temas.at(-1); if (t && t.nombre===p.tema) t.pasos.push(k); else temas.push({nombre:p.tema,pasos:[k]}); });
  indice.querySelectorAll("li small").forEach((s,k)=>{ const t = temas[k]; s.textContent = `${t.pasos.filter(j=>hecho(pasos[j])).length}/${t.pasos.length}`; });
}

function imprimirRecorrido(pasos) {
  const filas = filasInforme(pasos);
  const r = estadoRecorrido.respuestas?.informe || {};
  const w = window.open("","_blank");
  if (!w) { alert("El navegador bloqueó la ventana del informe. Permite ventanas emergentes para esta página."); return; }
  const fila = ({p,r,veredicto})=>`<tr><td>${escaparTexto(p.tema)}</td><td>${escaparTexto(p.direcciones.map(d=>d.dir).join("/"))}</td><td>${escaparTexto(p.destinos[0]?.rutaEs?.at(-1) || p.ajuste)}</td><td>${escaparTexto((r.v4 || []).join(" | "))}</td><td>${escaparTexto((r.v5 || []).join(" | "))}</td><td>${escaparTexto(veredicto)}</td><td>${escaparTexto(r.nota || "")}</td></tr>`;
  w.document.write(`<!doctype html><html lang="es"><meta charset="utf-8"><title>Revisión ${escaparTexto(estadoRecorrido.tag || "")}</title>
    <style>body{font:12px system-ui,sans-serif;margin:24px}table{border-collapse:collapse;width:100%}td,th{border:1px solid #999;padding:3px 5px;text-align:left;vertical-align:top}h1{font-size:18px}</style>
    <h1>Revisión paso a paso · ${escaparTexto(estadoRecorrido.tag || "sin TAG")}</h1>
    <p>${escaparTexto(recorridoRevision[estadoRecorrido.perfil].nombre)} · ${new Date().toLocaleDateString("es")}</p>
    <p>Revisó: ${escaparTexto(r.revisor || "—")} · Verificó: ${escaparTexto(r.verificador || "—")}</p><p>Conclusión: ${escaparTexto(r.nota || "—")}</p>
    <table><thead><tr><th>Tema</th><th>DIGSI 4</th><th>Ajuste DIGSI 5</th><th>Valor DIGSI 4</th><th>Valor DIGSI 5</th><th>Resultado</th><th>Nota</th></tr></thead><tbody>${filas.map(fila).join("")}</tbody></table>`);
  w.document.close(); w.print();
}
