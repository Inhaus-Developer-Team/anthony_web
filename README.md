# Anthony Vino Frizzante · Sitio web

Sitio estático. No necesita instalación: se publica la carpeta tal como está y la página de entrada es `index.html`.

| Página | Archivo |
|---|---|
| Inicio | `index.html` |
| Nuestros vinos | `nuestros-vinos.html` |
| Fichas de los 12 vinos | `vinos/mora.html`, `vinos/mora-bajo-en-azucar.html`, `vinos/fresa.html`, `vinos/frambuesa.html`, `vinos/sangria.html`, `vinos/durazno.html`, `vinos/manzana.html`, `vinos/blanco.html`, `vinos/rose.html`, `vinos/mango.html`, `vinos/fruit-punch.html`, `vinos/celebration.html` |
| Nuestro origen | `nuestro-origen.html` |
| Contacto | `contacto.html` |
| Documentos legales | `politica-de-privacidad.html`, `politica-de-cookies.html`, `terminos-y-condiciones.html` |

El sitio está en tres idiomas: español en la raíz, inglés en `en/` e italiano en `it/`. Cada idioma tiene las mismas páginas, con su propio nombre (por ejemplo `en/our-wines.html` e `it/i-nostri-vini.html`). El botón ES / EN / IT lleva a la misma página en el otro idioma.

Todas las páginas comparten los archivos de `medios/`, así que las carpetas deben publicarse juntas.

`vino.html?producto=mora&formato=lata-250` también funciona: lleva a la ficha correspondiente.

## Editar un vino

Todos los datos de los vinos están en un solo archivo, `fuente/productos.json`. Lo usan Nuestros vinos, las fichas y Contacto. Después de cambiarlo:

```
pip install pillow
python3 fuente/construir.py
```

- `presentaciones`: con `"ok": false` la presentación no se muestra. Con `"imagen": null` se muestra y conserva la foto de referencia.
- `cata`, `servicio`: con `null`, su contenido no aparece y la página no deja huecos.
- `sitio`: dirección pública del sitio (por ejemplo `https://dominio.com`). Hace falta para que la imagen aparezca al compartir un enlace en redes.

## Traducciones

Los textos en inglés e italiano están en `fuente/textos.txt`, uno por línea: `español || inglés || italiano`. Para corregir una traducción, cambia su parte de la línea y ejecuta `python3 fuente/construir.py`.

El español manda: si cambia un texto en español, hay que cambiar también la primera parte de su línea. Si falta una traducción, el generador se detiene y dice cuál es. Los nombres de los vinos no se traducen: son los de la etiqueta.

## Datos de la empresa, redes y textos legales

Los datos de la empresa y las direcciones de las redes están en `fuente/legal/empresa.json`; los textos, en los otros archivos de `fuente/legal/`. Un dato vacío no aparece en la página. Una red sin dirección muestra su icono y avisa que el perfil está pendiente. Los documentos legales no se ofrecen a los buscadores hasta que estén todos los datos y `revisado` sea `true`. Después de cambiarlos, ejecuta `python3 fuente/construir.py`.

## Originales

`Assets/` guarda los originales de botellas, latas, fotografías, iconos y logotipo. La web no los carga: usa las versiones optimizadas de `medios/` y `fuente/`.

## SEO

Los títulos, descripciones, imágenes para compartir y datos estructurados salen de `fuente/seo.py` (páginas) y `fuente/productos.json` (fichas). Al construir se generan también `sitemap.xml` y `robots.txt`.

Si cambia el dominio, basta con actualizar `sitio` en `fuente/productos.json` y volver a construir.

## Qué hay en `fuente/`

- `plantilla.html`: Inicio, cabecera, menú, acceso y pie
- `vinos.html`: Nuestros vinos
- `fichas/`: plantilla, estilos y comportamiento de las 12 fichas, y la transición desde la colección
- `origen.html`: Nuestro origen
- `contacto.html`: Contacto (conexión del formulario en `CONFIG.formulario`)
- `textos.txt` e `idiomas.py`: traducciones y generador de `en/` e `it/`
- `seo.py`: metadatos, datos estructurados, enlaces y mapa del sitio
- `recursos_fotos.py`: prepara las fotos de Home, menú, acceso y Nuestros vinos desde `Assets/Fotografía/`
- `recursos_fichas.py`: prepara las imágenes de `medios/vinos/` desde los originales de `Assets/`
- `marca/`: logotipos y tipografías

No edites a mano las páginas de la raíz, `vinos/`, `en/`, `it/` ni `medios/sitio/`: se sobrescriben al regenerar.
