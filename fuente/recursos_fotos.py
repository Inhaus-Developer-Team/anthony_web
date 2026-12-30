# Fotos de Home, menú, acceso y Nuestros vinos, hechas desde Assets/Fotografía. Uso: python3 fuente/recursos_fotos.py y después construir.py (necesita Pillow)
import os,random,sys
from PIL import Image,ImageChops,ImageDraw,ImageEnhance,ImageFilter
H=os.path.dirname(os.path.abspath(__file__));P="anthony-vino-frizzante-";Z=Image.LANCZOS;G=ImageFilter.GaussianBlur
F=(os.environ.get("ANTHONY") or H+"/..")+"/Assets/Fotografía/";O=os.environ.get("SALIDA") or H+"/recursos/";OV=os.environ.get("SALIDA") or H+"/recursos-vinos/"
def abre(n):
    p=F+P+n+".webp";return Image.open(p if os.path.exists(p) else F+"secundaria/"+P+n+".webp").convert("RGB")
def guarda(i,n,q=84,d=O): i.save(d+n,quality=q,**({"optimize":True,"progressive":True} if n.endswith("jpg") else {"method":6}))
paso=lambda t:(lambda u:u*u*(3-2*u))(max(0,min(1,t)))
def foto(n,sale,caja=None,w=1080,q=84):
    a=abre(n);a=a.crop(caja) if caja else a;guarda(a.resize((w,round(a.height*w/a.width)),Z) if a.width>w else a,sale,q)
S=1400;T=int(S*.70)
def lino(rgb,h):
    n=Image.effect_noise((S,h),60);v=n.resize((S,max(1,h//40))).resize((S,h));z=n.resize((S//40,h)).resize((S,h));t=ImageChops.add(v.filter(G(.6)),z.filter(G(.6)),2)
    b=Image.new("RGB",(S,h),rgb);return Image.blend(b,ImageChops.multiply(b,ImageChops.add(Image.merge("RGB",[t]*3),Image.new("RGB",(S,h),(127,)*3))),.55)
def escena(n,caja,blur,sale,tinte,fuerza,mesa,sat=1,bri=1,luz=(255,226,180)): # la foto, desenfocada, detrás de un mantel donde se apoya el producto
    f=abre(n).crop(caja);k=max(S/f.width,T/f.height)*1.02;f=f.resize((round(f.width*k),round(f.height*k)),Z);x=(f.width-S)//2;y=f.height-T;f=f.crop((x,y,x+S,y+T)).filter(G(blur))
    f=Image.blend(ImageEnhance.Brightness(ImageEnhance.Color(f).enhance(sat)).enhance(bri),Image.new("RGB",(S,T),tinte),fuerza);im=Image.new("RGB",(S,S));im.paste(f,(0,0));l=lino(mesa,S-T)
    r=f.transpose(Image.FLIP_TOP_BOTTOM).crop((0,0,S,S-T)).filter(G(60));l=Image.composite(r,l,Image.linear_gradient("L").rotate(180).resize((S,S-T)).point(lambda v:int(v*.42)));im.paste(l,(0,T))
    im.paste(im.crop((0,T-14,S,T+14)).filter(G(5)),(0,T-14));m=Image.new("L",(S,S),0);ImageDraw.Draw(m).polygon([(-200,120),(700,T-40),(1250,S),(200,S),(-200,T)],fill=80)
    im=Image.composite(Image.new("RGB",(S,S),luz),im,m.filter(G(120)));m=Image.linear_gradient("L").rotate(90,expand=True).resize((S,S)).point(lambda v:int(v*.32))
    guarda(Image.composite(ImageChops.multiply(im,Image.new("RGB",(S,S),(120,105,130))),im,m),sale,82)
def primer(n,caja,sale,w,blur): # detalle muy cercano, fuera de foco
    f=abre(n).crop(caja);f=f.resize((w,round(f.height*w/f.width)),Z).filter(G(blur));m=Image.new("L",f.size,0);ImageDraw.Draw(m).ellipse((w*.16,f.height*.16,w*.84,f.height*.84),fill=255);f.putalpha(m.filter(G(w*.075)));guarda(f,sale,80)
def cierre(): # la terraza con amigas; el archivo viene apagado (su blanco es gris), así que solo se le devuelve la luz
    a=abre("reunion-amigas-terraza-botellas").point(lambda v:min(255,round(v*1.3)));guarda(a.crop((875,0,1905,1280)),"cierre-terraza.jpg",88);guarda(a,"cierre-terraza-toda.jpg",84)
def mesa(): # la foto completa: a la derecha se ve la mesa servida; abajo se oscurece apenas para el texto
    L=abre("amigas-brindis-sofa-terraza").crop((60,110,1920,1137)).resize((1920,1060),Z);m=Image.new("L",(192,106));m.putdata([int(225*paso((x/192-.36)/.3)*paso((y/106-.28)/.34)) for y in range(106) for x in range(192)])
    guarda(Image.composite(Image.new("RGB",L.size,(24,22,16)),L,m.resize(L.size,Image.BICUBIC)),"mesa-ancha.jpg",86,OV)
def lago(): # pregunta de edad: la foto completa; a la izquierda, bajo el texto, el paisaje se prolonga con su propio reflejo
    a=abre("amigas-picnic-reflejo-lago");W,H_=a.size;x=440
    b=Image.new("RGB",(W+x,H_));b.paste(a.crop((0,0,x,H_)).transpose(Image.FLIP_LEFT_RIGHT),(0,0));b.paste(a,(x,0));guarda(b,"acceso-lago.jpg",80)
def sociales(): # 1200 × 630, para WhatsApp y redes
    D=os.environ.get("SALIDA") or H+"/../medios/social/"
    def u(n,a): k=max(1200/a.width,630/a.height);a=a.resize((round(a.width*k),round(a.height*k)),Z);x=(a.width-1200)//2;guarda(a.crop((x,0,x+1200,630)),n+".jpg",86,D)
    a=abre("botellas-mesa-tabla-quesos");u("inicio",a.crop((0,560,1281,1233)));u("nuestros-vinos",abre("latas-picnic-frutas").crop((0,225,1920,1233)));u("contacto",abre("amigas-brindis-sofa-terraza").crop((0,130,1920,1138)))
    u("nuestro-origen",Image.open(H+"/recursos-origen/vinedo-h.jpg").convert("RGB"))
def carrusel(): # Nuestro origen, «Entre viñas de Emilia-Romaña»: las fotos numeradas de su carpeta, enteras para pantallas anchas (-h) y recortadas para las verticales (-v, c es el centro del recorte)
    D=F+"carrusel nuestro origen/";S_=H+"/recursos-origen/"
    for n,sale,c in (("1. emilia romagna","vinedos-colinas-emilia-romana-italia",.42),("2. viñedo","hileras-de-vides-vinedo-anthony-italia",.47),("3. recogiendo uvas","vendimia-a-mano-uva-negra-italia",.597),("4. uvas","racimos-de-uva-negra-en-la-vid",.42),("5. uvas en caja","uvas-recien-cosechadas-caja-de-madera",.52),("6. producto","anthony-mora-vino-frizzante-en-el-vinedo",.508)):
        a=Image.open(D+n+".png").convert("RGB");w,h=a.size;v=round(h*9/16);x=round(w*c-v/2)
        guarda(a.resize((2560,round(h*2560/w)),Z),sale+"-h.webp",80,S_);guarda(a.crop((x,0,x+v,h)),sale+"-v.webp",84,S_)
if __name__=="__main__":
    random.seed(4)
    lago();foto("tres-botellas-tabla-picada","menu-vinos.jpg",(0,260,1281,1920),1000);foto("dj-amigas-copas-vertical","menu-inicio.jpg",None,1000);foto("amigas-conversando-copas-bar","menu-contacto.jpg",None,1000)
    escena("botellas-mesa-tabla-quesos",(0,500,1281,1400),9,"escena-sobremesa.jpg",(150,120,160),.12,(226,217,226),.95,1.08)
    escena("picnic-lago-atardecer-amigas",(0,0,1920,1280),8,"escena-picnic.jpg",(214,120,90),.06,(240,222,200),1.05,1.1)
    escena("amigas-dj-musica-terraza",(0,0,1920,1281),3,"escena-brindis.jpg",(162,185,199),.42,(205,217,225),.55,1.02,(255,232,196))
    primer("botella-mora-750ml-mano",(410,700,710,940),"primer-sobremesa.webp",600,10);primer("latas-picnic-frutas",(40,560,400,960),"primer-picnic.webp",600,9);primer("amigas-brindis-sofa-terraza",(1660,190,1920,380),"primer-brindis.webp",700,9)
    cierre();mesa();sociales();carrusel()
