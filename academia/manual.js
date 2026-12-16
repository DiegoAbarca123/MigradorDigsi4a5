"use strict";

// Material autocontenido. Cada bloque contiene texto, una secuencia o una tabla.
const manualAcademia = {
  electricidad: [
    {titulo:"De la alimentación a la carga", parrafos:[
      "Una instalación lleva energía desde una fuente hasta una carga. Un tablero reúne derivaciones. En un centro de control de motores, cada partida alimenta y gobierna un motor. La bomba necesita energía para trabajar y el circuito de mando permite ordenar su marcha o parada.",
      "La frecuencia indica cuántas veces se repite la onda en un segundo. A 50 Hz cada ciclo dura 1 ÷ 50 = 0,02 s. Una señal alterna de 5 A eficaces produce el mismo calentamiento en una resistencia ideal que 5 A de corriente continua. El relé puede usar distintas formas de calcular la medida, según la función y su configuración.",
      "En un sistema trifásico equilibrado las tres ondas tienen igual magnitud y están separadas 120°. Secuencia de fases es el orden en que avanzan esas ondas. Cambiar ese orden afecta, entre otras cosas, el sentido de giro de un motor y los criterios sensibles a la secuencia."]},
    {titulo:"Qué se mide y qué se decide", tabla:{columnas:["Elemento","Qué hace","Qué debes reconocer"],filas:[
      ["TC y TP","Entregan corrientes y tensiones para medida.","Relación, polaridad, fase, bornes y circuito."],
      ["Relé SIPROTEC","Procesa medidas, evalúa condiciones y produce señales.","Arranque, temporización, disparo y bloqueo."],
      ["Interruptor o contactor","Abre o cierra el circuito mediante su mecanismo.","Orden de mando y contactos auxiliares de estado. Un contactor y un interruptor tienen funciones y capacidades distintas."],
      ["Estudio de protecciones","Determina la respuesta que se espera y la coordinación con otros equipos.","Alcance de cada protección, ajustes aprobados y condiciones de prueba."]]}},
    {titulo:"Sobrecarga, cortocircuito y pérdida de carga", parrafos:[
      "Un motor puede consumir más de lo normal durante el arranque. Una sobrecarga sostenida lo calienta. Una falla de baja impedancia puede elevar la corriente mucho más rápido, y una pérdida de carga puede reducirla. La función de protección elige qué medida observar, en qué rango y por cuánto tiempo.",
      "La coordinación busca que actúe primero la protección responsable de la zona afectada, con respaldo si falla. El estudio define los límites y tiempos del proyecto. Una migración conserva el comportamiento previsto o deja trazado un cambio de ingeniería aprobado."]},
    {titulo:"Ejemplo de una secuencia completa", pasos:["Aumenta la corriente por una falla dentro del circuito protegido.","El TC entrega la medida y una etapa de sobrecorriente arranca.","Si se cumple su tiempo y no hay bloqueo, el relé emite una orden de disparo.","El circuito de mando acciona el interruptor. Su contacto auxiliar vuelve al relé como señal de posición. Un registro de eventos ayuda a comprobar la secuencia."]}
  ],
  medida: [
    {titulo:"Repite la conversión en ambos sentidos", tabla:{columnas:["Medida","Operación","Resultado"],filas:[
      ["Relación TC 600/5 A","600 ÷ 5","120"],
      ["2,5 A secundarios en ese TC","2,5 × 120","300 A primarios"],
      ["300 A primarios en ese TC","300 ÷ 120","2,5 A secundarios"],
      ["2,5 A secundarios con TC de neutro 50/5 A (ejemplo didáctico; en el 721-PP-012-M lee 0217/0218 en su CSV)","2,5 × (50 ÷ 5)","25 A primarios"],
      ["TP 3,3/0,1 kV","3300 ÷ 100","Relación 33 para las magnitudes indicadas en la placa"]]}},
    {titulo:"Bases, conexión y polaridad", parrafos:[
      "Antes de calcular, identifica el punto de medida, la unidad y la base: primaria, secundaria, porcentaje o por unidad. En por unidad, valor real = valor en p.u. × base. El 80 % equivale a 0,8 p.u. solo si ambos campos usan la misma base. En una diferencial esa base puede ser la corriente nominal del objeto protegido.",
      "Una tensión entre dos fases es una medida distinta a fase-tierra. En un sistema trifásico equilibrado, la magnitud fase-fase es √3 veces la magnitud fase-neutro. Aun cuando puedas convertir magnitudes, el número de canales, el cableado y las señales entregadas a la función se deben verificar por separado.",
      "La polaridad indica el sentido de referencia. Una inversión puede dejar prácticamente igual la magnitud y cambiar la suma fasorial, la dirección o la corriente diferencial. Registra la designación de polaridad de cada TC en el plano, su lado y el borne del relé. Comparar solo amplitudes no detecta este problema."]},
    {titulo:"Distingue tierra medida de tierra calculada", parrafos:[
      "Si las tres corrientes de fase ideales tienen igual amplitud y están separadas 120°, su suma fasorial es cero. Con desequilibrio o falla puede aparecer corriente residual. El relé puede obtener 3I₀ sumando las fases o usar una señal IN de un circuito de medida independiente.",
      "Para trasladar un ajuste de tierra comprueba qué magnitud utiliza la función, con qué base, por qué canal llega y cuál es su relación. Un TC toroidal puede tener una relación diferente a la de fase. Los cables y TC energizados se revisan en terreno por personal calificado conforme al procedimiento del sitio."]}
  ],
  protecciones: [
    {titulo:"Qué hace cada función", tabla:{columnas:["Función","Qué observa","Qué revisar al migrar"],filas:[
      ["50/51 · Fase","Corriente de fase. 50 se asocia a operación instantánea y 51 a operación temporizada.","Etapa, magnitud, umbral, retardo o curva, multiplicador, reposición y bloqueos."],
      ["50N/51N y 67N · Tierra","Corriente residual o medida de neutro. 67N añade un criterio direccional.","Fuente de corriente, canal, polaridad y, si el criterio es direccional, magnitud de referencia y sentido."],
      ["49 · Térmica","Acumula un estado térmico a partir de medidas y del modelo de enfriamiento.","Constantes de tiempo, base, aviso, bloqueo, reposición y memoria tras pérdida de alimentación."],
      ["37 / 46 · Subcorriente y desequilibrio","37 detecta corriente baja en la condición prevista. 46 responde a la corriente de secuencia negativa según su implementación.","Supervisión de marcha, umbral, retardo y magnitud. Identifica cómo se habilita la protección durante arranque y parada."],
      ["48 / 51LR · Arranque prolongado y rotor bloqueado","Evalúan condiciones del arranque o del motor detenido según el modelo y su lógica.","Separación entre corriente normal de arranque y rotor bloqueado, tiempos, estado del motor y señal de velocidad si se usa."],
      ["27/59 y 81 · Tensión y frecuencia","Subtensión, sobretensión, subfrecuencia o sobrefrecuencia según la etapa.","Fase-fase, fase-tierra o secuencia positiva, sentido de la comparación, supervisión y retardo."],
      ["50BF · Fallo de interruptor","Si tras una orden persiste el criterio de corriente o de posición según la lógica configurada.","Señal de inicio, criterio de detección, temporización, rearme y salida de respaldo."],
      ["87T · Diferencial de transformador","Compara corrientes compensadas de los lados del transformador.","TC y polaridades por lado, grupo vectorial, bases, curva de estabilización, umbral rápido y bloqueos."]]}},
    {titulo:"Cómo leer una etapa de sobrecorriente", parrafos:[
      "En un ejemplo de tiempo definido con umbral 2 A y retardo 0,2 s, superar el umbral inicia la temporización. Si la corriente se repone antes del tiempo, el resultado depende de la lógica de reposición. Un arranque en el registro es evidencia de detección, pero la salida de disparo se comprueba aparte.",
      "En tiempo inverso, con la misma curva y multiplicador, una corriente más alta suele producir un tiempo menor. Identifica también la familia de curva. Dos nombres parecidos pueden corresponder a ecuaciones, rangos o comportamientos de reposición distintos.",
      "Una función puede estar disponible en la configuración, con una etapa apagada o bloqueada. OFF, bloqueo y retardo infinito pueden tener efectos diferentes sobre avisos, temporización y disparo. Conserva el valor y el significado original en la auditoría."]}
  ],
  archivos: [
    {titulo:"Qué aporta cada documento al expediente", tabla:{columnas:["Documento","Úsalo para","Qué registrar"],filas:[
      ["CSV DIGSI 4","Leer dirección, valor, unidad, grupo y matriz exportada.","Nombre y fecha del respaldo, grupo activo y filas que requieren interpretación."],
      ["DEX DIGSI 4","Contrastar identificación y metadatos.","TAG, modelo completo MLFB, firmware y diferencias respecto al CSV."],
      ["TEA-X de plantilla","Ver qué hardware, puntos, grupos, funciones y etapas están disponibles.","Variante, versión de destino y configuración inicial. Una plantilla independiente permite verificar qué cambió."],
      ["TEA-X de referencia / printout","Comparar con una revisión configurada y leer su presentación impresa.","Versión, identidad y diferencias. Una referencia puede pertenecer a otra revisión."],
      ["Unifilar, trifilar y esquemas de mando","Seguir la partida, las fases, los TC/TP y los contactos.","Número de lámina, revisión, zona y circuito. Identifica las láminas típicas y las específicas."],
      ["Matriz de señales y estudio aprobado","Determinar destinos, órdenes, permisos y ajuste de ingeniería exigido.","Responsable, revisión, expectativa funcional y cualquier cambio de ingeniería aprobado."]]}},
    {titulo:"Prepara una copia de trabajo", pasos:["Conserva los respaldos y la revisión documental tal como se recibieron.","Cruza TAG, MLFB, firmware, variante y grupo de ajustes entre archivos. Si hay un conflicto de identidad, déjalo abierto y pide una fuente concordante.","Identifica el modelo y catálogo aplicable del destino. Haz una exportación base desde una copia de ingeniería cuando corresponda.","Separa las entradas, el archivo generado, el recálculo, las diferencias con la referencia y los resultados de pruebas, de modo que se pueda repetir la revisión."]}
  ],
  mapeo: [
    {titulo:"Ejecuta una prueba en el Migrador DIGSI", pasos:[
      "En el migrador del proyecto, abre «Migración DIGSI 4 → DIGSI 5» y selecciona el modo «DIGSI 4 (.dex + CSV) + planos → .teax DIGSI 5». Carga el CSV con los ajustes y la matriz. Agrega el DEX, si lo tienes, para contrastar el equipo.",
      "En «Plantilla SIPROTEC 5» carga un TEA-X del equipo de destino. Si dispones de una configuración terminada, adjúntala en «Referencia terminada». La referencia ayuda a encontrar estructuras compatibles y a comparar valores. Verifica qué se incorporó y qué provino del origen.",
      "Para incluir evidencia de planos, carga el JSON de ingeniería revisada o usa «1 · Leer planos» con los PDF. La lectura asistida de PDF en el migrador requiere Gemini. Revisa el TAG, las relaciones TC/TP y las señales en el área de ingeniería antes de generar. Puedes seguir el caso de estudio en la Academia sin usar Gemini.",
      "Deja desactivadas las convenciones EESS en una prueba de fidelidad al origen. Pulsa «2 · Generar .teax». Descarga la carpeta completa para conservar el generado, los respaldos y el informe de la misma ejecución.",
      "Abre la auditoría y busca la dirección S4. Contrasta valor original, esperado, escrito y referencia. El inventario de cobertura indica qué no tiene una escritura demostrada. Usa la pestaña «Comparar archivos DIGSI 5 (.teax)» cuando necesites contrastar dos exportaciones completas."]},
    {titulo:"Del significado de la fila a la ruta de destino", pasos:[
      "Lee la dirección, nombre, valor, unidad y grupo del CSV. Describe el comportamiento con una frase, por ejemplo «arranca la sobrecorriente temporizada en la corriente del TC de fase del lado 2».",
      "Localiza en S5 el objeto protegido, el grupo funcional, la función y su variante. Dentro de ella distingue la etapa de fase de la etapa de tierra y la inversa de la de tiempo definido. Identifica el punto de medida que las alimenta.",
      "Identifica el ajuste por su propósito. En un TEA-X, conserva la ruta completa y el identificador visible cuando exista. En DIGSI 5 verifica el campo en el contexto de la función. No uses el orden de las filas ni el parecido del nombre como única evidencia.",
      "Comprueba unidad, base, dominio, modo y dependencias. Si faltan entradas o una etapa, registra una acción de estructura. Si cambia el algoritmo y no hay equivalencia demostrada, registra una evaluación de ingeniería.",
      "Anota la conversión, calcula el esperado, lee el valor del archivo generado y contrástalo con la referencia. La coincidencia con un valor que ya venía de plantilla no prueba que la regla lo haya escrito."]},
    {titulo:"Patrones de traducción, con ejemplos resueltos", tabla:{columnas:["Patrón","Entrada y cálculo","Destino y control"],filas:[
      ["Copia directa","Retardo 0,20 s en una etapa de tiempo definido equivalente.","Retardo de la etapa S5, tras comprobar función, medida, unidades y rango."],
      ["Cambio de base","2,5 A secundarios con TC 600/5 A × 120 = 300 A primarios.","Umbral de fase con base primaria. Para tierra usa su propia medida y TC."],
      ["Uno a varios","Ventana de 15 min y 3 subperíodos → cálculo de 15 min y actualización cada 5 min.","Valores medios. Confirma también la referencia horaria."],
      ["Varios a uno","7SX800 del caso. Tiempo 100 min × factor 1 × 60 = 6000 s.","Constante de enfriamiento, si la variante expresa segundos."],
      ["Traducción de estado","Umbral infinito en una etapa concreta que queda inactiva en el origen.","Mode Off cuando representa ese comportamiento. Un retardo infinito se evalúa por separado."],
      ["Cambio de estructura","Un IN independiente faltante en el grupo de tierra.","Punto de medida, tipo de conexión, bornes e interfaz del grupo antes de aceptar el umbral."],
      ["Cambio de algoritmo","Pendiente de diferencial con otra definición de estabilización.","Evaluación de ingeniería con bases y curva, seguida de ensayo. Conserva el valor original en el inventario."]]}},
    {titulo:"Cómo registrar lo que pasó", tabla:{columnas:["Estado","Cuándo usarlo","Ejemplo"],filas:[
      ["Escrito","Hay destino identificado, regla reproducible y lectura del valor generado.","3 ciclos a 50 Hz → 0,06 s en el bloqueo cruzado de segundo armónico."],
      ["Parcial","Se escribió un campo y falta confirmar otra condición o dependencia.","Tipo de TP escrito y conexión del punto de medida todavía discordante."],
      ["Estructural","La intención depende de una función, entrada, etapa o vínculo del proyecto.","Tierra medida con TC 400/1 A e IN todavía sin asignar."],
      ["Pendiente","Falta evidencia suficiente para escribir o aceptar el resultado.","Pendiente de 87T sin curva equivalente, o valor fuera de rango sin decisión aprobada."]]}},
    {titulo:"Pregunta práctica: ¿lo copió o lo heredó?", parrafos:["Supón que el origen y la plantilla tienen 0,20 s. Como ejercicio offline, cambia únicamente el origen de prueba a 0,35 s y genera otra copia. El destino correcto debe mostrar 0,35 s si la regla aplica, mientras los otros lados y etapas permanecen intactos. Guarda la relación entre dirección S4, regla y campo S5. Después vuelve a los archivos reales y repite con su revisión vigente."]}
  ],
  validacion: [
    {titulo:"Revisión offline en DIGSI 5", pasos:["Abre una copia de trabajo offline. Verifica que el dispositivo de destino y su catálogo correspondan al modelo, variante y firmware aplicables.","Selecciona el proyecto o dispositivo correspondiente en el árbol e importa el TEA-X si la edición y el formato lo permiten. Registra cualquier mensaje de importación.","Inspecciona las incoherencias que indique DIGSI 5. Comprueba módulos, función, variante, etapa, grupo de ajustes, escala y modos. No des por válida una corrección automática sin revisar lo que cambió.","En la asignación de puntos de medida revisa tipo de conexión y cada par de bornes. Al cambiar el tipo se puede perder la asignación previa. Revisa todos los canales del punto y su enlace a los grupos funcionales.","Vuelve a exportar o imprime la configuración offline. Compara esperado, escrito e importado, y anota diferencias, redondeos, campos ausentes y alcance de la comparación."]},
    {titulo:"Sigue una señal de extremo a extremo", parrafos:["Empieza en la detección de la etapa. Sigue la lógica de permiso o bloqueo en CFC, ubica la salida binaria y su contacto, y contrasta el destino con el esquema de mando. Repite en sentido inverso desde el contacto auxiliar del interruptor hasta la entrada binaria y su consumidor. Comprueba las indicaciones de HMI, los LED, los avisos, el registro de eventos, la captura de la falla y sus marcas de hora.",
      "Para reconstruir una lógica de permiso, anota el estado de cada entrada, la condición lógica, los temporizadores, la salida y las condiciones de reposición. Por ejemplo, para una orden de cierre con dos permisos, verifica por separado la respuesta con ambos presentes y con cada permiso ausente. Identifica quién alimenta las entradas y quién consume la salida.",
      "Cuando el sistema usa IEC 61850, revisa el publicador, los suscriptores, los datos que transporta el mensaje y el significado y calidad de cada estado. Confirma que el objeto lógico que entrega la señal sea el esperado, que el receptor procese el cambio y que la pérdida de comunicación cause el comportamiento aprobado."]},
    {titulo:"Separa tres resultados de la revisión", tabla:{columnas:["Comprobación","Qué demuestra","Qué queda registrado"],filas:[
      ["Fidelidad al origen","El generado coincide con el cálculo a partir de S4.","Dirección, regla, destino, esperado y escrito."],
      ["Comparación de ingeniería","Se conocen las diferencias frente a planos, estudio y referencia S5.","Valor de cada fuente, revisión, motivo y decisión o evidencia necesaria."],
      ["Validación funcional","Se comprobó la actuación, el bloqueo, la reposición y la integración dentro del alcance aprobado.","Archivo y versión ensayados, condiciones de prueba, tiempos, estados y aprobación."]] }},
    {titulo:"Qué debe demostrar un ensayo", tabla:{columnas:["Caso de prueba","Resultado esperado","Evidencia"],filas:[
      ["Etapa en reposo y medida por debajo del umbral","La etapa permanece en reposo bajo las precondiciones acordadas.","Medida observada, estado de arranque y salida."],
      ["Por encima del umbral con permiso","Arranque y, cuando se cumplen las condiciones, operación dentro del criterio aprobado.","Arranque, tiempo, salida y elemento que recibe la orden."],
      ["Bloqueo o polaridad incorrecta simulados","Respuesta correspondiente al diseño aprobado.","Estado de bloqueo o dirección, ausencia o presencia de operación esperada."],
      ["Fin de la condición","Reposición y señales acordes al esquema.","Cronología, estados, eventos y resultado registrado."],
      ["Integración y cierre","Quedan trazados los resultados, pendientes, responsables y respaldo para reversión.","Registro de ensayo y decisión de ingeniería. Las pruebas sobre equipos las ejecuta personal calificado."]]}}
  ],
  motor: [
    {titulo:"Qué dicen las tres evidencias", tabla:{columnas:["Fuente","Dato","Observación"],filas:[
      ["CSV, 0213","U12, U23, UE","Lecturas entre fases más una magnitud residual declarada. Verificar entrada y base para UE."],
      ["Printout DIGSI 5, p. 7 PDF","TC trifásico + IN separada y tres tensiones fase-tierra","Describe los puntos en la revisión impresa."],
      ["TEA-X de referencia","TC trifásico y dos tensiones fase-fase","El ajuste y la asignación del punto deben revisarse con el plano."],
      ["Archivo generado","Ajuste de dos tensiones fase-fase + VN, con punto trifásico fase-tierra","Clasificación parcial. La etiqueta escrita no resuelve los bornes."],
      ["CSV y DEX","CSV 7SJ62155EE923HH0----0S----------. DEX 7SJ62155EE923HH0----0B----------.","Primero identifica si describen el mismo respaldo físico."]]}},
    {titulo:"Qué comprobar antes de cerrar", pasos:["Identifica el mismo TAG y revisión para plano, CSV, DEX, TEA-X y printout.","Traza los pares de bornes desde el TP a los canales de tensión. Distingue tensiones de fase de la entrada residual.","En S5 alinea el ajuste de conexión, el punto de medida y la función que usa la tensión. Comprueba en la copia offline y registra las discrepancias que sigan abiertas."]}
  ],
  alimentador: [
    {titulo:"Lee el caso en orden", parrafos:["El selector S4 0613A pide 3I₀ calculada. En el bloque básico de tierra disponible no estaba demostrado un selector equivalente. Registra pendiente estructural, identifica una variante con esa fuente y comprueba que quede enlazada al punto correcto. Evita aplicar umbrales en una función que toma IN medida si el origen usa la suma de fases.","El ajuste 8301 contiene 15 minutos y tres subperíodos. La regla obtiene 15 minutos de ventana y 5 de actualización. La sincronización proviene del ajuste separado. En el fallo de interruptor, la escritura de umbral y tiempo deja por comprobar el arranque, los contactos auxiliares y la ruta de disparo.","Los TC de tierra y fases coinciden en su relación (100/5 A) en el CSV. El destino declara trifásico + IN. Sigue el cableado para verificar esa conexión. El printout identifica la configuración como V11.02.01 y la prueba reutiliza la referencia como plantilla. Una coincidencia puede venir de la base."]}
  ],
  compacto: [
    {titulo:"Separa dos trabajos: medida y térmica", parrafos:["El CSV pide IE medida con TC 400/1 A. El printout muestra el neutro separado en 1C7–1C8 y el TEA-X de referencia declara solo fases. Identifica la entrada de neutro y su enlace al grupo antes de trasladar umbrales. Cada etapa de tiempo definido que está inactiva en origen se verifica por separado.","El S4 4204, de 90 % en el caso, alimenta el aviso térmico y la reposición de operación cuando la variante separa ambos. Si un destino expresa fracción bajo la misma base, 90 % equivale a 0,9. Conserva las dos escrituras en la auditoría. Para enfriamiento, usa 4203 en minutos y 4207 como factor. La conversión a segundos es explícita.","El manual S4 del caso describe memoria no volátil. El manual 7SX800 V08.70 describe hasta 500 minutos de conservación sin alimentación. Confirma la duración aplicable al equipo antes de dar por equivalente la opción. El printout S5 identifica la configuración como V11.00.01."]}
  ],
  transformador: [
    {titulo:"Tres comprobaciones antes de aceptar los lados", pasos:["Confirma la asociación S1:M1 y S2:M2. Verifica el TC de cada lado, la polaridad y el grupo vectorial. Repite la asignación de la sobrecorriente del lado 2 con el punto que corresponde.","Mantén documentada la discrepancia de IX1. El printout (p. 27 PDF) muestra el punto de neutro con ID 3 y 79 A nominales. El TEA-X indica ID 5 y 2547,13354 A en el grupo de neutro. Comprueba la revisión, la base y el circuito antes de aceptar la habilitación de tierra.","Traslada los campos cuya semántica está demostrada. Por ejemplo, 1272A representa tres ciclos de bloqueo cruzado de segundo armónico. A 50 Hz se obtiene 0,06 s. Verifica la resolución del campo destino."]},
    {titulo:"Qué hacer con la diferencial", parrafos:["Una corriente que atraviesa el transformador produce corrientes distintas en sus lados. La función las compensa por relación y desfase antes de evaluar la diferencia. Durante una falla externa la estabilización busca evitar disparos indebidos aunque los TC introduzcan error. SIPROTEC 4 y 5 de este caso calculan de manera distinta la corriente de estabilización.","Compara las bases y ambos criterios de cálculo antes de traducir las pendientes y los puntos de quiebre. Simula puntos de operación y reposición según el estudio, y ensaya las zonas aprobadas con personal calificado. En el caso histórico la diferencial normal y rápida quedan OFF por el estado de origen, aunque se hayan podido escribir ajustes latentes."]}
  ]
};
