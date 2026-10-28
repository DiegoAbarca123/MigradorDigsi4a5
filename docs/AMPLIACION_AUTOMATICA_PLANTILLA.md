# Incorporación automática de funciones, variantes y etapas

Revisión del 21 de octubre de 2026.

El flujo detecta destinos ausentes mediante una primera pasada de las reglas con
datos de origen, completa la estructura desde una referencia de la misma familia
y vuelve a aplicar los ajustes. No copia la referencia completa.

Se incorporan funciones, enumerados y dependencias. Cada operación trabaja sobre
una copia: un error no deja modificaciones parciales. Las etapas nuevas reciben
GUID nuevos, identificadores visibles adaptados al grupo destino y el dispositivo
lógico de su función receptora. Sus interacciones se conectan a destinos únicos
existentes en la plantilla. Las rutas físicas del archivo fuente no se copian.

## Resultado de la prueba 721

Se usó la plantilla independiente Siprotec_7SK82, el CSV 721-PP-012M y la referencia
terminada Siprotec_721-PP-012-M, sin convenciones EESS. La ingeniería corresponde a
los cinco planos revisados, guardada en ejemplos/721-PP-012/ingenieria_planos_revision_20261020.json.

- 202 reglas aplicadas, 10 no aplicables y ninguna regla pendiente de aplicación.
- 202 ajustes coinciden con el recálculo; cero diferencias de escritura.
- Siete incorporaciones: cuatro funciones de la primera ampliación, la variante
  de subtensión trifásica y dos etapas de 67Ns.
- Las 22 reglas pendientes de la revisión anterior quedan resueltas.

La variante de subtensión V1 original se conserva desactivada. El mapeo dirige los
ajustes de subtensión a la variante trifásica. En 67Ns se incorporan las etapas
3I0> cos/sinφ1 y 3I0> 1 dentro de la función existente, conservando su grupo Motor
y adaptando sus interacciones; no se copia el grupo VI completo de la referencia.

## Conversión de tensión residual

La transformación utiliza V0 secundario = VN secundario × 0206 / 3. Se reemplazó
la división fija por raíz de tres por el factor exportado del equipo. Para valores
primarios se aplica después la relación TP 0202 × 1000 / 0203. Los ajustes 3106 y
3107 son tensiones de fase: se escalan directamente con la relación TP, sin el
factor residual. Se migra también 0206 al ajuste Matching ratio Vph/VN.

En este caso: VN=40 V, 0206=1,73 y TP=3300/110 dan V0=692 V primarios; los umbrales
de fase 40/75 V dan 1200/2250 V primarios. La discrepancia TP 100/110 V frente a
planos continúa siendo una decisión de ingeniería, no se cambia silenciosamente.

Fundamento: [manual SIPROTEC 5 7SJ81, relación 3V0/VN](https://cache.industry.siemens.com/dl/files/146/109768146/att_988398/v1/SIP5_7SJ81_V07.90_Manual_C079-1_en.pdf)
y [manual SIPROTEC 4 7SJ62/64, parámetro 206](https://cache.industry.siemens.com/dl/files/368/109743368/att_903628/v1/7SJ62-64_Manual_A8_V044200_us.pdf).

## Comparación y límites

La auditoría registra 163 reglas equivalentes a la referencia y 24 diferencias de
valores. Entre estas hay diferencias de arquitectura de medida, TC de planos,
ajustes S4 distintos de la referencia y el uso del factor residual 1,73 exacto.
Las diferencias globales de primarios/secundarios no se presentan como comparación
directa. El detalle está en auditoria_ajustes.xlsx de la ejecución.

Cero reglas pendientes NO significa que se haya migrado todo el proyecto DIGSI 4:
la auditoría mantiene 64 parámetros S4 no migrados con sus motivos, 106 ajustes
presentes solo en la referencia y la revisión de rutas físicas, CFC y valores
heredados. No se ha validado la importación con DIGSI 5. La aceptación permanece
no aprobada; los valores copiados desde la referencia no son validación independiente.

El incorporador de etapas rechaza una plantilla con estructura IEC 61850 explícita,
funciones ambiguas, colisiones de identificadores o destinos de interacción no
resueltos. Actualmente reconoce la transición de subtensión V1 a trifásica y las
etapas dentro de un mismo tipo; no reconstruye cualquier grupo ni cualquier equipo.

La API admite completar_estructura=False para repetir la prueba sin ampliación.
Interfaz y CLI completan por defecto si se aporta referencia o biblioteca.
