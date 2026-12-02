# Changelog

Novedades por versión. Maceta te avisará automáticamente después de
actualizar con un popup mostrando lo que cambió desde tu versión anterior.

## 0.9.0 — 2026-12-01

- **Nueva pestaña Estadísticas → 📉 Cortes.** Un gráfico con **dónde cae
  el corte espectral de tu música**, para elegir el umbral de FAKE
  mirando tus canciones en vez de a ojo:
  - Barras **rojas** por debajo del umbral y **verdes** por encima, con
    las referencias de 128 / 192 / 320 kbps marcadas.
  - Una **barra deslizante** para mover el umbral: el recuento se
    actualiza mientras la arrastras («con 19500 Hz quedarían 5844 FAKE de
    13175, el 44 %»).
  - Una tabla con lo que marcaría cada umbral típico (16000, 18000,
    19000, 19500, 20000, 20500).
  - **«Usar este umbral» no re-analiza nada**: el corte ya está medido,
    así que los veredictos se recalculan al instante.



- **Las fichas de la galería van por colores.** El borde dice el estado
  sin tener que leer nada: **verde** las que están bien (OK/LOSSLESS),
  **rojo** las FAKE, **ámbar** las sustituidas o a revisar, **gris** las
  que no has analizado todavía.
- **Y enseñan los datos**: veredicto con su corte en grande y, debajo,
  formato · bitrate · duración · BPM.
- Al seleccionar, el fondo se pone azul pero **el borde sigue diciendo el
  veredicto**, así no pierdes de vista qué es cada cosa.



- **Los espectros de la galería ya no se calculan dos veces.** Ahora,
  **al analizar una canción se guarda su curva** (unos KB), así que la
  galería la dibuja al instante en vez de volver a decodificar el audio.
  Lo que analices a partir de ahora aparece de inmediato; lo ya
  analizado se calcula una sola vez la primera vez que lo mires.
- **A− / A+ cambian el tamaño de los espectros.** En la vista de
  espectros esos mismos botones pasan de 3 por fila (de serie) a 4, 5 o
  6 (más pequeños) o a 2 y 1 (más grandes). Las miniaturas se redibujan
  al momento —no hay que volver a leer el audio— y el tamaño elegido se
  recuerda.
- Las miniaturas se reparten el ancho exacto de la ventana: ni huecos ni
  columnas cortadas.



- **Vista de espectros.** Junto a los A−/A+ hay dos botones nuevos:
  **☰ lista** y **📈 espectros**. En la vista de espectros cada canción
  es una ventanita con su espectro dibujado —**3 por fila**, scroll hacia
  abajo— con el muro marcado en rojo y guías a 16 / 19 / 20,5 kHz. Un
  transcode canta a simple vista: no hay que abrir nada.
  - Se dibujan solos en segundo plano y **se guardan en caché**: la
    segunda vez aparecen al instante.
  - Enseña lo que tengas filtrado (el chip FAKE, un filtro de texto…),
    de 60 en 60 con un botón «Ver más».
  - **Se selecciona igual que en la lista**: clic, ⌘+clic para añadir o
    quitar y ⇧+clic para un rango. Y lo que marques aquí **sigue marcado
    si cambias a la lista** (y al revés), así que los botones de abajo
    (bajar, sustituir, ✅/❌, borrar) funcionan con lo que elijas en
    cualquiera de las dos vistas.
  - Doble clic abre el espectro grande de siempre.



- **Las pestañas de Opciones ya no se cortan.** Si el panel es más largo
  que la ventana aparece una barra y se baja con la rueda: antes lo
  último de cada pestaña quedaba fuera de alcance en pantallas pequeñas.
- **Botón «⋯» en Biblioteca.** Todo lo que no cabe como botón vive ahí:
  columnas, colores, analizar todas, re-analizar, los ✅/❌ de
  Sustituidas, limpiar duplicados, vaciar archivo/ y calcular
  estadísticas. Así se pueden añadir acciones sin que la fila reviente.
- **Los GB libres son un botón.** Clic en el indicador de espacio de
  abajo a la derecha y se abre directamente «Vaciar archivo/».



- **Arreglada la detección del corte: se acabaron los FAKE falsos.**
  Maceta medía dónde se acaba la señal comparándola con el **pico** del
  espectro — que son los graves, 60-80 dB por encima de los agudos. Con
  eso, una canción con el muro clavado en 20 kHz (un 320 impecable) se
  declaraba cortada a 15 kHz y acababa marcada **FAKE**.
  Ahora se mide en dos pasos: primero se mira si hay muro de verdad
  (comparando los medios con el suelo de ruido del extremo) y luego se
  localiza en la caída más brusca. Clava el corte con un error de
  decenas de hercios donde antes se iba miles.
  - **Las canciones ya analizadas conservan el corte viejo.** Para
    aprovechar esto en lo que ya tienes: chip **FAKE** → Cmd+A →
    **🔄 Re-analizar**. Muchas pasarán a Listas.
- **🗑 Vaciar archivo/ ahora está en el menú Biblioteca**, además de en
  Opciones → Descargas. (Estaba, pero había que encontrarlo.)



- **Nuevo: 🗑 Vaciar archivo…** (Preferencias → Opciones → Análisis).
  La carpeta `archivo/` solo crecía —cada sustitución deja ahí el
  original— y nadie sabía cuánto ocupaba. Ahora te dice el tamaño y
  reparte lo que hay en tres grupos:
  - **las que ya no aportan**: copias repetidas y originales cuya canción
    ya tienes en la biblioteca,
  - las de **baja calidad**,
  - las **buenas sin duplicar** (las que «🧹 Limpiar archivo» devolvería).

  Con un botón tiras el primer grupo. **Todo va a la papelera**, no se
  borra: el espacio se recupera al vaciarla y mientras tanto se deshace
  desde el Finder.



- **El espectro vuelve a salir al hacer doble clic.** Tras reabrir Maceta
  no salía nunca: el índice guarda el BPM y el corte, pero no el espectro
  entero (serían megas por canción), y la ventana se rendía con un «no hay
  datos». Ahora lo **recalcula en segundo plano** (sin congelar nada) y lo
  abre; mientras tanto la barra de estado lo dice.
- **Búsquedas que se perdían por un «409 Conflict».** Si slskd todavía
  guardaba una búsqueda vieja con ese mismo texto, rechazaba la nueva y la
  canción se quedaba marcada con error. Ahora, si la vieja ya terminó,
  Maceta la borra y repite la búsqueda; si sigue viva, se engancha a ella
  como hasta ahora.



- **Maceta vigila que slskd siga conectado a Soulseek, y lo arregla
  sola.** Hasta ahora solo lo miraba al abrir: si el enlace se caía a
  media mañana, las búsquedas fallaban en silencio hasta que reiniciabas
  a mano (pasó de verdad: seis horas colgado en «Disconnecting»).
  - Cada minuto y medio comprueba el enlace.
  - Si está caído, pide la reconexión; si no basta, **reinicia slskd**.
  - Lo cuenta en la barra de estado y lo deja en la Auditoría (🔌).
- **El aviso de «no conecta a Soulseek» ahora dice la verdad.** Antes
  decía «revisa tu red» aunque la red estuviera perfecta. Ahora enseña el
  estado real de slskd y, si el problema es que la clave de API no tiene
  permiso para reconectar, lo dice con el arreglo exacto (añadir
  «role: administrator» a la clave en `slskd.yml`).



- **Columnas configurables en TODAS las tablas**, no solo en Biblioteca:
  Búsquedas, Resultados, Descargas, la pestaña Descargas, la Auditoría y
  el panel de carpetas. Cada una recuerda las suyas.
  - **Clic derecho sobre cualquier cabecera** → «☰ Configurar columnas…» o
    «Ocultar esta columna» directamente.
  - El botón **☰** está junto a los A−/A+ de cada tabla.
  - Una sola ventana para todas: arriba eliges de cuál.
- **Arreglada la fila de filtros apretada.** El botón nuevo se comía al A+
  cuando la ventana no era muy ancha. Ahora los controles de la derecha se
  colocan antes que el resto, así que siempre entran; lo que se recorta si
  falta sitio es el texto «(sin filtro)».



- **El marcador ✅/❌ sube arriba del todo**, al hueco que queda a la
  derecha de las pestañas. Ahí se ve de un vistazo sin competir con los
  filtros, y se queda visible estés en la pestaña que estés.
- **Las carpetas se ponen rojas en cuanto hay un FAKE y verdes en cuanto
  no queda ninguno.** Antes el color dependía de por dónde se hubiera
  repintado el árbol: mientras analizabas, una carpeta con temas
  pendientes perdía el color y se quedaba negra. Ahora la regla es una
  sola y se aplica siempre:
  - **roja** si hay FAKE,
  - **verde** si no queda ninguno (aunque falten temas por analizar),
  - **ámbar** solo si no has analizado nada todavía en esa carpeta.
- **Columnas a tu gusto.** Nuevo botón **☰** (al lado de «Compacto», y
  también en Preferencias → «Columnas de la Biblioteca…»): elige qué
  columnas se ven y en qué orden. Doble clic o espacio para
  mostrar/ocultar, ↑ y ↓ para moverlas; se aplica al momento y se guarda
  entre sesiones. «Restaurar las de serie» deja todo como venía.



- **El marcador de salud, arriba del todo y en grande.** Dos placas
  cuadradas a la derecha de los chips: **✅ 78 %** en verde y **❌ 9 %** en
  rojo, con el mismo verde y rojo de los veredictos (se cambian desde 🎨
  Colores). Antes iba de prestado entre los filtros y se leía mal.
- **Los tests ya no abren ventanas por la pantalla.** «🧪 Pasar los tests»
  (y la suite en general) corre con las ventanas invisibles: puedes seguir
  trabajando mientras se pasan.



- **Ahora se ve por qué hay canciones en «⬇ Descargas».** Cada una dice en
  la columna Soulseek de dónde viene y por qué sigue ahí:
  - *«bajada para «X» — sin colocar»*: se bajó para esa canción pero no se
    sustituyó (la estabas revisando).
  - *«🚫 descartada para «X»»*: se bajó, no valía, y ya no se volverá a
    bajar.
  - *«suelta (búsqueda manual)»*: la pediste tú desde la caja de buscar.
- **Y se pueden limpiar.** Clic derecho en una descarga: **🗑 Tirar esta
  descarga a la papelera** o **🧹 Tirar las N descargas descartadas** de
  golpe. Van a la papelera del sistema, no se borran: se recuperan desde
  el Finder.



- **Lo que descartas ya no se vuelve a bajar.** Si una descarga no coincide
  con tu canción, o sale de mala calidad, Maceta **apunta esa versión** y no
  la vuelve a elegir — ni en la siguiente búsqueda, ni mañana, ni aunque la
  comparta otro usuario (se reconoce por nombre + tamaño, no por peer). La
  lista vive en `~/.maceta-descartes.json` y sobrevive a los reinicios.
  - Clic derecho en una canción → **🚫 Olvidar los descartes de esta
    canción** si te pasaste descartando.
  - Preferencias → Acciones → **Olvidar descartes** para empezar de cero.
  - Cada descarte queda en la auditoría (🚫 Versión descartada).



Los cuatro avisos que llegaron hoy desde el Mac de pruebas:

- **Arreglado el susto de «no están las canciones analizadas».** No se
  habían perdido: al cambiar la **sensibilidad del corte** (de −60 a −85 dB)
  todo lo medido con el valor anterior deja de encajar y sale como «sin
  analizar». Ahora Maceta:
  - **avisa antes** de guardar ese cambio, diciendo cuántas canciones
    quedarán pendientes de re-analizar;
  - **lo explica después** con una barra: «tienes 10.922 canciones
    analizadas con otros ajustes (corte −60 dB)», y un botón **Volver a
    −60 dB** que las recupera todas al instante. No se borra nada nunca.
- **Marcador de salud en la esquina.** Arriba a la derecha, siempre a la
  vista: **✅ 88 % ❌ 9 %** (listas y FAKE sobre el total), en verde, ámbar
  o rojo según cómo vaya la biblioteca. El globo de ayuda da los números.
- **Ya se entiende por qué la misma canción sale varias veces en
  Descargas**: es la escalada tras un FAKE (baja la siguiente mejor
  versión). Ahora cada intento se marca **«#90 ·2», «#90 ·3»**… y hay un
  **tope configurable** (4 por defecto) para que no se eternice.
- **Descargas que se quedan en la cola de un peer: 10 minutos y a por
  otra.** Si no llega un solo byte en ese tiempo, se cancela y se prueba
  la siguiente versión. Configurable (0 = esperar para siempre).



- **Ya se pueden cambiar TODOS los colores, también los del panel de
  carpetas.** El editor (🎨 Colores) enseñaba 7 de los 25 que existen; ahora
  salen todos, agrupados por secciones y con scroll:
  - **Panel de carpetas (izquierda)** — fondo, texto, fila seleccionada y
    los tres estados: con FAKE, con pendientes, limpia. Antes compartía el
    estilo con la tabla y no se le podía dar otro fondo ni otra letra.
  - Tabla de la biblioteca, Actividad Soulseek y resto de la ventana.
- **Las carpetas con temas sin analizar tienen su propio color** (ámbar por
  defecto), en vez de quedarse con el color normal: de un vistazo se ve
  dónde queda trabajo.



- **Las descargas que slskd rechaza también se auditan.** Si al pedir un
  tema el servidor contesta con un error (pasa de vez en cuando con algún
  peer), antes solo quedaba una línea en el log y en el histórico parecía
  que esa descarga nunca se había intentado. Ahora sale en **Auditoría**
  como ⛔ Error, con el peer y el motivo.



- **Aviso cuando hay una versión nueva.** Si te copian (o te bajas) un
  `maceta.py` más nuevo mientras Maceta está abierta, sale una **barra verde
  arriba**: «Maceta 0.5.9 está lista (tú tienes la 0.5.8). Reinicia para
  usarla», con botón **Reiniciar ahora** — guarda todo (carpeta, cola,
  paneles) y se relanza. No roba el foco ni interrumpe lo que estés
  haciendo, y se puede cerrar con la ✕. Queda registrado en la auditoría.



- **«⬇ Descargas» ya no se llena de carpetas.** slskd crea una carpeta por
  descarga y el árbol salía con 17 ramas de un tema cada una. Ahora cuelgan
  todas del nodo, planas, y **las de la Wishlist tienen su propio grupo**
  («🎧 De la Wishlist») para distinguirlas de lo demás.
- **Mandar a la biblioteca desde la Wishlist.** Botón **📥** en la barra de
  Wishlist (y en el clic derecho): mueve los temas ya descargados a la
  carpeta que elijas. Si lo mueves, la Wishlist apunta dónde ha quedado, así
  que el doble clic sigue abriéndolo. También hay **📥** en la barra de
  Biblioteca, al lado de la papelera.
- **Más sitio en Biblioteca.** El selector de carpeta, el re-escaneo y el
  «volver a toda la biblioteca» van en una sola fila junto a los A−/A+, y la
  ruta se enseña abreviada (la entera, en el globo de ayuda): dos filas más
  de árbol de carpetas. Los botones de acción van más juntos y las opciones
  de abajo ya no se cortan en pantallas estrechas.



- **Las descargas ya tienen su sitio en Biblioteca.** En el árbol de
  carpetas aparece una segunda raíz **⬇ Descargas**, debajo de tu
  biblioteca, con todo lo que hay en `downloads/` (lo que baja la Wishlist
  y lo que pides suelto). Son filas normales: se analizan (sabrás si lo que
  has bajado es FAKE), se reproducen, se les ve el espectro y **cuentan en
  los chips** de arriba.
  - Lo que está a medio bajar (`.incomplete`) no sale.
  - No se mezclan con tu música: cuelgan de su propio nodo y no suman en
    los contadores de tus carpetas.
  - Clic derecho → **📥 Mandar a la biblioteca…** para colocar un tema
    donde tú digas (y queda registrado en la auditoría).



- **Ayuda → 🧪 Pasar los tests…** Maceta puede pasarse a sí misma la batería
  de pruebas en tu ordenador y enseñarte el resultado test a test, agrupado
  por fichero, con un resumen y un aviso al acabar. Después de una
  actualización, sirve para ver de un vistazo si la versión nueva está sana
  *aquí* y no solo en el ordenador donde se escribió.

## 0.5.4 — 2026-11-27

- **Auditoría: todo lo que Maceta hace con tu música, registrado.** Nueva
  vista en **Estadísticas → 🧾 Auditoría** con el histórico por días:
  descargas (y de qué peer vinieron), sustituciones (con el motivo y dónde
  quedó archivado el original), archivados, conversiones y marcados a mano.
  Cada línea dice **si lo decidió Maceta sola o lo pediste tú**.
  - Filtros por periodo, tipo de evento y texto; resumen con totales y la
    hora del día con más movimiento.
  - Doble clic en una línea → el detalle completo del evento.
  - **⬇** exporta a CSV lo que estés viendo.
  - Clic derecho en una canción → **🧾 Historial de esta canción…**: su vida
    entera, de la búsqueda a la sustitución.
  - El registro vive en `~/.maceta-audit.jsonl` y sobrevive a los reinicios.



- **Botón ❌ en Biblioteca: sacar de «Sustituidas» lo que sigue en rojo.**
  El ✅ da por buenas las sustituciones que quedaron bien; el nuevo ❌ hace
  lo contrario con las que siguen siendo FAKE o dieron error: les quita la
  marca y vuelven a su estado para poder rebuscarlas. Sin selección va a
  por las rojas; con selección, por lo que marques. No toca ningún fichero.

## 0.5.2 — 2026-11-27

- **El chip y el filtro «Solo pdtes. sustituir» se recuerdan de verdad.**
  Se restauraban un cuarto de segundo después de abrir, y en ese hueco se
  guardaba el valor por defecto: si cerrabas rápido, se perdían. Ahora
  nacen ya con lo que tenías.
- **Cerrar Maceta guarda todo**, no solo los paneles y las columnas.

## 0.5.1 — 2026-11-27

- **Arreglado: ya no se olvida la carpeta de la biblioteca.** Al arrancar,
  Maceta guardaba la carpeta «vacía» antes de restaurar la tuya; si la app
  se cerraba (o abrías una segunda ventana) en ese instante, al reabrir
  salía la biblioteca en blanco y había que volver a elegir la carpeta.
  Ahora la carpeta guardada solo se borra si vacías la lista a propósito.

## 0.5.0 — 2026-11-27

- **Los paneles se quedan donde los dejas.** Al arrastrar un divisor en
  Actividad Soulseek (o en Biblioteca/Mensajes) el tamaño se mantiene al
  cambiar de pestaña y al reabrir Maceta. Antes, volver a la pestaña
  recolocaba los paneles como estaban al arrancar y se perdía el ajuste.

## 0.4.99 — 2026-11-26

- **Ventanas centradas.** Los popups (comparar, opciones, reportar, etc.)
  salen centrados en la pantalla, no por las esquinas.
- **Sin popups automáticos al sustituir.** Las sustituciones dudosas ya no
  interrumpen con una ventana: se mandan a **Revisar** y las miras a mano
  cuando quieras (ahí abres el comparador tú). Lo clarísimo (≥ el % que
  pongas) se sustituye solo.
- **Comparador más pequeño** para que quepa entero: dos formas de onda
  (original y descarga) en vez de tres, y gráficas algo más bajas.

## 0.4.98 — 2026-11-26

- **Arreglada la reanudación de la cola al reabrir.** Antes solo reanudaba
  las canciones de la carpeta que tuvieras cargada; ahora retoma **todo lo
  que dejaste en proceso** (por ruta del fichero), aunque estés en otra
  carpeta o no cargues ninguna. Lo que estabas haciendo no se pierde.

## 0.4.97 — 2026-11-26

- **Forma de onda estilo VirtualDJ en la comparación.** Al confirmar una
  sustitución, además de los espectros ahora ves la **forma de onda** de las
  dos canciones (coloreada por graves/medios/agudos) y una tercera
  **superpuesta** (original en rojo, descarga en verde) para ver de un
  vistazo si coinciden en el tiempo — o sea, si son la misma.

## 0.4.96 — 2026-11-26

- **Botones arriba en Actividad.** Los botones de cada panel (Búsquedas,
  Resultados, Descargas) se mueven a la cabecera, a la derecha del título,
  dejando más alto para las tablas.
- **Confirmar sustitución con los espectros.** El aviso «¿Es la misma
  canción?» ahora enseña los **dos espectros** (original vs descarga) + el %
  de parecido, para ver de un vistazo si son la misma, estilo VirtualDJ.
- **Opción «dejar el nombre de la descarga».** En el diálogo de comparar,
  una casilla para sustituir conservando el nombre del fichero nuevo en vez
  de renombrarlo al del original.
- En el comparador de espectros, la **duración total** se ve antes de darle
  al play (ya no pone 00:00).

## 0.4.95 — 2026-11-26

- **La cola de búsqueda ya no se pierde al cerrar.** Lo que tengas pendiente
  de buscar se guarda en disco y, al reabrir Maceta (y cargar la biblioteca),
  se reanuda solo donde lo dejaste. (Las de la Wishlist ya se guardaban en su
  lista.)

## 0.4.94 — 2026-11-26

- **% de parecido en la comparación de espectros.** El diálogo que enseña
  los dos espectros (original vs candidata) ahora calcula y muestra arriba
  el **% de parecido** automático, con color (verde/ámbar/rojo), para
  decidir con dato.
- **Arreglado: ahora sí recuerda el tamaño de los paneles.** Al arrastrar un
  divisor (p. ej. agrandar Búsquedas) se guarda y se mantiene al reabrir.

## 0.4.93 — 2026-11-26

- **Actividad Soulseek más espaciosa.** Quitados los títulos duplicados
  («Búsquedas» salía dos veces) y los marcos con borde que gastaban sitio:
  ahora cada panel (Búsquedas / Resultados / Descargas) tiene un único
  título compacto y las tablas son más grandes.

## 0.4.92 — 2026-11-26

- **Menos copias de la misma canción.** Cuando la escalada descarta una
  versión FAKE y prueba la siguiente, la descartada se manda a la **papelera**
  en vez de quedarse. Así no acabas con 3 copias de la misma canción ni
  llenando el disco. (La papelera es recuperable, no se borra de verdad.)

## 0.4.91 — 2026-11-25

- **Para de bajar cuando queda poco disco.** Nuevo ajuste *Opciones →
  Descargas → «Parar de bajar con menos de (GB)»* (por defecto **5 GB**,
  0 = sin límite). Cuando el disco baja de ahí, Maceta deja de bajar y te
  avisa; liberas espacio y vuelves a buscar para reanudar. Tampoco encadena
  más versiones (escalada) si queda poco sitio.
- Recordatorio de lo reciente que quizá no viste: **espacio libre** abajo a
  la derecha (rojo < 10 GB), **confirmación con %** antes de sustituir y
  **exigencia** configurable (estricto/medio/flexible), **modo de escaneo**
  rápido/completo, y los **colores** de carpetas y de Actividad editables.

## 0.4.90 — 2026-11-25

- **Espacio libre en la barra de abajo**: muestra los GB libres del disco de
  tu música y se pone **en rojo** cuando quedan menos de 10 GB, para que no
  te pille sin sitio bajando FLACs.

## 0.4.89 — 2026-11-25

- Arreglado un fallo al abrir **Opciones** (se rompía por los ajustes nuevos
  de exigencia/escaneo). Ya abre bien.

## 0.4.88 — 2026-11-25

- **No sustituir a ciegas.** Antes de reemplazar un original, si el parecido
  con la descarga no es clarísimo, Maceta te enseña **cuánto se parecen (un
  %)** y puedes **reproducir las dos para comparar** y decidir. Si no, va a
  Revisar (no sustituye).
- **Exigencia configurable** (Opciones → Descargas → «Exigencia para
  sustituir»): estricto (95%) / medio (90%) / flexible (82%) /
  personalizado, con explicación de cada valor. Por debajo del umbral no
  sustituye.
- **«No preguntar por encima de»** (por defecto 95%): ajusta a partir de qué
  parecido sustituye sola sin preguntar. A 1.00 pregunta siempre.
- **Modo de escaneo** (Opciones → Análisis): *completo* (por defecto) o
  *rápido* (30 s por canción) para bibliotecas enormes.

## 0.4.87 — 2026-11-25

- **Seleccionar todas en Actividad Soulseek** (pedido por un usuario):
  botón **☑** en Búsquedas, Resultados y Descargas, y **Cmd+A** ahora
  funciona en cualquiera de esas tablas (antes solo en Biblioteca). Útil
  para bajar/cancelar en bloque.
- **Colores del panel de Carpetas editables** (Preferencias → Colores):
  «Carpetas — con FAKE» y «Carpetas — limpia».

## 0.4.86 — 2026-11-25

- **Colores de Actividad Soulseek, ahora editables** (pedido por un
  usuario). El azul/cian de las búsquedas con resultado y los demás colores
  de estado (sin resultados, filtrada, ya descargada, relacionada) salen en
  *Preferencias → Colores* y se pueden cambiar al gusto.
- **Wishlist: botón 📂 para abrir la carpeta** donde se bajan los temas, y
  doble clic en un tema descargado para abrirlo en Finder.
- Arranque: la biblioteca se restaura antes (menos rato con la lista vacía).

## 0.4.85 — 2026-11-25

- **Filas más compactas y ajustables (pedido por un usuario).** Las tablas
  ya no dejan tanto espacio entre canciones, y además hay un ajuste nuevo:
  *Preferencias → Opciones → General → «Espacio entre filas»* (1.1 muy
  juntas … 2.6 muy aireadas). Se aplica al momento y se recuerda.

## 0.4.84 — 2026-11-25

- **Arreglado (reportado por un usuario):** en «Renombrar / tags» se
  cortaban abajo los botones Aplicar/Cancelar. Ahora la botonera tiene su
  sitio reservado y la ventana es más alta, así siempre se ven.
- Al capturar la pantalla para un reporte, el propio diálogo de reporte se
  oculta bien antes de la foto.

## 0.4.83 — 2026-11-25

- Arreglado: si tenías otra ventana abierta (p. ej. «Renombrar / tags»), no
  se podían pulsar los botones del diálogo «Reportar un problema» ni del
  editor de marcado. Ahora esos diálogos toman el foco al abrirse.

## 0.4.82 — 2026-11-25

- La ventana para marcar la captura ahora se **ajusta al tamaño de tu
  pantalla** (la imagen se ve más pequeña, ~60% de alto) para que quepan
  siempre los botones de abajo.

## 0.4.81 — 2026-11-25

- Captura de reportes (de verdad esta vez): el problema era que el fichero
  temporal empezaba por punto (oculto) y `screencapture` no escribe
  ocultos. Ahora usa un nombre normal. «Capturar y marcar» funciona.

## 0.4.80 — 2026-11-25

- **Arreglada la captura de pantalla de los reportes.** macOS no deja a
  `screencapture` escribir en la raíz de la carpeta personal, y ahí era
  justo donde Maceta intentaba guardar la foto («cannot write file to
  intended destination»). Ahora la guarda dentro de la carpeta de Maceta.
  Con el permiso de «Grabación de pantalla» concedido, «Capturar y marcar»
  ya funciona.

## 0.4.79 — 2026-11-25

- La captura de pantalla de los reportes ahora usa la ruta completa de
  screencapture y muestra el error exacto si falla, con el recordatorio de
  que hay que reabrir Maceta tras conceder el permiso de grabación.

## 0.4.78 — 2026-11-25

- Al **adjuntar una imagen** en un reporte, se abre también el **pincel**
  para marcarla (antes solo se podía marcar la captura automática). Así, si
  haces la captura con Cmd+Shift+4 y la adjuntas, puedes señalar el problema
  igualmente — sin necesitar el permiso de grabación de pantalla.

## 0.4.77 — 2026-11-25

- **Marcar la captura con un pincel.** En «Reportar un problema», botón
  «📸 Capturar y marcar…»: Maceta saca la captura de la pantalla y abre un
  editor donde puedes **dibujar encima con un pincel** (rojo/amarillo/verde/
  azul, grosor fino/medio/grueso, deshacer, limpiar) para señalar
  exactamente qué falla. La imagen marcada se adjunta al reporte.

## 0.4.76 — 2026-11-25

- **Los reportes pueden llevar captura de pantalla.** En «Reportar un
  problema» ahora puedes adjuntar una imagen: Maceta intenta hacer la
  captura sola (la primera vez macOS pedirá permiso de «Grabación de
  pantalla»), y además hay un botón «📎 Adjuntar imagen…» para elegir una
  captura que hayas hecho con Cmd+Shift+4. Se guarda junto al reporte.

## 0.4.75 — 2026-11-25

- **El changelog (Ayuda → «Ver changelog…») muestra todas las versiones con
  su fecha**, para que puedas leer el historial de lo que se ha ido
  arreglando y añadiendo. Cada versión lleva ahora la fecha en que salió.

## 0.4.74 — 2026-11-25

- **Reportar un problema** (Menú → Ayuda → «🐞 Reportar un problema…»). Un
  formulario sencillo: eliges en qué parte del programa pasó, escribes qué
  ha pasado y qué esperabas, y se guarda en tu ordenador (`reportes.txt`,
  junto a Maceta) con la versión y el log técnico. No se envía nada por
  internet. Sirve para dejar notas que luego revisamos y arreglamos.

## 0.4.73 — 2026-11-25

- **Arreglo: slskd no arrancaba («Invalid configuration»).** Al «borrar
  todo» las descargas se eliminaba también la carpeta `.incomplete` que
  slskd necesita, y entonces slskd se negaba a arrancar. Ahora esa carpeta
  nunca se borra, y Maceta la recrea siempre antes de lanzar slskd.

## 0.4.72 — 2026-11-24

- **Limpiar duplicados** (Menú → Biblioteca → «🧹 Limpiar duplicados…»).
  Busca en la biblioteca cargada las canciones repetidas: idénticas (mismo
  contenido, aunque tengan distinto nombre) y la misma canción en distinta
  calidad (confirmado por huella Chromaprint). Agrupa cada canción, marca
  la **mejor para mantener** (lossless > 320 > menos, nunca un FAKE) y deja
  las sobrantes seleccionadas para **enviar a la papelera** (nunca borra: va
  a la papelera y es recuperable). Te dice cuántos MB recuperas.

## 0.4.71 — 2026-11-24

- **El chip «⚠ Revisar» ahora es global** y junta TODO lo que está por
  revisar: ya no depende de la carpeta que tengas activa (muestra las de
  toda la biblioteca), y además incluye los temas de la **Wishlist** que
  salieron «a revisar» (marcados como venidos de descargas, con su corte y
  veredicto). Así tienes un único sitio con todo lo que hay que mirar. El
  resto de chips siguen acotados a la carpeta activa.

## 0.4.70 — 2026-11-24

- **La Wishlist verifica la calidad al bajar.** Como esos temas no tienen
  original que comparar, al descargarse Maceta los analiza solo: si están a
  **320 y no son FAKE**, los marca **✅ buena (OK)**; si no (bitrate bajo o
  corte sospechoso), los pone en **⚠ revisar** con el motivo, para que los
  mires. El contador muestra «N buenas · M a revisar». «Limpiar» quita las
  buenas y deja las de revisar.

## 0.4.69 — 2026-11-24

- En la Wishlist, el botón de buscar ahora pone **«🔎 Buscar todos»** (con
  texto, más claro): lanza la búsqueda y descarga de todos los temas que
  aún no tienes bajados.

## 0.4.68 — 2026-11-24

- En *Importar de Spotify*, botón nuevo **«➕ Añadir los que faltan»**: mete
  de golpe todos los temas que NO tienes ya en la biblioteca, sin tener que
  seleccionarlos a mano. Sigue estando «Añadir seleccionados» para elegir.

## 0.4.67 — 2026-11-24

- **Nueva pestaña «🎧 Wishlist».** Los temas que importas de Spotify ahora
  van a una lista propia que se guarda entre sesiones, con su estado:
  *pendiente · buscando · descargando · ✅ descargado · ✗ no encontrado*.
  Desde ahí puedes buscar los pendientes, reintentar los que no salieron,
  quitar temas o limpiar los ya descargados. Al importar de Spotify, Maceta
  te lleva directo a esta pestaña.

## 0.4.66 — 2026-11-24

- **Importar de Spotify ahora avisa de lo que ya tienes.** Al traer los
  temas de una playlist, Maceta comprueba cuáles ya están en tu biblioteca:
  los marca en **amarillo** con el fichero que coincide (para que compares)
  y los deja **deseleccionados**. Los que te faltan quedan seleccionados.
  Tú eliges qué añadir con «➕ Añadir seleccionados» — por defecto solo baja
  lo que no tienes.

## 0.4.65 — 2026-11-24

- **Importar playlists de Spotify.** Nuevo botón 🎧 en *Actividad Soulseek*
  (junto a la caja de búsqueda): pega el enlace de una playlist, álbum o
  canción de Spotify, Maceta saca la lista de temas y los mete en la cola
  para bajarlos de Soulseek — como una lista de deseos. Van a la carpeta de
  descargas. No necesita cuenta ni registro de Spotify (usa el reproductor
  público embebido). Playlists muy grandes pueden venir recortadas; verás
  cuántos temas se encontraron.

## 0.4.64 — 2026-11-24

- **Las sustituciones automáticas ya aparecen en «Sustituidas» al
  instante.** Antes, cuando Maceta sustituía sola una canción (tras
  bajarla y verificarla), el fichero se cambiaba bien pero el contador del
  chip no se actualizaba: la fila parecía desaparecer y no salía en
  «Sustituidas» hasta re-escanear. Ahora refresca igual que la sustitución
  manual. (Las que sustituías a mano siempre funcionaron.)

## 0.4.63 — 2026-11-24

- **Arreglo de la escalada:** cuando una descarga resulta ser *otra*
  canción («no coincide»), vuelve a ir al bucket **Revisar** (para mirarla
  a mano) en lugar de re-lanzarse a por otra versión. La escalada
  automática queda solo para cuando la calidad sigue siendo FAKE/baja, que
  es lo pedido. (En 0.4.62 el «no coincide» también escalaba y por eso
  Revisar se quedaba a 0 y las canciones daban vueltas en «En proceso».)

## 0.4.62 — 2026-11-24

- **Escalada automática ante FAKE.** Si bajas una versión y al analizarla
  sigue siendo FAKE (o de calidad por debajo del mínimo), Maceta baja sola
  la **siguiente mejor versión** de la misma búsqueda (ordenadas por
  codec/tamaño/calidad) y vuelve a comprobarla — subiendo hasta dar con
  una buena o agotar las versiones. Evita repetir el mismo fichero (mismo
  nombre y tamaño). Se puede apagar: *Opciones → «Si FAKE, probar
  siguiente versión»* (viene activado).

## 0.4.61 — 2026-11-24

- El contador de la cola vuelve a mostrar el total: *«📤 312 por buscar
  (de 350)»*, además del botón «📤 Cola…» para verla y cancelar.

## 0.4.60 — 2026-11-24

- **Cola de búsqueda visible y cancelable.** Cuando mandas muchas
  canciones a buscar, ahora puedes verlas: botón **«📤 Cola…»** en el
  resumen de Actividad Soulseek. Abre una ventana con la lista de lo que
  queda por buscar y te deja **quitar las que selecciones** o **vaciar la
  cola** entera. No cancela la que está buscando en ese instante, y no
  borra ni toca ningún fichero — solo deja de buscarlas.

## 0.4.59 — 2026-11-24

- **Contador «por buscar»** en el resumen de Actividad Soulseek. Cuando
  mandas muchas canciones a buscar desde Biblioteca (p. ej. todos los
  FAKE), Maceta las busca de una en una (cada búsqueda tarda su rato), y
  ahora ves cuántas quedan: *«📤 38 por buscar (de 50)»*. Baja en vivo y
  desaparece al terminar.

## 0.4.58 — 2026-11-24

- **Arreglado: canciones que volvían a «sin analizar» al reabrir.** El
  índice validaba la fecha del fichero de forma estricta, así que dos
  copias idénticas de una canción (en carpetas distintas, o con la fecha
  tocada) no se reconocían entre sí: analizabas una y la otra seguía
  pendiente, turnándose sin fin. Ahora manda la huella del contenido: si
  es la misma canción, su análisis vale aunque cambie la fecha. En una
  biblioteca real bajó de 36 pendientes «fantasma» a solo las 2 que de
  verdad están corruptas.
- **Rebúsquedas relacionadas**: al seleccionar una búsqueda en Actividad,
  las del mismo tema (variantes/rebúsquedas del mismo artista) se
  **resaltan en verde** solas. Y botón derecho sobre una descarga →
  «🔗 Búsquedas relacionadas» salta a su búsqueda y resalta las parientes.
  (Se quitó el buscador de texto anterior.)

## 0.4.57 — 2026-11-24

- **Filtro de búsquedas** en Actividad Soulseek: una caja 🔎 encima del
  panel de Búsquedas para encontrar una búsqueda entre muchas escribiendo
  parte de la query (p. ej. «bluetech» deja solo las de ese artista).
- **🔗 Búsquedas relacionadas** (botón derecho sobre una búsqueda o una
  descarga): filtra las búsquedas por la palabra distintiva (el artista),
  para ver de un vistazo todas las relacionadas.

## 0.4.56 — 2026-11-24

- **Botón «✅ Dar por buenas» las sustituidas → Listas.** Las canciones
  sustituidas ya pasaron la verificación de audio al reemplazarlas, así
  que ahora puedes moverlas a Listas sin re-analizarlas: un botón en
  Biblioteca (o botón derecho → «✅ Dar por buena → Listas»). Actúa sobre
  lo seleccionado, o sobre todas las sustituidas que estés viendo. **Se
  queda entre reinicios** (antes volvían a aparecer como pendientes al
  reabrir, porque el fichero sustituido es nuevo y estaba sin analizar).

## 0.4.55 — 2026-11-24

- **Diagnóstico de Soulseek** (menú Soulseek → 🩺 Diagnóstico de
  Soulseek…). Revisa de una vez todo lo que suele fallar y lo arregla:
  que slskd responda, que esté conectado a la red, que **descargue donde
  Maceta mira** (si no, un botón lo arregla editando su config y
  reiniciándolo), y que **compartas algo** (si tu carpeta está vacía te
  avisa — es la causa de que muchas descargas se queden en cola). Cada
  línea con su ✓/⚠/✗ y un botón de arreglo donde lo hay.
- El instalador descarga también **fpcalc** (la huella acústica de la
  versión anterior), así que la identificación precisa de canciones
  funciona de serie.

## 0.4.54 — 2026-11-24

- **Verificación de canciones con huella acústica (Chromaprint).** Para
  decidir si una descarga es la misma canción que tu original, Maceta
  usaba una comparación por cromagrama que se equivocaba con música que
  suena parecida (el psytrance daba falsos positivos y dejaba
  duplicados). Ahora usa Chromaprint — la huella de AcoustID/MusicBrainz,
  diseñada justo para esto: identifica la misma grabación aunque cambie
  el bitrate o el recorte. Validado con canciones reales: misma canción
  da ~0.99, dos temas distintos ~0.52, con el umbral en 0.90 de margen.
  Si `fpcalc` no está instalado, cae a la comparación de antes, así que
  nada se rompe.

## 0.4.53 — 2026-11-24

- **Manual de Maceta integrado** (Ayuda → 📖 Manual de Maceta…). Una
  ventana con 19 secciones que explican todo: cada pestaña, el explorador
  de carpetas, los chips, cómo detecta los fakes, todos los menús entrada
  por entrada, los menús de clic derecho, la carpeta archivo/, las
  estadísticas, las opciones y los atajos de teclado.

## 0.4.52 — 2026-11-24

- **Maceta ya no borra nada de forma permanente — nunca.** Todo lo que
  antes se eliminaba de verdad (descargas que borras a mano, "Borrar
  TODO", los parciales de `.incomplete/`, el FLAC que se convierte a MP3)
  ahora va a la **papelera del sistema**, recuperable. Si por lo que sea
  la papelera del sistema no estuviera disponible, se mueve a una
  papelera propia dentro de la carpeta de Maceta: en ningún caso se
  pierde. Los diálogos lo dicen: "van a la papelera, recuperables".

## 0.4.51 — 2026-11-24

- **Botón "🧹 Limpiar archivo…"** en Preferencias → Opciones → Descargas.
  Devuelve a la biblioteca los originales que Maceta archivó al sustituir
  y que merece la pena recuperar: buenos (320+ o lossless) y que no estén
  ya duplicados. Deja en `archivo/` las copias repetidas y las de baja
  calidad. Dice cuántas restaura y cuántas se quedan, y no borra nada.

## 0.4.50 — 2026-11-23

- **Reproductor con barra para moverte por la canción.** Antes dependía
  de `ffplay` (que no siempre viene con ffmpeg) y no dejaba avanzar ni
  retroceder. Ahora decodifica con ffmpeg y reproduce con control de
  posición: en el diálogo **Comparar**, cada versión tiene su barra, así
  puedes saltar al mismo punto de las dos y comparar de verdad. Si falta
  la librería de sonido, cae a `afplay` (nativo de macOS) sin barra.
- **El selector de calidad ya no se abre vacío.** Cuando forzabas elegir
  a mano pero ningún resultado pasaba el filtro, salía un diálogo sin
  nada. Ahora te dice "ninguno pasa el filtro, nada que elegir" en vez
  de abrirlo.
- **Búsquedas en cian**: las que han terminado, tienen resultados
  aceptables, pero aún no has bajado ninguna. Antes salían en negro,
  indistinguibles de las que siguen en curso. Verde = bajada, cian =
  lista para que elijas, rojo = nadie respondió, ámbar = todo filtrado.
- **Estadísticas "Si fuera física"**: cuántos CDs, cintas (C-90),
  vinilos y MiniDiscs ocuparía tu colección, la altura de la torre de
  CDs, lo que pesaría, y cuántos CDs llenaría cada categoría.

## 0.4.49 — 2026-11-22

- **Las sustituidas se recuerdan entre reinicios.** El estado «✓
  sustituido» solo vivía en memoria, así que al cerrar Maceta las
  canciones sustituidas perdían la marca y volvían a contarse como una
  canción más. Ahora se guarda en el índice (por huella de contenido):
  reinicies cuando reinicies, siguen en el chip «Sustituidas» hasta que
  las reanalices tú.

## 0.4.48 — 2026-11-22

- **Arreglado: las canciones sustituidas no salían en el chip
  «Sustituidas».** La columna Calidad las marcaba bien («⬇ Sustituida»),
  pero el contador de arriba las metía en «Sin analizar» y marcaba 0.
  El chip miraba si la canción estaba analizada antes que su estado de
  Soulseek, y como sustituir deja la canción pendiente de reanálisis,
  caía en el saco equivocado. Ahora el chip usa el mismo orden que la
  columna: una sustituida es una sustituida aunque haya que reanalizarla.
  Lo mismo valía para «en proceso» (convirtiendo, en cola). El contador
  se actualiza solo al sustituir, sin tener que tocar nada.

## 0.4.47 — 2026-11-22

- **Cuando slskd no arranca, ahora te dice por qué.** Maceta lanzaba
  slskd mandando su salida a `/dev/null`, así que el error real se
  perdía y solo quedaba un *"no respondió tras arrancar (revisa
  config/logs)"* inútil. Ahora guarda su salida en
  `~/.maceta-slskd.log` y el aviso incluye las líneas de error:
  *"fatal: Invalid configuration: …"*.
- **"Probar conexión" responde de verdad.** El resultado aparecía en una
  etiqueta al fondo del diálogo, lejos del botón, y la petición se hacía
  en el hilo de la interfaz, que se quedaba congelada hasta 5 s sin
  decir nada. Ahora sale **al lado del botón**, dice "Probando…" al
  instante, va en segundo plano y explica el fallo: *"Nadie responde en
  http://localhost:5030. ¿Has arrancado slskd?"* o *"slskd responde pero
  rechaza la API key"*.

## 0.4.46 — 2026-11-22

- **Barras de botones solo con iconos**, estilo macOS: al pasar el ratón
  por encima sale un globo diciendo qué hace cada uno. 45 botones
  pasaron a icono en Biblioteca, el explorador, Actividad y Descargas.
  Los que cambian según el contexto lo dicen en el globo — *"Analizar
  estas 3 (📂 Darkwave)"*.
- **Fuera el cuadro de "sonando"** de la barra de Biblioteca: ocupaba la
  mitad del ancho para repetir algo que ya se ve. Lo que suena aparece
  ahora en la barra de estado.
- **El instalador comprueba ffmpeg y ofrece instalarlo.** Ya lo instalaba
  con conda, pero dentro del entorno (`~/miniforge3/envs/maceta/bin/`),
  así que `which ffmpeg` no lo encontraba y parecía que faltaba. Ahora
  lo dice explícitamente, y si de verdad no está pregunta si instalarlo
  (por conda o Homebrew). Funciona incluso con `curl … | bash`, leyendo
  la respuesta del terminal.

## 0.4.45 — 2026-11-21

- **Arreglado: elegir carpeta mientras otra se está escaneando duplicaba
  filas.** Cada escaneo lleva número; si empiezas otro, el anterior
  descarta sus lotes en vez de seguir insertando en la misma tabla. En
  el log del usuario llegaron a solaparse **tres escaneos de 11.099
  ficheros** peleándose por el disco: 175 s, 113 s y 98 s a la vez.
- El índice se guarda también al terminar un escaneo, no solo tras
  analizar: así el arranque siguiente ya es instantáneo aunque no hayas
  analizado nada.

## 0.4.44 — 2026-11-21

- **Arrancar ya no cuesta un minuto.** La carpeta siempre se guardaba y
  se volvía a abrir sola, pero releer los tags de 11.000 canciones son
  ~67 segundos en los que la lista parece vacía. Ahora el índice guarda
  también los metadatos (formato, bitrate, SR, duración) y un mapa
  ruta→huella, así que las canciones conocidas se listan **sin tocar el
  disco más que para un `stat`**.
  Medido en una biblioteca real de 4.559 canciones: de 6,0 ms por
  fichero a 0,04 ms — de ~27 s a menos de medio segundo. La primera vez
  tras actualizar sí lee los tags, para llenar el índice.
- Si mueves una canción de carpeta, se la sigue reconociendo por su
  huella; el mapa de rutas solo es un atajo para lo que no se ha movido.

## 0.4.43 — 2026-11-21

- **Arreglado "Encontrar en Biblioteca"**: saltaba a la pestaña pero la
  canción se quedaba sin marcar. Dos causas: el árbol de carpetas seguía
  marcando la subcarpeta anterior (y el siguiente evento volvía a
  filtrar, escondiendo la fila), y con un análisis en marcha los
  refrescos del filtro se llevaban la vista. Ahora el explorador vuelve
  a la raíz, la fila se reengancha si estaba oculta y la selección se
  reafirma un instante después. El estado dice además **en qué carpeta
  está**: *"📍 Guns N' Roses - Don't Cry.mp3 · en 📂 ROCK"*.
- Si la canción **no está en la biblioteca cargada** pero Maceta sabe de
  dónde salió (porque guardó el enlace al descargarla), te ofrece abrir
  esa carpeta y la busca sola al terminar de cargarla.

## 0.4.42 — 2026-11-21

- **"🔍 Encontrar en Biblioteca"** por botón derecho en Actividad
  Soulseek — sobre una búsqueda, un resultado o una descarga — y también
  en la pestaña Descargas. Salta a Biblioteca, **quita los filtros que
  la esconderían** y deja la canción marcada. Para encontrarla usa, por
  este orden: el enlace que se guardó al encolar la descarga, la
  búsqueda asociada a la fila, y el parecido del nombre.
- **Tipografía configurable** en Opciones → Apariencia: elige entre las
  tipografías instaladas y el tamaño base de la interfaz. Afecta a
  menús, botones y tablas. «(la del sistema)» devuelve la de macOS, y
  cada tabla conserva además su A− / A+.

## 0.4.41 — 2026-11-21

- **IMPORTANTE: los botones actúan sobre la carpeta que tengas abierta.**
  Si seleccionas "Darkwave" en el explorador, *Analizar* y *Buscar fakes*
  trabajan sobre esas canciones, no sobre las 11.000 de la biblioteca.
  Lo mismo con un chip o un filtro de texto activo: los botones operan
  sobre **lo que estás viendo**, y lo dicen — *"🔎 Analizar estas (3)"*,
  *"⬇ Buscar fakes de aquí"*. Buscar fakes pide confirmación con el
  número y el ámbito.
- **El índice va por huella de la canción, no por ruta.** Se identifica
  con un md5 del tamaño más los primeros y últimos 128 KB, así que si
  mueves o renombras un fichero **sigue sabiendo que está analizado**.
  Las entradas del índice viejo se migran solas la primera vez que se
  tocan, sin perder nada. Cuesta ~1 ms por canción.
- **Los números del explorador bajan en vivo** mientras analizas, en vez
  de quedarse congelados hasta el final.
- **El aviso de backup se puede cerrar** con la ✕. Vuelve a salir en cada
  arranque: el aviso importa.
- **Las columnas se ajustan al cambiar el tamaño de letra**, escalando lo
  que haya — si estrechaste una columna a mano, sigue siendo la estrecha.
- **Modo compacto**: Formato, Bitrate y SR se juntan en una sola celda
  estrecha (`● 320`, `◆ FLAC·96k` — el sample rate solo aparece si no es
  44.1 kHz). Se activa y desactiva con la casilla *Compacto*. Libera
  unos 145 px de ancho para el nombre del fichero.

## 0.4.40 — 2026-11-21

- **Fuera la barra de arriba**: el botón de seleccionar carpeta y la
  ruta se han movido al panel izquierdo, encima del explorador. La
  tabla gana una fila entera de alto.
- **Tamaño de letra por tabla**: dos iconitos `A−` / `A+` encima de cada
  tabla — Biblioteca, explorador, Búsquedas, Resultados, Descargas de
  Actividad, pestaña Descargas y Estadísticas. Cada una recuerda el
  suyo, y el alto de fila se ajusta solo.

## 0.4.39 — 2026-11-21

- **Explorador de carpetas en Biblioteca.** Apuntas a la raíz de tu
  música y a la izquierda sale el árbol de subcarpetas con sus números:
  temas, fakes y pendientes, sumados hacia arriba. Al seleccionar una
  carpeta, **toda la Biblioteca trabaja sobre ella** — los chips pasan a
  ser las estadísticas de esa carpeta.
- **🔄 Re-escanear carpeta**: vuelve a mirar el disco y recoge lo nuevo
  sin perder el análisis de lo que ya estaba, y quita lo que ya no
  existe. Las carpetas cambian; ahora no hay que recargar la biblioteca
  entera para ver lo que has añadido. También por botón derecho:
  analizar solo lo pendiente de esa carpeta, o abrirla en el Finder.
- **Pestaña 📊 Estadísticas**: siete secciones con todo — resumen
  (espacio, duración total), calidad, formatos y bitrates, espectro,
  ritmo y duración, ranking de carpetas, y artistas con frikadas: el
  fake más descarado, el artista peor servido, posibles duplicados, la
  canción más lenta y la más rápida, cuánta música te queda sin
  analizar. Se calcula **en segundo plano** sobre toda la biblioteca o
  solo sobre la carpeta seleccionada; puedes seguir trabajando mientras.

## 0.4.38 — 2026-11-21

- **Las búsquedas ya descargadas se ven en verde.** La tabla de
  Búsquedas queda así de un vistazo: verde = ya bajada, rojo = nadie
  respondió, ámbar = respondieron pero no pasan tus filtros. El verde
  aguanta aunque limpies la lista de descargas de slskd.

## 0.4.37 — 2026-11-21

- **Usuarios que cancelan, fuera.** Si un peer nos tumba 3 descargas en
  una hora (configurable), deja de usarse al elegir resultados. La lista
  se edita a mano en **Soulseek → 🚫 Usuarios baneados…**: quitar,
  añadir o vaciar. Las cancelaciones **nuestras** no cuentan contra el
  peer.
- **Búsqueda inteligente**: si la consulta exacta no devuelve nada,
  Maceta reintenta sola con variantes más cortas — quita relleno
  ("the", "feat", "remastered", años sueltos) y se queda con lo
  distintivo. "21st Century Schizoid Man _ Alterd States" pasa a
  buscarse como "21st Century Schizoid Man". El estado indica con qué
  variante se encontró.
- **Resumen en Actividad**, al estilo de los chips de Biblioteca:
  cuántas búsquedas hay, cuántas en curso, cuántas con respuesta y su
  porcentaje, cuántas sin nada y cuántas filtradas; y para descargas,
  cuántas bajando, en cola, completadas y caídas.
- **Las búsquedas se colorean**: en rojo las que no obtuvieron ninguna
  respuesta, en ámbar las que respondieron pero cuyos ficheros no pasan
  tus filtros. De un vistazo sabes si el problema es que nadie la tiene
  o que estás pidiendo demasiada calidad.
- **Arreglado el popup de novedades**: fondo oscuro y letras claras. Antes
  fijaba el fondo pero no el color del texto, así que en modo oscuro
  salía blanco sobre blanco.
- **Botón "Mostrar todas" en Descargas**: añade una fila por cada
  búsqueda que no llegó a descargar nada, diciendo por qué — *"#17 —
  sin resultados"*, *"#21 — 2 ficheros, ninguno pasa el filtro"*,
  *"buscando…"*. Antes esas búsquedas simplemente no aparecían y
  parecía que se hubieran perdido.
- **Sustituir manualmente ordena por parecido**: la descarga que
  corresponde a la canción sale la primera, en verde y preseleccionada,
  con una columna de % de parecido. Si la bajó Maceta, se marca
  directamente como enlazada. Antes había que buscarla a ojo entre
  todas las descargas.
- Si slskd responde `409` porque ya hay una búsqueda igual en marcha,
  Maceta se engancha a esa en vez de fallar con un error críptico.

## 0.4.36 — 2026-11-21
- **ARREGLADO: la pestaña Actividad se quedaba con un solo panel.** Al
  guardar la posición de los divisores, un panel de una pestaña que
  todavía no se había mostrado reportaba una posición absurda, y al
  reabrir Maceta eso aplastaba Búsquedas y Resultados. Ahora ni se
  guardan ni se restauran posiciones que dejarían un panel por debajo de
  60 px, y los divisores de cada pestaña se aplican al abrirla. Si ya te
  había pasado, se arregla solo al actualizar.
- **"Seleccionar carpeta…" abre donde estuviste**: en la carpeta en uso,
  o en la última reciente que siga existiendo.

## 0.4.35 — 2026-11-21

- **Índice de análisis: no se escanea dos veces lo mismo.** Maceta guarda
  el BPM y el corte espectral de cada fichero en `~/.maceta_index.json`.
  Al abrir una carpeta ya analizada, las canciones aparecen con su
  veredicto **al instante**, sin decodificar nada. "Analizar todas" se
  salta lo que ya está hecho y te lo dice en la barra de estado.
- **Botón 🔄 Re-analizar** para forzar: ignora el índice y vuelve a medir.
  Actúa sobre la selección, o sobre toda la lista si no hay nada
  seleccionado (preguntando antes). También en el menú Análisis y en el
  menú contextual.
- El índice se invalida solo si el fichero cambia de tamaño o fecha, o si
  cambias la sensibilidad del detector. **El veredicto no se guarda: se
  recalcula**, así que cambiar el corte de FAKE en Opciones reclasifica
  toda la biblioteca al momento, sin volver a analizar.
- **Los resultados que no pasan el filtro ya no desaparecen.** Antes, si
  los 13 ficheros encontrados eran todos de bitrate bajo, el panel de
  Resultados se quedaba vacío sin explicar nada. Ahora salen **en gris y
  en cursiva con el motivo** al lado (`~133 kbps`, `formato ogg`), y si
  quieres bajar uno igualmente puedes: te pide confirmación listando
  cuáles no cumplen.
- Dos opciones nuevas: *Recordar análisis ya hechos* y *Vaciar índice*.

## 0.4.34 — 2026-11-21

- **ARREGLADO: las búsquedas que no llegaban a 250 respuestas no bajaban
  nada.** slskd no sirve ni una respuesta mientras la búsqueda está
  `InProgress` — con 242 respuestas contadas, `/responses` devolvía 0 —
  y Maceta leía a los 15 segundos, siempre antes de tiempo. Solo
  funcionaban las búsquedas que tocaban el límite de 250 respuestas,
  porque ese límite cierra la búsqueda al instante. Ahora Maceta cierra
  la búsqueda ella misma (`PUT`, que conserva lo recogido) antes de leer,
  y además espera lo suficiente para que slskd pueda cerrarla sola: la
  espera eran 25 s cuando el propio slskd necesita 30.
- **La ventana se queda como la dejaste**: tamaño, posición, pestaña
  abierta y los divisores de los paneles se guardan y se restauran. Si
  la posición guardada cae fuera de las pantallas actuales (un monitor
  que ya no está), se conserva el tamaño y se centra.
- **Carpetas recientes** en el menú Archivo: las últimas 8 carpetas
  analizadas, un click para volver a cualquiera. Las que ya no existen
  se filtran solas.
- Dos opciones nuevas en el panel: *Reabrir la última carpeta al
  arrancar* y *Olvidar posición* de la ventana.
- **Instalador para macOS**: `install-mac.sh` monta Miniforge si hace
  falta, crea el entorno, clona el repo y deja un `Maceta.app` en
  Aplicaciones con el logo de icono.

## 0.4.33 — 2026-11-21

- **Logo propio**: Maceta ya tiene icono de ventana. Si `logo.png` está
  junto a `maceta.py`, se usa automáticamente; si no está, Tk se queda
  con el icono por defecto y no pasa nada.
- Proyecto preparado para publicarse: licencia GPL-3.0, README nuevo y
  suite de tests al día (91, todos en verde).

## 0.4.32 — 2026-11-21
- **Arreglada la elección automática**: se bajaba el fichero más grande
  aunque se llamara distinto. Buscando "BLACK PUMAS - Colors" elegía
  "0114 - Colors Live from Brooklyn Paramount.flac" (52 MB, un directo)
  en vez de "Black Pumas - Colors.flac" (46 MB). Ahora **el nombre manda**:
  primero se mira si el resultado se llama como lo que buscaste, y solo
  después entran formato, tamaño y velocidad. El selector manual también
  ordena así, pinta en verde los que se llaman igual y en gris los que
  no, y deja preseleccionado el primero.
- **Panel único de opciones** (Preferencias → ⚙ Opciones…, o ⌘,): 40
  ajustes repartidos en Análisis, Búsqueda, Descargas, Reintentos,
  slskd, Actualizaciones y Apariencia, cada uno con su explicación al
  lado. Incluye cosas que antes estaban cableadas en el código y no se
  podían tocar: target de calidad, mínimo aceptable, corte en Hz para
  marcar FAKE, sensibilidad del detector de corte, segundos de audio
  analizados, tamaño máximo de descarga, los dos umbrales de parecido
  de nombre, el parecido de audio para sustituir y cuántas rebúsquedas
  se intentan antes de preguntarte. Guardar aplica los cambios al
  momento, Cancelar deshace y hay botón de restaurar valores por
  defecto.
- Los diálogos sueltos de opciones de búsqueda, rebúsqueda automática,
  configuración de slskd y configuración de actualizaciones **se han
  fundido en ese panel**: los menús de siempre ahora lo abren en la
  pestaña que toca.

## 0.4.31 — 2026-11-21
Peticiones recogidas de las pruebas en equipos reales:

- **Descargas → 🗑 Borrar TODO**: vacía `downloads/` de golpe, parciales
  de `.incomplete/` incluidos, y poda el índice de links. Pide
  confirmación diciendo cuántos ficheros y cuántos MB. Esto borra de
  verdad — no pasa por `archivo/`.
- **Actividad → 🧹 Vaciar lista**: quita de slskd todas las entradas
  terminadas (completadas, canceladas y erroreadas) y deja las que
  siguen bajando. No toca ningún fichero. El botón "Limpiar" de antes
  sigue limpiando solo las completadas.
- **Sustituir desde Descargas, ahora automático**: el botón pasa a ser
  🪄 Sustituir (auto). Si la descarga la bajó Maceta, usa el link que se
  guardó al pedirla y sustituye sin preguntar. Si no hay link, busca en
  Biblioteca por parecido de nombre y lo confirma comparando el audio.
  Solo abre diálogo cuando no hay forma de saber a quién reemplaza — y
  ese diálogo llega ya ordenado por parecido, con columna **Parecido**,
  la candidata marcada en verde y preseleccionada.
- **Búsqueda exacta = descarga directa**: si algún resultado se llama
  igual que lo que buscaste (≥95% de parecido ignorando carpeta,
  extensión, número de pista y puntuación), se baja el mejor de esos sin
  abrir el selector de calidad, aunque tengas "preguntar calidad"
  activado. El estado lo marca con "· exacta". Las versiones distintas
  (Live, Radio Edit, covers) no cuentan como exactas y siguen
  preguntando.
- **Actividad → ⟳ Rebuscar canceladas**: recorre todas las descargas
  caídas (canceladas, erroreadas, timeouts y rechazadas), recupera la
  query con la que se pidió cada fichero, borra la entrada muerta de
  slskd y vuelve a buscar sola. Tras 3 intentos sin suerte con la misma
  query deja de insistir y abre el selector para que elijas a mano.
- **Biblioteca ya no se mueve sola**: la tabla dejaba de estar donde la
  habías puesto porque el análisis arrastraba la vista a cada fila que
  empezaba. Ahora la vista se queda anclada a la fila marcada, y si no
  hay ninguna marcada conserva la posición del scroll al filtrar.
- Cuando el rebusque automático agota los reintentos de varias
  canciones, Maceta pregunta **una sola vez por tanda** si quieres
  elegirlas a mano, en vez de una ventana por canción.
- **"A revisar" se parte en tres listas**: el chip mezclaba cosas muy
  distintas. Ahora hay **⚠ Revisar** (descargas cuyo audio no cuadra con
  el original), **❌ FAKE** (calidad real por debajo de la declarada) y
  **⛔ Error** (fallo técnico al analizar). Cada una con su contador y su
  porcentaje. Si la ventana es estrecha los chips se reparten solos en
  dos filas en vez de salirse por la derecha.

## 0.4.20 — 2026-11-21
- **Auto-selección más lista**: `choose_best` prioriza AHORA como
  regla dura los peers **con slot libre o cola=0**. Sólo si ninguno de
  los aceptables está disponible cae a los que tienen cola. Dentro de
  cada grupo el orden sigue siendo FLAC > WAV > MP3 → tamaño → score.
  Antes: un FLAC gigante con cola de 40 ganaba a un MP3 320 listo para
  empezar. Ahora empezamos ya.

## 0.4.19 — 2026-11-21
- Nueva columna **Cola** en Descargas de Actividad Soulseek. Muestra
  el `placeInQueue` que reporta slskd — así ves si tu descarga es la
  siguiente o hay 12 delante.
- Cuando una búsqueda devuelve **0 resultados aceptables** (todos los
  peers están por debajo del min bitrate exigido), el status ahora lo
  dice explícitamente en vez de dejar la panel vacío en silencio.
- Logging fino en `_on_search_selected` y `_populate_results` — si
  hay algún salto raro entre búsquedas veremos exactamente qué guard
  se disparó en `~/.maceta.log`.

## 0.4.18 — 2026-11-21
- **Fix crítico: bucle infinito en Actividad Soulseek**. Los logs
  reales mostraban **7500+ llamadas a `_fetch_results_worker` sobre el
  mismo sid en un segundo**, saturando Python y bloqueando la UI.
  Causa: el binding `<<TreeviewSelect>>` disparaba
  `_on_search_selected` + `_sync_dl_from_search`, y este segundo
  hacía `dl_tree.selection_set()` que a su vez disparaba el bind del
  dl_tree, que re-seleccionaba en search_tree, y vuelta a empezar.
  Fix: `_on_search_selected` es ahora idempotente (no repite fetch
  si ya está mostrando ese sid o hay uno en curso); los sync-guards
  mantienen la flag activa 150 ms para cubrir el evento async que
  dispara Tk tras `selection_set`; los syncs no hacen nada si la fila
  ya está seleccionada.
- Nueva referencia persistente **descarga → original**: cuando
  encolas una descarga para una fila de Biblioteca, se guarda un
  registro en `downloads/.maceta_links.json` con la ruta original,
  el nombre y la query. Sirve para que, aunque después vacíes la
  Biblioteca o cierres Maceta, siga siendo posible sustituir.

## 0.4.17 — 2026-11-21
- **Actividad Soulseek: acciones que ya no cuelgan Tk**. Todas las
  operaciones que hacen HTTP a slskd (cancelar búsqueda/descarga,
  limpiar completadas, limpiar todo, encolar descargas del panel
  Resultados, rebuscar, retry download) pasan ahora por un hilo
  aparte. Antes se ejecutaban en el hilo Tk y con los retries de red
  podían bloquearlo 10-30 s.
- Fix bug menor: en `_populate_results` había una segunda `status.set`
  que referenciaba una variable inexistente y silenciosamente lanzaba
  `NameError` cada vez que se cargaban resultados.
- Todos los workers loggean start / done / duración (`~/.maceta.log`).

## 0.4.16 — 2026-11-21
- **Las columnas ya no se autoencogen** al arrastrar una para
  agrandarla. Se aplica `stretch=False` + `minwidth` (mitad del ancho
  inicial) a todas las columnas de las 4 tablas: Biblioteca,
  Búsquedas, Resultados y Descargas de Actividad. Ampliar una columna
  ahora dispara el scroll horizontal si excede el ancho visible en vez
  de robar espacio a las demás.

## 0.4.15 — 2026-11-21
- Panel Resultados: nuevo orden de columnas
  `# · Fichero · Cola · Slot · MB · Ext · kbps · Usuario · Carpeta · Vel`.
  El `#` es el mismo `#N` de la búsqueda de la que provienen los
  resultados — así ves de un vistazo a qué búsqueda pertenece cada
  resultado.

## 0.4.14 — 2026-11-21
- **Cambiar de pestañas ya no bloquea la UI**:
  - Al entrar en **Descargas**, el escaneo del disco + lectura de
    metadata pasa a un hilo. Los ficheros se insertan en el tree en
    lotes de 50, dando aire a Tk entre lote y lote.
  - Al restaurar la última carpeta, `_scan_folder` inserta también en
    lotes (antes: 5000 tareas encoladas de una).
- **Filtro incremental**: `_apply_filter` sólo hace
  `reattach`/`detach` para filas cuya visibilidad **cambia**. Con 3000
  filas quietas → 0 llamadas al tree. Antes eran 3000 por refresh.
- **Búsquedas más generosas**: paso `searchTimeout=30000` (30 s) a
  slskd al arrancar cada búsqueda (default de slskd son 15 s). Da
  tiempo a peers lentos y reduce los `Completed, TimedOut` con 0
  resultados.
- Logs con timings de scan de descargas, scan de carpeta y filter
  (cuando pasa de 100 ms).
- **Panel Resultados reordenado**: columnas ahora en orden
  `Cola · Slot · MB · Fichero · Ext · kbps · Usuario · Carpeta · Vel`
  para que las tres decisiones clave (cuánto queue, si hay slot libre,
  tamaño) estén a la izquierda antes del nombre.

## 0.4.13 — 2026-11-21
- **Nuevos logs**: Maceta escribe a `~/.maceta.log` (rota a 2 MB × 3
  ficheros). Nivel INFO por defecto, ajustable con `MACETA_LOG=DEBUG`.
  Nuevo menú `Ayuda → 📋 Abrir log…`.
- **Se eliminan los pings HTTP** en el hilo Tk al pulsar "Bajar con
  Soulseek" o "Bajar de Soulseek". Eran llamadas de red síncronas que
  con los retries de 0.4.10 podían congelar la UI 10-20 s. Ahora
  cualquier fallo de conexión aparece como error en el status/fila
  cuando el worker realmente lo intenta.
- **Disco fuera del hilo Tk**: el `rglob(downloads/)` que hacía
  `_activity_reconcile` cada 4 s ahora se ejecuta en el hilo del
  poller, no en Tk. En bibliotecas con muchas descargas eso era el
  origen de los "freezes" al buscar.
- Cada búsqueda, batch y fetch de resultados loggea inicio/fin y
  duración — sabemos exactamente en qué se atasca si algo va lento.

## 0.4.12 — 2026-11-21
- **Actividad Soulseek ya no se cuelga**:
  - Al seleccionar una búsqueda, la lectura de resultados se hace en un
    hilo aparte. El Tk loop no se congela aunque slskd tarde 10 s en
    responder.
  - Al clickar en Resultados / cargar respuestas ya no hay ping HTTP
    "de calentamiento" bloqueante — se elimina la llamada redundante.
  - El poller de Actividad sólo re-pinta filas que han cambiado
    (diff contra el último snapshot). Evita repintar 100 filas iguales
    cada 4 s.
  - Sincronización #N búsqueda ↔ descarga simplificada.

## 0.4.11 — 2026-11-21
- Nuevo **🏷 Renombrar inteligente / editar tags** en el menú
  contextual de Biblioteca (click derecho sobre una fila).
  - Muestra los tags ID3/vorbis actuales (Título, Artista, Álbum,
    Nº pista, Año, Género), editables.
  - Botón **🪄 Auto-detectar desde nombre**: extrae artista y título
    del nombre del fichero limpiando prefijos de pista (`01.`,
    `007 -`), bloques `[…]/(…)/{…}`, tokens de bitrate/formato y
    underscores.
  - Vista previa del **nuevo nombre de fichero** que se calcula
    automáticamente como `Artista - Título.ext`. Editable a mano.
  - Dos checkboxes: `Actualizar tags ID3` y `Renombrar fichero` —
    puedes hacer una, otra o ambas.
- Búsquedas de Soulseek vuelven a ser **secuenciales** (una a la vez)
  para no saturar slskd ni el hilo Tk. El paralelismo de 0.4.10 se
  revierte.

## 0.4.10 — 2026-11-21
- **Búsquedas más fiables**:
  - Timeout de espera sube de 25 s a **60 s** y aceptamos parciales:
    con ≥5 respuestas tras 15 s ya damos por buena la búsqueda.
  - Todas las llamadas HTTP a slskd (start_search, get_responses,
    enqueue_download, list_*) reintentan una vez ante fallos de red
    transitorios con 0.5 s de backoff.
  - Batches (`Bajar todas FAKE`, `Bajar con Soulseek` con selección
    múltiple) corren **hasta 3 búsquedas en paralelo**.
- **⟳ Rebuscar auto** — nuevo checkbox en Actividad Soulseek. Cuando
  está activo, si una búsqueda falla ("sin resultados", "calidad baja"
  o error), se reprograma automáticamente. Configurable:
  - **Intervalo** entre reintentos (default 5 min).
  - **Máximo de reintentos** (default 10, `0` = infinito).
  - Configurar en `Preferencias → ⟳ Configurar rebúsqueda auto…`.
- Puedes detener el auto-retry para una canción concreta con click
  derecho → `🛑 Detener rebúsqueda auto`.
- **Duplicados en descargas**: al elegir el mejor resultado, si el
  fichero ya vive en `downloads/`, en vez de bajarlo otra vez marca
  `ya en descargas: …` y usa el existente.
- **Auto-limpiar Descargas**: cuando una sustitución completa, el
  fichero descargado deja de aparecer en la pestaña Descargas (ya está
  en su sitio final).
- **Editor de colores simplificado**: menos claves, click directo sobre
  el swatch → color picker → aplica y guarda al instante. Restaurar
  defaults con un botón.

## 0.4.9 — 2026-11-21
- Al auto-arrancar SoulseekQt ya no salta a primer plano. En macOS se
  lanza con `open -g -j` (oculto), en Windows con `SW_SHOWMINNOACTIVE`
  (minimizado sin robar foco). Podrás activarlo desde su icono si lo
  necesitas, pero por defecto no molesta.

## 0.4.8 — 2026-11-21
- **Comparador visual antes de sustituir**: al hacer "Sustituir" (desde
  Biblioteca o desde una descarga) ahora sale una ventana side-by-side
  con el original a la izquierda y la candidata a la derecha.
  - Metadata de cada uno (formato, kbps, SR, duración, MB).
  - **Espectros** de ambos calculados sobre 60 s del centro y dibujados
    con líneas guía a 16/19/20 kHz y marca en el corte detectado.
  - Botones **▶/⏹** independientes para reproducir cada lado.
  - Verdict local (`OK / FAKE / LOSSLESS`) según el corte medido.
- Solo cuando pulsas `✓ Sustituir` se mueve el original a `archivo/` y
  se pone la nueva en su sitio. Cancelar deja todo intacto.

## 0.4.7 — 2026-11-21
- **Opciones visibles en Biblioteca**: los 4 checkboxes de preferencias
  (`Preguntar calidad`, `Sustituir original`, `Autoconv FLAC→MP3 320`,
  `Forzar 320`) ahora se ven encima del miniplayer sin abrir el menú.
- **Persistencia de estado**: Maceta recuerda entre sesiones tu última
  carpeta, los 4 toggles, el chip activo y el filtro "Solo pdtes.
  sustituir". Al arrancar restaura la carpeta y la vuelve a escanear
  sola. Todo en `~/.maceta_config.json` (sección `user_state`).
- Actividad: columna `#` movida al **primer sitio** en Búsquedas y
  Descargas.
- Al seleccionar una búsqueda se **auto-selecciona la descarga** con
  el mismo `#N` (y viceversa) — así ves de un vistazo qué búsqueda
  disparó qué descarga.
- **Resultados** ordenados por defecto por **MB descendente**: el
  fichero más grande sube arriba. Los "320 kbps" mentirosos de 3 MB caen
  al final. Puedes reordenar clicando cualquier cabecera.

## 0.4.6 — 2026-11-21
- **Actividad Soulseek reorganizada**: Búsquedas y Resultados ahora están
  **lado a lado** en la parte de arriba (arrastra el divisor para
  redimensionar). Descargas queda debajo, ocupando el ancho completo.
- **Scrollbars horizontales** en todas las tablas para leer nombres
  largos sin cortar.
- **Descargas — botones repartidos en 2 filas** para que quepan todos
  sin salirse: playback + sustitución arriba, borrado + limpieza de
  incompletos abajo.
- Botones de Actividad con etiquetas más cortas (Cancelar / Rebuscar…
  / Limpiar / ↻) para caber cuando el pane está estrecho.

## 0.4.5 — 2026-11-21
- Nuevo botón **🧹 Limpiar no completados** en la pestaña Descargas.
  Vacía `downloads/.incomplete/` (los trozos que deja slskd cuando una
  descarga falla o se cancela). Confirma antes con tamaño total y avisa
  si hay descargas activas.

## 0.4.4 — 2026-11-21
- Nueva pestaña **Descargas**: lista independiente de todos los ficheros
  que hay en `downloads/`. Reproducir, sustituir, borrar, mostrar en
  Finder. Se refresca al abrir la pestaña.
- **Panel Resultados inline** en Actividad Soulseek: al clickar una
  búsqueda ves sus resultados abajo sin popup. Selección múltiple
  (Cmd/Shift+click) para bajarte varios ficheros de golpe (útil para
  álbumes). Nueva columna Carpeta.
- Nuevo botón **🔗 Sustituir original con esta…** en Descargas: elige el
  fichero descargado, luego a qué canción de Biblioteca reemplazar.
- **Popup de novedades** tras actualizar: al arrancar una versión nueva
  te sale un resumen con lo que cambió desde tu versión anterior (esta
  ventana).

## 0.4.3 — 2026-11-21
- **Descargas fuera de Biblioteca**: los ficheros que bajas ya no
  aparecen como filas en Biblioteca. Solo se ven en Actividad → Descargas
  mientras están en curso, y en el diálogo "Sustituir con descarga…".
- Nueva preferencia **Forzar 320** (off por defecto). Con ella
  desactivada, aceptamos cualquier bitrate mejor que el actual, con un
  mínimo de 192 kbps. Activada, exige 320 estricto + análisis espectral.
- El objetivo de calidad y el filtro de resultados se ajustan según esa
  preferencia.

## 0.4.2 — 2026-11-21
- **Política target 320**: MP3 declarado a menos de 320 kbps se marca
  automáticamente como FAKE. Antes se validaba contra su bitrate
  declarado, ahora contra el objetivo de 320.
- Nuevo chip **⬇ Sustituidas** en Biblioteca. Las canciones ya
  reemplazadas o convertidas por Maceta salen de "Listas" y aparecen
  aparte.
- **Verificación post-descarga**: tras el match por chroma, revalidamos
  que el fichero descargado cumple realmente el target. Si un peer
  anuncia 320 kbps pero es un fake, se rechaza (`✗ calidad baja`).

## 0.4.1 — 2026-11-21
- **Chips de estado** en Biblioteca: `Todas · A revisar · En proceso ·
  Listas · Sin analizar`, con contadores en vivo y filtrado al click.
- Columna **Calidad** enriquecida con emoji y contexto:
  `✅ 320 OK`, `🎵 LOSSLESS`, `❌ FAKE`, `⬇ Sustituida`, `⏳ En cola`,
  `🔎 Buscando`, `⚠ Revisar match`, `❓ sin analizar`.

## 0.4.0 — 2026-11-21
- **Auto-actualización**: Maceta ahora puede bajarse a sí misma la
  última versión desde el repo. Menú `Ayuda → Configurar
  actualizaciones…` para pegar el token. Auto-comprueba al arrancar.

## 0.3.x — Sesiones iniciales (retrospectivo)

Todo lo que Maceta tenía antes de introducir la constante `VERSION` y
el mecanismo de auto-update en 0.4.0. Reconstruido a partir de
`WORKLOG.md`.

### Análisis de audio
- Escaneo recursivo de carpeta (mp3, flac, m4a, aac, ogg, opus, wav, wma)
  con metadatos leídos vía `mutagen` (bitrate del frame real, no del tag).
- Análisis del audio con `librosa` cap a 5 min del centro del track
  para no colgarse en mixes de DJ.
- BPM con `librosa.beat.beat_track(start_bpm=120)` (prior arregla la
  mayoría de errores de octava en música bailable).
- Detección de fake 320 kbps: PSD por Welch (Hann + FFT 8192), corte a
  −60 dB del pico, comparativa con curvas típicas de LAME por bitrate.
- Veredictos con colores en la tabla: OK, LOSSLESS, SOSPECHOSO (retirado
  en 0.4.2), FAKE, ERROR, PENDING.
- Ventana de espectro por doble-click en fila (matplotlib TkAgg).

### UX de análisis
- Botones **Analizar selección** / **Analizar todas** con feedback
  por fila (`analizando…` antes de cada archivo), nombre en la barra de
  estado, contador `N/total`.
- Ordenación por click en cabecera, `Cmd/Ctrl+A` para seleccionar todas.

### Persistencia y export
- `~/.maceta_config.json` para URL/API key de slskd y rutas de
  binarios.
- Export a **CSV** con `QUOTE_ALL` + `doublequote` (RFC 4180): comillas
  dobles en nombres se escapan como `""`.

### Integración con Soulseek/slskd
- Cliente HTTP `SlskdClient` (start/stop search, wait, get responses,
  enqueue/list/cancel downloads).
- Filtro `is_acceptable`: FLAC/WAV o MP3 ≥ 320 kbps, cap 150 MB.
- Scoring y `choose_best`: prioriza codec (FLAC>WAV>MP3), luego tamaño
  en bytes, luego score compuesto (slot libre, cola corta, velocidad,
  similitud de nombre).
- Diálogo de config con URL, API key, rutas para auto-arrancar slskd
  + SoulseekQt al abrir Maceta si no están ya corriendo.

### UI a 2 pestañas
- **Notebook** con Biblioteca + Actividad Soulseek.
- Actividad: tabla de búsquedas y de descargas, columna `#N`
  correlacionando búsqueda ↔ descarga.
- Botones para cancelar, rebuscar (editar query), limpiar completadas,
  refrescar, y **🗑 Limpiar todo**.

### Sustitución y archivado
- Carpeta `archivo/` espejo de la ruta absoluta del original.
- `substitute_file`: mueve original a archivo/, coloca descarga en el
  sitio del original con la extensión real del descargado.
- Verificación de "misma canción" con `librosa.feature.chroma_stft`
  (30 s del centro) y similitud coseno, umbral 0.85, tolerancia ±8%
  de duración.
- **🔗 Sustituir con descarga…**: diálogo con original + lista de
  ficheros en `downloads/`, preview con el miniplayer, sustitución
  manual saltándose el chroma check.

### Otras acciones sobre biblioteca
- **Convertir a MP3 320** (sólo lossless FLAC/WAV) vía ffmpeg del env.
- **Autoconvertir FLAC → MP3 320**: checkbox. Tras la descarga
  transcodifica y borra el FLAC de forma permanente.
- **🗑 Borrar (a archivo/)**: mueve seleccionadas a archivo/
  (recuperable).
- **Vaciar lista**: limpia la pantalla sin tocar ficheros.

### Búsquedas
- Query cleaning fuerte: prefijos `01-`, `007-`, brackets, paréntesis,
  tokens de bitrate y de formato.
- Botones **Bajar todas FAKE** y **Bajar todas SOSPECHOSAS** (esta
  segunda retirada en 0.4.2).
- Con una única fila seleccionada, `Bajar con Soulseek` abre primero un
  editor de query.
- Rebuscar (editar query) desde la lista de descargas erroreadas, con
  soporte de link_iid para sustituir el original cuando complete.

### Miniplayer
- **▶ Reproducir** / **⏹ Parar** en Biblioteca usando `ffplay` del env.
  Etiqueta `▶ nombre_cancion.mp3` en la barra del player.

### Filtros y navegación
- Caja **🔎 Filtrar** en Biblioteca — oculta filas que no matchean
  por nombre o ruta. Después mejorado a wildcards y solo-nombre.
- Scrollbars en las tablas de búsquedas y descargas.

### Colores
- Editor inicial de colores con 14 claves tuneables (banner, tabla,
  selección, veredictos, now playing, status). Simplificado en 0.4.10.

### Disclaimer
- Banner amarillo permanente arriba con el aviso de backup.

### Fixes y ajustes de esa sesión
- Bug del `.mp3.tmp` (extensión inválida para ffmpeg) → nombre temp
  `<stem>.maceta_tmp.mp3` con `-f mp3` explícito.
- Callbacks del tree defensivos (chequean `iid in rows_by_iid`) para
  soportar `Vaciar lista` mientras hay análisis en curso.
- Reproductor: al cerrar Maceta corta el ffplay hijo limpiamente.
- Captura de stderr de ffmpeg para mostrar el error real en la fila.
- **SOSPECHOSO** eliminado como veredicto: los cortes en la franja
  intermedia pasan a OK (calidad "prácticamente equivalente").
- Filtro tokenizado por palabras (AND) y luego por wildcards visibles.
- Cabeceras clicables para ordenar en `QualityPickerDialog` y
  `ManualSubstituteDialog`.
