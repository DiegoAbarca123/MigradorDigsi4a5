"use strict";

function leerTextoRevision(buffer) {
  const bytes = new Uint8Array(buffer);
  if (bytes[0] === 255 && bytes[1] === 254) return new TextDecoder("utf-16le").decode(bytes);
  if (bytes[0] === 254 && bytes[1] === 255) return new TextDecoder("utf-16be").decode(bytes);
  try {
    return new TextDecoder("utf-8",{fatal:true}).decode(bytes);
  } catch {
    return new TextDecoder("windows-1252").decode(bytes);
  }
}

function celdasRevision(linea) {
  return [...(";" + linea).matchAll(/;(?:"((?:[^"]|"")*)"|([^;]*))/g)]
    .map(m=>(m[1]?.replaceAll('""','"') ?? m[2]).trim());
}

function leerCsvRevision(texto) {
  const ajustes = [];
  let equipo = "", modelo = "", seccion = "", grupo = "", base = "", matriz = false, esperaTitulo = false;
  const idioma = /^(Grupo [A-D] de par|Ordenaci|Capacidad de funci)/m.test(texto) ? "es" : "en";
  for (const [i,linea] of texto.split(/\r?\n/).entries()) {
    const limpio = linea.trim();
    if (!limpio || limpio.startsWith("%")) continue;
    if (!limpio.startsWith(";")) {
      if (/^(Device|Equipo):/i.test(limpio)) {
        equipo = celdasRevision(limpio)[1] || "";
        continue;
      }
      const g = limpio.match(/^(?:Setting Group ([A-D])|Grupo ([A-D]) de parámetros)$/i);
      if (g) {
        grupo = (g[1] || g[2]).toUpperCase();
        matriz = false;
        esperaTitulo = true;
        seccion = limpio;
        base = "";
        continue;
      }
      const escala = limpio.match(/\s*\((Secondary Values|Primary Values|Valores secundarios|Valores primarios)\)$/i);
      const titulo = escala ? limpio.slice(0,escala.index) : limpio;
      const canonico = Object.hasOwn(aliasRevisionS4.seccion,titulo) ? aliasRevisionS4.seccion[titulo] : titulo;
      // Igual que digsi_tools/digsi4_csv.py: estas secciones nunca pertenecen a un grupo de ajustes.
      if (!esperaTitulo || /^(Interfaces|Additional Functions|Device Configuration|Power System Data 1|Oscillographic Fault Records|Device)$/.test(canonico)) grupo = "";
      matriz = canonico === "Masking I/O (Configuration Matrix)" || (matriz && esperaTitulo);
      esperaTitulo = canonico === "Masking I/O (Configuration Matrix)";
      seccion = titulo;
      base = escala?.[1] || "";
      continue;
    }
    const [,direccion,nombre,valor] = celdasRevision(limpio);
    if (nombre === "MLFB") modelo = valor || "";
    if (!matriz && direccion && nombre && valor && /^(\d{3,5}[A-Z]?|Flx \d+A?)$/i.test(direccion)) {
      const detalleFlx = Object.hasOwn(aliasRevisionS4.flx,nombre) ? aliasRevisionS4.flx[nombre] : nombre;
      const clave = /^Flx/i.test(direccion) ? direccion + ":" + detalleFlx : direccion.toUpperCase();
      ajustes.push({linea:i+1,direccion,nombre,valor,grupo,seccion,base,clave});
    }
  }
  if (!ajustes.length) throw new Error("El CSV debe ser una exportación de ajustes de DIGSI 4, con direcciones y valores separados por punto y coma.");
  return {equipo,modelo,ajustes,idioma};
}

function leerTeaxRevision(texto) {
  if (/<!DOCTYPE/i.test(texto)) throw new Error("Selecciona una exportación TEA-X sin declaración DOCTYPE.");
  const xml = new DOMParser().parseFromString(texto,"application/xml");
  const nodos = tipo=>[...xml.getElementsByTagNameNS("*",tipo)];
  if (xml.documentElement.localName !== "TEA-X_Document" || nodos("parsererror").length) {
    throw new Error("El archivo de destino debe ser un TEA-X XML válido.");
  }
  const aplicaciones = nodos("FunctionalApplication");
  if (aplicaciones.length !== 1) {
    throw new Error("Exporta únicamente el dispositivo que vas a revisar desde DIGSI 5. El TEA-X debe contener una sola aplicación funcional.");
  }
  const atributo = (n,k)=>n?.getAttribute(k) || "";
  const nombre = n=>atributo(n,"displayName") || atributo(n,"internalName");
  const enumerados = new Map(nodos("EnumType").map(n=>[atributo(n,"name"),new Map([...n.children]
    .filter(v=>v.localName==="EnumValue").map(v=>[atributo(v,"internalName"),atributo(v,"displayName")]))]));
  const puntos = new Map(nodos("MeasuringPoint").map(n=>[atributo(n,"fnRef"),atributo(n,"connectionType")]));
  const ajustes = [];
  for (const e of nodos("Setting")) {
    const bloque = e.parentElement;
    let fn, fg, app;
    for (let nodo=bloque;nodo;nodo=nodo.parentElement) {
      if (nodo.localName === "Function" && !fn) fn = nodo;
      if (nodo.localName === "FunctionGroup" && !fg) fg = nodo;
      if (nodo.localName === "FunctionalApplication") { app = nodo; break; }
    }
    const grupos = [...e.children].filter(g=>g.localName==="Group");
    if (!grupos.length || !app) continue;
    const owner = fn || fg || app;
    const enumValores = enumerados.get(atributo(e,"type"));
    const valor = atributo(grupos[0],"value");
    const visible = enumValores?.get(valor);
    const meta = Object.fromEntries([...([...e.children].find(c=>c.localName==="MetaData")?.attributes || [])].map(a=>[a.name,a.value]));
    const valorMostrado = grupos.map(g=>{
      const valor = atributo(g,"value");
      const visible = enumValores?.get(valor);
      return `Grupo ${atributo(g,"index") || "—"} · ${visible && visible!==valor ? visible+" ["+valor+"]" : valor || "sin valor"}`;
    }).join(" / ");
    const tipo = atributo(owner,"applicationLibItemName") + (fn ? "" : fg ? "#grupo" : "#aplicacion");
    const b = bloque?.localName === "FunctionBlock" ? atributo(bloque,"displayName") : "";
    const ajuste = atributo(e,"displayName");
    const ruta = [nombre(fg), fn ? nombre(fn) : "", b, nombre(e)].filter(Boolean).join(" → ");
    ajustes.push({id:atributo(e,"visibleUniqueId"),owner:atributo(owner,"id"),tipo,funcion:atributo(fn || owner,"displayName"),
      grupo:atributo(fg,"displayName"),tipoGrupo:fg ? atributo(fg,"applicationLibItemName") : "",bloque:b,ajuste,ruta,valorMostrado,unidad:atributo(e,"baseUnit"),
      conexion:puntos.get(atributo(owner,"id")),oculto:atributo(e,"isVisible")==="false",
      valor,valorTexto:visible && visible!==valor ? visible : "",meta,grupos:grupos.length});
  }
  if (!ajustes.length) throw new Error("El TEA-X no contiene valores de ajuste legibles en su aplicación funcional.");
  const equipos = nodos("HardwareUnit").filter(n=>/^7[A-Z]{2}\d/i.test(atributo(n,"productCode")));
  const [equipo] = equipos;
  const producto = atributo(equipo,"productCode");
  const version = atributo(aplicaciones[0],"applicationLibItemVersion");
  const base = atributo(aplicaciones[0].parentElement,"settingMode");
  return {ajustes,modelo:producto.split("-")[0] || nombre(equipo),nombre:nombre(equipo),version,base};
}

function claveDireccionRevision(direccion) {
  return direccion.replace(/^0+(?=\d)/,"").toLowerCase();
}

function indexarSugerenciasRevision(perfil, ajustes) {
  const indice = new Map();
  const porNombre = new Map();
  for (const ajuste of ajustes) {
    const clave = ajuste.bloque+"\0"+ajuste.ajuste;
    if (!porNombre.has(clave)) porNombre.set(clave,[]);
    porNombre.get(clave).push(ajuste);
  }
  for (const [direcciones,origen,regla,tipo,bloque,ajuste,n] of perfilesRevision[perfil]?.reglas || []) {
    const [tipoRx,grupoRx,funcionRx] = tipo.split("@@").map(c=>new RegExp(c));
    const porInstancia = new Map();
    for (const item of porNombre.get(bloque+"\0"+ajuste) || []) {
      if (!tipoRx.test(item.tipo) || (grupoRx && !grupoRx.test(item.grupo)) || (funcionRx && !funcionRx.test(item.funcion))) continue;
      if (!porInstancia.has(item.owner)) porInstancia.set(item.owner,[]);
      porInstancia.get(item.owner).push(item);
    }
    const candidatos = [...porInstancia.values()].map(a=>a.sort((x,y)=>Number(x.oculto)-Number(y.oculto))[n-1]).filter(Boolean);
    for (const direccion of new Set(direcciones.map(claveDireccionRevision))) {
      if (!indice.has(direccion)) indice.set(direccion,[]);
      indice.get(direccion).push({direcciones,origen,regla,tipo,bloque,ajuste,candidatos});
    }
  }
  return indice;
}
