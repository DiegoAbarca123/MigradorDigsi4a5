"use strict";

// Calcula la característica de la diferencial 87T de SIPROTEC 5 (7UT8x) según las notas de ajuste del manual,
// y la compara con la de SIPROTEC 4 (7UT6x) llevada a los mismos ejes.
// SIPROTEC 4 estabiliza con la SUMA de corrientes (el doble de la corriente pasante); SIPROTEC 5 con la MAYOR.

const claveDiferencial = "academia-digsi-diferencial-v1";
const ejemploDiferencial = {S:10, U1:66, U2:13.8, tc1:100, tc2:500, rango:10, tap:"no", motivo03:false, motores:false,
  thr4:0.2, s14:0.25, bp14:0, s24:0.5, bp24:2.5, thr5:"", i15:"", s15:"", i25:"", s25:"",
  isn:1, e1:5, e2:5, alf:20, uk:8, ifalla:"", fsens:2, equipo:"", calcula:"", revisa:""};
const claveOrigenDiferencial = claveDiferencial + "-origen";

// Dónde está cada dato. Las direcciones de DIGSI 4 son las del 7UT6x (manual C53000-G1176-C230, §2.1.4 y §2.2).
const fuentesDatoDiferencial = {
  S:["0312 SN SIDE 1", "Datos de planta 1 (Power System Data 1) → Objeto protegido", "Placa del transformador"],
  U1:["0311 UN-PRI SIDE 1", "Datos de planta 1 → Objeto protegido", "Transf. lado 1 → General → Rated voltage"],
  U2:["0321 UN-PRI SIDE 2", "Datos de planta 1 → Objeto protegido", "Transf. lado 2 → General → Rated voltage"],
  tc1:["0512 IN-PRI CT M1", "Datos de planta 1 → Datos de TC", "Punto de medida I-3ph del lado 1 → Rated primary current"],
  tc2:["0522 IN-PRI CT M2", "Datos de planta 1 → Datos de TC", "Punto de medida I-3ph del lado 2 → Rated primary current"],
  isn:["0513 IN-SEC CT M1", "Datos de planta 1 → Datos de TC", "Punto de medida I-3ph → Rated secondary current"],
  thr4:["1221 I-DIFF>", "Grupo A → Protección diferencial", ""],
  s14:["1241A SLOPE 1", "Grupo A → Protección diferencial (con «Mostrar parámetros adicionales»)", ""],
  bp14:["1242A BASE POINT 1", "Grupo A → Protección diferencial (parámetros adicionales)", ""],
  s24:["1243A SLOPE 2", "Grupo A → Protección diferencial (parámetros adicionales)", ""],
  bp24:["1244A BASE POINT 2", "Grupo A → Protección diferencial (parámetros adicionales)", ""],
  thr5:["", "", "Transf. Dif. → 87T → I-DIFF → Threshold (_:11041:3)"],
  i15:["", "", "Transf. Dif. → 87T → I-DIFF → Intersection 1 Irest (_:11041:101)"],
  s15:["", "", "Transf. Dif. → 87T → I-DIFF → Slope 1 (_:11041:100)"],
  i25:["", "", "Transf. Dif. → 87T → I-DIFF → Intersection 2 Irest (_:11041:103)"],
  s25:["", "", "Transf. Dif. → 87T → I-DIFF → Slope 2 (_:11041:102)"]};

const direccionesDiferencialS4 = {"311":"U1","321":"U2","312":"S","512":"tc1","522":"tc2","513":"isn",
  "1221":"thr4","1241A":"s14","1242A":"bp14","1243A":"s24","1244A":"bp24"};
const idsDiferencialS5 = {"3":"thr5","100":"s15","101":"i15","102":"s25","103":"i25"};

function numeroDeTexto(texto) {
  const m = String(texto ?? "").match(/-?\d+(?:[.,]\d+)?/);
  return m ? Number(m[0].replace(",", ".")) : NaN;
}

// s4: lo que devuelve leerCsvRevision o leerPrintoutS4Revision. Toma el grupo A (o los datos sin grupo).
function valoresDiferencialS4(s4) {
  const valores = {}, origen = {};
  for (const a of s4.ajustes) {
    const dir = String(a.direccion || "").toUpperCase().replace(/^0+(?=\d)/, "");
    const campo = direccionesDiferencialS4[dir];
    if (!campo || (a.grupo && a.grupo !== "A") || campo in valores) continue;
    const n = numeroDeTexto(a.valor);
    if (!Number.isFinite(n)) continue;
    valores[campo] = n;
    origen[campo] = `DIGSI 4, dirección ${a.direccion}: «${a.valor}»`;
  }
  return {valores, origen};
}

// s5: lo que devuelve leerTeaxRevision o leerPrintoutS5Revision. Busca el bloque I-DIFF (11041) de la 87T.
function valoresDiferencialS5(s5) {
  const valores = {}, origen = {};
  for (const a of s5.ajustes) {
    const m = String(a.id || "").match(/(?:^|[.:_])11041[.:](3|10[0-3])$/);
    const campo = m && idsDiferencialS5[m[1]];
    if (!campo || campo in valores) continue;
    const n = numeroDeTexto(a.valor);
    if (!Number.isFinite(n)) continue;
    valores[campo] = n;
    origen[campo] = `DIGSI 5, ${a.id}: «${a.valor}»`;
  }
  return {valores, origen};
}

// Busca la menor corriente de falla interna alimentada por un solo lado que dispara: I ≥ curva(I).
function minimoInterno(curva) {
  for (let i = 1; i <= 20000; i++) { const x = i/1000; if (x >= curva(x)) return x; }
  return Infinity;
}

// Comprobaciones objetivas de la curva propuesta, para justificar que es aceptable aunque no coincida con la de DIGSI 4.
// 1) Estabilidad: ante una falla externa, la corriente diferencial falsa es como mucho (error TC 1 + error TC 2 + cambiador) × I pasante.
//    La curva debe quedar sobre ella con factor 1,2 (el mismo factor que usa el manual para la pendiente) hasta la falla externa máxima.
// 2) Saturación: si la falla externa máxima supera el ALF de un TC, la estabilidad depende de la detección de saturación del 7UT8x.
// 3) Sensibilidad: menor falla interna (alimentada por un lado) que dispara; y, si hay dato del estudio, el margen respecto de ella.
function verificarDiferencial(d, p) {
  const n = x => Number(x) || 0;
  const errorTotal = (n(d.e1) + n(d.e2))/100 + p.k;
  const xmax = n(d.uk) > 0 ? 100/n(d.uk) : 8;
  let peor = {x:0, margen:Infinity};
  for (let i = 1; i <= 800; i++) {
    const x = xmax*i/800, falsa = errorTotal*x;
    const margen = falsa > 0 ? curvaS5(p, x)/falsa : Infinity;
    if (margen < peor.margen) peor = {x, margen};
  }
  const veces1 = d.tc1 > 0 ? xmax*p.in1/d.tc1 : NaN, veces2 = d.tc2 > 0 ? xmax*p.in2/d.tc2 : NaN;
  const alf = n(d.alf) || 20;
  const min5 = minimoInterno(x=>curvaS5(p, x));
  const min4 = minimoInterno(x=>curvaS4(d, x/2));   // 7UT6x: con un solo lado, estabilización (suma) = I
  let menos = null;
  for (let i = 1; i <= 800; i++) {
    const x = 8*i/800;
    if (curvaS5(p, x) < curvaS4(d, x) - 1e-9) menos = menos ? {desde:menos.desde, hasta:x} : {desde:x, hasta:x};
  }
  const xFalla = n(d.ifalla) > 0 ? n(d.ifalla)/p.in1 : null;
  return {errorTotal, xmax, peor, estable: peor.margen >= 1.2, veces1, veces2, alf,
    satura: veces1 > alf || veces2 > alf, min5, min4, menos,
    xFalla, margenSens: xFalla ? xFalla/min5 : null, sensible: xFalla ? xFalla/min5 >= (n(d.fsens) || 2) : null};
}


const redondear = x => Math.round(x*1000)/1000;

// d: datos del formulario (números). Devuelve los ajustes propuestos y de dónde sale cada uno.
function calcularDiferencial(d) {
  const nominal = U => d.S*1e6/(Math.sqrt(3)*U*1e3);
  const in1 = nominal(d.U1), in2 = nominal(d.U2);
  const k = d.tap==="no" ? d.rango/100 : 0;
  const base = d.motivo03 ? 0.3 : 0.2;
  const inter1 = 0.67, inter2 = 2.5;
  const umbral = Math.round((base + k*inter1)*100)/100;
  const pendiente1 = Math.max(0.3, Math.round(2*1.2*k*100)/100);
  const pendiente2 = redondear(Math.max(0.7, 2*pendiente1));
  return {in1, in2, rel1:d.tc1/in1, rel2:d.tc2/in2, k, base, umbral, inter1, pendiente1, inter2, pendiente2};
}

// Corriente diferencial de disparo para una corriente pasante x (en I/IrObj), en los ejes de SIPROTEC 5.
function curvaS5(p, x) {
  if (x <= p.inter1) return p.umbral;
  if (x <= p.inter2) return p.umbral + p.pendiente1*(x-p.inter1);
  return p.umbral + p.pendiente1*(p.inter2-p.inter1) + p.pendiente2*(x-p.inter2);
}

// SIPROTEC 4: Idiff = máx(I-DIFF>, pendiente·(Iestab − punto base)), con Iestab = suma = 2·x.
function curvaS4(d, x) {
  return Math.max(d.thr4, d.s14*(2*x-d.bp14), d.s24*(2*x-d.bp24));
}

function graficoDiferencial(curvas) {
  const W=640, H=340, m={l:48,r:14,t:14,b:40}, xmax=8, ymax=6;
  const X = x=>m.l+(W-m.l-m.r)*x/xmax, Y = y=>H-m.b-(H-m.t-m.b)*Math.min(y,ymax)/ymax;
  const ejes = [...Array(xmax+1).keys()].map(i=>`<line x1="${X(i)}" y1="${Y(0)}" x2="${X(i)}" y2="${Y(ymax)}" class="rejilla"/><text x="${X(i)}" y="${H-m.b+16}" text-anchor="middle">${i}</text>`).join("")
    + [...Array(ymax+1).keys()].map(i=>`<line x1="${X(0)}" y1="${Y(i)}" x2="${X(xmax)}" y2="${Y(i)}" class="rejilla"/><text x="${m.l-8}" y="${Y(i)+4}" text-anchor="end">${i}</text>`).join("");
  const lineas = curvas.map(c=>{
    const pts = [...Array(161).keys()].map(i=>{ const x=i*xmax/160; return `${X(x).toFixed(1)},${Y(c.f(x)).toFixed(1)}`; }).join(" ");
    return `<polyline points="${pts}" class="${c.clase}"/>`;
  }).join("");
  return `<figure class="grafico-diferencial"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Curvas de disparo de la diferencial">
      ${ejes}<line x1="${X(0)}" y1="${Y(0)}" x2="${X(Math.min(xmax,ymax))}" y2="${Y(Math.min(xmax,ymax))}" class="falla"/>${lineas}
      <text x="${(W+m.l)/2}" y="${H-6}" text-anchor="middle">Corriente pasante (I / In del transformador)</text>
      <text x="14" y="${(H-m.b)/2}" transform="rotate(-90 14 ${(H-m.b)/2})" text-anchor="middle">I diferencial para disparar</text></svg>
    <figcaption>${curvas.map(c=>`<span class="ley ${c.clase}">${escaparTexto(c.nombre)}</span>`).join("")}<span class="ley falla">Falla interna alimentada por un lado</span></figcaption></figure>`;
}

function fuenteDiferencial(clave) {
  const e = equivalenciasD4D5.entradas.find(x=>x.id==="pendientes-87");
  const ids = idsFuentesEquivalencia(e);
  const k = e.fuentes.findIndex(f=>f.clave===clave);
  return k<0 ? "" : botonManual(ids[k]);
}

function leerDiferencial() {
  try { return {...ejemploDiferencial, ...JSON.parse(localStorage.getItem(claveDiferencial))}; } catch { return {...ejemploDiferencial}; }
}

function paginaDiferencial() {
  const v = leerDiferencial();
  const num = (id, rotulo, paso="any") => `<label class="control">${rotulo}<input type="number" step="${paso}" min="0" data-dif="${id}" value="${escaparTexto(String(v[id] ?? ""))}"></label>`;
  main.innerHTML = intro("Herramienta de cálculo", "Calcular la diferencial: 7UT6x → 7UT8x",
    "Los valores de la característica de la diferencial no se copian de DIGSI 4: SIPROTEC 5 mide la estabilización de otra forma. Aquí calculas los de DIGSI 5 con las reglas del manual del 7UT8x y ves las dos curvas juntas.") +
    `<section class="panel nota"><p><strong>Por qué no se copian.</strong> En el 7UT6x la corriente de estabilización es la <em>suma</em> de las corrientes de los lados (con una falla externa, el doble de la corriente que atraviesa el transformador). En el 7UT8x es la <em>mayor</em> de ellas (una vez la corriente pasante). Por eso el mismo número de pendiente significa cosas distintas.</p>
      <div class="refs-manual">${fuenteDiferencial("estab4")}${fuenteDiferencial("estab5")}</div>
      <p>El resultado es la recomendación general del manual. No reemplaza el estudio de protecciones: si el estudio da otros valores, mandan los del estudio.</p></section>
    <section class="panel" id="archivos-diferencial"><h2>0. Traer los valores de los archivos (opcional)</h2>
      <p>En vez de buscar cada valor a mano, carga lo que ya tienes. La calculadora toma las direcciones 0311, 0312, 0321, 0512, 0513, 0522 y 1221 a 1244A del grupo A, y del archivo de DIGSI 5 los valores actuales de I-DIFF. Los archivos no salen de tu computador.</p>
      <div class="grid dos"><label class="control">DIGSI 4: CSV de ajustes o printout PDF<input type="file" id="dif-s4" accept=".csv,.txt,.pdf"></label>
        <label class="control">DIGSI 5 (opcional): TEA-X o printout PDF<input type="file" id="dif-s5" accept=".teax,.xml,.pdf"></label></div>
      <div class="acciones"><button type="button" class="btn" id="leer-diferencial">Leer archivos</button></div>
      <p class="respuesta" id="aviso-diferencial" hidden></p>
      <details><summary>¿Dónde encuentro cada valor a mano?</summary>${tablaAcademia(["Dato","DIGSI 4 (dirección y ventana)","DIGSI 5 o documento"],
        [["Potencia","S"],["Tensión lado 1","U1"],["Tensión lado 2","U2"],["TC lado 1","tc1"],["TC lado 2","tc2"],["Secundario TC","isn"],
         ["I-DIFF>","thr4"],["Pendiente 1","s14"],["Punto base 1","bp14"],["Pendiente 2","s24"],["Punto base 2","bp24"],
         ["Threshold actual","thr5"],["Intersection 1","i15"],["Slope 1","s15"],["Intersection 2","i25"],["Slope 2","s25"]]
        .map(([t,k])=>{ const f = fuentesDatoDiferencial[k]; return [t, f[0] ? `<code>${f[0]}</code> · ${f[1]}` : "—", f[2] || "—"]; })
        .concat([["Rango del cambiador","—","Placa o protocolo del transformador"],["Clase y ALF de los TC","—","Placa del TC o unifilar (por ejemplo 5P20)"],
          ["Impedancia uk","—","Placa del transformador o unifilar"],["Falla interna mínima","—","Estudio de protecciones (cortocircuitos)"]]))}</details>
    </section>
    <form class="panel" id="form-diferencial" onsubmit="return false">
      <h2>1. Datos del transformador</h2>
      <div class="grid tres">${num("S","Potencia nominal (MVA) · DIGSI 4: 0312")}${num("U1","Tensión lado 1 (kV) · DIGSI 4: 0311")}${num("U2","Tensión lado 2 (kV) · DIGSI 4: 0321")}
        ${num("tc1","Primario TC lado 1 (A) · 0512")}${num("tc2","Primario TC lado 2 (A) · 0522")}${num("isn","Secundario TC (A) · 0513")}</div>
      <h2>2. Cambiador de tomas</h2>
      <div class="grid dos"><label class="control">¿DIGSI 5 sigue la posición del cambiador?
          <select data-dif="tap"><option value="no">No (o no hay medida de posición)</option><option value="si">Sí: «Use tap-changer position» = yes con su bloque de cambiador</option><option value="vacio">Cambiador en vacío (se mueve sin tensión, posición fija en servicio)</option><option value="sin">El transformador no tiene cambiador</option></select></label>
        ${num("rango","Rango del cambiador, ± % (de la placa del transformador)")}</div>
      <p class="muted">El rango sale de la placa o del protocolo del transformador (por ejemplo ±2 × 2,5 % = ±5 %). No está en los ajustes de DIGSI 4. En el unifilar, un cambiador bajo carga se ve como una flecha sobre el devanado o un relé 90; si no aparece, lo normal es un cambiador en vacío o ninguno.</p>
      <h2>3. Condiciones del manual</h2>
      <label class="check"><input type="checkbox" data-dif="motivo03"> <span>Usar umbral 0,3 en vez de 0,2: los TC tienen corriente nominal muy distinta de la del transformador, hay varios puntos de medida por lado, o hay cargas con constantes de tiempo grandes (motores o transformadores aguas abajo).</span></label>
      <label class="check"><input type="checkbox" data-dif="motores"> <span>Hay motores alimentados por este transformador (el manual recomienda activar la detección de arranque).</span></label>
      <h2>4. Datos para comprobar la curva</h2>
      <p class="muted">Con estos datos la calculadora comprueba si la curva nueva es estable ante fallas externas y sensible ante fallas internas. Si no los tienes, deja los valores típicos.</p>
      <div class="grid tres">${num("e1","Error máximo TC lado 1 (%) · clase 5P → 5")}${num("e2","Error máximo TC lado 2 (%) · clase 5P → 5")}${num("alf","Factor límite ALF de los TC (5P20 → 20)")}
        ${num("uk","Impedancia del transformador uk (%)")}${num("ifalla","Falla interna mínima del estudio (A primarios, lado 1), opcional")}${num("fsens","Margen de sensibilidad exigido (veces)")}</div>
      <h2>5. Valores de DIGSI 4 (para comparar)</h2>
      <div class="grid tres">${num("thr4","1221 I-DIFF>")}${num("s14","1241A Pendiente 1")}${num("bp14","1242A Punto base 1")}${num("s24","1243A Pendiente 2")}${num("bp24","1244A Punto base 2")}</div>
      <details><summary>6. Valores que ya tiene el archivo de DIGSI 5 (opcional)</summary>
        <div class="grid tres">${num("thr5","Threshold")}${num("i15","Intersection 1 Irest")}${num("s15","Slope 1")}${num("i25","Intersection 2 Irest")}${num("s25","Slope 2")}</div></details>
      <h2>7. Para la memoria de cálculo</h2>
      <div class="grid tres"><label class="control">Equipo o TAG<input type="text" data-dif="equipo" placeholder="por ejemplo 7XX-TF-001"></label>
        <label class="control">Calculado por<input type="text" data-dif="calcula"></label><label class="control">Revisado por<input type="text" data-dif="revisa"></label></div>
      <div class="acciones"><button type="button" class="btn sec" id="ejemplo-diferencial">Volver al ejemplo</button></div>
    </form>
    <section class="panel" id="resultado-diferencial" aria-live="polite"></section>`;
  const form = main.querySelector("#form-diferencial");
  for (const el of form.querySelectorAll("[data-dif]")) {
    if (el.type==="checkbox") el.checked = !!v[el.dataset.dif];
    else if (el.tagName==="SELECT") el.value = v.tap;
    else if (el.type==="text") el.value = v[el.dataset.dif] || "";
    el.addEventListener("input", ()=>{ const o = leerOrigenDiferencial(); delete o[el.dataset.dif]; guardarOrigenDiferencial(o); });
    el.addEventListener("input", pintarDiferencial);
    el.addEventListener("change", pintarDiferencial);
  }
  main.querySelector("#ejemplo-diferencial").onclick = ()=>{ localStorage.removeItem(claveDiferencial); localStorage.removeItem(claveOrigenDiferencial); paginaDiferencial(); };
  main.querySelector("#leer-diferencial").onclick = leerArchivosDiferencial;
  pintarDiferencial();
}

function pintarDiferencial() {
  const d = {};
  for (const el of main.querySelectorAll("[data-dif]")) {
    const k = el.dataset.dif;
    d[k] = el.type==="checkbox" ? el.checked : el.tagName==="SELECT" || el.type==="text" ? el.value : el.value==="" ? "" : Number(el.value);
  }
  try { localStorage.setItem(claveDiferencial, JSON.stringify(d)); } catch {}
  main.querySelector("[data-dif=rango]").disabled = d.tap!=="no";
  const zona = main.querySelector("#resultado-diferencial");
  if (!(d.S>0 && d.U1>0 && d.U2>0)) { zona.innerHTML = `<p>Completa potencia y tensiones para calcular.</p>`; return; }
  const p = calcularDiferencial(d);
  const f2 = x => x.toLocaleString("es-CL",{maximumFractionDigits:2});
  const tieneActual = ["thr5","i15","s15","i25","s25"].every(k=>d[k]!=="" && d[k]>=0);
  const actual = tieneActual ? {umbral:d.thr5, inter1:d.i15, pendiente1:d.s15, inter2:d.i25, pendiente2:d.s25} : null;
  const kTxt = p.k ? `${f2(p.k)} (±${f2(d.rango)} %, el cambiador no se sigue)` : d.tap==="si" ? "0 (DIGSI 5 sigue la posición)"
    : d.tap==="vacio" ? "0 (cambiador en vacío: pon como tensión nominal del lado la de la toma en uso, si no es la central)" : "0 (sin cambiador)";
  const filas = [
    ["Threshold", "_:11041:3", f2(p.umbral)+" I/IrObj", `${f2(p.base)}${p.k ? ` + ${f2(p.k)} × 0,67` : ""}`, "umbral"],
    ["Intersection 1 Irest", "_:11041:101", f2(p.inter1)+" I/IrObj", "Valor del manual", "puntos"],
    ["Slope 1", "_:11041:100", f2(p.pendiente1), p.k ? `2 × 1,2 × ${f2(p.k)} = ${f2(2.4*p.k)}; mínimo 0,3` : "Mínimo del manual: 0,3", "pendiente1"],
    ["Intersection 2 Irest", "_:11041:103", f2(p.inter2)+" I/IrObj", "Valor del manual", "puntos"],
    ["Slope 2", "_:11041:102", f2(p.pendiente2), `Al menos 2 × Slope 1 (${f2(2*p.pendiente1)}); valor del manual 0,7`, "puntos"]];
  if (d.motores) filas.push(["Starting detection", "_:11041:106", "yes", "Hay motores aguas abajo", "puntos"]);
  const curvas = [{nombre:"DIGSI 4 (7UT6x) llevada a los ejes de DIGSI 5", clase:"c-s4", f:x=>curvaS4(d,x)},
    {nombre:"Propuesta para DIGSI 5 (7UT8x)", clase:"c-s5", f:x=>curvaS5(p,x)}];
  if (actual) curvas.push({nombre:"Lo que tiene hoy el archivo de DIGSI 5", clase:"c-actual", f:x=>curvaS5(actual,x)});
  const puntos = [0.5,1,2,3,5,8];
  zona.innerHTML = `<h2>Resultado</h2>
    <p>Corriente nominal del transformador: lado 1 ${f2(p.in1)} A (TC ${f2(d.tc1 || 0)} A, ${f2(p.rel1 || 0)} veces), lado 2 ${f2(p.in2)} A (TC ${f2(d.tc2 || 0)} A, ${f2(p.rel2 || 0)} veces). Corrección por cambiador: ${kTxt}.</p>
    ${tablaAcademia(["Ajuste en DIGSI 5","Número","Valor propuesto","De dónde sale","Manual"], filas.map(f=>[f[0],`<code>${f[1]}</code>`,`<strong>${f[2]}</strong>`,f[3],fuenteDiferencial(f[4])]))}
    <p class="muted">Ruta en DIGSI 5: Transf. Dif. → 87T → I-DIFF. Los demás ajustes de I-DIFF (2.º armónico 15 %, CWA, factor por componente continua 2,3) el manual los deja en su valor por defecto.</p>
    ${graficoDiferencial(curvas)}
    <h3>Corriente diferencial necesaria para disparar</h3>
    ${tablaAcademia(["Corriente pasante", ...curvas.map(c=>c.nombre)], puntos.map(x=>[`${f2(x)} × In`, ...curvas.map(c=>f2(c.f(x)))]))}
    <p class="muted">Un número mayor significa una protección más estable ante fallas externas y menos sensible a fallas internas pequeñas. Las curvas de DIGSI 4 y DIGSI 5 no tienen que coincidir: SIPROTEC 5 suma además la estabilización por falla externa y la detección de saturación de TC.</p>
    ${comprobacionesDiferencial(d, p, verificarDiferencial(d, p))}
    <div class="acciones"><button type="button" class="btn" id="imprimir-memoria-dif">Imprimir o guardar la memoria de cálculo</button></div>
    <section class="panel" id="memoria-diferencial">${memoriaDiferencial(d, p, verificarDiferencial(d, p), filas)}</section>`;
  zona.querySelector("#imprimir-memoria-dif").onclick = ()=>{
    document.body.classList.add("imprimir-memoria");
    window.print();
    setTimeout(()=>document.body.classList.remove("imprimir-memoria"), 500);
  };
}

function leerOrigenDiferencial() {
  try { return JSON.parse(localStorage.getItem(claveOrigenDiferencial)) || {}; } catch { return {}; }
}
function guardarOrigenDiferencial(o) {
  try { localStorage.setItem(claveOrigenDiferencial, JSON.stringify(o)); } catch {}
}

async function leerArchivosDiferencial() {
  const aviso = main.querySelector("#aviso-diferencial"), boton = main.querySelector("#leer-diferencial");
  const a4 = main.querySelector("#dif-s4").files[0], a5 = main.querySelector("#dif-s5").files[0];
  aviso.hidden = false; aviso.classList.remove("ok");
  if (!a4 && !a5) { aviso.textContent = "Elige al menos un archivo."; return; }
  boton.disabled = true; aviso.textContent = "Leyendo…";
  try {
    const esPdf = async f => (await f.slice(0,1024).text()).includes("%PDF-");
    const valores = {}, origen = {}, notas = [];
    if (a4) {
      const datos = await a4.arrayBuffer();
      const s4 = await esPdf(a4) ? await leerPrintoutS4Revision(datos) : leerCsvRevision(leerTextoRevision(datos));
      const r = valoresDiferencialS4(s4);
      Object.assign(valores, r.valores); Object.assign(origen, r.origen);
      notas.push(`DIGSI 4 (${s4.modelo || "modelo sin leer"}): ${Object.keys(r.valores).length} de ${Object.keys(direccionesDiferencialS4).length} valores`);
      if (s4.modelo && !/^7UT6/i.test(s4.modelo)) notas.push("ojo: el archivo no parece de un 7UT6x");
    }
    if (a5) {
      const datos = await a5.arrayBuffer();
      const s5 = await esPdf(a5) ? await leerPrintoutS5Revision(datos) : leerTeaxRevision(leerTextoRevision(datos));
      const r = valoresDiferencialS5(s5);
      Object.assign(valores, r.valores); Object.assign(origen, r.origen);
      notas.push(`DIGSI 5 (${s5.modelo || "modelo sin leer"}): ${Object.keys(r.valores).length} de 5 valores de I-DIFF`);
    }
    const faltan = Object.keys(direccionesDiferencialS4).map(k=>direccionesDiferencialS4[k]).filter(k=>a4 && !(k in valores));
    const actual = leerDiferencial();
    localStorage.setItem(claveDiferencial, JSON.stringify({...actual, ...valores}));
    guardarOrigenDiferencial({...leerOrigenDiferencial(), ...origen});
    paginaDiferencial();
    const nuevo = main.querySelector("#aviso-diferencial");
    nuevo.hidden = false; nuevo.classList.add("ok");
    nuevo.textContent = `Listo. ${notas.join("; ")}.` + (faltan.length ? ` No se encontraron: ${faltan.map(k=>fuentesDatoDiferencial[k][0]).join(", ")}; complétalos a mano.` : "")
      + " Revisa los datos que no salen de DIGSI: cambiador, errores de TC, uk y falla interna.";
  } catch (error) {
    aviso.textContent = error.message || "No se pudieron leer los archivos.";
  } finally {
    boton.disabled = false;
  }
}

function comprobacionesDiferencial(d, p, v) {
  const f2 = x => Number.isFinite(x) ? x.toLocaleString("es-CL",{maximumFractionDigits:2}) : "—";
  const estado = ok => ok === null ? `<span class="muted">sin dato</span>` : ok ? `<strong class="ok-dif">Cumple</strong>` : `<strong class="no-dif">No cumple</strong>`;
  const filas = [
    ["Estabilidad ante falla externa", estado(v.estable),
      `Corriente diferencial falsa máxima = (${f2(d.e1)} % + ${f2(d.e2)} %${p.k ? ` + ${f2(p.k*100)} % del cambiador` : ""}) × I pasante = ${f2(v.errorTotal)} × I. Hasta la falla externa máxima (${f2(v.xmax)} × In: uk ${f2(Number(d.uk))} % con red de potencia infinita, el caso más exigente), la curva queda al menos ${f2(v.peor.margen)} veces sobre ella (peor punto en ${f2(v.peor.x)} × In). Se exige 1,2.`],
    ["Saturación de TC", estado(!v.satura),
      `Con la falla externa máxima, el TC del lado 1 ve ${f2(v.veces1)} veces su corriente nominal y el del lado 2 ${f2(v.veces2)} veces; el ALF es ${f2(v.alf)}. ${v.satura ? "Un TC puede saturar: la estabilidad en ese caso depende de la detección de saturación y de la estabilización adicional del 7UT8x, que deben quedar activas." : "Los TC no deberían saturar por corriente simétrica."}`],
    ["Sensibilidad ante falla interna", estado(v.sensible),
      `Una falla interna alimentada por un solo lado dispara desde ${f2(v.min5)} × In (${f2(v.min5*p.in1)} A primarios en el lado 1). Con DIGSI 4 disparaba desde ${f2(v.min4)} × In.` +
      (v.xFalla ? ` La falla interna mínima del estudio (${f2(Number(d.ifalla))} A = ${f2(v.xFalla)} × In) queda ${f2(v.margenSens)} veces sobre ese valor; se exigen ${f2(Number(d.fsens) || 2)}.` : " Ingresa la falla interna mínima del estudio para comprobar el margen.")],
    ["Diferencia con la curva de DIGSI 4", v.menos ? `<span class="muted">Más sensible</span>` : `<span class="muted">Igual o más estable</span>`,
      v.menos ? `Entre ${f2(v.menos.desde)} y ${f2(v.menos.hasta)} × In la curva nueva pide menos corriente diferencial que la antigua. Es aceptable si la estabilidad de arriba cumple: la antigua tenía más margen del necesario.` : "La curva nueva nunca pide menos corriente diferencial que la antigua."]];
  return `<h3>Comprobaciones</h3>${tablaAcademia(["Criterio","Resultado","Cálculo"], filas)}
    <p class="muted">Estas comprobaciones justifican la curva con números, pero no revisan el bloqueo por armónicos, la energización ni la coordinación con otras protecciones. Si algo no cumple, no subas el valor a ciegas: revísalo con quien hizo el estudio.</p>`;
}

function memoriaDiferencial(d, p, v, filas) {
  const f2 = x => Number.isFinite(Number(x)) && x !== "" ? Number(x).toLocaleString("es-CL",{maximumFractionDigits:2}) : "—";
  const origen = leerOrigenDiferencial();
  const fuente = k => origen[k] ? escaparTexto(origen[k]) : "Ingresado a mano";
  const datos = [["Potencia nominal","S","MVA"],["Tensión lado 1","U1","kV"],["Tensión lado 2","U2","kV"],["TC lado 1, primario","tc1","A"],["TC lado 2, primario","tc2","A"],["TC, secundario","isn","A"],
    ["Error máximo TC lado 1","e1","%"],["Error máximo TC lado 2","e2","%"],["ALF de los TC","alf",""],["Impedancia uk","uk","%"],["Falla interna mínima","ifalla","A"],
    ["DIGSI 4 · 1221 I-DIFF>","thr4",""],["DIGSI 4 · 1241A Pendiente 1","s14",""],["DIGSI 4 · 1242A Punto base 1","bp14",""],["DIGSI 4 · 1243A Pendiente 2","s24",""],["DIGSI 4 · 1244A Punto base 2","bp24",""]]
    .map(([t,k,u])=>[t, `${f2(d[k])} ${u}`, fuente(k)]);
  const cambiador = {no:`no se sigue en DIGSI 5, rango ±${f2(d.rango)} %`, si:"DIGSI 5 sigue la posición", vacio:"cambiador en vacío", sin:"sin cambiador"}[d.tap];
  const ok = v.estable && !v.satura && v.sensible !== false;
  return `<h2>Memoria de cálculo · Diferencial 87T${d.equipo ? " · " + escaparTexto(d.equipo) : ""}</h2>
    <p>Fecha: ${new Date().toLocaleDateString("es-CL")}. Paso de 7UT6x (DIGSI 4) a 7UT8x (DIGSI 5). Criterio: notas de ajuste del manual 7UT8x C53000-G5040-C016 (pp. 719-725).</p>
    <h3>1. Datos y de dónde salen</h3>${tablaAcademia(["Dato","Valor","Origen"], datos)}
    <p>Cambiador de tomas: ${cambiador}. ${d.motivo03 ? "Umbral base 0,3 (TC muy distintos del objeto, varios puntos de medida o cargas con constante de tiempo grande)." : "Umbral base 0,2."}</p>
    <h3>2. Por qué no se copian los valores de DIGSI 4</h3>
    <p>El 7UT6x estabiliza con la suma de las corrientes de los lados; el 7UT8x con la mayor. Ante una falla externa, la estabilización del 7UT6x vale el doble que la del 7UT8x, así que la misma pendiente no significa lo mismo. Los valores se calculan de nuevo con las reglas del manual del 7UT8x.</p>
    <h3>3. Valores calculados</h3>${tablaAcademia(["Ajuste en DIGSI 5","Número","Valor","Cálculo"], filas.map(f=>[f[0],`<code>${f[1]}</code>`,`<strong>${f[2]}</strong>`,f[3]]))}
    <p>Corriente nominal del transformador: lado 1 ${f2(p.in1)} A, lado 2 ${f2(p.in2)} A.</p>
    <h3>4. Comprobaciones</h3>${comprobacionesDiferencial(d, p, v)}
    <h3>5. Conclusión</h3>
    <p>${ok ? "La curva propuesta cumple las comprobaciones de estabilidad y sensibilidad con los datos de arriba. La diferencia con la curva de DIGSI 4 se explica por el cambio en la forma de estabilizar y queda justificada por la sección 4."
      : "La curva propuesta no cumple al menos una comprobación. No debe cargarse sin que quien hizo el estudio de protecciones la revise."}
      ${v.sensible === null ? " Falta comprobar la sensibilidad con la falla interna mínima del estudio." : ""}
      El estudio de protecciones prevalece sobre estos valores.</p>
    <div class="grid tres firmas-memoria"><p>Calculado por: ${escaparTexto(d.calcula || "")}<br><br>Firma: ________________</p>
      <p>Revisado por: ${escaparTexto(d.revisa || "")}<br><br>Firma: ________________</p><p>Fecha de aprobación:<br><br>________________</p></div>`;
}
