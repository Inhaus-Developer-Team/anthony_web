{
/* ───────── Ficha de producto ─────────
   Los contenidos llegan ya escritos en el HTML (fuente/productos.json). Este archivo solo añade comportamiento. */
const RAIZ = '../';
const CONFIG = {
  destinos: {
    inicio:   { titulo: 'Home', url: '../index.html' },
    vinos:    { titulo: 'I nostri vini', url: '../i-nostri-vini.html' },
    origen:   { titulo: 'Le nostre origini', url: '../le-nostre-origini.html' },
    contacto: { titulo: 'Contatti', url: '../contatti.html' }
  },
  previsualizarDestinos: true // false en producción
};
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], raiz = document.documentElement;
const { p: P, otros: OTROS } = JSON.parse($('#datos').textContent);
const SITIO = {"logo-blanco": "Anthony_LogotipoPositivo.svg", "logo-azul": "Anthony_LogotipoNegativo.svg", "vinas-h": "vinas-h.jpg", "rose-botella": "rose-botella.webp", "acceso-lago": "acceso-lago.jpg", "menu-inicio": "menu-inicio.jpg", "menu-vinos": "menu-vinos.jpg", "menu-contacto": "menu-contacto.jpg"}, pon = i => { if (!i.getAttribute('src')) i.src = RAIZ + '../medios/sitio/' + SITIO[i.dataset.r]; };
const quieto = matchMedia('(prefers-reduced-motion:reduce)'), fino = matchMedia('(hover:hover) and (pointer:fine)');
gsap.registerPlugin(ScrollTrigger); ScrollTrigger.config({ ignoreMobileResize: true });
const cab = $('header'), heroe = $('#inicio'), copa = $('#copa'); let y0 = scrollY, cuadro = 0, cine = null;
if ($('#menu-origen')) $('#menu-origen').innerHTML = `<div class="estudio" aria-hidden="true">
        <img class="campo" data-r="vinas-h" data-depth="1" alt=""><div class="rotulo" data-depth="2">Frizzante</div><div class="mesa"></div>
        <div class="objeto" data-depth="3"><img class="sombra" data-r="rose-botella" alt=""><img data-r="rose-botella" alt=""></div>
      </div>`;
$$('header [data-r],footer [data-r],#acceso [data-r]').forEach(pon);
const lee = (k, v) => { try { v === undefined ? 0 : v === null ? sessionStorage.removeItem(k) : sessionStorage.setItem(k, v); return sessionStorage.getItem(k); } catch { return null; } };

/* ───────── Destinos ───────── */
const previa = $('#previa'), suave = () => quieto.matches ? 'instant' : 'smooth'; let regreso = null;
$$('[data-destino]').forEach(a => { const d = CONFIG.destinos[a.dataset.destino]; a.href = d.url || '#' + a.dataset.destino; });
$$('#menu [data-destino=vinos],footer [data-destino=vinos]').forEach(a => a.setAttribute('aria-current', 'true'));
function muestra(titulo, detalle, foco) {
  regreso = { y: scrollY, foco }; $('#previa-t').textContent = titulo; $('#previa-p').textContent = detalle || ''; $('#previa-p').hidden = !detalle;
  foco?.focus({ preventScroll: true }); previa.showModal(); $('#volver').focus();
}
document.addEventListener('click', e => {
  const a = e.target.closest('a'); if (!a) return;
  const k = a.dataset.destino, d = k && CONFIG.destinos[k];
  if (d && !d.url) { e.preventDefault(); if (!CONFIG.previsualizarDestinos) return; let foco = a; if (menu.contains(a)) { cierraMenu(); foco = abre; } muestra(d.titulo, d.detalle, foco); return; }
  const h = a.getAttribute('href');
  if (h?.startsWith('#')) {
    e.preventDefault(); if (menu.contains(a)) cierraMenu();
    const t = $(h); if (h === '#inicio') scrollTo({ top: 0, behavior: suave() }); else t.scrollIntoView({ block: 'start', behavior: suave() });
    if (!t.hasAttribute('tabindex')) { t.tabIndex = -1; t.style.outline = 'none'; } t.focus({ preventScroll: true });
  }
});
$('#volver').onclick = () => previa.close(); previa.onclick = e => { if (e.target === previa) previa.close(); };
previa.addEventListener('close', () => { if (!regreso) return; scrollTo({ top: regreso.y, behavior: 'instant' }); regreso.foco?.focus({ preventScroll: true }); regreso = null; });
$$('.idiomas').forEach(g => { // las otras versiones de esta misma página vienen en la cabecera del documento, en data-ir
  const aqui = document.documentElement.lang;
  g.innerHTML = [['es', 'Español'], ['en', 'English'], ['it', 'Italiano']].map(([l, n]) => `<button type="button" data-l="${l}" lang="${l}" aria-label="${n}"${l === aqui ? ' aria-current="true"' : ''}>${l.toUpperCase()}</button>`).join('');
  g.onclick = e => { const l = e.target.closest('button')?.dataset.l; if (!l) return; const enAcceso = g.parentElement === acceso; if (enAcceso) pregElige(l); if (enAcceso && !$('#pregunta').hidden) return pregPinta(false); if (l === aqui) return; if (enAcceso) restAbre(l, l); else location.href = $(`link[hreflang=${l}]`).dataset.ir + location.search + location.hash; };
});
{ const zona = [...cab.querySelectorAll('.logo,.idiomas,.abre')], rg = document.createRange(); let id = 0; // con la cabecera transparente, busca si algún texto de la página queda debajo del logo o de los botones
  const cruce = () => { id = 0; if (cab.matches('.claro,.sube')) return cab.classList.remove('cruza'); const h = cab.offsetHeight, z = zona.map(e => e.getBoundingClientRect());
    cab.classList.toggle('cruza', $$('main :is(h1,h2,h3,p,li,a,button,label)').some(e => { const c = e.getBoundingClientRect(); if (c.top > h - 12 || c.bottom < 8 || !c.width) return false; rg.selectNodeContents(e); const r = rg.getBoundingClientRect(); return r.width > 2 && r.top < h - 14 && r.bottom > 10 && z.some(q => r.left < q.right && r.right > q.left) && (!e.checkVisibility || e.checkVisibility({ opacityProperty: true, visibilityProperty: true })); })); };
  const pideC = () => { if (!id) id = requestAnimationFrame(() => requestAnimationFrame(cruce)); /* después de que la página decida el color */ }; addEventListener('scroll', pideC, { passive: true }); addEventListener('resize', pideC); }
addEventListener('scroll', () => cab.classList.toggle('en-pie', $('main').getBoundingClientRect().bottom < 50), { passive: true }); // sobre el pie, la cabecera lleva fondo para no encimarse con sus enlaces
$$('.sabores a,.formatos a').forEach(a => { if (a.pathname === location.pathname && !a.search) a.setAttribute('aria-current', 'page'); });
$$('[data-red]').forEach(b => b.onclick = () => { if (CONFIG.previsualizarDestinos) muestra(b.dataset.red, 'Profilo in arrivo', b); }); // redes sin dirección todavía (fuente/legal/empresa.json)

/* ───────── Menú ───────── */
const menu = $('#menu'), abre = $('#abre'), sitio = $('#sitio');
const cicla = (caja, e) => {
  if (e.key !== 'Tab') return; const f = [...caja.querySelectorAll('a,button')].filter(x => x.offsetParent !== null);
  if (e.shiftKey && (document.activeElement === f[0] || !f.includes(document.activeElement))) { e.preventDefault(); f.at(-1).focus(); }
  else if (!e.shiftKey && document.activeElement === f.at(-1)) { e.preventDefault(); f[0].focus(); }
};
function abreMenu() { $$('#menu [data-r]').forEach(pon); menu.inert = false; menu.classList.add('abierto'); abre.setAttribute('aria-expanded', 'true'); document.body.classList.add('fijo'); sitio.inert = true; const l = menu.querySelector('ul'); l.style.touchAction = l.scrollHeight > l.clientHeight + 1 ? 'pan-y pinch-zoom' : ''; menu.querySelector('li a').focus({ preventScroll: true }); }
function cierraMenu() { sitio.inert = false; menu.classList.remove('abierto'); menu.inert = true; abre.setAttribute('aria-expanded', 'false'); document.body.classList.remove('fijo'); cab.classList.remove('sube'); abre.focus({ preventScroll: true }); }
abre.onclick = abreMenu; $('#cierra').onclick = cierraMenu;
menu.addEventListener('keydown', e => { if (e.key === 'Escape') cierraMenu(); else cicla(menu, e); });
const fotos = [...$('#menu .foto').children], cambia = e => { const a = e.target.closest('[data-foto]'); if (a) { if (fotos[a.dataset.foto].classList.contains('ve')) return; fotos.forEach((f, n) => { f.classList.toggle('va', f.classList.contains('ve')); f.classList.toggle('ve', n == a.dataset.foto); }); } };
menu.addEventListener('mouseover', cambia); menu.addEventListener('focusin', cambia); menu.addEventListener('pointerdown', cambia);

/* ───────── Acceso: la misma respuesta vale para todo el sitio durante la sesión ───────── */
const acceso = $('#acceso'), CLAVE = 'anthony-mayor-de-edad', portada = $('#inicio');
const recuerda = v => { try { if (v === undefined) return sessionStorage.getItem(CLAVE); v ? sessionStorage.setItem(CLAVE, '1') : sessionStorage.removeItem(CLAVE); } catch { return null; } };
function pregunta() { acceso.hidden = false; sitio.inert = true; menu.inert = true; document.body.classList.add('fijo'); vista(false); }
/* La pregunta de edad se abre primero en inglés en todas las páginas. El selector la cambia ahí mismo; al confirmar, el sitio sigue en el idioma elegido o, si no se eligió, en el de la página */
const PREG_K = 'anthony-idioma-pregunta', pregElige = l => { try { if (l) sessionStorage.setItem(PREG_K, l); return sessionStorage.getItem(PREG_K); } catch { return l || null; } };
function pregPinta(no) {
  const caja = $('#pregunta'), l = no ? document.documentElement.lang : pregElige() || 'en';
  if (!no) { const t = JSON.parse(caja.dataset.textos)[l]; caja.lang = l; ['h2', '.lee', '#si span', '#no span'].forEach((q, i) => caja.querySelector(q).textContent = t[i]); }
  acceso.querySelectorAll('.idiomas button').forEach(b => b.dataset.l === l ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current'));
}
function vista(no) {
  pregPinta(no);
  $('#pregunta').hidden = no; $('#restringido').hidden = !no;
  acceso.setAttribute('aria-labelledby', no ? 'acceso-r' : 'acceso-t'); acceso.setAttribute('aria-describedby', no ? 'acceso-rp' : 'acceso-p');
  (no ? $('#corregir') : acceso.querySelector('.panel')).focus({ preventScroll: true });
}
function entra(animado) {
  sitio.inert = false; document.body.classList.remove('fijo'); if (!quieto.matches && scrollY < 40) { portada.classList.add('entra'); setTimeout(() => portada.classList.remove('entra'), 2200); }
  if (animado && !quieto.matches) { acceso.classList.add('sale'); setTimeout(() => acceso.hidden = true, 800); } else acceso.hidden = true;
}
$('#si').onclick = () => { recuerda(true); const l = pregElige(); if (l && l !== document.documentElement.lang) return location.href = $(`link[hreflang=${l}]`).dataset.ir + location.search + location.hash; entra(true); $('#contenido').focus({ preventScroll: true }); };
const REST_K = 'anthony-restringido', restMarca = v => { try { if (v === undefined) return sessionStorage.getItem(REST_K); v ? sessionStorage.setItem(REST_K, v) : sessionStorage.removeItem(REST_K); } catch { return null; } };
function restAbre(l, casa) { // abre «Acceso restringido» en el idioma l; casa es el idioma del inicio al que se regresa después
  const ir = new URL($(`link[hreflang=${l}]`).dataset.ir, location.href); restMarca(casa + '|' + ir.pathname); location.href = ir.pathname + location.search + location.hash;
}
const restInicio = l => { const L = document.documentElement.lang, h = $('header .logo').href, aqui = h.includes('#') ? location.href.split(/[?#]/)[0] : h; return new URL((L === 'es' ? '' : '../') + (l === 'es' ? '' : l + '/') + 'index.html', aqui).href; };
$('#no').onclick = () => { recuerda(false); const L = document.documentElement.lang, l = pregElige() || 'en', casa = pregElige() || L; if (l === L) { restMarca(casa + '|' + location.pathname); vista(true); } else restAbre(l, casa); }; /* esta pantalla también se abre primero en inglés */ $('#corregir').onclick = () => { const l = restMarca()?.split('|')[0] || document.documentElement.lang; restMarca(false); location.href = restInicio(l); }; // el inicio vuelve a preguntar la edad
acceso.addEventListener('keydown', e => cicla(acceso, e));



/* ───────── Presentaciones ───────── */
const F = P.formatos, deUrl = () => new URLSearchParams(location.search).get('formato'), envase = k => $(`#producto .envase[data-f="${F.find(f => f.clave === k).usa}"]`);
let formato = P.inicial, cambio = null;
function elige(k, { anima = true, url = true } = {}) {
  const f = F.find(x => x.clave === k); if (!f) return; const antes = envase(formato), ahora = envase(k), dir = F.findIndex(x => x.clave === formato) < F.indexOf(f) ? 1 : -1, igual = k === formato; formato = k;
  $$('.opciones button').forEach(b => b.setAttribute('aria-pressed', b.dataset.f === k));
  if (url) { try { const u = new URL(location.href); u.searchParams.set('formato', k); history.replaceState(history.state, '', u); } catch {} }
  if (igual) return; if (anima) ve(0);
  if (P.conjunto) { antes.classList.remove('elegida'); ahora.classList.add('elegida'); return; }
  if (antes === ahora) return; // sin fotografía propia de este formato: se conserva la de referencia
  cambio?.progress(1); const listo = () => { antes.hidden = true; gsap.set([antes, ahora], { clearProps: 'transform,opacity' }); cambio = null; };
  ahora.hidden = false; ahora.querySelector('img').loading = 'eager'; if (!anima || quieto.matches) return listo();
  /* El envase anterior se retira por la mesa y el nuevo llega desde el otro lado: cada uno conserva su forma */
  cambio = gsap.timeline({ onComplete: listo })
    .to(antes, { x: () => -dir * innerWidth * .11, scale: .9, rotation: -dir * 3, opacity: 0, duration: .42, ease: 'power2.in' }, 0)
    .fromTo(ahora, { x: () => dir * innerWidth * .13, scale: .9, rotation: dir * 4, opacity: 0 }, { x: 0, scale: 1, rotation: 0, opacity: 1, duration: .78, ease: 'power3.out' }, .2);
}
const toca = k => cine?.lleva ? cine.lleva(k) : elige(k); // con la portada fija, tocar una presentación lleva a su punto del recorrido
$('.opciones')?.addEventListener('click', e => { const b = e.target.closest('button'); if (b) toca(b.dataset.f); });
$('.opciones')?.addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (!d) return; const b = $$('.opciones button'), t = b[b.indexOf(document.activeElement) + d]; if (t) { e.preventDefault(); e.stopPropagation(); t.focus({ preventScroll: true }); } });
if (P.conjunto) $('#producto').addEventListener('click', e => { const v = e.target.closest('.envase'); if (v) toca(v.dataset.f); });

/* ───────── Galería ───────── */
const tomas = $('#tomas'), T = [null, ...$$('.toma')], mando = $('.mando'); let foto = 0;
function ve(n, dir = 1) { // 0 es el producto; las demás tomas se descubren desde el lado hacia el que se avanza
  n = (n + T.length) % T.length; if (n === foto) return; const de = T[foto], a = T[n]; foto = n;
  a?.querySelectorAll('img').forEach(i => i.loading = 'eager');
  $('.mando span').textContent = [n + 1, T.length].map(v => String(v).padStart(2, '0')).join(' / '); $('#voz').textContent = a ? a.dataset.alt : `Anthony ${P.nombre}`;
  heroe.classList.toggle('en-foto', n > 0); mando.classList.toggle('claro', a?.dataset.b === '1'); cab.classList.toggle('sobre', a?.dataset.c === '1');
  const m = quieto.matches ? 0 : 1; gsap.killTweensOf(T.filter(Boolean));
  T.forEach((t, i) => t && i !== n && t !== de && (t.classList.remove('ve'), gsap.set(t, { clearProps: 'clipPath,zIndex' })));
  if (a) { a.classList.add('ve'); gsap.set(a, { zIndex: 3 }); if (de) gsap.set(de, { zIndex: 2 });
    gsap.fromTo(a, { clipPath: dir > 0 ? 'inset(0% 0% 0% 100%)' : 'inset(0% 100% 0% 0%)' }, { clipPath: 'inset(0% 0% 0% 0%)', duration: .8 * m, ease: 'power3.inOut', onComplete: () => { gsap.set(a, { clearProps: 'clipPath,zIndex' }); de?.classList.remove('ve'); if (de) gsap.set(de, { clearProps: 'clipPath,zIndex' }); } });
    if (m && !a.classList.contains('grupo')) gsap.fromTo(a.querySelector('img'), { scale: 1.12, xPercent: dir * 5 }, { scale: 1, xPercent: 0, duration: 1.2, ease: 'power3.out', clearProps: 'transform' });
  } else gsap.fromTo(de, { clipPath: 'inset(0% 0% 0% 0%)' }, { clipPath: dir > 0 ? 'inset(0% 100% 0% 0%)' : 'inset(0% 0% 0% 100%)', duration: .7 * m, ease: 'power3.inOut', onComplete: () => { de.classList.remove('ve'); gsap.set(de, { clearProps: 'clipPath,zIndex' }); } });
}
if (T.length > 1) {
  const [atras, sigue] = $$('.mando button'); atras.onclick = () => ve(foto - 1, -1); sigue.onclick = () => ve(foto + 1, 1);
  mando.addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); ve(foto + d, d); } });
  let x0 = null, y1 = 0; // deslizar en horizontal cambia la foto; en vertical, la página se mueve con normalidad
  const zona = e => !e.target.closest('a,button') && (y => innerWidth < innerHeight ? y < T[1].offsetTop + T[1].offsetHeight && y > T[1].offsetTop : e.clientX > innerWidth * .54)(e.clientY - heroe.getBoundingClientRect().top);
  const pasa = (x, y) => { if (x0 === null) return; const d = x - x0; x0 = null; if (Math.abs(d) > 44 && Math.abs(d) > Math.abs(y - y1) * 1.8) ve(foto + (d < 0 ? 1 : -1), d < 0 ? 1 : -1); };
  heroe.addEventListener('touchstart', e => { const t = e.touches[0]; x0 = e.touches.length < 2 && zona({ target: e.target, clientX: t.clientX, clientY: t.clientY }) ? t.clientX : null; y1 = t.clientY; }, { passive: true }); heroe.addEventListener('touchend', e => pasa(e.changedTouches[0].clientX, e.changedTouches[0].clientY), { passive: true }); heroe.addEventListener('touchcancel', () => x0 = null);
  heroe.addEventListener('pointerdown', e => { if (e.pointerType === 'touch') return; x0 = zona(e) ? e.clientX : null; y1 = e.clientY; });
  heroe.addEventListener('pointerup', e => { if (e.pointerType !== 'touch') pasa(e.clientX, e.clientY); });
  heroe.addEventListener('dragstart', e => e.preventDefault());
}

/* ───────── Regreso a la colección: mismo filtro, misma altura y mismo vino ───────── */
{ let r = null; try { r = JSON.parse(lee('anthony-regreso')); } catch {}
  const v = $('#vuelve'); if (r?.f) v.href = `../i-nostri-vini.html?formato=${r.f}#coleccion`; v.addEventListener('click', () => { if (r) lee('anthony-vuelve', '1'); }); }

/* ───────── Relacionados ───────── */
/* Viaje hacia una ficha: el color del vino elegido se abre, la botella vuela hasta su puesto y la página siguiente empieza justo ahí.
   Los enlaces son HTML normal: sin JavaScript, con otra tecla pulsada o con movimiento reducido, se navega sin animación. */
const viajes = { vivo: null, limpia() { this.vivo?.caja.remove(); if (this.vivo) this.vivo.img.style.visibility = ''; this.vivo = null; } };
function viaja(a, e, { carta, img, formato, p }) {
  if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || quieto.matches || !img?.complete || !img.naturalWidth || !document.body.animate) return;
  e.preventDefault(); if (viajes.vivo) return;
  const otra = p.razon && formato === p.inicial && p.imagenes[formato]; // la ficha se abre con un envase más grande que el de la tarjeta: se funden durante el vuelo
  const caja = document.createElement('div'), w = img.naturalWidth, h = img.naturalHeight; caja.className = 'viaje' + (p.sola ? ' sola' : '') + (p.conjunto ? ' conjunto' : ''); caja.setAttribute('aria-hidden', 'true');
  caja.style.cssText = `--fondo:${p.color.fondo};--luz:${p.color.luz};--em:${p.em};--lin:${p.titulo.length}`;
  caja.innerHTML = `<div class="pared"><i class="haz"></i><i class="cae"></i></div><div class="puesto"><span class="envase" data-f="${formato}" style="--a:${(otra ? p.razon : w / h).toFixed(4)}"></span></div>`;
  const vuela = caja.querySelector('.envase'), copia = new Image(w, h); copia.src = img.src; vuela.append(copia); if (otra) { const g = new Image(); g.src = new URL('../medios/vinos/' + otra + '-s.webp', new URL(RAIZ, location.href)).href; g.style.cssText = 'position:absolute;inset:0;opacity:0'; vuela.append(g); g.decode().then(() => { g.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 240, fill: 'both' }); copia.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 240, delay: 120, fill: 'both' }); }).catch(() => {}); }
  document.body.append(caja);
  const c = carta.getBoundingClientRect(), s = img.getBoundingClientRect(), t = vuela.getBoundingClientRect(), W = innerWidth, H = caja.offsetHeight, k = s.height / t.height, va = 'cubic-bezier(.77,0,.175,1)';
  const pc = n => Math.max(0, n).toFixed(1) + 'px';
  viajes.vivo = { caja, img }; img.style.visibility = 'hidden'; cab.classList.remove('claro', 'sube'); cab.classList.add('tinta');
  caja.animate([{ clipPath: `inset(${pc(c.top)} ${pc(W - c.right)} ${pc(H - c.bottom)} ${pc(c.left)})` }, { clipPath: 'inset(0px 0px 0px 0px)' }], { duration: 620, easing: va, fill: 'both' });
  caja.querySelector('.pared').animate([{ opacity: 0 }, { opacity: 1 }], { duration: 260, fill: 'both' });
  vuela.animate([{ transformOrigin: '0 0', transform: `translate(${s.left + (s.width - t.width * k) / 2 - t.left}px,${s.top - t.top}px) scale(${k})` }, { transformOrigin: '0 0', transform: 'none' }], { duration: 680, easing: va, fill: 'both' });
  try { sessionStorage.setItem('anthony-vuelo', p.slug); } catch {}
  new Image().src = new URL('../medios/vinos/' + (p.imagenes[formato] || Object.values(p.imagenes)[0]) + '.webp', new URL(RAIZ, location.href)).href;
  setTimeout(() => location.href = a.href, 690);
}
addEventListener('pageshow', e => { if (e.persisted) viajes.limpia(); });

const tres = $('#tres');
tres.addEventListener('click', e => { const a = e.target.closest('a'); if (!a) return; const p = OTROS.find(o => o.slug === a.dataset.v); viaja(a, e, { carta: a, img: a.querySelector('[data-i]'), formato: p.inicial, p }); });

/* ───────── Cabecera ───────── */
function mueve() {
  cuadro = 0; const y = Math.max(0, scrollY), oscuro = P.color.sobreVino === '#FFFFFF';
  /* Un dedo nunca baja en línea recta: la cabecera se esconde a los 10 px y solo vuelve tras subir 64 px seguidos, para que no parpadee */
  const oculta = cab.classList.contains('sube'); y0 = oculta ? Math.max(y0, y) : Math.min(y0, y);
  if (y < 8 || (oculta ? y0 - y > 64 : y - y0 > 10 && y > 90)) { cab.classList.toggle('sube', !oculta && y >= 8); y0 = y; }
  const fin = $('main').getBoundingClientRect().bottom < 50, r = copa?.getBoundingClientRect(), dentro = r && r.bottom > 50 && !cine?.vacia, en = dentro && (cine ? cine.abierto : r.top < 30), arriba = y < (cine ? innerHeight * .1 : 24);
  cab.classList.toggle('claro', !arriba && !en && !fin && !(cine && dentro)); cab.classList.toggle('tinta', !fin && (arriba || (cine && !en && dentro) || (en && !oscuro))); if (foto && y > innerHeight * .06 && cine) ve(0, -1);
}
const pide = () => { if (!cuadro) cuadro = requestAnimationFrame(mueve); };
addEventListener('scroll', pide, { passive: true }); addEventListener('resize', pide);

/* ───────── En la copa: palabras y burbujas ───────── */
let palabras = [];
if (copa) {
  const nota = $('.cata'), parte = n => [...n.childNodes].forEach(h => { if (h.nodeType !== 3) return parte(h); h.replaceWith(...h.textContent.split(/(\s+)/).filter(Boolean).map(t => { if (!t.trim()) return t; const u = document.createElement('u'); u.textContent = t; return u; })); });
  parte(nota); palabras = [...nota.querySelectorAll('u')];
}
const enciende = k => palabras.forEach((u, i) => { const v = Math.max(0, Math.min(1, k * (palabras.length + 5) - i)) / 1; u.style.setProperty('--o', (.34 + .66 * Math.min(1, v / 5 + (v >= 1 ? .8 : 0))).toFixed(2)); });
function burbujas(caja) { // pocas, finas y lentas; solo se mueven mientras se ven
  const c = document.createElement('canvas'), g = c.getContext('2d'), d = Math.min(1.5, devicePixelRatio || 1); caja.append(c); let w, h, b = [], id = 0, t0 = 0;
  const mide = () => { w = c.width = caja.clientWidth * d; h = c.height = caja.clientHeight * d; }, nace = y => { const r = (.8 + Math.random() ** 3 * 4.6) * d; return { x: (.42 + .58 * Math.random() ** .7) * w, y: y ?? h + r, r, v: (16 + r * 7) * d, f: Math.random() * 6 }; };
  const pinta = t => { const s = Math.min(.05, (t - t0) / 1000); t0 = t; g.clearRect(0, 0, w, h); const claro = P.color.sobreVino === '#FFFFFF' ? '255,226,226' : '255,255,255';
    b.forEach((o, i) => { o.y -= o.v * s; const x = o.x + Math.sin(t / 900 + o.f) * 3 * d; if (o.y < -9) b[i] = nace(); g.beginPath(); g.arc(x, o.y, o.r, 0, 7); g.strokeStyle = `rgba(${claro},.5)`; g.lineWidth = .7 * d; g.stroke(); g.fillStyle = `rgba(${claro},.13)`; g.fill(); g.beginPath(); g.arc(x - o.r * .3, o.y - o.r * .35, o.r * .22, 0, 7); g.fillStyle = `rgba(255,255,255,.8)`; g.fill(); });
    id = requestAnimationFrame(pinta); };
  return { anda(si) { if (si && !id) { mide(); if (!b.length) b = Array.from({ length: innerWidth < 700 ? 34 : 64 }, () => nace(Math.random() * h)); t0 = performance.now(); id = requestAnimationFrame(pinta); } else if (!si && id) { cancelAnimationFrame(id); id = 0; } }, quita() { cancelAnimationFrame(id); id = 0; c.remove(); } };
}

function filma(v) { // el fondo de la copa en video: se carga cuando la página ya abrió y solo corre mientras se ve
  if (!v) return null; v.muted = true; const carga = () => { v.preload = 'auto'; }; if (document.readyState === 'complete') carga(); else addEventListener('load', carga, { once: true });
  return { anda(si) { if (si === !v.paused) return; if (si) v.play()?.catch(() => {}); else v.pause(); }, quita() { v.pause(); } };
}

/* ───────── Movimiento ───────── */
const pedido = deUrl(); if (F.some(f => f.clave === pedido)) elige(pedido, { anima: false, url: false });
const mm = gsap.matchMedia();
mm.add({ amplia: '(min-width:900px) and (min-height:600px) and (orientation:landscape) and (prefers-reduced-motion:no-preference)', vertical: '(orientation:portrait) and (prefers-reduced-motion:no-preference)', resto: '(prefers-reduced-motion:no-preference)' }, ctx => {
  const { amplia, vertical } = ctx.conditions, quitar = [];
  const alVer = (tl, trigger, start) => { ScrollTrigger.create({ trigger, start, onEnter: e => e.start < scrollY - innerHeight * .3 ? tl.play().progress(1) : tl.play(), onLeaveBack: () => tl.reverse() }); return tl; };
  const sube = t => gsap.timeline({ paused: true }).fromTo(t + ' .lin>i', { yPercent: 112 }, { yPercent: 0, stagger: .1, duration: .95, ease: 'power4.out' });
  if (copa) {
    /* La portada se fija: primero se recorren las presentaciones, una por tramo de scroll; luego el vino se abre en círculo desde la botella y la nota de cata se lee palabra a palabra; al final el nivel del vino baja y descubre la sección siguiente. Igual en computador, tableta y móvil */
    raiz.classList.add('cine'); const disco = $('#disco'), nota = $('.nota'), puesto = $('.puesto'), b = filma($('video.liquido')) || burbujas(disco), centro = () => ({ x: puesto.offsetLeft, y: puesto.offsetTop + puesto.offsetHeight * .53 });
    const claves = F.map(f => f.clave), orden = formato === claves[claves.length - 1] ? claves.reverse() : [formato, ...claves.filter(k => k !== formato)] /* primero la botella de 750 ml; si se llega desde el filtro de latas, primero la lata */, n = F.length > 1 ? F.length : 0, TRAMO = 64, CIERRE = vertical ? 160 : 190, VACIA = vertical ? 85 : 95, o = 100 * n * TRAMO / CIERRE, v = 100 * VACIA / CIERRE, total = o + 100 + v; // tramos en svh; o es el mismo recorrido en unidades de la línea de tiempo
    /* Botella y lata de la copa: la presentación que se estaba viendo camina hasta su sitio y la otra sale de detrás de ella, siempre sobre la mesa */
    const duo = $('.heroe>.duo'), dz = [...duo.children], ult = F.find(f => f.clave === (n ? orden[n - 1] : formato)).usa, sitio = e => { let x = 0, y = 0, m = e; while (m && m !== heroe) { x += m.offsetLeft; y += m.offsetTop; m = m.offsetParent; } return { x: x + e.offsetWidth / 2, y: y + e.offsetHeight, h: e.offsetHeight }; };
    const viene = z => $(`#producto .envase[data-f="${P.conjunto || z.dataset.d === ult ? z.dataset.d : dz.some(q => q.dataset.d === ult) || z !== dz[0] ? '' : ult}"]`);
    const parte = z => { const e = viene(z), a = sitio(z), oculto = e?.hidden; a.x -= duo.offsetWidth / 2; if (!e) { const c = dz.find(viene), q = sitio(c); q.x -= duo.offsetWidth / 2; return { x: q.x - a.x, y: 0, s: .9 }; } if (oculto) e.hidden = false; const d = sitio(e); if (oculto) e.hidden = true; return { x: d.x - a.x, y: d.y - a.y, s: d.h * (!P.conjunto ? 1 : z.dataset.d !== ult ? .9 : ult === 'botella-187-5' ? 1.12 : 1) / a.h }; }; // en Celebration, la botella elegida se ve algo mayor que la otra
    const mide = () => { raiz.style.setProperty('--hh', heroe.offsetHeight + 'px'); if (vertical) { const c = $('.cata'), V = nota.offsetHeight; raiz.style.setProperty('--dv', Math.max(120, Math.min(V * .62, innerWidth * 1.5, V * .94 - c.offsetTop - c.offsetHeight - Math.max(20, V * .035))) + 'px'); } }, botones = orden.map(k => $(`.opciones [data-f="${k}"]`)); raiz.style.setProperty('--rec', n * TRAMO + CIERRE + VACIA); raiz.style.setProperty('--vac', VACIA); mide(); ScrollTrigger.addEventListener('refreshInit', mide);
    const MAS = vertical ? 100 : 0; // lo que la portada se pinta por debajo de la pantalla (ver ficha.css)
    const s = { r: 0, v: 0 }; let st = null; cine = { abierto: false, vacia: false };
    const nivel = (W, H, dx = 0, dy = 0) => { const A = Math.min(46, innerHeight * .045) * Math.sqrt(Math.sin(Math.PI * Math.min(1, s.v))), y = H - innerHeight - A + (innerHeight + MAS + 2 * A) * s.v, q = []; for (let i = 0; i <= 28; i++) { const x = i / 28; q.push(`${(x * W - dx).toFixed(1)}px ${(y - dy + A * (.72 * Math.sin(x * 4.4 + s.v * 7) + .28 * Math.sin(x * 9 - s.v * 11))).toFixed(1)}px`); } return `polygon(${q.join()},${W - dx}px ${H + MAS - dy}px,${-dx}px ${H + MAS - dy}px)`; }; // superficie del vino: una onda suave que se mece mientras baja
    const recorta = (baja, W, H) => { duo.style.clipPath = baja ? nivel(W, H, duo.offsetLeft - duo.offsetWidth / 2, duo.offsetTop) : 'none'; };
    const cur = $('.cursor'), sigue = () => { const k = 1 - s.r, g = p => gsap.getProperty(cur, p) * k; duo.style.transformOrigin = `${puesto.offsetLeft - duo.offsetLeft + duo.offsetWidth / 2}px 100%`; duo.style.translate = `${g('x').toFixed(2)}px`; duo.style.rotate = `${g('rotation').toFixed(3)}deg`; }; // toma el relevo con el mismo gesto que tenía el envase bajo el cursor y se endereza
    const abre = () => { sigue(); const c = centro(), W = heroe.offsetWidth, H = heroe.offsetHeight, R = Math.hypot(Math.max(c.x, W - c.x), Math.max(c.y, H + MAS - c.y)) + 4, baja = s.v > .001, ve_ = s.r > .002 && s.v < .999; disco.style.clipPath = baja ? nivel(W, H) : `circle(${(s.r * R).toFixed(1)}px at ${c.x}px ${c.y}px)`; heroe.classList.toggle('vacia', baja); recorta(baja, W, H); disco.style.visibility = ve_ ? 'visible' : 'hidden'; b.anda(ve_ && !!st?.isActive); const a = s.r > .86; const z = s.v > .07; if (a !== cine.abierto || z !== cine.vacia) { cine.abierto = a; cine.vacia = z; pide(); } };
    const recorre = t => { const ya_ = t > o + .5; if (ya_ !== heroe.classList.contains('duo-ve')) { if (ya_) cambio?.progress(1); heroe.classList.toggle('duo-ve', ya_); } if (!n) return; const u = Math.max(0, Math.min(n - .001, t / o * n)), ya = orden.indexOf(formato); let i = Math.floor(u); if (Math.abs(i - ya) === 1 && Math.abs(u - Math.max(i, ya)) < .07) i = ya; /* en el límite no salta de una a otra con el temblor del dedo */ if (orden[i] !== formato) elige(orden[i], { url: false }); botones.forEach((x, j) => x.style.setProperty('--p', j < i ? 1 : j > i ? 0 : Math.max(.14, Math.min(1, (u - i) * 1.15)).toFixed(3))); };
    const tl = gsap.timeline({ defaults: { ease: 'none' }, scrollTrigger: { trigger: '#acto', start: () => `top+=${Math.max(0, heroe.offsetHeight - innerHeight)} top`, end: 'bottom bottom', scrub: true, invalidateOnRefresh: true, onUpdate: e => recorre(e.progress * total), onToggle: e => { st = e; abre(); }, onRefresh: e => { st = e; abre(); recorre(e.progress * total); } } });
    tl.to(s, { r: 1, duration: 36, ease: 'power1.inOut', onUpdate: abre }, o + 1)
      .fromTo(nota, { autoAlpha: 0 }, { autoAlpha: 1, duration: 5 }, o + 27)
      .fromTo('#copa .lin>i', { yPercent: 112 }, { yPercent: 0, duration: 9, ease: 'power2.out' }, o + 28)
      .fromTo('.cata', { y: 40 }, { y: 0, duration: 14, ease: 'power2.out' }, o + 27)
      .fromTo({ k: 0 }, { k: 0 }, { k: 1, duration: 50, onUpdate() { enciende(this.targets()[0].k); } }, o + 32)
      .fromTo('#disco .liquido', { scale: 1.16 }, { scale: 1, duration: 100 }, o)
      .to(s, { v: 1, duration: v, onUpdate: abre }, o + 100)
      .fromTo(nota, { y: 0, autoAlpha: 1 }, { y: () => -innerHeight * .1, autoAlpha: 0, duration: v * .3, immediateRender: false }, o + 98);
    dz.forEach(z => { tl.fromTo(z, { x: () => parte(z).x, y: () => parte(z).y, scale: () => parte(z).s }, { x: 0, y: 0, scale: 1, duration: viene(z) ? 36 : 28, ease: 'power1.inOut' }, viene(z) ? o + .5 : o + 12); if (!viene(z)) tl.fromTo(z, { opacity: 0 }, { opacity: 1, duration: 9 }, o + 13); });
    if (vertical && innerWidth < 700) { const sale = p => () => `top+=${Math.max(1, (heroe.offsetHeight - innerHeight) * p)} top`; // en el teléfono el título ya se leyó: se desvanece antes de fijarse la escena y deja libre la cabecera
      gsap.fromTo('.ruta-m,#t1', { opacity: 1 }, { opacity: 0, ease: 'none', scrollTrigger: { trigger: '#acto', start: sale(.4), end: sale(.9), scrub: true, invalidateOnRefresh: true } }); }
    cine.nota = () => st.end - (st.end - st.start) * v / total * .8; cine.px = () => (st.end - st.start) * v / total;
    st = tl.scrollTrigger; if (n) cine.lleva = k => scrollTo({ top: st.start + (st.end - st.start) * (orden.indexOf(k) + .4) / n * o / total, behavior: suave() });
    enciende(0); quitar.push(() => { ScrollTrigger.removeEventListener('refreshInit', mide); b.quita(); raiz.classList.remove('cine'); heroe.classList.remove('vacia'); heroe.classList.remove('duo-ve'); duo.removeAttribute('style'); ['--hh', '--rec', '--vac', '--dv'].forEach(v => raiz.style.removeProperty(v)); botones.forEach(x => x?.style.removeProperty('--p')); cine = null; disco.removeAttribute('style'); enciende(1); });
  }
  { /* El frío: la cifra aparece tras el vaho y se vuelve nítida */
    alVer(sube('#servir').fromTo($$('.grados'), { filter: 'blur(22px)', opacity: 0, scale: 1.04 }, { filter: 'blur(0px)', opacity: 1, scale: 1, transformOrigin: '0 60%', duration: 1.15, ease: 'power3.out', clearProps: 'filter' }, .1).fromTo('.alc,.notas,#servir h3,.reco,.sello', { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: .6, stagger: .06, ease: 'power2.out' }, .15), '.frio', cine ? () => cine.nota() : 'top 72%');
    $$('.pz').forEach(z => { const k = (z.classList.contains('pz-b') ? 7 : 12) * (fino.matches ? 1 : .35); gsap.fromTo(z, { y: () => innerHeight * k / 100 }, { y: () => -innerHeight * k / 260, ease: 'none', scrollTrigger: { trigger: '.detalle', start: () => `top+=${cine ? cine.px() : 0} bottom`, end: () => `bottom+=${cine ? cine.px() : 0} top`, scrub: true, invalidateOnRefresh: true } }); }); // la lata y la botella avanzan a distinto ritmo, como dos planos
  }
  alVer(gsap.timeline({ paused: true }).fromTo('#momento .lin>i', { yPercent: 112 }, { yPercent: 0, stagger: .1, duration: .95, ease: 'power4.out' }, 0).fromTo('.verso h2,.verso .lee', { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: .7, stagger: .12, ease: 'power2.out' }, .25), '#momento', amplia ? 'top 55%' : 'top 40%');
  gsap.fromTo('.escena', { scale: 1.12 }, { scale: 1, ease: 'none', scrollTrigger: { trigger: '#momento', start: 'top bottom', end: 'top top', scrub: true } });
  gsap.fromTo('.escena img', { yPercent: -3 }, { yPercent: 3, ease: 'none', scrollTrigger: { trigger: '#momento', start: 'top bottom', end: 'bottom top', scrub: true } });
  alVer(sube('.cabeza-o'), '.cabeza-o', 'top 86%');
  if (fino.matches && amplia) { // la botella responde al cursor con un gesto mínimo y la luz la acompaña
    const c = $('.cursor'), qx = gsap.quickTo(c, 'x', { duration: 1, ease: 'power3' }), qr = gsap.quickTo(c, 'rotation', { duration: 1.1, ease: 'power3' }), luz = { g: 0 }, m = e => { const k = e.clientX / innerWidth - .5; qx(k * -16); qr(cine?.abierto ? 0 : k * 1.6); gsap.to(luz, { g: k * 5, duration: 1.2, ease: 'power3', overwrite: true, onUpdate: () => heroe.style.setProperty('--giro', luz.g.toFixed(2) + 'deg') }); };
    gsap.set(c, { transformOrigin: () => `${$('.puesto').offsetLeft}px 88%` }); heroe.addEventListener('pointermove', m); quitar.push(() => { heroe.removeEventListener('pointermove', m); heroe.style.removeProperty('--giro'); });
  }
  return () => quitar.forEach(f => f());
});

/* ───────── Arranque ───────── */
document.fonts?.ready.then(() => ScrollTrigger.refresh());
addEventListener('load', () => $$('#producto img,.duo img').forEach(i => i.loading = 'eager')); // las demás presentaciones, listas antes de que el scroll las pida
if (recuerda()) entra(false); else { pregunta(); const r = restMarca(); if (r) { if (r.split('|')[1] === location.pathname) vista(true); else restMarca(false); } } // «Acceso restringido» se conserva al cambiar de idioma o recargar
mueve();
}
