"use strict";

// Lee el printout PDF de DIGSI 4 (impresión de ajustes) y devuelve lo mismo que leerCsvRevision:
// {equipo, modelo, ajustes:[{linea, direccion, nombre, valor, grupo, seccion, base, clave}], idioma, origen:"printout"}.
// Las tablas del printout tienen columnas No. / Settings / Value / Group; se reconstruyen por la posición de cada palabra.

const gruposPrintoutS4 = new Set(["All","Todos","todos","Todo","todo","A","B","C","D"]);

async function lineasPrintoutS4(doc) {
  const paginas = [];
  for (let n=1;n<=doc.numPages;n++) {
    const pagina = await doc.getPage(n);
    const {items} = await pagina.getTextContent();
    const palabras = [];
    for (const it of items) {
      const texto = it.str.normalize("NFC");
      if (!texto.trim()) continue;
      // Un mismo trozo puede traer varias palabras: se reparten por ancho proporcional.
      const ancho = it.width / Math.max(texto.length,1);
      for (const m of texto.matchAll(/\S+/g)) {
        palabras.push({x:it.transform[4]+m.index*ancho,y:it.transform[5],w:m[0].length*ancho,t:m[0]});
      }
    }
    palabras.sort((a,b)=>b.y-a.y || a.x-b.x);
    const lineas = [];
    for (const p of palabras) {
      const ultima = lineas.at(-1);
      if (ultima && Math.abs(ultima.y-p.y)<=2.5) ultima.palabras.push(p);
      else lineas.push({y:p.y,palabras:[p],pagina:n});
    }
    for (const l of lineas) {
      l.palabras.sort((a,b)=>a.x-b.x);
      l.texto = l.palabras.map(p=>p.t).join(" ");
    }
    // Cabecera repetida en cada página (nombre _prn_, SIMATIC, ruta del proyecto, fecha) y pie "Page N of M".
    const marcas = lineas.filter(l=>/_prn_\d|^SIMATIC\b/.test(l.texto)).map(l=>l.y);
    const techo = marcas.length ? Math.min(...marcas)-2 : Infinity;
    paginas.push(lineas.filter(l=>l.y<techo && !/^(Page \d+ of \d+|Página \d+ de \d+)$/.test(l.texto)));
  }
  return paginas;
}

async function leerPrintoutS4Revision(datos) {
  const pdfjs = await pdfjsAcademia();
  const doc = await pdfjs.getDocument({data:new Uint8Array(datos)}).promise;
  const paginas = await lineasPrintoutS4(doc);
  const todas = paginas.flat();
  const inicio = todas.slice(0,60).map(l=>l.texto);
  const iMlfb = inicio.findIndex(t=>/^MLFB:/.test(t));
  if (iMlfb<0 || !inicio.some(t=>/^(Parameter-set version|Versión del juego de parámetros):/.test(t))) {
    throw new Error("El PDF no parece un printout de DIGSI 4 (falta la cabecera con MLFB y versión de parámetros).");
  }
  // En inglés el valor va en la misma línea; en el printout en español, en la línea siguiente.
  const tras = (...etiquetas)=>{
    for (const etiqueta of etiquetas) {
      const i = inicio.findIndex(t=>t.startsWith(etiqueta+":"));
      if (i<0) continue;
      return inicio[i].slice(etiqueta.length+1).trim() || (inicio[i+1] || "").trim();
    }
    return "";
  };
  const modelo = tras("MLFB").replace(/\s+/g,"");
  const equipo = (inicio[iMlfb-1] || "").split("/").at(-1).trim();
  const base = /primar/i.test(tras("Setting values in","Valores de ajuste en")) ? "Primary Values" : "Secondary Values";
  const ajustes = [];
  let tabla = null, seccion = "", capitulo = "", fila = null, numero = 0;

  const cerrarFila = ()=>{
    if (!fila) return;
    const valor = fila.valor.join(" ").trim();
    // En el CSV, todo el capítulo "Settings groups" cuelga de "Setting Group A", también lo marcado "All" en el printout.
    if (!fila.grupo && tabla.conGrupo && /^(Settings groups|Grupos? de par)/i.test(capitulo)) fila.grupo = "A";
    if (valor) {
      const direccion = fila.direccion;
      ajustes.push({linea:++numero,direccion,nombre:fila.nombre.join(" ").trim(),valor,grupo:fila.grupo,seccion,
        base:tabla.conGrupo ? base : "",clave:direccion.toUpperCase(),pagina:fila.pagina});
    }
    fila = null;
  };
  const repartir = (palabras,destino)=>{
    for (const p of palabras) (p.x >= tabla.valorX-2 ? destino.valor : destino.nombre).push(p.t);
  };

  for (const lineasPagina of paginas) {
    for (const linea of lineasPagina) {
      const t = linea.texto;
      const cabecera = linea.palabras.map(p=>p.t);
      if (/^(No\.|Nº|N°|No)$/.test(cabecera[0]) && (cabecera.includes("Value") || cabecera.includes("Scope") || cabecera.includes("Valor"))) {
        cerrarFila();
        const x = nombre=>linea.palabras.find(p=>p.t===nombre)?.x;
        tabla = {grupoX:x("Group") ?? x("Grupo") ?? Infinity,valorX:Infinity,conGrupo:cabecera.includes("Group") || cabecera.includes("Grupo"),
          valorCabecera:x("Value") ?? x("Scope") ?? x("Valor"),filas:[]};
        continue;
      }
      if (/^(Group|Grupo) .*; ?(Group|Grupo) /.test(t)) { cerrarFila(); seccion = t.replace(/^(Group|Grupo) /,"").replace(/; ?(Group|Grupo) /," → "); tabla = null; continue; }
      // Título numerado ("7.3 Group …", "9 Settings groups"): cierra la tabla; sus líneas partidas se ignoran hasta la próxima cabecera.
      if (/^\d{1,2}(\.\d+)*$/.test(cabecera[0]) && linea.palabras[0].x<100) {
        cerrarFila(); tabla = null;
        const resto = cabecera.slice(1).join(" ");
        if (!cabecera[0].includes(".")) capitulo = resto;
        if (/^(Group|Grupo) .*; ?(Group|Grupo) /.test(resto)) seccion = resto.replace(/^(Group|Grupo) /,"").replace(/; ?(Group|Grupo) /," → ");
        continue;
      }
      if (!tabla) continue;
      let palabras = [...linea.palabras];
      const dir = palabras[0].x<110 && /^(\d{4}[A-Z]?|Flx)$/.test(palabras[0].t) ? palabras.shift() : null;
      let grupo = "";
      const ultima = palabras.at(-1);
      if (tabla.conGrupo && ultima && gruposPrintoutS4.has(ultima.t) && ultima.x >= tabla.grupoX-25) {
        grupo = /^(All|todos?)$/i.test(ultima.t) ? "" : ultima.t;
        palabras.pop();
      }
      if (dir) {
        cerrarFila();
        let direccion = dir.t;
        if (direccion==="Flx" && /^\d+A?$/.test(palabras[0]?.t || "")) direccion += " "+palabras.shift().t;
        // El valor empieza tras el mayor hueco entre palabras; se fija por tabla con la primera fila que lo muestre.
        if (tabla.valorX===Infinity && palabras.length>1) {
          let mejor = 0, corte = Infinity;
          for (let i=1;i<palabras.length;i++) {
            const hueco = palabras[i].x-(palabras[i-1].x+palabras[i-1].w);
            if (hueco>mejor) { mejor = hueco; corte = palabras[i].x; }
          }
          if (mejor>8) tabla.valorX = Math.min(corte,tabla.valorCabecera ?? corte);
        }
        fila = {direccion,nombre:[],valor:[],grupo,pagina:linea.pagina};
        repartir(palabras,fila);
      } else if (/^(Función flexible|Flexible function)/i.test(t)) {
        // Fila "Función flexible / Flx 01" de la capacidad de funciones: no es un ajuste.
        cerrarFila();
      } else if (fila) {
        if (grupo && !fila.grupo) fila.grupo = grupo;
        repartir(palabras,fila);
      }
    }
  }
  cerrarFila();
  if (!ajustes.length) throw new Error("No se encontraron tablas de ajustes (No. / Settings / Value) en el printout.");
  const idioma = todas.some(l=>/Capacidad de función|Datos de la planta|Función (no )?disponible|Activar función/.test(l.texto)) ? "es" : "en";
  return {equipo,modelo,ajustes,idioma,origen:"printout",paginas:doc.numPages};
}

// ---------------------------------------------------------------------------------------------
// Printout PDF de DIGSI 5 (TIA Portal) como destino. Devuelve lo mismo que leerTeaxRevision.
// La sección «Parámetros» trae cada ajuste con su número completo (visibleUniqueId del TEA-X:
// <id del bloque>.<parámetro>), su nombre y su valor en el idioma de DIGSI. diccionario-s5.js
// (generar_diccionario_s5.py) traduce número y nombres a la estructura en inglés del TEA-X.
// Mismo algoritmo que leer_printout_s5 en Python.

const idPrintoutS5 = /^\d+(\.\d+)+$/;
const cabecerasPrintoutS5 = {numero:/^(Número|Number|No\.)$/, parametros:/^(Parámetros|Parameters?)$/, valor:/^(Valor|Value)$/};
const grupoPrintoutS5 = /(Todo|All|Grup\. parámetros (\d+)|Settings group (\d+))\s*:\s*/;

async function lineasPrintoutS5(doc) {
  const paginas = [];
  for (let n=1;n<=doc.numPages;n++) {
    const pagina = await doc.getPage(n);
    const alto = pagina.getViewport({scale:1}).height;
    const {items} = await pagina.getTextContent();
    const trozos = items.filter(it=>it.str.trim()).map(it=>{
      const tam = Math.hypot(it.transform[2],it.transform[3]);
      return {x:it.transform[4],y:alto-it.transform[5]-tam,w:it.width,tam,t:it.str.normalize("NFC")};
    }).sort((a,b)=>a.y-b.y || a.x-b.x);
    const lineas = [];
    for (const p of trozos) {
      const l = lineas.at(-1);
      if (l && Math.abs(l.y-p.y)<=2) l.trozos.push(p); else lineas.push({y:p.y,trozos:[p]});
    }
    for (const l of lineas) {
      l.trozos.sort((a,b)=>a.x-b.x);
      l.celdas = [];
      for (const p of l.trozos) {
        const c = l.celdas.at(-1);
        if (c && p.x-(c.x+c.w) < 4) { c.t += (p.x-(c.x+c.w) > 0.5 ? " " : "")+p.t; c.w = p.x+p.w-c.x; }
        else l.celdas.push({x:p.x,w:p.w,tam:p.tam,t:p.t});
      }
      for (const c of l.celdas) c.t = c.t.replace(/\s+/g," ").trim();
    }
    paginas.push(lineas);
  }
  return paginas;
}

function valoresPorGrupoS5(texto) {
  const partes = texto.split(grupoPrintoutS5);
  if (partes.length===1) return {"*":texto.trim()};
  const out = {};
  for (let i=1;i<partes.length;i+=4) out[/^(Todo|All)$/.test(partes[i]) ? "*" : partes[i+1] || partes[i+2]] = (partes[i+3] || "").trim();
  return out;
}

function tablaPrintoutS5(paginas) {
  const filas = [], info = {};
  let nivel1 = "", nivel2 = "", titulo = new Map();
  for (const lineas of paginas) {
    let tabla = null;
    for (const l of lineas) {
      for (const c of l.celdas) if (c.tam > 14) titulo.set(c.t,(titulo.get(c.t) || 0)+1);
      if (l.y < 70) continue;
      const celdas = l.celdas.filter(c=>c.tam <= 12.5);
      if (!celdas.length) continue;
      const tipo = c=>Object.keys(cabecerasPrintoutS5).find(k=>cabecerasPrintoutS5[k].test(c.t));
      const cab = Object.fromEntries(celdas.filter(tipo).map(c=>[tipo(c),c.x]));
      if (Object.keys(cab).length>=2 && Object.keys(cab).length===celdas.length) {
        tabla = "numero" in cab ? {nombre:cab.parametros,valor:cab.valor} :
          "parametros" in cab && "valor" in cab ? {ajustes:cab.valor} : null;
        continue;
      }
      const [primera] = celdas;
      if (primera.x < 100 && celdas.length===1 && !idPrintoutS5.test(primera.t)) {
        if (primera.tam > 10.5) { nivel1 = primera.t; nivel2 = ""; } else nivel2 = primera.t;
        tabla = null;
        continue;
      }
      if (!tabla) continue;
      if (tabla.ajustes) {
        const valor = celdas.find(c=>c.x >= tabla.ajustes-5);
        if (primera.x < tabla.ajustes-5 && valor && !(primera.t in info)) info[primera.t] = valor.t;
        continue;
      }
      for (const c of celdas) {
        if (c.x < tabla.nombre-5 && idPrintoutS5.test(c.t)) filas.push({id:c.t,nombre:"",valor:"",y:l.y,n1:nivel1,n2:nivel2});
        else if (filas.length && l.y-filas.at(-1).y < 30 && c.x >= tabla.nombre-5) {
          const f = filas.at(-1), campo = c.x < tabla.valor-5 ? "nombre" : "valor";
          f[campo] = (f[campo]+" "+c.t).trim();
        }
      }
    }
  }
  return {filas,info,titulo:[...titulo].sort((a,b)=>b[1]-a[1])[0]?.[0] || ""};
}

const prefijosUnidadS5 = {k:1e3,M:1e6,G:1e9,m:1e-3,"µ":1e-6};
const aliasUnidadS5 = {"I/InObj":["I/IrObj"],"día(s)":["day(s)"],"Períodos":["periods","cycles"],"Baud":[""]};
const tiemposUnidadS5 = {"min|s":60,"h|s":3600,"ms|s":1e-3,"s|ms":1e3,"min|ms":6e4};

// Pasa un número mostrado (MVA, kV, %, min) a la unidad base del TEA-X. null si no se sabe convertir.
function factorUnidadS5(unidad, base) {
  if (unidad===base || !unidad || aliasUnidadS5[unidad]?.includes(base)) return 1;
  if (base && unidad.endsWith(base) && unidad.slice(0,-base.length) in prefijosUnidadS5) return prefijosUnidadS5[unidad.slice(0,-base.length)];
  if (unidad==="%" && base==="") return 0.01;
  return tiemposUnidadS5[unidad+"|"+base] ?? null;
}

function valorPrintoutS5(texto, clave, base) {
  const d = diccionarioS5;
  const exacto = d.valores[clave+"|"+texto];
  if (exacto) return {valor:exacto[0],valorTexto:exacto[1],resolucion:0};
  const m = texto.match(/^(-?\d+(?:[.,]\d+)?)\s*(.*)$/);
  if (m) {
    const numero = m[1].replace(",",".");
    const factor = factorUnidadS5(m[2].trim(),base);
    if (factor!==null) {
      const decimales = numero.includes(".") ? numero.split(".")[1].length : 0;
      return {valor:String(Number((Number(numero)*factor).toPrecision(12))),valorTexto:"",resolucion:0.5*10**-decimales*Math.abs(factor)};
    }
  }
  const global = d.valoresGlobales[texto];
  if (global) return {valor:global[0],valorTexto:global[1],resolucion:0};
  return {valor:texto,valorTexto:"",resolucion:0};
}

// Dueño (función o grupo) en inglés: por su id; si el equipo tiene otra instancia (Interruptor 2 en vez
// de 1), por el título del printout con el número cambiado.
function duenoPrintoutS5(familia, duenoId, titulo) {
  const d = diccionarioS5;
  const directo = d.duenos[familia+"|"+duenoId];
  if (directo) return directo;
  if (d.encabezados[titulo]) return d.duenos[d.encabezados[titulo].join("|")];
  // Otra instancia del mismo tipo: el id difiere solo en la última cifra de un tramo (201 → 202, 11.931 → 11.932).
  const tramos = duenoId.split(".");
  for (const [clave,valor] of Object.entries(d.duenos)) {
    const [fam,id] = clave.split("|");
    const otros = id.split(".");
    if (fam!==familia || !id || otros.length!==tramos.length) continue;
    const distintos = tramos.map((t,i)=>[t,otros[i]]).filter(([a,b])=>a!==b);
    if (distintos.length!==1) continue;
    const [nuevo,viejo] = distintos[0];
    if (nuevo.slice(0,-1)!==viejo.slice(0,-1)) continue;
    const salto = Number(nuevo.at(-1))-Number(viejo.at(-1));
    const cambiar = nombre=>nombre.replace(/(\d+)$/,n=>String(Number(n)+salto));
    const nivelGrupo = distintos[0]===undefined ? false : tramos.indexOf(nuevo)===0;
    return [valor[0],nivelGrupo && valor[1]!==valor[2] ? valor[1] : cambiar(valor[1]),nivelGrupo ? cambiar(valor[2]) : valor[2],valor[3]];
  }
  const plantilla = t=>t.replace(/\d+/g,"#");
  const numeros = (titulo.split(" \\")[0].match(/\d+/g) || []);
  for (const [t,ref] of Object.entries(d.encabezados)) {
    if (plantilla(t)!==plantilla(titulo) || ref[0]!==familia) continue;
    const base = d.duenos[ref.join("|")];
    if (!base) continue;
    const viejos = (t.split(" \\")[0].match(/\d+/g) || []);
    const cambiar = nombre=>viejos.length===1 && numeros.length===1 ? nombre.replace(new RegExp(viejos[0]+"$"),numeros[0]) : nombre;
    return [base[0],base[3] ? (base[1]===base[2] ? cambiar(base[1]) : base[1]) : base[1],cambiar(base[2]),base[3]];
  }
  return null;
}

async function leerPrintoutS5Revision(datos) {
  if (typeof diccionarioS5==="undefined") await cargarScriptAcademia("diccionario-s5.js");
  const pdfjs = await pdfjsAcademia();
  const doc = await pdfjs.getDocument({data:new Uint8Array(datos)}).promise;
  const paginas = await lineasPrintoutS5(doc);
  const inicio = paginas.slice(0,2).flat().flatMap(l=>l.celdas.map(c=>c.t));
  if (!inicio.some(t=>/Totally Integrated|Automation Portal/.test(t))) {
    throw new Error("El PDF no parece un printout de DIGSI 5 (falta la cabecera de TIA Portal).");
  }
  const {filas,info,titulo} = tablaPrintoutS5(paginas);
  const todas = paginas.flat().flatMap(l=>l.celdas.map(c=>c.t));
  const tras = etiquetas=>{ const i = todas.findIndex(t=>etiquetas.includes(t)); return i>=0 ? todas[i+1] || "" : ""; };
  const modelo = tras(["Tipo","Type"]);
  if (!filas.length || !/^7[A-Z]{2}\d/.test(modelo)) throw new Error("No se encontró la sección «Parámetros» (Número / Parámetros / Valor) del printout de DIGSI 5.");
  const d = diccionarioS5, familia = modelo.slice(0,4);
  const porSufijo = new Map();
  for (const [k,v] of Object.entries(d.bloques)) {
    const s = k.split("|")[1];
    porSufijo.set(s,porSufijo.has(s) ? null : [k.split("|")[0],v]);
  }
  const ajustes = [];
  let sinTraducir = 0;
  for (const f of filas) {
    const partes = f.id.split(".");
    const sufijo = partes.slice(-2).join(".");
    const duenoId = partes.slice(0,-2).join(".");
    const dueno = duenoPrintoutS5(familia,duenoId,f.n1);
    let tipo = dueno?.[0] || "", bloque = d.bloques[tipo+"|"+sufijo];
    if (!bloque && porSufijo.get(sufijo)) {
      const [t,b] = porSufijo.get(sufijo);
      if (!dueno || t===tipo) { tipo = t; bloque = b; }
    }
    if (!dueno || !bloque) sinTraducir++;
    const grupos = valoresPorGrupoS5(f.valor);
    const texto = grupos["1"] ?? grupos["*"] ?? "";
    const base = bloque?.[2] || "";
    const v = valorPrintoutS5(texto,tipo+"|"+sufijo,base);
    const meta = bloque?.[3]?.enumName ? {enumName:bloque[3].enumName} : {};
    const ruta = [dueno?.[2],dueno?.[1],bloque?.[0],bloque?.[1] || f.nombre].filter(Boolean).join(" → ");
    ajustes.push({id:f.id,owner:duenoId || "aplicacion",tipo,funcion:dueno ? dueno[1] : f.n1,grupo:dueno?.[2] || "",tipoGrupo:dueno?.[3] || "",
      bloque:bloque?.[0] || f.n2,ajuste:bloque?.[1] || f.nombre,ruta:ruta+` (printout: ${f.nombre})`,
      valorMostrado:Object.entries(grupos).map(([g,t])=>`${g==="*" ? "Todos" : "Grupo "+g} · ${t}`).join(" / "),
      unidad:base,conexion:undefined,oculto:!!bloque?.[4],valor:v.valor,valorTexto:v.valorTexto,resolucion:v.resolucion,
      meta,grupos:Object.keys(grupos).filter(g=>g!=="*").length || 1,nombreOrigen:f.nombre});
  }
  // «Activación grupo parám.» sale en la tabla de ajustes del equipo, sin número.
  const activo = info["Activación grupo parám."] || info["Activat. of settings group"];
  const app = ajustes.find(a=>a.tipo.endsWith("#aplicacion"));
  if (activo && app && !ajustes.some(a=>a.tipo===app.tipo && a.ajuste==="Activat. of settings group")) {
    const n = activo.match(/\d+/)?.[0] || "1";
    ajustes.push({...app,id:"",bloque:"General",ajuste:"Activat. of settings group",ruta:"General → Activat. of settings group (printout: Ajustes del equipo)",
      valorMostrado:activo,unidad:"",valor:"settingsGroup"+n,valorTexto:"",resolucion:0,meta:{},grupos:1,nombreOrigen:"Activación grupo parám."});
  }
  const modo = info.Modo || info.Mode || tras(["Modo","Mode"]) || "";
  return {ajustes,modelo,nombre:titulo,version:tras(["Versión de configuración","Configuration version"]),
    base:/prim/i.test(modo) ? "primary" : "secondary",modo:/prim/i.test(modo) ? "primario" : /sec/i.test(modo) ? "secundario" : "",
    origen:"printout",paginas:doc.numPages,sinTraducir,codigo:tras(["Código de producto","Product code"])};
}
