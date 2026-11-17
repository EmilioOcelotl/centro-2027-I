# Sesión 14 · Strudel e Hydra

Que el sonido y la imagen salgan del mismo código. Primero el prompt y el
pseudocódigo, para entender qué piezas hay. Después la versión que corre en el
editor de Hydra y la misma, convertida en página para subirla a GitHub Pages.

| Archivo | Dónde corre |
|---|---|
| [`strudel-en-hydra.js`](strudel-en-hydra.js) | [hydra.ojack.xyz](https://hydra.ojack.xyz/): Strudel dentro de Hydra, con una extensión |
| [`pagina/index.html`](pagina/index.html) | El mismo código como página: se abre con doble clic y se sube a GitHub Pages |
| [`hydra-en-strudel.js`](hydra-en-strudel.js) | [strudel.cc](https://strudel.cc/): el camino inverso, Hydra dentro de Strudel |


## 1 · El prompt

Un objetivo, el entorno y lo que se tiene que ver y oír. Lo que está entre
corchetes se cambia por lo de cada proyecto.

```
Entorno: el editor de Hydra (hydra.ojack.xyz). Strudel entra con la extensión
hydra-strudel: await loadScript(...) y await initHydraStrudel().

Quiero que el sonido y la imagen salgan del mismo patrón de mininotación.
El patrón [figura] toca las notas y también mueve [el parámetro de la imagen:
frecuencia del osc, lados de la figura, repeticiones del kaleid].

Restricciones:
- Todo en un solo bloque que se pegue en el editor.
- Las capas de sonido van en un solo stack(...).play(); cada play reemplaza
  al anterior.
- La imagen lee los patrones con P(patron).
- No uses src, shape ni speed de Strudel: esos nombres son de Hydra.

Expón como constantes al inicio: los patrones compartidos y la velocidad
(.slow). Nombres de variables en español que digan lo que hacen, y un
comentario en cada bloque.

Lo que se tiene que percibir: [cuando cambia la nota cambia ...; en cada
golpe de bombo la imagen ...].
```

Para el camino inverso cambian tres líneas: el entorno es strudel.cc con
`await initHydra()`, las capas van con `$:` y la imagen lee los patrones con
`H(patron)`.


## 2 · El pseudocódigo

```
ARRANQUE
    cargar el motor de imagen
    cargar el motor de sonido
    esperar un clic                     ← el navegador no deja sonar sin él

PUENTE                                  ← lo que comparten los dos
    figura = un patrón de números       (notas, lados, frecuencias)
    golpe  = un número por tiempo       (fuerza de cada golpe)

SONIDO
    tocar figura como notas
    tocar bombo y caja alineados con golpe

IMAGEN, en cada cuadro
    leer figura en este instante  → un parámetro de la imagen
    leer golpe en este instante   → otro parámetro
    dibujar

RELOJ
    uno solo: el de Strudel. La imagen pregunta qué valor toca ahora.
```

El sonido no "le avisa" a la imagen. Los dos leen el mismo patrón con el mismo
reloj, y por eso coinciden. La otra opción es que la imagen escuche: `a.fft`
oye el micrófono, el micrófono oye las bocinas. Funciona, pero depende del
volumen y del ruido del salón.

Cómo se llama cada pieza en cada lado:

| Pieza | Strudel en Hydra | Hydra en Strudel |
|---|---|---|
| Arranque | `loadScript(...)` + `initHydraStrudel()` | `initHydra()` |
| Capas de sonido | `stack(...).play()` | una línea `$:` por capa |
| Leer un patrón desde la imagen | `P(patron)` | `H(patron)` |
| Tempo | `.slow(2)` en el patrón | `setcpm(30)` |
| Detener | `Ctrl+.` o `shush()` | `Ctrl+.` |


## 3 · Subir la página a GitHub Pages

Una página estática es un `index.html` que el navegador abre tal cual: no hace
falta servidor. GitHub la publica gratis si el repositorio es público.

1. En [github.com](https://github.com/) → **New repository**. Público, con
   cualquier nombre (por ejemplo `pieza-final`).
2. **Add file → Upload files**, arrastrar `index.html` y **Commit changes**.
3. **Settings → Pages**. En *Branch* elegir `main` y la carpeta `/ (root)`,
   y **Save**.
4. En uno o dos minutos la página queda en
   `https://<usuario>.github.io/<repositorio>/`.

Cosas que fallan seguido:

- El archivo tiene que llamarse `index.html`, en minúsculas.
- Si hay imágenes o sonidos propios, se suben al mismo repositorio y se llaman
  con rutas relativas: `"fotos/plano1.jpg"`, no `C:\Users\...`. Las mayúsculas
  cuentan: `Plano1.jpg` y `plano1.jpg` son archivos distintos.
- Para cambiar la página se vuelve a subir el archivo; el cambio tarda un
  minuto en aparecer.
- Un sketch de Processing no corre en una página. Hydra, Strudel y p5.js sí.
