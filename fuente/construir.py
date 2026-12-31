# Une plantillas, recursos y tipografías en las cuatro páginas de la carpeta superior. Uso: python3 fuente/construir.py (necesita Pillow)
import base64,glob,json,os,re,shutil
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__));R=H+"/recursos/";L=H+"/marca/"
T={".jpg":"image/jpeg",".webp":"image/webp",".mp4":"video/mp4",".svg":"image/svg+xml"}
b=lambda p:base64.b64encode(open(p,"rb").read()).decode()
r={os.path.splitext(os.path.basename(p))[0].replace("portada-vertical","video-vertical"):[T[os.path.splitext(p)[1]],b(p)] for p in sorted(glob.glob(R+"*.*"))}
r["logo-blanco"]=[T[".svg"],b(L+"Anthony_LogotipoPositivo.svg")];r["logo-azul"]=[T[".svg"],b(L+"Anthony_LogotipoNegativo.svg")]
DATOS=json.load(open(H+"/productos.json",encoding="utf-8"));VINOS=DATOS["productos"];lee=lambda f:open(H+"/"+f,encoding="utf-8").read()
CLAVE=lambda x:f'{x["formato"]}-{x["ml"]}'.replace(".","-")
FORM=lambda p:[x for x in p["presentaciones"] if x["ok"]]
ORDEN=lambda p:sorted(FORM(p),key=lambda x:-x["ml"]) # en las tarjetas, de la presentación más grande a la más pequeña
ORDEN_F=lambda p:sorted(ORDEN(p),key=lambda x:(x["formato"],x["ml"])!=("botella",750)) # en las fichas, primero la botella de 750 ml y luego las demás, de mayor a menor
def inicial(p): return CLAVE(ORDEN_F(p)[0]) # con cuál se abre la ficha
def muestra(p): return next((x for x in FORM(p) if x.get("principal")),FORM(p)[0]) # la que representa al vino en tarjetas y al compartir
def em(t): # ancho del nombre en la tipografía de titulares, para darle el mayor cuerpo posible sin desbordar
    from PIL import ImageFont
    return round(max(ImageFont.truetype(L+"MontecatiniPro-NormaleLight.ttf",1000).getlength(x) for x in t)/1000+.08,3)
def razon(p): # proporción del envase con el que se abre la ficha, si no es el que muestra la tarjeta
    x=ORDEN_F(p)[0]
    if x is muestra(p) or not x["imagen"]: return {}
    w,h=Image.open(H+"/../medios/vinos/"+x["imagen"]+".webp").size;return {"razon":round(w/h,4)}
def para_js(p): # solo lo que necesita el navegador: las notas internas de revisión no salen de productos.json
    return {"id":p["id"],"slug":p["slug"],"nombre":p["nombre"],"titulo":p["titulo"],"em":em(p["titulo"]),"descripcion":p["descripcion"],"categoria":p["categoria"],"filtros":p["filtros"],"alcohol":p["alcohol"],"presentaciones":[{"formato":x["formato"],"ml":x["ml"],"ok":True} for x in ORDEN(p)],"fotos":{"botella":None,"lata":None,"mini":None,**p["fotos"]},"color":p["color"],"ficha":f'vinos/{p["slug"]}.html',"imagenes":{CLAVE(x):x["imagen"] for x in FORM(p) if x["imagen"]},"inicial":inicial(p),**razon(p),"conjunto":p.get("conjunto",False),"sola":len(FORM(p))==1 and FORM(p)[0]["formato"]=="lata"}
def d(k): # medidas de cada imagen, para reservar su sitio antes de que cargue
    p=next(iter(glob.glob(R+k+".webp")),None);return ' data-d="%dx%d"'%Image.open(p).size if p else ""
s=lambda k:f'<script type="text/plain" id="r-{k}" data-t="{r[k][0]}"{d(k)}>{r[k][1]}</script>'
import seo
h=open(H+"/plantilla.html",encoding="utf-8").read().replace("{{REDES}}",seo.redes()).replace("{{CATALOGO}}",seo.catalogo())
h=re.sub(r"\{\{([\w-]+\.ttf)\}\}",lambda m:"data:font/ttf;base64,"+b(next(p for p in (H+"/marca/"+m[1],) if os.path.exists(p))),h).replace("{{VENDOR}}","\n".join(open(H+f"/vendor/{n}.min.js",encoding="utf-8").read() for n in ("gsap","ScrollTrigger","Flip"))).replace("{{RECURSOS}}","\n".join(s(k) for k in r if not k.startswith("video-"))).replace("{{VIDEOS}}","\n".join(s(k) for k in r if k.startswith("video-")))
S=H+"/../";os.makedirs(S+"medios/sitio",exist_ok=True)
for k in ("frizzante","espumante"): shutil.copy(L+f"sello-{k}.svg",S+"medios/sitio/")
U=DATOS["sitio"].rstrip("/")+"/";USADOS={}
def frase(p): # «En botella de 750 y 1.500 ml y en lata de 250 ml.»
    n=lambda v:(f"{v:,.0f}".replace(",",".") if v==int(v) else str(v).replace(".",","));o=[]
    for f in ("botella","lata"):
        m=[n(x["ml"]) for x in p["presentaciones"] if x["ok"] and x["formato"]==f]
        if m: o.append(f"en {f} de "+" y ".join(m)+" ml")
    t=" y ".join(o);return t[0].upper()+t[1:]+"."
def publica(f,t,extra=()): # cada página pasa por aquí: metadatos, enlaces reales y recursos aparte
    d=seo.PAGINAS[f];t=re.sub(r"<title>.*?</title>",f"<title>{d['titulo']}</title>",t,count=1);t=re.sub(r'<meta name="description"[^>]*>\n?',"",t)
    t=seo.enlaces(seo.aligera(t,f,S+"medios/sitio/",USADOS),aqui=f).replace("</title>","</title>\n"+seo.cabeza(U,f,d,extra),1)
    t=t.replace("<style>",'<link rel="preload" as="font" type="font/ttf" href="medios/sitio/MontecatiniPro-NormaleLight.ttf" crossorigin>\n<style>',1)
    open(S+f,"w",encoding="utf-8").write(t);print(f,round(len(t)/1e3),"KB")
# --- Home aprobado, solo con la navegación conectada
def cambia(t,a,b):
    assert t.count(a)==1,(t.count(a),a);return t.replace(a,b)
c=cambia(h,"vinos:    { titulo: 'Nuestros vinos', url: '' }","vinos:    { titulo: 'Nuestros vinos', url: 'nuestros-vinos.html' },\n    coleccion: { titulo: 'Nuestros vinos', url: 'nuestros-vinos.html#coleccion' }")
for k,t in (("botellas","titulo: 'Nuestros vinos', detalle: 'Filtro Botellas'"),("latas","titulo: 'Nuestros vinos', detalle: 'Filtro Latas'"),("celebration","titulo: 'Celebration', detalle: 'Ficha de producto'")):
    c=cambia(c,"{ "+t+", url: '' }","{ "+t+(", url: 'vinos/celebration.html' }" if k=="celebration" else f", url: 'nuestros-vinos.html?formato={k}#coleccion' }}"))
c=cambia(c,'<a class="ruta" data-destino="vinos">','<a class="ruta" data-destino="coleccion">')
c=cambia(c,"origen:   { titulo: 'Nuestro origen', url: '' }","origen:   { titulo: 'Nuestro origen', url: 'nuestro-origen.html' }")
publica("index.html",c)
# --- Nuestros vinos: hereda del Home estilos, cabecera, menú, acceso y pie
p=open(H+"/plantilla.html",encoding="utf-8").read().replace("{{REDES}}",seo.redes()).replace("{{CATALOGO}}",seo.catalogo())
def tramo(a,b): i=p.index(a);return p[i:p.index(b,i)]
css=tramo("/* Tipografía.","/* 01.01 Portada */")+"@keyframes sube{from{transform:translateY(108%)}}\n@keyframes aparece{from{opacity:0;transform:translateY(10px)}}\n"+tramo(".estudio{position",".ventana>img")+tramo("/* 01.05 Pie",".momento{display:grid;grid-template-columns:40vw")+"}\n"+tramo("/* Acceso */","/* Teléfono en horizontal")+tramo("/* Menú y acceso para una mano","/* Panel de ensayo */")+tramo("/* Ultrawide","/* Escenas fijadas")+tramo("@media (prefers-reduced-motion:reduce){*,","</style>")
est=tramo('<div class="estudio" aria-hidden="true">','<img id="vinedo"').strip()
cab=tramo('<a class="salto','<main id=').replace('href="#inicio" aria-label="Anthony Vino Frizzante, inicio"','data-destino="inicio" aria-label="Anthony Vino Frizzante, inicio"')
pie=tramo("<footer>",'<dialog id="ensayo"').replace('href="#inicio"','data-destino="inicio"')
W=H+"/recursos-vinos/";r2={}
for f in sorted(glob.glob(W+"*.*")): r2[os.path.splitext(os.path.basename(f))[0]]=f
for k in ("acceso-lago","menu-inicio","menu-vinos","menu-contacto","rose-botella","vinas-h"): r2[k]=glob.glob(R+k+".*")[0]
def s2(k,f): e=os.path.splitext(f)[1];return f'<script type="text/plain" id="r-{k}" data-t="{T[e]}" data-d="%dx%d">{b(f)}</script>'%Image.open(f).size
rec="\n".join(s2(k,f) for k,f in r2.items())+"\n"+s("logo-blanco")+"\n"+s("logo-azul")
v=lee("vinos.html").replace("{{PRODUCTOS}}","[\n  "+",\n  ".join(json.dumps(para_js(p),ensure_ascii=False) for p in VINOS)+"\n]").replace("{{PUESTO}}",lee("fichas/puesto.css")).replace("{{VIAJE}}",lee("fichas/viaje.js"))
for a,x in (("CSS_COMUN",css),("ACCESO",tramo("<svg hidden>",'<div id="sitio">')),("CABECERA",cab),("PIE",pie),("ESTUDIO",est)): v=v.replace("{{"+a+"}}",x)
v=re.sub(r"\{\{([\w-]+\.ttf)\}\}",lambda m:"data:font/ttf;base64,"+b(next(q for q in (H+"/marca/"+m[1],) if os.path.exists(q))),v)
v=v.replace("{{VENDOR}}","\n".join(open(H+f"/vendor/{n}.min.js",encoding="utf-8").read() for n in ("gsap","ScrollTrigger","Flip"))).replace("{{RECURSOS}}",rec)
v=cambia(v,'<div class="malla" id="malla"></div>','<div class="malla" id="malla">'+seo.lista(VINOS,frase)+"</div>")
publica("nuestros-vinos.html",v,[{"@type":"ItemList","name":"Vinos de Anthony","numberOfItems":len(VINOS),"itemListElement":[{"@type":"ListItem","position":i+1,"name":"Anthony "+p["nombre"],"url":U+f'vinos/{p["slug"]}.html'} for i,p in enumerate(VINOS)]}])

# --- Nuestro origen: misma cabecera, menú, acceso, pie y comportamiento que Nuestros vinos
vf=open(H+"/vinos.html",encoding="utf-8").read();i=vf.index("/* ───────── Destinos");comun=vf[i:vf.index("/* ───────── Hacia la ficha")]+vf[vf.index("/* ───────── Menú"):vf.index("/* ───────── Movimiento")]
comun=cambia(comun,"$$('#menu [data-destino=vinos],footer [data-destino=vinos]')","$$('#menu [data-destino=origen],footer [data-destino=origen]')")
G=H+"/recursos-origen/";r3={os.path.splitext(os.path.basename(f))[0]:f for f in sorted(glob.glob(G+"*.*"))}
for k in ("acceso-lago","menu-inicio","menu-vinos","menu-contacto"): r3[k]=glob.glob(R+k+".*")[0]
for k in re.findall(r'data-r="([\w-]+)"',cab+est+tramo("<svg hidden>",'<div id="sitio">')+pie): r3.setdefault(k,None)
def s3(k,f):
    if f is None: return s(k) if k in r else s2(k,r2[k])
    return s2(k,f) if not f.endswith(".mp4") else f'<script type="text/plain" id="r-{k}" data-t="video/mp4">{b(f)}</script>'
rec=[s3(k,f) for k,f in sorted(r3.items(),key=lambda x:"video" in x[0]) if k not in("logo-blanco","logo-azul")]+[s("logo-blanco"),s("logo-azul")]
o=open(H+"/origen.html",encoding="utf-8").read()
for a,x in (("CSS_COMUN",css),("ACCESO",tramo("<svg hidden>",'<div id="sitio">')),("CABECERA",cab),("PIE",pie),("JS_COMUN",comun)): o=o.replace("{{"+a+"}}",x)
o=re.sub(r"\{\{([\w-]+\.ttf)\}\}",lambda m:"data:font/ttf;base64,"+b(next(q for q in (H+"/marca/"+m[1],) if os.path.exists(q))),o)
o=o.replace("{{VENDOR}}","\n".join(open(H+f"/vendor/{n}.min.js",encoding="utf-8").read() for n in ("gsap","ScrollTrigger"))).replace("{{RECURSOS}}","\n".join(rec))
publica("nuestro-origen.html",o)

# --- Contacto: misma cabecera, menú, acceso y pie; una fotografía y el formulario, sin librerías de animación
comun4=cambia(comun,"$$('#menu [data-destino=origen],footer [data-destino=origen]')","$$('#menu [data-destino=contacto],footer [data-destino=contacto]')")
r4={"conversacion":H+"/recursos-contacto/conversacion.webp"}
for k in ("acceso-lago","menu-inicio","menu-vinos","menu-contacto"): r4[k]=glob.glob(R+k+".*")[0]
for k in re.findall(r'data-r="([\w-]+)"',cab+est+tramo("<svg hidden>",'<div id="sitio">')+pie): r4.setdefault(k,None)
rec=[s2(k,f) if f else s(k) if k in r else s2(k,r2[k]) for k,f in r4.items() if k not in("logo-blanco","logo-azul")]+[s("logo-blanco"),s("logo-azul")]
prod="{\n    "+",\n    ".join(f"'{p['slug']}': "+json.dumps({"nombre":p["nombre"],"formatos":[CLAVE(x) for x in FORM(p)]},ensure_ascii=False) for p in VINOS)+"\n  }"
k=open(H+"/contacto.html",encoding="utf-8").read().replace("{{CANALES}}",json.dumps([{"texto":x["nombre"],"url":x["url"]} for x in seo.EMPRESA["redes"] if x["url"]],ensure_ascii=False))
for a,x in (("CSS_COMUN",css),("ACCESO",tramo("<svg hidden>",'<div id="sitio">')),("CABECERA",cab),("PIE",pie),("JS_COMUN",comun4),("PRODUCTOS",prod)): k=k.replace("{{"+a+"}}",x)
k=re.sub(r"\{\{([\w-]+\.ttf)\}\}",lambda m:"data:font/ttf;base64,"+b(next(q for q in (H+"/marca/"+m[1],) if os.path.exists(q))),k).replace("{{RECURSOS}}","\n".join(rec))
publica("contacto.html",k)
# --- Documentos legales: una plantilla y tres textos (fuente/legal/)
comun6=cambia(comun,"$$('#menu [data-destino=origen],footer [data-destino=origen]').forEach(a => a.setAttribute('aria-current', 'page'))","$$('#legales a').forEach(a => { if (a.pathname === location.pathname) a.setAttribute('aria-current', 'page'); })")
for f,(k_,t_,_) in seo.LEGALES.items():
    d=open(H+"/legal/legal.html",encoding="utf-8").read();tx,ind=seo.documento(k_)
    otros="".join(f'<a class="accion" href="@/{g}"><span>{x[1]}</span><svg aria-hidden="true"><use href="#f"/></svg></a>' for g,x in seo.LEGALES.items() if g!=f)
    for a,x in (("CSS_COMUN",css),("ACCESO",tramo("<svg hidden>",'<div id="sitio">')),("CABECERA",cab),("PIE",pie),("JS_COMUN",comun6),("TITULO",t_),("FECHA",seo.EMPRESA["actualizado"]),("INDICE",ind),("TEXTO",tx),("OTROS",otros),("RECURSOS","\n".join(x for x in rec if 'id="r-conversacion"' not in x))): d=d.replace("{{"+a+"}}",x)
    publica(f,re.sub(r"\{\{([\w-]+\.ttf)\}\}",lambda m:"data:font/ttf;base64,"+b(H+"/marca/"+m[1]),d))


# --- Fichas: una plantilla y doce páginas. Los archivos pesados van aparte (medios/) y se comparten entre todas
M=S+"medios/sitio/";os.makedirs(M,exist_ok=True);os.makedirs(S+"vinos",exist_ok=True);os.makedirs(S+"medios/social",exist_ok=True)
for f in glob.glob(L+"*"): shutil.copyfile(f,M+os.path.basename(f))
shutil.copyfile(L+"favicon.ico",S+"favicon.ico")
for n in ("gsap","ScrollTrigger"): shutil.copyfile(H+f"/vendor/{n}.min.js",M+n+".min.js")
acc=tramo("<svg hidden>",'<div id="sitio">');img={}
for k in dict.fromkeys(re.findall(r'data-r="([\w-]+)"',cab+est+acc+pie)):
    f={"logo-blanco":L+"Anthony_LogotipoPositivo.svg","logo-azul":L+"Anthony_LogotipoNegativo.svg"}.get(k) or next(iter(glob.glob(R+k+".*")+glob.glob(W+k+".*")));img[k]=os.path.basename(f);shutil.copyfile(f,M+img[k])
letra=re.sub(r"\{\{([\w-]+\.ttf)\}\}",r"\1",css)
open(M+"ficha.css","w",encoding="utf-8").write(letra+"\n"+lee("fichas/puesto.css")+lee("fichas/ficha.css"))
comun5=cambia(comun,"$$('#menu [data-destino=origen],footer [data-destino=origen]').forEach(a => a.setAttribute('aria-current', 'page'))","$$('#menu [data-destino=vinos],footer [data-destino=vinos]').forEach(a => a.setAttribute('aria-current', 'true'))")
j=lee("fichas/ficha.js")
for a,x in (("SITIO_IMG",json.dumps(img)),("ESTUDIO",est),("JS_COMUN",comun5),("VIAJE",lee("fichas/viaje.js"))): j=j.replace("{{"+a+"}}",x)
open(M+"ficha.js","w",encoding="utf-8").write(j)
# Huella del estilo y del comportamiento: cada cambio estrena dirección y el navegador nunca mezcla una página nueva con archivos anteriores
import hashlib;VER=hashlib.md5(open(M+"ficha.css","rb").read()+open(M+"ficha.js","rb").read()).hexdigest()[:8]
from html import escape as esc
V=S+"medios/vinos/";num=lambda n:(f"{n:,.0f}".replace(",",".") if n==int(n) else str(n).replace(".",","));NOM={"botella":"Botella","lata":"Lata"}
txt=lambda x:f'{NOM[x["formato"]]} {num(x["ml"])} ml'
def med(k,ext=".webp"): return Image.open(V+k+ext).size
def fig(k,alt="",mas=""): w,h=med(k);return f'<img src="../medios/vinos/{k}.webp" width="{w}" height="{h}" alt="{esc(alt)}" decoding="async"{mas}>'
FL='<svg{} aria-hidden="true"><use href="#f"/></svg>'
def claro(k,y): # ¿necesita texto blanco encima? mira la luz de la foto donde van la cabecera o los controles
    i=Image.open(V+k+".webp").convert("L");w,h=i.size;return "1" if i.crop((int(w*.5),int(h*y),w,int(h*(y+.12)))).resize((1,1),Image.BOX).getpixel((0,0))<128 else "0"
porid={p["id"]:p for p in VINOS}
def social(p): # imagen para compartir: el mismo vino, sobre su propia luz
    from PIL import ImageDraw,ImageFont
    c=p["color"];a=Image.new("RGB",(1200,630),c["fondo"]);g=ImageDraw.Draw(a);g.polygon([(700,-10),(1010,-10),(1090,540),(780,540)],fill=c["luz"]);g.polygon([(780,540),(1090,540),(1180,640),(870,640)],fill=c["luz"])
    x=muestra(p);e=Image.open(V+x["imagen"]+"-s.webp").convert("RGBA");h=540 if x["formato"]=="botella" else 430;e=e.resize((round(e.width*h/e.height),h),Image.LANCZOS)
    b=Image.new("RGBA",a.size,(0,0,0,0));ImageDraw.Draw(b).ellipse((930-e.width*.6,575,930+e.width*.8,602),fill=(40,20,34,120));from PIL import ImageFilter;b=b.filter(ImageFilter.GaussianBlur(9));a.paste(b,(0,0),b);a.paste(e,(930-e.width//2,590-h),e)
    t=min(190,600/em(p["titulo"]));y=315-(t*.95*len(p["titulo"]))/2;g.text((80,y-46),"Anthony",font=ImageFont.truetype(L+"MontecatiniPro-Normale.ttf",44),fill="#1B1A34")
    for l in p["titulo"]: g.text((78,y),l,font=ImageFont.truetype(L+"MontecatiniPro-NormaleLight.ttf",int(t)),fill="#1B1A34",features=["-liga","-dlig","-calt"] if __import__("PIL.features",fromlist=["x"]).check("raqm") else None);y+=t*.95
    a.save(S+f'medios/social/{p["slug"]}.jpg',quality=88)
for p in VINOS:
    F_=ORDEN_F(p);n0=inicial(p);c=p["color"];nom=esc(p["nombre"]);tit="Anthony "+p["nombre"];base=F_[0] if F_[0]["imagen"] else muestra(p);v0=CLAVE(base) # v0: el envase que se ve al abrir
    con=[x for x in F_ if x["imagen"]];env=""
    for x in con:
        k=CLAVE(x);w,h=med(x["imagen"]);env+=f'<span class="envase{" elegida" if p.get("conjunto") and k==v0 else ""}" data-f="{k}" style="--a:{w/h:.4f}"{"" if p.get("conjunto") or k==v0 else " hidden"}>'+fig(x["imagen"],f'{txt(x)} de {tit}',' fetchpriority="high"' if k==v0 else ' loading="lazy"')+"</span>"
    tomas=[(p["slug"] if (V and os.path.exists(V+p["slug"]+"-etiqueta.webp")) else p["id"])+"-etiqueta"];fo=""
    k=tomas[0];fo+=f'<figure class="toma" data-alt="Detalle de la etiqueta" data-b="{claro(k,.86)}" data-c="{claro(k,0)}">'+fig(k,f"Detalle de la etiqueta de {tit}",' loading="lazy"')+"</figure>\n";nt=2
    if len(con)>1 and not p.get("conjunto"):
        fo+=f'<div class="toma grupo" data-alt="Presentaciones" data-b="0" data-c="0"><div>'+"".join(f'<span class="envase" data-f="{CLAVE(x)}" style="--a:{med(x["imagen"])[0]/med(x["imagen"])[1]:.4f}">'+fig(x["imagen"]+"-s",f"{txt(x)} de {tit}",' loading="lazy"')+"</span>" for x in con)+"</div></div>\n";nt+=1
    for g in p["galeria"]:
        fo+=f'<figure class="toma" data-alt="{esc(g["alt"])}" data-b="1" data-c="{claro(g["imagen"],0)}">'+fig(g["imagen"],g["alt"],f' loading="lazy" style="object-position:{g["foco"]}"')+"</figure>\n";nt+=1
    fo+=f'<div class="mando" role="group" aria-label="Galería"><button aria-label="Foto anterior">{FL.format(chr(32)+"class="+chr(34)+"izq"+chr(34))}</button><span aria-hidden="true"><b style="font-weight:500">01</b> / {nt:02d}</span><button aria-label="Foto siguiente">{FL.format("")}</button></div><p class="oculto" id="voz" role="status"></p>'.replace('<b style="font-weight:500">01</b>','01')
    pre=lambda x:f'<small>{NOM[x["formato"]]} </small><b>{num(x["ml"])}<em> ml</em></b>'
    if len(F_)>1: sel='<div class="formato"><h2 id="t2">Presentaciones</h2><div class="opciones" role="group" aria-labelledby="t2">'+"".join(f'<button data-f="{CLAVE(x)}" aria-pressed="{"true" if CLAVE(x)==n0 else "false"}">{pre(x)}<i aria-hidden="true"></i></button>' for x in F_)+'</div></div>'
    else: sel=f'<div class="formato"><h2>Presentación</h2><p class="unica">{pre(F_[0])}</p></div>'
    duo="";liq=f'<img class="liquido" src="../medios/vinos/{p["id"]}-vino.webp" alt="" decoding="async" loading="lazy">';cop=ser="";liqv=liq;vc=p.get("videoCopa")
    if vc: # fondo en video de «En la copa»: medios/vinos/<nombre>.mp4 y su primer fotograma en .webp. Para volver al vino de siempre basta quitar «videoCopa» en productos.json
        liq=f'<img class="liquido filmado" src="../medios/vinos/{vc}.webp" alt="" decoding="async" loading="lazy">';liqv=f'<video class="liquido filmado" src="../medios/vinos/{vc}.mp4" poster="../medios/vinos/{vc}.webp" muted loop playsinline disablepictureinpicture preload="none"></video>'
    nota_=p["cata"] or p.get("copa") # «copa»: texto de esa sección cuando aún no hay nota de cata (Mora light)
    if nota_:
        t=esc(nota_["texto"])
        for q in nota_["claves"]: t=t.replace(q,f"<b>{q}</b>",1)
        # las presentaciones que se ven juntas en las tarjetas, de pie sobre la misma mesa
        dz=[x for k_ in ("botella-750","botella-187-5","lata-250") for x in con if CLAVE(x)==k_]
        duo='<div class="duo{}" aria-hidden="true">'+"".join(f'<span class="envase dz" data-d="{CLAVE(x)}" style="--a:{med(x["imagen"])[0]/med(x["imagen"])[1]:.4f};--h:{(.62 if len(dz)>1 else .8) if x["formato"]=="lata" else .58 if x["ml"]<750 else 1}">'+fig(x["imagen"],"",' loading="lazy"')+"</span>" for x in dz)+"</div>"
        cop=f'<section id="copa" aria-labelledby="t3"><div class="fondo-v" aria-hidden="true">{liq}</div>{duo.format(" quieto")}<div class="nota"><h2 id="t3"><span class="lin"><i>En la copa</i></span></h2><p class="cata">{t}</p></div></section>\n'
    # Notas de cata y recomendación del catálogo, con el sello al cierre, y plano detalle del envase. Las presentaciones ya se eligen arriba: aquí no se repiten
    esp=p["categoria"]=="celebration";cat=p.get("catalogo");sv=p["servicio"]
    sello=f'<img class="sello" src="../medios/sitio/sello-{"espumante" if esp else "frizzante"}.svg" width="323" height="284" alt="{"Vino espumante" if esp else "Vino frizzante"}" loading="lazy" decoding="async">'
    alc=f'<p class="alc">Alc. {p["alcohol"]} % (vol.)</p>' if p["alcohol"] else ""
    rec=(cat["recomendacion"] if cat else [sv["texto"]]) if sv else []
    tx=f'<h2 id="t4"><span class="lin"><i>{"Notas de cata" if cat else nom}</i></span></h2>'+alc+'<div class="notas">'+"".join(f"<p>{esc(q)}</p>" for q in (cat["notas"] if cat else [] if p.get("copa") else [p["descripcion"]]))+'</div><div class="consumo">'
    if sv: tx+=f'<div><h3>Recomendación de consumo</h3><p class="grados{" larga" if len(sv["rango"])>4 else ""}">{sv["rango"]}<small>°C</small></p><div class="reco">'+"".join(f"<p>{esc(q)}</p>" for q in rec)+"</div></div>"
    tx+=sello+"</div>"
    pz=[next((x for x in con if CLAVE(x)==k_),None) for k_ in ("lata-250","botella-187-5","botella-750")];pz=[x for x in pz if x]
    det="".join(f'<span class="pz {"pz-b" if x["formato"]=="botella" and x["ml"]==750 else "pz-l" if x["formato"]=="lata" else "pz-m"}" style="--a:{med(x["imagen"]+"-d")[0]/med(x["imagen"]+"-d")[1]:.4f}">'+fig(x["imagen"]+"-d",f"Plano detalle de {tit} en {NOM[x['formato']].lower()} de {num(x['ml'])} ml",' loading="lazy"')+"</span>" for x in pz)
    ser=f'<section id="servir" aria-labelledby="t4"><div class="frio">{tx}</div><div class="detalle{" uno" if len(pz)==1 else ""}">{det}</div></section>\n'
    m=p["momento"];w,h=med(m["imagen"]);mo=f'<section id="momento"{" class="+chr(34)+"una"+chr(34) if m.get("una") else ""} data-l="{m["lado"]}" style="--foco:{m["foco"]};--em3:{em(m["titulo"])}" aria-labelledby="t6"><div class="escena"><picture><source media="(orientation:portrait)" srcset="../medios/vinos/{m["imagen"]}-v.webp"><img src="../medios/vinos/{m["imagen"]}.webp" width="{w}" height="{h}" alt="{esc(m["alt"])}" loading="lazy" decoding="async"></picture></div><div class="verso"><h2>Un momento para cada vino</h2><h3 id="t6">'+"".join(f'<span class="lin"><i>{esc(l)} </i></span>' for l in m["titulo"])+f'</h3><p class="lee">{esc(m["texto"])}</p></div></section>\n'
    re_="";ot=[]
    for i in p["relacionados"]:
        q=porid[i];y=muestra(q);ot.append({**{k:v for k,v in para_js(q).items() if k in("slug","titulo","em","color","imagenes","conjunto","sola","inicial","razon")}})
        # la misma tarjeta de Nuestros vinos: botella y lata juntas (o las dos botellas de Celebration), nombre, presentaciones y enlace
        vs=[x for k_ in ("botella-187-5","botella-750","lata-250") for x in FORM(q) if CLAVE(x)==k_ and x["imagen"]];pi=""
        for x in vs:
            a_=med(x["imagen"]);al=.62 if x["formato"]=="lata" else .58 if x["ml"]<750 else 1
            pi+=f'<span class="envase{" lata" if x["formato"]=="lata" else ""}" style="--a:{a_[0]/a_[1]:.4f};--h:{al}">'+fig(x["imagen"]+"-s",f'{txt(x)} de Anthony {q["nombre"]}',(" data-i" if x is y else "")+' loading="lazy"')+"</span>"
        fo2="".join(f'<span>{NOM[k_]} {" ".join("<i>"+num(x["ml"])+" ml</i>" for x in ORDEN(q) if x["formato"]==k_)}</span>' for k_ in ("botella","lata") if any(x["formato"]==k_ for x in FORM(q)))
        re_+=f'<a class="otro{" par" if len(vs)>1 else ""}" href="{q["slug"]}.html" data-v="{q["slug"]}" aria-label="Ver Anthony {esc(q["nombre"])}" style="--fondo:{q["color"]["fondo"]};--luz:{q["color"]["luz"]};--acento:{q["color"]["principal"]}"><div class="pone">{pi}</div><div class="texto-o"><h3><small>Anthony </small>{esc(q["nombre"])}</h3><p class="ficha-o">{fo2}</p><span class="accion" aria-hidden="true"><span>Ver vino</span>{FL.format("")}</span></div></a>'
    datos={"p":{"slug":p["slug"],"nombre":p["nombre"],"color":c,"conjunto":p.get("conjunto",False),"inicial":n0,"formatos":[{"clave":CLAVE(x),"texto":txt(x),"usa":CLAVE(x if x["imagen"] else base)} for x in F_]},"otros":ot}
    cl=" ".join(x for x in ("conjunto" if p.get("conjunto") else "","sola" if len(F_)==1 and F_[0]["formato"]=="lata" else "","tinte" if c.get("tinte") else "") if x)
    u=U;z=lee("fichas/ficha.html");tf=" y ".join(x for x in ("botella","lata") if any(y["formato"]==x for y in F_))
    ds={"titulo":f'Anthony {p["nombre"]} | Vino frizzante en {tf}',"descripcion":p["descripcion"]+" "+(f'{p["alcohol"]} % vol. ' if p["alcohol"] else "")+frase(p),"social":p["slug"],"alt":f'{txt(muestra(p))} de {tit}',"tipo":"ItemPage","nombre":tit,"miga":[("Nuestros vinos",u+"nuestros-vinos.html")]}
    if p["categoria"]=="celebration": ds["titulo"]=f'{tit} | Botellas de 187,5 y 750 ml'
    for a,x in (("VERSION",VER),("ACCESO",acc),("CABECERA",cab.replace("<header>",'<header class="tinta">')),("PIE",pie),("NOMBRE",nom),("DESCRIPCION",esc(p["descripcion"])),("SLUG",p["slug"]),("TITULO_SEO",esc(ds["titulo"])),("SEO",seo.cabeza(u,f'vinos/{p["slug"]}.html',ds)),("IMAGEN",base["imagen"]),("FONDO",c["fondo"]),("LUZ",c["luz"]),("FUERTE",c["fuerte"]),("PRINCIPAL",c["principal"]),("VINO",c["vino"]),("SOBRE",c["sobreVino"]),("EM",str(em(p["titulo"]))),("LIN",str(len(p["titulo"]))),("CLASES",cl),("TITULO","".join(f"<span><i>{esc(l)} </i></span>" for l in p["titulo"])),("ENVASES",env),("FOTOS",fo),("LIQUIDO",liqv if nota_ else ""),("DUO",duo.format("")),("ALCOHOL",f'<p class="grad">{p["alcohol"]} % vol.</p>' if p["alcohol"] else ""),("SELECTOR",sel),("CONTACTO",f'../contacto.html?motivo=donde-encontrar&amp;producto={p["slug"]}&amp;formato={n0}'),("COPA",cop),("SERVIR",ser),("MOMENTO",mo),("RELACIONADOS",re_),("DATOS",json.dumps(datos,ensure_ascii=False).replace("<","\\u003c"))): z=z.replace("{{"+a+"}}",x)
    z=seo.enlaces(z,"../");assert "{{" not in z,re.findall(r"\{\{\w+",z);open(S+f'vinos/{p["slug"]}.html',"w",encoding="utf-8").write(z);social(p)
print("vinos/",len(VINOS),"fichas")
# vino.html?producto=mora&formato=lata-250 también funciona: lleva a la página del vino
open(S+"vino.html","w",encoding="utf-8").write('<!DOCTYPE html>\n<html lang="es"><head><meta charset="utf-8"><title>Anthony Vino Frizzante</title><meta name="robots" content="noindex"><meta name="viewport" content="width=device-width,initial-scale=1"><script>\nconst VINOS = '+json.dumps({**{p["id"]:p["slug"] for p in VINOS},**{p["slug"]:p["slug"] for p in VINOS}})+";\nconst q = new URLSearchParams(location.search), v = VINOS[q.get('producto')], f = q.get('formato');\nlocation.replace(v ? `vinos/${v}.html${f ? '?formato=' + encodeURIComponent(f) : ''}` : 'nuestros-vinos.html');\n</script></head><body><a href=\"nuestros-vinos.html\">Nuestros vinos</a></body></html>\n")
seo.mapa(S,U,[x for x in seo.PAGINAS if not seo.PAGINAS[x].get('oculta')]+[f'vinos/{p["slug"]}.html' for p in VINOS]);print("sitemap.xml y robots.txt")
# --- Inglés e italiano: las mismas páginas, con los textos de fuente/textos.txt
import idiomas;idiomas.todas(S,U,list(seo.PAGINAS)+[f'vinos/{p["slug"]}.html' for p in VINOS],VINOS,em)
# --- Versión: el servidor permite que el navegador reutilice 10 minutos la página guardada. Cada página lleva su huella y, al abrirse, pregunta si hay otra más nueva; si la hay, se renueva sola (una vez, y nunca si la persona ya está usando la página)
import glob,html
PT=json.load(open(H+"/pregunta.json",encoding="utf-8"))
def pregunta(ruta): # los enlaces legales van al idioma en que se lee la pregunta
    sube="../"*ruta.count("/");d={}
    for l in ("es","en","it"):
        x=PT[l];nota=x["nota"]
        for m,f in (("t","terminos-y-condiciones.html"),("p","politica-de-privacidad.html")): nota=nota.replace(f"[{m}]",f'<a href="{sube}{idiomas.ruta_en(f,l)}">').replace(f"[/{m}]","</a>")
        d[l]=[x["titulo"],x["si"],x["no"],nota]
    e=d["en"]
    return f'''<div id="pregunta" lang="en" data-textos="{html.escape(json.dumps(d,ensure_ascii=False))}">
      <h2 id="acceso-t">{e[0]}</h2>
      <button class="accion" id="si"><span>{e[1]}</span></button>
      <button class="accion" id="no"><span>{e[2]}</span></button>
      <p class="lee" id="acceso-p">{e[3]}</p>
    </div>'''
def sella():
    n=0
    for r in glob.glob(S+"*.html")+[x for d in ("vinos","en","it") for x in glob.glob(S+d+"/**/*.html",recursive=True)]:
        t=open(r,encoding="utf-8").read()
        if "location.replace(v ?" in t: continue # vino.html solo redirige
        # la pregunta de edad sale en inglés en todas las páginas y lleva sus tres idiomas (ver pregPinta en plantilla.html)
        t,k_=re.subn(r'<div id="pregunta">.*?</div>',lambda m:pregunta(os.path.relpath(r,S).replace(os.sep,'/')),t,flags=re.S);assert k_==1,r
        h=hashlib.md5(t.encode("utf-8")).hexdigest()[:10];a='<meta charset="utf-8">';assert t.count(a)==1 and 'name="version"' not in t,r
        g=f'''{a}
<meta name="version" content="{h}">
<script>/^http/.test(location.protocol)&&fetch(location.href,{{cache:'no-cache'}}).then(r=>r.ok?r.text():'').then(t=>{{const n=(t.match(/name="version" content="(\\w+)"/)||[])[1];if(!n||n==='{h}'||performance.now()>6000)return;try{{if(sessionStorage.getItem('version')===location.pathname+n)return;sessionStorage.setItem('version',location.pathname+n)}}catch(e){{return}}location.reload()}}).catch(()=>{{}})</script>'''
        open(r,"w",encoding="utf-8").write(t.replace(a,g));n+=1
    print("versión sellada en",n,"páginas")
sella()
