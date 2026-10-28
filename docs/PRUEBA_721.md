# Prueba 721-PP-012-M contra referencia no EESS

Fecha: 20 de octubre de 2026.

Esta es la primera prueba. La revisión posterior con los cinco planos y la corrección de topología
monofásica está en [PRUEBA_721_PLANOS_Y_EQUIVALENCIAS.md](PRUEBA_721_PLANOS_Y_EQUIVALENCIAS.md).

## Entradas y separación de la referencia

- CSV y `.dex`: `trabajos/migraciones/721-PP-012-M_20261008-181627/entradas/`.
- Ingeniería: `trabajos/migraciones/721-PP-012-M_20261008-181627/ingenieria_planos.json`.
- Plantilla independiente: `trabajos/migraciones/724-PP-033-M_20261009-102659/entradas/Siprotec_7SK82.teax`.
- Referencia solicitada: `trabajos/migraciones/721-PP-012-M_20261008-181627/entradas/Siprotec_721-PP-012-M.teax`.

No se utilizó EESS como referencia ni se activaron sus convenciones. La referencia se usa para comparar,
no para copiar los valores esperados. La plantilla independiente es la base disponible en el proyecto;
no se ha certificado que sea una exportación de fábrica sin modificaciones.
Se reutilizó el JSON de planos guardado, sin llamadas a proveedores de IA.

## Resultado

La prueba genera el TEA-X y los informes, pero la migración no queda aprobada:

| Control | Resultado |
|---|---:|
| Reglas aplicadas | 148 |
| Aplicadas que coinciden con el recálculo S4 | 148 |
| Escrito distinto del recálculo | 0 |
| Reglas aplicadas equivalentes a la referencia | 122 |
| Reglas no aplicadas | 53 |
| Rutas BI/BO/LED nuevas | 0 |
| Diferencias estructurales clasificadas | 47 |

Los recuentos de reglas no representan necesariamente ajustes únicos: una regla puede actuar sobre varias
ocurrencias y varias reglas pueden escribir el mismo ajuste.
No escribir rutas nuevas significa conservar las de la plantilla; no significa que estén migradas o validadas.

El comparador global devuelve 516/597 ajustes comunes iguales **como valores exportados**. No es una tasa de
equivalencia eléctrica: el generado está en primarios y la referencia en secundarios. La auditoría de reglas
normaliza las conversiones cuyo circuito se conoce, usando el TC/TP del archivo en secundarios, y señala las
conversiones no demostradas. No normaliza globalmente los ajustes heredados.

Ejemplo comprobado: 50/51, primer umbral, 28,9 A secundarios × 600/5 = 3468 A primarios. La prueba sintética
verifica también que una referencia con TC 600/1 no se considere equivalente por compartir 28,9 A.

## Diferencias que permanecen

- La plantilla carece de funciones o etapas necesarias: sobretensión, frecuencia, df/dt y variantes de
  subtensión y tierra sensible. Su ausencia explica gran parte de las 53 reglas no aplicadas.
- La conversión a primarios de tensión residual sigue sin automatizarse; no se infiere una relación
  sin resolver la conexión real de TP.
- El toroidal de planos da 50/5, mientras la referencia conserva valores diferentes en CT 4.
- S4 configura la etapa 50N/51N de tierra en On, 0,1 A y 0,1 s; la referencia comparada la tiene en Off
  y con otros ajustes. No se cambia el S4 solo para coincidir con la referencia.
- La corriente nominal del interruptor es 600 A según la regla S4 y 800 A en la referencia.
- La lógica CFC de disparo RTD y banco de condensadores y su matriz de E/S siguen pendientes.
- Los hallazgos de planos incluyen la necesidad de revisar V0 para 67Ns.

No se realizó importación en DIGSI 5 ni ensayo de protecciones. El resultado es un artefacto de prueba,
no una configuración lista para puesta en servicio.

## Correcciones realizadas

1. Convenciones EESS desactivadas por defecto; sin excepciones EESS implícitas en aceptación o auditoría.
2. Aceptación rechazada con cero ajustes, menos de 95 % de coincidencia, estructura pendiente, reglas
   no aplicadas o modos de valores incompatibles en la comparación global.
3. Auditoría de reglas con conversión explícita entre modos y evidencia de la relación TC/TP usada.
4. Bloqueo de familias distintas de 7SJ62/7SK82 y de grupos no soportados para evitar migraciones silenciosas.
5. El escritor no sobrescribe varios grupos con un único valor ni declara escrito un ajuste sin grupos.
6. Una etapa presente en S4 no se apaga por el solo hecho de fallar su migración.
7. Desactivación de funciones repetidas sobre el elemento concreto, no siempre la primera coincidencia.
8. Informes que distinguen ajustes verificados de una configuración completa; Excel conserva las
   expresiones de mapeo como texto.
9. Pruebas que encuentran los archivos archivados localmente, con regresiones sintéticas independientes.

El soporte completo de grupos A–D no se implementó: se bloquea explícitamente el caso no soportado.
La copia experimental de funciones de otra referencia no se activó.

## Reproducción desde PowerShell

```powershell
$caso721 = 'trabajos/migraciones/721-PP-012-M_20261008-181627'
.venv\Scripts\python.exe -m digsi_tools.cli migrar `
  --csv "$caso721/entradas/721-PP-012M.csv" `
  --dex "$caso721/entradas/721-PP-012-M.dex" `
  --plantilla 'trabajos/migraciones/724-PP-033-M_20261009-102659/entradas/Siprotec_7SK82.teax' `
  --referencia "$caso721/entradas/Siprotec_721-PP-012-M.teax" `
  --ingenieria "$caso721/ingenieria_planos.json" `
  --sin-convenciones
.venv\Scripts\python.exe -m pytest tests -q -rs
```

El comando guarda una carpeta nueva con el TEA-X, entradas, reglas, Excel de auditoría e informes Word/HTML.
El código de salida 1 indica una migración con pendientes o no aprobada; no impide conservar los informes.

## Verificación final

- Suite: **24 pruebas correctas y 2 omitidas**. Las dos omitidas son regresiones históricas contra EESS
  que esperan sus archivos bajo los nombres originales; la nueva prueba contra la referencia no EESS sí se ejecutó.
- Inicio de la interfaz con `streamlit.testing.v1.AppTest`: sin excepciones.
- Excel final comprobado: las expresiones de mapeo son texto, no fórmulas.
- Informe final comprobado: muestra migración incompleta y advierte sobre la comparación entre modos.
- Salida final: `trabajos/migraciones/721-PP-012-M_20261020-104134/`.

## Próximo tipo de equipo

Incorporar el CSV completo y `.dex` S4, el `.teax` S5 ya migrado como referencia y una plantilla independiente
del modelo destino. Registrar MLFB, versiones y modo de valores; definir un perfil específico y sus pruebas.
Los planos y el criterio del ingeniero son necesarios para resolver las diferencias que los ajustes no explican.
