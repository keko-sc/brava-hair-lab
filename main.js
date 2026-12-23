/* ══════════════════════════════════════════════════════════════════
   BRAVA HAIR LAB · main.js
   Mecanismos reutilizados del proyecto Escobar: revelados, titulares
   partidos en líneas, cifras que cuentan, nav que se compacta, capa a
   pantalla completa y WhatsApp flotante.
   Los protocolos se leen de /assets/docs/02-CATALOGO.json: ese
   archivo es el origen de los datos, aquí no hay ninguno escrito.
   ══════════════════════════════════════════════════════════════════ */
(function () {
  "use strict";

  /* WhatsApp y reservas. Un solo sitio: si cambian, cambian en toda la web. */
  var WA_NUMERO = "573205830720";          // +57 320 583 0720
  var WA_MENSAJE = "Hola, vengo de la web de BRAVA y quiero agendar mi diagnóstico.";
  /* PENDIENTE: la clienta está cambiando de software de agenda. Mientras
     tanto el botón está escondido desde styles.css, con la regla
     [data-agenda]{display:none}. Aquí va la URL nueva cuando llegue. */
  var AGENDA = "https://bravahairlab.site.agendapro.com/co";

  /* La base del sitio, en relativo. El mismo main.js lo cargan páginas que
     están a distinta profundidad (/ , /servicios/ , /servicios/x/y/), así que
     no puede llevar rutas que empiecen por "/": en una subcarpeta —GitHub
     Pages publica en /brava-hair-lab/— eso se sale del sitio y da 404.
     El generador escribe en <html data-base="../../"> lo que hay que subir. */
  var BASE = document.documentElement.getAttribute("data-base") || "";

  var RUTA = BASE + "assets/docs/02-CATALOGO.json";

  /* Las categorías de servicio. Es la misma agrupación que usa
     tools/generar_paginas.py: la familia del catálogo manda y esto solo la
     traduce a la dirección. Si las dos listas se separan, los enlaces del
     buscador dejan de coincidir con las páginas generadas. */
  var CATEGORIA = {
    "fiber-alineacion": "alisados",
    "fiber-aminoacidos": "reposicion-aminoacidos",
    "fiber-bravatox":   "bravatox",
    "fiber-ritual":     "tratamientos",
    "scalp-experiencia": "head-spa",
    "scalp-rootlounge": "caida",
    "scalp-ons":        "scalp-ons",
    "addon":            "complementarios"
  };
  /* Tres protocolos se escriben en la dirección distinto de como se llaman en
     el catálogo. El id sigue mandando para identificarlos. */
  var TROZO = { "reforce": "re-force", "reconnect": "re-connect", "split-ends": "puntas" };

  function rutaProtocolo(p) {
    var c = CATEGORIA[p.familia];
    if (!c) return null;                       // sin categoría no hay página: no se inventa
    // Los sistemas de alineación no tienen ficha: viven en una fila de su
    // categoría, así que el enlace va a esa fila.
    if (p.sinFicha) return BASE + "servicios/" + c + "/#" + (TROZO[p.id] || p.id);
    return BASE + "servicios/" + c + "/" + (TROZO[p.id] || p.id) + "/";
  }
  var CAT = null;

  var q  = function (s, r) { return (r || document).querySelector(s); };
  var qa = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var reducido = matchMedia("(prefers-reduced-motion: reduce)").matches;

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function safe(fn, n) { try { fn(); } catch (e) { if (window.console) console.warn("[" + n + "]", e); } }
  function frase1(t) { if (!t) return ""; var i = t.indexOf(". "); return i > 0 ? t.slice(0, i + 1) : t; }

  /* ═══════════ 1 · El menú: altura real medida, no estimada ═══════════ */
  function initNav() {
    var nav = q("[data-nav]");
    if (!nav) return;

    var medir = function () {
      var h = Math.round(nav.getBoundingClientRect().height);
      if (h > 0) {
        document.documentElement.style.setProperty("--nav-real", h + "px");
        // Encima de la portada ya solo está el menú: la banda de aviso
        // se fue al final de la página.
        document.documentElement.style.setProperty("--tope", h + "px");
      }
      // La portada se ajusta para que la primera pantalla termine en la
      // banda de sellos completa y la tira de nombres quede por debajo.
      var banda = q("#apto");
      if (banda) {
        var bh = Math.round(banda.getBoundingClientRect().height);
        if (bh > 0) document.documentElement.style.setProperty("--banda-h", bh + "px");
      }
    };
    medir();
    if (window.ResizeObserver) new ResizeObserver(medir).observe(nav);
    window.addEventListener("resize", medir);
    window.addEventListener("load", medir);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(medir);

    var marcar = function () {
      nav.classList.toggle("is-fija", window.scrollY > 24);
      medir();
    };
    marcar();
    window.addEventListener("scroll", marcar, { passive: true });

    var burger = q("[data-burger]"), menu = q("[data-menu]");
    if (!burger || !menu) return;
    function abrir(si) {
      burger.setAttribute("aria-expanded", String(si));
      if (si) {
        menu.hidden = false;
        requestAnimationFrame(function () { menu.classList.add("is-abierto"); });
      } else {
        menu.classList.remove("is-abierto");
        setTimeout(function () { if (burger.getAttribute("aria-expanded") === "false") menu.hidden = true; }, 400);
      }
    }
    burger.addEventListener("click", function () { abrir(burger.getAttribute("aria-expanded") !== "true"); });
    qa("a, button", menu).forEach(function (a) { a.addEventListener("click", function () { abrir(false); }); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") abrir(false); });
  }

  /* ═══════════ 1 bis · El desplegable de Servicios ═══════════
     Las cinco categorías con sus protocolos dentro. En escritorio se abre al
     pasar el cursor y también al pulsar, para que funcione con teclado y con
     pantalla táctil. Se cierra con Escape, al pulsar fuera y al salir el foco.
     En celular no interviene: allí el menú usa el acordeón de <details>, que
     no necesita JS. */
  function initDesplegable() {
    var caja = q("[data-desplegable]"); if (!caja) return;
    var boton = q("[data-desp-boton]", caja), panel = q("[data-desp-panel]", caja);
    if (!boton || !panel) return;
    var cerrar_t = null;

    /* El panel va centrado bajo el botón. Si al centrarlo se saldría por un
       borde, se corre lo justo para dejar aire a los dos lados. El ajuste va
       en --desp-x, que el CSS suma al translateX del centrado. */
    var AIRE = 16;
    function recolocar() {
      panel.style.setProperty("--desp-x", "0px");
      var r = panel.getBoundingClientRect(), x = 0;
      if (r.left < AIRE) x = AIRE - r.left;
      else if (r.right > window.innerWidth - AIRE) x = (window.innerWidth - AIRE) - r.right;
      if (x) panel.style.setProperty("--desp-x", Math.round(x) + "px");
    }

    function abrir(si) {
      clearTimeout(cerrar_t);
      boton.setAttribute("aria-expanded", String(si));
      if (si) {
        panel.hidden = false;
        recolocar();
        requestAnimationFrame(function () { panel.classList.add("is-abierto"); });
      } else {
        panel.classList.remove("is-abierto");
        // Se espera a que acabe el atenuado antes de esconderlo del todo; si
        // mientras tanto se ha vuelto a abrir, no se toca.
        cerrar_t = setTimeout(function () {
          if (boton.getAttribute("aria-expanded") === "false") panel.hidden = true;
        }, 260);
      }
    }
    function abierto() { return boton.getAttribute("aria-expanded") === "true"; }

    boton.addEventListener("click", function () { abrir(!abierto()); });

    var espera = null;
    window.addEventListener("resize", function () {
      if (!abierto()) return;
      clearTimeout(espera); espera = setTimeout(recolocar, 120);
    });

    // El cursor solo manda donde de verdad hay cursor: en una pantalla táctil
    // el hover se dispara con el primer toque y el panel se abriría solo.
    if (window.matchMedia && window.matchMedia("(hover:hover) and (min-width:901px)").matches) {
      caja.addEventListener("mouseenter", function () { abrir(true); });
      caja.addEventListener("mouseleave", function () { abrir(false); });
    }

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && abierto()) { abrir(false); boton.focus(); }
    });
    document.addEventListener("click", function (e) {
      if (abierto() && !caja.contains(e.target)) abrir(false);
    });
    caja.addEventListener("focusout", function (e) {
      if (abierto() && !caja.contains(e.relatedTarget)) abrir(false);
    });
    // Al navegar a otra página desde el panel no tiene sentido dejarlo abierto.
    qa("a", panel).forEach(function (a) {
      a.addEventListener("click", function () { abrir(false); });
    });
  }

  /* ═══════════ 1 ter · La rejilla de resultados ═══════════
     Cada tarjeta enseña su foto. Las marcadas como vídeo comprueban primero
     que el archivo exista: si está, la tarjeta se vuelve pulsable y abre el
     vídeo en la capa a pantalla completa; si no, el play se queda como marca
     del hueco y no hay clic muerto. Es la misma comprobación por HEAD que ya
     usaba la galería. */
  function initResultados() {
    var rej = q("[data-resultados]"); if (!rej) return;
    var capa = q("#capa-video");

    qa(".res-foto", rej).forEach(function (hueco) {
      montarFoto(hueco);
      var vid = hueco.getAttribute("data-video");
      if (!vid || !capa) return;
      fetch(vid, { method: "HEAD" }).then(function (r) {
        if (!r.ok) throw new Error("sin vídeo");
        hueco.classList.add("hay-video");
        hueco.setAttribute("role", "button");
        hueco.setAttribute("tabindex", "0");
        hueco.setAttribute("aria-label", "Ver el vídeo de " + textoDeLaTarjeta(hueco));
        hueco.addEventListener("click", function () { abrirVideo(vid, hueco); });
        hueco.addEventListener("keydown", function (e) {
          if (e.key === "Enter" || e.key === " ") { e.preventDefault(); abrirVideo(vid, hueco); }
        });
      }).catch(function () { /* sin vídeo: la tarjeta se queda como foto */ });
    });

    function textoDeLaTarjeta(hueco) {
      var t = hueco.parentNode.querySelector(".res-protocolo");
      return t ? t.textContent.trim() : "este resultado";
    }

    function abrirVideo(vid, hueco) {
      capa.innerHTML =
        '<button class="capa-x" type="button" data-cierra aria-label="Cerrar"></button>' +
        '<div class="capa-scroll"><div class="capa-in"><div class="capa-video-caja">' +
        '<video src="' + esc(vid) + '" controls autoplay playsinline ' +
        'aria-label="' + esc(textoDeLaTarjeta(hueco)) + '"></video>' +
        "</div></div></div>";
      abrirCapa(capa);
    }
  }

  /* ═══════════ 2 · Titulares partidos en líneas ═══════════ */
  function partirLineas(el) {
    var nodos = [], grupos = [], texto = el.innerHTML;
    el.dataset.original = texto;
    // Cada palabra a un span para medir dónde rompe la línea
    el.innerHTML = el.textContent.replace(/\s+/g, " ").trim()
      .split(" ").map(function (p) { return '<i class="w">' + esc(p) + "</i>"; }).join(" ");
    // <br> explícitos del HTML original se respetan partiendo por ellos
    if (/<br\s*\/?>/i.test(texto)) {
      el.innerHTML = texto.split(/<br\s*\/?>/i).map(function (tr) {
        return '<span class="ln"><span class="ln-i">' + tr.trim() + "</span></span>";
      }).join("\n");
      return;
    }
    nodos = qa(".w", el);
    var arriba = null, actual = null;
    nodos.forEach(function (n) {
      var t = Math.round(n.offsetTop);
      if (arriba === null || Math.abs(t - arriba) > 4) { arriba = t; actual = []; grupos.push(actual); }
      actual.push(n.textContent);
    });
    el.innerHTML = grupos.map(function (g, i) {
      return '<span class="ln"><span class="ln-i">' + esc(g.join(" ")) + (i < grupos.length - 1 ? "\n" : "") + "</span></span>";
    }).join("");
  }
  function initSplit() { qa("[data-split]").forEach(function (el) { safe(function () { partirLineas(el); }, "split"); }); }

  /* ═══════════ 3 · Revelados, escalonados y cifras ═══════════ */
  function contar(el) {
    if (!el || el.dataset.contando) return;
    el.dataset.contando = "1";
    var fin = parseInt(el.getAttribute("data-count"), 10) || 0, ini = performance.now();
    (function paso(t) {
      var p = Math.min(1, (t - ini) / 1100);
      el.textContent = String(Math.round(fin * (1 - Math.pow(1 - p, 3))));
      if (p < 1) requestAnimationFrame(paso); else el.textContent = String(fin);
    })(ini);
  }
  function initReveals() {
    var objetivos = qa(".reveal, [data-split], [data-count], [data-escalonado]");
    if (!objetivos.length) return;
    function mostrar(el) {
      el.classList.add("is-visible");
      if (el.hasAttribute("data-split")) el.classList.add("is-in");
      if (el.hasAttribute("data-count")) contar(el);
    }
    if (!("IntersectionObserver" in window)) { objetivos.forEach(mostrar); return; }
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { mostrar(e.target); io.unobserve(e.target); } });
    }, { threshold: 0.05, rootMargin: "0px 0px -5% 0px" });
    objetivos.forEach(function (el) { io.observe(el); });
    // Red de seguridad: pase lo que pase, a los 4 s está todo visible
    setTimeout(function () { objetivos.forEach(mostrar); }, 4000);
  }

  /* ═══════════ 4 · Huecos de foto
     Cada hueco apunta a un archivo. Si el archivo existe, la foto lo
     rellena. Sustituir una foto = dejar el archivo en su sitio. ═══════ */
  /* Antes esto probaba el archivo con new Image() y el src se asignaba de
     inmediato: el navegador se descargaba los veintitantos huecos de golpe y
     el loading="lazy" llegaba tarde, cuando la imagen ya estaba en memoria.
     Ahora el <img> entra en el DOM con sus atributos puestos ANTES del src,
     así que la carga diferida la decide el navegador de verdad. El hueco que
     no tenga archivo se queda con la trama: el onerror retira la imagen. */
  function esDelHero(fig) { return !!(fig.closest && fig.closest("[data-escenas]")); }

  function montarFoto(fig) {
    if (fig.dataset.probado === "si") return;
    var archivo = fig.getAttribute("data-archivo");
    if (!archivo) return;
    fig.dataset.probado = "si";

    var img = document.createElement("img");
    img.alt = "";                                  // hasta que cargue no anuncia nada
    img.decoding = "async";
    if (esDelHero(fig)) {
      // La portada se ve de entrada: no tiene sentido diferirla.
      img.loading = "eager";
      img.setAttribute("fetchpriority", "high");
    } else {
      img.loading = "lazy";
    }
    img.addEventListener("load", function () {
      // El texto descriptivo vive en data-alt, no en title: como title el
      // navegador lo enseñaba en un globo al pasar el cursor y ahí salían las
      // notas internas del guion de fotos.
      img.alt = fig.getAttribute("data-alt") || "";
      fig.classList.add("llena");
      document.dispatchEvent(new CustomEvent("foto-lista", { detail: fig }));
    });
    img.addEventListener("error", function () {
      // Hueco todavía sin foto: fuera la imagen, se queda la trama de marca.
      if (img.parentNode) img.parentNode.removeChild(img);
      fig.dataset.probado = "";
    });
    fig.insertBefore(img, fig.firstChild);
    img.src = archivo;                             // el src, lo último
  }
  function initFotos() { qa("[data-foto]").forEach(montarFoto); }

  /* ═══════════ 5 · Capas a pantalla completa ═══════════
     El estado vive aquí. Ojo con scrollY: el archivo va en modo estricto y
     window.scrollY es de solo lectura, así que si esta declaración falta,
     asignarlo lanza excepción y la capa no llega a abrirse. */
  var capaActiva = null, focoPrevio = null, scrollY = 0;
  /* Las capas se apilan: desde el catálogo se abre la ficha encima y al
     cerrarla se vuelve al catálogo. Solo al cerrar la última se devuelve
     el scroll de la página. */
  var pila = [];

  function abrirCapa(capa) {
    if (!capa) return;
    if (capaActiva && capaActiva !== capa) {
      var debajo = capaActiva;
      pila.push(debajo);
      debajo.classList.remove("esta-abierta");
      setTimeout(function () { if (pila.indexOf(debajo) !== -1) debajo.hidden = true; }, 320);
    } else if (!capaActiva) {
      focoPrevio = document.activeElement;
      scrollY = window.scrollY;
      document.body.style.top = -scrollY + "px";
      document.body.classList.add("capa-abierta");
    }
    capa.hidden = false;
    requestAnimationFrame(function () { capa.classList.add("esta-abierta"); });
    capaActiva = capa;
    var x = q(".capa-x", capa); if (x) x.focus();
  }
  function cerrarCapa() {
    if (!capaActiva) return;
    var capa = capaActiva;
    capa.classList.remove("esta-abierta");
    setTimeout(function () { if (capaActiva !== capa) capa.hidden = true; }, 320);

    var debajo = pila.pop();
    if (debajo) {                       // vuelve a la capa que había debajo
      capaActiva = debajo;
      debajo.hidden = false;
      requestAnimationFrame(function () { debajo.classList.add("esta-abierta"); });
      var xb = q(".capa-x", debajo); if (xb) xb.focus();
      return;
    }
    capaActiva = null;
    setTimeout(function () { capa.hidden = true; }, 320);
    document.body.classList.remove("capa-abierta");
    document.body.style.top = "";
    window.scrollTo(0, scrollY);
    if (focoPrevio && focoPrevio.focus) focoPrevio.focus();
  }
  document.addEventListener("keydown", function (e) {
    if (!capaActiva) return;
    if (e.key === "Escape") { e.preventDefault(); cerrarCapa(); return; }
    if (capaActiva.id === "capa-protocolo") {
      if (e.key === "ArrowRight") { e.preventDefault(); moverDetalle(1); }
      if (e.key === "ArrowLeft")  { e.preventDefault(); moverDetalle(-1); }
    }
  });
  document.addEventListener("click", function (e) {
    if (!e.target.closest) return;
    if (e.target.closest("[data-capa-cerrar]")) cerrarCapa();
    var f = e.target.closest("[data-detalle]");
    if (f) moverDetalle(parseInt(f.getAttribute("data-detalle"), 10));
  });

  /* ═══════════ 7 · Catálogo ═══════════ */
  var PESTANAS = { fiber: ["fiber-alineacion", "fiber-aminoacidos", "fiber-bravatox", "fiber-ritual"], scalp: ["scalp-rootlounge", "scalp-experiencia", "scalp-ons"], addon: ["addon"] };
  /* La proporción del hueco de foto de cada grupo. El guion de cada uno —qué
     se fotografía y con qué encuadre— vive en el documento de fotos, no aquí:
     antes viajaba en este objeto y acababa en el atributo title, o sea en un
     globo al pasar el cursor, que es justo lo que advierte el comentario de
     montarFoto. */
  var GRUPO_FOTO = {
    "fiber-alineacion":  { r: "4:5" },
    "fiber-aminoacidos": { r: "4:5" },
    "fiber-bravatox":    { r: "4:5" },
    "fiber-ritual":      { r: "1:1" },
    "scalp-experiencia": { r: "3:2" },
    "scalp-rootlounge":  { r: "4:5" },
    "scalp-ons":         { r: "1:1" },
    "addon":             { r: "1:1" }
  };
  var NOMBRE_GRUPO = {
    "fiber-alineacion": "BRAVA FIBER · Alineación Molecular",
    "fiber-aminoacidos": "BRAVA FIBER · Reposición de Aminoácidos",
    "fiber-bravatox": "BRAVA FIBER · BRAVATOX",
    "fiber-ritual": "BRAVA FIBER · The Ritual Menu",
    "scalp-rootlounge": "BRAVA SCALP · Root Lounge",
    "scalp-experiencia": "BRAVA SCALP · Protocolos en cabina",
    "scalp-ons": "BRAVA SCALP · Scalp-ons",
    "addon": "Add-Ons"
  };
  var NOMBRE_FAMILIA = { fiber: "BRAVA FIBER", scalp: "BRAVA SCALP", addon: "Add-Ons" };
  var famActiva = "fiber";

  function protocolo(id) { return CAT.protocolos.filter(function (p) { return p.id === id; })[0] || null; }
  /* Igual que en el generador: los subtítulos van en mayúsculas por hoja de
     estilo y "pH" no puede salir como "PH". */
  function caja(s) {
    return esc(s).replace(/pH/g, '<span class="caja-propia">pH</span>');
  }
  function figuraHTML(p, clase) {
    var g = GRUPO_FOTO[p.familia] || { r: "1:1" };
    // data-alt, como en las páginas que escribe el generador: montarFoto lo
    // pasa al alt de la imagen cuando carga.
    return '<figure class="' + (clase || "arco-sm") + '" data-foto="' + esc(p.foto) + '" data-ratio="' + esc(g.r) + '"' +
      ' data-archivo="' + BASE + 'assets/img/' + esc(String(p.foto).toLowerCase()) + '.webp"' +
      ' data-alt="' + esc("Protocolo " + p.nombre + ". " + (NOMBRE_GRUPO[p.familia] || "")) + '">' +
      '<span class="trama" aria-hidden="true"></span><span class="foto-tag">' + esc(p.foto) + '</span></figure>';
  }
  function datoCorto(p) {
    var d = p.datos || {}, k = Object.keys(d);
    if (d["Duración"]) return d["Duración"];
    if (d["Duración estimada"]) return d["Duración estimada"];
    if (d["Frecuencia recomendada"]) return "Cada ciclo";
    return k.length ? String(d[k[0]]).split("·")[0].trim().slice(0, 26) : "";
  }
  function tarjetaHTML(p) {
    var corto = datoCorto(p);
    return '<button class="tarjeta' + (p.destacado ? " tarjeta-destacada" : "") + '" type="button" data-protocolo="' + esc(p.id) + '">' +
      '<span class="tarjeta-top"><span class="tarjeta-nombre">' + esc(p.nombre) + '</span>' +
      (corto ? '<span class="tarjeta-meta">' + esc(corto) + '</span>' : '') + '</span>' +
      '<span class="tarjeta-sub">' + caja(p.subtitulo || "") + '</span>' +
      '<span class="tarjeta-txt">' + esc(frase1(p.descripcion)) + '</span>' +
      (p.idealPara ? '<span class="tarjeta-para"><span class="tarjeta-para-et">Indicado si</span> ' + esc(frase1(p.idealPara)) + '</span>' : '') +
      '<span class="tarjeta-mas">Ver el protocolo</span>' +
    '</button>';
  }

  /* ── El catálogo entero, dentro de la capa ──
     En la página solo queda el bloque de entrada. Aquí van las tres familias
     en píldoras y, debajo, sus protocolos en tarjetas. */
  function construirCatalogoCapa() {
    var capa = q("#capa-catalogo"); if (!capa || !CAT) return;
    capa.innerHTML =
      '<header class="capa-cab">' +
        '<p class="capa-marca">El catálogo · ' + CAT.protocolos.length + ' protocolos</p>' +
        '<button class="capa-x" type="button" data-capa-cerrar aria-label="Cerrar el catálogo">' +
          '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>' +
        '</button></header>' +
      '<div class="capa-scroll"><div class="capa-dentro">' +
        '<nav class="fam-tabs" role="tablist" aria-label="Familias de protocolo">' +
          Object.keys(PESTANAS).map(function (f) {
            var n = CAT.protocolos.filter(function (p) { return PESTANAS[f].indexOf(p.familia) !== -1; }).length;
            return '<button class="fam" type="button" role="tab" data-fam="' + f + '"' +
              ' aria-selected="' + (f === famActiva) + '" aria-controls="cat-panel">' +
              esc(NOMBRE_FAMILIA[f]) + ' <span>' + n + '</span></button>';
          }).join("") +
        '</nav>' +
        '<div class="cat-panel" id="cat-panel" role="tabpanel" data-cat-panel></div>' +
      '</div></div>';
    pintarFamilia(famActiva);
  }
  function pintarFamilia(f) {
    if (!PESTANAS[f]) return;
    famActiva = f;
    qa("#capa-catalogo .fam").forEach(function (b) {
      b.setAttribute("aria-selected", String(b.getAttribute("data-fam") === f));
    });
    var panel = q("[data-cat-panel]"); if (!panel) return;
    panel.innerHTML = PESTANAS[f].map(function (g) {
      var ps = CAT.protocolos.filter(function (p) { return p.familia === g; });
      if (!ps.length) return "";
      return '<div class="cat-bloque">' +
        '<p class="cat-bloque-t">' + esc((NOMBRE_GRUPO[g] || g).split(" · ").pop()) +
          '<span>' + ps.length + '</span></p>' +
        '<div class="tarjetas">' + ps.map(tarjetaHTML).join("") + "</div></div>";
    }).join("");
    var s = q("#capa-catalogo .capa-scroll"); if (s) s.scrollTop = 0;
  }

  function montarCatalogo() {
    construirCatalogoCapa();
    document.addEventListener("click", function (e) {
      if (!e.target.closest) return;
      var fam = e.target.closest("#capa-catalogo .fam");
      if (fam) { pintarFamilia(fam.getAttribute("data-fam")); return; }
      var t = e.target.closest("[data-protocolo]");
      if (t) abrirDetalle(t.getAttribute("data-protocolo"));
    });
  }

  /* Detalle en capa, con flechas */
  var lista = [], indice = 0;
  function abrirDetalle(id) {
    var p = protocolo(id); if (!p) return;
    var fams = PESTANAS[famActiva] || [];
    if (fams.indexOf(p.familia) === -1) {
      Object.keys(PESTANAS).forEach(function (k) { if (PESTANAS[k].indexOf(p.familia) !== -1) fams = PESTANAS[k]; });
    }
    lista = CAT.protocolos.filter(function (x) { return fams.indexOf(x.familia) !== -1; });
    indice = lista.map(function (x) { return x.id; }).indexOf(id);
    if (indice < 0) indice = 0;
    pintarDetalle();
    abrirCapa(q("#capa-protocolo"));
  }
  function moverDetalle(paso) {
    if (!lista.length) return;
    indice = (indice + paso + lista.length) % lista.length;
    pintarDetalle();
  }
  /* El contexto editorial del grupo —la ciencia, las ideas, los avisos, los
     descansos— ya no ocupa la sección: se lee aquí, plegado, al abrir
     cualquier protocolo de ese grupo. */
  function contextoHTML(familia) {
    var fuente = q('[data-contexto="' + familia + '"]');
    if (!fuente) return "";
    return '<details class="detalle-ctx"><summary>Sobre ' + esc(NOMBRE_GRUPO[familia] || "este grupo") +
      "</summary><div class=\"detalle-ctx-in\">" + fuente.innerHTML + "</div></details>";
  }

  function pintarDetalle() {
    var capa = q("#capa-protocolo"), p = lista[indice];
    if (!capa || !p) return;
    var d = p.datos || {}, dl = "";
    if (p.resultado) dl += "<div><dt>Resultado</dt><dd>" + esc(p.resultado) + "</dd></div>";
    if (p.idealPara) dl += "<div><dt>Ideal para</dt><dd>" + esc(p.idealPara) + "</dd></div>";
    Object.keys(d).forEach(function (k) { dl += "<div><dt>" + esc(k) + "</dt><dd>" + esc(d[k]) + "</dd></div>"; });
    dl += '<div><dt>Precio</dt><dd><span class="pendiente">PENDIENTE: precio</span></dd></div>';

    capa.innerHTML =
      '<header class="capa-cab">' +
        '<p class="capa-marca">' + esc(NOMBRE_GRUPO[p.familia] || "Protocolo") + '</p>' +
        '<button class="capa-x" type="button" data-capa-cerrar aria-label="Cerrar">' +
          '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>' +
        '</button></header>' +
      '<div class="capa-scroll"><div class="capa-dentro"><article class="detalle">' +
        figuraHTML(p, "arco detalle-fig") +
        '<div class="detalle-cuerpo">' +
          '<h2 class="detalle-t" tabindex="-1">' + esc(p.nombre) + '</h2>' +
          '<p class="detalle-sub">' + caja(p.subtitulo || "") + '</p>' +
          '<p>' + esc(p.descripcion) + '</p>' +
          '<dl class="detalle-datos">' + dl + '</dl>' +
          (p.incluye && p.incluye.length
            ? '<p class="detalle-sub">Incluye</p><ul class="detalle-lista">' +
              p.incluye.map(function (i) { return "<li>" + esc(i) + "</li>"; }).join("") + "</ul>" : "") +
          (p.avisoEspecial ? '<p class="detalle-aviso">' + esc(p.avisoEspecial) + "</p>" : "") +
        '</div></article>' + contextoHTML(p.familia) + '</div></div>' +
      '<div class="capa-pie"><span class="capa-indice">' + (indice + 1) + " / " + lista.length + '</span>' +
        '<span class="capa-nav">' +
          '<button class="capa-flecha" type="button" data-detalle="-1">← Anterior</button>' +
          '<button class="capa-flecha" type="button" data-detalle="1">Siguiente →</button>' +
        '</span></div>';
    initFotos();
    var h = q(".detalle-t", capa); if (h) h.focus({ preventScroll: true });
    var s = q(".capa-scroll", capa); if (s) s.scrollTop = 0;
  }

  /* ═══════════ 8 · Encontrar mi ritual ═══════════
     El buscador solo elige entre los 8 rituales (familia fiber-ritual) y
     solo se abre desde la página de Rituales y desde sus fichas. Los textos
     de las preguntas y de cada "por qué" están en el catálogo, en
     buscador_rituales; aquí va solo la lógica, que sigue el criterio del
     book (págs. 80-96):
       · el daño manda: SOS → Genesis; moderado → Core, sea cual sea la molestia
       · con la fibra sana o con desgaste leve decide lo que se nota:
           seco      → Aqua si hay químicos; si no, por grosor (Velvet, Aqua, Bounce)
           opaco     → Crystal si hay color; si no, Velvet (fino) o Aqua
           quiebre   → Re:Force
           pesado    → Detox 360
           prevenir  → Re:Force
       · "me voy a decolorar pronto" suma Genesis como escudo
     Siempre hay un ritual principal y como mucho dos más: nunca una
     pantalla vacía. */
  var BR = null;                               // CAT.buscador_rituales
  var sel = {}, paso = "1", PASOS = [];
  var recomendado = "";

  function pregunta(id) { return (BR.preguntas || []).filter(function (p) { return p.id === id; })[0]; }
  function etiquetaR(preg, id) {
    var p = pregunta(preg); if (!p) return id;
    var o = p.opciones.filter(function (x) { return x.id === id; })[0];
    return o ? o.label : id;
  }
  function porque(k) { return (BR.porque || {})[k] || ""; }

  function calcularRitual(s) {
    var q = (s.quimica || []).filter(function (x) { return x !== "ninguno"; });
    var hayQuimica = q.some(function (x) { return x === "tinte" || x === "decoloracion" || x === "alisado"; });
    var hayColor = q.some(function (x) { return x === "tinte" || x === "decoloracion"; });
    var lista = [];                            // [{id, porque}] en orden; el primero es el principal
    var pon = function (id, k) {
      if (lista.some(function (x) { return x.id === id; })) return;
      lista.push({ id: id, porque: porque(k) });
    };
    var porGrosor = function () {
      if (s.grosor === "fino") pon("velvet", "velvet");
      else if (s.grosor === "grueso") pon("bounce", "bounce");
      else pon("aqua", "aqua");
    };

    if (s.estado === "sos") {
      pon("genesis", "genesis_sos");
    } else if (s.estado === "moderado") {
      pon("core", "core");
      if (s.molestia === "seco") pon("aqua", hayQuimica ? "aqua_quimica" : "aqua");
      if (s.molestia === "opaco" && hayColor) pon("crystal", "crystal_despues");
      if (s.molestia === "pesado") pon("detox-360", "detox");
    } else {
      switch (s.molestia) {
        case "seco":
          if (hayQuimica) pon("aqua", "aqua_quimica");
          porGrosor();
          break;
        case "opaco":
          if (hayColor || q.indexOf("alisado") !== -1) {
            pon("crystal", "crystal");
            if (s.estado === "leve") pon("reforce", "reforce");
          }
          if (s.grosor === "fino") pon("velvet", "velvet"); else pon("aqua", "aqua_opaco");
          if (s.grosor === "grueso") pon("bounce", "bounce");
          break;
        case "quiebre":
          pon("reforce", "reforce");
          if (s.grosor === "fino") pon("velvet", "velvet");
          break;
        case "pesado":
          pon("detox-360", "detox");
          if (s.grosor === "fino") pon("velvet", "velvet"); else pon("aqua", "aqua");
          break;
        default:                               // prevenir
          pon("reforce", "reforce_prevenir");
          if (hayColor) pon("crystal", "crystal");
          pon("detox-360", "detox_tambien");
      }
    }
    if (q.indexOf("pronto") !== -1) pon("genesis", "genesis_escudo");

    return lista.slice(0, 3).map(function (x) {
      var p = protocolo(x.id);
      return p ? { p: p, porque: x.porque } : null;
    }).filter(Boolean);
  }

  function mensajeWA(marcados) {
    var l = ["Hola BRAVA Hair Lab. Usé el buscador de rituales de la web.", ""];
    (BR.preguntas || []).forEach(function (p) {
      var v = sel[p.id];
      if (p.multiple) {
        v = (v || []).filter(function (x) { return x !== "ninguno"; });
        l.push(p.guia + ": " + (v.length ? v.map(function (x) { return etiquetaR(p.id, x); }).join(", ") : "Ninguno"));
      } else if (v) l.push(p.guia + ": " + etiquetaR(p.id, v));
    });
    l.push("");
    if (marcados.length) { l.push("Me interesan estos rituales:"); marcados.forEach(function (n) { l.push("· " + n); }); }
    else if (recomendado) l.push("El buscador me recomendó: " + recomendado);
    l.push("", "Quiero agendar mi diagnóstico.");
    return l.join("\n");
  }
  function enlaceWA(t) { return "https://wa.me/" + WA_NUMERO + "?text=" + encodeURIComponent(t || WA_MENSAJE); }

  function opcionHTML(preg, o) {
    return '<button class="opcion" type="button" data-eje="' + esc(preg) + '" data-valor="' + esc(o.id) + '">' +
      '<span class="opcion-txt">' + esc(o.label) + '</span><span class="opcion-marca" aria-hidden="true"></span></button>';
  }

  function construirBuscador() {
    var capa = q("#capa-buscador"); if (!capa) return;
    BR = CAT.buscador_rituales;
    if (!BR || !BR.preguntas) return;
    var P = BR.preguntas;
    PASOS = P.map(function (p, i) { return String(i + 1); }).concat("r");
    P.forEach(function (p) { sel[p.id] = p.multiple ? [] : null; });

    capa.innerHTML =
      '<header class="capa-cab">' +
        '<p class="capa-marca">✦ Encontrar mi ritual</p>' +
        '<ol class="capa-guia">' + P.map(function (p, i) {
          return '<li data-guia="' + (i + 1) + '"' + (i ? "" : ' aria-current="step"') + '><span aria-hidden="true">' + (i + 1) + "</span> " + esc(p.guia) + "</li>";
        }).join("") + "</ol>" +
        '<button class="capa-x" type="button" data-capa-cerrar aria-label="Cerrar el buscador">' +
          '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>' +
        '</button></header>' +
      '<div class="capa-scroll"><div class="capa-dentro">' +
        P.map(function (p, i) {
          var n = i + 1, ultimo = n === P.length;
          return '<section class="paso-c" data-paso="' + n + '"' + (i ? " hidden" : "") + ">" +
            (i ? '<button class="volver" type="button" data-ir="' + (n - 1) + '">← Volver</button>' : "") +
            '<h2 class="capa-titulo" tabindex="-1">' + esc(p.titulo) + "</h2>" +
            '<p class="capa-sub">' + (i ? "" : "Cuatro preguntas para saber cuál de nuestros " + CAT.protocolos.filter(function (x) { return x.familia === "fiber-ritual"; }).length + " rituales necesita tu cabello. ") + esc(p.sub) + "</p>" +
            '<div class="opciones">' + p.opciones.map(function (o) { return opcionHTML(p.id, o); }).join("") + "</div>" +
            (ultimo ? '<div class="capa-acciones"><button class="btn btn-acento" type="button" data-ver disabled>Ver mi ritual</button></div>' : "") +
          "</section>";
        }).join("") +
        '<section class="paso-c" data-paso="r" hidden></section>' +
      "</div></div>" +
      '<div class="capa-pie"><span>' + esc(BR.cierre || "") + "</span></div>";
    capa.addEventListener("click", alClicar);
  }

  function irAPaso(p) {
    paso = p;
    qa("#capa-buscador .paso-c").forEach(function (s) { s.hidden = s.getAttribute("data-paso") !== p; });
    var n = PASOS.indexOf(p);
    qa("#capa-buscador .capa-guia li").forEach(function (li, i) {
      li.classList.toggle("hecho", i < n);
      if (i === n) li.setAttribute("aria-current", "step"); else li.removeAttribute("aria-current");
    });
    var s = q("#capa-buscador .capa-scroll"); if (s) s.scrollTop = 0;
    var h = q('#capa-buscador .paso-c[data-paso="' + p + '"] .capa-titulo');
    if (h) h.focus({ preventScroll: true });
  }

  function alClicar(ev) {
    var t = ev.target;
    var ir = t.closest("[data-ir]"); if (ir) { irAPaso(ir.getAttribute("data-ir")); return; }
    var op = t.closest(".opcion");
    if (op) {
      var eje = op.getAttribute("data-eje"), val = op.getAttribute("data-valor"), p = pregunta(eje);
      if (p && p.multiple) {
        var L = sel[eje];
        if (val === "ninguno") sel[eje] = L.indexOf("ninguno") === -1 ? ["ninguno"] : [];
        else { L = L.filter(function (c) { return c !== "ninguno"; }); var i = L.indexOf(val); if (i === -1) L.push(val); else L.splice(i, 1); sel[eje] = L; }
        qa('#capa-buscador .opcion[data-eje="' + eje + '"]').forEach(function (b) {
          b.classList.toggle("elegida", sel[eje].indexOf(b.getAttribute("data-valor")) !== -1);
        });
        var ver = q("#capa-buscador [data-ver]"); if (ver) ver.disabled = !sel[eje].length;
        return;
      }
      sel[eje] = val;
      qa('#capa-buscador .opcion[data-eje="' + eje + '"]').forEach(function (b) { b.classList.toggle("elegida", b === op); });
      var n = BR.preguntas.indexOf(p) + 1;
      if (n < BR.preguntas.length) setTimeout(function () { irAPaso(String(n + 1)); }, reducido ? 0 : 170);
      return;
    }
    if (t.closest("[data-ver]")) { mostrarResultado(); return; }
    if (t.closest("[data-reiniciar]")) {
      BR.preguntas.forEach(function (p) { sel[p.id] = p.multiple ? [] : null; });
      qa("#capa-buscador .opcion").forEach(function (b) { b.classList.remove("elegida"); });
      var v = q("#capa-buscador [data-ver]"); if (v) v.disabled = true;
      irAPaso("1"); return;
    }
    var item = t.closest(".res-item");
    if (item && t.tagName !== "INPUT" && !t.closest("a")) {
      var c = item.querySelector("input");
      if (c) { c.checked = !c.checked; }
    }
    if (item) { var ci = item.querySelector("input"); if (ci) item.classList.toggle("elegido", ci.checked); refrescarWA(); }
  }

  function itemHTML(r, marcado) {
    var p = r.p, u = rutaProtocolo(p);
    return '<div class="res-item' + (marcado ? " elegido" : "") + '">' +
      '<label class="res-cab"><input type="checkbox" data-nombre="' + esc(p.nombre) + '"' + (marcado ? " checked" : "") + ">" +
      '<span><span class="res-nombre">' + esc(p.nombre) + '</span><span class="res-sub">' + esc(p.subtitulo || "") + "</span></span></label>" +
      (r.porque ? '<p class="res-porque"><strong>Por qué te lo recomendamos:</strong> ' + esc(r.porque) + "</p>" : "") +
      (u ? '<a class="res-ficha" href="' + u + '">Ver la ficha de ' + esc(p.nombre) + "</a>" : "") +
      "</div>";
  }

  function refrescarWA() {
    var wa = q("[data-wa-buscador]"); if (!wa) return;
    var marcados = qa("#capa-buscador .res-item input:checked").map(function (i) { return i.getAttribute("data-nombre"); });
    var txt = mensajeWA(marcados);
    wa.setAttribute("href", enlaceWA(txt));
    var caja = q("[data-wa-msg]"); if (caja) { caja.hidden = false; caja.textContent = txt; }
  }

  function mostrarResultado() {
    var lista = calcularRitual(sel), panel = q('#capa-buscador .paso-c[data-paso="r"]');
    if (!panel || !lista.length) return;
    recomendado = lista[0].p.nombre;
    var resumen = ["molestia", "grosor", "estado"].map(function (k) { return etiquetaR(k, sel[k]); }).join(" · ");
    var html = '<p class="res-et">Tu ritual</p>' +
      '<h2 class="res-titulo capa-titulo" tabindex="-1">' + esc(lista[0].p.nombre) + "</h2>" +
      '<p class="capa-sub">' + esc(resumen) + "</p>" +
      '<div class="res-lista">' + itemHTML(lista[0], true) + "</div>";
    if (lista.length > 1) {
      html += '<div class="bloque-res"><h3>También te puede servir</h3><div class="res-lista">' +
        lista.slice(1).map(function (r) { return itemHTML(r, false); }).join("") + "</div></div>";
    }
    html += '<div class="wa-caja"><h3>Agenda tu diagnóstico</h3>' +
      '<p class="res-que">Marca los rituales que te interesan y armamos el mensaje con tus respuestas.</p>' +
      '<div class="capa-acciones">' +
        '<a class="btn btn-wa" href="#" target="_blank" rel="noopener" data-wa-buscador>Escribir por WhatsApp</a>' +
        '<button class="volver" type="button" data-reiniciar>← Empezar de nuevo</button>' +
      "</div><pre class=\"wa-msg\" data-wa-msg hidden></pre></div>";
    panel.innerHTML = html;
    refrescarWA();
    irAPaso("r");
  }

  function initBotones() {
    document.addEventListener("click", function (e) {
      var c = e.target.closest && e.target.closest("[data-abre-catalogo]");
      if (c) { e.preventDefault(); if (CAT) abrirCapa(q("#capa-catalogo")); return; }
      var b = e.target.closest && e.target.closest("[data-abre-capa]");
      if (!b) return;
      e.preventDefault();
      if (!CAT || !BR) return;
      abrirCapa(q("#capa-buscador"));
      irAPaso(paso === "r" ? "r" : "1");
    });
  }

  /* ═══════════ 9 · WhatsApp y reservas ═══════════ */
  function initWA() {
    // Todos los enlaces de WhatsApp de la página salen de aquí: mismo
    // número y mismo mensaje, y siempre en pestaña nueva.
    qa("[data-wa-simple]").forEach(function (a) {
      a.setAttribute("href", enlaceWA(WA_MENSAJE));
      a.setAttribute("target", "_blank");
      a.setAttribute("rel", "noopener");
    });
    // Lo mismo con la reserva en línea.
    qa("[data-agenda]").forEach(function (a) {
      a.setAttribute("href", AGENDA);
      a.setAttribute("target", "_blank");
      a.setAttribute("rel", "noopener");
    });
    // El botón flotante aparece al pasar la portada
    var fl = q(".wa-flotante"), hero = q(".hero");
    if (!fl || !hero) return;
    if (!("IntersectionObserver" in window)) { fl.classList.add("se-ve"); return; }
    new IntersectionObserver(function (es) {
      fl.classList.toggle("se-ve", !es[0].isIntersecting);
    }, { threshold: 0 }).observe(hero);
  }

  /* ═══════════ 10 bis · La galería "El Lab, por dentro" ═══════════
     Dos marcos quietos, uno al lado del otro. No se mueven, no giran y no
     cambian de tamaño: lo único que cambia es la imagen de dentro. Las
     cuatro parejas se relevan con el scroll y cada una aguanta el
     equivalente a una pantalla entera antes de dar paso a la siguiente.
     Por qué no se bloquea ni se secuestra el scroll: los marcos se quedan
     con position:sticky, que es del navegador, y GSAP solo LEE la posición
     de scroll (scrub) para cruzar las opacidades. No hay pin, ni listeners
     de rueda, ni scroll programado.
     Sin GSAP o con movimiento reducido, la sección se queda "suelta": las
     ocho una debajo de otra, sin sticky. */
  function initReel() {
    var caja = q("[data-reel]"), escena = q("[data-escena-reel]");
    if (!caja || !escena) return;
    var marcos = qa("[data-marco]", escena);
    var tomas = qa(".reel-toma", escena);
    if (!marcos.length || !tomas.length) return;

    /* ── Cada hueco: primero vídeo, si no imagen ── */
    tomas.forEach(function (hueco) {
      var vid = hueco.getAttribute("data-video");
      if (!vid) { montarFoto(hueco); return; }
      fetch(vid, { method: "HEAD" }).then(function (r) {
        if (!r.ok) throw new Error("sin vídeo");
        var v = document.createElement("video");
        v.src = vid; v.muted = true; v.loop = true; v.playsInline = true;
        v.setAttribute("muted", ""); v.setAttribute("playsinline", "");
        v.preload = "metadata"; v.tabIndex = -1;
        v.setAttribute("aria-label", hueco.getAttribute("data-alt") || "");
        hueco.insertBefore(v, hueco.firstChild);
        hueco.classList.add("llena", "es-video");
        mirarVideo(v);
      }).catch(function () { montarFoto(hueco); });
    });

    function mirarVideo(v) {
      if (reducido || !("IntersectionObserver" in window)) return;
      new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (e.isIntersecting) { var pr = v.play(); if (pr && pr.catch) pr.catch(function () {}); }
          else v.pause();
        });
      }, { threshold: .25 }).observe(v);
    }

    if (!window.gsap || !window.ScrollTrigger || !gsap.matchMedia) {
      caja.classList.add("suelto");
      return;
    }
    gsap.registerPlugin(ScrollTrigger);

    gsap.matchMedia()
      .add("(prefers-reduced-motion: reduce)", function () {
        caja.classList.add("suelto");
        return function () { caja.classList.remove("suelto"); };
      })
      .add("(prefers-reduced-motion: no-preference)", function () {
        /* El ritmo, en unidades de la línea de tiempo:
             espera 1,00 · cambio 0,25 · espera 1,00 · cambio 0,25 …
           Cuatro esperas y tres cambios = 4,75. El recorrido de la sección
           son 560vh menos el alto de la escena (~94vh), así que una espera
           sale a ~98vh: una pantalla entera, como se pidió. */
        var ESPERA = 1, CAMBIO = .25;
        var tl = gsap.timeline({
          defaults: { ease: "power1.inOut" },
          scrollTrigger: {
            trigger: caja, start: "top top", end: "bottom bottom",
            scrub: true, invalidateOnRefresh: true
          }
        });

        marcos.forEach(function (marco) {
          var fotos = qa(".reel-toma", marco);
          gsap.set(fotos, { opacity: 0 });
          if (fotos[0]) gsap.set(fotos[0], { opacity: 1 });
          fotos.forEach(function (f, k) {
            if (k === 0) return;
            var en = k * (ESPERA + CAMBIO) - CAMBIO;   // donde empieza el cambio
            // La que se va: se funde y sube un poco dentro del marco.
            tl.to(fotos[k - 1], { opacity: 0, duration: CAMBIO }, en);
            // La que entra: se funde desde un poco más abajo.
            // Solo se funde: sin el desplazamiento vertical que llevaba antes.
            tl.fromTo(f, { opacity: 0 },
                         { opacity: 1, duration: CAMBIO }, en);
          });
        });
        // La última pareja también aguanta su pantalla entera antes del final.
        tl.to({}, { duration: ESPERA }, 3 * (ESPERA + CAMBIO) + ESPERA - ESPERA);

        return function () {
          tl.scrollTrigger && tl.scrollTrigger.kill();
          tl.kill();
          gsap.set(tomas, { clearProps: "opacity,transform" });
        };
      });
  }


  /* ═══════════ 11 · Sin parallax en las fotos ═══════════
     Aquí había un parallax que movía la imagen dentro de su marco entre el
     -5 % y el +5 % de su alto. Pero la imagen mide justo lo que el marco
     (object-fit:cover, inset:0), así que al desplazarla se destapaba el
     borde y la foto salía cortada por arriba o por abajo. Para que un
     parallax así funcione la imagen tiene que ser MÁS ALTA que su marco;
     como no lo es, las fotos se quedan quietas. */

  /* ═══════════ 11 bis · El cruce de los dos pisos ═══════════
     El Piso 1 sale hacia arriba mientras el Piso 2 entra desde abajo; se
     solapan un momento y el segundo acaba cubriendo al primero. El scroll
     es el nativo: los dos bloques van con position:sticky y GSAP solo
     desplaza y atenúa enganchado al scroll (scrub), sin pin ni bloqueo.
     Solo en escritorio y solo si no se ha pedido menos movimiento. */
  /* ═══════════ 11 bis · El relevo de las tres familias ═══════════
     En la portada, BRAVA FIBER, BRAVA SCALP y Add-Ons se relevan al bajar,
     uno por pantalla. Es el mismo mecanismo que el cruce de pisos: el
     apilado lo hace position:sticky desde el CSS, así que el scroll sigue
     siendo el del navegador —no se bloquea, no se secuestra y no hay pin de
     ningún tipo—. GSAP solo añade el desplazamiento y el atenuado,
     enganchados al scroll (scrub).
     Solo en escritorio y solo si el usuario no ha pedido menos movimiento;
     en celular los tres quedan uno debajo de otro, sin relevo. */
  function initFamilias() {
    var caja = q("[data-familias]"); if (!caja) return;
    var bloques = qa(".fam-bloque", caja);
    if (bloques.length < 2 || reducido || !window.gsap || !window.ScrollTrigger) return;
    if (!gsap.matchMedia) return;
    gsap.registerPlugin(ScrollTrigger);

    gsap.matchMedia().add("(min-width:1081px)", function () {
      caja.classList.add("cruce");
      // Los reveals mueven el mismo transform que vamos a animar: aquí
      // estorban, así que los bloques entran ya visibles.
      bloques.forEach(function (el) { el.classList.remove("reveal"); el.classList.add("is-visible"); });

      var tweens = [];
      bloques.forEach(function (bloque, i) {
        // Las fotos no se mueven: ni entran desplazadas, ni escalan, ni hacen
        // parallax. Aquí la banda entraba desde el lado con un xPercent y un
        // scale de 1.06; se quitó entero.
        var sig = bloques[i + 1];
        if (!sig) return;
        // Ventana del relevo: desde que el siguiente asoma por abajo hasta que
        // se ha colocado en su sitio.
        var ventana = { trigger: sig, start: "top bottom", end: "top 18%", scrub: true };
        // El relevo lo hace el apilado con position:sticky, no una
        // transformación: los bloques se tapan unos a otros por posición.
        // Ni escala ni desplazamiento, porque eso movía también la foto de
        // dentro. Solo queda el atenuado del que se va, que no es movimiento,
        // y espera a que de verdad se estén solapando: si no, el de abajo se
        // ve apagado cuando todavía está solo en pantalla.
        tweens.push(gsap.to(bloque, {
          opacity: .3, ease: "none",
          scrollTrigger: { trigger: sig, start: "top 62%", end: "top 20%", scrub: true }
        }));
      });

      return function () {
        tweens.forEach(function (t) {
          t.scrollTrigger && t.scrollTrigger.kill(); t.kill();
        });
        gsap.set(bloques, { clearProps: "all" });
        gsap.set(qa(".fam-bloque-fig", caja), { clearProps: "all" });
        bloques.forEach(function (el) { el.classList.add("reveal"); });
        caja.classList.remove("cruce");
      };
    });
  }


  function initPisos() {
    var caja = q("[data-pisos]"); if (!caja) return;
    var pisos = qa(".piso", caja);
    if (pisos.length < 2 || reducido || !window.gsap || !window.ScrollTrigger) return;
    if (!gsap.matchMedia) return;
    gsap.registerPlugin(ScrollTrigger);

    var uno = pisos[0], dos = pisos[1];
    gsap.matchMedia().add("(min-width:1081px)", function () {
      caja.classList.add("cruce");
      // Los reveals mueven el mismo transform que vamos a animar: aquí
      // estorban, así que los dos pisos entran ya visibles.
      pisos.forEach(function (el) { el.classList.remove("reveal"); el.classList.add("is-visible"); });
      // El alto lo manda el CSS y es el mismo para los dos, así que el
      // segundo tapa al primero entero sin que haya que igualarlos aquí.
      // Antes se igualaban en píxeles desde el JS y el valor se quedaba
      // viejo al cambiar de tamaño la ventana.

      // El cruce lo hace el apilado con position:sticky: un piso tapa al otro
      // por posición, sin transformarse. Se quitaron la escala y el
      // desplazamiento porque movían también la foto de dentro.
      // El atenuado espera a que de verdad se estén solapando: si no, el
      // primero se ve apagado cuando todavía está solo en pantalla.
      var apaga = gsap.to(uno, {
        opacity: .3, ease: "none",
        scrollTrigger: { trigger: dos, start: "top 62%", end: "top 20%", scrub: true }
      });

      return function () {
        [apaga].forEach(function (t) {
          t.scrollTrigger && t.scrollTrigger.kill(); t.kill();
        });
        gsap.set(pisos, { clearProps: "all" });
        pisos.forEach(function (el) { el.classList.add("reveal"); });
        caja.classList.remove("cruce");
      };
    });
  }


  /* ═══════════ 12 · El carrusel de banners de la portada ═══════════
     Cuatro banners que se funden. Cambia cada 5 s.
     Se detiene al pasar el cursor por encima y al entrar el foco del
     teclado, para que nadie pierda de vista lo que está leyendo o a punto
     de pulsar; el botón de pausa lo detiene del todo. Si el sistema pide
     menos movimiento, no arranca: los mandos siguen sirviendo.
     Los banners que no tocan llevan visibility:hidden desde el CSS, así
     que no se tabula a botones invisibles. */
  function initBanners() {
    var caja = q("[data-banners]"); if (!caja) return;
    var banners = qa(".ban", caja); if (banners.length < 2) return;
    var seccion = caja.parentNode;
    var puntos = qa("[data-ban-puntos] button");
    var pausa = q("[data-ban-pausa]");

    var n = 0, reloj = null, aLaVista = true, encima = false, parado = reducido;

    function pintar() {
      banners.forEach(function (b, k) { b.classList.toggle("esta-activa", k === n); });
      puntos.forEach(function (b, k) {
        if (k === n) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current");
      });
    }
    function ir(k) {
      n = ((k % banners.length) + banners.length) % banners.length;
      pintar();
    }
    function parar() { if (reloj) { clearInterval(reloj); reloj = null; } }
    function arrancar() {
      parar();
      if (parado || encima || !aLaVista) return;
      reloj = setInterval(function () { ir(n + 1); }, 5000);
    }

    puntos.forEach(function (b, k) {
      if (k >= banners.length) { var li = b.parentNode; if (li && li.parentNode) li.parentNode.removeChild(li); return; }
      b.addEventListener("click", function () { ir(k); arrancar(); });
    });
    qa("[data-ban-ir]").forEach(function (b) {
      b.addEventListener("click", function () { ir(n + parseInt(b.getAttribute("data-ban-ir"), 10)); arrancar(); });
    });
    if (pausa) {
      // Arranca pulsado si el sistema pide menos movimiento: el botón dice
      // la verdad de lo que está pasando, no lo contrario.
      pausa.setAttribute("aria-pressed", parado ? "true" : "false");
      pausa.setAttribute("aria-label", parado ? "Reanudar el carrusel" : "Pausar el carrusel");
      pausa.addEventListener("click", function () {
        parado = !parado;
        pausa.setAttribute("aria-pressed", parado ? "true" : "false");
        pausa.setAttribute("aria-label", parado ? "Reanudar el carrusel" : "Pausar el carrusel");
        arrancar();
      });
    }

    seccion.addEventListener("mouseenter", function () { encima = true; parar(); });
    seccion.addEventListener("mouseleave", function () { encima = false; arrancar(); });
    seccion.addEventListener("focusin", function () { encima = true; parar(); });
    seccion.addEventListener("focusout", function () {
      if (!seccion.contains(document.activeElement)) { encima = false; arrancar(); }
    });

    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (es) {
        aLaVista = es[0].isIntersecting;
        if (aLaVista) arrancar(); else parar();
      }, { threshold: 0 }).observe(caja);
    }

    pintar();
    arrancar();
  }

  /* ═══════════ 12 · El marco de la portada ═══════════
     Cuatro escenas que se funden. Solo rota si hay al menos dos fotos de
     verdad cargadas: cuatro tramas idénticas rotando no aportan nada, así
     que mientras falten las fotos el marco se queda quieto y los mandos
     no aparecen. No se detiene al pasar el cursor por encima: solo deja de
     rotar cuando la portada sale de la pantalla. */
  function initEscenas() {
    var caja = q("[data-escenas]"); if (!caja) return;

    // Un grupo por panel. La portada A tiene uno; la B, dos (Fiber y Scalp).
    var grupos = qa("[data-escena-grupo]", caja);
    if (!grupos.length) grupos = [caja];
    grupos = grupos.map(function (g) {
      return { raiz: g, escenas: qa(".escena", g), tag: q("[data-tag-escena]", g) };
    }).filter(function (g) { return g.escenas.length; });
    if (!grupos.length) return;

    var total = Math.min.apply(null, grupos.map(function (g) { return g.escenas.length; }));
    if (total < 2) return;

    var mandos = q("[data-mandos]"), botones = qa("[data-puntos] button");
    // Un índice por panel y un turno: la B tiene dos mitades y no deben
    // cambiar a la vez. El reloj va al doble de rápido y alterna el panel.
    // Cada panel puede arrancar en una escena distinta: así las dos
    // mitades de la B nunca muestran la misma imagen a la vez.
    var idx = grupos.map(function (g) {
      var n = parseInt(g.raiz.getAttribute("data-escena-grupo"), 10);
      return isNaN(n) ? 0 : n;
    });
    var turno = 0, reloj = null, aLaVista = true;

    function conFoto() {
      // Cuenta los índices en los que TODOS los paneles tienen foto
      var n = 0;
      for (var k = 0; k < total; k++) {
        var todos = grupos.every(function (g) { return g.escenas[k].classList.contains("llena"); });
        if (todos) n++;
      }
      return n;
    }
    function puedeRotar() { return !reducido && conFoto() >= 2; }

    function pintar(gi) {
      var g = grupos[gi], n = idx[gi];
      g.escenas.forEach(function (e, k) { e.classList.toggle("esta-activa", k === n); });
      if (g.tag) {
        g.tag.textContent = g.escenas[n].getAttribute("data-foto") || "";
        g.tag.parentNode.hidden = g.escenas[n].classList.contains("llena");
      }
      if (gi === 0) {
        botones.forEach(function (b, k) {
          if (k === n) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current");
        });
      }
    }
    function avanzar(gi, paso) {
      idx[gi] = ((idx[gi] + paso) % total + total) % total;
      pintar(gi);
    }
    /* Movimiento manual: mueve los dos, pero cada uno desde donde estaba,
       así el desfase se mantiene. */
    var arranque = idx.slice();   // el desfase de partida, para no perderlo
    function ir(n) {
      grupos.forEach(function (g, gi) {
        var base = (typeof n === "number" ? n + arranque[gi] : idx[gi]);
        idx[gi] = ((base % total) + total) % total;
        pintar(gi);
      });
    }
    function mover(paso) {
      grupos.forEach(function (g, gi) { avanzar(gi, paso); });
    }
    function parar() { clearInterval(reloj); reloj = null; }
    function arrancar() {
      parar();
      if (!puedeRotar() || !aLaVista) return;
      // 3,2 s por panel: con dos paneles el reloj late cada 1,6 s y va
      // alternando, así cada uno cambia cada 3,2 s pero nunca a la vez.
      reloj = setInterval(function () {
        avanzar(turno % grupos.length, 1);
        turno++;
      }, 3200 / grupos.length);
    }
    function revisar() {
      var hay = conFoto() >= 2;
      if (mandos) mandos.hidden = !hay;
      if (hay) arrancar(); else { parar(); ir(0); }
    }
    document.addEventListener("foto-lista", revisar);

    // Sobran los puntos que no correspondan a ninguna escena
    botones.forEach(function (b, k) {
      if (k >= total) { var li = b.parentNode; if (li && li.parentNode) li.parentNode.removeChild(li); return; }
      b.addEventListener("click", function () { ir(k); arrancar(); });
    });
    botones = qa("[data-puntos] button");
    qa("[data-escena-ir]").forEach(function (b) {
      b.addEventListener("click", function () { mover(parseInt(b.getAttribute("data-escena-ir"), 10)); arrancar(); });
    });

    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (es) {
        aLaVista = es[0].isIntersecting;
        if (aLaVista) arrancar(); else parar();
      }, { threshold: 0 }).observe(caja);
    }
    ir(0);
    revisar();
  }

  /* ═══════════ 13 · Marquesina con los nombres del catálogo ═══════════ */
  function initMarquesina() {
    var pista = q("[data-marquesina]");
    if (!pista || !CAT || !CAT.protocolos) return;
    var nombres = CAT.protocolos.map(function (p) { return p.nombre; });
    var tanda = nombres.map(function (n) {
      return "<span>" + esc(n) + '</span><i aria-hidden="true">✦</i>';
    }).join("");
    pista.innerHTML = tanda + tanda;   // duplicada: el bucle no da tirones
  }

  /* ═══════════ 13b · La banda de sellos, en bucle ═══════════
     Se duplican los siete sellos y la tira se mueve media vuelta: al llegar
     al 50 % el dibujo es idéntico al del principio, así que el salto no se
     ve. El duplicado va con aria-hidden para que un lector de pantalla no
     lea catorce sellos donde hay siete.
     La duración sale del ancho real a 26 px/s: con una duración fija, en una
     pantalla ancha la tira iría al doble de rápido y los sellos dejarían de
     leerse. Se recalcula al cambiar el tamaño de la ventana. */
  function initSellos() {
    var tira = q("[data-sellos]"); if (!tira) return;
    var sellos = qa(".apto-item", tira); if (sellos.length < 2) return;
    if (reducido) return;                       // quieta si se pide menos movimiento

    sellos.forEach(function (s) {
      var copia = s.cloneNode(true);
      copia.setAttribute("aria-hidden", "true");
      tira.appendChild(copia);
    });
    tira.classList.add("en-bucle");

    var VELOCIDAD = 26;                         // px por segundo
    function ritmo() {
      // la mitad de la tira es una tanda entera de siete
      var tanda = tira.scrollWidth / 2;
      if (!tanda) return;
      tira.style.setProperty("--sellos-dur", (tanda / VELOCIDAD).toFixed(1) + "s");
    }
    ritmo();
    var espera = null;
    window.addEventListener("resize", function () {
      clearTimeout(espera); espera = setTimeout(ritmo, 200);
    });
  }

  /* ═══════════ 13c · Las dos cintas, ligadas al scroll ═══════════
     La banda de sellos y la de nombres ya no corren solas en bucle: avanzan
     cuando la persona baja y se quedan quietas cuando no. Recorren media
     tira (una tanda) mientras cruzan la pantalla. Solo se calcula lo que
     está a la vista, en un requestAnimationFrame por scroll. */
  function initCintas() {
    if (reducido) return;
    var cintas = [];
    var sel = q("[data-sellos].en-bucle"); if (sel) cintas.push({ el: sel, caja: sel.closest(".banda-apto") || sel, dir: -1 });
    var mar = q("[data-marquesina]"); if (mar) cintas.push({ el: mar, caja: mar.parentNode, dir: 1 });
    if (!cintas.length) return;
    var pendiente = false;
    function pintar() {
      pendiente = false;
      var vh = window.innerHeight;
      cintas.forEach(function (c) {
        var r = c.caja.getBoundingClientRect();
        if (r.bottom < 0 || r.top > vh) return;
        var p = Math.min(1, Math.max(0, (vh - r.top) / (vh + r.height)));
        var mitad = c.el.scrollWidth / 2;
        // dir 1 arranca desplazada y vuelve: las dos cintas se cruzan
        var x = c.dir < 0 ? -p * mitad * .6 : -(1 - p) * mitad * .6;
        c.el.style.transform = "translate3d(" + x.toFixed(1) + "px,0,0)";
      });
    }
    function pedir() { if (!pendiente) { pendiente = true; requestAnimationFrame(pintar); } }
    window.addEventListener("scroll", pedir, { passive: true });
    window.addEventListener("resize", pedir);
    pintar();
  }

  /* ═══════════ 14 · Comparador antes / después ═══════════ */
  function initComparadores() {
    qa("[data-comparador]").forEach(function (c) {
      var r = q(".cmp-rango", c); if (!r) return;
      var pintar = function () { c.style.setProperty("--p", r.value + "%"); };
      r.addEventListener("input", pintar);
      pintar();
      // Arrastrar sobre la figura mueve el tirador, no solo el control
      var mover = function (e) {
        var caja = c.getBoundingClientRect();
        var v = Math.min(100, Math.max(0, ((e.clientX - caja.left) / caja.width) * 100));
        r.value = String(v); pintar();
      };
      var soltar = function () {
        window.removeEventListener("pointermove", mover);
        window.removeEventListener("pointerup", soltar);
      };
      c.addEventListener("pointerdown", function (e) {
        mover(e);
        window.addEventListener("pointermove", mover);
        window.addEventListener("pointerup", soltar);
      });
    });
  }



  /* ═══════════ Portada: Hair Longevity y el método corto ═══════════
     La línea de los 5 pilares se dibuja con el scroll (GSAP solo lee la
     posición, no fija nada) y cada pilar se enciende cuando la línea llega
     a él. El método une sus cuatro pasos al entrar en pantalla. Sin GSAP o
     con movimiento reducido, todo se queda visible y quieto. */
  function initLongevidad() {
    var caja = q("[data-lon]"); if (!caja) return;
    if (reducido || !window.gsap || !window.ScrollTrigger) return;
    var barra = q(".lon-linea span", caja), items = qa(".lon-pilar", caja);
    caja.classList.add("lon-anim");
    window.gsap.registerPlugin(window.ScrollTrigger);
    window.ScrollTrigger.create({
      trigger: caja, start: "top 75%", end: "bottom 55%", scrub: true,
      onUpdate: function (st) {
        barra.style.transform = "scaleY(" + st.progress.toFixed(3) + ")";
        var hasta = st.progress * caja.offsetHeight + 24;
        items.forEach(function (li) { li.classList.toggle("activo", li.offsetTop <= hasta); });
      }
    });
  }
  function initMetodoCorto() {
    var ol = q("[data-mc]"); if (!ol) return;
    if (reducido || !("IntersectionObserver" in window)) return;
    ol.classList.add("mc-anim");
    var io = new IntersectionObserver(function (es) {
      if (es[0].isIntersecting) { ol.classList.add("visto"); io.disconnect(); }
    }, { threshold: .5 });
    io.observe(ol);
  }

  /* Tabla comparativa de alineación: las filas entran una a una. */
  function initVs() {
    qa("[data-vs]").forEach(function (caja) {
      if (reducido || !("IntersectionObserver" in window)) return;
      caja.classList.add("vs-anim");
      qa("tbody tr", caja).forEach(function (tr, i) { tr.style.transitionDelay = (i * 70) + "ms"; });
      var io = new IntersectionObserver(function (es) {
        if (es[0].isIntersecting) { caja.classList.add("visto"); io.disconnect(); }
      }, { threshold: .12 });
      io.observe(caja);
    });
  }

  /* Llegar a un ancla de otra página (/el-lab/#metodo). Safari salta al ancla
     antes de que los pisos de El Lab terminen de armarse y crezcan, y la
     persona acababa en el Piso 2. Se vuelve a colocar cuando todo cargó. */
  function initAncla() {
    var h = location.hash; if (!h || h.length < 2) return;
    var destino; try { destino = q(h); } catch (e) { return; }
    if (!destino) return;
    function colocar() {
      if (window.ScrollTrigger) window.ScrollTrigger.refresh();
      var nav = q(".nav"), alto = nav ? nav.offsetHeight : 0;
      var y = destino.getBoundingClientRect().top + window.scrollY - alto;
      window.scrollTo({ top: Math.max(0, y), behavior: "instant" });
    }
    var hecho = false, n = 0;
    // si la persona ya empezó a bajar por su cuenta, no se le mueve la página
    ["wheel", "touchstart", "keydown"].forEach(function (ev) {
      window.addEventListener(ev, function () { hecho = true; }, { once: true, passive: true });
    });
    function intento() { if (!hecho) colocar(); if (++n < 3 && !hecho) setTimeout(intento, 450); }
    if (document.readyState === "complete") setTimeout(intento, 60);
    else window.addEventListener("load", function () { setTimeout(intento, 60); });
  }

  /* ═══════════ Texto que se llena con el scroll ═══════════
     Las frases clave del libro empiezan tenues y se van encendiendo palabra
     por palabra mientras la persona baja: se leen al ritmo del scroll, sin
     esperar a ninguna animación. Solo texto plano; con movimiento reducido no
     se toca nada. */
  function initLlenar() {
    if (reducido) return;
    var els = qa("[data-llenar]").filter(function (el) { return !el.closest(".contexto-fuente"); });
    if (!els.length) return;
    els.forEach(function (el) {
      var palabras = el.textContent.trim().split(/\s+/);
      el.setAttribute("aria-label", el.textContent.trim());
      el.innerHTML = palabras.map(function (w) { return '<span class="w" aria-hidden="true">' + esc(w) + "</span>"; }).join(" ");
      el.classList.add("llenar");
      el._w = qa(".w", el);
    });
    var pendiente = false;
    function pintar() {
      pendiente = false;
      var vh = window.innerHeight;
      els.forEach(function (el) {
        var r = el.getBoundingClientRect();
        if (r.bottom < -50 || r.top > vh + 50) return;
        // empieza cuando el párrafo asoma por abajo y termina cuando llega a la mitad
        var p = (vh * .9 - r.top) / (vh * .9 - vh * .4 + r.height * .5);
        p = Math.min(1, Math.max(0, p));
        var n = Math.round(p * el._w.length);
        el._w.forEach(function (w, i) { w.classList.toggle("on", i < n); });
      });
    }
    function pedir() { if (!pendiente) { pendiente = true; requestAnimationFrame(pintar); } }
    window.addEventListener("scroll", pedir, { passive: true });
    window.addEventListener("resize", pedir);
    pintar();
  }

  /* Los valores aparecen uno tras otro al entrar en pantalla. */
  function initValores() {
    var ul = q("[data-valores]"); if (!ul || reducido || !("IntersectionObserver" in window)) return;
    ul.classList.add("val-anim");
    qa("li", ul).forEach(function (li, i) { li.style.transitionDelay = (i * 140) + "ms"; });
    var io = new IntersectionObserver(function (es) {
      if (es[0].isIntersecting) { ul.classList.add("visto"); io.disconnect(); }
    }, { threshold: .6 });
    io.observe(ul);
  }

  /* Categorías de la portada en el celular: carrusel con contador "03 / 08". */
  function initFamCarrusel() {
    var cont = q(".fam-bloques"); if (!cont) return;
    var items = qa(".fam-bloque", cont); if (items.length < 2) return;
    var cnt = document.createElement("p");
    cnt.className = "fam-contador"; cnt.setAttribute("aria-hidden", "true");
    cont.parentNode.insertBefore(cnt, cont.nextSibling);
    var total = String(items.length).padStart(2, "0");
    function actual() {
      var c = cont.scrollLeft + cont.clientWidth / 2, i = 0;
      items.forEach(function (it, k) { if (it.offsetLeft <= c) i = k; });
      cnt.innerHTML = "<strong>" + String(i + 1).padStart(2, "0") + "</strong> / " + total +
        '<span class="fam-barra"><span style="width:' + ((i + 1) / items.length * 100).toFixed(1) + '%"></span></span>';
    }
    cont.addEventListener("scroll", function () { requestAnimationFrame(actual); }, { passive: true });
    actual();
  }

  function initAnyo() { var n = q("[data-anyo]"); if (n) n.textContent = String(new Date().getFullYear()); }

  /* ═══════════ Arranque ═══════════ */
  function arrancar() {
    safe(initNav, "nav");
    safe(initDesplegable, "desplegable");
    safe(initAnyo, "anyo");
    safe(initFotos, "fotos");
    safe(initWA, "wa");
    safe(initBotones, "botones");
    safe(initBanners, "banners");
    safe(initSellos, "sellos");
    safe(initCintas, "cintas");
    safe(initEscenas, "escenas");
    safe(initComparadores, "comparadores");
    safe(initResultados, "resultados");

    var alFinal = function () {
      safe(initSplit, "split");
      safe(initReveals, "reveals");
      safe(initFamilias, "familias");
      safe(initPisos, "pisos");
      safe(initReel, "reel");
      safe(initLongevidad, "longevidad");
      safe(initMetodoCorto, "metodo-corto");
      safe(initVs, "vs");
      safe(initAncla, "ancla");
      safe(initLlenar, "llenar");
      safe(initValores, "valores");
      safe(initFamCarrusel, "fam-carrusel");
    };

    fetch(RUTA, { cache: "no-cache" })
      .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
      .then(function (d) {
        CAT = d;
        safe(montarCatalogo, "catalogo");
        safe(construirBuscador, "buscador");
        safe(initFotos, "fotos");
        safe(initMarquesina, "marquesina");
      })
      .catch(function (err) {
        if (window.console) console.warn("[catalogo]", err);
        qa("[data-catalogo]").forEach(function (d) {
          d.innerHTML = '<p class="cargando">No se pudo leer el catálogo (' + esc(err.message || "error") +
            "). Las tarjetas salen de /assets/docs/02-CATALOGO.json y la página tiene que abrirse desde el servidor local.</p>";
        });
      })
      .then(function () {
        if (document.fonts && document.fonts.ready) document.fonts.ready.then(alFinal);
        else alFinal();
      });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", arrancar);
  else arrancar();
})();
