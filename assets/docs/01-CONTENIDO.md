# CONTENIDO DE LA WEB — BRAVA Hair Lab

Fuente: brief de la clienta (67 páginas). **Todo lo que hay aquí es real.**
Lo que no está aquí, no está confirmado: se marca como PENDIENTE, nunca se inventa.

Idioma: español de Colombia. La marca mezcla español e inglés a propósito (los nombres
de protocolos van en inglés, los textos en español). Eso es deliberado, mantenerlo.

---

## MARCADORES OBLIGATORIOS EN ESTA VERSIÓN

Esta es una maquetación en blanco para revisión interna. Tiene que verse que lo es:

1. ~~**Banda fija de aviso** en la parte superior.~~ **Retirada.** El aviso de
   versión de trabajo sigue vivo, pero solo en el pie: "BRAVA Hair Lab es un
   negocio real; los datos marcados como pendientes están por confirmar y la
   fotografía es provisional".
2. **Huecos de foto**: cada uno es un bloque visible con borde punteado que muestra
   su código (FOTO-01…), la descripción de la foto que va ahí y la proporción.
   Nada de fotos de stock provisionales ni cuadros grises mudos.
3. **Datos pendientes**: cada dato que falta se escribe como una etiqueta visible
   `PENDIENTE: precio`, `PENDIENTE: horarios`. Nunca un número inventado ni un
   "lorem ipsum".

---

## ESTRUCTURA DEL SITIO (multipágina, 40 direcciones)

Los servicios se agrupan por **lo que busca la clienta**, no por las familias
internas de la marca. BRAVA FIBER y BRAVA SCALP siguen existiendo como concepto
dentro de las páginas, pero ya no son la forma de navegar.

**Las cinco categorías** (los 24 protocolos son los mismos, solo cambia cómo se
agrupan):

| Dirección | Categoría | De dónde salen |
|---|---|---|
| `/servicios/alisados/` | Alisados y alineación (6) | §7 · FIBER · Alineaciones moleculares |
| `/servicios/tratamientos/` | Tratamientos y reparación (9) | §8 · FIBER · El menú de rituales |
| `/servicios/head-spa/` | Spa capilar (2) | §10 · SCALP · Experiencias |
| `/servicios/caida/` | Caída y fortalecimiento (3) | §11 · SCALP · Root Lounge |
| `/servicios/complementarios/` | Servicios complementarios (4) | §12 · Add-ons |

Cada protocolo tiene su página en `/servicios/<categoria>/<protocolo>/`.

**`/` portada**, en este orden:

1. Menú fijo, con "Servicios" desplegando las cinco categorías
2. Portada (3)
3. Banda de sellos
4. **Las cinco categorías** — cinco bloques que se relevan al bajar, uno por
   pantalla. Es lo primero que se ve después del hero.
5. Cinta de nombres de protocolos
6. Antes y después
7. Dos abordajes (4) — aquí, como explicación de fondo
8. Preguntas frecuentes (15)
9. Pie (17)

**`/servicios/`** → el índice de las cinco categorías
**`/el-lab/`** → 14, 5 y 13 · **`/contacto/`** → 16
**Los cinco huecos del blog**, `FOTO-B01` a `FOTO-B05`, uno por entrada, en
banda 3:2. Van en el índice, arriba de cada tarjeta. **Ya están colocados.**

**`/blog/`** → el índice de entradas, y `/blog/<entrada>/` una página por
entrada. Son cinco: alisado sin formol, qué es un head spa, cada cuánto
repetir un alisado, caída del pelo, y alisado frente a keratina y botox
capilar. En el menú, "Blog" ocupa el sitio que tenía "Preguntas"; la sección
de preguntas frecuentes sigue en la portada, sin cambios.

**`/resultados/`** → la galería de resultados reales del Lab: ocho tarjetas en dos
columnas, con los huecos `FOTO-G01` a `FOTO-G08`. El enlace "Resultados" del menú
lleva aquí; la sección de antes y después sigue en la portada, aparte.

**Los ocho huecos de resultados**, en 4:5 vertical. Cada tarjeta lleva debajo dos
líneas: el protocolo aplicado y qué se hizo. Tres de las ocho son de vídeo
(`FOTO-G02`, `FOTO-G05`, `FOTO-G07`): la foto hace de miniatura y el vídeo corto
va en `assets/video/reel-g02.mp4`, `reel-g05.mp4` y `reel-g07.mp4`.

- PENDIENTE: las ocho fotos reales, con autorización de cada clienta
- PENDIENTE: los tres vídeos cortos
- PENDIENTE: la segunda línea del pie de cada tarjeta, qué se hizo en cada caso

El texto de introducción de cada categoría es el de §6, §9 y §12 según
corresponda; los bloques de §7, §8, §10 y §11 pasan íntegros a su categoría.

Más la **capa a pantalla completa del buscador de protocolo**, que está en todas
las páginas y cuyo resultado enlaza a la ficha del protocolo recomendado.

---

## 3 · PORTADA

**Antetítulo:** BRAVA HAIR LAB · Fiber x Scalp Studio
**Titular:** Hair, Evolved
**Bajada:** Donde tu cabello alcanza su máximo potencial. Protocolos adaptados a la
condición real de tu fibra y tu cuero cabelludo.
**Ubicación:** Bogotá — Colina Campestre
**Botón principal:** Encontrar mi protocolo → abre el buscador
**Botón secundario:** Agendar mi diagnóstico → PENDIENTE: enlace de WhatsApp

`FOTO-01` — Portada. Retrato editorial, cabello en movimiento con caída natural y
brillo real, luz cálida y suave, fondo neutro tipo mármol o textura de arena.
Sensación: lujo silencioso, nada de sonrisa comercial. Vertical y horizontal
(dos recortes). Proporción 16:9 en escritorio, 4:5 en celular.

**Las tres familias** (los tres bloques que se relevan debajo de la banda de
sellos). Tres huecos nuevos, los tres en **banda ancha 3:2 horizontal**, porque
van al lado del texto y ocupan media pantalla. Mismo encuadre y misma distancia
en los tres, para que los tres bloques se lean como una sola serie:

`FOTO-21` — BRAVA FIBER. Plano ancho del Piso 1 en uso, trabajo sobre la hebra. 3:2.
`FOTO-22` — BRAVA SCALP. Plano ancho del Piso 2, cabina privada, luz tenue. 3:2.
`FOTO-23` — Add-Ons. Plano ancho de un add-on en ejecución: manos y producto. 3:2.

---

## 4 · DOS ABORDAJES

**Titular:** Dos abordajes. Un mismo cabello.
**Bajada:** La belleza se defiende de medios a puntas. La salud nace en la raíz.
En BRAVA trabajamos las dos, por separado y a la vez.

**Bloque FIBER**
BRAVA FIBER — La fibra capilar
De medios a puntas. Preservar, reparar y elevar la calidad cosmética de la hebra:
hidratación, nutrición, suavidad, brillo, fuerza y protección frente al desgaste.
`FOTO-02` — Detalle macro de una hebra o de un mechón con brillo. Luz cálida. 1:1.

**Bloque SCALP**
BRAVA SCALP — El cuero cabelludo
La raíz y el entorno donde nace el cabello. Equilibrio, vitalidad y bienestar,
con cuidado cosmético avanzado no médico.
`FOTO-03` — Detalle macro de cuero cabelludo sano o de la cámara de diagnóstico
sobre la raíz. Luz fría y tenue. 1:1.

---

## 5 · EL MÉTODO BRAVA

**Titular:** El método BRAVA
**Bajada:** Cuidar el cabello no se trata de hacer más. Se trata de entenderlo mejor.
Cuatro pasos que guían cada experiencia en el Lab, desde la primera evaluación
hasta el mantenimiento en casa.

**01 — Evaluamos**
Observamos el estado de la fibra y del cuero cabelludo antes de actuar. Entender sus
características, necesidades y objetivos es la clave.

**02 — Tratamos**
Ejecutamos el protocolo seleccionado respetando la fibra que tenemos en frente.
El cuidado se siente en cada aplicación y en el confort de la experiencia.

**03 — Transformamos**
Donde el cuidado se convierte en resultado. Restauramos y potenciamos apariencia,
textura, fuerza, brillo, suavidad y condición cosmética.

**04 — Mantenemos**
El cuidado va más allá de tu sesión. Te acompañamos con una estrategia de
mantenimiento en casa adaptada a tu cabello y a tu estilo de vida.

`FOTO-04` a `FOTO-07` — Un plano por paso, formato vertical 3:4.
04: la cámara de diagnóstico apoyada sobre el cuero cabelludo.
05: manos aplicando producto, mechón sostenido, close-up.
06: cabello terminado en movimiento.
07: la boutique de producto para casa, o la asesoría final.

---

## 6 · BRAVA FIBER — INTRODUCCIÓN

**Titular:** La fibra capilar: de medios a puntas
**Texto:**
La belleza y la salud visible de tu cabello se defienden de medios a puntas. La hebra
es una estructura expuesta que, aunque nazca de un folículo fuerte, enfrenta un
desgaste continuo: procesos químicos, calor, fricción y la agresión del entorno.

El tallo capilar es tejido biológicamente inactivo: no se regenera por sí solo y
requiere un cuidado externo meticuloso. De nada sirve potenciar un crecimiento sano
desde el cuero cabelludo si la hebra se parte en el camino.

En BRAVA nos especializamos en la arquitectura, nutrición y preservación de la fibra.

`FOTO-08` — Plano ancho del Piso 1 en uso. Proporción 21:9, formato banda.

---

## 7 · FIBER · ALINEACIONES MOLECULARES

**Titular:** Las alineaciones
**Bajada:** Alineamos tu cabello desde su estructura interna, no desde la superficie.
Seis sistemas. La diferencia entre ellos no es el precio: es tu cabello.

**Bloque "la ciencia detrás de la diferencia"** — tabla de dos columnas:

| Lo que NO buscamos | Lo que SÍ buscamos |
|---|---|
| Una fibra rígida, pesada o artificial | Liso con caída y movimiento natural |
| El mismo protocolo estandarizado para todas las hebras | Transformación personalizada según la condición real y el historial de la hebra |
| Asfixiar, romper o debilitar el cabello | Un cabello permeable, cuidado y receptivo a la nutrición posterior |
| Un liso aparente sobre una estructura dañada | Una inyección molecular de materia que aporta soporte, manejabilidad y suavidad real |

**Principios comunes** (fila de sellos):
Veganas y cruelty-free · Orgánicas y botánicas · 100 % libres de formol y derivados ·
Progresivas · Termoactivas

**Nota destacada:**
Ningún protocolo se aplica sin evaluar antes el historial y el estado real de la hebra.
En caso de embarazo o lactancia, se sugiere confirmar la aplicación con el médico obstetra.

**Recomendación de bioseguridad:**
Recomendamos seguir la siguiente ruta dentro del Lab: Dos sesiones de Shield
(1era: 7 a 15 días pre. 2nda: Día 15 post alineación) + Una sesión de Aqua
(Día 7 post alineación). Así, preparamos y reforzamos los puentes internos del
calor, y posteriormente soldamos los enlaces inestables y rehidratamos la hebra,
cuidando tu fibra y prolongando la vida del liso.

Las siete tarjetas salen de `02-CATALOGO.json`. Cada tarjeta lleva `FOTO-F01`…`FOTO-F07`,
proporción 4:5: la misma clienta, mismo encuadre, cabellos distintos según el sistema.

---

## 8 · FIBER · EL MENÚ DE RITUALES

**Titular:** El menú de rituales
**Bajada:** En nuestro Hair Lab no aplicamos simples mascarillas: restauramos la
arquitectura del cabello. Cada fórmula se selecciona bajo diagnóstico previo.

**Cero daño por calor** (bloque destacado):
Evitamos el calor extremo cuando su única función es generar un brillo cosmético
inmediato. Un cabello puede lucir deslumbrante tras una exposición térmica intensa y,
aun así, quedar estructuralmente debilitado. Aquí el brillo no es un artificio final:
es la consecuencia de una fibra reestructurada, protegida y respetada.

**Repolarización capilar** (bloque explicativo, agrupa Shield, Re:Force, Core y Genesis):
No es un producto, es una categoría. El cabello dañado por decoloraciones, químicos o
planchas pierde sus cargas eléctricas y se llena de iones positivos, lo que causa
porosidad, estática y frizz. Los tratamientos reparadores aportan activos con iones
negativos que, activados con aparatología, reequilibran esa carga. Eso es repolarizar
la fibra.

Nueve tarjetas desde el catálogo. Fotos `FOTO-R01`…`FOTO-R09`, proporción 1:1,
detalle de textura y producto más que de personas.

---

## 9 · BRAVA SCALP — INTRODUCCIÓN

**Titular:** Cuidado desde la raíz
**Bajada:** Tu cabello no necesita promesas. Necesita un entorno biológico óptimo para
expresar todo su potencial.

**Texto:**
Un cabello extraordinario comienza desde la raíz. La salud, la fuerza y la calidad del
cabello nacen en el folículo, y es allí donde centramos nuestra innovación. Nuestro
sistema de bioestimulación combina modalidades avanzadas no invasivas para optimizar el
ecosistema capilar y favorecer la actividad natural del folículo.

**Aviso destacado, con peso visual — esta frase es obligatoria y no se suaviza:**
Nuestro enfoque es exclusivamente estético y preventivo. No realizamos diagnóstico ni
tratamiento de patologías médicas. Si identificamos signos que requieran valoración
clínica, recomendamos acudir a una clínica capilar, dermatólogo o tricólogo.

`FOTO-09` — Plano del Piso 2, cabina privada, luz tenue. 21:9, banda.

---

## 10 · SCALP · EXPERIENCIAS

Dos tarjetas grandes desde el catálogo: (Re)-Connect Head Spa y Deep Care.
Cada una con su lista de pasos incluidos.
`FOTO-S01` y `FOTO-S02`, proporción 3:2.

---

## 11 · SCALP · ROOT LOUNGE

**Titular:** Root Lounge
**Bajada:** Estimulación, nutrición y fortalecimiento folicular de alta tecnología.
Sin agujas médicas, sin tiempo de recuperación, 100 % libre de dolor.

Tres tarjetas desde el catálogo: Biostim, Cellular Infusion, BioLED.

**Bloque de tiempos de descanso** (importante, va visible):
- 24 horas entre sesiones de BioLED.
- 24 a 48 horas entre BioLED y otra tecnología.
- 7 días entre Biostim y Cellular Infusion.

`FOTO-S03` a `FOTO-S05`, 4:5.

---

## 12 · ADD-ONS

**Titular:** Add-Ons
**Bajada:** Servicios complementarios para elevar tu experiencia y personalizar aún más
tu resultado.

Cuatro tarjetas desde el catálogo. El de Diagnóstico Capilar con IA va destacado,
porque es la puerta de entrada al Lab.

`FOTO-A01` a `FOTO-A04`, 1:1.

---

## 13 · ADN DE MARCA

**Titular:** Nos dijeron bravas.
**Texto:**
Nos llamaron bravas por no conformarnos con menos de lo que merecemos, por poner
límites claros y por tomar el control de nuestra presencia.

En BRAVA Hair Lab no le huimos a esa palabra: la elevamos. Ser brava no es ser
problemática. Es tener carácter. Es saber lo que quieres. Es exigir calidad. Es elegirte.

No queremos construir una marca que le diga a la mujer cómo debe ser. Queremos construir
un espacio que celebre que ya sabe quién es.

**Cierre:** BRAVA is an attitude.

`FOTO-10` — Editorial, la mujer BRAVA. Actitud, no sonrisa. 3:4.

---

## 14 · LOS DOS ESPACIOS

**Titular:** Dos pisos, dos mundos
**Bajada:** El mismo estándar, dos formas de habitarlo.

**Piso 1 — Retreat en el Desierto**
Tonos tierra, luz natural cálida, texturas de mármol y madera. Un espacio dinámico que
integra confort, asesoría y tecnología: recepción, boutique de cuidado capilar,
seis puestos de trabajo, poltronas reclinables y lavacabezas eléctricos ergonómicos.
Aromas de autor, bebidas de cortesía y tecnología aplicada sobre la hebra.

**Piso 2 — El Santuario**
Gama gris claro y blanco, iluminación tenue, privacidad absoluta. Diseñado para la
desconexión profunda: cabinas privadas, salas reservadas con camas de masaje capilar,
zonas de tratamiento y estación de diagnóstico con capilógrafo de alta definición.

`FOTO-12` — Piso 1, plano general, luz cálida. 4:5.
`FOTO-13` — Piso 2, plano general, luz tenue. 4:5.

**Detalles de la experiencia** (lista de sellos): a puerta cerrada y bajo cita ·
aromaterapia · fragancias propias · batas y cobijas · masajes cortos · menú de bebidas y
snacks · lockers con llave · cronometraje visual de tiempos · playlist de desconexión.

---

## 15 · PREGUNTAS FRECUENTES

Estas seis salen del brief y son ciertas. Van marcadas como **provisionales**: la
clienta va a mandar las 15 o 20 reales que le hacen por WhatsApp.

**¿Esto es un tratamiento médico?**
No. BRAVA es un estudio de cuidado capilar cosmético y preventivo. No diagnosticamos ni
tratamos patologías médicas. Si vemos algo que requiere valoración clínica, te
recomendamos acudir a un dermatólogo o tricólogo.

**¿Puedo hacerme una alineación si estoy embarazada o lactando?**
Sí, con los sistemas indicados para ello: Bio-Cellular, Hydro-Botanic, Sleek Control y
Vita Flow. SilkFusion y Ultra Resolute no son aptos. En cualquier caso, sugerimos
confirmar la aplicación con tu médico obstetra.

**¿Desde qué edad?**
Desde los 12 años, con los sistemas aptos para perfiles delicados.

**¿Usan formol?**
No. Todos nuestros sistemas son 100 % libres de formol, derivados y componentes tóxicos.
Sin vapores irritantes, sin picazón y sin olores fuertes.

**¿Cuánto dura una alineación?**
Depende del sistema, entre 2 y 6 meses. La durabilidad también depende de tu patrón
natural, la velocidad de crecimiento, la frecuencia de lavado y el mantenimiento en casa.

**¿Me van a alisar el pelo sí o sí?**
No. Hay sistemas que no alisan: Sleek Control controla el frizz y Vita Flow suaviza la
onda, ambos sin transformar la estructura. El protocolo se decide después de ver tu
cabello.

---

## 16 · CONTACTO

**Titular:** Agenda tu diagnóstico
**Bajada:** Todo empieza con entender tu cabello. Escríbenos y agendamos.

**Dirección:** Calle 134A # 55A-20, local 5 · Colina Campestre · Bogotá
(enlazada a Google Maps, abre en pestaña nueva)
**WhatsApp:** +57 320 583 0720
**Instagram:** https://www.instagram.com/bravahair.lab/
**TikTok:** https://www.tiktok.com/@brava.hair.lab

- PENDIENTE: horarios
- PENDIENTE: mapa incrustado

Botón principal: Escribir por WhatsApp → PENDIENTE: enlace
Botón secundario: Encontrar mi protocolo → abre el buscador

---

## 17 · PIE

BRAVA Hair Lab · Fiber x Scalp Studio · Bogotá
© el año en curso, BRAVA Hair Lab
Repetir en letra pequeña: Servicio cosmético y preventivo. No sustituye consulta,
diagnóstico ni tratamiento médico o dermatológico.

---

## LA CAPA DEL BUSCADOR DE PROTOCOLO

> **Cambio (dic 2026):** el buscador ahora es **«Encontrar mi ritual»** y solo elige entre los 8 rituales. Solo se abre desde la página de Rituales y desde las fichas de los rituales. En el menú y la portada, el botón pasó a ser «Agendar» por WhatsApp. Las preguntas y los textos están en `02-CATALOGO.json` → `buscador_rituales`; lo que sigue en esta sección es el diseño anterior.

Se abre a pantalla completa desde la portada y desde el final de los add-ons.
Todo en JavaScript, sin servidor y sin IA. Las reglas están en `02-CATALOGO.json`.

**Entrada**
Titular: Encontremos tu protocolo
Bajada: Cuatro preguntas. Te decimos qué protocolos encajan con tu cabello y por qué,
solo con lo que hacemos aquí.

**Paso 1 — ¿Qué buscas?** (una opción)
Alisar mi cabello · Controlar el frizz sin alisar · Reparar daño · Nutrir e hidratar ·
Más grosor y cuerpo · Cuidar mi cuero cabelludo · Proteger mi color

**Paso 2 — ¿Cómo es tu cabello?** (una opción, con dibujo, sin jerga técnica)
Liso · Ondulado · Rizado · Muy rizado o afro

**Paso 3 — ¿Cómo lo sientes?** (una opción)
Sano · Un poco maltratado · Bastante dañado, poroso y con frizz constante ·
Se estira como chicle y se quiebra al peinarlo

**Paso 4 — ¿Alguna de estas situaciones?** (varias opciones o ninguna)
Estoy embarazada o lactando · Tengo menos de 18 años · Mi cabello es rubio o decolorado ·
Ninguna

**Resultado**
- Entre dos y cuatro protocolos, cada uno con su nombre, una línea de qué hace y una
  línea de **por qué encaja contigo**.
- Los complementos que correspondan, en un bloque aparte: si hay una alineación
  recomendada, aparece Shield con su explicación de antes y después.
- Un bloque plegable **"Qué descartamos y por qué"**, con los protocolos excluidos y el
  motivo textual. Esto es obligatorio: es lo que hace que la recomendación se sienta
  honesta.
- Selección con casillas y botón final que arma el mensaje de WhatsApp con los
  protocolos marcados.
- Cierre fijo, siempre visible: *Esta es una orientación según lo que nos contaste.
  El protocolo definitivo se define en el diagnóstico presencial en el Lab.*
- Si ninguna combinación da resultado, no se deja vacío: se ofrece el Diagnóstico
  Capilar con IA como punto de partida y el contacto directo.
