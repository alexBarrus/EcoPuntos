// Comportamiento común a todas las páginas

document.getElementById('btn-tema')?.addEventListener('click', () => {
  const oscuro = document.documentElement.classList.toggle('dark');
  try { localStorage.setItem('tema', oscuro ? 'oscuro' : 'claro'); } catch (e) {}
  document.dispatchEvent(new Event('tema-cambiado'));
});

document.getElementById('btn-menu')?.addEventListener('click', e => {
  const menu = document.getElementById('menu-movil');
  const abierto = menu.classList.toggle('hidden') === false;
  e.currentTarget.setAttribute('aria-expanded', abierto);
});

document.querySelectorAll('.cerrar-alerta').forEach(boton => {
  boton.addEventListener('click', () => boton.closest('.alerta').remove());
});

// ---------- PWA ----------

if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').catch(error => console.warn('Service worker no registrado:', error));
  });
}

// El navegador avisa cuando la app se puede instalar; entonces se muestra el botón.
let avisoInstalacion = null;
const botonesInstalar = document.querySelectorAll('.btn-instalar');

window.addEventListener('beforeinstallprompt', evento => {
  evento.preventDefault();
  avisoInstalacion = evento;
  botonesInstalar.forEach(b => b.hidden = false);
});

botonesInstalar.forEach(boton => boton.addEventListener('click', async () => {
  if (!avisoInstalacion) return;
  avisoInstalacion.prompt();
  await avisoInstalacion.userChoice;
  avisoInstalacion = null;
  botonesInstalar.forEach(b => b.hidden = true);
}));

window.addEventListener('appinstalled', () => botonesInstalar.forEach(b => b.hidden = true));

// Colores de texto y líneas para Chart.js, tomados de las variables CSS
function coloresGrafica() {
  const estilo = getComputedStyle(document.documentElement);
  const rgb = nombre => `rgb(${estilo.getPropertyValue('--' + nombre).trim()})`;
  return { texto: rgb('tenue'), lineas: rgb('linea') };
}

// Gráfica de barras apiladas: kilos por material por mes
function crearGraficaKilos(idCanvas, datos) {
  const lienzo = document.getElementById(idCanvas);
  if (!lienzo || typeof Chart === 'undefined') return;
  Chart.defaults.font.family = "'Archivo', sans-serif";
  const c = coloresGrafica();
  const grafica = new Chart(lienzo, {
    type: 'bar',
    data: {
      labels: datos.etiquetas,
      datasets: datos.series.map(s => ({
        label: s.nombre, data: s.datos, backgroundColor: s.color, borderRadius: 0, maxBarThickness: 40
      }))
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? false : { duration: 500 },
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: ctx => `${ctx.dataset.label}: ${ctx.parsed.y} kg` } }
      },
      scales: {
        x: { stacked: true, ticks: { color: c.texto }, grid: { display: false }, border: { color: c.lineas } },
        y: { stacked: true, ticks: { color: c.texto, callback: v => v + ' kg' }, grid: { color: c.lineas }, border: { display: false } }
      }
    }
  });
  document.addEventListener('tema-cambiado', () => {
    const n = coloresGrafica();
    grafica.options.scales.x.ticks.color = n.texto;
    grafica.options.scales.x.border.color = n.lineas;
    grafica.options.scales.y.ticks.color = n.texto;
    grafica.options.scales.y.grid.color = n.lineas;
    grafica.update();
  });
}
