"use strict";

// «Probar el equipo homologado»: pasos para probar la configuración en SIPROTEC DigitalTwin y con una maleta
// OMICRON CMC 500. Es una guía de orden y de criterio, no reemplaza los procedimientos de la empresa ni los
// manuales de Siemens y OMICRON. Los checks se guardan en el navegador.

const clavePruebas = "academia-digsi-pruebas-v1";

const etapasPrueba = [
  {id:"antes", titulo:"Antes de probar", quien:"Principiante",
   resumen:"La prueba solo tiene sentido si el archivo que pruebas es el que revisaste.",
   pasos:[
     ["La revisión paso a paso del archivo está terminada y las diferencias están resueltas o anotadas.", "#recorrido"],
     ["El archivo de DIGSI 5 que vas a probar es la misma versión que revisaste (mira fecha y versión del proyecto)."],
     ["Tienes a mano el estudio de protecciones con los valores que se deben comprobar."],
     ["Si el equipo ya está cargado, comparaste en DIGSI 5 los ajustes del equipo (online) con los del proyecto (offline) y no hay diferencias.", null, "d5-comparar"]]},
  {id:"gemelo", titulo:"Prueba en SIPROTEC DigitalTwin (sin riesgo)", quien:"Principiante",
   resumen:"Es una copia virtual del equipo SIPROTEC 5 en la nube de Siemens. Sirve para practicar y para comprobar la configuración antes de tocar el equipo real. Necesita licencia o versión de prueba de Siemens.",
   pasos:[
     ["En DIGSI 5, exporta el equipo como archivo de simulación (SIM) desde el proyecto."],
     ["Entra al DigitalTwin, sube el archivo SIM y arranca el equipo virtual. Comprueba que el modelo y la versión de firmware coinciden con los del equipo real."],
     ["Medidas: aplica corrientes y tensiones nominales con valores estáticos. Las medidas primarias que muestra el equipo deben coincidir con lo esperado; si no, revisa las relaciones de TC y TP."],
     ["Arranques: para cada función activa, sube la corriente justo por debajo y justo por encima del ajuste. Debajo no debe arrancar; encima sí."],
     ["Tiempos: con una corriente clara de falla (por ejemplo 2 veces el ajuste), anota el tiempo de disparo y compáralo con el estudio."],
     ["Diferencial 87T: prueba los puntos de la tabla de más abajo. Si tienes un registro de falla (COMTRADE) del equipo antiguo, reprodúcelo y compara si el nuevo dispara igual."],
     ["Secuencias de prueba: también puedes usar las secuencias de prueba de DIGSI 5 con el equipo virtual.", null, "d5-secuencias"],
     ["Revisa que cada disparo encienda el LED correcto, active la salida correcta y quede en el registro de eventos y de fallas."],
     ["Anota qué NO probaste aquí: el DigitalTwin no prueba cableado, polaridad de los TC, borneras ni el disparo real del interruptor."]]},
  {id:"seguridad", titulo:"Maleta CMC 500: preparación y seguridad", quien:"Supervisor presente",
   resumen:"La maleta inyecta corriente y tensión reales en el relé. Un error puede abrir un interruptor en servicio o dañar un circuito de TC. Un principiante no debe hacer esta parte solo.",
   pasos:[
     ["Hay permiso de trabajo y una persona con experiencia en pruebas de protecciones que supervisa."],
     ["Los circuitos de disparo hacia los interruptores están aislados (bornera de prueba abierta o puentes retirados), o el disparo está autorizado."],
     ["Los secundarios de TC del lado de la instalación están cortocircuitados antes de abrir sus borneras. Un secundario de TC abierto con corriente es peligroso."],
     ["El relé está en modo prueba si el procedimiento lo pide, y quien opera la subestación sabe que se está probando."],
     ["La maleta tiene los canales necesarios: la 87T de dos lados necesita 6 corrientes. Revisa qué módulos trae tu CMC 500."]]},
  {id:"cmc", titulo:"Maleta CMC 500: pruebas con Test Universe", quien:"Supervisor presente",
   resumen:"El orden va de lo simple a lo complejo. Si algo falla, detente y averigua por qué antes de seguir.",
   pasos:[
     ["Crea el objeto de prueba (Test Object) con los datos del equipo. Si es posible, impórtalos de DIGSI 5 como XRIO para no tipearlos."],
     ["Medidas (módulo QuickCMC): inyecta valores nominales por cada lado y compara con lo que muestra el relé, en primario y secundario."],
     ["Sobrecorriente 50/51 y 50N/51N (módulo Overcurrent): arranque de cada etapa y tiempos en varios puntos de la curva."],
     ["Diferencial 87T (módulo Differential o Advanced Differential): umbral, puntos de la característica, bloqueo por 2.º armónico, disparo con falla interna y estabilidad con falla externa. Usa la tabla de abajo."],
     ["Otras funciones activas del equipo (87N, 49, 46…), según el estudio."],
     ["Secuencias completas (módulo State Sequencer): falla, disparo y reposición, como ocurriría en servicio."],
     ["Disparo real al interruptor, solo al final y con autorización: comprueba que abre el interruptor correcto."],
     ["Deja el equipo como estaba: borneras cerradas, modo prueba desactivado, LED y registros revisados."]]},
  {id:"cierre", titulo:"Registro y firma", quien:"Principiante y supervisor",
   resumen:"Una prueba sin registro no cuenta.",
   pasos:[
     ["Guarda el informe de Test Universe y los registros de falla del relé."],
     ["Anota cada resultado fuera de tolerancia y qué se hizo con él."],
     ["El supervisor revisa los resultados y firma."]]}];

function leerPruebas() {
  try { return JSON.parse(localStorage.getItem(clavePruebas)) || {}; } catch { return {}; }
}

function puntos87T() {
  if (typeof leerDiferencial !== "function" || typeof calcularDiferencial !== "function") return "";
  const v = leerDiferencial();
  const d = {}; for (const [k, x] of Object.entries(v)) d[k] = typeof x === "string" && x !== "" && !isNaN(x) ? Number(x) : x;
  const p = calcularDiferencial(d);
  const isn = Number(leerPruebas().isn || 1);
  const f2 = x => x.toFixed(2).replace(".", ",");
  const a1 = p.in1/d.tc1*isn, a2 = p.in2/d.tc2*isn;
  const filas = [0.3, 0.67, 1, 2, 2.5, 3, 5].map(x => {
    const lim = curvaS5(p, x);
    return [`${f2(x)} × IrObj`, f2(lim), `${f2(0.9*lim)} → no dispara`, `${f2(1.1*lim)} → dispara`];
  });
  return `<section class="panel" id="puntos-87t"><h2>Puntos de prueba de la 87T</h2>
    <p>Salen de la página <a href="#diferencial">Calcular la diferencial 7UT</a>, con los datos que dejaste allí: Threshold ${f2(p.umbral)}, Slope 1 ${f2(p.pendiente1)}, Slope 2 ${f2(p.pendiente2)}. Si cambias esos datos, vuelve a esta página.</p>
    <label class="control" style="max-width:280px">Corriente secundaria nominal de los TC
      <select data-isn><option value="1"${isn===1?" selected":""}>1 A</option><option value="5"${isn===5?" selected":""}>5 A</option></select></label>
    <p>1 × IrObj equivale a <strong>${f2(a1)} A</strong> secundarios en el lado 1 y <strong>${f2(a2)} A</strong> en el lado 2.</p>
    ${tablaAcademia(["Estabilización (la mayor corriente)", "Idiff límite (× IrObj)", "Prueba bajo el límite (90 %)", "Prueba sobre el límite (110 %)"], filas)}
    <div class="nota"><p><strong>Ojo con la estabilización.</strong> El 7UT8x estabiliza con la <em>mayor</em> de las corrientes de los lados. En el objeto de prueba de OMICRON elige esa misma definición; si eliges otra (por ejemplo la suma, como en el 7UT6x), los puntos de esta tabla no sirven tal cual.</p>
    <p>Ingresa también el grupo de conexión del transformador (por ejemplo Dyn1) para que la maleta compense el desfase entre lados.</p></div></section>`;
}

function paginaPruebas() {
  const marcas = leerPruebas();
  const total = etapasPrueba.reduce((n, e) => n + e.pasos.length, 0);
  const hechos = etapasPrueba.reduce((n, e) => n + e.pasos.filter((_, i) => marcas[`${e.id}-${i}`]).length, 0);
  main.innerHTML = intro("Practicar", "Probar el equipo homologado",
    "Revisar el archivo muestra que los valores están bien escritos. Probar muestra que el equipo hace lo que debe. Primero en el DigitalTwin, sin riesgo; después con la maleta CMC 500, con un supervisor.") +
    `<section class="panel nota"><p><strong>Quién hace qué.</strong> Con esta guía puedes hacer solo la preparación y la prueba en el DigitalTwin. La prueba con maleta necesita una persona con experiencia presente, y la firma final es de un ingeniero de protecciones.</p>
     <p>Esto ordena el trabajo, pero no reemplaza el procedimiento de pruebas de tu empresa ni los manuales de Siemens y OMICRON.</p>
     <p><strong>Avance:</strong> <span id="avance-pruebas">${hechos} de ${total}</span> pasos marcados.</p></section>` +
    etapasPrueba.map(e => `<section class="panel etapa-prueba"><h2>${e.titulo} <small class="muted">· ${e.quien}</small></h2><p class="muted">${e.resumen}</p>
      ${e.pasos.map(([texto, enlace, ref], i) => {
        const id = `${e.id}-${i}`;
        return `<label class="check"><input type="checkbox" data-prueba="${id}"${marcas[id] ? " checked" : ""}> <span>${texto}${enlace ? ` <a href="${enlace}">Ir</a>` : ""}</span></label>${ref && typeof botonManual === "function" ? `<div class="refs-manual">${botonManual(ref)}</div>` : ""}`;
      }).join("")}</section>`).join("") +
    puntos87T() +
    `<div class="acciones"><button type="button" class="btn sec" id="imprimir-pruebas">Imprimir o guardar en PDF</button>
       <button type="button" class="btn sec" id="limpiar-pruebas">Desmarcar todo</button></div>
    <details class="panel respaldo"><summary>Fuentes</summary><ul>
      <li><a href="https://www.siemens.com/siprotec-digitaltwin" target="_blank" rel="noopener noreferrer">Siemens · SIPROTEC DigitalTwin</a></li>
      <li><a href="https://assets.new.siemens.com/siemens/assets/api/uuid:0b63eb50-bbd4-4506-b59b-59e11bab87cc/03-var2019-siprotec-digitaltwin-kachelriess-revc.pdf" target="_blank" rel="noopener noreferrer">Siemens · presentación DigitalTwin (2019): flujo con archivo SIM</a>. Los pasos pueden haber cambiado en versiones nuevas.</li>
      <li><a href="https://resources.sw.siemens.com/en-US/pro-tips-siprotec-digitaltwin" target="_blank" rel="noopener noreferrer">Siemens · PRO Tips SIPROTEC DigitalTwin</a></li>
      <li><a href="https://www.atecorp.com/getmedia/78e6e5a7-0625-43fe-bf6b-cc143a30fdaa/CMC-500-Technical-Datasheet.pdf?ext=.pdf" target="_blank" rel="noopener noreferrer">OMICRON · CMC 500, datos técnicos</a></li>
      <li>Manual del 7UT8x (C53000-G5040-C016): característica de la diferencial. Ver la página <a href="#diferencial">Calcular la diferencial 7UT</a>.</li></ul></details>`;
  const guardar = cambios => localStorage.setItem(clavePruebas, JSON.stringify({...leerPruebas(), ...cambios}));
  main.querySelectorAll("[data-prueba]").forEach(el => el.addEventListener("change", () => {
    guardar({[el.dataset.prueba]: el.checked});
    const n = main.querySelectorAll("[data-prueba]:checked").length;
    main.querySelector("#avance-pruebas").textContent = `${n} de ${total}`;
  }));
  const isn = main.querySelector("[data-isn]");
  if (isn) isn.addEventListener("change", () => { guardar({isn: isn.value}); paginaPruebas(); });
  main.querySelector("#imprimir-pruebas").onclick = () => window.print();
  main.querySelector("#limpiar-pruebas").onclick = () => { localStorage.removeItem(clavePruebas); paginaPruebas(); };
}
