# Cobertura de transferencia directa — 721

Revisión del 21 de octubre de 2026.

Se añadieron reglas para once parámetros antes excluidos o heredados:
0214, 0615, 1215, 1221, 1222, 3121, 3102, 3103, 3104, 3105 y 0401.
Ahora se escriben frecuencia nominal, magnitud de subtensión, retardo de reposición
de sobrecorriente, método de medición, retardo de reposición de tierra,
compensación angular del TC y condición de almacenamiento de oscilografías.

El retardo 1215 requiere la variante 50/51 completa. El incorporador la obtiene
de la referencia, dirige las reglas a ella y desactiva las etapas de la variante
básica conservada. No activa ambas variantes en paralelo.

La prueba con plantilla independiente, referencia no EESS e ingeniería revisada
produce 224 reglas aplicadas, diez no aplicables y cero errores de aplicación.
Los 224 valores escritos coinciden con el recálculo. La auditoría anterior contaba
64 parámetros sin transferencia directa; ahora cuenta 53. Quedan 24 diferencias
de valores frente a la referencia y la aceptación no está aprobada.

## Qué demuestra el informe nuevo

Cada ejecución genera cobertura_origen.xlsx. Incluye todos los parámetros leídos,
sus valores de origen y los destinos efectivamente escritos. Distingue aplicación
parcial, escritura realizada, decisión de no aplicación y ausencia de transferencia.
Una justificación histórica o un valor coincidente de plantilla no cuenta como
escritura realizada. Las convenciones EESS desactivadas no se contabilizan como
cobertura del perfil.

La segunda hoja conserva las 754 asignaciones de señales del CSV y señala que
todavía no tienen trazabilidad individual de transferencia. No son 754 diagramas
CFC: incluyen distintos tipos de señales y destinos. El informe de pendientes
advierte expresamente que heredar las rutas no demuestra migrarlas.

## Lo que no está terminado

No hay aún traducción completa de matriz de señales ni de programas CFC. El CSV
describe asignaciones, no los bloques y conexiones internos de los diagramas.
El lector actual del DEX no decodifica ese programa. Se necesita una exportación
legible de los diagramas CFC del origen para establecer y comprobar su traducción.
La lógica de la referencia S5 no se considera una traducción probada de S4.

Los 53 parámetros restantes incluyen etapas deshabilitadas, configuración tratada
indirectamente, medidas/HMI y ajustes sin correspondencia demostrada. No se han
rebautizado como migrados para hacer desaparecer el contador. Las equivalencias
que no son uno a uno requieren una implementación y validación específicas.

Pruebas: 34 correctas, dos omitidas por ausencia de fixtures históricos. Hay
regresiones que cambian 50 a 60 Hz, un retardo de cero a 0,12 s, el error angular
a 1,2 grados y la selección de tensión a fase-tierra para comprobar que el resultado
proviene del origen y no del valor de plantilla.
