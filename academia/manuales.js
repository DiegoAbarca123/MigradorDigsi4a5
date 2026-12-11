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
  // Resto de equipos del proyecto (EB0–EB2): alimentadores 7SJ80 → 7SX800, transformadores 7UT63 → 7UT8x, 7SJ64 → 7SJ85.
  sj80: {titulo:"SIPROTEC Compact 7SJ80 · Manual del equipo", documento:"E50417-G1140-C343-A9", edicion:"11.2019, V4.78", entrada:"109742521", archivo:"7SJ80xx_Manual_A9_V990903_us.pdf"},
  ut6: {titulo:"SIPROTEC 4 7UT6x · Protección diferencial", documento:"C53000-G1176-C145-8", edicion:"05.2016, V4.7", entrada:"109743415", archivo:"7UT6x_Manual_A5_V040400_en.pdf"},
  sx800: {titulo:"SIPROTEC 5 Compact 7SX800 · Protección universal", documento:"C53000-G5340-C003-D", edicion:"10.2026, V11.50", entrada:"109799059", archivo:"SIP5CC_7SX800_V11.50_Manual_C003-D_en.pdf"},
  sj82: {titulo:"SIPROTEC 5 7SJ82/85 · Protección de sobreintensidad", documento:"C53000-G5040-C017-R", edicion:"04.2026, V11.00", entrada:"109742384", archivo:"SIP5_7SJ82-85_V11.00_Manual_C017-R_en.pdf"},
  ut8: {titulo:"SIPROTEC 5 7UT82/85/86/87 · Protección diferencial de transformador", documento:"C53000-G5040-C016-R", edicion:"04.2026, V11.00", entrada:"109742405", archivo:"SIP5_7UT82-85-86-87_V11.00_Manual_C016-R_en.pdf"},
};

function urlManual(id) {
  const m = manualesOficiales[id];
  return `https://support.industry.siemens.com/cs/attachments/${m.entrada}/${m.archivo}`;
}

function fichaManual(id) {
  return `https://support.industry.siemens.com/cs/document/${manualesOficiales[id].entrada}`;
}
