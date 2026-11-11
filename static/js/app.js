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
const botonesFondo = document.querySelectorAll('.alternar-fondo');
const marcarFondo = () => botonesFondo.forEach(b =>
  b.setAttribute('aria-pressed', !document.documentElement.classList.contains('sin-foto')));
marcarFondo();
botonesFondo.forEach(boton => boton.addEventListener('click', () => {
  const sinFoto = document.documentElement.classList.toggle('sin-foto');
  marcarFondo();
  try { localStorage.setItem('fondo', sinFoto ? 'liso' : 'foto'); } catch (e) {}
}));

// Menú lateral: se desliza desde la derecha, donde está el botón que lo abre
const cajon = document.getElementById('menu-movil');
const botonMenu = document.getElementById('btn-menu');

function alternarMenu(abrir) {
  if (!cajon) return;
  document.documentElement.classList.toggle('menu-abierto', abrir);
  cajon.inert = !abrir;
  botonMenu.setAttribute('aria-expanded', abrir);
  if (abrir) document.getElementById('btn-cerrar-menu').focus({ preventScroll: true });
  else if (cajon.contains(document.activeElement)) botonMenu.focus({ preventScroll: true });
}

botonMenu?.addEventListener('click', () => alternarMenu(true));
document.getElementById('btn-cerrar-menu')?.addEventListener('click', () => alternarMenu(false));
document.getElementById('telon')?.addEventListener('click', () => alternarMenu(false));
addEventListener('keydown', e => {
  if (e.key === 'Escape' && document.documentElement.classList.contains('menu-abierto')) alternarMenu(false);
});
// Si la ventana crece hasta mostrar la navegación completa, el panel ya no hace falta
matchMedia('(min-width: 1280px)').addEventListener('change', e => { if (e.matches) alternarMenu(false); });

// El encabezado es transparente sobre la foto y toma vidrio al desplazarse
const barra = document.getElementById('barra');
if (barra) {
  const actualizarBarra = () => barra.classList.toggle('con-fondo', scrollY > 8);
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

// Cerrar sesión pide confirmación; el formulario del diálogo es el que la cierra
const dialogoSalir = document.getElementById('dialogo-salir');
document.querySelectorAll('.accion-salir').forEach(enlace => enlace.addEventListener('click', e => {
  e.preventDefault();
  dialogoSalir.showModal();
}));

// Los diálogos también se cierran al pulsar fuera de ellos
document.querySelectorAll('dialog').forEach(dialogo => dialogo.addEventListener('click', e => {
  const caja = dialogo.getBoundingClientRect();
  const fuera = e.clientX < caja.left || e.clientX > caja.right || e.clientY < caja.top || e.clientY > caja.bottom;
  if (fuera && e.clientX !== 0) dialogo.close();
}));

// ---------- PWA ----------

// En la app de escritorio no hace falta: ya está instalada
if ('serviceWorker' in navigator && !document.documentElement.classList.contains('app-escritorio')) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').catch(error => console.warn('Service worker no registrado:', error));
  });
}

// El botón siempre está visible, salvo si ya se abrió como app instalada.
// Si el navegador todavía no ofrece el aviso de instalación, se muestran los pasos manuales.
const botonesInstalar = document.querySelectorAll('.btn-instalar');
const yaInstalada = document.documentElement.classList.contains('app-escritorio')
  || matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
botonesInstalar.forEach(b => b.hidden = yaInstalada);

function pasosInstalacion() {
  const ua = navigator.userAgent;
  if (/iPhone|iPad|iPod/.test(ua)) return 'En Safari, toca Compartir y luego "Agregar a inicio".';
  if (!window.isSecureContext) return 'Esta dirección no es segura (http), por eso el teléfono no permite instalarla por completo. Abre el menú del navegador y elige "Agregar a la pantalla principal".';
  if (/Edg\//.test(ua)) return 'Abre el menú ⋯ de Edge (arriba a la derecha), entra a "Aplicaciones" y elige "Instalar este sitio como aplicación".';
  if (/Chrome\//.test(ua)) return 'Abre el menú ⋮ de Chrome (arriba a la derecha), entra a "Transmitir, guardar y compartir" y elige "Instalar página como app".';
  return 'Este navegador no permite instalar la aplicación. Ábrela en Chrome o Edge.';
}

botonesInstalar.forEach(boton => boton.addEventListener('click', async () => {
  if (window.avisoInstalacion) {
    window.avisoInstalacion.prompt();
    await window.avisoInstalacion.userChoice;
    window.avisoInstalacion = null;
    return;
  }
  document.getElementById('pasos-instalar').textContent = pasosInstalacion();
  document.getElementById('dialogo-instalar').showModal();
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
