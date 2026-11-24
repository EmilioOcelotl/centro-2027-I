// Sesión 07 · Montaje con los sketches seleccionados — Código Creativo 3 · Cine
// Correr todo: Ctrl+Shift+Enter. Saltar de escena: siguiente() y Ctrl+Enter.

duracion = 15                  // segundos por escena
fundido = 2                    // 0 es corte directo


// ── ARRANQUE ────────────────────────────────────────────────────────

speed = 1
a.hide()
s0.initCam()

buffers = [o1, o2]             // o0 es la mezcla; o3 es auxiliar de `cruce`
escena = -1
enPantalla = 0
inicioPlano = time
mezcla = 0

solid(0, 0, 0).out(o1)
solid(0, 0, 0).out(o2)
solid(0, 0, 0).out(o3)

segundos = i => Array.isArray(duracion) ? duracion[i % duracion.length] : duracion

// El micrófono es uno solo: cada escena pone sus ajustes al entrar.
microfono = (bandas = 4, suave = 0.4, corte = 2, escala = 10) => {
  a.setBins(bandas)
  a.setSmooth(suave)
  a.setCutoff(corte)
  a.setScale(escala)
}

siguiente = () => {
  escena = (escena + 1) % escenas.length
  enPantalla = 1 - enPantalla
  const buffer = buffers[enPantalla]
  escenas[escena](buffer).out(buffer)
  inicioPlano = time
}

update = () => {
  if (escena < 0 || time - inicioPlano >= segundos(escena)) siguiente()
  const f = fundido > 0 ? Math.min((time - inicioPlano) / fundido, 1) : 1
  mezcla = enPantalla === 1 ? f : 1 - f
}

src(o1).blend(src(o2), () => mezcla).out(o0)
render(o0)


// ── ESCENAS · sin .out(); yo es el buffer de cada una ───────────────

// 1 · speed = 0.35 va adentro, para no frenar a las demás
cuadro = (yo) => {
  microfono(4, 0.82, 3, 5)
  const v = 0.35
  const forma = () => shape(4)
    .scale(() => 1.15 + a.fft[0] * 0.45)
    .rotate(() => 0.05 + a.fft[1] * 0.04)
  return solid(0.2, 0.6, 0.9)
    .add(
      gradient(3 * v, 0.05)
        .rotate(0.05, () => (-0.2 + a.fft[3] * 0.025) * v)
        .posterize(2)
        .contrast(() => 0.6 + a.fft[2] * 0.45),
      [1, 0, 1, 0.5, 0, 0.6].fast(v).smooth(0.9)
    )
    .add(
      forma().scale(() => 1.15 + a.fft[0] * 0.55),
      () => 0.8 + a.fft[0] * 0.25
    )
    .mult(
      forma()
        .scale(() => 1.05 + a.fft[0] * 0.35)
        .rotate(() => 0.05 + a.fft[2] * 0.08)
        .add(
          gradient(3 * v).contrast(() => 0.6 + a.fft[2] * 0.5),
          [1, 0, 1, 0.5].fast(v).smooth(0.9)
        )
        .mult(
          src(yo).scale(() => 0.995 - a.fft[0] * 0.025),
          () => 0.55 + a.fft[0] * 0.8
        )
    )
    .diff(
      forma()
        .modulate(shape(500), () => 0.08 + a.fft[1] * 0.3)
        .scale(() => 1.15 + a.fft[0] * 0.3)
    )
    .add(gradient(2 * v).invert(), () => 0.15 + a.fft[2] * 0.6)
    .mult(gradient(() => (0.5 + a.fft[3] * 1.2) * v))
    .blend(src(yo), () => 0.15 + a.fft[0] * 0.3)
    .add(
      voronoi(0.5, 0.3 * v, () => 0.5 + a.fft[0] * 0.7)
        .thresh(() => 0.62 - a.fft[3] * 0.12)
        .posterize(2, 4)
        .luma(() => 0.7 + a.fft[2] * 0.3)
        .scale(() => 1.1 + a.fft[3] * 0.3),
      () => 0.15 + a.fft[3] * 0.25
    )
}

// 2
celdas = (yo) => {
  microfono(6, 0.35, 2, 11)
  return osc(7, -0.125)
    .modulate(voronoi(1))
    .diff(voronoi(1).mult(gradient(-1).luma(0.125)))
    .luma(0.125)
    .add(
      shape(7, () => 0.5 + a.fft[0] * 0.18)
        .scale(() => 1 + a.fft[0] * 0.35)
        .rotate(() => a.fft[2] * 0.08)
        .mult(
          voronoi(10, 2)
            .blend(yo)
            .diff(gradient(1))
            .modulate(voronoi(), () => 0.05 + a.fft[1] * 0.15)
        )
    )
    .scrollY(-0.1)
    .scrollX(0.125)
    .blend(yo)
    .blend(yo)
}

// 3
caleidoscopio = () => {
  microfono(4, 0.7, 2, 10)
  return osc(12, 0.1, 1)
    .color(40, 2, 0)
    .rotate(() => a.fft[0] * 2)
    .modulate(noise(3), () => a.fft[1] * 0.5)
    .kaleid(() => Math.floor(a.fft[2] * 6) + 3)
    .add(noise(60, 5).color(1, 1, 1), () => a.fft[3] * 0.6)
}

// 4 · su segundo buffer es o3
cruce = (yo) => {
  microfono(4, 0.4)
  osc(() => 80 + a.fft[1] * 100, 0.2, 0)
    .color(2, 0.7, 0.1)
    .mult(osc(10))
    .modulateRotate(yo, () => 0.2 + a.fft[3] * 0.5)
    .rotate(0)
    .out(o3)
  return osc(5, 0.1, 0).color(2, 0.1, 2)
    .mult(osc(10, 0.01, 0))
    .repeat(2, 1)
    .rotate(() => 0.5 + a.fft[2] * 2)
    .modulate(o3)
    .scale(1, () => a.fft[0] * 0.9 + 2)
    .diff(o3)
}

// 5 · cámara
camara = () => {
  microfono(4, 0.99)
  const fondo = () => voronoi(5, -0.1, 5)
    .add(osc(2, 0, 1)).kaleid(21)
    .scale(1, () => Math.sin(time / 3), () => Math.sin(time / 3))
    .colorama()
  return fondo()
    .mult(
      src(s0).scale(1, -1, 1)
        .diff(src(s0).scale(1.01))
        .modulateRotate(fondo(), 100),
      -0.5
    )
    .layer(
      src(s0).scale(1, -1, 1)
        .saturate(3)
        .contrast(8)
        .diff(src(s0).scale(1.01))
        .mask(
          shape(100, 0.03, 0.3)
            .scale(() => window.innerWidth / window.innerHeight, 1)
        )
    )
}

// 6 · "eye of the beholder", Alexandre Rangel, CC BY-NC-SA 4.0
// www.alexandrerangel.art.br/hydra.html
// https://creativecommons.org/licenses/by-nc-sa/4.0/ · adaptado al montaje
ojo = () => {
  microfono(4, 0.8)
  return osc().modulate(noise(3), () => a.fft[0])
    .mult(osc(9, 0, () => Math.sin(time / 1.5) + 2))
    .mult(
      noise(9, 0.03).brightness(1.2).contrast(2)
        .mult(osc(9, 0, () => Math.sin(time / 3) + 13))
    )
    .diff(
      noise(15, 0.04).brightness(0.2).contrast(1.3)
        .mult(osc(9, 0, () => Math.sin(time / 5) + 13))
        .rotate(() => time / 33)
    )
    .scale(() => Math.sin(time / 6.2) * 0.12 + 0.15)
    .modulateScale(
      osc(3, 0, 0).mult(osc(3, 0, 0).rotate(3.14 / 2))
        .rotate(() => time / 25).scale(0.39).scale(1, 0.6, 1).invert(),
      () => Math.sin(time / 5.3) * 1.5 + 3
    )
    .rotate(() => time / 22)
    .mult(shape(100, 0.9, 0.01).scale(1, () => a.fft[0] * 2, 1))
}

// 7
capas = () => osc(5)
  .add(noise(5, 0.2))
  .color(2, 0, 0)
  .layer(
    osc(5).add(noise(5, 0.2)).color(0, 1.8, 0).luma(0.25, 0.05)
  )
  .layer(
    osc(5).add(noise(5, 0.2)).color(2, 1.8, 0).luma(0.45, 0.05)
  )


// ── LA LISTA · quitar o reordenar aquí ──────────────────────────────

escenas = [cuadro, celdas, caleidoscopio, cruce, camara, ojo, capas]
