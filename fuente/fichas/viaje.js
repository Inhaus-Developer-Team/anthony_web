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
  const vuela = caja.querySelector('.envase'), copia = new Image(w, h); copia.src = img.src; vuela.append(copia); if (otra) { const g = new Image(); g.src = new URL('medios/vinos/' + otra + '-s.webp', new URL(RAIZ, location.href)).href; g.style.cssText = 'position:absolute;inset:0;opacity:0'; vuela.append(g); g.decode().then(() => { g.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 240, fill: 'both' }); copia.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 240, delay: 120, fill: 'both' }); }).catch(() => {}); }
  document.body.append(caja);
  const c = carta.getBoundingClientRect(), s = img.getBoundingClientRect(), t = vuela.getBoundingClientRect(), W = innerWidth, H = caja.offsetHeight, k = s.height / t.height, va = 'cubic-bezier(.77,0,.175,1)';
  const pc = n => Math.max(0, n).toFixed(1) + 'px';
  viajes.vivo = { caja, img }; img.style.visibility = 'hidden'; cab.classList.remove('claro', 'sube'); cab.classList.add('tinta');
  caja.animate([{ clipPath: `inset(${pc(c.top)} ${pc(W - c.right)} ${pc(H - c.bottom)} ${pc(c.left)})` }, { clipPath: 'inset(0px 0px 0px 0px)' }], { duration: 620, easing: va, fill: 'both' });
  caja.querySelector('.pared').animate([{ opacity: 0 }, { opacity: 1 }], { duration: 260, fill: 'both' });
  vuela.animate([{ transformOrigin: '0 0', transform: `translate(${s.left + (s.width - t.width * k) / 2 - t.left}px,${s.top - t.top}px) scale(${k})` }, { transformOrigin: '0 0', transform: 'none' }], { duration: 680, easing: va, fill: 'both' });
  try { sessionStorage.setItem('anthony-vuelo', p.slug); } catch {}
  new Image().src = new URL('medios/vinos/' + (p.imagenes[formato] || Object.values(p.imagenes)[0]) + '.webp', new URL(RAIZ, location.href)).href;
  setTimeout(() => location.href = a.href, 690);
}
addEventListener('pageshow', e => { if (e.persisted) viajes.limpia(); });
