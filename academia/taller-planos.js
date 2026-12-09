"use strict";

const laminas721 = [
  ["78080-8-E-01", "Disposición", "Ubica la partida en el tablero y contrasta el TAG del equipo."],
  ["78080-8-E-02", "Unifilar", "Identifica la partida, el relé y las relaciones nominales de TC y TP."],
  ["78080-8-E-04", "Trifilar", "Sigue las fases y los circuitos de medida de la partida."],
  ["78080-8-E-08", "Control típico", "Distingue el CPT, las entradas de tensión y los circuitos de disparo y partida."],
  ["78080-8-E-09", "Diagrama de contactos", "Contrasta los bornes del relé, las señales de mando y la conexión de las cajas RTD."]
];

const lecturas721 = [
  ["E-01 · Disposición", "742-MV-001, partida 721-PP-012-M, bomba de 1790 kW y partidor FVNR de 800 A.", "La disposición localiza el equipo en el tablero. FVNR identifica un arranque directo sin inversión."],
  ["E-02 · Unifilar", "Relé 742-SP-004. TC1/2/3 de 600/5 A, TC4 toroidal de 50/5 A y TP1/2 de 3,3/0,1 kV.", "Anota por separado las relaciones y sus unidades. 0,1 kV equivale a 100 V."],
  ["E-04 · Trifilar", "Tres fases y un circuito toroidal separado.", "Sigue cada fase y su par secundario. El toroidal de tierra tiene una relación propia."],
  ["E-08 · Control típico", "CPT 3300/110 V CA y entradas de medida con conexiones externas a R14/R15/R16.", "El CPT alimenta el mando. R17/R18 se comprueban buscando continuidad y referencias entre hojas. La conexión dibujada corresponde a dos tensiones fase-fase."],
  ["E-08/E-09 · Salidas", "BO1 F6–F7, contacto NC del disparo. BO2 F8–F9, contacto NA para la orden de partida por pulso.", "La primera abre el circuito de mando de M según el típico. En la segunda, la salida está en paralelo con P2. Sigue la lógica y la asignación real antes de cerrar cada señal."],
  ["E-08/E-09 · Entradas", "BI1 F14/F15 desde M6–M7 (M cerrado). BI2 F15/F16 desde M8–M9 (M abierto). BI3 F17/F18 desde S1 13–14 (partidor listo).", "La orden de salida y la confirmación de estado son señales separadas. X2 aparece como regleta para reservas en E-09."],
  ["E-09 · Temperatura", "Dos cajas 7XV5662 para RTD con comunicación RS-485 hacia el relé.", "Sigue cada sensor hasta su caja, luego hasta el canal lógico y cualquier alarma o disparo. Una ruta Trip RTD en BO1 acredita la asignación de esa señal. Comprueba por separado qué la activa en CFC."]
];

const pasosPlano721 = [
  {
    titulo: "Identifica la partida", hoja: "E-01 y E-02", pista: "Sigue la derivación hasta la carga. Distingue el TAG de la bomba del TAG del relé.",
    nodos: [["742-MV-001", "Centro de control de motores", "Identifica el tablero que contiene varias partidas."],
      ["721-PP-012-M", "Bomba · 1790 kW", "Este es el TAG de la partida que se va a estudiar."],
      ["742-SP-004", "Relé SIPROTEC 4", "Este es el identificador del relé asociado en el unifilar."]],
    evidencia: 1, pregunta: "¿Qué par corresponde a esta migración?",
    opciones: ["Tablero 742-MV-001 y cualquier relé", "Partida 721-PP-012-M y relé 742-SP-004", "Relé 742-SP-004 y una bomba sin identificar"], correcta: 1,
    razon: "Verifica la partida y el relé antes de comparar planos, exportaciones y ajustes. La potencia ayuda a identificar la carga.",
    registro: ["Identidad", "E-01 / E-02 · 721-PP-012-M y 742-SP-004", "Confirmar ambos en las fuentes S4 y S5 de la revisión aplicable."]
  },
  {
    titulo: "Sigue la corriente", hoja: "E-02 y E-04", pista: "Busca los TC y separa la corriente de fase de la corriente de tierra.",
    nodos: [["TC 1 / 2 / 3", "TC de fase · 600/5 A", "Los tres TC alimentan medidas de fase. 600 A es el nominal primario y 5 A el nominal secundario."],
      ["TC 4", "Toroidal · 50/5 A", "El toroidal entrega la señal de tierra mediante su propio circuito de medida."],
      ["M3", "Contactor · 800 A", "800 A identifica la capacidad del contactor en el plano. Busca las relaciones impresas junto a los TC."]],
    evidencia: 1, pregunta: "¿Qué relaciones anotarías y dónde las revisarías en S5?",
    opciones: ["800/5 A en todos los canales", "600/5 A de fase y 50/5 A del toroidal en sus puntos de medida correspondientes", "50/5 A para los tres TC de fase"], correcta: 1,
    razon: "En el CSV S4 revisa 0204/0205 para fases y 0217/0218 para tierra. En DIGSI 5, busca ambos puntos de medida en Datos de red (Power system) y comprueba qué función recibe cada señal.",
    registro: ["Relaciones de TC", "E-02 / E-04 · fases 600/5 A, toroidal 50/5 A", "Contrastar S4 0204/0205 y 0217/0218. Revisar los puntos S5 de fase y tierra por separado."]
  },
  {
    titulo: "Distingue los dos transformadores", hoja: "E-02, E-08 y E-09", pista: "Un transformador lleva tensión de medida al relé. El otro alimenta el mando.",
    nodos: [["TP1 / TP2", "Medida · 3,3/0,1 kV", "0,1 kV son 100 V. Esta es la relación rotulada para los TP de medida en E-02."],
      ["CPT", "Control · 3300/110 V CA", "El CPT del esquema típico alimenta el circuito de control. Su relación describe ese servicio."],
      ["R14–R18", "Entradas de tensión del relé", "E-08 y E-09 muestran conexiones externas en R14, R15 y R16. No se ve una conexión externa en R17 o R18 en esas láminas. Comprueba las referencias entre hojas y la revisión aplicable."]],
    evidencia: 0, pregunta: "El respaldo S4 tiene 110 V. ¿Qué dejas registrado?",
    opciones: ["TP 100 V en E-02 y 110 V en S4. Verificar revisión, placa y conexión antes de resolver el ajuste", "TP y CPT coinciden porque ambos están en el mismo tablero", "Cambiar el ajuste a 100 V y darlo por aprobado"], correcta: 0,
    razon: "La evidencia del plano y la configuración deben quedar trazadas por separado. El tipo de punto de medida, los bornes y la magnitud usada por la protección también se deben comprobar.",
    registro: ["TP de medida", "E-02 · TP 100 V secundarios. S4 · 110 V configurados (0203). E-08 · CPT de control 110 V", "Discrepancia abierta. Confirmar placa, revisión, cableado y tipo de punto de medida."]
  },
  {
    titulo: "Separa orden y confirmación", hoja: "E-08 y E-09", pista: "Distingue el contacto que sale del relé del contacto auxiliar que informa posición.",
    nodos: [["F6–F7", "Contacto de disparo", "En el esquema típico, este contacto de salida está en el circuito de control de partida."],
      ["F8–F9", "Orden de partida", "La nota del típico indica que esta orden se usa como pulso. Verifica la aplicabilidad de la lámina a la partida concreta."],
      ["M6–M7", "Estado del contactor M", "Contacto auxiliar que informa estado del contactor de vuelta al relé. Se revisa como entrada binaria."]],
    evidencia: 0, pregunta: "¿Cómo comprobarías el destino de F6–F7 en DIGSI 5?",
    opciones: ["Buscar cualquier entrada binaria libre", "Verificar la señal de disparo, su salida binaria y el circuito de mando de la partida", "Usar la posición del contactor como prueba de la salida"], correcta: 1,
    razon: "Sigue la señal en la matriz y en el esquema de mando. El plano típico orienta la lectura. Confirma la asignación específica y el comportamiento con la documentación y el ensayo aplicables.",
    registro: ["Orden de disparo", "E-08 / E-09 · F6–F7 en el típico", "Contrastar salida, lógica y circuito aplicables. Cierre funcional pendiente de ensayo."]
  }
];

function tarjetaTallerPlanos() {
  return `<article class="card"><span class="etiqueta">Taller · 721-PP-012-M</span><h3>Del plano al ajuste</h3><p>Ubica una partida, sigue sus medidas y documenta una discrepancia real.</p><a href="#planos">Abrir taller →</a></article>`;
}

function tallerPlanos() {
  const id = "planos-721-012";
  estado.planos ??= [];
  let actual = pasosPlano721.findIndex((_, i) => !estado.planos.includes(i));
  if (actual === -1) actual = 0;
  main.innerHTML = intro("Taller guiado · Motor 721-PP-012-M", "Del plano al ajuste", "Practica con cuatro lecturas del proyecto, desde el unifilar hasta la señal de disparo.") +
    accesosSeccion([["lecturas-721","Lecturas de planos"],["resultado-721","Pendientes y combinaciones"],["inventario","Buscar un ajuste"]]) + `
    <div id="pasos-plano" class="subnav pasos-plano" aria-label="Pasos del taller"></div>
    <div id="ejercicio-plano"></div>
    <section class="panel seccion" id="registro-planos"><h2>Registro de evidencias</h2><p>Al completar cada paso se agrega una fila con la lámina, la lectura y la acción de revisión.</p><div id="filas-planos"></div><div class="acciones"><button class="btn sec" type="button" id="exportar-planos">Descargar registro</button></div></section>
    <section class="panel"><h2>Cómo seguir un circuito entre láminas</h2>
      <ol><li>Lee el cajetín, la revisión y el título. Localiza el TAG en la disposición y en el unifilar. Las hojas de control típico requieren comprobar que apliquen a esa partida.</li>
      <li>Ubica el origen y el destino. Parte del TC, TP, contacto o sensor y anota el conductor, la regleta y el borne. Usa las referencias de continuación para saltar de una hoja a otra.</li>
      <li>Usa la leyenda para distinguir un empalme de un cruce de líneas y un contacto de una bobina. NA y NC describen el estado normal de referencia del contacto. Registra qué condición cambia su estado.</li>
      <li>Relaciona el circuito con la aplicación. Una medida llega a un punto de medida y una función lo consume. Una señal binaria llega a una entrada o sale por una salida. La matriz muestra la asignación lógica.</li></ol></section>
    <section class="panel lectura-tecnica" id="lecturas-721"><h2>Lecturas del proyecto y su destino</h2>${tablaAcademia(["Lámina y circuito","Qué se leyó","Cómo se usa"],lecturas721)}
      <div class="nota"><strong>Discrepancia abierta del TP.</strong> E-02 indica 100 V secundarios y DIGSI 4 conserva 110 V en 0203. El CPT de control también indica 110 V en E-08. En el ejercicio se conserva el ajuste S4 y se registra la diferencia. Para cerrarla se comprueban la revisión, la placa del TP, los bornes y la conexión efectiva del punto de medida.</div></section>
    <section class="panel lectura-tecnica" id="resultado-721"><h2>Resultado de la migración del 721-PP-012-M</h2>
      <p>La revisión del 26 de octubre de 2026 registra <strong>223 de 246 ajustes de origen con escritura aplicada (90,7 %)</strong>. Sirve para medir el traspaso de parámetros. La revisión de bornes, rutas, CFC y comportamiento se hace aparte.</p>
      <p>De los 23 sin escritura directa, 6 se consideran compatibles por estructura con alcance limitado, 4 tienen indicios parciales y 13 siguen sin equivalencia demostrada. Una etapa apagada en S4 puede estar representada por la ausencia de su función en S5. Comprueba la variante y la lógica que puedan desempeñar ese papel.</p>
      <p>Hay 27 escrituras que combinan dos o más ajustes S4. Por ejemplo, 0112 y 1211 determinan la curva de fase. 0113, 1301 y 1304 gobiernan el modo de la primera etapa de tierra. Cada ajuste puede participar también en otras escrituras.</p>
      <details class="tabla-desplegable"><summary>Revisar los 23 pendientes, uno por uno</summary>${tablaAcademia(["Dirección S4","Parámetro","Valor original","Evaluación","Evidencia","Qué falta comprobar"],revisionMotor012.pendientes.map(f=>f.map(escaparTexto)))}</details>
      <details class="tabla-desplegable"><summary>Ver las 27 combinaciones aplicadas</summary>${tablaAcademia(["Direcciones S4","Valores de origen","Destino S5","Valor escrito","Regla"],revisionMotor012.combinaciones.map(f=>f.map(escaparTexto)))}</details></section>
    ${inventarioCaso("motor012")}
    <section class="panel"><h2>Láminas de referencia</h2><p>Las lecturas del taller están incluidas arriba. Si tienes las láminas originales, puedes abrir tus copias locales en otra pestaña para practicar la búsqueda de bornes y referencias en el dibujo completo.</p>
      <div class="tabla"><table><thead><tr><th>Lámina</th><th>Qué buscar</th></tr></thead><tbody>${laminas721.map(([codigo,titulo,uso])=>`<tr><th scope="row">${codigo}<br><small>${titulo}</small></th><td>${uso}</td></tr>`).join("")}</tbody></table></div>
      <label class="control seleccionar-planos">Seleccionar láminas PDF <input type="file" id="pdf-planos" accept="application/pdf,.pdf" multiple></label><ul id="pdf-enlaces"></ul>
      <div class="acciones"><a class="btn sec" href="#ruta/medida">Repasar medidas y escalas</a><a class="btn sec" href="#revisar-entrega">Revisar la entrega del 721-PP-012-M</a></div></section>`;

  function registros() {
    return pasosPlano721.filter((_, i) => estado.planos.includes(i)).map(p => p.registro);
  }

  function actualizarRegistro() {
    const filas = registros();
    document.querySelector("#filas-planos").innerHTML = filas.length ? `<div class="tabla"><table><thead><tr><th>Tema</th><th>Evidencia</th><th>Acción</th></tr></thead><tbody>${filas.map(f=>`<tr>${f.map(x=>`<td>${x}</td>`).join("")}</tr>`).join("")}</tbody></table></div>` : '<p class="muted">Completa el primer paso para iniciar el registro.</p>';
    document.querySelector("#exportar-planos").disabled = filas.length === 0;
  }

  function actualizarPasos() {
    const nav = document.querySelector("#pasos-plano");
    nav.innerHTML = pasosPlano721.map((p,i)=>`<button type="button" class="btn sec" data-paso="${i}" ${i===actual?'aria-current="step"':''}>${estado.planos.includes(i) ? "✓ " : ""}${i+1}. ${p.titulo}</button>`).join("");
    nav.querySelectorAll("button").forEach(b=>b.onclick=()=>mostrar(Number(b.dataset.paso),true));
  }

  function mostrar(indice, enfocar = false) {
    actual = indice;
    const p = pasosPlano721[actual];
    actualizarPasos();
    document.querySelector("#ejercicio-plano").innerHTML = `<div class="plano-taller"><section class="plano panel" aria-label="Esquema didáctico">
      <span>LÁMINAS ${p.hoja} · RECONSTRUCCIÓN DIDÁCTICA</span><h2 id="paso-plano-titulo" tabindex="-1">${p.titulo}</h2><p>${p.pista}</p>
      <div class="nodos-plano">${p.nodos.map(([tag,nombre],i)=>`<button type="button" data-nodo="${i}" aria-pressed="false"><strong>${tag}</strong><small>${nombre}</small></button>`).join("")}</div>
      <div class="lectura-plano" role="status">Selecciona un elemento del esquema para leer qué representa.</div></section>
      <form class="panel" id="pregunta-plano"><span class="etiqueta">PASO ${actual+1} DE ${pasosPlano721.length}</span><h2 id="pregunta-plano-titulo">${p.pregunta}</h2>
      <div class="opciones" role="radiogroup" aria-labelledby="pregunta-plano-titulo">${p.opciones.map((o,i)=>`<label><input type="radio" name="decision-plano" value="${i}" required>${o}</label>`).join("")}</div>
      <div class="acciones"><button type="submit" class="btn">Comprobar lectura</button><button type="button" class="btn sec" id="seguir-plano" hidden>${actual+1 < pasosPlano721.length ? "Siguiente paso →" : "Ver registro ↓"}</button></div>
      <div class="respuesta" id="respuesta-plano" role="status" hidden></div></form></div>`;
    let vista = false;
    const nodos = main.querySelectorAll("[data-nodo]");
    nodos.forEach(b=>b.onclick=()=>{
      const i = Number(b.dataset.nodo);
      vista ||= i === p.evidencia;
      nodos.forEach(n=>n.setAttribute("aria-pressed",String(n===b)));
      document.querySelector(".lectura-plano").textContent = p.nodos[i][2];
    });
    const seguir = document.querySelector("#seguir-plano");
    seguir.onclick = () => actual+1 < pasosPlano721.length ? mostrar(actual+1,true) : document.querySelector("#exportar-planos").focus();
    document.querySelector("#pregunta-plano").onsubmit = evento => {
      evento.preventDefault();
      const elegida = new FormData(evento.currentTarget).get("decision-plano");
      if (elegida === null) return;
      const correcta = vista && Number(elegida) === p.correcta;
      const respuesta = document.querySelector("#respuesta-plano");
      respuesta.hidden = false;
      respuesta.classList.toggle("ok",correcta);
      respuesta.textContent = !vista ? "Antes de cerrar la lectura, localiza en el esquema el elemento que respalda tu respuesta." : correcta ? p.razon : "Revisa las etiquetas del esquema e inténtalo otra vez.";
      seguir.hidden = !correcta;
      if (correcta) {
        if (!estado.planos.includes(actual)) estado.planos.push(actual);
        if (registros().length === pasosPlano721.length && !estado.completados.includes(id)) estado.completados.push(id);
        guardar();
        actualizarPasos();
        actualizarRegistro();
      }
    };
    if (enfocar) document.querySelector("#paso-plano-titulo").focus();
  }

  document.querySelector("#exportar-planos").onclick = () => {
    const lineas = ["Academia DIGSI · 721-PP-012-M · Registro de práctica", ...registros().map(f=>f.join("\n"))];
    const url = URL.createObjectURL(new Blob([lineas.join("\n\n")],{type:"text/plain;charset=utf-8"}));
    const a = document.createElement("a");
    a.href = url;
    a.download = "lectura-planos-721-PP-012-M.txt";
    a.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  };

  let urls = [];
  function liberar() { urls.forEach(url=>URL.revokeObjectURL(url)); urls = []; }
  window.addEventListener("hashchange", liberar, {once:true});
  document.querySelector("#pdf-planos").onchange = e => {
    liberar();
    const lista = document.querySelector("#pdf-enlaces");
    lista.replaceChildren();
    for (const archivo of e.target.files) {
      if (!/\.pdf$/i.test(archivo.name)) continue;
      const url = URL.createObjectURL(archivo);
      urls.push(url);
      const item = document.createElement("li");
      const enlace = document.createElement("a");
      enlace.href = url;
      enlace.target = "_blank";
      enlace.rel = "noopener";
      enlace.textContent = archivo.name;
      item.append(enlace);
      lista.append(item);
    }
  };
  mostrar(actual);
  actualizarRegistro();
  enlazarInventario("motor012");
}
