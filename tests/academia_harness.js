// Ejecuta en Node las funciones puras de la Academia para las pruebas de paridad con Python.
// Entrada (stdin, JSON): {csv: texto, pares: [[regla, valor]], filas: [{fila, modo, unidad, perfil}]}
"use strict";
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const raiz = path.join(__dirname, "..", "academia");
const contexto = vm.createContext({console, TextDecoder});
for (const archivo of ["perfiles-revision.js", "lectura-revision.js", "validacion.js"]) {
  // Las declaraciones const de nivel superior no pasan al contexto: se exponen como globalThis.
  const codigo = fs.readFileSync(path.join(raiz, archivo), "utf8")
    .replace(/^(const|let) (\w+) =/gm, "globalThis.$2 =")
    .replace(/^if \(typeof module[\s\S]*$/m, "");
  vm.runInContext(codigo, contexto, {filename: archivo});
}

const entrada = JSON.parse(fs.readFileSync(0, "utf8"));
const salida = {reglas: [], filas: []};
for (const [regla, valor] of entrada.pares || []) {
  try { salida.reglas.push(contexto.aplicarReglaValidacion(regla, valor)); }
  catch (e) { salida.reglas.push("ERROR"); }
}
if (entrada.csv) {
  const s4 = contexto.modeloS4Validacion(contexto.leerCsvRevision(entrada.csv));
  for (const {fila, modo, unidad, perfil} of entrada.filas) {
    const r = contexto.esperadoValidacion(fila, s4, modo, unidad, perfil);
    salida.filas.push(r.estado === "calculado" ? r.valor : r.estado);
  }
}
process.stdout.write(JSON.stringify(salida));
