# Guía de revisión para migraciones DIGSI 4 → DIGSI 5

Esta guía acompaña la academia. Las recomendaciones describen el método del proyecto y se apoyan en la documentación de Siemens citada al final. Para una instalación concreta se aplican el estudio de protecciones aprobado, los manuales correspondientes al hardware y firmware, y los procedimientos del sitio.

## Qué se está migrando

En una sustitución se trasladan la intención de protección, las medidas que alimentan cada función, sus ajustes y su interacción con el sistema. La plantilla, las etapas, los puntos de medida, el enrutamiento, CFC, HMI y las comunicaciones son partes distintas del proyecto de destino. [Guía de ingeniería SIPROTEC 5, cap. 2](https://cache.industry.siemens.com/dl/files/329/109742329/att_1089383/v1/SIP5_Engineering_V08.83_Manual_C004-4_en.pdf#page=30).

| Evidencia | Qué aporta | Qué hacer si discrepa |
|---|---|---|
| CSV y DEX de origen | En el migrador, el CSV aporta ajustes y señales disponibles. El DEX aporta datos de identificación. | Contrastar TAG, MLFB, revisión, versión y grupo activo. Conservar ambos valores y dejar la identidad abierta hasta aclararla. |
| Plantilla DIGSI 5 | Hardware, funciones, etapas y dependencias disponibles para construir el resultado. | Confirmar versión y variante. Registrar toda función incorporada o estructura que falte. |
| TEA-X y printout de referencia | Qué estaba configurado o documentado en una revisión S5. | Confirmar que corresponden al mismo equipo y revisión. Registrar lo heredado de la plantilla aparte de lo calculado desde S4. |
| Planos y matriz de señalización | Circuito, polaridad, bornes, funciones de interruptor y señales del sistema. | Usar la revisión aplicable al equipo. Resolver la discrepancia en ingeniería y conservar la trazabilidad de la decisión. |
| Estudio de ajustes aprobado | Intención de protección, coordinación y valores autorizados para el destino. | Si exige un rediseño, documentar el cambio de ingeniería y su aprobación por separado de la migración. |

## Construir una correspondencia

1. Identifica función ANSI, variante, grupo o lado, etapa, fuente de medida y unidad. Una ruta útil es «lado 2 → 50/51 fase → etapa de tiempo inverso → multiplicador de tiempo».
2. Comprueba el significado. Pregunta qué inicia, mantiene, bloquea y repone el ajuste. Confirma si un modo global y una habilitación de etapa deben combinarse. Antes de representar infinito como `Off`, distingue entre umbral infinito, retardo infinito y una etapa disponible que solo genera aviso.
3. Expresa la regla explícitamente. Una relación de TC convierte únicamente magnitudes del mismo circuito y de la misma base. Si el origen expresa ciclos, usa la frecuencia nominal documentada. Para un valor no representable por rango o paso, registra el conflicto y la decisión de ingeniería.
4. Clasifica el resultado como escrito, parcial, representado por estructura o pendiente. Registra la dirección S4, su valor y unidad, el destino exacto, la regla, el valor esperado, el observado y la evidencia pendiente. Cambia un valor en una copia de prueba para demostrar que el destino proviene de la regla y deja trazada la discrepancia con la referencia.

| Patrón | Ejemplo didáctico | Comprobación |
|---|---|---|
| Directo | Umbral de corriente en A secundarios a otro campo con la misma función, base y etapa | Confirma fuente de medida, unidad, rango y modo. |
| Conversión | TC 600/5 A. Un valor de 2,5 A secundarios representa 300 A primarios. | Confirma relación y sentido de conversión. Emplea el TC de neutro cuando la función consume esa medida. |
| Uno a varios | Ventana de 15 min con 3 subperíodos se representa con ventana de 15 min y actualización cada 5 min. | Verifica ambos campos y la sincronización. |
| Varios a uno | Constante térmica y factor de enfriamiento determinan la constante de enfriamiento de destino en el caso 7SX800. | Confirma unidad, condiciones de enfriamiento y variante. |
| Estructural | Corriente de tierra calculada frente a IN medida | Verifica hardware, conexión, bornes, interfaz del grupo y fuente usada por la etapa. |
| Pendiente de ingeniería | Característica diferencial con otro criterio de estabilización | Contrasta los algoritmos y bases. Documenta una evaluación de curvas y el ensayo funcional. |

## Revisar el resultado

- **Ajustes.** Contrasta umbrales, temporizaciones, grupos, curvas, modos, unidades, rangos y valores heredados. La relación de TC/TP y el método de medida son parte de la comparación.
- **Configuración offline.** Usa una copia de trabajo y la versión de DIGSI y catálogo aplicables. Confirma que el hardware configurado corresponda al equipo. Revisa las incoherencias de DIGSI y vuelve a exportar o imprimir para auditar el resultado. Al cambiar el tipo de punto de medida, revisa y reasigna las conexiones a bornes según el caso. [Importación TEA-X en DIGSI 5](https://support.industry.siemens.com/cs/attachments/109795577/APN-C.005_DIGSI5_TEA-X_Plugin_en.pdf#page=11) y [configuración de puntos de medida](https://cache.industry.siemens.com/dl/files/329/109742329/att_1089383/v1/SIP5_Engineering_V08.83_Manual_C004-4_en.pdf#page=64).
- **Señales e integración.** Revisa las entradas y salidas relevantes, contactos, enclavamientos, bloqueos, órdenes, alarmas, indicaciones, registrador y el comportamiento de CFC. Si aplica IEC 61850, incluye identidad, datos, reportes y GOOSE en el alcance de verificación. [Guía de ingeniería, CFC](https://cache.industry.siemens.com/dl/files/329/109742329/att_1089383/v1/SIP5_Engineering_V08.83_Manual_C004-4_en.pdf#page=85) y [manual de protocolos](https://cache.industry.siemens.com/dl/files/443/109742443/att_1332027/v1/SIP5_ComProt_V10.00_Manual_C055-M_en.pdf#page=121).
- **Ensayo y liberación.** Personal calificado ejecuta el plan autorizado en el entorno correspondiente. La evidencia debe identificar precondiciones, funciones ensayadas, resultado esperado, resultado obtenido y decisión de ingeniería. Incluye escenarios de operación y no operación, señales de extremo a extremo cuando corresponda y documentación de respaldo y reversión. [SIPROTEC 5 Operating, caps. 9 y 10](https://cache.industry.siemens.com/dl/files/321/109742321/att_1333624/v1/SIP5_Operating_V10.00_Manual_C003-Q_en.pdf).

Para ampliar los ejercicios con un caso real, conviene elegir un equipo y reunir su unifilar, los esquemas de TC/TP y de mando, la matriz de señales y las revisiones concordantes de CSV, DEX, TEA-X y printout. Una copia sin datos identificables permite enseñar la misma revisión sin distribuir datos de instalación.

## Lecturas para profundizar

- [Seminario Siemens sobre renovación SIPROTEC 3/4 → 5](https://resources.sw.siemens.com/es-ES/2211-protection-relay-retrofit-siprotec-webinar/).
- [Ayuda de DIGSI 5, funciones por edición e intercambio de formatos](https://support.industry.siemens.com/cs/attachments/109742461/DIGSI5_Onlinehelp_enUS.pdf?download=true#page=39).
- [Manual del 7SX800, magnitudes IN y 3I₀](https://cache.industry.siemens.com/dl/files/059/109799059/att_1100407/v1/SIP5CC_7SX800_V08.70_Manual_C003-1_es.pdf#page=166).
- [Manual SIPROTEC 4 7UT6x, §2.2](https://cache.industry.siemens.com/dl/files/415/109743415/att_903739/v1/7UT6x_Manual_A5_V040400_en.pdf) y [manual SIPROTEC 5 7UT85/86/87, cap. 6](https://cache.industry.siemens.com/dl/files/282/109810282/att_1103953/v1/SIP5_7UT85-86-87_V09.20_Manual_C094-1_en.pdf) para comparar diferencial de transformador, bases, compensación y estabilización.
