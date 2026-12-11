"use strict";

// Sugiere dónde buscar en DIGSI 5 un parámetro de DIGSI 4 que no tiene regla en el perfil.
// No es una regla: compara el nombre (español o inglés, por conceptos), el tema de la función y el valor con
// los ajustes del TEA-X o del printout de DIGSI 5, y devuelve los candidatos más parecidos con su confianza.

// Prefijo de palabra (sin tildes, en minúsculas) → concepto común a DIGSI 4 y DIGSI 5, en español e inglés.
const conceptosRuta = [
  ["UMBRAL",["umbral","threshold","arranque","pickup","pick-up","reaccion","valor de respuesta"]],
  ["RETARDO",["retardo","delay","temporiz","tiempo de disparo","operate time","trip time"]],
  ["REPOSICION",["reposic","dropout","drop-out","reset","recaida"]],
  ["RELACION",["relacion","ratio","factor"]],
  ["NOMINAL",["nominal","rated","nom"]],
  ["PRIMARIO",["primar","prim"]],
  ["SECUNDARIO",["secund","sec"]],
  ["CORRIENTE",["intens","current","corriente","amper"]],
  ["TENSION",["tension","voltage","volt"]],
  ["POTENCIA",["potencia","power"]],
  ["APARENTE",["aparente","apparent"]],
  ["FRECUENCIA",["frecuen","frequen","freq"]],
  ["TIERRA",["tierra","earth","ground","gnd","3i0","residual","ie>","ie-","iee","ie ","ien","ix"]],
  ["FASE",["fase","phase","ph"]],
  ["LADO",["lado","side"]],
  ["TRANSFORMADOR",["transfor","transf","trafo"]],
  ["DIFERENCIAL",["diferenc","differ","diff","dif"]],
  ["ARMONICO",["armonic","harmon","arm"]],
  ["BLOQUEO",["bloq","block","blk","blq"]],
  ["CURVA",["curva","curve","caracter","charact","charac"]],
  ["MODO",["modo","mode","habilit","enable","activ"]],
  ["INTERRUPTOR",["interrupt","breaker","circuit"]],
  ["REGISTRO",["registr","record","perturb","oscill","comtrade"]],
  ["TERMICA",["termic","thermal","sobrecarg","overload","calent"]],
  ["CONSTANTE",["constante","constant"]],
  ["TIEMPO",["tiempo","time","duracion","duration"]],
  ["SOBRETENSION",["sobretens","overvolt"]],
  ["SUBTENSION",["subtens","undervolt","mintens"]],
  ["SOBREINTENSIDAD",["sobreint","overcurr","s/i"]],
  ["ESTABILIZACION",["estabiliz","stabiliz","restrain"]],
  ["PENDIENTE",["pendiente","slope"]],
  ["INRUSH",["inrush","conexion de carga","energiz"]],
  ["MINIMO",["minim","min"]],
  ["MAXIMO",["maxim","max"]],
  ["NEUTRO",["neutr","estrella","star","strpnt","pto.est","punto estrella"]],
  ["DEVANADO",["winding","devanad","bobinad","tipo de conexion del lado"]],
  ["CONEXION",["conexion","connect","conex"]],
  ["VECTORIAL",["vector"]],
  ["MEDIDA",["medid","measur","meas"]],
  ["SUPERVISION",["supervis","superv","supv","monitor"]],
  ["ALMACENAR",["memoriz","store","storage","save","guardar"]],
  ["CIERRE",["cierre","close","closing"]],
  ["DISPARO",["disparo","trip","operate"]],
  ["SECUENCIA",["secuencia","sequence","seq"]],
  ["INVERSA",["inversa","inverse","inv"]],
  ["DEFINIDA",["definid","definite","def"]],
];

// Tema de la función: si el nombre o la sección de DIGSI 4 habla de X, en DIGSI 5 se busca en funciones de tipo Y.
const temasRuta = [
  [/sobretens|overvolt|\bu>/,/Overvoltage/i,"sobretensión (59)"],
  [/subtens|undervolt|\bu</,/Undervoltage/i,"subtensión (27)"],
  [/sobreexcit|overexcit|u\/f/,/Overexc|V_f|VoltsPerHertz/i,"sobreexcitación (24)"],
  [/diferenc|differential|i-dif|idiff/,/Diff/i,"diferencial (87)"],
  [/fallo.*interrupt|breaker fail|\bbf\b/,/BF|BreakerFailure/i,"fallo de interruptor (50BF)"],
  [/sobreint|overcurr|s\/i|\bi>/,/overcurrent|OC/i,"sobreintensidad (50/51)"],
  [/tierra|earth|ground|3i0|\bie>|\biep\b/,/Gnd|_N\b|1ph|3I0|Ground|Earth/i,"tierra (50N/51N)"],
  [/termic|thermal|sobrecarg|overload/,/TOLP|Thermal|Overload/i,"térmica (49)"],
  [/frecuen|frequen/,/Freq/i,"frecuencia (81)"],
  [/potencia inversa|reverse power/,/ReversePower|RevPow|PDOP|PDUP/i,"potencia (32)"],
  [/registr|oscillo|perturb|fault rec|fault data|datos de falta/,/RECORDER|Recording/i,"registro de fallas"],
  [/datos de (la )?planta|power system|plant data|t\.i|t\.t|\bct\b|\bvt\b|puesto(s)? de medida|p\.med/,/MUCurrent|MUVoltage|PowerSystem|TransformerSide|MeasPoint/i,"datos de planta y puntos de medida"],
  [/interrupt|breaker|circuit|\bip\b/,/Breaker|CB/i,"interruptor"],
  [/supervis|monitor|\bfuse|fuse fail/,/Supv|Supervision|MU/i,"supervisión"],
  [/valores? de medida|measured value|min\/max|valor medio|demand|average/,/AppType|Measur|MinMax|Average/i,"valores de medida"],
];

function textoRuta(t) {
  return String(t || "").normalize("NFD").replace(/[̀-ͯ]/g,"").toLowerCase();
}

function conceptosDe(texto) {
  const t = " "+textoRuta(texto).replace(/[^a-z0-9<>/\-]+/g," ")+" ";
  const out = new Set();
  for (const [concepto,prefijos] of conceptosRuta) {
    if (prefijos.some(p=>p.includes(" ") ? t.includes(" "+p) : new RegExp(`[ /\-]${p.replace(/[/\-]/g,"\$&")}`).test(t))) out.add(concepto);
  }
  // Palabras sin concepto (I>>, Q0, VT…): sirven tal cual cuando ambos nombres están en el mismo idioma.
  for (const w of t.split(" ")) if (w.length>=3 && !conceptosRuta.some(([,ps])=>ps.some(p=>w.startsWith(p)))) out.add("~"+w);
  return out;
}

// Número de instancia que nombra DIGSI 4 (lado 2, puesto de medida 2, IX1…) y el de la función de DIGSI 5.
function instanciaS4Ruta(texto) {
  const t = textoRuta(texto);
  const m = t.match(/(?:lado|side|loc\.?|puest\w*\.? med\w*\.?|p\.\s?med\.?|meas\.?\s?loc\.?|ix|interrupt\w*|breaker)\s*(\d)\b/);
  return m ? m[1] : "";
}
function instanciaS5Ruta(a) {
  const ns = [a.grupo,a.funcion].map(x=>String(x || "").match(/\s(\d+)$/)?.[1]).filter(Boolean);
  return ns.length ? ns[ns.length-1] : "";
}
function esTierraRuta(texto) {
  return /(^|[^a-z])(ie|iee|3i0|ix\d?|ien|-1ph|uen|ven|vn|50n|51n|neut\.?p)([^a-z]|$)|tierra|earth|ground|gnd|residual/.test(textoRuta(texto));
}

function temasDe(texto) {
  const t = textoRuta(texto);
  return temasRuta.filter(([rx])=>rx.test(t));
}

// Número de DIGSI 4 en la unidad base del ajuste de DIGSI 5 (kV → V, MVA → VA, % → fracción); null si no se puede.
function numeroEnBaseRuta(valor4, unidad5) {
  const [v,u] = normalizarValorS4(String(valor4 || ""));
  const x = Number(v);
  if (v==="" || !Number.isFinite(x)) return null;
  const factor = typeof factorUnidadS5==="function" ? factorUnidadS5(u.replace("sec","s"),unidad5 || "") : (u===unidad5 ? 1 : null);
  return factor===null ? null : x*factor;
}

const configuracionRuta = /^(disabled|enabled|funcion (no )?disponible|function (not )?available|no disponible|disponible)$/;

function sugerirRutaS5(a4, s5, usados=new Set()) {
  const nombre = a4.nombre || "";
  const temas = temasDe(nombre+" "+(a4.seccion || ""));
  const c4 = conceptosDe(nombre);
  const valor = textoRuta(a4.valor).trim();
  const esConfiguracion = configuracionRuta.test(valor);
  const instancia = instanciaS4Ruta(nombre);
  const tierra = esTierraRuta(nombre);
  // I> es la etapa 1, I>> la 2 (DIGSI 5 las llama Definite-T 1, Definite-T 2…).
  const etapa = String((nombre.match(/>+/g) || []).sort((x,y)=>y.length-x.length)[0]?.length || "");
  const candidatos = [];
  for (const a of s5.ajustes) {
    if (a.oculto || usados.has(a)) continue;
    const funcion = a.tipo+" "+a.funcion+" "+a.grupo;
    const enTema = temas.length ? temas.some(([,rx])=>rx.test(funcion)) : false;
    if (temas.length && !enTema) continue;
    const c5 = conceptosDe([a.ajuste,a.bloque,a.nombreOrigen].filter(Boolean).join(" "));
    const comunes = [...c4].filter(c=>c5.has(c));
    const conceptos = comunes.filter(c=>!c.startsWith("~")).length;
    const parecido = 2*comunes.length/Math.max(1,c4.size+c5.size);
    if (!comunes.length && !esConfiguracion) continue;
    let puntos = parecido*5+conceptos*0.4+(enTema ? 2 : 0);
    const n5 = instanciaS5Ruta(a);
    if (instancia && n5) puntos += n5===instancia ? 1.5 : -1.5;
    const e5 = String(a.bloque || "").match(/^(?:Definite-T|Inverse-T|Stage|Escal\w*)\s*(\d)/i)?.[1];
    if (etapa && e5) puntos += e5===etapa ? 1 : -1;
    if (esTierraRuta(funcion)!==tierra && /overcurrent|OC|MUCurrent|MUVoltage|Meas\.point/i.test(funcion)) puntos -= 1.5;
    let mismoValor = false;
    const x = numeroEnBaseRuta(a4.valor,a.unidad), y = Number(a.valor);
    if (x!==null && a.valor!=="" && Number.isFinite(y)) {
      const tol = Math.max(0.999*(a.resolucion || 0),5e-4*Math.max(Math.abs(x),Math.abs(y)),1e-9);
      // Un 0, un 1 o un entero pequeño coinciden por casualidad: solo cuentan los valores que dicen algo.
      if (Math.abs(x-y)<tol && x!==0 && y!==0) { mismoValor = Math.abs(x)>1 || !Number.isInteger(x); puntos += mismoValor ? 2 : 0.5; }
    } else if (valor && (textoRuta(a.valor)===valor || textoRuta(a.valorTexto)===valor)) { mismoValor = true; puntos += 1; }
    if (esConfiguracion && /^mode$/i.test(a.ajuste)) puntos += 1;
    candidatos.push({ajuste:a,puntos,enTema,mismoValor,comunes});
  }
  candidatos.sort((p,q)=>q.puntos-p.puntos);
  // Una sola fila por función y nombre de ajuste: las etapas repetidas (Definite-T 1, 2…) se juntan.
  const vistos = new Set(), mejores = [];
  for (const c of candidatos) {
    const k = c.ajuste.owner+"|"+c.ajuste.bloque+"|"+c.ajuste.ajuste;
    if (vistos.has(k)) continue;
    vistos.add(k);
    mejores.push(c);
    if (mejores.length===3) break;
  }
  const tema = temas[0]?.[2] || "";
  if (esConfiguracion) {
    return {tipo:"configuracion",tema,candidatos:mejores,
      texto:`En DIGSI 5 no es un ajuste: la función ${tema ? "de "+tema+" " : ""}se agrega (o no) desde la biblioteca al grupo de funciones. `+
        (/no|disabled/.test(valor) ? "Si en DIGSI 4 estaba no disponible, en DIGSI 5 no debería existir o debería quedar en Mode = Off." : "Si estaba disponible, comprueba que exista y que su Mode sea el que corresponde.")};
  }
  const [mejor,segundo] = mejores;
  const margen = mejor ? mejor.puntos-(segundo ? segundo.puntos : 0) : 0;
  const confianza = !mejor ? "ninguna" :
    mejor.enTema && mejor.mismoValor && mejor.comunes.length>=2 && margen>=1 ? "alta" :
    mejor.comunes.length>=2 && (mejor.enTema || mejor.mismoValor) ? "media" : "baja";
  return {tipo:"ajuste",tema,candidatos:mejores,confianza,
    texto:mejor ? "" : tema ? `Sin un ajuste parecido. Busca en DIGSI 5 la función de ${tema}.` : "Sin un ajuste parecido: suele ser de comunicación, HMI o del hardware de DIGSI 4."};
}

function rutaLegibleS5(a) {
  return [a.grupo && a.grupo!==a.funcion ? a.grupo : "",a.funcion,a.bloque,a.ajuste].filter(Boolean).join(" → ");
}

if (typeof module!=="undefined") module.exports = {conceptosDe,temasDe,sugerirRutaS5,rutaLegibleS5};
