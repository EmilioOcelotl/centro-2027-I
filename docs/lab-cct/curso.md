---
# ─────────────────────────────────────────────────────────────
#  Laboratorio de ciencia, creatividad y tecnología — configuración del sitio.
#  Todo lo que ve el alumno sale de este frontmatter.
#  Guía completa de campos: ../../../plantilla-curso/plantilla.md
#
#  LÓGICA DEL CURSO (3 ago 2026): dos iteraciones que responden a preguntas
#  distintas, no a dos mitades del mismo temario.
#    I1 (1–8)  Mapear     — minimapper: el ciclo completo con una herramienta
#                           que corre en cualquier navegador, sin cuenta ni
#                           licencia ni instalación.
#    I2 (9–14) Resolver   — TouchDesigner entra POR DEMANDA. En la sesión 9
#                           cada equipo nombra el aspecto que su proyecto
#                           necesita y minimapper no da; ESO fija el orden y
#                           el contenido de las sesiones 10 a 13.
#  Corrige lo aprendido en 2026-II: 16 sesiones de una sola herramienta pesada
#  se vuelven cuesta arriba; empezar por lo que da imagen inmediata engancha.
# ─────────────────────────────────────────────────────────────

# 1 · IDENTIDAD
universidad: "CENTRO"
programa: "Laboratorio"   # ¿es sólo de Interiores o abierto a varias carreras?
titulo: "Laboratorio de ciencia, creatividad y tecnología"
edicion: "2027-I"
imparte: "Emilio Ocelotl"
grupos: []                          # ["Grupo A", "Grupo B"] si hay más de uno

intro: "Iluminación y videomapping como materiales de proyecto. Al finalizar el curso proyectarás una pieza propia sobre un objeto y una superficie no plana. Primero mapeamos con minimapper y después abrimos TouchDesigner para resolver lo que cada proyecto pida: geometría compleja, detección de persona, audio reactivo o sistemas de partículas."
caption: ""                         # vacío = sin frase bajo el diagrama; borra la línea para la de por defecto

# 2 · ACUERDO SOBRE EL USO DE IA — sale en la portada, bajo el objetivo.
#     'texto' admite una cadena o una lista de puntos. Sin 'ia' —o con 'texto'
#     vacío— el recuadro no aparece.
ia:
  titulo: "Uso de inteligencia artificial"
  texto: "Como parte de la metodología del curso es necesario llegar a un acuerdo claro para el uso de inteligencia artificial. Punto de partida: está permitida para escribir código; el concepto, la definición del proyecto y las decisiones de montaje se sostienen con escritura y dibujo propios."

# 3 · CALENDARIO
calendario:
  inicio: 2026-08-03                # primer día del semestre: la 1ª sesión es el
                                    # primer viernes a partir de esta fecha
  dias: [viernes]                   # [lunes, miercoles] si son dos por semana
  festivos: [2026-10-23]            # no hubo clase; el programa se recorre una semana
  descansos:
    - {de: 2026-10-05, a: 2026-10-09, etiqueta: "Receso"}

# 4 · ESTRUCTURA — define la forma del diagrama y la evaluación
estructura:
  iteraciones:
    - {nombre: "Mapear",   sesiones: [1, 8],  nota: "Un ciclo completo con minimapper: síntesis visual, fuentes, superficie, montaje y proyección."}
    - {nombre: "Afinar", sesiones: [9, 14], nota: "Soluciones específicas: cada equipo nombra su aspecto no resuelto y de ahí sale el contenido."}
  entregas:                         # caen en una sesión y cierran la iteración
    - {sesion: 8,  etiqueta: "Proyección parcial", peso: 30}
    - {sesion: 14, etiqueta: "Proyección final",   peso: 40}
  continuas:                        # se califican sin fecha fija
    - {etiqueta: "Bitácora y ejercicios", peso: 30}

# 5 · SESIONES — el número de sesiones define la duración del curso.
sesiones:
  # 'desc' admite una lista. Con varios puntos conviene la forma en bloque:
  # las claves de la sesión van sangradas a la columna que abre el guion.
  # 'codigo' es aparte de 'desc': el código base de la sesión, el que se copia
  # y se pega. Sale al pie de la tarjeta, frente a 'tool'. Ver la S3 de cine.
  - n: 1
    titulo: "Encuadre y primera imagen"
    tool: "Hydra"
    desc:
      - "Presentaciones. Curso, profesor, alumnxs"
      - "Acuerdo sobre el uso de IA en la clase"
      - "Evaluación, bitácora y resultados esperados"
      - "Puntualidad y tolerancia"
      - "Texturas y Hydra. Exploración de sketches existentes y generadores básicos"
      - "Siguiente paso: modulaciones"
      - "Actividad: Descripción de la textura ¿dónde la podríamos proyectar?"
  - n: 2
    titulo: "Cambio en clase 2"
    tool: ""
    desc:
      - "Pendiente reagendar o encontrar una solución."
  - n: 3
    titulo: "Cámara y caleidoscopio"
    tool: "Hydra"
    desc:
      - "¿Qué han hecho en la otra clase?" 
      - "Interfaz presentada la semana pasada"
      - "La cámara como una posible entrada al sistema"
      - "Modificaciones para la cámara y render final."
      - "Captura de pantalla y subir a brightspace"
      - "Investigación:¿Qué es videomapping?"
      - "Pensar en tres posibles proyectos"
  - n: 4
    titulo: "Fuentes y quad"
    tool: "minimapper"
    desc:
      - "Definir que necesitamos, escala y opciones de los proyectos"
      - "Minimapper como una opción para los proyectos de la primera iteración"
      - "Tipos de fuentes: hydra, video, imagen, cámara, carrusel"
      - "Exploración libre en minimapper"
      - "Mapeo sobre objetos del salón de clase"
  - n: 5
    titulo: "Definir el proyecto parcial"
    tool: "Papel + Minimapper"
    desc:
      - "Continuaremos explicando mini mapper"
      - "Imágenes, videos y cámara"
      - "Prueba con https://giphy.com/"
      - "De ese sitio podemos descargar los videos o poner el enlace directamente"
      - "Formato para el enlace: https://media.giphy.com/media/<ID>/giphy.mp4 donde id son los últimos caracteres del enlace original"
      - "Proyecto parcial, elijan alguna opción de las que ya platicaron. Si quieren cambiar, todavía están a tiempo"
      - "Concepto, posición de la proyección, superficie, fuentes/texturas, interacción, riesgos"
  - n: 6
    titulo: "Asesorías / Escenas y modos de reproducción"
    tool: "minimapper"
    desc:
      - "Recordatorio sobre asistencia"
      - "Escenas con duración y modos de reproducción"
      - "Asesorías para el proyecto final"
      - "Piensen en escalar los proyectos, si es necesario"
      - "La siguiente semana vamos a iniciar con las proyecciones, no olviden los objetos necesarios"
      - "Es importante que busquen / generen las texturas que van a usar"
  - n: 7
    titulo: "Ensayo con proyector"
    tool: "En sitio"
    desc:
      - "Montaje sobre la superficie elegida: distancia, encuadre, luz ambiente, cableado"
      - "Ajuste fino del mapeo con el proyector encendido"
      - "Retroalimentación cruzada entre equipos"
      - "Plan B por escrito para el día de la entrega"
  - n: 8
    titulo: "Proyección parcial"
    tool: ""
    desc:
      - "Proyección mapeada sobre una superficie plana o de bajo relieve"
      - "Mínimos: dos quads, dos tipos de fuente y una decisión de código explicada"
      - "Entrega de la plantilla y del archivo de sesión"
      - "Retroalimentación colectiva y primer corte de bitácora"
  - n: 9
    titulo: "Interactividad"
    tool: "Navegador · MediaPipe"
    desc:
      - "Qué viene en el segundo bloque: afinar cada proyecto, TouchDesigner y lo que pidan los proyectos"
      - "Interactividad: sensor → número → evento → rampa → parámetro"
      - "La cámara como el sensor más fácil de echar a andar. La retomamos de la sesión 3"
      - "MediaPipe: modelos que corren en el navegador y leen cuerpo, cara y manos"
      - "Ejercicio: probar cinco ejemplos. Silueta, dónde estás, qué tan cerca, manos y movimiento"
      - "Escribir en Brightspace: cuando la persona hace ___, en la imagen cambia ___, de golpe o en cuántos segundos, y qué pasa cuando se va"
      - {texto: "Página: cinco ejemplos de interacción con la cámara", url: "interaccion/"}
  - n: 10
    titulo: "Sistema: entrada, proceso, salida"
    tool: "minimapper · control"
    desc:
      - "Regreso del receso. Seguimos en minimapper: la interacción se resuelve en el navegador"
      - {texto: "Sesión 9: cinco ejemplos de interacción con la cámara", url: "interaccion/"}
      - "Recarga forzada. Chrome: Ctrl+Shift+R en Windows, Cmd+Shift+R en Mac. Safari: Cmd+Option+R"
      - "Sistema: entrada → proceso → salida."
      - "¿Qué ve cada entrada? Cambio, máscara, posición, cara, gesto"
      - "Salida: calibración. Video, imagen y cámara, con nivel, saturación y tinte en cada quad"
      - "Actividad: calibrar las fuentes del proyecto y guardar la sesión"
      - "Entrada: control en otra ventana. La cercanía de la cara llega a minimapper como número"
      - "Proceso: conectar la señal a un quad. Destino (nivel, saturación o tinte) e invertir. La salida sigue a la lectura, sin suavizado"
      - "En Hydra: () => sensor.cercania"
      - "Concepto importante: pantalla de control y pantalla de proyección"
      - {texto: "minimapper", url: "https://emilioocelotl.github.io/minimapper/"}
  - n: 11
    titulo: "Sonido, dos pantallas y el sistema del proyecto"
    tool: "Strudel · minimapper · control"
    desc:
      - "Recarga forzada de minimapper y control. Chrome: Ctrl+Shift+R en Windows, Cmd+Shift+R en Mac. Safari: Cmd+Option+R"
      - "Strudel: sonido escrito con código, en el navegador, sin instalar nada"
      - {texto: "Probar y modificar el ejemplo principal", url: "https://strudel.cc/workshop/getting-started/"}
      - {texto: "Tutorial de primeros sonidos", url: "https://strudel.cc/workshop/first-sounds/"}
      - "Strudel y minimapper todavía no se conectan: suenan lado a lado, cada uno en su ventana"
      - "minimapper en dos pantallas: control en la laptop, salida en el proyector"
      - "Nuevo en control: mover vértices, escenas y reproducción en bucle. En la salida, doble clic para pantalla completa"
      - "Práctica: dibujar dos quads y dos escenas en minimapper, cerrarlo, abrir la salida en el proyector y calibrar desde control"
      - "Cada página en su ventana, no en pestañas. Primero pantalla completa, después calibrar"
      - "Proyecto final: entrada → proceso → salida. Qué sensor y qué ve, a qué parámetro va, de golpe o en cuántos segundos, qué superficies y escenas, qué sonido"
      - "Escribir en Brightspace: lo que su sistema necesita y minimapper todavía no da"
      - {texto: "minimapper", url: "https://emilioocelotl.github.io/minimapper/"}
      - {texto: "salida", url: "https://emilioocelotl.github.io/minimapper/?salida"}
  - n: 12
    titulo: "minimapper en dos ventanas"
    tool: "minimapper"
    desc:
      - "Recarga forzada de minimapper. Chrome: Ctrl+Shift+R en Windows, Cmd+Shift+R en Mac. Safari: Cmd+Option+R"
      - "Nueva versión: control ya no es una página aparte. Todo sale de minimapper, en modo edición, como siempre"
      - "Presentar abre la salida en otra ventana para llevarla al proyector. La salida sigue al editor"
      - "Pestaña de interacción en el panel: el mouse o la cámara como entrada"
      - "Dos salidas: dos ventanas distintas, una en cada proyector, y cada quad elige qué parte de la textura muestra"
      - {texto: "minimapper", url: "https://emilioocelotl.github.io/minimapper/"}
  - n: 13
    titulo: "Planeación de la proyección final"
    tool: "minimapper"
    desc:
      - "Recarga forzada de minimapper. Chrome: Ctrl+Shift+R en Windows, Cmd+Shift+R en Mac. Safari: Cmd+Option+R"
      - "Planeación de la proyección final del 20 de noviembre: el sistema de cada equipo, de la entrada a la salida, armado en minimapper"
      - "Nueva versión: en la pestaña de interacción, una tarjeta por equipo con las fuentes que usa, sus lecturas en vivo y una receta para armarlo. Los proyectos sin interacción también tienen la suya"
      - "Fuentes: la cámara lee también dónde está la cara (cara_x) y cuánto se mueve la imagen (movimiento). El mic lee el volumen"
      - "Rampa: un quad con señal sube y baja en los segundos que le pongas. En Hydra: () => rampa('cercania', 3)"
      - "Escena por señal: cuando una lectura pasa el umbral, cambia a la siguiente escena"
      - "Sonido: pistas desde un archivo o un enlace, con el volumen ligado a una señal. Suenan desde la ventana del editor: ahí se conectan las bocinas"
      - "Actividad: elegir su equipo, seguir la receta con su material y guardar la sesión para el 20"
      - "Escribir en Brightspace: el nombre breve del equipo y lo que falta para el 20 (audio, video, materiales, montaje)"
      - {texto: "minimapper con las tarjetas de los equipos", url: "https://emilioocelotl.github.io/minimapper/?equipos=lab-cct"}
  - n: 14
    titulo: "Proyección final"
    tool: ""
    desc:
      - "Proyección sobre un objeto y una superficie, ante público"
      - "Entrega de bitácora completa"

# 6 · REFERENCIAS — lista al final del documento, antes del colofón.
#     Cada entrada es una cadena, o un mapa {texto, url} si hay a dónde ir.
#     Sin 'referencias' —o con la lista vacía— la sección no aparece.
referencias:
  - {texto: "minimapper — videomapping generativo en el navegador", url: "https://emilioocelotl.github.io/minimapper/"}
  - {texto: "Hydra — síntesis visual en vivo", url: "https://hydra.ojack.xyz/"}
  - {texto: "Hydra: lista de funciones", url: "https://hydra.ojack.xyz/api/"}
  - {texto: "Record3D — captura 3D con LiDAR desde iPhone o iPad", url: "https://record3d.app/"}
  - {texto: "TouchDesigner (licencia no comercial)", url: "https://derivative.ca/download"}
  - {texto: "Kantan Mapper — mapeo de superficies en TouchDesigner", url: "https://derivative.ca/UserGuide/KantanMapper"}

# 7 · COLOFÓN — columnas del pie de página. Sin 'colofon' ni 'grupos' el pie no
#     aparece en pantalla; impreso conserva la URL del sitio.
colofon:
  - titulo: "Herramientas"
    texto:
      - "minimapper y Hydra en el navegador: sin instalación, sin cuenta y sin licencia."
      - "TouchDesigner en la segunda mitad, con licencia no comercial. Corre en Windows y macOS."
      - "Brightspace para la comunicación y la evaluación."
  - titulo: "Trabajo independiente"
    texto:
      - "Bitácora: una imagen y tres líneas por sesión."
      - "Búsqueda y revisión de proyectos de referencia."
      - "Observación de superficies y espacios como material de proyecto."
  - titulo: "Asistencia"
    texto: "Para acreditar el curso es necesario contar con el 80% de asistencia."
---

<!-- El motor v1 sólo usa el frontmatter de arriba. -->
