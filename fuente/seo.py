# SEO: títulos, descripciones, tarjetas para compartir, datos estructurados, enlaces reales, mapa del sitio e icono. Lo usa construir.py
import base64,datetime,json,os,re
from html import escape as esc
MARCA="Anthony Vino Frizzante"
# Un título y una descripción distintos por página. Los de las fichas se arman con productos.json
PAGINAS={
 "index.html":{"titulo":"Anthony Vino Frizzante | Celebra lo cotidiano","descripcion":"Una cena en casa, un picnic o un brindis. Descubre los doce sabores de Anthony, vino frizzante en botella y en lata, y encuentra tu favorito.","social":"inicio","alt":"Una mesa en el jardín con botellas de Anthony, fruta y flores","tipo":"WebPage","nombre":"Inicio"},
 "nuestros-vinos.html":{"titulo":"Nuestros vinos: 12 sabores en botella y lata | Anthony","descripcion":"Mora, fresa, frambuesa, sangría, durazno, manzana, blanco, rosé, mango y más. Recorre los doce vinos de Anthony en botella, lata o Celebration.","social":"nuestros-vinos","alt":"Latas de Anthony sobre un mantel de picnic con fruta","tipo":"CollectionPage","nombre":"Nuestros vinos"},
 "nuestro-origen.html":{"titulo":"Nuestro origen: un viñedo en Italia | Anthony Frizzante","descripcion":"Entra al viñedo de Anthony en Italia, acércate a las uvas y descubre qué hace frizzante a un vino y qué significa el dolce far niente.","social":"nuestro-origen","alt":"Hileras de vides en un viñedo de Italia","tipo":"AboutPage","nombre":"Nuestro origen"},
 "contacto.html":{"titulo":"Contacto | Anthony Vino Frizzante","descripcion":"¿Tienes una pregunta sobre nuestros vinos o buscas una presentación en particular? Escríbenos y te ayudaremos a encontrar tu Anthony.","social":"contacto","alt":"Dos amigas conversan en un sofá con copas de vino Anthony","tipo":"ContactPage","nombre":"Contacto"}}
DESTINOS={"inicio":"index.html","vinos":"nuestros-vinos.html","coleccion":"nuestros-vinos.html#coleccion","botellas":"nuestros-vinos.html?formato=botellas#coleccion","latas":"nuestros-vinos.html?formato=latas#coleccion","celebration":"vinos/celebration.html","origen":"nuestro-origen.html","contacto":"contacto.html","encontrar":"contacto.html?motivo=donde-encontrar"}
def ld(o): return '<script type="application/ld+json">'+json.dumps(o,ensure_ascii=False,separators=(",",":")).replace("</","<\\/")+"</script>"
def cabeza(u,ruta,d,extra=()):
    """Metadatos comunes. u: dirección pública con barra final; ruta: la de la página dentro del sitio."""
    raiz="../"*ruta.count("/");url=u+("" if ruta=="index.html" else ruta);im=f'{u}medios/social/{d["social"]}.jpg'
    org={"@type":"Organization","@id":u+"#marca","name":MARCA,"url":u,"logo":u+"medios/sitio/icono-512.png"}
    web={"@type":"WebSite","@id":u+"#sitio","name":MARCA,"alternateName":"Anthony Frizzante","url":u,"inLanguage":"es","publisher":{"@id":u+"#marca"}}
    pag={"@type":d["tipo"],"@id":url+"#pagina","url":url,"name":d["titulo"],"description":d["descripcion"],"inLanguage":"es","isPartOf":{"@id":u+"#sitio"},"about":{"@id":u+"#marca"},"primaryImageOfPage":{"@type":"ImageObject","url":im,"width":1200,"height":630}}
    g=[org,web,pag]
    if ruta!="index.html":
        m=[("Inicio",u)]+list(d.get("miga",()))+[(d["nombre"],url)];pag["breadcrumb"]={"@id":url+"#ruta"}
        g.append({"@type":"BreadcrumbList","@id":url+"#ruta","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":h} for i,(n,h) in enumerate(m)]})
    g+=list(extra);t,x=esc(d["titulo"]),esc(d["descripcion"])
    return "\n".join([f'<meta name="description" content="{x}">','<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">',f'<link rel="canonical" href="{url}">',
     f'<link rel="icon" href="{raiz}favicon.ico" sizes="32x32"><link rel="icon" type="image/svg+xml" href="{raiz}medios/sitio/icono.svg"><link rel="apple-touch-icon" href="{raiz}medios/sitio/icono-180.png">',
     f'<meta property="og:type" content="website"><meta property="og:site_name" content="{MARCA}"><meta property="og:locale" content="es_LA"><meta property="og:url" content="{url}">',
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
    return re.sub(r'<a [^>]*data-destino="[\w-]+"[^>]*>',f,t)
EXT={"image/jpeg":".jpg","image/webp":".webp","video/mp4":".mp4","image/svg+xml":".svg"}
def aligera(t,pagina,M,usados):
    """Saca de la página imágenes, videos y tipografías: quedan en medios/sitio/ y el navegador pide solo lo que usa."""
    def f(m):
        k,ty,d,b=m[1],m[2],m[3] or "",base64.b64decode(m[4]);n=k+EXT[ty]
        if usados.get(n,b)!=b: n=pagina.split(".")[0]+"-"+n
        assert usados.setdefault(n,b)==b,n;open(M+n,"wb").write(b)
        return f'<script type="text/plain" id="r-{k}" data-t="{ty}"{d} data-u="medios/sitio/{n}"></script>'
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
    open(S+"sitemap.xml","w",encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"".join(f'<url><loc>{u}{"" if r=="index.html" else r}</loc><lastmod>{h}</lastmod></url>\n' for r in rutas)+"</urlset>\n")
    open(S+"robots.txt","w",encoding="utf-8").write(f"User-agent: *\nAllow: /\n\nSitemap: {u}sitemap.xml\n")
