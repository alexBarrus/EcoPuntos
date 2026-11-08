// Comportamiento común a todas las páginas

const botonTema = document.getElementById('btn-tema');
botonTema?.setAttribute('aria-pressed', document.documentElement.classList.contains('dark'));
botonTema?.addEventListener('click', () => {
  const oscuro = document.documentElement.classList.toggle('dark');
  botonTema.setAttribute('aria-pressed', oscuro);
  try { localStorage.setItem('tema', oscuro ? 'oscuro' : 'claro'); } catch (e) {}
  document.dispatchEvent(new Event('tema-cambiado'));
});

// Fotos de fondo: se pueden quitar para trabajar sobre un fondo liso
const botonFondo = document.getElementById('btn-fondo');
botonFondo?.setAttribute('aria-pressed', !document.documentElement.classList.contains('sin-foto'));
botonFondo?.addEventListener('click', () => {
  const sinFoto = document.documentElement.classList.toggle('sin-foto');
  botonFondo.setAttribute('aria-pressed', !sinFoto);
  try { localStorage.setItem('fondo', sinFoto ? 'liso' : 'foto'); } catch (e) {}
});

document.getElementById('btn-menu')?.addEventListener('click', e => {
  const menu = document.getElementById('menu-movil');
  const abierto = menu.classList.toggle('hidden') === false;
  e.currentTarget.setAttribute('aria-expanded', abierto);
  document.getElementById('barra').classList.toggle('con-fondo', abierto || scrollY > 8);
});

// El encabezado es transparente sobre la foto y toma vidrio al desplazarse
const barra = document.getElementById('barra');
if (barra) {
  const actualizarBarra = () => {
    const menuAbierto = !document.getElementById('menu-movil')?.classList.contains('hidden');
    barra.classList.toggle('con-fondo', scrollY > 8 || menuAbierto);
  };
  addEventListener('scroll', actualizarBarra, { passive: true });
  actualizarBarra();
}

// Cerrar un aviso: sale más rápido de lo que entró
document.querySelectorAll('.cerrar-alerta').forEach(boton => {
  boton.addEventListener('click', () => {
    const aviso = boton.closest('.alerta');
    const reducir = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const salida = aviso.animate(
      [{ opacity: 1, transform: 'none' }, { opacity: 0, transform: reducir ? 'none' : 'translateY(-4px)' }],
      { duration: 150, easing: 'ease-out', fill: 'forwards' }
    );
    salida.onfinish = () => aviso.remove();
  });
});

// Cambia la foto de fondo por la de otro material con un fundido cruzado.
// La foto es dato: siempre muestra el material del que habla la pantalla.
function cambiarFondo(material) {
  const actual = document.getElementById('foto-fondo');
  if (!actual || actual.dataset.foto === material.foto) return;
  const nueva = new Image();
  nueva.alt = '';
  nueva.className = 'entrando';
  nueva.src = `https://images.unsplash.com/${material.foto}?auto=format&fit=crop&w=1920&q=70`;
  nueva.dataset.foto = material.foto;
  nueva.onload = () => {
    actual.after(nueva);
    requestAnimationFrame(() => nueva.classList.remove('entrando'));
    nueva.addEventListener('transitionend', () => actual.remove(), { once: true });
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) actual.remove();
    nueva.id = 'foto-fondo';
    actual.removeAttribute('id');
  };
  const creditoMaterial = document.getElementById('credito-material');
  const creditoAutor = document.getElementById('credito-autor');
  if (creditoMaterial) creditoMaterial.textContent = material.nombre;
  if (creditoAutor) creditoAutor.textContent = `${material.autor} en Unsplash`;
}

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
  const valor = nombre => estilo.getPropertyValue('--' + nombre).trim();
  return { texto: `rgb(${valor('tenue')})`, lineas: `rgb(${valor('borde')} / ${valor('borde-alfa')})` };
}

// Gráfica de barras apiladas: kilos por material por mes
function crearGraficaKilos(idCanvas, datos) {
  const lienzo = document.getElementById(idCanvas);
  if (!lienzo || typeof Chart === 'undefined') return;
  Chart.defaults.font.family = "'Figtree', sans-serif";
  const c = coloresGrafica();
  const grafica = new Chart(lienzo, {
    type: 'bar',
    data: {
      labels: datos.etiquetas,
      datasets: datos.series.map(s => ({
        label: s.nombre, data: s.datos, backgroundColor: s.color, borderRadius: 3, borderSkipped: false, maxBarThickness: 34
      }))
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      // Datos funcionales que se consultan seguido: se muestran de inmediato, sin animar
      animation: false,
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
