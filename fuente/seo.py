# SEO: títulos, descripciones, tarjetas para compartir, datos estructurados, enlaces reales, mapa del sitio e icono. Lo usa construir.py
import hashlib
import base64,datetime,json,os,re
import idiomas
from html import escape as esc
MARCA="Anthony Vino Frizzante"
# Un título y una descripción distintos por página. Los de las fichas se arman con productos.json
PAGINAS={
 "index.html":{"titulo":"Anthony Vino Frizzante | Celebra lo cotidiano","descripcion":"Una cena en casa, un picnic o un brindis. Descubre los doce sabores de Anthony, vino frizzante en botella y en lata, y encuentra tu favorito.","social":"inicio","alt":"Una mesa en el jardín con botellas de Anthony, fruta y flores","tipo":"WebPage","nombre":"Inicio"},
 "nuestros-vinos.html":{"titulo":"Nuestros vinos: 12 sabores en botella y lata | Anthony","descripcion":"Mora, fresa, frambuesa, sangría, durazno, manzana, blanco, rosé, mango y más. Recorre los doce vinos de Anthony en botella, lata o Celebration.","social":"nuestros-vinos","alt":"Latas de Anthony sobre un mantel de picnic con fruta","tipo":"CollectionPage","nombre":"Nuestros vinos"},
 "nuestro-origen.html":{"titulo":"Nuestro origen: un viñedo en Italia | Anthony Frizzante","descripcion":"Entra al viñedo de Anthony en Italia, acércate a las uvas y descubre qué hace frizzante a un vino y qué significa el dolce far niente.","social":"nuestro-origen","alt":"Hileras de vides en un viñedo de Italia","tipo":"AboutPage","nombre":"Nuestro origen"},
 "contacto.html":{"titulo":"Contacto | Anthony Vino Frizzante","descripcion":"¿Tienes una pregunta sobre nuestros vinos o buscas una presentación en particular? Escríbenos y te ayudaremos a encontrar tu Anthony.","social":"contacto","alt":"Dos amigas conversan en un sofá con copas de vino Anthony","tipo":"ContactPage","nombre":"Contacto"}}
# Documentos legales: textos en fuente/legal/. No se indexan hasta tener los datos de la empresa y la revisión legal ("revisado": true en empresa.json)
LEGALES={"politica-de-privacidad.html":("privacidad","Política de privacidad","Qué datos personales recogemos en el sitio de Anthony, para qué los usamos y cómo puedes pedir que los corrijamos o eliminemos."),
 "politica-de-cookies.html":("cookies","Política de cookies","Qué guarda tu navegador al visitar el sitio de Anthony, para qué sirve y cómo puedes borrarlo."),
 "terminos-y-condiciones.html":("terminos","Términos y condiciones","Las condiciones de uso del sitio de Anthony Vino Frizzante, dirigido a personas mayores de 18 años.")}
EMPRESA=json.load(open(os.path.dirname(os.path.abspath(__file__))+"/legal/empresa.json",encoding="utf-8"))
LISTO=EMPRESA["revisado"] and all(EMPRESA[k] for k in ("razonSocial","identificacion","domicilio","correo","pais"))
for r_,(k_,t_,d_) in LEGALES.items(): PAGINAS[r_]={"titulo":t_+" | "+MARCA,"descripcion":d_,"social":"inicio","alt":"Una mesa en el jardín con botellas de Anthony, fruta y flores","tipo":"WebPage","nombre":t_,"oculta":not LISTO}
ICONOS={"instagram":'<path d="M7.6 2h8.8A5.6 5.6 0 0 1 22 7.6v8.8a5.6 5.6 0 0 1-5.6 5.6H7.6A5.6 5.6 0 0 1 2 16.4V7.6A5.6 5.6 0 0 1 7.6 2zm0 1.9a3.7 3.7 0 0 0-3.7 3.7v8.8a3.7 3.7 0 0 0 3.7 3.7h8.8a3.7 3.7 0 0 0 3.7-3.7V7.6a3.7 3.7 0 0 0-3.7-3.7zM12 6.9a5.1 5.1 0 1 1 0 10.2 5.1 5.1 0 0 1 0-10.2zm0 1.9a3.2 3.2 0 1 0 0 6.4 3.2 3.2 0 0 0 0-6.4zm5.3-3.3a1.2 1.2 0 1 1 0 2.4 1.2 1.2 0 0 1 0-2.4z" fill-rule="evenodd"/>',
 "facebook":'<path d="M13.6 22v-8.2h2.8l.5-3.4h-3.3V8.3c0-1 .4-1.8 1.9-1.8h1.6V3.4C16.6 3.300 15.600 3.200 14.700 3.200c-2.700 0-4.500 1.700-4.500 4.700v2.500H7.100v3.400h3.100V22z"/>',
 "tiktok":'<path d="M16.6 5.8A4.3 4.3 0 0 1 15.500 3h-3.100v12.400a2.600 2.600 0 1 1-2.600-2.600c.3 0 .5 0 .8.100V9.700a5.700 5.700 0 1 0 4.900 5.700V9a7.300 7.300 0 0 0 4.300 1.400V7.300a4.300 4.300 0 0 1-3.200-1.500z"/>',
 "youtube":'<path d="M21.600 7.200a2.500 2.500 0 0 0-1.800-1.800C18.200 5 12 5 12 5s-6.200 0-7.800.4A2.500 2.500 0 0 0 2.400 7.200 26 26 0 0 0 2 12a26 26 0 0 0 .4 4.800 2.500 2.500 0 0 0 1.800 1.800C5.800 19 12 19 12 19s6.200 0 7.800-.4a2.500 2.500 0 0 0 1.800-1.800A26 26 0 0 0 22 12a26 26 0 0 0-.4-4.800zM10 15V9l5.200 3z" fill-rule="evenodd"/>'}
def redes(): # con dirección es un enlace; sin ella, un botón que avisa que el perfil está pendiente
    o=""
    for x in EMPRESA["redes"]:
        g=f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICONOS[x["id"]]}</svg>'
        o+=f'<a href="{esc(x["url"])}" target="_blank" rel="noopener" aria-label="Anthony en {x["nombre"]}">{g}</a>' if x["url"] else f'<button type="button" data-red="{x["nombre"]}" aria-label="{x["nombre"]}, perfil pendiente">{g}</button>'
    return f'<div class="redes" role="group" aria-label="Redes sociales">{o}</div>' if o else ""
def catalogo(): # los vinos en el pie, desde productos.json: presentaciones (los filtros de la colección) y sabores
    P=json.load(open(os.path.dirname(os.path.abspath(__file__))+"/productos.json",encoding="utf-8"))["productos"]
    li=lambda u,n:f'<li><a href="@/{u}">{esc(n)}</a></li>';v=lambda c:"".join(li(f'vinos/{p["slug"]}.html',p["nombre"]) for p in P if (p["categoria"]=="celebration")==c)
    f="".join(li(f"nuestros-vinos.html?formato={k}#coleccion",n) for k,n in (("botellas","Botellas"),("latas","Latas")))+v(True)
    return f'<nav class="catalogo" aria-label="Vinos"><div class="formatos"><p id="pie-f">Presentaciones</p><ul aria-labelledby="pie-f">{f}</ul></div><div class="sabores"><p id="pie-s">Sabores</p><ul aria-labelledby="pie-s">{v(False)}</ul></div></nav>'
def documento(k): # texto con los datos de la empresa que ya existan; los que faltan no dejan huecos
    E=EMPRESA;t=open(os.path.dirname(os.path.abspath(__file__))+f"/legal/{k}.html",encoding="utf-8").read().strip()
    q="Este sitio pertenece a Anthony Vino Frizzante"
    if E["razonSocial"]: q+=f', marca de {esc(E["razonSocial"])}'+(f', con identificación {esc(E["identificacion"])}' if E["identificacion"] else "")+(f' y domicilio en {esc(E["domicilio"])}' if E["domicilio"] else "")
    c=f'Escríbenos a <a href="mailto:{esc(E["correo"])}">{esc(E["correo"])}</a>.' if E["correo"] else 'Escríbenos desde la página de <a href="@/contacto.html">Contacto</a>.'
    t=t.replace("{{RESPONSABLE}}",q+".").replace("{{CONTACTO}}",c).replace("{{LEY}}",f'Se rigen por las leyes de {esc(E["pais"])}. ' if E["pais"] else "");n=[]
    def h(m): n.append(m[1]);return f'<h2 id="s{len(n)}">{m[1]}</h2>'
    t=re.sub(r"<h2>(.*?)</h2>",h,t);return t,"".join(f'<li><a href="#s{i+1}">{x}</a></li>' for i,x in enumerate(n))
DESTINOS={"privacidad":"politica-de-privacidad.html","inicio":"index.html","vinos":"nuestros-vinos.html","coleccion":"nuestros-vinos.html#coleccion","botellas":"nuestros-vinos.html?formato=botellas#coleccion","latas":"nuestros-vinos.html?formato=latas#coleccion","celebration":"vinos/celebration.html","origen":"nuestro-origen.html","contacto":"contacto.html","encontrar":"contacto.html?motivo=donde-encontrar"}
def ld(o): return '<script type="application/ld+json">'+json.dumps(o,ensure_ascii=False,separators=(",",":")).replace("</","<\\/")+"</script>"
def cabeza(u,ruta,d,extra=()):
    """Metadatos comunes. u: dirección pública con barra final; ruta: la de la página dentro del sitio."""
    raiz="../"*ruta.count("/");url=u+("" if ruta=="index.html" else ruta);im=f'{u}medios/social/{d["social"]}.jpg'
    org={"@type":"Organization","@id":u+"#marca","name":MARCA,"url":u,"logo":u+"medios/sitio/icono-512.png",**({"sameAs":R} if (R:=[x["url"] for x in EMPRESA["redes"] if x["url"]]) else {})}
    web={"@type":"WebSite","@id":u+"#sitio","name":MARCA,"alternateName":"Anthony Frizzante","url":u,"inLanguage":"es","publisher":{"@id":u+"#marca"}}
    pag={"@type":d["tipo"],"@id":url+"#pagina","url":url,"name":d["titulo"],"description":d["descripcion"],"inLanguage":"es","isPartOf":{"@id":u+"#sitio"},"about":{"@id":u+"#marca"},"primaryImageOfPage":{"@type":"ImageObject","url":im,"width":1200,"height":630}}
    g=[org,web,pag]
    if ruta!="index.html":
        m=[("Inicio",u)]+list(d.get("miga",()))+[(d["nombre"],url)];pag["breadcrumb"]={"@id":url+"#ruta"}
        g.append({"@type":"BreadcrumbList","@id":url+"#ruta","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":h} for i,(n,h) in enumerate(m)]})
    g+=list(extra);t,x=esc(d["titulo"]),esc(d["descripcion"])
    return "\n".join([f'<meta name="description" content="{x}">','<meta name="robots" content="'+("noindex,follow" if d.get("oculta") else "index,follow,max-image-preview:large,max-snippet:-1")+'">',f'<link rel="canonical" href="{url}">',idiomas.alternas(u,ruta),
     f'<link rel="icon" href="{raiz}favicon.ico" sizes="32x32"><link rel="icon" type="image/svg+xml" href="{raiz}medios/sitio/icono.svg"><link rel="apple-touch-icon" href="{raiz}medios/sitio/icono-180.png">',
     f'<meta property="og:type" content="website"><meta property="og:site_name" content="{MARCA}">{idiomas.og()}<meta property="og:url" content="{url}">',
     f'<meta property="og:title" content="{t}"><meta property="og:description" content="{x}">',
     f'<meta property="og:image" content="{im}"><meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{esc(d["alt"])}">',
     f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{t}"><meta name="twitter:description" content="{x}"><meta name="twitter:image" content="{im}">',
     ld({"@context":"https://schema.org","@graph":g})])
def enlaces(t,raiz="",aqui=""):
    """Direcciones reales en el HTML, para quien lo lee sin ejecutar JavaScript."""
    def f(m):
        k=re.search(r'data-destino="([\w-]+)"',m[0])[1]
        if " href=" in m[0] or k not in DESTINOS: return m[0]
        return m[0].replace("<a ",f'<a href="{"#inicio" if DESTINOS[k]==aqui else raiz+DESTINOS[k]}" ',1)
    t=t.replace('href="@/','href="'+raiz)
    return re.sub(r'<a [^>]*data-destino="[\w-]+"[^>]*>',f,t)
EXT={"image/jpeg":".jpg","image/webp":".webp","video/mp4":".mp4","image/svg+xml":".svg"}
def aligera(t,pagina,M,usados):
    """Saca de la página imágenes, videos y tipografías: quedan en medios/sitio/ y el navegador pide solo lo que usa."""
    def f(m):
        k,ty,d,b=m[1],m[2],m[3] or "",base64.b64decode(m[4]);n=k+EXT[ty]
        if usados.get(n,b)!=b: n=pagina.split(".")[0]+"-"+n
        assert usados.setdefault(n,b)==b,n;open(M+n,"wb").write(b)
        return f'<script type="text/plain" id="r-{k}" data-t="{ty}"{d} data-u="medios/sitio/{n}?v={hashlib.md5(b).hexdigest()[:6]}"></script>' # una foto que cambia estrena dirección: nunca se ve la anterior guardada
    t=re.sub(r'<script type="text/plain" id="r-([\w-]+)" data-t="([^"]+)"( data-d="[^"]*")?>([^<]+)</script>',f,t)
    v='const s = nodo(k); if (!s) return;';assert t.count(v)==1,pagina
    t=t.replace(v,v+" if (s.dataset.u) return hechos[k] = s.dataset.u;")
    L=os.path.dirname(os.path.abspath(__file__))+"/marca/"
    for n in os.listdir(L):
        if n.endswith(".ttf"): t=t.replace("data:font/ttf;base64,"+base64.b64encode(open(L+n,"rb").read()).decode(),"medios/sitio/"+n)
    assert "base64," not in re.sub(r"data:image/svg\+xml[^\"')]*","",t),pagina
    return t
def lista(vinos,frase): # la colección en el propio HTML; al cargar, la página la reemplaza por las tarjetas
    return "<ul>"+"".join(f'<li><a href="vinos/{p["slug"]}.html">Anthony {esc(p["nombre"])}</a>. {esc(p["descripcion"])} {esc(frase(p))}</li>' for p in vinos)+"</ul>"
def mapa(S,u,rutas):
    h=datetime.date.today().isoformat()
    open(S+"sitemap.xml","w",encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'+"".join(f'<url><loc>{idiomas.publica(u,r,l)}</loc><lastmod>{h}</lastmod>'+"".join(f'<xhtml:link rel="alternate" hreflang="{x}" href="{idiomas.publica(u,r,x)}"/>' for x in idiomas.IDIOMAS)+"</url>\n" for r in rutas for l in idiomas.IDIOMAS)+"</urlset>\n")
    open(S+"robots.txt","w",encoding="utf-8").write(f"User-agent: *\nAllow: /\n\nSitemap: {u}sitemap.xml\n")
