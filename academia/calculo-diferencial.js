"use strict";

// Calcula la característica de la diferencial 87T de SIPROTEC 5 (7UT8x) según las notas de ajuste del manual,
// y la compara con la de SIPROTEC 4 (7UT6x) llevada a los mismos ejes.
// SIPROTEC 4 estabiliza con la SUMA de corrientes (el doble de la corriente pasante); SIPROTEC 5 con la MAYOR.

const claveDiferencial = "academia-digsi-diferencial-v1";
const ejemploDiferencial = {S:10, U1:66, U2:13.8, tc1:100, tc2:500, rango:10, tap:"no", motivo03:false, motores:false,
  thr4:0.2, s14:0.25, bp14:0, s24:0.5, bp24:2.5, thr5:"", i15:"", s15:"", i25:"", s25:""};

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
    <form class="panel" id="form-diferencial" onsubmit="return false">
      <h2>1. Datos del transformador</h2>
      <div class="grid tres">${num("S","Potencia nominal (MVA)")}${num("U1","Tensión lado 1 (kV) · DIGSI 4: 0311")}${num("U2","Tensión lado 2 (kV) · DIGSI 4: 0321")}
        ${num("tc1","Primario TC lado 1 (A) · 0512")}${num("tc2","Primario TC lado 2 (A) · 0522")}</div>
      <h2>2. Cambiador de tomas</h2>
      <div class="grid dos"><label class="control">¿DIGSI 5 sigue la posición del cambiador?
          <select data-dif="tap"><option value="no">No (o no hay medida de posición)</option><option value="si">Sí: «Use tap-changer position» = yes con su bloque de cambiador</option><option value="vacio">Cambiador en vacío (se mueve sin tensión, posición fija en servicio)</option><option value="sin">El transformador no tiene cambiador</option></select></label>
        ${num("rango","Rango del cambiador, ± % (de la placa del transformador)")}</div>
      <p class="muted">El rango sale de la placa o del protocolo del transformador (por ejemplo ±2 × 2,5 % = ±5 %). No está en los ajustes de DIGSI 4. En el unifilar, un cambiador bajo carga se ve como una flecha sobre el devanado o un relé 90; si no aparece, lo normal es un cambiador en vacío o ninguno.</p>
      <h2>3. Condiciones del manual</h2>
      <label class="check"><input type="checkbox" data-dif="motivo03"> <span>Usar umbral 0,3 en vez de 0,2: los TC tienen corriente nominal muy distinta de la del transformador, hay varios puntos de medida por lado, o hay cargas con constantes de tiempo grandes (motores o transformadores aguas abajo).</span></label>
      <label class="check"><input type="checkbox" data-dif="motores"> <span>Hay motores alimentados por este transformador (el manual recomienda activar la detección de arranque).</span></label>
      <h2>4. Valores de DIGSI 4 (para comparar)</h2>
      <div class="grid tres">${num("thr4","1221 I-DIFF>")}${num("s14","1241A Pendiente 1")}${num("bp14","1242A Punto base 1")}${num("s24","1243A Pendiente 2")}${num("bp24","1244A Punto base 2")}</div>
      <details><summary>5. Valores que ya tiene el archivo de DIGSI 5 (opcional)</summary>
        <div class="grid tres">${num("thr5","Threshold")}${num("i15","Intersection 1 Irest")}${num("s15","Slope 1")}${num("i25","Intersection 2 Irest")}${num("s25","Slope 2")}</div></details>
      <div class="acciones"><button type="button" class="btn sec" id="ejemplo-diferencial">Volver al ejemplo</button></div>
    </form>
    <section class="panel" id="resultado-diferencial" aria-live="polite"></section>`;
  const form = main.querySelector("#form-diferencial");
  for (const el of form.querySelectorAll("[data-dif]")) {
    if (el.type==="checkbox") el.checked = !!v[el.dataset.dif];
    else if (el.tagName==="SELECT") el.value = v.tap;
    el.addEventListener("input", pintarDiferencial);
    el.addEventListener("change", pintarDiferencial);
  }
  main.querySelector("#ejemplo-diferencial").onclick = ()=>{ localStorage.removeItem(claveDiferencial); paginaDiferencial(); };
  pintarDiferencial();
}

function pintarDiferencial() {
  const d = {};
  for (const el of main.querySelectorAll("[data-dif]")) {
    const k = el.dataset.dif;
    d[k] = el.type==="checkbox" ? el.checked : el.tagName==="SELECT" ? el.value : el.value==="" ? "" : Number(el.value);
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
    <p class="muted">Un número mayor significa una protección más estable ante fallas externas y menos sensible a fallas internas pequeñas. Las curvas de DIGSI 4 y DIGSI 5 no tienen que coincidir: SIPROTEC 5 suma además la estabilización por falla externa y la detección de saturación de TC.</p>`;
}
