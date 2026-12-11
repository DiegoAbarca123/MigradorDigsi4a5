"use strict";

// Chequeos automáticos del asistente de validación.
// Replica en el navegador las reglas del migrador Python (digsi_tools/migracion_dex.py:
// Evaluador.evaluar, aplicar_regla y factor_primario) para calcular el valor que se espera
// en DIGSI 5 a partir del CSV de DIGSI 4. La paridad se comprueba en tests/test_paridad_academia.py.
// Los resultados son propuestas: el veredicto final siempre lo registra una persona.

const estadosAutomaticos = {
  coincide: "Coincide",
  paso: "Coincide al paso de DIGSI 5",
  difiere: "Difiere",
  rango: "Fuera de rango",
  funcional: "Equivalencia funcional",
  noAplica: "No aplica en el origen",
  sinDato: "Sin dato en el origen",
  sinDestino: "Campo no encontrado en el TEA-X",
  revisar: "Revisar manualmente",
};

const funcionesConfigS4 = [
  ["0131","dir_sens_GFP"],["0140","NSP_DefTime"],["0154","UFQP|OFQP|FreqChgRte"],["0141","StartTimeSV"],
  ["0143","Motor_RestartInhibit"],["0142","TOLP"],["0182","TCS"],
];
const primariosS4 = new Set(["204","205","217","218","202","203","1101","1102"]);
const tierraS4 = /^(13\d\d|27\d\d|31\d\d)$/;
const noTraducirS4 = /^(-?[\d.]+|∞|[A-Z]?\d[\w ,/()<>.-]*|U\w{1,4}(, \w+)*|L1 L2 L3|L1 L3 L2|Pt \d+ Ohm|Ni \d+ Ohm|Uph-ph|Uph-e|U1|[\d\s:.]+|IL1, IL2, IL3.*)$/;

function formatoG(x) {
  // Equivalente a f"{x:.10g}" de Python.
  if (!Number.isFinite(x)) return String(x);
  if (x === 0) return "0";
  const exp = Math.floor(Math.log10(Math.abs(x)));
  if (exp < -4 || exp >= 10) {
    const [m,e] = x.toExponential(9).split("e");
    const mant = m.includes(".") ? m.replace(/0+$/,"").replace(/\.$/,"") : m;
    const n = Number(e);
    return mant+"e"+(n<0 ? "-" : "+")+String(Math.abs(n)).padStart(2,"0");
  }
  const s = x.toPrecision(10);
  return s.includes(".") ? s.replace(/0+$/,"").replace(/\.$/,"") : s;
}

function normalizarValorS4(crudo) {
  const v = crudo.trim();
  const m = v.match(/^(oo|∞|-?\d+(?:[.,]\d+)?)\s*([^\d\s].*)?$/);
  if (m) return [m[1]==="oo" || m[1]==="∞" ? "∞" : m[1].replace(",","."), (m[2] || "").trim()];
  return [v,""];
}

// Construye el modelo de parámetros S4 que usa el migrador (S4Csv.param/value).
function modeloS4Validacion(s4) {
  const traducir = s4.idioma === "es";
  const params = [];
  for (const a of s4.ajustes) {
    let [valor,unidad] = normalizarValorS4(a.valor);
    if (traducir && !unidad && Object.hasOwn(aliasRevisionS4.valor || {},valor)) valor = aliasRevisionS4.valor[valor];
    if (traducir && unidad && Object.hasOwn(aliasRevisionS4.unidad || {},unidad)) unidad = aliasRevisionS4.unidad[unidad];
    const direccion = /^Flx/i.test(a.direccion) ? a.clave : a.direccion;
    params.push({direccion,base:direccion.replace(/[A-Z]$/,"").replace(/^0+/,"") || "0",valor,unidad,grupo:a.grupo,crudo:a.valor,ajuste:a});
  }
  const grupos = [...new Set(params.map(p=>p.grupo).filter(Boolean))].sort();
  return {
    params, grupos, idioma:s4.idioma, mlfb:s4.modelo,
    param(direccion) {
      const base = direccion.replace(/(?<=\d)[A-Z]$/,"").replace(/^0+/,"");
      return params.find(p=>p.base===base) || null;
    },
    value(direccion) { return this.param(direccion)?.valor ?? ""; },
  };
}

function evaluarOrigenValidacion(origen, s4) {
  if (origen.startsWith("texto:")) {
    const d = origen.slice(6);
    if (!/^\d{4}$/.test(d)) return [null,"dirección de texto no válida"];
    const p = s4.param(d);
    return [p && p.crudo ? p.crudo : null,"dex"];
  }
  if (origen.startsWith("ciclos:") || origen.startsWith("estado:")) {
    const ds = origen.slice(7).split("&");
    const valida = origen.startsWith("ciclos:") ? ds.length===2 && ds.every(a=>/^\d{4}$/.test(a)) :
      ds.every(a=>/^\d{4}$/.test(a) || (a.startsWith("Flx ") && s4.param(a)));
    if (!valida) return [null,"combinación no válida"];
    const valores = ds.map(a=>s4.value(a));
    return [valores.every(Boolean) ? valores.join(" | ") : null,"dex"];
  }
  if (origen.startsWith("lit:")) return [origen.slice(4),"convención"];
  if (origen.startsWith("plano:")) {
    // Sin planos cargados, el migrador toma el TC de tierra del propio S4 (0217/0218).
    const [p,s] = [Number(s4.value("0217")),Number(s4.value("0218"))];
    const tc = {"tc_neutro.primario_a":p,"tc_neutro.secundario_a":s,"tc_neutro.rat":p/s}[origen.slice(6)];
    return Number.isFinite(tc) && tc && s4.value("0217")!=="" && s4.value("0218")!=="" ? [formatoG(tc).replace(/\.?0+e/,"e"),"dex"] : [null,"plano"];
  }
  if (origen.startsWith("=")) {
    const faltan = [];
    const py = origen.slice(1).replace(/\b\d{4}\b/g,m=>{
      if (!s4.param(m)) return m;
      const v = s4.value(m);
      if (v.trim()!=="" && Number.isFinite(Number(v))) return v;
      faltan.push(m);
      return "0";
    }).replaceAll("sqrt3",String(Math.sqrt(3)));
    if (faltan.length) return [null,"faltan "+faltan.join(", ")];
    if (!/^[\d.+\-*/() eE]+$/.test(py)) return [null,"expresión no válida"];
    return [formatoG(Function(`"use strict";return (${py});`)()),"derivado"];
  }
  const v = s4.value(origen);
  return [v!=="" ? v : null,"dex"];
}

function aplicarReglaValidacion(regla, v) {
  const partes = ()=>v.split("|").map(x=>x.trim());
  const num = x=>{
    if (!/^\s*[-+]?(\d+\.?\d*|\.\d+)(e[-+]?\d+)?\s*$/i.test(x)) throw new Error("valor no numérico: "+x);
    return Number(x);
  };
  if (regla==="ambas_deshabilitadas") return JSON.stringify(partes())==='["Disabled","Disabled"]' ? "Off" : null;
  if (regla==="demanda_ventana_raw" || regla==="demanda_paso_raw") {
    const m = v.match(/^\s*(\d+)\s+Min per\.,\s*(\d+)\s+Subs?\.?\s*$/i);
    if (!m) return null;
    const [ventana,sub] = [Number(m[1]),Number(m[2])];
    if (!(ventana>=1 && ventana<=60 && sub>0 && ventana%sub===0)) return null;
    return regla==="demanda_ventana_raw" ? String(ventana) : `${Math.floor(ventana/sub)} min`;
  }
  if (regla==="ciclos_a_s_cent") {
    const p = partes();
    if (p.length!==2) return null;
    const [c,f] = p.map(Number);
    if (!Number.isFinite(c) || !Number.isFinite(f) || c<0 || f<=0) return null;
    const s = c/f;
    if (Math.abs(s*100-Math.round(s*100))>1e-8) return null;
    return formatoG(s);
  }
  if (regla==="solo_off") { const p = partes(); return p.length && p.at(-1)==="OFF" ? "Off" : null; }
  if (regla==="mva_a_va") return formatoG(num(v)*1e6);
  if (regla==="habilitar_inversa_iec") {
    const p = partes();
    if (p.length!==3) return null;
    if (p[0]==="Definite Time only" && ["ON","OFF"].includes(p[1])) return "Off";
    if (p[0]!=="Time Overcurrent Curve  IEC") return null;
    return aplicarReglaValidacion("habilitar_finito",v);
  }
  if (regla==="habilitar_subfrecuencia") {
    const p = partes();
    if (p.length!==3) return null;
    if (p[2]==="ON - overfrequency stage") p[2] = "OFF";
    return aplicarReglaValidacion("habilitar",p.join(" | "));
  }
  if (regla==="umbral_etapa") return v==="∞" ? null : v;
  if (regla==="habilitar_sobrefrecuencia") {
    const p = partes();
    if (p.length!==3 || p.slice(0,-1).some(x=>!["Enabled","Disabled","ON","OFF"].includes(x))) return null;
    if (p.slice(0,-1).some(x=>x==="Disabled" || x==="OFF")) return "Off";
    return {"OFF":"Off","ON - overfrequency stage":"On"}[p[2]] ?? null;
  }
  if (regla==="grupo_unico") return v==="Disabled" ? "settingsGroup1" : null;
  if (regla==="celsius_si") return v==="Degree Celsius" ? "UnitSI" : null;
  if (regla==="dfdt_descendente") {
    const p = partes();
    if (p.length!==2 || p[1]!=="Rate of Frequency Change (df/dt) falling") return null;
    return {ON:"On",OFF:"Off"}[p[0]] ?? null;
  }
  if (regla==="curva_iec") {
    const p = partes();
    if (p.length!==2 || p[0]!=="Time Overcurrent Curve  IEC") return null;
    return {"Normal Inverse":"IEC Normal Inverse","Very Inverse":"IEC Very Inverse",
      "Extremely Inverse":"IEC Extremely Inverse","Long Inverse":"IEC Long Inverse"}[p[1]] ?? null;
  }
  if (["habilitar","habilitar_finito","metodo_direccional"].includes(regla)) {
    const p = partes();
    if (p.length<2) return null;
    if (regla==="metodo_direccional") {
      if (p[0]!=="cos phi / sin phi measurement (standard)") return null;
      return {"COS phi":"CosPhi","SIN phi":"SinPhi"}[p[1]] ?? null;
    }
    const activos = new Set(["ON","Enabled","Time Overcurrent Curve  IEC","Definite Time only","Without ambient temperature measurement"]);
    const inactivos = new Set(["OFF","Disabled"]);
    const previos = p.slice(0,-1);
    if (previos.some(x=>!activos.has(x) && !inactivos.has(x))) return null;
    if (previos.some(x=>inactivos.has(x))) return "Off";
    const ultimo = p.at(-1);
    if (regla==="habilitar_finito") {
      if (ultimo==="∞") return "Off";
      const n = Number(ultimo);
      return ultimo.trim()!=="" && Number.isFinite(n) ? "On" : null;
    }
    return {ON:"On",OFF:"Off","ON - underfrequency stage":"On"}[ultimo] ?? null;
  }
  if (regla==="directo" || regla==="exacto" || regla.startsWith("limitar")) return v;
  if (regla==="deshabilitada" || regla==="fuera_s4") return "Off";
  if (regla==="inf_si") return v==="∞" ? "yes" : "no";
  if (regla==="onoff") return {ON:"On",OFF:"Off"}[v.toUpperCase()] ?? v;
  if (regla==="finito") return v==="∞" ? "Off" : "On";
  if (regla==="solo_inactivo") return v==="∞" ? "Off" : null;
  if (regla==="inf_max") return v==="∞" ? "MAX" : v;
  if (regla==="enum_rtd_mode") return v.toLowerCase()==="not connected" ? "Off" : "On";
  if (v==="∞") return null;
  if (regla==="kv_a_v") return formatoG(num(v)*1000);
  if (regla==="min_a_s") return formatoG(num(v)*60);
  if (regla==="pct_a_pu") return formatoG(num(v)/100);
  if (regla==="div_sqrt3") return formatoG(num(v)/Math.sqrt(3));
  if (regla==="demanda_periodo" || regla==="demanda_actualizacion") {
    const m = v.match(/^([\d.]+)\s+Min per\.,\s*1 Sub\.$/);
    if (!m) return null;
    return regla==="demanda_periodo" ? m[1] : `${formatoG(Number(m[1])).replace(/\.0+$/,"")} min`;
  }
  let m = regla.match(/^si_existe\((.*)\)$/s);
  if (m) return m[1];
  m = regla.match(/^enum\((.*)\)$/s);
  if (m) {
    const tabla = m[1].split("|").map(p=>{ const i = p.indexOf("="); return [p.slice(0,i),p.slice(i+1)]; });
    const hit = tabla.find(([k])=>k.trim().toLowerCase()===v.trim().toLowerCase());
    return hit ? hit[1] : null;
  }
  throw new Error("regla desconocida: "+regla);
}

// TC de tierra: 7SJ 0217/0218; 7UT el transformador anexo IXn (07n2/07n3) que 0424 asigna a la tierra (24xx).
function tcTierraValidacion(s4) {
  if (s4.param("0217") || !s4.param("0712")) return ["0217","0218","TC de tierra"];
  const n = (s4.value("0424") || "").match(/IX\s*([123])/i)?.[1] || "1";
  return [`07${n}2`,`07${n}3`,`TC de tierra IX${n}`];
}

function esTierraValidacion(d, s4) {
  return tierraS4.test(d) || (/^24\d\d$/.test(d) && !!s4.param("0712"));
}

function factorPrimarioValidacion(origen, unidad, s4, ajuste="") {
  if (!["A","V"].includes(unidad) || origen.startsWith("lit:") || origen.startsWith("plano:") || ajuste.startsWith("Rated")) return [1,""];
  const dirs = (origen.match(/\b\d{4}\b/g) || []).filter(d=>s4.param(d)).map(d=>d.replace(/^0+/,""));
  if (!dirs.length || dirs.some(d=>primariosS4.has(d))) return [1,""];
  const unidades = new Set(dirs.map(d=>s4.param(d).unidad));
  const f = a=>{
    const v = s4.value(a);
    if (v.trim()==="" || !Number.isFinite(Number(v))) throw new Error("dato");
    return Number(v);
  };
  try {
    if (unidad==="A" && unidades.has("A")) {
      if (dirs.some(d=>esTierraValidacion(d,s4))) {
        const [p,sec,nombre] = tcTierraValidacion(s4);
        return [f(p)/f(sec),`× ${s4.value(p)}/${s4.value(sec)} (${nombre})`];
      }
      return [f("0204")/f("0205"),`× ${s4.value("0204")}/${s4.value("0205")} (TC de fases)`];
    }
    if (unidad==="V" && unidades.has("V")) {
      if (dirs.some(d=>d.startsWith("31") && !["3106","3107","3109"].includes(d))) return [null,"magnitud de tensión de tierra sin conversión definida"];
      return [f("0202")*1000/f("0203"),`× ${formatoG(f("0202")*1000)}/${s4.value("0203")} (TP)`];
    }
  } catch {
    return [null,"faltan datos de TC/TP para convertir a primario"];
  }
  return [1,""];
}

// Valor que el CSV de DIGSI 4 exige en el campo de destino, según la regla del perfil.
// modo: "primario" o "secundario" (cómo guarda el TEA-X los ajustes); unidad: baseUnit del campo.
function esperadoValidacion(fila, s4, modo, unidad, perfil) {
  const [,origen,regla,tipo,,ajuste] = fila;
  if (perfil==="motor") {
    const off = funcionesConfigS4.find(([a,rx])=>s4.value(a)==="Disabled" && new RegExp(rx).test(tipo));
    if (off) return {estado:"noAplica",detalle:`Función deshabilitada en DIGSI 4 (${off[0]} = Disabled). En DIGSI 5 debe quedar en Mode Off o no instanciada.`,origen:"Disabled"};
  }
  let [valorOrigen,fuente] = evaluarOrigenValidacion(origen,s4);
  if ((regla==="demanda_periodo" || regla==="demanda_actualizacion") && s4.param(origen)) {
    const p = s4.param(origen);
    valorOrigen = `${p.valor} ${p.unidad}`;
  }
  if (valorOrigen===null) return {estado:"sinDato",detalle:fuente==="plano" ? "La regla toma el dato de los planos." : "El archivo de DIGSI 4 (CSV o printout) no trae este dato ("+fuente+").",origen:""};
  let valor;
  try { valor = aplicarReglaValidacion(regla,valorOrigen); }
  catch (e) { return {estado:"revisar",detalle:e.message,origen:valorOrigen}; }
  if (valor===null) {
    if (regla==="umbral_etapa" && valorOrigen==="∞") return {estado:"funcional",detalle:"Umbral ∞ en DIGSI 4: en DIGSI 5 la etapa se desactiva (Mode Off); no hay un infinito numérico.",origen:valorOrigen};
    return {estado:"funcional",detalle:"∞ o valor sin equivalencia numérica. Comprueba que la etapa quede desactivada o bloqueada.",origen:valorOrigen};
  }
  if (regla.startsWith("limitar") && valor!=="∞") {
    const lim = Object.fromEntries([...regla.matchAll(/(min|max)=([-\d.]+)/g)].map(m=>[m[1],Number(m[2])]));
    let x = Number(valor);
    if ("min" in lim && x<lim.min) x = lim.min;
    if ("max" in lim && x>lim.max) x = lim.max;
    valor = formatoG(x);
  }
  let nota = "";
  if (modo==="primario" && valor!=="MAX" && valor!=="∞" && valor.trim()!=="" && Number.isFinite(Number(valor))) {
    const [factor,detalle] = factorPrimarioValidacion(origen,unidad,s4,ajuste);
    if (factor===null) return {estado:"revisar",detalle:"No se puede pasar a primario: "+detalle,origen:valorOrigen};
    if (factor!==1) { valor = formatoG(Number(valor)*factor); nota = "Convertido a primario "+detalle; }
  }
  return {estado:"calculado",valor,origen:valorOrigen,detalle:nota,fuente};
}

// Busca un ajuste igual que TeaxDoc.find_setting (digsi_tools/teax_writer.py).
function buscarAjusteTeax(ajustes, selector, bloque, nombre, n=1) {
  const [rxTipo,rxGrupo,rxNombre] = selector.split("@@").map(c=>new RegExp(c));
  const porDueno = new Map();
  for (const a of ajustes) {
    if (!porDueno.has(a.owner)) porDueno.set(a.owner,[]);
    porDueno.get(a.owner).push(a);
  }
  const funciones = [...porDueno.values()].filter(l=>rxTipo.test(l[0].tipo) && (!rxGrupo || rxGrupo.test(l[0].grupo)) && (!rxNombre || rxNombre.test(l[0].funcion)));
  if (!funciones.length) return {ajuste:null,motivo:"El TEA-X no tiene la función "+selector};
  if (rxGrupo && funciones.length!==1) return {ajuste:null,motivo:`Selector ambiguo: ${funciones.length} funciones`};
  for (const lista of funciones) {
    const hits = lista.filter(a=>a.bloque===bloque && a.ajuste===nombre);
    const orden = [...hits.filter(a=>!a.oculto),...hits.filter(a=>a.oculto)];
    if (orden.length>=n) return {ajuste:orden[n-1],otras:funciones.length-1};
  }
  return {ajuste:null,motivo:`No existe ${bloque} → ${nombre}`};
}

// Deduce si el TEA-X guarda valores primarios o secundarios (TeaxDoc.modo_valores).
function modoValoresTeax(ajustes) {
  const votos = [];
  const valor = (sel,b,n,k=1)=>buscarAjusteTeax(ajustes,sel,b,n,k).ajuste;
  const cercano = (rs,rp,obj)=>{
    const ds = Math.abs(Math.log(rs/obj)), dp = Math.abs(Math.log(rp/obj));
    if (Math.min(ds,dp)>Math.log(2)) return null;
    return ds<dp ? "secundario" : "primario";
  };
  try {
    const thr = valor("3ph_overcurrent","Definite-T 1","Threshold");
    const pri = valor("MUCurrent_3ph","CT 3-phase","Rated primary current");
    const sec = valor("MUCurrent_3ph","CT 3-phase","Rated secondary current");
    const vmax = Number(thr.meta.maxValue), ipri = Number(pri.valor), isec = sec.valor.includes("5") ? 5 : 1;
    if (Number.isFinite(vmax) && ipri>0) {
      const m = cercano(vmax/isec,vmax/ipri,40);
      if (m) votos.push([m,`máximo del umbral 50/51 = ${formatoG(vmax)} A con TC ${formatoG(ipri)}/${isec} A`]);
    }
  } catch { /* sin 50/51 */ }
  try {
    const up = Number(valor("MUVoltage_3ph","VT 3-phase","Rated primary voltage").valor);
    const us = Number(valor("MUVoltage_3ph","VT 3-phase","Rated secondary voltage").valor);
    const th = ajustes.find(a=>/Undervoltage|Overvoltage/.test(a.tipo) && a.ajuste==="Threshold" && a.unidad==="V" && !a.oculto);
    const vmax = Number(th.meta.maxValue);
    if (Number.isFinite(vmax) && up>0 && us>0) {
      const m = cercano(vmax/us,vmax/up,2);
      if (m) votos.push([m,`máximo del umbral de tensión = ${formatoG(vmax)} V con TP ${formatoG(up)}/${formatoG(us)} V`]);
    }
  } catch { /* sin 27/59 */ }
  const modos = new Set(votos.map(v=>v[0]));
  return {modo:modos.size===1 ? [...modos][0] : "desconocido",evidencia:votos.map(v=>v[1]).join("; ") || "sin 50/51 ni 27/59 con rango en el TEA-X"};
}

function mismoValorValidacion(a,b) {
  if (a==null || b==null) return false;
  if (a.trim().toLowerCase()===b.trim().toLowerCase()) return true;
  const [x,y] = [Number(a),Number(b)];
  if (a.trim()==="" || b.trim()==="" || !Number.isFinite(x) || !Number.isFinite(y)) return false;
  return Math.abs(x-y) <= Math.max(5e-5*Math.max(Math.abs(x),Math.abs(y)),1e-9);
}

function compararValidacion(esperado, destino) {
  if (esperado.estado!=="calculado") return esperado.estado;
  if (!destino) return "sinDestino";
  const obs = destino.valor, e = esperado.valor;
  if (mismoValorValidacion(e,obs) || (destino.valorTexto && mismoValorValidacion(e,destino.valorTexto))) return "coincide";
  // El printout de DIGSI 5 redondea al mostrar (9,24 A): basta con caer dentro de la última cifra.
  if (destino.resolucion && Number.isFinite(Number(e)) && Number.isFinite(Number(obs)) && e.trim()!=="" &&
      Math.abs(Number(e)-Number(obs)) < destino.resolucion*(1-1e-9)) return "coincide";
  if (e==="MAX" && destino.meta.maxValue && mismoValorValidacion(destino.meta.maxValue,obs)) return "coincide";
  const [x,y] = [Number(e),Number(obs)];
  if (e.trim()!=="" && obs.trim()!=="" && Number.isFinite(x) && Number.isFinite(y)) {
    const paso = Number(destino.meta.stepSize);
    const [min,max] = [Number(destino.meta.minValue),Number(destino.meta.maxValue)];
    if ((Number.isFinite(min) && destino.meta.minValue!=="" && x<min) || (Number.isFinite(max) && destino.meta.maxValue!=="" && x>max)) return "rango";
    if (paso>0 && Math.abs(x-y)<=paso/2+1e-9) return "paso";
  }
  return "difiere";
}

// Valida todas las reglas del perfil: una fila por regla aplicable.
// Mismos ajustes de selector que migracion_dex (variante avanzada, 27 trifásico y tierra 270x del motor).
function refinarSelectorValidacion(tipo, origen, ajustes, perfil) {
  const tipos = new Set(ajustes.map(a=>a.tipo));
  if (tipo==="Undervoltage" && tipos.has("FNType_Undervoltage_3ph_3pol")) return "^FNType_Undervoltage_3ph_3pol$";
  if (tipo==="3ph_overcurrent" && tipos.has("FNType_3ph_overcurrent_3pol")) return "^FNType_3ph_overcurrent_3pol$";
  if (perfil==="motor" && tipo==="Gnd_overcurrent" && /\b27\d\d\b/.test(origen)) {
    const funciones = new Map();
    for (const a of ajustes) if (!funciones.has(a.owner)) funciones.set(a.owner,a);
    const lista = [...funciones.values()];
    const monofasicas = lista.filter(a=>/^FNType_1ph_overcurrent/.test(a.tipo) && a.tipoGrupo==="FGType_StandardUI_1ph");
    const entrada = lista.filter(a=>a.tipo==="FNType_MUCurrent_1ph");
    if (monofasicas.length===1 && entrada.length===1) return "^"+monofasicas[0].tipo.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")+"$";
    if (tipos.has("FNType_Gnd_overcurrent")) return "^FNType_Gnd_overcurrent_Bas$";
  }
  return tipo;
}

function validarEntrega(s4csv, s5, perfil) {
  const s4 = modeloS4Validacion(s4csv);
  const {modo,evidencia} = s5.modo ? {modo:s5.modo,evidencia:"según el printout de DIGSI 5, Ajustes del equipo → Modo"} : modoValoresTeax(s5.ajustes);
  const filas = [];
  for (const fila of perfilesRevision[perfil]?.reglas || []) {
    const [direcciones,origen,regla,tipoPerfil,bloque,ajuste,n] = fila;
    const tipo = refinarSelectorValidacion(tipoPerfil,origen,s5.ajustes,perfil);
    const destino = buscarAjusteTeax(s5.ajustes,tipo,bloque,ajuste,n);
    const unidad = destino.ajuste?.unidad || "";
    const esperado = modo==="desconocido" && ["A","V"].includes(unidad) ?
      {estado:"revisar",detalle:"No se pudo deducir si el TEA-X está en primario o secundario.",origen:""} :
      esperadoValidacion(fila,s4,modo,unidad,perfil);
    const estado = compararValidacion(esperado,destino.ajuste);
    filas.push({direcciones,origen,regla,tipo,bloque,ajuste,n,esperado,destino:destino.ajuste,motivoDestino:destino.motivo || "",estado});
  }
  const resumen = {};
  for (const f of filas) resumen[f.estado] = (resumen[f.estado] || 0)+1;
  const grupos = s4.grupos.filter(g=>g!=="A");
  return {filas,resumen,modo,evidencia,s4,gruposNoComparables:grupos};
}

if (typeof module!=="undefined") {
  module.exports = {formatoG,normalizarValorS4,modeloS4Validacion,evaluarOrigenValidacion,aplicarReglaValidacion,
    factorPrimarioValidacion,esperadoValidacion,buscarAjusteTeax,refinarSelectorValidacion,modoValoresTeax,compararValidacion,validarEntrega,mismoValorValidacion};
}
