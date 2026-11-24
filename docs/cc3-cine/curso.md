---
# ─────────────────────────────────────────────────────────────
#  Código Creativo · Cine — configuración del sitio.
#  Todo lo que ve el alumno sale de este frontmatter.
#  Guía completa de campos: ../../../plantilla-curso/plantilla.md
#
#  PROVISIONAL (3 ago 2026): mismo programa oficial de CENTRO que cc3-ai
#  —"Programación orientada a objetos en el diseño"—, con los ejercicios
#  aterrizados en cine. Está pendiente releer las 16 como doble diamante,
#  igual que en cc3-ai.
# ─────────────────────────────────────────────────────────────

# 1 · IDENTIDAD
universidad: "CENTRO"
programa: "Cine"
titulo: "Código Creativo 3"
edicion: "2027-I"
imparte: "Emilio Ocelotl"
grupos: []                          # ["Grupo A", "Grupo B"] si hay más de uno

intro: "Programación orientada a objetos en el diseño. Al finalizar el curso el alumno aplicará conocimientos de programación orientada a objetos en Processing para realizar manipulación de imágenes fijas y composiciones animadas. Podemos usar otras plataformas y explorar otros paradigmas, se resuelve sobre la marcha."
caption: ""                         # vacío = sin frase bajo el diagrama; borra la línea para la de por defecto

# 2 · ACUERDO SOBRE EL USO DE IA — sale en la portada, bajo el objetivo.
#     'texto' admite una cadena o una lista de puntos. Sin 'ia' —o con 'texto'
#     vacío— el recuadro no aparece.
ia:
  titulo: "Uso de inteligencia artificial"
  texto: "En este curso está permitido usar Inteligencia Artificial generativa para la escritura de código. Las ideas y planeación deberán realizarse con escritura convencional, están permitidos archivos digitales o analógicos. "

# 3 · CALENDARIO
calendario:
  inicio: 2026-08-03                # primer día del semestre: la 1ª sesión es el
                                    # primer martes a partir de esta fecha
  dias: [martes]                    # [lunes, miercoles] si son dos por semana
  festivos: [2026-10-20]            # no hubo clase; el programa se recorre una semana
  descansos:
    - {de: 2026-10-05, a: 2026-10-09, etiqueta: "Receso"}

# 4 · ESTRUCTURA — define la forma del diagrama y la evaluación
estructura:
  iteraciones:
    - {nombre: "Pixeles e imagen fija", sesiones: [1, 8],  nota: "Transformaciones, vectores, programación orientada a objetos, manipulación de imagen fija y una primera entrada al audio."}
    - {nombre: "Audio",   sesiones: [9, 16], nota: "Sonido, formas sinusoidales y ruido aplicados a la animación."}
  entregas:                         # caen en una sesión y cierran la iteración
    - {sesion: 9,  etiqueta: "Trabajo parcial", peso: 30}
    - {sesion: 16, etiqueta: "Trabajo final",             peso: 40}
  continuas:                        # se califican sin fecha fija
    - {etiqueta: "Actividades", peso: 30}

# 5 · SESIONES — el número de sesiones define la duración del curso.
sesiones:
  # 'desc' admite una lista. Con varios puntos conviene la forma en bloque:
  # las claves de la sesión van sangradas a la columna que abre el guion.
  # 'codigo' es aparte de 'desc': el código base de la sesión, el que se copia
  # y se pega. Sale al pie de la tarjeta, frente a 'tool'. Ver la S3 de cine.
  - n: 1
    titulo: "Encuadre y pixeles"
    tool: "Hydra"
    desc:
      - "Presentaciones. Curso, profesor, alumnxs"
      - "Acuerdo sobre el uso de IA en la clase"
      - "Evaluación y resultados esperados"
      - "Puntualidad y tolerancia"
      - "Metodología y contenido que puede ser flexible"
      # un punto de 'desc' admite {texto, url} cuando hay a dónde ir
      - {texto: "Actividad: rejilla de pixeles", url: "pixeles/"}
      - "Actividad con Hydra e introducción a pixeles"
      - "Funciones con Hydra y modificaciones específicas"
      - ¿Qué podríamos hacer con esto?
  - n: 2
    titulo: "Patrones dibujados, ideas divergentes sobre el proyecto parcial"
    tool: "Hydra"
    desc:
      - "Repaso de lo que vimos la semana pasada. ¿Qué podríamos hacer con esto?"
      - "Efectos Modificadores y manipulaciones con Hydra"
      - "Pixeles, fotogramas y texturas"
      - "Conformación de equipos y primer acercamiento al proyecto parcial."
  - n: 3
    titulo: "Iteraciones y pixeles: color sólido y gradiente"
    tool: "Processing"
    desc:
      - "¿Qué necesitamos para los proyectos que estamos proponiendo?"
      - "Primero vemos a dónde vamos a llegar: un slitscan corriendo"
      - "Retomar Processing: setup, draw y size"
      - "Ejercicio de color sólido: dos iteraciones y la lista de pixeles"
      - "La rejilla que numeramos en la primera sesión, ahora en código: i = x + y * width"
      - "Ejercicio de gradiente: dos colores definidos en variables, uno de cada lado del canvas"
      - "Leer pixeles de la cámara: una columna, y de ahí el slitscan"
      - {texto: "Referencia: pixels[]", url: "https://processing.org/reference/pixels.html"}
    codigo: {texto: "sesion03.pde", url: "https://github.com/EmilioOcelotl/centro-2027-I/blob/main/cc3-cine/sesion03/sesion03.pde"}
  - n: 4
    titulo: "Exploración libre con el micrófono y Hydra"
    tool: "Hydra"
    desc:
      - "Comentario general sobre audio y las computadoras."
      - "Transducciones como el eje de las modificaciones que estamos haciendo."
      - "Reproducción de muestras, síntesis y análisis de audio."
      - "El micrófono como una señal de entrada que se puede analizar."
      - "Transformada Rápida de Fourier y espectro"
      - "Funciones de audio dentro de Hydra"
      - "Ejercicio sencillo con fft"
      - "Ejercicio libre usando la función fft en al menos un lugar."
      - {texto: "Referencia: funciones de Hydra", url: "https://hydra.ojack.xyz/api/"}
      - {texto: "Referencia: audioreactividad en Hydra (a.fft, setBins, setSmooth, setScale)", url: "https://hydra.ojack.xyz/docs/docs/learning/guides/audio/"}
      - {texto: "Audio en Processing, para la sesión 15", url: "https://processing.org/tutorials/sound"}
  - n: 5
    titulo: "Objetivos del proyecto parcial y escritura de prompts"
    tool: "Papel · IA generativa"
    desc:
      - "Actividad: definir los objetivos del proyecto parcial. Tienen jerarquía cuál va primero y cuál depende de algo sin resolver."
      - "Los primeros son estimaciones ¿Qué es necesario?"
      - "Investigación breve. de dónde viene la técnica que quieres usar y con qué se hace. Audio, sistema de partículas, modificaciones con datamosh."
      - "Un objetivo por prompt. Es importante definir el resultado perceptual"
      - "Una plantilla podría ser: entorno (Processing o Hydra), qué quiero, qué restrinjo, qué expongo como constantes, nombres de variables que digan lo que hacen y comentarios."
      - "Por favor consideren el entorno que va a necesitar su proyecto."
  - n: 6
    titulo: "Asesorías"
    tool: "Processing"
    desc:
      - "Asesorías y preparación del proyecto parcial"
      - "Vamos a revisar los códigos que están preparando"
  - n: 7
    titulo: "Asesorías II"
    tool: "Processing"
    desc:
      - "Asesorías y preparación del proyecto parcial"
      - "Vamos a revisar los códigos que están preparando"
    codigo:
      - {texto: "encuadre.js", url: "https://github.com/EmilioOcelotl/centro-2027-I/blob/main/cc3-cine/sesion07/encuadre.js"}
      - {texto: "montaje.js",  url: "https://github.com/EmilioOcelotl/centro-2027-I/blob/main/cc3-cine/sesion07/montaje.js"}
      - {texto: "datamosh.js", url: "https://github.com/EmilioOcelotl/centro-2027-I/blob/main/cc3-cine/sesion07/datamosh.js"}
  - n: 8
    titulo: "Asesorías III"
    tool: ""
    desc:
      - "Asesorías y preparación del proyecto parcial"
  - n: 9
    titulo: "Entrega parcial"
    tool: ""
    desc:
      - "Presentación del proyecto parcial"
  - n: 10
    titulo: "Introducción a Strudel: ritmo y escenas"
    tool: "Strudel"
    desc:
      - {texto: "Primero: probar y modificar el ejemplo principal", url: "https://strudel.cc/workshop/getting-started/"}
      - {texto: "Después: el tutorial de primeros sonidos", url: "https://strudel.cc/workshop/first-sounds/"}
      - "Mininotación: el ciclo, silencios, subdivisiones, repeticiones y alternancias"
      - "Efectos: volumen, velocidad, filtros, reverberación, eco"
      - "stack: varias capas al mismo tiempo, cada una con sus efectos"
      - "arrange: secciones una tras otra, medidas en ciclos"
      - "Ejercicio libre: tres escenas con stack y arrange"
      - {texto: "Referencia: primeros efectos", url: "https://strudel.cc/workshop/first-effects/"}
    codigo: {texto: "strudel.js", url: "https://github.com/EmilioOcelotl/centro-2027-I/blob/main/cc3-cine/sesion10/strudel.js"}
  - n: 11
    titulo: "Análisis de audio y proyecto final"
    tool: "Processing · Sound"
    desc:
      - "Primera mitad: análisis de audio. En la S4 lo hicimos con a.fft en Hydra; ahora lo vemos con más detalle en Processing."
      - "El mismo sonido entra a tres analizadores y cada uno lo lee de otra forma."
      - "Amplitud: qué tan fuerte suena. Un solo número para el tamaño, el brillo o la opacidad."
      - "Forma de onda: cómo se mueve en el tiempo. Muchos números entre -1 y 1."
      - "FFT: qué frecuencias contiene. Una barra por banda, de graves a agudos."
      - "Micrófono o archivo: se cambia con usarMicrofono. El archivo va en la carpeta data del sketch."
      - "Suavizado con lerp: lo mismo que a.setSmooth en Hydra."
      - "Para seguir: analisis.pde junta las bandas en graves, medios y agudos, y cada una mueve algo distinto."
      - "Segunda mitad: proyecto final. Recuperamos el proyecto parcial y pensamos qué modificaciones lleva."
      - "Hydra, Processing o Strudel: el entorno lo decide el proyecto."
    codigo:
      - {texto: "lecturas.pde", url: "https://github.com/EmilioOcelotl/centro-2027-I/blob/main/cc3-cine/sesion11/lecturas/lecturas.pde"}
      - {texto: "analisis.pde", url: "https://github.com/EmilioOcelotl/centro-2027-I/blob/main/cc3-cine/sesion11/analisis/analisis.pde"}
  - n: 12
    titulo: "Análisis de audio y proyecto final (segundo grupo)"
    tool: "Processing · Sound"
    desc:
      - "Misma sesión que la S11. Uno de los grupos no tiene clase en la semana de la S11 y el otro en la de la S12; con las dos sesiones, ambos se ponen al corriente."
    codigo:
      - {texto: "lecturas.pde", url: "https://github.com/EmilioOcelotl/centro-2027-I/blob/main/cc3-cine/sesion11/lecturas/lecturas.pde"}
      - {texto: "analisis.pde", url: "https://github.com/EmilioOcelotl/centro-2027-I/blob/main/cc3-cine/sesion11/analisis/analisis.pde"}
  - n: 13
    titulo: "Planeación del proyecto final"
    tool: ""
    desc:
      - "Primera sesión con los dos grupos juntos después del desfase."
      - "Planeación del proyecto final."
  - n: 14
    titulo: "Strudel e Hydra, y una página en GitHub Pages"
    tool: "Strudel · Hydra · GitHub Pages"
    desc:
      - "Que el sonido y la imagen salgan del mismo código."
      - "Primero el prompt y el pseudocódigo: arranque, puente, sonido, imagen y un solo reloj."
      - "Strudel en Hydra: el mismo patrón toca las notas y mueve la imagen con P(), y la imagen escucha a Strudel por dentro con un analizador, sin micrófono."
      - "El camino inverso, Hydra en Strudel, con initHydra y H()."
      - "El mismo código como página: un index.html que se abre con doble clic."
      - "Subir la página a GitHub Pages para que se pueda consultar."
      - {texto: "Prompt, pseudocódigo y pasos para Pages", url: "https://github.com/EmilioOcelotl/centro-2027-I/tree/main/cc3-cine/sesion14"}
      - {texto: "Referencia: Hydra en Strudel", url: "https://strudel.cc/learn/hydra/"}
      - {texto: "Referencia: GitHub Pages", url: "https://docs.github.com/es/pages/getting-started-with-github-pages/creating-a-github-pages-site"}
    codigo:
      - {texto: "strudel-en-hydra.js", url: "https://github.com/EmilioOcelotl/centro-2027-I/blob/main/cc3-cine/sesion14/strudel-en-hydra.js"}
      - {texto: "index.html", url: "https://github.com/EmilioOcelotl/centro-2027-I/blob/main/cc3-cine/sesion14/pagina/index.html"}
      - {texto: "hydra-en-strudel.js", url: "https://github.com/EmilioOcelotl/centro-2027-I/blob/main/cc3-cine/sesion14/hydra-en-strudel.js"}
  - n: 15
    titulo: "Asesorías de cierre"
    tool: ""
    desc:
      - "Asesorías y preparación del trabajo final"
      - "Revisamos los códigos y las páginas que están preparando"
  - n: 16
    titulo: "Entrega final"
    tool: ""
    desc:
      - "Trabajo final desarrollando procesos de composición animada"

# 6 · REFERENCIAS — lista al final del documento, antes del colofón.
#     Cada entrada es una cadena, o un mapa {texto, url} si hay a dónde ir.
#     Sin 'referencias' —o con la lista vacía— la sección no aparece.
referencias: []
# referencias:
#   - "Autor, A. (2020). Título. Editorial."
#   - {texto: "Nombre del recurso", url: "https://ejemplo.org"}

# 7 · COLOFÓN — columnas del pie de página. Sin 'colofon' ni 'grupos' el pie no
#     aparece en pantalla; impreso conserva la URL del sitio.
colofon:
  - titulo: "Herramientas"
    texto:
      - "Processing como entorno de desarrollo para la manipulación de imágenes fijas y composiciones animadas."
      - "Brightspace para la comunicación y la evaluación."
  - titulo: "Trabajo independiente"
    texto:
      - "Búsqueda y revisión de proyectos de referencia y de canales de YouTube."
      - "Ejercicios aplicados a conceptos de la carrera."
      - "Ejercicios interactivos aplicados a conceptos de la carrera."
  - titulo: "Asistencia"
    texto: "Para acreditar el curso es necesario contar con el 80% de asistencia."
---

<!-- El motor v1 sólo usa el frontmatter de arriba. -->
