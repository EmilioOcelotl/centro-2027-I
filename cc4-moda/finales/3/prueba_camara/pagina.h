// La página que manda prueba_camara.ino. Va aparte porque el IDE se confunde
// con el JavaScript dentro de un .ino.

const char HTML[] = R"html(<!doctype html>
<html lang="es">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Prueba de la cámara</title>
<style>
  body { margin: 0; padding: 16px; background: #111; color: #ddd; font: 16px/1.4 system-ui, sans-serif; }
  main { display: flex; flex-wrap: wrap; gap: 16px; justify-content: center; }
  figure { margin: 0; width: min(100%, 480px); }
  img, canvas { display: block; width: 100%; aspect-ratio: 1; background: #000; }
  figcaption { padding-top: 6px; }
  #estado { text-align: center; min-height: 1.4em; color: #f90; }
</style>
<p id="estado"></p>
<main>
  <figure><img id="foto" alt="La foto de la cámara"><figcaption>La cámara, tal cual</figcaption></figure>
  <figure><canvas id="puntos" width="480" height="480"></canvas><figcaption>Lo que verían los paneles, con los ajustes de Imagen</figcaption></figure>
</main>
<script>
const foto = document.getElementById('foto');
const estado = document.getElementById('estado');
const ctx = document.getElementById('puntos').getContext('2d');
const espera = ms => new Promise(listo => setTimeout(listo, ms));

// Una petición a la vez: foto, puntos, foto, puntos…
async function pedir(ruta) {
  const r = await fetch(ruta, { signal: AbortSignal.timeout(6000) });
  if (!r.ok) throw new Error(r.status);
  return r;
}

function pintar(texto) {
  ctx.fillStyle = '#000';
  ctx.fillRect(0, 0, 480, 480);
  for (let i = 0; i < 256; i++) {
    ctx.fillStyle = '#' + texto.substr(i * 6, 6);
    ctx.fillRect((i % 16) * 30 + 4, Math.floor(i / 16) * 30 + 4, 22, 22);
  }
}

async function ver() {
  let anterior = '';
  while (true) {
    try {
      const url = URL.createObjectURL(await (await pedir('/foto.jpg')).blob());
      foto.src = url;
      if (anterior) URL.revokeObjectURL(anterior);
      anterior = url;
      pintar(await (await pedir('/puntos')).text());
      estado.textContent = '';
    } catch (e) {
      estado.textContent = 'La placa no contesta. Revisar que el equipo siga en su red WiFi.';
      await espera(1000);
    }
    await espera(60);
  }
}
ver();
</script>
</html>
)html";
