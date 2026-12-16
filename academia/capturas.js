"use strict";

// Capturas propias opcionales. Si guardas una imagen con el nombre indicado en academia/capturas/,
// la Academia la muestra junto al paso. Esa carpeta no se sube al repositorio ni entra en el ZIP:
// las capturas de tu DIGSI son tuyas y pueden mostrar datos de tus proyectos.
const capturasAcademia = {
  "d4-exportar-menu": {archivo:"d4-exportar.png", descripcion:"DIGSI 4 Manager: clic derecho sobre el equipo → Export device.", como:"Captura el menú contextual abierto sobre el equipo."},
  "d4-exportar": {archivo:"d4-exportar-csv.png", descripcion:"Diálogo de exportación de DIGSI 4 con el formato CSV elegido.", como:"Captura el diálogo con el formato y la carpeta de destino."},
  "d4-mlfb": {archivo:"d4-mlfb.png", descripcion:"Propiedades del equipo SIPROTEC 4, pestaña MLFB.", como:"Clic derecho en el equipo → Object properties → MLFB."},
  "d4-primarios": {archivo:"d4-primarios.png", descripcion:"DIGSI 4 mostrando los ajustes en valores secundarios o primarios.", como:"Abre un grupo de ajustes y captura el menú Options."},
  "d4-matriz": {archivo:"d4-matriz.png", descripcion:"Matriz de configuración (Masking I/O) de DIGSI 4.", como:"Captura una zona con disparos asignados a salidas y LED."},
  "teax-exportar-figura": {archivo:"d5-exportar-teax.png", descripcion:"DIGSI 5: exportar un dispositivo a TEA-X.", como:"Clic derecho en el dispositivo → Export → TEA-X."},
  "d5-codigo": {archivo:"d5-codigo-producto.png", descripcion:"DIGSI 5: información del dispositivo con el código de producto.", como:"Abre Device information del dispositivo."},
  "d5-modo-edicion": {archivo:"d5-modo-edicion.png", descripcion:"DIGSI 5: lista Edit mode (Primary / Secondary / Percent).", como:"Abre Settings de una función y despliega Edit mode."},
  "d5-puntos-medida": {archivo:"d5-puntos-medida.png", descripcion:"DIGSI 5: editor Measuring-points routing.", como:"Captura la matriz con los TC y TP conectados."},
  "d5-routing": {archivo:"d5-information-routing.png", descripcion:"DIGSI 5: editor Information routing.", como:"Captura el disparo de una protección y su salida binaria."},
  "d5-comparar-menu": {archivo:"d5-comparar.png", descripcion:"DIGSI 5: resultado de Compare devices.", como:"Compara el dispositivo migrado con la referencia y captura las diferencias."},
  "d5-consistencia": {archivo:"d5-consistencia.png", descripcion:"DIGSI 5: resultado de la comprobación de consistencia.", como:"Ejecuta la comprobación y captura la ventana de resultados."},
  "d5-secuencias": {archivo:"d5-secuencias.png", descripcion:"DIGSI 5: editor de secuencias de prueba.", como:"Captura una secuencia de prueba para la función 50/51."},
};
