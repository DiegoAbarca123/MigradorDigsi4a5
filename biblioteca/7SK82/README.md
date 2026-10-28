# Fuente estructural 7SK82

`724-PP-033-M_estructura.teax` es una copia de la exportación local `C:/Users/diego/Downloads/Siprotec_724-PP-033-M/Siprotec_724-PP-033-M.teax`.

Identificación en HardwareUnit: producto 7SK82, shortProductCode P1H251280. Aplicación AppType_SP11 V11.00.01. No acredita por sí misma firmware instalado 11.05.

Se utiliza exclusivamente para instanciar estructuras reales (etapas, funciones, enumerados, LLN0, interacciones y menú HMI). No se usa como configuración final ni como referencia de aceptación del caso 721. Los ajustes del CSV DIGSI 4 gobiernan los valores escritos; los valores no sobrescritos se identifican como heredados y requieren revisión.

La aplicación archiva una copia de esta fuente en cada ejecución que completa estructura. Sobrefrecuencia OFQP se admite en el grupo Motor solo si ya tiene conexión de medida de tensión trifásica, conforme al capítulo 6.35 del manual S5 V06. Se adapta el prefijo de identificadores visibles, se generan GUID nuevos y se conservan las interacciones con el interruptor destino.

La protección de tierra ampliada y la básica son funciones distintas: 130x usa la ampliada con IN medido; 270x conserva la básica que ya utilizaba el TC de neutro. No se copia un grupo VI-1ph completo ni se añaden conexiones físicas de otra instalación.
