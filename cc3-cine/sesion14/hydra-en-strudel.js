// Sesión 14 · Hydra en Strudel — Código Creativo 3 · Cine
//
// El camino inverso: se pega en strudel.cc y Hydra corre detrás del código.
// Es la forma oficial, documentada en strudel.cc/learn/hydra
//
// Ctrl+Enter corre todo. Ctrl+. detiene.


// ── 1 · ARRANQUE ─────────────────────────────────────────────────────

await initHydra()
// Con micrófono: await initHydra({detectAudio: true}) y a.fft, como en la S4.


// ── 2 · EL PUENTE · los patrones que comparten sonido e imagen ───────

setcpm(30)

let figura = "3 4 5 [6 7]*2"   // grados de la escala y lados de la figura
let golpe = "1.3 1 1.15 1"     // un número por tiempo, con el bombo y la caja


// ── 3 · SONIDO ───────────────────────────────────────────────────────

// Aquí sí hay $: cada línea con $: es una capa que suena al mismo tiempo.
$: n(figura).scale("A:minor").s("triangle").room(0.6)
$: s("bd ~ sd ~, hh*8").bank("RolandTR909").gain(0.8)


// ── 4 · IMAGEN ───────────────────────────────────────────────────────

// H() hace lo mismo que P() en Hydra: lee el patrón en cada cuadro.
shape(H(figura), 0.4, 0.01)
  .scale(H(golpe))
  .rotate(() => time * 0.1)
  .out()


// ── PARA SEGUIR ──────────────────────────────────────────────────────

// feedStrudel: Hydra transforma los dibujos de Strudel (scope, pianoroll).
// await initHydra({feedStrudel: 1})
// src(s0).kaleid(H("<4 5 6>")).out()
// $: s("bd*4, hh*8").scope()
