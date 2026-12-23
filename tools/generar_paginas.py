#!/usr/bin/env python3
"""Genera la web multipágina de BRAVA a partir de la página única.

Por qué existe: las 24 fichas de protocolo salen de
assets/docs/02-CATALOGO.json, no se escriben a mano. Si el catálogo cambia,
se vuelve a ejecutar esto y las páginas quedan al día. Lo mismo con el menú
y el pie, que se componen una vez y se reparten idénticos.

    python3 tools/generar_paginas.py

Las rutas internas son absolutas desde la raíz (/assets/…, /fiber/…) para
que el mismo marcado sirva a cualquier profundidad de carpeta.
"""
import codecs, json, os, re, shutil, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTE = os.path.join(RAIZ, "_plantilla", "pagina-unica.html")
CATALOGO = os.path.join(RAIZ, "assets", "docs", "02-CATALOGO.json")
# La marca que rompe la caché del navegador. ANTES era un texto fijo escrito a
# mano, y ahí estaba el problema: styles.css y main.js cambiaban, la marca no, y
# cualquier navegador que ya los tuviera guardados seguía sirviendo los viejos.
# O sea que los cambios se publicaban pero no se veían.
# Ahora sale del contenido de cada archivo: si el archivo cambia, la marca
# cambia sola, y si no cambia, se respeta la caché.
def sello(ruta):
    import hashlib
    try:
        return hashlib.sha1(open(ruta, "rb").read()).hexdigest()[:10]
    except IOError:
        return "0"


VERSION_CSS = sello(os.path.join(RAIZ, "styles.css"))
VERSION_JS = sello(os.path.join(RAIZ, "main.js"))

# La dirección del estudio y su enlace a Google Maps. Va como constante y se
# sustituye al final: la URL lleva %23 y %20, y las plantillas de este archivo
# se arman con el operador %, así que incrustarla dentro reventaría el formateo.
MAPS = "https://www.google.com/maps/search/?api=1&amp;query=Calle%20134A%20%23%2055A-20%2C%20local%205%2C%20Colina%20Campestre%2C%20Bogot%C3%A1%2C%20Colombia"

# ══════════════════════════════════════════════════════════════════════════
#  LAS CINCO CATEGORÍAS
#  Los servicios se agrupan por lo que busca la clienta, no por las familias
#  internas de la marca. Cada categoría se corresponde exactamente con un grupo
#  del catálogo —mismo contenido y mismo orden—, así que los protocolos
#  siguen siendo los mismos y no queda ninguno suelto.
#  BRAVA FIBER y BRAVA SCALP siguen existiendo como concepto de marca dentro de
#  las páginas (campo "marca"), pero ya no son la forma de navegar.
# ══════════════════════════════════════════════════════════════════════════
CATEGORIAS = [
    # La dirección sigue siendo /servicios/alisados/: cambiarla rompería los
    # enlaces que ya circulan y lo que Google tenga guardado. Lo que cambia es
    # el nombre que se ve.
    dict(slug="alisados", seo_cat="Alineación molecular", familia="fiber-alineacion", marca="BRAVA FIBER",
         nombre="Alineación Molecular", corto="Alineación Molecular",
         buscado="Alineación sin formol", eje="fiber",
         titular="Alineación Molecular.<br><em>Sin sacrificar la salud de tu cabello.</em>",
         bajada="Alineación molecular sin formol, en Colina Campestre, Bogotá. "
                "@@P_ALIN@@ sistemas distintos: cuál te toca depende de la "
                "condición de tu fibra.",
         titulo="Alineación molecular sin formol en Bogotá · BRAVA Hair Lab",
         desc="Alineación molecular sin formol en BRAVA Hair Lab, Bogotá: @@N_ALIN@@ "
              "sistemas (Balance, Smooth y Reset) para un liso real sin sacrificar la "
              "salud de la fibra.",
         ratio="4:5", unidad="sistemas"),
    dict(slug="reposicion-aminoacidos", seo_cat="Reposición de aminoácidos", familia="fiber-aminoacidos",
         marca="BRAVA FIBER",
         nombre="Reposición de Aminoácidos", corto="Reposición de Aminoácidos",
         buscado="Frizz sin alisar", eje="fiber",
         titular="Reposición de aminoácidos.<br><em>Suavidad sin perder tu onda.</em>",
         bajada="Terapia hidrolipídica y de reposición proteica, en Colina Campestre, "
                "Bogotá. Devuelve materia a la fibra y suaviza la onda sin alterar su "
                "estructura interna.",
         titulo="Reposición de aminoácidos capilar en Bogotá · BRAVA Hair Lab",
         desc="Vita Flow, la reposición de aminoácidos de BRAVA Hair Lab en Bogotá: "
              "suavidad y control del frizz sin alisar ni perder el movimiento natural.",
         ratio="4:5"),
    dict(slug="bravatox", seo_cat="Botox capilar", familia="fiber-bravatox", marca="BRAVA FIBER",
         nombre="BRAVATOX", corto="BRAVATOX",
         buscado="Botox capilar", eje="fiber",
         titular="BRAVATOX.<br><em>Un auténtico botox capilar.</em>",
         bajada="Terapia profesional de rejuvenecimiento, relleno estructural y control "
                "antifrizz, en Colina Campestre, Bogotá. Dos modalidades, según tu tipo "
                "de cabello.",
         titulo="Bravatox, botox capilar en Bogotá · BRAVA Hair Lab",
         desc="Bravatox, el botox capilar de BRAVA Hair Lab en Bogotá: relleno, grosor "
              "y control del frizz para lisos, ondas, crespos y rizados.",
         ratio="4:5"),
    dict(slug="tratamientos", seo_cat="Tratamientos y reparación", familia="fiber-ritual", marca="BRAVA FIBER",
         nombre="The Ritual Menu", corto="The Ritual Menu",
         buscado="Tratamientos capilares", eje="fiber",
         titular="Tratamientos y reparación.<br><em>The Ritual Menu.</em>",
         bajada="Tratamientos de reparación e hidratación de la fibra, en Colina "
                "Campestre, Bogotá. @@P_RIT@@ rituales para devolverle a la hebra lo que "
                "el desgaste le quitó.",
         titulo="The Ritual Menu: reparación capilar en Bogotá · BRAVA Hair Lab",
         desc="Los @@N_RIT@@ rituales de tratamiento y reparación capilar de BRAVA Hair Lab, "
              "en Bogotá. Hidratación, nutrición, brillo y fuerza para la fibra.",
         ratio="1:1"),
    dict(slug="head-spa", seo_cat="Protocolos en cabina", familia="scalp-experiencia", marca="BRAVA SCALP",
         nombre="Protocolos en cabina", corto="Protocolos en cabina",
         buscado="Spa capilar", eje="scalp",
         titular="Protocolos en cabina.<br><em>In my self scalp era.</em>",
         bajada="Head spa y prevención de la caída leve, en Colina Campestre, Bogotá. "
                "Dos protocolos completos para el cuero cabelludo, cosméticos y no "
                "médicos.",
         titulo="Head spa y protocolos en cabina en Bogotá · BRAVA Hair Lab",
         desc="Los @@N_SPA@@ protocolos en cabina de BRAVA Hair Lab, en Bogotá: "
              "(Re)Connect Head Spa y Root Awakening, para el cuero cabelludo.",
         ratio="3:2"),
    dict(slug="caida", seo_cat="Root Lounge", familia="scalp-rootlounge", marca="BRAVA SCALP",
         nombre="Root Lounge", corto="Root Lounge",
         buscado="Caída y fortalecimiento", eje="scalp",
         titular="Root Lounge.<br><em>Rooted in Care.</em>",
         bajada="Caída y fortalecimiento, en Colina Campestre, Bogotá. Bioestimulación "
                "cosmética del folículo, sin agujas y sin tiempo de recuperación.",
         titulo="Root Lounge: caída del cabello en Bogotá · BRAVA Hair Lab",
         desc="Los @@N_CAIDA@@ protocolos de BRAVA Hair Lab para caída y fortalecimiento, en "
              "Bogotá: BioStim, BioLED, CryoBalance y Deep Care. Cosmético, no médico.",
         ratio="4:5"),
    dict(slug="scalp-ons", seo_cat="Scalp-ons", familia="scalp-ons", marca="BRAVA SCALP",
         nombre="Scalp-ons", corto="Scalp-ons",
         buscado="Diagnóstico y add-ons", eje="scalp",
         titular="Scalp-ons.<br><em>Suman o van solos.</em>",
         bajada="Diagnóstico con IA, boosters y exfoliación del cuero cabelludo, en Colina "
                "Campestre, Bogotá. Como add-on de tu cita o como sesión independiente.",
         titulo="Diagnóstico capilar con IA y scalp-ons en Bogotá · BRAVA Hair Lab",
         desc="Los @@N_ONS@@ scalp-ons de BRAVA Hair Lab, en Bogotá: diagnóstico capilar "
              "con IA, boosters y Scrub Me. Como add-on o sesión independiente.",
         ratio="1:1"),
    dict(slug="complementarios", seo_cat="Lab Essentials", familia="addon", marca="",
         nombre="Lab Essentials", corto="Lab Essentials",
         buscado="Complementos", eje="fiber",
         titular="Lab Essentials.<br><em>Cuidado y styling.</em>",
         bajada="Servicios esenciales para mantener, potenciar o complementar tu "
                "rutina capilar.",
         titulo="Lab Essentials: brushing, oiling y puntas en Bogotá · BRAVA Hair Lab",
         desc="Los @@N_ADDON@@ complementarios de BRAVA Hair Lab, en Bogotá: oiling, corte "
              "de puntas, brushing, ondas y diagnóstico de la fibra. Se suman a "
              "cualquier protocolo.",
         ratio="1:1", unidad="complementarios"),
]
POR_FAMILIA = {c["familia"]: c for c in CATEGORIAS}
# El orden del libro: BRAVA FIBER completo (Lab Essentials incluido) y después
# BRAVA SCALP en sus tres grupos. Manda en la portada y en las páginas de eje.
ORDEN_LIBRO = ["alisados", "reposicion-aminoacidos", "bravatox", "tratamientos",
               "complementarios", "caida", "head-spa", "scalp-ons"]
CATEGORIAS.sort(key=lambda c: ORDEN_LIBRO.index(c["slug"]))
RUTA_CAT = {c["slug"]: "/servicios/%s/" % c["slug"] for c in CATEGORIAS}

# Tres protocolos se escriben en la dirección distinto de como se llaman en el
# JSON. El id del catálogo sigue mandando para identificarlos; esto solo cambia
# el trozo de la URL. Si algún día hay que volver atrás, se borra la entrada.
SLUG = {
    "reforce": "re-force",
    "reconnect": "re-connect",
    "split-ends": "puntas",
}


def slug(p):
    return SLUG.get(p["id"], p["id"])


def categoria(p):
    return POR_FAMILIA[p["familia"]]


def ruta_protocolo(p):
    # Los sistemas de alineación no tienen ficha: Daniela los quiere
    # nombrados al pie de la descripción general, no en pestañas sueltas. Su
    # "dirección" es su fila dentro de la página de la categoría.
    if p.get("sinFicha"):
        return "/servicios/%s/#%s" % (categoria(p)["slug"], slug(p))
    return "/servicios/%s/%s/" % (categoria(p)["slug"], slug(p))


# ─────────────────────────── troceado de la fuente ───────────────────────────
def trozos(html):
    """Devuelve las secciones de la página única, por su id."""
    out = {}
    for m in re.finditer(r'<section class="[^"]*" id="([a-z-]+)">', html):
        ini = m.start()
        fin = html.index("</section>", ini) + len("</section>")
        out[m.group(1)] = html[ini:fin]
    # piezas que no son <section>
    for clave, (a, b) in {
        "marquesina": ('<!-- Marquesina con los nombres', '</div>\n'),
        "pie": ('<footer class="pie">', '</footer>'),
        "wa": ('<a class="wa-flotante"', '</a>\n'),
        "contexto": ('<div class="contexto-fuente"', '\n  </div>'),
    }.items():
        i = html.find(a)
        if i == -1:
            continue
        j = html.index(b, i) + len(b)
        out[clave] = html[i:j].rstrip()
    return out


# ══════════════════════════════════════════════════════════════════════════
#  RUTAS RELATIVAS
#  Nada apunta a "/": el sitio tiene que funcionar igual en la raíz de un
#  dominio que dentro de una subcarpeta (GitHub Pages lo publica en
#  /brava-hair-lab/, y ahí "/styles.css" se sale del sitio y da 404).
#  Todo se escribe con el marcador @@BASE@@ delante, y escribe() lo sustituye
#  por los "../" que haga falta según lo hondo que esté cada página.
# ══════════════════════════════════════════════════════════════════════════
def enlace(r):
    """Una ruta del sitio ("/servicios/alisados/") a href relativo."""
    return "@@BASE@@" + r.lstrip("/")


def relativas(t):
    """assets/… → @@BASE@@assets/…  ·  styles.css → @@BASE@@styles.css"""
    t = re.sub(r'(href|src|data-archivo|data-video)="(?!https?:|/|#|mailto:|@@)([^"]+)"',
               lambda m: '%s="@@BASE@@%s"' % (m.group(1), m.group(2)), t)
    return t


# ─────────────────────────────── menú y pie ───────────────────────────────
# El resto del menú, al lado de "Servicios". No hay pestaña de Sedes: BRAVA
# tiene una sola sede, y está en Contacto.
ENLACES = [
    # "Inicio" va primero y explícito: el logotipo también lleva a la portada,
    # pero mucha gente no lo da por hecho.
    ("/", "Inicio", "Inicio"),
    ("/el-lab/", "El Lab", "El Lab por dentro"),
    ("/resultados/", "Resultados", "Resultados del Lab"),
    ("/blog/", "Blog", "Blog"),
    ("/contacto/", "Contacto", "Contacto"),
]


# El catálogo, para que el menú pueda listar los protocolos sin que haya que
# ir pasándolo por cada función. Lo rellena main().
PROTOS = []
# Los avisos del catálogo, igual: los usa la ficha de protocolo para la nota
# del asterisco de la duración.
AVISOS = {}


def columnas_servicios(protos):
    """Las cinco categorías con sus protocolos dentro. El mismo contenido sirve
    para el panel de escritorio y para el acordeón de celular."""
    cols = []
    for c in CATEGORIAS:
        ps = [p for p in protos if p["familia"] == c["familia"]]
        items = "\n".join(
            '            <li><a href="%s">%s</a></li>' % (enlace(ruta_protocolo(p)), esc(p["nombre"]))
            for p in ps)
        cols.append((c, len(ps), items))
    return cols


def nav(actual):
    def cls(u):
        return ' aria-current="page"' if u == actual else ""

    cols = columnas_servicios(PROTOS)
    # ¿Estamos dentro de servicios? Entonces la entrada del menú va marcada.
    en_servicios = actual.startswith("/servicios/")

    # El panel va a dos columnas, una por eje. Cada línea lleva arriba el
    # nombre de marca y abajo el término por el que se busca, que no es el
    # mismo: "The Ritual Menu" no lo escribe nadie en Google.
    # Las cuatro Experiencias van sueltas y enlazan a su ficha: son cuatro y
    # tienen nombre propio, así que una página intermedia solo estorba.
    EJES_MENU = [("fiber", "Fiber", "de medios a puntas"),
                 ("scalp", "Scalp", "la raíz y el cuero cabelludo")]
    # En Scalp manda Root Lounge y debajo van las cuatro Experiencias sueltas,
    # que es el orden del encargo; en CATEGORIAS head-spa va antes.
    ORDEN_MENU = ["alisados", "reposicion-aminoacidos", "bravatox", "tratamientos",
                  "complementarios", "caida", "head-spa", "scalp-ons"]
    SUELTA = None

    def linea(c, n):
        return ('            <a class="nav-cat-t" href="%s"><span class="nav-cat-n">%s</span>'
                '<span class="nav-cat-b">%s · %d</span></a>'
                % (enlace(RUTA_CAT[c["slug"]]), esc(c["nombre"]), esc(c["buscado"]), n))

    def suelta(p):
        return ('            <a class="nav-cat-t nav-cat-uno" href="%s">'
                '<span class="nav-cat-n">%s</span></a>'
                % (enlace(ruta_protocolo(p)), esc(p["nombre"])))

    bloques = []
    for eje, et, pie_et in EJES_MENU:
        filas = []
        for c, n, _ in sorted(cols, key=lambda x: ORDEN_MENU.index(x[0]["slug"])):
            if c["eje"] != eje:
                continue
            if c["slug"] == SUELTA:
                filas += [suelta(p) for p in PROTOS if p["familia"] == c["familia"]]
            else:
                filas.append(linea(c, n))
        bloques.append('          <section class="nav-eje">\n'
                       '            <a class="nav-eje-t" href="%s">%s<span>%s</span></a>\n%s\n'
                       '          </section>'
                       % (enlace(EJES[eje]["ruta"]), esc(et), esc(pie_et), "\n".join(filas)))
    panel = "\n".join(bloques)

    # En celular no hay dos columnas: se apilan, primero el bloque Fiber con
    # su cabecera y debajo el de Scalp.
    def acordeon_cat(c, n, items):
        return ('''    <details class="menu-cat"%s>
      <summary>%s<span>%s · %d</span></summary>
      <a class="menu-cat-todo" href="%s">Ver toda la categoría</a>
      <ul>
%s
      </ul>
    </details>''' % (" open" if actual == RUTA_CAT[c["slug"]] else "",
                     esc(c["nombre"]), esc(c["buscado"]), n,
                     enlace(RUTA_CAT[c["slug"]]), items))

    trozos = []
    for eje, et, pie_et in EJES_MENU:
        trozos.append('    <a class="menu-eje" href="%s">%s<span>%s</span></a>'
                      % (enlace(EJES[eje]["ruta"]), esc(et), esc(pie_et)))
        for c, n, items in sorted(cols, key=lambda x: ORDEN_MENU.index(x[0]["slug"])):
            if c["eje"] != eje:
                continue
            if c["slug"] == SUELTA:
                trozos += ['    <a class="menu-cat-uno" href="%s">%s</a>'
                           % (enlace(ruta_protocolo(p)), esc(p["nombre"]))
                           for p in PROTOS if p["familia"] == c["familia"]]
            else:
                trozos.append(acordeon_cat(c, n, items))
    acordeon = "\n".join(trozos)

    # "Inicio" se imprime aparte porque va DELANTE del desplegable de Servicios,
    # que está escrito a mano en la plantilla del menú.
    links_inicio = '      <a href="@@BASE@@"%s>Inicio</a>' % cls("/")
    links = "\n".join(
        '      <a href="%s"%s>%s</a>' % (enlace(u), cls(u), corto)
        for u, corto, _ in ENLACES if u != "/")
    # En celular "Inicio" va delante del bloque de Servicios, para que sea la
    # primera entrada igual que en escritorio; el resto va detrás.
    movil_inicio = '    <a href="@@BASE@@"%s>Inicio</a>' % cls("/")
    movil = "\n".join(
        '    <a href="%s"%s>%s</a>' % (enlace(u), cls(u), largo)
        for u, _, largo in ENLACES if u != "/")

    return '''<header class="nav" data-nav>
  <div class="nav-in">
    <a class="logo" href="@@BASE@@" aria-label="BRAVA Hair Lab, inicio">
      <img src="@@BASE@@assets/img/marca/isotipo.webp" alt="" width="320" height="275">
      <span class="logo-txt">BRAVA<em>Hair Lab</em></span>
    </a>
    <nav class="nav-links" aria-label="Principal">
%s
      <!-- Servicios abre el panel de las cinco categorías. Es un botón, no un
           enlace, porque su función es desplegar; a la página de servicios se
           llega desde el propio panel. -->
      <div class="nav-desp" data-desplegable>
        <button class="nav-desp-b%s" type="button" data-desp-boton
                aria-expanded="false" aria-controls="panel-servicios">Protocolos</button>
        <div class="nav-desp-panel nav-desp-ancho" id="panel-servicios" data-desp-panel hidden>
          <div class="nav-desp-in nav-desp-ejes">
%s
          </div>
          <div class="nav-desp-pie">
            <a class="nav-desp-todo" href="@@BASE@@servicios/">Ver todos los protocolos</a>
          </div>
        </div>
      </div>
%s
    </nav>
    <a class="btn btn-sm nav-cta" href="https://wa.me/573205830720" data-wa-simple>Agendar</a>
    <button class="burger" type="button" data-burger aria-label="Abrir menú" aria-expanded="false" aria-controls="menu-movil">
      <span></span><span></span>
    </button>
  </div>
</header>

<div class="menu" id="menu-movil" data-menu hidden>
  <nav aria-label="Menú móvil">
%s
    <!-- En celular el menú abre con los seis apartados a la vista y nada más.
         "Protocolos" es lo único que despliega: dentro van los dos ejes con
         sus categorías. Cerrado de salida, aunque estemos dentro. -->
    <details class="menu-princ">
      <summary>Protocolos</summary>
      <div class="menu-princ-in">
%s
        <a class="menu-cat-todo menu-cat-todos" href="@@BASE@@servicios/">Ver todos los protocolos</a>
      </div>
    </details>
%s
  </nav>
  <a class="btn menu-cta" href="https://wa.me/573205830720" data-wa-simple>Agendar por WhatsApp</a>
</div>''' % (links_inicio, " es-actual" if en_servicios else "", panel, links,
       movil_inicio, acordeon, movil)


def pie(pie_fuente):
    """El pie de la página única, con su navegación apuntando a las rutas nuevas."""
    # El pie repite la navegación, con las cinco categorías desplegadas: es el
    # único sitio donde se ven todas sin desplegar nada.
    cats = [(RUTA_CAT[c["slug"]], c["nombre"]) for c in CATEGORIAS]
    nuevo = "\n".join('        <a href="%s">%s</a>' % (enlace(u), largo)
                      for u, largo in cats + [(u, l) for u, _, l in ENLACES])
    return re.sub(r'(<nav class="pie-nav" aria-label="Pie">\n)(.*?)(\n *</nav>)',
                  lambda m: m.group(1) + nuevo + m.group(3), pie_fuente, flags=re.S)


# ─────────────────────────────── el armazón ───────────────────────────────
def titular(cuerpo):
    """Cada página necesita su propio h1. Los trozos heredados de la versión de
    una sola página llevan h2, porque allí el h1 era el del hero. Aquí se
    asciende el primer titular de la página a h1, elemento entero de apertura a
    cierre: el diseño no cambia y la jerarquía queda bien."""
    if "<h1" in cuerpo:
        return cuerpo
    return re.sub(r'<h2(\s+class="titulo[^>]*)>([\s\S]*?)</h2>',
                  r'<h1\1>\2</h1>', cuerpo, count=1)


def pagina(titulo, descripcion, cuerpo, actual="", precarga=None):
    cuerpo = titular(cuerpo)
    pre = ('<link rel="preload" as="image" href="%s" type="image/webp" fetchpriority="high">\n'
           % precarga) if precarga else ""
    return '''<!DOCTYPE html>
<html lang="es-CO" data-base="@@BASE@@">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>%s</title>
<meta name="description" content="%s">
<meta name="theme-color" content="#1D160E">
<meta name="robots" content="noindex, nofollow">

<link rel="icon" href="@@BASE@@assets/img/marca/favicon.ico" sizes="any">
<link rel="icon" href="@@BASE@@assets/img/marca/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="@@BASE@@assets/img/marca/apple-touch-icon.png">

%s<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Instrument+Sans:ital,wght@0,400;0,500;0,600;1,400&display=swap">
<link rel="stylesheet" href="@@BASE@@styles.css?v=%s">

<!-- Marca "hay JS". Todo lo que el CSS esconde para animarlo depende de esta
     clase: sin ella no se esconde nada y la página se lee entera. -->
<script>document.documentElement.className += " js";</script>
</head>
<body>

<a class="skip" href="#contenido">Saltar al contenido</a>

%s

<main id="contenido">

%s

</main>

%s

%s

<!-- La capa del buscador "Encontrar mi ritual". Está en todas las páginas,
     pero solo la abren los botones de Rituales y de sus fichas. -->
<div class="capa" id="capa-buscador" data-capa hidden role="dialog" aria-modal="true" aria-label="Encontrar mi ritual"></div>

<script defer src="@@BASE@@lib/gsap.min.js"></script>
<script defer src="@@BASE@@lib/ScrollTrigger.min.js"></script>
<script defer src="@@BASE@@main.js?v=%s"></script>
</body>
</html>
''' % (esc(titulo), esc(descripcion), pre, VERSION_CSS, nav(actual), cuerpo,
       T["pie_nuevo"], T["wa"], VERSION_JS)


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


# Los subtítulos se publican en mayúsculas por hoja de estilo, y hay términos
# donde la caja significa algo: "pH" salía como "PH". Estos van envueltos para
# que la mayúscula no los alcance. El texto del catálogo no se toca: se escribe
# como lo manda la clienta y es la página la que respeta su caja.
CAJA_PROPIA = ("pH",)


def caja(html_ya_escapado):
    for termino in CAJA_PROPIA:
        html_ya_escapado = html_ya_escapado.replace(
            termino, '<span class="caja-propia">%s</span>' % termino)
    return html_ya_escapado


def escribe(ruta, html):
    destino = os.path.join(RAIZ, ruta.strip("/"), "index.html") if ruta != "/" \
        else os.path.join(RAIZ, "index.html")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    # Los huecos opcionales del catálogo (incluye, avisoEspecial) dejan líneas
    # vacías al no existir: se colapsan para que el HTML salga limpio.
    html = re.sub(r"\n[ \t]*\n[ \t]*\n+", "\n\n", html)
    html = html.replace("@@MAPS@@", MAPS)
    # Las cifras de los titulares ("Seis sistemas", "31 protocolos") salen del
    # catálogo, no se escriben a mano: así no mienten cuando entra o sale un
    # protocolo.
    for marca, valor in CIFRAS.items():
        html = html.replace(marca, valor)
    if "@@" in re.sub(r"@@(BASE)@@", "", html):
        sys.exit("Quedó un marcador sin sustituir en %s" % ruta)
    # Cuántos "../" hay que subir desde este index.html hasta la raíz del sitio.
    # "/" → 0 · "/contacto/" → 1 · "/servicios/alisados/silkfusion/" → 3.
    hondura = len([x for x in ruta.strip("/").split("/") if x])
    html = html.replace("@@BASE@@", "../" * hondura)
    with open(destino, "w", encoding="utf-8") as f:
        f.write(html)
    CREADAS.append((ruta, os.path.relpath(destino, RAIZ)))


CREADAS = []
CIFRAS = {}

_UNIDADES = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho",
             "nueve", "diez", "once", "doce", "trece", "catorce", "quince", "dieciséis",
             "diecisiete", "dieciocho", "diecinueve", "veinte", "veintiuno", "veintidós",
             "veintitrés", "veinticuatro", "veinticinco", "veintiséis", "veintisiete",
             "veintiocho", "veintinueve"]
_DECENAS = {3: "treinta", 4: "cuarenta", 5: "cincuenta"}


def en_letras(n):
    """Hasta 59, que es de sobra para un catálogo de protocolos."""
    if n < 30:
        return _UNIDADES[n]
    d, u = divmod(n, 10)
    return _DECENAS[d] + ("" if u == 0 else " y " + _UNIDADES[u])


def calcula_cifras(protos):
    """Los marcadores @@N_x@@ (en número) y @@P_x@@ / @@p_x@@ (en letra, con y
    sin mayúscula) que escribe() sustituye en todas las páginas."""
    por_fam = {}
    for p in protos:
        por_fam[p["familia"]] = por_fam.get(p["familia"], 0) + 1
    fiber = eje_n(protos, ABORDAJES[0])
    valores = {
        "TOTAL": len(protos),
        "FIBER": fiber,
        # La fibra sin los complementarios: lo que cuenta el banner de portada.
        "FIBRA": fiber - por_fam.get("addon", 0),
        "SCALP": eje_n(protos, ABORDAJES[1]),
        "ALIN": por_fam.get("fiber-alineacion", 0),
        "CATS": len(CATEGORIAS),
        "CAIDA": por_fam.get("scalp-rootlounge", 0),
        "ADDON": por_fam.get("addon", 0),
        "RIT": por_fam.get("fiber-ritual", 0),
        "SPA": por_fam.get("scalp-experiencia", 0),
        "ONS": por_fam.get("scalp-ons", 0),
    }
    for k, n in valores.items():
        # Delante de un sustantivo masculino "uno" se apocopa: "treinta y un
        # protocolos", "veintiún sistemas".
        letra = en_letras(n)
        if letra.endswith("veintiuno"):
            letra = letra[:-len("veintiuno")] + "veintiún"
        elif letra.endswith(" uno"):
            letra = letra[:-3] + "un"
        CIFRAS["@@N_%s@@" % k] = str(n)
        CIFRAS["@@P_%s@@" % k] = letra[0].upper() + letra[1:]
        CIFRAS["@@p_%s@@" % k] = letra


# ──────────────────────────── contenidos nuevos ────────────────────────────
def banda_reserva(texto):
    """Las dos vías de reserva, en todas las páginas que no son la de contacto.
    Aquí viven los dos botones que el navegador arma en main.js (data-agenda y
    data-wa-simple); el href escrito es el de respaldo por si el JS no corre."""
    return '''<!-- ══════════════════════════ RESERVA ══════════════════════════ -->
<section class="seccion banda-reserva oscuro">
  <span class="trama trama-fondo" aria-hidden="true"></span>
  <div class="wrap">
    <div class="reserva-in">
      <div>
        <p class="eyebrow reveal">Tu cita</p>
        <h2 class="reserva-t">%s</h2>
      </div>
      <div class="hero-ctas reveal">
        <a class="btn btn-acento" href="https://bravahairlab.site.agendapro.com/co" data-agenda>Agendar en línea</a>
        <a class="btn btn-wa" href="https://wa.me/573205830720" data-wa-simple>Agendar por WhatsApp</a>
        <a class="btn btn-claro" href="@@BASE@@contacto/">Cómo llegar</a>
      </div>
    </div>
  </div>
</section>
''' % esc(texto)


# Los tres bloques de familia de la portada. El texto sale de
# assets/docs/01-CONTENIDO.md (§6 FIBER, §9 SCALP, §12 Add-Ons), recortado a las
# frases que aguantan solas; no se reescribe nada aquí.
# Los bloques de categoría de la portada. El texto sale del catálogo y de
# assets/docs/01-CONTENIDO.md; no se reescribe nada aquí.
PORTADA = {
    "alisados": dict(sobre="Lo que más nos piden", cod="FOTO-21",
                     texto="Alineamos tu cabello desde su estructura interna, no desde "
                           "la superficie. @@P_ALIN@@ sistemas, y la diferencia entre ellos "
                           "no es el precio: es tu cabello.",
                     foto="Alisados: plano ancho del Piso 1 en uso, trabajo sobre la hebra."),
    "reposicion-aminoacidos": dict(sobre="Suavidad sin alisar", cod="FOTO-26",
                     texto="Devuelve materia a la fibra capilar y suaviza la onda, "
                           "eliminando el encrespamiento constante sin alterar la "
                           "estructura interna de la hebra ni sacrificar su movimiento.",
                     foto="Reposición de aminoácidos: plano ancho de Vita Flow en ejecución."),
    "bravatox": dict(sobre="Un auténtico botox capilar", cod="FOTO-27",
                     texto="Rellena las grietas internas del daño acumulado en la hebra "
                           "y le devuelve su aspecto joven: más grosor, firmeza y control "
                           "del frizz, sin cambiar tu textura natural.",
                     foto="Bravatox: plano ancho del sellado sobre la hebra."),
    "tratamientos": dict(sobre="The Ritual Menu", cod="FOTO-22",
                         texto="No aplicamos simples mascarillas: restauramos la "
                               "arquitectura de la fibra. La fórmula se confirma a partir "
                               "de un diagnóstico previo.",
                         foto="Tratamientos: plano ancho de un ritual en ejecución."),
    "complementarios": dict(sobre="Cuidado y styling", cod="FOTO-25",
                            texto="Servicios esenciales para mantener, potenciar o "
                                  "complementar tu rutina capilar y tu experiencia en el Lab.",
                            foto="Lab Essentials: plano ancho de un oiling o un brushing."),
    "caida": dict(sobre="Caída y fortalecimiento", cod="FOTO-24",
                  texto="Rooted in Care. Bioestimulación del folículo de alta tecnología: "
                        "sin agujas, sin tiempo de recuperación y libre de dolor.",
                  foto="Root Lounge: plano ancho de una sesión de bioestimulación."),
    "head-spa": dict(sobre="In my self scalp era", cod="FOTO-23",
                     texto="Root Awakening y (Re)Connect Head Spa: dos protocolos completos "
                           "en cabina para el cuero cabelludo.",
                     foto="Protocolos en cabina: Piso 2, cabina privada, luz tenue."),
    "scalp-ons": dict(sobre="Add-on o sesión independiente", cod="FOTO-28",
                      texto="Diagnóstico con IA, boosters y exfoliación del cuero cabelludo. "
                            "Suman a tu cita o van solos.",
                      foto="Scalp-ons: el capilógrafo digital sobre el cuero cabelludo."),
}


def banda_familias(protos):
    """Lo primero tras la banda de sellos: las cinco categorías, que se relevan
    al bajar, una por pantalla.

    El movimiento es el mismo que el cruce de pisos: position:sticky para que el
    scroll siga siendo el del navegador —no se bloquea ni se secuestra— y GSAP
    solo encima, enganchado al scroll. En celular no hay relevo.

    Los huecos FOTO-21 a FOTO-25 son de banda ancha (3:2) y están vacíos: hasta
    que lleguen las fotos, el marco enseña la trama de la marca."""
    bloques = []
    for i, c in enumerate(CATEGORIAS, 1):
        d = PORTADA[c["slug"]]
        n = len([p for p in protos if p["familia"] == c["familia"]])
        unidad = c.get("unidad", "protocolos")
        if n == 1:
            unidad = unidad[:-1]   # "1 protocolo", no "1 protocolos"
        bloques.append(
            '''      <article class="fam-bloque reveal">
        <figure class="fam-bloque-fig" data-foto="%(cod)s" data-ratio="3:2"
                data-archivo="@@BASE@@assets/img/%(arch)s.webp" data-alt="%(foto)s">
          <span class="trama" aria-hidden="true"></span><span class="foto-tag">%(cod)s</span>
        </figure>
        <div class="fam-bloque-txt">
          <p class="fam-bloque-et">%(orden)02d · %(sobre)s</p>
          <h3 class="fam-bloque-t">%(nombre)s</h3>
          <p class="parrafo">%(texto)s</p>
          <p class="fam-bloque-n"><strong>%(n)d</strong> %(unidad)s</p>
          <a class="btn btn-acento" href="%(ruta)s">Ver %(nombre)s</a>
        </div>
      </article>''' % dict(d, arch=d["cod"].lower(), foto=esc(d["foto"]), orden=i,
                            nombre=esc(c["nombre"]), n=n, unidad=unidad,
                            ruta=enlace(RUTA_CAT[c["slug"]])))

    return '''<!-- ══════════════════════════ LAS CINCO CATEGORÍAS ══════════════════════════ -->
<section class="seccion familias" id="catalogo">
  <div class="wrap">
    <header class="seccion-cab">
      <h2 class="titulo titulo-c fam-titulo-h" data-split="lines">@@P_TOTAL@@ protocolos.<br><em>De la raíz a las puntas.</em></h2>
      <p class="parrafo centro reveal">Alineación, reposición, Bravatox, rituales, Lab Essentials y el cuidado del cuero cabelludo.</p>
    </header>

    <div class="fam-bloques" data-familias>
%s

      <!-- Recorrido para que el último bloque llegue a su posición fija y se
           quede ahí. Tiene que ser un elemento de verdad: un margen o un
           padding no le dan recorrido al sticky. -->
      <span class="fam-cola" aria-hidden="true"></span>
    </div>

    <p class="familias-todos reveal"><a href="@@BASE@@servicios/">Ver todos los protocolos →</a></p>
  </div>
</section>
''' % "\n\n".join(bloques)


def fila_sistema(p):
    """Un sistema sin ficha: misma retícula que la fila-enlace, pero sin
    enlace ni llamada. La tercera columna lleva su nota, si la tiene."""
    return ('        <li class="prot-fila prot-fila-fija" id="%s">'
            '<span class="prot-nombre">%s</span>'
            '<span class="prot-sub">%s</span>'
            '<span class="prot-nota">%s</span></li>'
            % (slug(p), esc(p["nombre"]), esc(p.get("subtitulo") or ""), esc(p.get("nota") or "")))


def fila_protocolo(p):
    if p.get("sinFicha"):
        return fila_sistema(p)
    return ('        <li><a class="prot-fila" href="%s">'
            '<span class="prot-nombre">%s</span>'
            '<span class="prot-sub">%s</span>'
            '<span class="prot-mas">Ver el protocolo</span></a></li>'
            % (enlace(ruta_protocolo(p)), esc(p["nombre"]), esc(p.get("subtitulo") or "")))


# Una división dentro de The Ritual Menu, no una sección aparte: a partir de
# aquí los cuatro rituales son de otra naturaleza. Es una categoría de la
# clienta, no un protocolo: no entra al catálogo ni tiene página propia.
DIVISOR = {
 ("fiber-ritual", "reforce"): dict(
   titulo="Repolarización capilar",
   cuales="Re:Force · Core · Genesis",
   texto="No es un producto. Es un tratamiento intensivo cuyo objetivo es recuperar "
         "la hebra con algún tipo de daño mediante un cóctel profesional de "
         "aminoácidos, proteínas y lípidos, utilizando tecnología avanzada para "
         "favorecer su penetración. El cabello dañado por procesos químicos, térmicos "
         "o mecánicos pierde sus cargas eléctricas y se llena de iones positivos, lo "
         "que causa porosidad, estática y frizz. En una repolarización se trabajan "
         "activos con iones negativos que equilibran la carga magnética del cabello y "
         "sellan la cutícula. Eso es, literalmente, repolarizar la fibra."),
}


def fila_divisor(x):
    return ('        <li class="prot-divisor">'
            '<p class="prot-divisor-t">%s</p>'
            '<p class="prot-divisor-n">%s</p>'
            '<p class="prot-divisor-x">%s</p></li>'
            % (esc(x["titulo"]), esc(x["cuales"]), esc(x["texto"])))


def lista_protocolos(c, protos):
    """La lista de una categoría, partida por una llamada a agendar.

    La llamada va hacia la mitad, no solo al final: en las listas largas la de
    abajo queda muy lejos. Usa los colores de esta zona de la página —fondo
    claro, botón camel— y no la tarjeta café oscuro del cierre."""
    ps = [p for p in protos if p["familia"] == c["familia"]]
    out = []
    for p in ps:
        x = DIVISOR.get((c["familia"], p["id"]))
        if x:
            out.append(fila_divisor(x))
        out.append(fila_protocolo(p))
    return "\n".join(out)


BOTON_RITUAL = ('<button class="btn btn-acento%s" type="button" data-abre-capa>'
                '<span class="btn-chispa" aria-hidden="true">&#10022;</span>Encontrar mi ritual</button>')


def llamada_agendar(familia=""):
    """La llamada a agendar de las páginas de servicio. Va ANTES del titular
    del listado, no dentro: metida en mitad de la lista partía la información.
    Usa los colores de esta zona, no la tarjeta café del cierre.
    En Rituales la llamada es al buscador "Encontrar mi ritual", que solo
    existe aquí y en las fichas de los rituales."""
    if familia == "fiber-ritual":
        return '''    <div class="prot-llamada">
      <p>¿No sabes cuál es el tuyo? Cuatro preguntas y te decimos qué ritual necesita tu cabello.</p>
      <span class="prot-llamada-btns">
        %s
        <a class="btn btn-ghost btn-sm" href="https://wa.me/573205830720" data-wa-simple>Escribir por WhatsApp</a>
      </span>
    </div>''' % (BOTON_RITUAL % " btn-sm")
    return '''    <div class="prot-llamada">
      <p>Cuál te toca lo vemos en el diagnóstico.</p>
      <span class="prot-llamada-btns">
        <a class="btn btn-acento btn-sm" href="https://bravahairlab.site.agendapro.com/co" data-agenda>Agendar en línea</a>
        <a class="btn btn-ghost btn-sm" href="https://wa.me/573205830720" data-wa-simple>Escribir por WhatsApp</a>
      </span>
    </div>'''


def pagina_categoria(c, protos, contexto):
    ps = [p for p in protos if p["familia"] == c["familia"]]
    # BRAVA FIBER y BRAVA SCALP siguen vivos como concepto de marca: aquí
    # aparecen como antetítulo, no como forma de navegar.
    et = c["marca"] or "El catálogo"
    cuerpo = '''<!-- ══════════════════════════ CATEGORÍA ══════════════════════════ -->
<section class="seccion fam-cab-pag oscuro" id="categoria">
  <span class="trama trama-fondo" aria-hidden="true"></span>
  <div class="wrap">
    <nav class="migas migas-o" aria-label="Dónde estás">
      <a href="@@BASE@@">Inicio</a><span aria-hidden="true">·</span>
      <a href="@@BASE@@servicios/">Protocolos</a><span aria-hidden="true">·</span>
      <span aria-current="page">%s</span>
    </nav>
    <header class="seccion-cab">
      <p class="eyebrow reveal">%s</p>
      <h2 class="titulo titulo-c" data-split="lines">%s</h2>
      <p class="parrafo centro reveal">%s</p>%s
    </header>
  </div>
</section>

<!-- El contexto del grupo y el listado van en UNA sola sección. Separados eran
     dos, y cada una cargaba sus 72px arriba y abajo: se acumulaban 144 más el
     margen del encabezado, y en complementarios la primera sección existía
     solo para un título y una frase. -->
<section class="seccion fam-listado" id="protocolos">
  <div class="wrap">
    <div class="fam-contexto">
%s
    </div>
%s
    <header class="seccion-cab">
      <h2 class="titulo titulo-c" data-split="lines">%s</h2>
    </header>
    <ul class="prot-lista">
%s
    </ul>
  </div>
</section>

%s
''' % (esc(c["nombre"]), esc(et), c["titular"], esc(c["bajada"]),
       ('\n      <div class="hero-ctas cab-ctas reveal">%s</div>' % (BOTON_RITUAL % "")
        if c["familia"] == "fiber-ritual" else ""),
       contexto,
       llamada_agendar(c["familia"]),
       # Con un solo protocolo, "Los 1 protocolos" no se lee: va en singular.
       "El <em>protocolo.</em>" if len(ps) == 1 else "Los <em>%d %s.</em>" % (
           len(ps), c.get("unidad", "protocolos")),
       lista_protocolos(c, protos),
       banda_reserva("Cuál es el tuyo se decide en el diagnóstico."))
    return pagina(c["titulo"], c["desc"], cuerpo, RUTA_CAT[c["slug"]])


# Los dos abordajes de marca, que en la portada llevan aquí por anclaje.
# Lab Essentials entra en FIBER: son complementos de la hebra, no del cuero
# cabelludo, y con ellos el eje queda en 22 protocolos.
# Texto propio de cada eje para su página. No es un recorte del de /servicios/
# ni de los bloques de contexto del catálogo: si las tres dicen lo mismo,
# compiten entre ellas en el buscador.
EJES = {
 # Libro, págs. 19 y 20: la descripción de BRAVA FIBER vive solo aquí.
 "fiber": dict(
   ruta="/servicios/fiber/", et="BRAVA FIBER",
   titular="Tratamientos para la fibra capilar.<br><em>De medios a puntas.</em>",
   entrada=["La belleza y la salud visible de tu cabello se defienden y lucen de medios "
            "a puntas. La hebra es una estructura expuesta que, aunque nazca de un "
            "folículo fuerte, enfrenta un desgaste continuo: procesos químicos, calor "
            "térmico, fricción mecánica y la agresión del entorno. Sin la protección "
            "adecuada, la fibra se afina, pierde sus componentes vitales y termina por "
            "quebrarse.",
            "El tallo capilar es tejido biológicamente inactivo: no se regenera por sí solo "
            "y requiere un cuidado externo meticuloso. De nada sirve potenciar un "
            "crecimiento sano desde el cuero cabelludo si la hebra se parte en el camino."],
   destacado="En BRAVA Hair Lab nos especializamos en la arquitectura, nutrición y "
             "preservación de la fibra. Cuidamos, blindamos y restauramos cada centímetro, "
             "devolviéndole a tu melena la elasticidad, el brillo y la resistencia que merece.",
   ficha=[("Enfoque", "Medios a puntas."),
          ("Objetivo", "Preservar, reparar y elevar la calidad cosmética de la fibra: "
                       "hidratación, nutrición, reparación, brillo, fuerza y protección "
                       "frente al desgaste."),
          ("Servicios", "Alineación Molecular, Reposición de Aminoácidos, BRAVATOX, "
                        "The Ritual Menu y Lab Essentials.")],
   pie="@@P_FIBER@@ protocolos, de la alineación molecular a los servicios esenciales "
       "que sostienen el resultado entre una cita y la siguiente.",
   titulo="BRAVA Fiber: tratamientos para la fibra capilar en Bogotá · BRAVA Hair Lab",
   desc="Los @@N_FIBER@@ protocolos de BRAVA Hair Lab para la fibra capilar, en Bogotá: "
        "alineación molecular sin formol, Bravatox, rituales de reparación y Lab Essentials."),
 # Libro, págs. 116 y 117: la descripción de BRAVA SCALP vive solo aquí.
 "scalp": dict(
   ruta="/servicios/scalp/", et="BRAVA SCALP",
   titular="Tratamientos del cuero cabelludo.<br><em>La raíz y su entorno.</em>",
   entrada=["Tu cabello no necesita promesas. Necesita un entorno biológico óptimo para "
            "expresar todo su potencial.",
            "En BRAVA Hair Lab entendemos que una melena extraordinaria comienza desde la "
            "raíz. La salud, la fuerza y la calidad del cabello nacen en el folículo, y es "
            "allí donde centramos nuestra innovación. Nuestro Sistema de Cuidado del Cuero "
            "Cabelludo es una selección de protocolos de alta tecnología, gimnasia capilar "
            "y activos profesionales que combinan skinification (el cuidado minucioso de la "
            "piel cabelluda y el folículo piloso) y bioestimulación no invasiva, para "
            "optimizar el ecosistema capilar, favorecer la actividad natural del folículo y "
            "potenciar un cabello visiblemente más fuerte, denso y saludable."],
   destacado="Nuestro enfoque es exclusivamente estético y preventivo. No realizamos "
             "diagnóstico ni tratamiento de patologías médicas. Si identificamos signos "
             "que requieran valoración clínica, te recomendamos acudir a una clínica "
             "capilar, dermatólogo o tricólogo.",
   ficha=[("Enfoque", "Cuero cabelludo y folículo piloso."),
          ("Objetivo", "Optimizar el ecosistema capilar con bioestimulación no invasiva "
                       "para favorecer la actividad del folículo, con un foco estético y "
                       "preventivo."),
          ("Servicios", "Root Lounge, Protocolos en cabina y Scalp-ons.")],
   pie="@@P_SCALP@@ protocolos en tres grupos: las tecnologías del Root Lounge, los "
       "protocolos completos en cabina y los scalp-ons, que suman a tu cita o van solos.",
   titulo="BRAVA Scalp: tratamientos del cuero cabelludo en Bogotá · BRAVA Hair Lab",
   desc="Los @@N_SCALP@@ protocolos de BRAVA Hair Lab para el cuero cabelludo, en Bogotá: "
        "bioestimulación, head spa, diagnóstico con IA y scalp-ons. Cosmético y preventivo."),
}

ABORDAJES = [
    dict(ancla="fiber", marca="BRAVA FIBER", titulo="La fibra capilar",
         bajada="De medios a puntas: preservar, reparar y elevar la calidad "
                "cosmética de la hebra.",
         slugs=["alisados", "reposicion-aminoacidos", "bravatox", "tratamientos", "complementarios"]),
    dict(ancla="scalp", marca="BRAVA SCALP", titulo="El cuero cabelludo",
         bajada="La raíz y el entorno donde nace el cabello. Cuidado cosmético "
                "avanzado, nunca médico.",
         slugs=["caida", "head-spa", "scalp-ons"]),
]


def fila_categoria(c, protos, n):
    """La tarjeta de una categoría. La misma en /servicios/ y en las dos
    páginas de eje: si se tocan, se tocan en los tres sitios a la vez."""
    ps = [p for p in protos if p["familia"] == c["familia"]]
    nombres = " · ".join(esc(p["nombre"]) for p in ps)
    return ('''        <a class="serv-fila" href="%s">
          <span class="serv-n">%02d</span>
          <span class="serv-cuerpo">
            <span class="serv-t">%s<em>%d</em></span>
            <span class="serv-x">%s</span>
          </span>
          <span class="serv-mas">Ver la categoría</span>
        </a>''' % (enlace(RUTA_CAT[c["slug"]]), n, esc(c["nombre"]), len(ps), nombres))


def pagina_eje(ancla, protos):
    """Una página por eje, con sus categorías y nada más. Existe para que quien
    busca "tratamientos del cuero cabelludo" caiga en algo que habla solo de
    eso, y no en el índice completo."""
    e = EJES[ancla]
    ab = [a for a in ABORDAJES if a["ancla"] == ancla][0]
    por_slug = {c["slug"]: c for c in CATEGORIAS}
    cats = [por_slug[sl] for sl in ab["slugs"]]
    total = sum(len([p for p in protos if p["familia"] == c["familia"]]) for c in cats)
    filas = "\n".join(fila_categoria(c, protos, i + 1) for i, c in enumerate(cats))
    cuerpo = '''<!-- ══════════════════════════ EJE ══════════════════════════ -->
<section class="seccion servicios" id="eje">
  <div class="wrap">
    <nav class="migas" aria-label="Dónde estás">
      <a href="@@BASE@@">Inicio</a><span aria-hidden="true">·</span>
      <a href="@@BASE@@servicios/">Protocolos</a><span aria-hidden="true">·</span>
      <span aria-current="page">%s</span>
    </nav>

    <header class="seccion-cab">
      <p class="eyebrow reveal">%s</p>
      <h1 class="titulo titulo-c" data-split="lines">%s</h1>
    </header>

    <div class="eje-intro">
      <div class="eje-texto">
%s
        <p class="parrafo destacado reveal">%s</p>
      </div>
      <dl class="eje-ficha reveal">
%s
      </dl>
    </div>

    <section class="serv-grupo">
      <header class="serv-grupo-cab">
        <h2 class="serv-grupo-t">%s<span>%d protocolos</span></h2>
        <p class="parrafo">%s</p>
      </header>
      <div class="serv-lista">
%s
      </div>
    </section>

    <p class="eje-otro reveal"><a href="%s">%s</a></p>
  </div>
</section>

%s
''' % (esc(e["et"]), esc(e["et"]), e["titular"],
       "\n".join('        <p class="parrafo reveal">%s</p>' % esc(x) for x in e["entrada"]),
       esc(e["destacado"]),
       "\n".join('        <div><dt>%s</dt><dd>%s</dd></div>' % (esc(k), esc(v)) for k, v in e["ficha"]),
       esc(ab["titulo"]), total, esc(e["pie"]), filas,
       enlace(EJES["scalp" if ancla == "fiber" else "fiber"]["ruta"]),
       "Ver el cuero cabelludo →" if ancla == "fiber" else "Ver la fibra capilar →",
       banda_reserva("Cuál es el tuyo se decide en el diagnóstico."))
    return pagina(e["titulo"], e["desc"], cuerpo, e["ruta"])


def pagina_servicios(protos):
    """La bifurcación: dos puertas, Fiber y Scalp, y nada más. El listado de
    categorías vive dentro de cada eje; repetirlo aquí convertía la página en
    un índice largo donde no había que decidir nada."""
    por_slug = {c["slug"]: c for c in CATEGORIAS}

    cuerpo = '''<!-- ══════════════════════════ SERVICIOS ══════════════════════════ -->
<section class="seccion servicios" id="servicios">
  <div class="wrap">
    <header class="seccion-cab">
      <p class="eyebrow reveal">Protocolos</p>
      <h1 class="titulo titulo-c" data-split="lines">@@P_TOTAL@@ protocolos.<br><em>@@P_CATS@@ categorías.</em></h1>
    </header>

    <!-- La bifurcación: dos puertas de entrada para quien no sabe por dónde
         empezar. No tapan la lista; quien ya sabe lo que busca sigue bajando. -->
    <p class="bifurca-p reveal">¿Tu problema es el cabello que ya tienes, o la raíz de donde sale?</p>
    <div class="bifurca reveal">
      <a class="bifurca-c" href="@@BASE@@servicios/fiber/">
        <span class="bifurca-et">Fiber</span>
        <span class="bifurca-t">De medios a puntas</span>
        <span class="bifurca-x">El cabello que ya tienes: alisarlo, repararlo, devolverle brillo y movimiento.</span>
        <span class="bifurca-si">Si te preocupa el frizz, el daño o la sequedad, o quieres liso.</span>
        <span class="bifurca-n">%d protocolos</span>
      </a>
      <a class="bifurca-c" href="@@BASE@@servicios/scalp/">
        <span class="bifurca-et">Scalp</span>
        <span class="bifurca-t">La raíz y el cuero cabelludo</span>
        <span class="bifurca-x">Donde nace el cabello: limpieza profunda, equilibrio y descanso.</span>
        <span class="bifurca-si">Si lo sientes saturado, graso, o notas más caída de la normal.</span>
        <span class="bifurca-n">%d protocolos</span>
      </a>
    </div>
  </div>
</section>

%s
''' % (sum(len([p for p in protos if p["familia"] == por_slug[sl]["familia"]])
            for sl in ABORDAJES[0]["slugs"]),
       sum(len([p for p in protos if p["familia"] == por_slug[sl]["familia"]])
            for sl in ABORDAJES[1]["slugs"]),
       banda_reserva("Cuál es el tuyo se decide en el diagnóstico."))
    return pagina("Los @@N_TOTAL@@ protocolos capilares de BRAVA en Bogotá · BRAVA Hair Lab",
                  "Los @@N_TOTAL@@ protocolos de BRAVA Hair Lab en Bogotá, agrupados por fibra "
                  "capilar y cuero cabelludo, más los complementarios.",
                  cuerpo, "/servicios/")


# ── /resultados/ ────────────────────────────────────────────────────────────
# Ocho tarjetas con los huecos que antes ocupaba la galería de la portada:
# FOTO-G01 a FOTO-G08. No se inventan códigos nuevos, esta página es su sitio.
# Los nombres son de protocolos que existen hoy (book de dic 2026). Cuando
# lleguen las fotos reales, cada caso debe llevar el protocolo que se le hizo.
# El pie tiene dos líneas: el protocolo, que sí es un dato real del catálogo, y
# qué se hizo, que va marcado como pendiente porque contar el resultado de una
# clienta concreta sin tener el caso delante sería inventárselo.
RESULTADOS = [
    dict(cod="FOTO-G01", protocolo="Balance",           video=False),
    dict(cod="FOTO-G02", protocolo="Velvet",            video=True),
    dict(cod="FOTO-G03", protocolo="Reset",             video=False),
    dict(cod="FOTO-G04", protocolo="Crystal",           video=False),
    dict(cod="FOTO-G05", protocolo="(Re)Connect Head Spa", video=True),
    dict(cod="FOTO-G06", protocolo="Vita Flow",         video=False),
    dict(cod="FOTO-G07", protocolo="Genesis",           video=True),
    dict(cod="FOTO-G08", protocolo="Bravatox Crespos y Rizados", video=False),
]


def pagina_resultados():
    tarjetas = []
    for r in RESULTADOS:
        arch = r["cod"].lower()
        vid = (' data-video="@@BASE@@assets/video/reel-%s.mp4"' % arch[5:]) if r["video"] else ""
        marca = '<span class="res-play" aria-hidden="true"></span>' if r["video"] else ""
        tarjetas.append(
            '''      <figure class="res-tarjeta%s">
        <div class="res-foto" data-foto="%s" data-ratio="4:5"
             data-archivo="@@BASE@@assets/img/%s.webp"%s
             data-alt="Resultado real del Lab: protocolo %s.">
          <span class="trama" aria-hidden="true"></span><span class="foto-tag">%s</span>%s
        </div>
        <figcaption class="res-pie">
          <span class="res-protocolo">%s</span>
        </figcaption>
      </figure>''' % (" es-video" if r["video"] else "", r["cod"], arch, vid,
                      esc(r["protocolo"]), r["cod"], marca, esc(r["protocolo"])))

    cuerpo = '''<!-- ══════════════════════════ RESULTADOS ══════════════════════════ -->
<section class="seccion resultados-pag" id="resultados">
  <div class="wrap">
    <header class="seccion-cab">
      <p class="eyebrow reveal">Resultados</p>
      <h1 class="titulo titulo-c" data-split="lines">El trabajo del Lab,<br><em>caso a caso.</em></h1>
      <p class="parrafo centro reveal">Cabellos reales de clientas de BRAVA, en Colina Campestre, Bogotá. Cada caso indica el protocolo que se aplicó.</p>
    </header>

    <div class="res-rejilla" data-resultados>
%s
    </div>
  </div>
</section>

<!-- El vídeo se abre aquí, a pantalla completa, al pulsar una tarjeta de vídeo. -->
<div class="capa" id="capa-video" data-capa hidden role="dialog" aria-modal="true" aria-label="Vídeo del resultado"></div>

%s
''' % ("\n\n".join(tarjetas),
       banda_reserva("Cada resultado empieza por un diagnóstico."))
    return pagina("Resultados reales · BRAVA Hair Lab",
                  "Resultados reales de BRAVA Hair Lab en Colina Campestre, Bogotá: "
                  "alisados, tratamientos de fibra y head spa, caso a caso.",
                  cuerpo, "/resultados/")


# ══════════════════════════════════════════════════════════════════════════
#  EL BLOG
#  Cinco entradas. La regla de cada una: la respuesta va en el primer párrafo,
#  no al final. Terreno general y comprobable; ni un dato del Lab inventado ni
#  una promesa de resultado. Cada entrada enlaza a su página de servicio.
# ══════════════════════════════════════════════════════════════════════════
ENTRADAS = [
 dict(slug="alisado-sin-formol", seo="Alisado sin formol: cómo saber si lo tiene", foto="FOTO-B01",
   titulo="Alisado sin formol: cómo saber si el que te hacen lo tiene",
   resumen="Cómo reconocer el formol en un salón y qué preguntar antes de sentarte en la silla.",
   desc="Cómo reconocer si un alisado lleva formol: el olor, los ojos que lloran, el humo al planchar. Y qué preguntar antes de empezar.",
   servicios=[("/servicios/alisados/", "Ver los alisados de BRAVA")],
   cuerpo=[
    ("p", "Si durante el alisado te arden los ojos, sale humo blanco al pasar la plancha o en el salón abren ventanas y te pasan un tapabocas, lo más probable es que el producto lleve formol o algún ingrediente que lo libera al calentarse. Esas tres señales juntas son la pista más clara, y las puedes notar sin saber nada de química."),
    ("h2", "Qué es el formol y por qué se usaba"),
    ("p", "El formol —o formaldehído— es un conservante y fijador que se usa en muchas industrias. En peluquería llegó porque funciona: al aplicarlo y pasar la plancha a alta temperatura, sella la fibra en la forma lisa y el efecto dura meses. Era barato, rápido y muy efectivo."),
    ("destacado", "Que un alisado sea «sin formol» no lo convierte automáticamente en inofensivo. Lo importante es que te digan con qué te están trabajando."),
    ("p", "El problema es que al calentarse se evapora y se respira. La Agencia Internacional para la Investigación sobre el Cáncer, que depende de la Organización Mundial de la Salud, lo clasifica como cancerígeno para las personas, y es un irritante conocido de ojos, nariz y garganta. Por eso su uso en cosméticos está restringido en buena parte del mundo y en Colombia los productos cosméticos deben tener registro sanitario del INVIMA."),
    ("h2", "Cómo reconocerlo en un salón"),
    ("ul", ["Un olor penetrante y punzante, distinto del olor a producto de peluquería.",
            "Ojos que lloran o arden, tuyos o de quien te atiende.",
            "Humo blanco o vapor denso al pasar la plancha.",
            "Que te pidan ponerte tapabocas, o que abran ventanas y prendan ventiladores.",
            "Garganta raspada o tos durante o después del servicio."]),
    ("p", "Ninguna de estas señales prueba nada por sí sola: un salón puede ventilar por costumbre. Pero varias juntas sí dicen algo."),
    ("h2", "Qué preguntar antes de empezar"),
    ("ul", ["¿Qué producto van a usar y puedo ver el envase y la etiqueta?",
            "¿Tiene registro sanitario del INVIMA?",
            "¿Libera formaldehído al calentarse? Algunos ingredientes no se llaman formol pero lo liberan con el calor.",
            "Si estás embarazada o lactando, dilo antes y pregunta si ese producto es apto.",
            "¿Con qué temperatura se plancha y cuánto dura el servicio?"]),
    ("p", "Y una advertencia honesta: que un alisado sea «sin formol» no lo convierte automáticamente en inofensivo. Hay alternativas sin formol que también tienen sus cuidados. Lo importante es que te digan con qué te están trabajando y por qué."),
    ("aviso", "Esta entrada es informativa y no sustituye la valoración de un profesional. Si tienes una condición médica o dudas sobre un producto, consúltalo con tu médico."),
   ]),

 dict(slug="que-es-un-head-spa", seo="Qué es un head spa o spa capilar", foto="FOTO-B02",
   titulo="Qué es un head spa o spa capilar, y en qué se diferencia de un lavado",
   resumen="La diferencia está en el tiempo, el masaje y en dónde se pone el foco: el cuero cabelludo, no el largo.",
   desc="Qué es un head spa o spa capilar, de dónde viene y en qué se diferencia de un lavado de salón. Duración, masaje y foco en el cuero cabelludo.",
   servicios=[("/servicios/head-spa/", "Ver los head spa de BRAVA")],
   cuerpo=[
    ("p", "Un head spa —o spa capilar, que es el mismo servicio con nombre en español— es un tratamiento largo centrado en el cuero cabelludo, no en el largo del cabello. Un lavado de salón dura unos minutos y busca dejarte el cabello limpio; un head spa dura entre cuarenta y cinco y noventa minutos, incluye masaje y trabaja sobre la piel de la cabeza."),
    ("h2", "De dónde viene"),
    ("p", "La práctica se popularizó en Japón, donde el cuidado del cuero cabelludo es una categoría propia dentro de la peluquería, y de ahí salió el nombre «head spa». En los últimos años se extendió a salones de toda América Latina, a veces con el nombre traducido y a veces no."),
    ("destacado", "Un lavado atiende el largo y las puntas. Un spa capilar atiende la piel de donde nace el cabello."),
    ("h2", "En qué se diferencia de un lavado"),
    ("ul", ["<strong>El tiempo.</strong> Un lavado son minutos. Un head spa se mide en decenas de minutos, porque el producto necesita reposar y el masaje necesita ritmo.",
            "<strong>El masaje.</strong> No es el enjabonado rápido: es un trabajo manual sobre el cuero cabelludo, con presión y recorrido.",
            "<strong>El foco.</strong> Un lavado atiende el largo y las puntas. Un head spa atiende la piel de donde nace el cabello.",
            "<strong>El diagnóstico previo.</strong> Suele empezar mirando el estado del cuero cabelludo para decidir qué se aplica."]),
    ("h2", "Para quién tiene sentido"),
    ("p", "Suele buscarlo quien siente el cuero cabelludo graso o tenso, quien carga mucho estrés en la cabeza y el cuello, o quien simplemente quiere una hora de desconexión. También quien usa mucho producto de peinado y acumula residuo."),
    ("aviso", "Un head spa es un servicio cosmético y de bienestar, no un tratamiento médico. No diagnostica ni trata enfermedades del cuero cabelludo. Si tienes picor persistente, heridas, descamación fuerte o caída marcada, eso lo tiene que ver un dermatólogo."),
   ]),

 dict(slug="cada-cuanto-alisado", seo="Cada cuánto hacerse un alisado", foto="FOTO-B03",
   titulo="Cada cuánto puedes hacerte un alisado sin maltratar el pelo",
   resumen="No lo marca el calendario: lo marca la raíz nueva que te va creciendo.",
   desc="Cada cuánto repetir un alisado sin maltratar el pelo: lo marca la raíz nueva, no el calendario. Qué hacer entre una vez y la siguiente.",
   servicios=[("/servicios/alisados/", "Ver los alisados de BRAVA"),
              ("/servicios/tratamientos/", "Ver los tratamientos de fibra")],
   cuerpo=[
    ("p", "No lo marca el calendario, lo marca tu raíz. El cabello crece alrededor de un centímetro al mes, así que lo que define cuándo repetir no es «cada tantos meses», sino cuánta raíz nueva sin tratar tienes. Cuando llevas dos o tres centímetros de crecimiento —entre dos y tres meses para la mayoría— es cuando tiene sentido volver a mirarlo."),
    ("h2", "Por qué la raíz manda"),
    ("p", "Un alisado actúa sobre el cabello que toca. El cabello que ya salió tratado sigue tratado: no «se le va» el efecto de forma pareja, sino que va quedando atrás mientras la raíz empuja cabello nuevo con su forma original. Por eso a los dos meses se ve el contraste entre la raíz y el largo."),
    ("destacado", "No lo marca el calendario: lo marca cuánta raíz nueva sin tratar tienes."),
    ("h2", "El riesgo de volver a aplicar sobre cabello ya tratado"),
    ("p", "Si se aplica producto de nuevo sobre todo el largo, el cabello que ya estaba tratado recibe una segunda pasada que no necesitaba. Eso es lo que se llama sobreprocesar: la fibra acumula tratamiento y calor, y puede volverse quebradiza, perder elasticidad y romperse, sobre todo en las puntas."),
    ("p", "La forma de evitarlo es trabajar sobre todo la raíz nueva y dejar el largo con lo que necesite, que casi nunca es lo mismo. Eso exige mirar el cabello antes, no aplicar por rutina."),
    ("h2", "Qué hacer entre una vez y la siguiente"),
    ("ul", ["Espaciar el calor. La plancha y el secador a temperatura alta desgastan la fibra que ya pasó por un proceso.",
            "Usar protector térmico siempre que vayas a aplicar calor.",
            "Lavar con productos suaves y sin exceso de fricción.",
            "Tratamientos de hidratación y nutrición entre servicios, que es justo lo que sostiene la fibra mientras esperas.",
            "No encadenar procesos químicos sin dejar descansar el cabello entre uno y otro."]),
    ("aviso", "Los tiempos de esta entrada son orientativos. Cuánto crece tu cabello y cómo lo tolera depende de cada persona."),
   ]),

 dict(slug="caida-del-pelo-que-es-normal", seo="Caída del pelo: qué es normal", foto="FOTO-B04",
   titulo="Se te está cayendo el pelo: qué es normal y qué no",
   resumen="Perder entre 50 y 100 cabellos al día entra dentro de lo normal. Lo que importa es el patrón.",
   desc="Cuánta caída de pelo es normal y qué señales merecen atención. Causas frecuentes no médicas y cuándo consultar a un dermatólogo.",
   servicios=[("/servicios/caida/", "Ver los protocolos de caída y fortalecimiento")],
   cuerpo=[
    ("p", "Perder entre cincuenta y cien cabellos al día es normal: el cabello tiene un ciclo y siempre hay una parte que se está cayendo para dar paso a cabello nuevo. Ver cabellos en el cepillo, en la almohada o en la ducha no significa por sí solo que tengas un problema. Lo que importa no es la cantidad suelta, sino el patrón."),
    ("h2", "Señales que sí merecen atención"),
    ("ul", ["Pérdida a mechones, no cabello suelto repartido.",
            "La coronilla que se ve más clara o el cuero cabelludo que empieza a transparentarse.",
            "Picor persistente, descamación fuerte, enrojecimiento o heridas.",
            "Entradas que avanzan rápido en pocas semanas o meses.",
            "Zonas sin cabello con bordes definidos."]),
    ("p", "Si te reconoces en alguna de estas, lo que toca no es un tratamiento cosmético: toca una consulta."),
    ("destacado", "Lo que importa no es la cantidad de cabello suelto, sino el patrón."),
    ("h2", "Causas frecuentes que no son médicas"),
    ("ul", ["<strong>Estrés.</strong> Un pico fuerte de estrés puede disparar una caída que aparece semanas después del episodio, no el mismo día.",
            "<strong>Posparto.</strong> Es muy común y suele ser pasajero: el embarazo retiene cabello que después se cae todo junto.",
            "<strong>Alimentación.</strong> Dietas muy restrictivas o carencias pueden reflejarse en el cabello.",
            "<strong>Peinados muy tensos.</strong> Colas, trenzas o extensiones que tiran de la raíz de forma sostenida pueden dañar el folículo con el tiempo."]),
    ("h2", "Cuándo ver a un dermatólogo"),
    ("p", "Siempre que la caída sea repentina, por zonas, acompañada de molestias en la piel, o simplemente cuando te preocupe y quieras una respuesta. Un dermatólogo o un tricólogo puede examinar el cuero cabelludo, pedir exámenes si hace falta y decirte qué está pasando. Ningún servicio de peluquería puede hacer eso."),
    ("aviso", "BRAVA es un estudio de cuidado capilar cosmético y preventivo. No diagnosticamos ni tratamos enfermedades, y no prometemos frenar la caída. Nuestros protocolos de esta categoría trabajan el entorno del cuero cabelludo desde lo cosmético. Si hay una causa médica detrás, el sitio correcto es la consulta."),
   ]),

 dict(slug="alisado-keratina-botox-capilar", seo="Alisado, keratina y botox capilar", foto="FOTO-B05",
   titulo="Alisado, keratina y botox capilar: en qué se diferencian",
   resumen="Uno cambia la forma del cabello. Los otros dos cambian cómo se ve y cómo se siente.",
   desc="Diferencias reales entre alisado, keratina y botox capilar: cuál cambia la forma del pelo, cuál solo su apariencia y cuánto dura cada uno.",
   servicios=[("/servicios/alisados/", "Ver los alisados de BRAVA"),
              ("/servicios/tratamientos/", "Ver los tratamientos de fibra")],
   cuerpo=[
    ("p", "La diferencia de fondo es una: el alisado cambia la forma del cabello; la keratina y el llamado botox capilar no. Estos dos rellenan y sellan la fibra, así que el cabello se ve más liso porque pesa más y tiene menos frizz, pero conserva su forma natural. En cuanto se va el producto, vuelve a ondularse."),
    ("h2", "El alisado"),
    ("p", "Trabaja sobre la estructura del cabello para relajar o eliminar la onda, y el efecto se mantiene en el cabello tratado hasta que crece raíz nueva. Es el único de los tres que transforma la forma, y por eso es el que más cuidado exige al elegirlo y al repetirlo."),
    ("destacado", "El alisado cambia la forma del cabello. La keratina y el botox capilar cambian cómo se ve."),
    ("h2", "La keratina"),
    ("p", "La keratina es la proteína de la que está hecho el cabello. Un tratamiento de keratina aporta proteína y sella la cutícula: deja el cabello más manejable, con brillo y menos frizz. No rompe ni reconstruye la forma; la disimula. Se va poco a poco, lavado a lavado."),
    ("h2", "El botox capilar"),
    ("p", "Aquí hay que aclarar algo: el botox capilar no tiene absolutamente nada que ver con la toxina botulínica ni con las inyecciones estéticas. Es un nombre comercial. Se trata de una mascarilla de alta concentración que rellena las zonas dañadas de la fibra con activos hidratantes y reparadores. El cabello queda más grueso al tacto y más liso a la vista, pero por relleno, no por transformación."),
    ("h2", "Cuánto dura cada uno"),
    ("ul", ["<strong>Alisado:</strong> meses, y lo que marca el final es el crecimiento de la raíz, no el desgaste.",
            "<strong>Keratina:</strong> de unas semanas a un par de meses, y se va de forma gradual con los lavados.",
            "<strong>Botox capilar:</strong> parecido a la keratina, también gradual."]),
    ("p", "Por eso no compiten entre sí: un alisado resuelve la forma y un tratamiento de fibra resuelve el estado. Muchas veces lo que hace falta no es alisar, sino reparar."),
    ("aviso", "Los nombres comerciales varían mucho entre salones y marcas. Antes de decidir, pregunta qué hace el producto concreto que te van a aplicar, no solo cómo se llama."),
   ]),
]


def ancla(t):
    """Un id legible a partir del título, para que el índice pueda enlazarlo."""
    import unicodedata
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def bloques_html(cuerpo):
    out = []
    for tipo, val in cuerpo:
        if tipo == "p":
            out.append("      <p>%s</p>" % val)
        elif tipo == "h2":
            out.append('      <h2 class="post-h2" id="%s">%s</h2>' % (ancla(val), esc(val)))
        elif tipo == "ul":
            out.append("      <ul class=\"post-lista\">\n%s\n      </ul>"
                       % "\n".join("        <li>%s</li>" % x for x in val))
        elif tipo == "destacado":
            # Sale de la columna de lectura hacia el margen: es el respiro
            # visual de la entrada.
            out.append('      <blockquote class="post-destacado"><p>%s</p></blockquote>' % esc(val))
        elif tipo == "aviso":
            out.append('      <p class="post-aviso">%s</p>' % val)
    return "\n".join(out)


def pagina_post(e):
    indice = "\n".join(
        '          <li><a href="#%s">%s</a></li>' % (ancla(v), esc(v))
        for t, v in e["cuerpo"] if t == "h2")
    # La tarjeta cierra con los dos botones de agendar, como el resto de la
    # web, y debajo un enlace de texto al servicio del que habla la entrada.
    servicios = " · ".join(
        '<a href="%s">%s</a>' % (enlace(x), esc(y)) for x, y in e["servicios"])
    arch = e["foto"].lower()

    cuerpo = '''<!-- ══════════════════════════ ENTRADA ══════════════════════════ -->
<section class="seccion post" id="post">
  <div class="wrap">
    <nav class="migas" aria-label="Dónde estás">
      <a href="@@BASE@@">Inicio</a><span aria-hidden="true">·</span>
      <a href="@@BASE@@blog/">Blog</a><span aria-hidden="true">·</span>
      <span aria-current="page">%s</span>
    </nav>

    <header class="post-cab">
      <h1 class="post-t">%s</h1>
      <p class="post-entradilla">%s</p>
    </header>

    <figure class="post-portada" data-foto="%s" data-ratio="3:2"
            data-archivo="@@BASE@@assets/img/%s.webp"
            data-alt="Ilustración de la entrada: %s">
      <span class="trama" aria-hidden="true"></span><span class="foto-tag">%s</span>
    </figure>

    <div class="post-marco">
      <aside class="post-indice" aria-label="Secciones de la entrada">
        <p class="post-indice-t">En esta entrada</p>
        <ol>
%s
        </ol>
      </aside>

      <article class="post-cuerpo">
%s
      </article>
    </div>

    <aside class="post-servicio">
      <span class="trama trama-fondo" aria-hidden="true"></span>
      <div class="post-servicio-in">
        <p class="eyebrow">Si esto te suena</p>
        <h2 class="post-servicio-t">Lo vemos en tu diagnóstico</h2>
        <p class="post-servicio-x">Miramos la condición real de tu fibra y tu cuero cabelludo antes de proponerte nada.</p>
        <div class="post-servicio-btns">
          <a class="btn btn-acento" href="https://bravahairlab.site.agendapro.com/co" data-agenda>Agendar en línea</a>
          <a class="btn btn-wa" href="https://wa.me/573205830720" data-wa-simple>Escribir por WhatsApp</a>
        </div>
        <p class="post-servicio-enlace">%s</p>
      </div>
    </aside>

    <p class="volver-fam"><a href="@@BASE@@blog/">← Todas las entradas</a></p>
  </div>
</section>
''' % (esc(e["titulo"]), esc(e["titulo"]), esc(e["resumen"]),
       e["foto"], arch, esc(e["titulo"]), e["foto"],
       indice, bloques_html(e["cuerpo"]), servicios)
    titulo = "%s · BRAVA Hair Lab" % e["seo"]
    return pagina(titulo, e["desc"], cuerpo, "/blog/")


def pagina_blog():
    """El índice del blog: una tarjeta por entrada, con la foto arriba y debajo
    el título y la entradilla. Los huecos FOTO-B01 a FOTO-B05 son propios del
    blog y van marcados como el resto de la web hasta que lleguen las fotos."""
    tarjetas = []
    for e in ENTRADAS:
        arch = e["foto"].lower()
        tarjetas.append(
            '''      <a class="post-tarjeta" href="%s">
        <span class="post-foto" data-foto="%s" data-ratio="3:2"
              data-archivo="@@BASE@@assets/img/%s.webp"
              data-alt="Ilustración de la entrada: %s">
          <span class="trama" aria-hidden="true"></span><span class="foto-tag">%s</span>
        </span>
        <span class="post-cuerpo-t">
          <span class="post-fila-t">%s</span>
          <span class="post-fila-x">%s</span>
          <span class="post-fila-mas">Leer</span>
        </span>
      </a>''' % (enlace("/blog/%s/" % e["slug"]), e["foto"], arch,
                 esc(e["titulo"]), e["foto"], esc(e["titulo"]), esc(e["resumen"])))
    cuerpo = '''<!-- ══════════════════════════ BLOG ══════════════════════════ -->
<section class="seccion blog" id="blog">
  <div class="wrap">
    <header class="seccion-cab">
      <p class="eyebrow reveal">Blog</p>
      <h1 class="titulo titulo-c" data-split="lines">Salud capilar,<br><em>explicada sin humo.</em></h1>
      <p class="parrafo centro reveal">Lo que nos preguntan en el Lab, respondido de frente y sin vender nada.</p>
    </header>
    <div class="post-rejilla reveal">
%s
    </div>
  </div>
</section>

%s
''' % ("\n\n".join(tarjetas), banda_reserva("Las dudas se resuelven en el diagnóstico."))
    return pagina("Blog de salud capilar · BRAVA Hair Lab",
                  "Alisados sin formol, head spa, caída del pelo y tratamientos de fibra, "
                  "explicados de frente por BRAVA Hair Lab, en Bogotá.",
                  cuerpo, "/blog/")


def pagina_protocolo(p):
    c = categoria(p)
    d = p.get("datos") or {}
    filas = ""
    if p.get("resultado"):
        filas += "<div><dt>Resultado</dt><dd>%s</dd></div>" % esc(p["resultado"])
    if p.get("idealPara"):
        filas += "<div><dt>Indicado si</dt><dd>%s</dd></div>" % esc(p["idealPara"])
    for k, v in d.items():
        filas += "<div><dt>%s</dt><dd>%s</dd></div>" % (esc(k), esc(v))
    # Sin precio no se enseña la fila: antes salía una etiqueta "PENDIENTE:
    # precio" que es una nota interna, no algo que deba ver una clienta.
    precio = p.get("precio")
    if precio:
        filas += '<div><dt>Precio</dt><dd>%s</dd></div>' % esc(precio)

    # La frase de marca con la que la clienta cierra cada ritual. Va al final
    # de la ficha, antes de los botones: es un cierre, no un dato.
    firma = ('<p class="detalle-firma">%s</p>' % esc(p["firma"])) if p.get("firma") else ""

    # El asterisco de la duración necesita su nota, pero solo donde aparece:
    # en la lista de la categoría no se ven los datos, así que allí no va.
    hay_asterisco = ("*" in (p.get("descripcion") or "")
                     or any("*" in v for v in d.values()))
    nota = ('<p class="detalle-nota">* %s</p>' % esc(AVISOS.get("duracion", ""))
            ) if hay_asterisco and AVISOS.get("duracion") else ""

    # Los sellos del brief ("vegano", "apto en embarazo"...) van como pastillas
    # y no como una fila más de la lista: son lo que una clienta busca primero.
    # Un sello que niega se dibuja distinto de uno que autoriza: la regla es
    # del sistema, no de BioLED. Cualquier sello que empiece por "No " se
    # marca como negación, así que las exclusiones que vengan después salen
    # bien sin tocar el código.
    sellos = ""
    if p.get("sellos"):
        sellos = ('<ul class="detalle-sellos">%s</ul>'
                  % "".join('<li%s>%s</li>'
                            % (' class="sello-no"' if x.strip().lower().startswith("no ") else "",
                               esc(x))
                            for x in p["sellos"]))

    incluye = ""
    if p.get("incluye"):
        incluye = ('<p class="detalle-sub">Incluye</p><ul class="detalle-lista">%s</ul>'
                   % "".join("<li>%s</li>" % esc(i) for i in p["incluye"]))
    # Bloques con título propio. Lab Shots los necesita: es el único servicio
    # que se vende por suscripción y sus cuatro partes —qué es, por qué
    # sumarlo, el cronograma y la membresía— tienen que leerse por separado.
    if p.get("bloques"):
        incluye += "".join(
            '<div class="detalle-bloque"><p class="detalle-sub">%s</p>%s%s</div>'
            % (esc(b["titulo"]),
               ('<p class="detalle-bloque-intro">%s</p>' % esc(b["intro"])) if b.get("intro") else "",
               ('<ul class="detalle-lista">%s</ul>' % "".join("<li>%s</li>" % esc(i) for i in b["items"]))
               if b.get("items") else "")
            for b in p["bloques"])
    # Los avisos que empiezan por "PENDIENTE:" son notas internas para la
    # clienta del proyecto, no texto para una visitante: no se publican. Se
    # quedan en el catálogo, que es donde tienen que seguir haciendo de
    # recordatorio.
    av = (p.get("avisoEspecial") or "").strip()
    aviso = '<p class="detalle-aviso">%s</p>' % esc(av) if av and not av.upper().startswith("PENDIENTE") else ""
    # porQue es la frase editorial que explica la elección; en la ficha va
    # etiquetada para que no parezca una línea suelta.
    porque = ('<p class="detalle-porque"><strong>Por qué este protocolo:</strong> %s</p>'
              % esc(p["porQue"])) if p.get("porQue") else ""

    lista_datos = ('<dl class="detalle-datos">%s</dl>' % filas) if filas else ""

    cod = p.get("foto") or ""
    figura = ('<figure class="arco detalle-fig" data-foto="%s" data-ratio="%s"'
              ' data-archivo="@@BASE@@assets/img/%s.webp"'
              ' data-alt="Protocolo %s. %s">'
              '<span class="trama" aria-hidden="true"></span>'
              '<span class="foto-tag">%s</span></figure>'
              % (esc(cod), c["ratio"], cod.lower(), esc(p["nombre"]),
                 esc(c["nombre"]), esc(cod)))
    # La marca (FIBER / SCALP) sigue apareciendo, ahora como apunte dentro de la
    # ficha y no como ruta de navegación.
    marca = ('<p class="detalle-marca">%s</p>' % esc(c["marca"])) if c["marca"] else ""

    cuerpo = '''<!-- ══════════════════════════ PROTOCOLO ══════════════════════════ -->
<section class="seccion protocolo" id="protocolo">
  <div class="wrap">
    <nav class="migas" aria-label="Dónde estás">
      <a href="@@BASE@@">Inicio</a><span aria-hidden="true">·</span>
      <a href="@@BASE@@servicios/">Protocolos</a><span aria-hidden="true">·</span>
      <a href="%s">%s</a><span aria-hidden="true">·</span>
      <span aria-current="page">%s</span>
    </nav>

    <article class="detalle detalle-pag">
      %s
      <div class="detalle-cuerpo">
        <p class="eyebrow reveal">%s</p>
        <h1 class="detalle-t">%s</h1>
        <p class="detalle-sub">%s</p>
        %s
        <p>%s</p>
        %s
        %s
        %s
        %s
        %s
        %s
        %s
        <div class="hero-ctas reveal">
          <a class="btn btn-acento" href="https://bravahairlab.site.agendapro.com/co" data-agenda>Agendar en línea</a>
          <a class="btn btn-wa" href="https://wa.me/573205830720" data-wa-simple>Escribir por WhatsApp</a>%s
        </div>
        <p class="volver-fam"><a href="%s">← Todos los protocolos de %s</a></p>
      </div>
    </article>
  </div>
</section>
''' % (enlace(RUTA_CAT[c["slug"]]), esc(c["nombre"]), esc(p["nombre"]),
       figura, esc(c["nombre"]), esc(p["nombre"]),
       caja(esc(p.get("subtitulo") or "")), marca, esc(p.get("descripcion") or ""),
       lista_datos, nota, sellos, incluye, porque, aviso, firma,
       ('\n          <button class="btn btn-ghost" type="button" data-abre-capa>¿Es el tuyo? Encontrar mi ritual</button>'
        if p["familia"] == "fiber-ritual" else ""),
       enlace(RUTA_CAT[c["slug"]]), esc(c["nombre"]))

    # Por debajo de 60 caracteres: si el nombre y la categoría no caben, se
    # deja solo el nombre del protocolo, que es lo que se busca.
    titulo = "%s · %s · BRAVA Hair Lab" % (p["nombre"], c["seo_cat"])
    if len(titulo) > 60:
        titulo = "%s · BRAVA Hair Lab" % p["nombre"]
    desc = (p.get("subtitulo") or "") + ". " + primera_frase(p.get("descripcion") or "")
    return pagina(titulo, desc.strip(" ."), cuerpo, RUTA_CAT[c["slug"]])


def primera_frase(t):
    i = t.find(". ")
    return t[:i + 1] if i > 0 else t


# ──────────────────── textos propios de cada página ────────────────────
def abrir(ruta):
    with codecs.open(ruta, encoding="utf-8") as f:
        return f.read()


def eje_n(protos, abordaje):
    """Cuántos protocolos hay en un eje. Sale de ABORDAJES, que es quien decide
    qué categoría va en Fiber y cuál en Scalp: contar las familias a mano se
    quedó viejo en cuanto Lab Essentials pasó a Fiber."""
    fams = {c["familia"] for c in CATEGORIAS if c["slug"] in abordaje["slugs"]}
    return len([p for p in protos if p["familia"] in fams])


def main():
    if not os.path.exists(FUENTE):
        sys.exit("Falta la plantilla: %s" % FUENTE)
    html = open(FUENTE, encoding="utf-8").read()
    global T, PROTOS
    T = trozos(html)
    T = {k: relativas(v) for k, v in T.items()}
    T["pie_nuevo"] = pie(T["pie"])

    cat = json.load(open(CATALOGO, encoding="utf-8"))
    protos = cat["protocolos"]
    PROTOS[:] = protos
    AVISOS.update(cat.get("avisos") or {})

    # Los bloques de contexto editorial. En la fuente van marcados con la
    # familia del catálogo, y cada familia es hoy una categoría, así que el
    # texto de cada una entra tal cual en su página.
    ctx = {}
    for m in re.finditer(r'<div data-contexto="([a-z-]+)">([\s\S]*?)\n      </div>', T.get("contexto", "")):
        ctx[m.group(1)] = m.group(2)

    # ── portada ──
    calcula_cifras(protos)

    escribe("/", pagina(
        "Alineación molecular y spa capilar en Bogotá · BRAVA Hair Lab",
        "Laboratorio de salud capilar en Colina Campestre, Bogotá. @@N_TOTAL@@ protocolos en @@p_CATS@@ categorías, diseñados a partir del estado real de tu fibra y tu cuero cabelludo.",
        # El orden manda: tras la banda de sellos, las cinco categorías. "Dos
        # abordajes" va detrás del antes y después, como explicación de fondo.
        "\n\n".join([T["inicio"], T["apto"], T["quienes"], T["longevidad"], T["metodo-corto"], banda_familias(protos), T["marquesina"],
                     T["resultados"], T["abordajes"], T["faq"]]),
        "/", precarga="@@BASE@@assets/img/banner-1.webp"))

    # ── el índice de servicios ──
    escribe("/servicios/", pagina_servicios(protos))

    # ── las dos páginas de eje ──
    for ancla in ("fiber", "scalp"):
        escribe(EJES[ancla]["ruta"], pagina_eje(ancla, protos))

    # ── las cinco categorías ──
    for c in CATEGORIAS:
        escribe(RUTA_CAT[c["slug"]], pagina_categoria(c, protos, ctx.get(c["familia"], "")))

    # ── las 24 fichas, cada una dentro de su categoría ──
    for p in protos:
        if not p.get("sinFicha"):
            escribe(ruta_protocolo(p), pagina_protocolo(p))

    # ── el blog ──
    escribe("/blog/", pagina_blog())
    for e in ENTRADAS:
        escribe("/blog/%s/" % e["slug"], pagina_post(e))

    # ── resultados ──
    escribe("/resultados/", pagina_resultados())

    # ── el lab ──
    escribe("/el-lab/", pagina(
        "El Lab y el método BRAVA · BRAVA Hair Lab",
        "Los dos pisos de BRAVA en Colina Campestre y los cuatro pasos del método: evaluamos, tratamos, transformamos y mantenemos.",
        # La galería "El Lab, por dentro" NO se publica por ahora. No está
        # borrada: su HTML sigue en _plantilla/pagina-unica.html y su CSS y su
        # JS (initReel) siguen en su sitio. Para volver a sacarla, se añade
        # T["galeria"] a esta lista, en el orden que se quiera.
        "\n\n".join([T["espacios"], T["metodo"], T["adn"],
                     banda_reserva("Ven a conocer el Lab. Empezamos por tu diagnóstico.")]),
        "/el-lab/"))

    # ── contacto ──
    escribe("/contacto/", pagina(
        "Contacto y reservas en Bogotá · BRAVA Hair Lab",
        # VUELVE EL VIERNES, con el botón de agenda: "Agenda tu diagnóstico en
        # BRAVA Hair Lab: reserva en línea o escríbenos por WhatsApp. Bogotá,
        # Colina Campestre."
        "Agenda tu diagnóstico en BRAVA Hair Lab: escríbenos por WhatsApp. Bogotá, Colina Campestre.",
        T["contacto"], "/contacto/"))

    print("%d direcciones generadas\n" % len(CREADAS))
    for ruta, archivo in CREADAS:
        print("  %-42s %s" % (ruta, archivo))


if __name__ == "__main__":
    main()
