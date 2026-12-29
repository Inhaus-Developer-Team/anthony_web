# Inglés e italiano. Parte de las páginas en español ya terminadas y de fuente/textos.txt; escribe en/ e it/. Lo usa construir.py
# Si un texto en español no tiene traducción, la construcción se detiene y dice cuál es
import hashlib,json,os,re
from html import escape,unescape
H=os.path.dirname(os.path.abspath(__file__))
IDIOMAS={"es":("Español","es_LA"),"en":("English","en_US"),"it":("Italiano","it_IT")}
ARCHIVOS={ # nombre de cada página en cada idioma; las fichas conservan el nombre del vino
 "index.html":("index.html","index.html"),
 "nuestros-vinos.html":("our-wines.html","i-nostri-vini.html"),
 "nuestro-origen.html":("our-origin.html","le-nostre-origini.html"),
 "contacto.html":("contact.html","contatti.html"),
 "politica-de-privacidad.html":("privacy-policy.html","informativa-privacy.html"),
 "politica-de-cookies.html":("cookie-policy.html","informativa-cookie.html"),
 "terminos-y-condiciones.html":("terms-and-conditions.html","termini-e-condizioni.html")}
CARPETA={"en":"wines/","it":"vini/"}
def dentro(ruta,l): # ruta de la página dentro de la carpeta de su idioma
    if l=="es": return ruta
    return CARPETA[l]+ruta[6:] if ruta.startswith("vinos/") else ARCHIVOS[ruta][0 if l=="en" else 1]
def ruta_en(ruta,l): return dentro(ruta,l) if l=="es" else l+"/"+dentro(ruta,l)
def publica(u,ruta,l): r=ruta_en(ruta,l);return u+(r[:-10] if r.endswith("index.html") else r)
def alternas(u,ruta,l="es"): # las otras versiones de la misma página: para los buscadores (href) y para el botón de idioma (data-ir)
    sube="../"*ruta_en(ruta,l).count("/")
    return "".join(f'<link rel="alternate" hreflang="{x}" href="{publica(u,ruta,x)}" data-ir="{sube}{ruta_en(ruta,x)}">' for x in IDIOMAS)+f'<link rel="alternate" hreflang="x-default" href="{publica(u,ruta,"es")}">'
def og(l="es"): return f'<meta property="og:locale" content="{IDIOMAS[l][1]}">'+"".join(f'<meta property="og:locale:alternate" content="{v[1]}">' for k,v in IDIOMAS.items() if k!=l)

plano=lambda s:re.sub(r"\s+"," ",s).strip()
TEXTOS={"en":{},"it":{}}
for n,x in enumerate(open(H+"/textos.txt",encoding="utf-8"),1):
    x=x.strip()
    if not x or x.startswith("#"): continue
    p=x.split(" || ");assert len(p)==3 and all(p) and not re.search("[\"'<>]"," ".join(p[1:])),f"textos.txt, línea {n}: {x[:80]}"
    for l,v in (("en",p[1]),("it",p[2])): assert TEXTOS[l].setdefault(plano(p[0]),v)==v,f"textos.txt, línea {n}: repetida"
# Frases que cambian según el vino: patrón en español y cómo se dice en cada idioma
ENV={"en":{"botella":"bottle","lata":"can"},"it":{"botella":"bottiglia","lata":"lattina"}}
def cifra(s,l): return s if l=="it" else s.replace(".",";").replace(",",".").replace(";",",")
A=r"(Anthony [^.|]+?)"
def presenta(s,l): # «En botella de 750 y 1.500 ml y en lata de 250 ml.»
    o=[]
    for f,m in re.findall(r"(botella|lata) de ([\d.,]+(?: y [\d.,]+)?) ml",s):
        m=cifra(m,l).replace(" y "," and " if l=="en" else " e ");o.append(f"{m} ml {ENV[l][f]}s" if l=="en" else f"in {ENV[l][f]} da {m} ml")
    return ("In "+" and ".join(o) if l=="en" else "I"+" e ".join(o)[1:])+"."
def patrones(s,l):
    en=l=="en";e=ENV[l];c=lambda x:cifra(x,l);G=lambda x:x[0].upper()+x[1:]
    for r,f in (
     (r"(Botella|Lata) ([\d.,]+) ml de "+A,lambda m:f"{c(m[2])} ml {e[m[1].lower()]} of {m[3]}" if en else f"{G(e[m[1].lower()])} da {m[2]} ml di {m[3]}"),
     (r"(Botella|Lata) ([\d.,]+) ml",lambda m:f"{c(m[2])} ml {e[m[1].lower()]}" if en else f"{G(e[m[1].lower()])} da {m[2]} ml"),
     (r"(Botella|Lata) de "+A,lambda m:f"{G(e[m[1].lower()])} {'of' if en else 'di'} {m[2]}"),
     (A+r" de ([\d.,]+) ml",lambda m:f"{m[1]}, {c(m[2])} ml" if en else f"{m[1]} da {m[2]} ml"),
     (r"Detalle de la etiqueta de "+A,lambda m:("Label detail of " if en else "Dettaglio dell’etichetta di ")+m[1]),
     (r"Fotografías de "+A,lambda m:("Photographs of " if en else "Fotografie di ")+m[1]),
     (r"Plano detalle de "+A+r" en (botella|lata) de ([\d.,]+) ml",lambda m:f"Close-up of {m[1]} in a {c(m[3])} ml {e[m[2]]}" if en else f"Primo piano di {m[1]} in {e[m[2]]} da {m[3]} ml"),
     (r"Ver "+A,lambda m:("View " if en else "Scopri ")+m[1]),
     (A+r" \| Vino frizzante en (botella|lata)( y lata)?",lambda m:f"{m[1]} | Frizzante wine in {e[m[2]]}s{' and cans' if m[3] else ''}" if en else f"{m[1]} | Vino frizzante in {e[m[2]]}{' e lattina' if m[3] else ''}"),
     (A+r" \| Botellas de ([\d.,]+) y ([\d.,]+) ml",lambda m:f"{m[1]} | {c(m[2])} and {c(m[3])} ml bottles" if en else f"{m[1]} | Bottiglie da {m[2]} e {m[3]} ml"),
     (r"(\d+) % vol\.",lambda m:m[1]+"% vol."),(r"Alc\. (\d+) % \(vol\.\)",lambda m:f"Alc. {m[1]}% (vol.)"),
     (r"([\d.,]+)( ml)?",lambda m:c(m[1])+(m[2] or ""))):
        m=re.fullmatch(r,s)
        if m: return f(m)
    m=re.fullmatch(r"(\. )?(.+?\.)( \d+ % vol\.)? (En (?:botella|lata) de .+ ml\.)",s)
    if m and m[2] in TEXTOS[l]: return (m[1] or "")+TEXTOS[l][m[2]]+(m[3] or "").replace(" %","%")+" "+presenta(m[4],l)
IGUAL=re.compile(r"(Anthony|Vino Frizzante|Frizzante|Anthony Vino Frizzante|Anthony Frizzante|Celebration|Instagram|Facebook|Antonio|Maccieri|Antonio Maccieri|Dolce far|niente|@@ALTERNAS@@|Fruit|Punch|light|ml|°C|\d+–\d+|\W*)")
# Paneles de prueba internos: el visitante nunca los ve
INTERNOS={"Cargar varios archivos","Elige qué responderá el próximo envío. No sale ningún dato de esta página.","Panel de ensayo","Previsualizar destinos sin página","Prueba interna del formulario","Repetir la pregunta de acceso","Se asignan por su nombre."}
class Pagina:
    def __init__(s,l,ruta,nombres): s.l,s.ruta,s.nombres,s.faltan=l,ruta,nombres,set()
    def t(s,x,exige=True): # un texto suelto, con sus espacios de los extremos
        p=plano(x)
        if not p or not re.search(r"[^\W\d_]|\d[.,]\d",p): return x
        r=PROPIOS.get((s.ruta,p),{}).get(s.l) or TEXTOS[s.l].get(p) or patrones(p,s.l)
        if r is None:
            if exige and p not in INTERNOS and not IGUAL.fullmatch(p) and p.replace("Anthony ","",1) not in s.nombres: s.faltan.add(p)
            return x
        assert "[" not in r,(s.ruta,p);return re.match(r"\s*",x)[0]+r+re.search(r"\s*$",x)[0]
    def html(s,h):
        for r,v in CON_MARCAS[s.l]: # párrafos con negrita, cursiva o enlaces: las marcas se recolocan en su sitio
            def f(m):
                T=re.findall(r"<[^/][^>]*>",m[0]);C=re.findall(r"</[^>]+>",m[0]);assert len(T)==len(C)==v.count("["),(s.ruta,m[0][:90])
                it=iter(zip(T,C));return re.sub(r"\[(.+?)\]",lambda q:(lambda a:a[0]+q[1]+a[1])(next(it)),v)
            h=r.sub(f,h)
        hechos=set(x for r,v in CON_MARCAS[s.l] for x in map(plano,re.split(r"[\[\]]",v)))
        h=re.sub(r"(?<=>)([^<>]+)(?=<)",lambda m:m[0] if plano(unescape(m[0])) in hechos else escape(s.t(unescape(m[0])),quote=False),h)
        return re.sub(r'(?<= )(alt|aria-label|data-alt|title|placeholder|content)="([^"]*)"',lambda m:f'{m[1]}="{escape(s.t(unescape(m[2]),m[1]!="content"))}"',h)
    def js(s,j):
        l=s.l;en=l=="en";j=j.replace("750\\u00a0ml","750 ml")
        # entre comillas, una sola palabra en minúscula suele ser un identificador ('sobremesa', 'vinos'): solo se traduce dentro de un título
        j=TODAS.sub(lambda m:m[0] if m[1]!=">" and re.fullmatch(r"\w+",m[2]) and m[2].islower() else m[1]+TEXTOS[l][m[2]]+m[3]+m[4],j)
        j=j.replace("'sobremesa'], texto:","'"+TEXTOS[l]["sobremesa"]+"'], texto:")
        j=re.sub(r"(')((?:Botella|Lata) de Anthony [^'$]+|Anthony [^'$]+ de [\d,]+ ml)(')",lambda m:m[1]+s.t(m[2])+m[3],j)
        for a,b in JS[l]: j=j.replace(a,b)
        return j.replace("750 ml.'","750\\u00a0ml.'")
CON_MARCAS={l:[] for l in TEXTOS}
for l,D in TEXTOS.items():
    for k,v in D.items():
        if "[" in v: CON_MARCAS[l].append((re.compile(r"(?:<(?:b|a|em)\b[^>]*>)?"+r"(?:</?(?:b|a|em)\b[^>]*>)?".join(re.escape(escape(c,quote=False)) for c in k)+r"(?:</(?:b|a|em)>)?"),v))
TODAS=re.compile(r"(['\">])("+"|".join(re.escape(k) for k in sorted(TEXTOS["en"],key=len,reverse=True) if "[" not in TEXTOS["en"][k])+r")( ?)(['\"<])")
FALTAN=set()
PROPIOS={("vinos/frambuesa.html","La mesa"):{"en":"The Friday"},("vinos/frambuesa.html","de los viernes"):{"en":"table"}} # donde la frase partida pide otro orden
JS={ # frases que el navegador arma con datos
 "en":[("`Botella de Anthony ","`Bottle of Anthony "),("`Lata de Anthony ","`Can of Anthony "),("${p.nombre} de 187,5 ml`","${p.nombre}, 187.5 ml`"),('"Ver Anthony ','"View Anthony '),("${p.alcohol} % vol.","${p.alcohol}% vol."),("es-CO","en-US"),
  ("`Foto ${n + 1} de ${N}","`Photo ${n + 1} of ${N}"),("'1 vino'","'1 wine'"),(" vinos`"," wines`"),("` en ${textoF(f)}`","`, ${textoF(f)}`"),("`${m[1]} de ${Number(m[2].replace('-', '.')).toLocaleString('en-US', { useGrouping: 'always' })} ml`","`${Number(m[2].replace('-', '.')).toLocaleString('en-US')} ml ${{ botella: 'bottle', lata: 'can' }[m[1]]}`")],
 "it":[("`Botella de Anthony ","`Bottiglia di Anthony "),("`Lata de Anthony ","`Lattina di Anthony "),("${p.nombre} de 187,5 ml`","${p.nombre} da 187,5 ml`"),('"Ver Anthony ','"Scopri Anthony '),("${p.alcohol} % vol.","${p.alcohol}% vol."),("es-CO","it-IT"),
  ("`Foto ${n + 1} de ${N}","`Foto ${n + 1} di ${N}"),("'1 vino'","'1 vino'"),(" vinos`"," vini`"),("` en ${textoF(f)}`","`, ${textoF(f)}`"),("`${m[1]} de ${","`${{ botella: 'bottiglia', lata: 'lattina' }[m[1]]} da ${")]}
def enlaza(t,l): # direcciones propias del idioma; medios/ se comparte
    t=re.sub(r"(?<!medios/)\bvinos/(?=[\w${}.-]+\.html)",CARPETA[l],t)
    for a in ARCHIVOS: t=re.sub(r"(?<![\w-])"+re.escape(a),dentro(a,l),t)
    return re.sub(r"(?<=[\"'(])((?:\.\./)?)(?=medios/|favicon\.ico)",r"../\1",t)
def traduce(S,U,ruta,h,l,nombres,em,ver=""):
    P=Pagina(l,ruta,nombres);h=h.replace('<html lang="es">',f'<html lang="{l}">',1)
    h=re.sub(r'<meta name="claude:search"[^>]*>\n?',"",h);h=re.sub(r'<link rel="alternate"[^\n]*',"@@ALTERNAS@@",h);assert h.count("@@ALTERNAS@@")==1,ruta
    h=re.sub(r'<meta property="og:locale.*?(?=<meta property="og:url")',og(l),h);R={}
    def guarda(x): R[len(R)]=x;return f"<!--@{len(R)-1}@-->"
    def ld(o,k=""):
        if isinstance(o,dict): return {a:(b if o.get("@type")=="Organization" else ld(b,a)) for a,b in o.items()}
        if isinstance(o,list): return [ld(x,k) for x in o]
        if not isinstance(o,str) or k in("@type","@context"): return o
        if k=="inLanguage": return l
        if o.startswith(U):
            if o.startswith(U+"medios/") or o==U+"#marca": return o
            a,_,b=o[len(U):].partition("#");return publica(U,a or "index.html",l)+("#"+b if b else "")
        return P.t(o)
    def parte(m):
        a,c,z=m[1],m[2],m[3]
        if a.startswith("<style"): return guarda(enlaza(a+c+z,l))
        if "ld+json" in a: return guarda(a+json.dumps(ld(json.loads(c)),ensure_ascii=False,separators=(",",":")).replace("</","<\\/")+z)
        if "application/json" in a:
            def w(o): return {k:(P.t(v) if k=="texto" else w(v)) for k,v in o.items()} if isinstance(o,dict) else [w(x) for x in o] if isinstance(o,list) else o
            return guarda(a+json.dumps(w(json.loads(c.replace("<\\/","</"))),ensure_ascii=False,separators=(",",":")).replace("</","<\\/")+z)
        if "GreenSock" in c: return guarda(m[0])
        return guarda(enlaza(a,l)+enlaza(P.js(c),l)+z)
    h=re.sub(r"(<(?:script|style)\b[^>]*>)(.*?)(</(?:script|style)>)",parte,h,flags=re.S)
    h=enlaza(h,l);h=re.sub(re.escape(U)+r"((?!medios/)[^\"#<]*)",lambda m:U+l+"/"+m[1],h) # canónica y og:url: los nombres ya están cambiados
    h=P.html(h)
    if ruta.startswith("vinos/"): # el título del momento se mide de nuevo; el comportamiento de la ficha, en su idioma
        i=h.find('id="momento"')
        if i>0: q=re.findall(r'<span class="lin"><i>(.*?)</i>',h[i:h.index("</h3>",i)]);h=re.sub(r"--em3:[\d.]+",f"--em3:{em([unescape(x) for x in q])}",h)
    h=re.sub(r"<!--@(\d+)@-->",lambda m:R[int(m[1])],h)
    if ver: h=re.sub(r"ficha\.js\?v=\w+",f"ficha-{l}.js?v={ver}",h);h=re.sub(r"ficha\.css\?v=\w+",lambda m:m[0],h)
    h=h.replace("@@ALTERNAS@@",alternas(U,ruta,l));FALTAN.update(P.faltan)
    f=S+ruta_en(ruta,l);os.makedirs(os.path.dirname(f),exist_ok=True);open(f,"w",encoding="utf-8").write(h)
def todas(S,U,rutas,vinos,em):
    N={p["nombre"] for p in vinos}|{x for p in vinos for x in p["titulo"]};es=open(S+"medios/sitio/ficha.js",encoding="utf-8").read()
    FALTAN.clear()
    for l in TEXTOS:
        j=enlaza(Pagina(l,"ficha.js",N).js(es),l)
        open(S+f"medios/sitio/ficha-{l}.js","w",encoding="utf-8").write(j);v=hashlib.md5(j.encode()).hexdigest()[:8]
        for r in rutas: traduce(S,U,r,open(S+r,encoding="utf-8").read(),l,N,em,v if r.startswith("vinos/") else "")
        print(l+"/",len(rutas),"páginas")
    assert not FALTAN,"Textos en español sin traducción en fuente/textos.txt:\n  "+"\n  ".join(sorted(FALTAN))
