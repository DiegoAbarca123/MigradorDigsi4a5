# Valores de origen y discrepancias con planos

Revisión: 2026-10-21.

La migración predeterminada toma los valores de DIGSI 4. Los planos aportan evidencia de discrepancias y no reemplazan automáticamente esos valores. Las convenciones EESS siguen siendo una opción explícita, desactivada por defecto, y pueden modificar el origen si se habilitan.

## Cambios implementados

- TC de neutro: las reglas leen 0217/0218 y calculan su relación desde DIGSI 4. En el caso 721 conservan **10/1 A**, frente a **50/5 A** de los planos.
- TP: conserva **3300/110 V** del origen. El informe registra los **3300/100 V** leídos en los planos y su fuente.
- 4303: conserva **2 s**, sin elevarlo automáticamente a 3 s.
- 3123: conserva **0,010 A secundarios**, sin reemplazarlo por 0,150 A. En una exportación primaria se escribe la magnitud convertida mediante el TC de origen.
- Flx01: conserva **3600 s**, aunque la referencia no EESS contiene 60 s y la plantilla declara un máximo de 60 s. La admisibilidad queda pendiente; no se afirma que ese valor vaya a ser aceptado por DIGSI 5.
- Se desactiva el redondeo automático al paso de la plantilla durante la migración. Se mantienen las conversiones necesarias de unidades y bases.
- Se indexan los ajustes generales de la aplicación y se escriben valores medios, sincronización, reposición de mínimos/máximos y señalización de perturbaciones desde S4.
- Cuando faltan los ajustes generales verificados, se incorporan desde la referencia mediante una lista acotada, comprobando el bloque, los identificadores y los enumerados. Se usan GUID nuevos. Las diferencias entre revisiones V11 quedan advertidas; otras versiones se rechazan. La operación es experimental hasta comprobar la importación.
- El informe principal incluye el valor S4, el escrito, las diferencias con planos, la fuente de cada hallazgo y el inventario completo de parámetros sin transferencia.

## Resultado de la prueba

Origen: `721-PP-012-M.dex` + `721-PP-012M.csv`. Plantilla independiente: `Siprotec_7SK82.teax` del caso 724. Biblioteca y comparación: `Siprotec_721-PP-012-M.teax`, no EESS. Planos: JSON revisado `ingenieria_planos_revision_20261020.json`.

- **232 reglas aplicadas**, coincidentes con el recálculo desde el origen.
- **10 reglas no aplicables** según la topología/configuración.
- **0 errores de escritura o incorporación estructural** en esta prueba.
- Inventario completo: **246 parámetros**; **177 con reglas de escritura** y **69 sin transferencia directa**. Una regla puede usar varios parámetros y un parámetro puede generar varios destinos; 232 no es el número de parámetros distintos migrados.
- El antiguo subconjunto de auditoría enumera 43 ajustes sin regla. Excluye configuración y funciones flexibles; por eso no debe usarse como cobertura del inventario completo.
- **37 pruebas pasadas y 2 omitidas** por sus condiciones de disponibilidad de archivos.

No es una migración del 100 %. La escritura no demuestra equivalencia funcional completa: quedan parámetros sin correspondencia implementada, rutas y CFC sin trazabilidad completa, y valores que requieren comprobar admisibilidad en DIGSI 5. Las conversiones de infinito a bloqueo de operación se documentan como adaptaciones y no como igualdad numérica.

Los avisos de rango comparan contra los metadatos exportados de la plantilla. Algunos pueden deberse a relaciones TC/TP o a funciones incorporadas desde un archivo en otro modo de valores; no todos demuestran una limitación física del relé. No se modificaron los rangos para ocultar esas discrepancias.

La prueba genera `informe_migracion.html`, `informe_migracion.docx`, `auditoria_ajustes.xlsx`, `cobertura_origen.xlsx` y `pendientes_y_mejoras.md` junto al TEAX. El archivo generado es un resultado de prueba pendiente de validación en DIGSI 5.
