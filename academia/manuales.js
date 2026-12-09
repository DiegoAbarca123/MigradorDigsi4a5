"use strict";

// Manuales oficiales que usa la Academia. Los PDF no se incluyen: cada persona los descarga desde Siemens
// y los carga una vez en «Mis manuales». La entrada (ID) es estable; el archivo cambia con cada edición.
// Verificado el 09.12.2026 en support.industry.siemens.com.
const manualesOficiales = {
  sip4sistema: {titulo:"SIPROTEC 4 · Descripción del sistema (DIGSI 4)", documento:"E50417-H1176-C151-B9", edicion:"01.2018", entrada:"109742467", archivo:"SIPROTEC_Manual_B9_en.pdf"},
  digsi4: {titulo:"DIGSI 4 · Start Up", documento:"E50417-G1176-C152-A6", edicion:"10.2015", entrada:"109742482", archivo:"DIGSI_EN.pdf"},
  sj62: {titulo:"SIPROTEC 4 7SJ62/64 · Manual del equipo", documento:"C53000-G1140-C207-8", edicion:"08.2016", entrada:"109743368", archivo:"7SJ62-64_Manual_A8_V044200_us.pdf"},
  teax: {titulo:"APN-C.005 · DIGSI 5 TEA-X Plug-in", documento:"APN-C.005", edicion:"1", entrada:"109795577", archivo:"APN-C.005_DIGSI5_TEA-X_Plugin_en.pdf"},
  digsi5: {titulo:"DIGSI 5 · Ayuda (Software Description)", documento:"C53000-D5040-C001-X", edicion:"03.2026", entrada:"109742461", archivo:"DIGSI5_Onlinehelp_enUS.pdf"},
  operacion: {titulo:"SIPROTEC 5 · Operación", documento:"C53000-G5040-C003-R", edicion:"03.2026, V11.00", entrada:"109742321", archivo:"SIP5_Operating_V11.00_Manual_C003-R_en.pdf"},
  sk82: {titulo:"SIPROTEC 5 7SK82/85 · Protección de motor", documento:"C53000-G5040-C024-N", edicion:"04.2026, V11.00", entrada:"109742390", archivo:"SIP5_7SK82-85_V11.00_Manual_C024-N_en.pdf"},
};

function urlManual(id) {
  const m = manualesOficiales[id];
  return `https://support.industry.siemens.com/cs/attachments/${m.entrada}/${m.archivo}`;
}

function fichaManual(id) {
  return `https://support.industry.siemens.com/cs/document/${manualesOficiales[id].entrada}`;
}
