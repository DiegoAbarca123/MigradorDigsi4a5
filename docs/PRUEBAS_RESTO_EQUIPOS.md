# Pruebas de migración: resto de equipos

Pruebas experimentales sobre los archivos facilitados. Ningún resultado queda aprobado para puesta en servicio: no se ha comprobado la importación ni el comportamiento funcional en DIGSI 5 o en los relés.

La columna de participación cuenta parámetros que intervienen en al menos una regla aplicada, incluso como condiciones de una regla conjunta. No representa el porcentaje de migración completa ni confirma equivalencia funcional. Los pendientes no incluyen una traducción verificada de rutas ni de lógica CFC.

| Perfil | Parámetros S4 | Participan en reglas aplicadas | Sin escritura registrada | Plantilla independiente | Informe |
|---|---:|---:|---:|---|---|
| 7SJ64→7SJ85 | 109 | 36 | 73 | No | [Abrir informe](file:///C:/Users/diego/Documents/Proyectos/DIGSI%204%20a%20DIGSI%205/trabajos/migraciones/7SJ642_V4.7_Var_S_TAG_20261027-230711/informe_migracion.html) |
| 7SJ62→7SK82 | 246 | 223 | 23 | Sí | [Abrir informe](file:///C:/Users/diego/Documents/Proyectos/DIGSI%204%20a%20DIGSI%205/trabajos/migraciones/721-PP-010-M_20261027-230834/informe_migracion.html) |
| 7SJ80→7SX80 | 137 | 32 | 105 | No | [Abrir informe](file:///C:/Users/diego/Documents/Proyectos/DIGSI%204%20a%20DIGSI%205/trabajos/migraciones/INCOMING_52-3_20261027-230912/informe_migracion.html) |
| 7UT63→7UT86 | 162 | 33 | 129 | No | [Abrir informe](file:///C:/Users/diego/Documents/Proyectos/DIGSI%204%20a%20DIGSI%205/trabajos/migraciones/INCOMING_3000A_52-1_20261027-230923/informe_migracion.html) |

## Límites y hallazgos

- En 7SJ64 → 7SJ85, el fallo de interruptor está habilitado en el origen y todavía no tiene una migración funcional demostrada. El identificador del equipo viene incompleto en el CSV.
- En 7SJ62 → 7SK82 (721-PP-010-M), el MLFB del CSV difiere del DEX: terminaciones 0S y 0B. Se usan los valores del CSV; debe identificarse la pareja de archivos correcta antes de confiar en el resultado.
- En 7SJ80 → 7SX80, falta demostrar la correspondencia de la medida de tierra y su conexión física; las etapas solo se desactivan automáticamente cuando el origen indica infinito.
- En 7UT63 → 7UT86, la diferencial figura OFF en el origen; la referencia tiene activa la etapa rápida. El generado desactiva ambas etapas, pero la característica completa y las conexiones siguen pendientes de validación.
- Para 7SJ85, 7SX800 y 7UT86, el mismo TEA-X se emplea como plantilla y como referencia. Los valores heredados y las coincidencias con esa referencia no constituyen una validación independiente. Para el motor se empleó una plantilla separada.
- Los ajustes no cubiertos y las rutas y programas CFC heredados no se consideran migrados. Los informes de cada equipo y sus archivos de cobertura detallan lo registrado.
