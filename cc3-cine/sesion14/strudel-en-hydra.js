// Sesión 14 · Strudel en Hydra — Código Creativo 3 · Cine
//
// Se pega en hydra.ojack.xyz y se corre todo con Ctrl+Shift+Enter.
// Si no suena, clic una vez en el canvas: el navegador no deja sonar audio
// hasta que alguien hace clic.
//
// Ctrl+. o shush() detiene el sonido. hush() limpia la imagen, como siempre.
//
// Strudel entra con una extensión que no es oficial (hydra-strudel). Trae una
// versión vieja de Strudel: no hay setcpm ni $:. Al cargarse pone sus propias
// funciones encima de las de Hydra (noise, entre otras), por eso el paso 0.


// ── 0 · GUARDAR HYDRA · antes de que Strudel pise los nombres ────────

// Después de initHydraStrudel(), todo lo de Hydra se llama con H.:
// H.osc, H.noise, H.shape, H.src, H.solid, H.render.
// window.__H || ... hace que al volver a correr no se guarden las de Strudel.
window.__H = window.__H || { osc, noise, shape, src, solid, render }
const H = window.__H


// ── 1 · ESCUCHAR A STRUDEL · también antes de cargarlo ───────────────

// Todo lo que va a las bocinas pasa también por un analizador. Así la imagen
// oye a Strudel directo, sin micrófono y sin el ruido del salón.
if (!window._tapPatched) {
  window._tapPatched = true
  const connectOriginal = AudioNode.prototype.connect
  AudioNode.prototype.connect = function (destino, ...resto) {
    const r = connectOriginal.call(this, destino, ...resto)
    if (destino instanceof AudioDestinationNode) {
      const ctx = destino.context
      if (!ctx._analizador) {
        ctx._analizador = ctx.createAnalyser()
        ctx._analizador.fftSize = 1024
        ctx._analizador.smoothingTimeConstant = 0.6
        window._analizador = ctx._analizador
      }
      connectOriginal.call(this, ctx._analizador)
    }
    return r
  }
}


// ── 2 · ARRANQUE · una sola vez ──────────────────────────────────────

await loadScript("https://cdn.jsdelivr.net/gh/atfornes/Hydra-strudel-extension@1/hydra-strudel.js")
await initHydraStrudel()

// Las cajas de ritmos (RolandTR909, LinnDrum, OberheimDMX…) para .bank()
await samples('https://raw.githubusercontent.com/felixroos/dough-samples/main/tidal-drum-machines.json')


// ── 3 · BANDAS DE AUDIO · lo que antes era a.setBins(4) y a.fft ──────

// audio.fft[0] graves … audio.fft[3] agudos, de 0 a 1.
// cutoff: abajo de eso cuenta como silencio. ganancia: multiplica todo.
const audio = { fft: [0, 0, 0, 0], cutoff: 0.35, ganancia: 1.0 }
const rangos = [[1, 3], [3, 13], [13, 85], [85, 340]]
const datos = new Uint8Array(512)

// update corre en cada cuadro de Hydra.
update = () => {
  const an = window._analizador
  if (!an) return
  an.getByteFrequencyData(datos)
  rangos.forEach(([i0, i1], k) => {
    let suma = 0
    for (let i = i0; i < i1; i++) suma += datos[i]
    const crudo = suma / (i1 - i0) / 255
    const v = Math.max(0, (crudo - audio.cutoff) / (1 - audio.cutoff)) * audio.ganancia
    audio.fft[k] = audio.fft[k] * 0.5 + v * 0.5
  })
}


// ── 4 · EL PUENTE · los patrones que comparten sonido e imagen ───────

// Notas MIDI: 48 es un do grave. El mismo número es la frecuencia del osc.
// El tempo va en el patrón (.slow): si se cambia con .cpm() en el stack,
// el sonido se acelera y P() se queda con el tempo de antes.
figura = "48 51 55 [58 62]*2".slow(2)


// ── 5 · SONIDO ───────────────────────────────────────────────────────

// Todas las capas en un solo stack: cada .play() reemplaza al anterior.
stack(
  note(figura).s("triangle").gain(0.6),
  s("bd ~ sd ~").bank("RolandTR909"),
  s("hh*8").bank("RolandTR909").gain(0.4),
).play()


// ── 6 · IMAGEN · con H. ──────────────────────────────────────────────

// Dos formas de juntar, en la misma imagen:
//   P(figura)   lee el patrón en este instante: cambia la nota, cambia el osc.
//   audio.fft   escucha lo que suena: el bombo agranda, los agudos colorean.
// En las funciones de tiempo, ({ time }) => …, no time suelto.
H.osc(P(figura), 0.05, 1.2)
  .kaleid(4)
  .colorama(() => audio.fft[3] * 0.5)
  .scale(() => 1 + audio.fft[0] * 1.5)
  .rotate(({ time }) => time * 0.1)
  .out()


// ── 7 · PARA SEGUIR ──────────────────────────────────────────────────

// Cambiar figura y volver a correr sólo esa línea y el stack (Ctrl+Enter):
// cambian el sonido y la imagen al mismo tiempo.
//
// Si la imagen reacciona demasiado o nada: audio.cutoff = 0.2 (más sensible)
// o audio.ganancia = 2.
//
// Capas en varias salidas, como siempre, pero con H.:
// H.noise(1.5, 0.05).colorama(() => audio.fft[1]).out(o1)
// H.src(o0).layer(H.src(o1).mask(H.shape(4, 0.7, 0.4))).out(o2)
// H.render(o2)
