// Sesión 14 · Strudel en Hydra — Código Creativo 3 · Cine
//
// Se pega en hydra.ojack.xyz y se corre todo con Ctrl+Shift+Enter.
// Antes hay que hacer clic una vez en la página: el navegador no deja sonar
// audio hasta que alguien hace clic.
//
// Ctrl+. o shush() detiene el sonido. hush() limpia la imagen, como siempre.
//
// Strudel entra con una extensión que no es oficial (hydra-strudel, de olivia
// y TACHA). Trae una versión vieja de Strudel: no hay setcpm ni $:, y los
// nombres src, shape y speed se quedan con Hydra.


// ── 1 · ARRANQUE · una sola vez ──────────────────────────────────────

await loadScript("https://cdn.jsdelivr.net/gh/atfornes/Hydra-strudel-extension@1/hydra-strudel.js")
await initHydraStrudel()


// ── 2 · EL PUENTE · los patrones que comparten sonido e imagen ───────

// Notas MIDI: 48 es un do grave. El mismo número es la frecuencia del osc.
figura = "48 51 55 [58 62]*2".slow(2)

// Un número por tiempo, alineado con el bombo y la caja de abajo.
golpe = "1.4 1 1.2 1"


// ── 3 · SONIDO ───────────────────────────────────────────────────────

// Todas las capas en un solo stack: cada .play() reemplaza al anterior.
stack(
  note(figura).s("triangle").gain(0.6),
  s("bd ~ sd ~").bank("RolandTR909"),
  s("hh*8").bank("RolandTR909").gain(0.4),
).play()


// ── 4 · IMAGEN ───────────────────────────────────────────────────────

// P() lee el valor del patrón en este instante, en cada cuadro.
osc(P(figura), 0.05, 1.2)
  .kaleid(4)
  .scale(P(golpe))
  .out()


// ── 5 · PARA SEGUIR ──────────────────────────────────────────────────

// Cambiar figura o golpe y volver a correr sólo esa línea (Ctrl+Enter):
// cambian el sonido y la imagen al mismo tiempo.
//
// Otra vía, sin puente: a.fft escucha el micrófono, y el micrófono oye las
// bocinas. Funciona, pero depende del volumen y del ruido del salón.
// osc(10, 0.1, () => a.fft[0] * 4).out()
