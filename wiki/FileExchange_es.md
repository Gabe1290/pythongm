# Multijugador por intercambio de archivos

*[Inicio](Home_es) | [Red](Network_es) | [Extensiones](Extensions_es)*

---

PyGameMaker también puede convertir un proyecto en un **juego multijugador por
turnos que intercambia su estado mediante archivos en una unidad compartida**,
en lugar de una conexión de red en directo. Es una buena opción para un colegio
donde la conexión directa de máquina a máquina del [multijugador
LAN](Network_es) está bloqueada por un cortafuegos (frecuente con un perfil de
red gestionado «Público»), pero la unidad compartida de la clase ya está abierta
a todas las máquinas. Lo proporciona la extensión **Multijugador por intercambio
de archivos** (ver [Extensiones](Extensions_es)).

El ejemplo incluido **`fichier_1`, «Intercambio de archivos — Tres en raya»** es
un ejemplo completo y jugable: dos jugadores juegan por turnos, cada jugada se
escribe en un archivo de la unidad compartida y la lee la otra máquina. Pulsa
**Probar juego** en las dos máquinas, y luego **H** para alojar en una y **J**
para unirte en la otra.

Compatible hoy: la exportación de **escritorio** (pygame), como anfitrión o como
cliente, y la exportación **Kivy/Android**, también como anfitrión o como cliente
(la sesión es solo leer y escribir archivos, así que un teléfono puede hacer las
dos cosas). Dos cosas siguen siendo solo de escritorio en un teléfono: la
pantalla de sala de espera (`show_lobby` se ignora) y `folder="auto"` (indica la
carpeta en la acción). Ver «Por qué no todas las exportaciones» más abajo para
HTML5 y para lo que limita a un teléfono.

---

## En qué se diferencia del multijugador LAN

El [multijugador LAN](Network_es) consulta una conexión de socket en directo unas
60 veces por segundo — perfecto para un avatar compartido que se mueve con
fluidez por una sala, pero necesita una conexión directa entre máquinas que
algunas redes escolares bloquean por completo.

El multijugador por intercambio de archivos, en cambio, lee y escribe archivos
pequeños en una unidad de red compartida — la misma unidad que las dos máquinas
ya usan para sus propios archivos, que casi siempre se deja abierta aunque las
conexiones directas entre pares no lo estén. Busca un turno nuevo más o menos
una vez por segundo, no una vez por fotograma, porque una lectura o escritura
real en una unidad de red puede tardar desde unos milisegundos hasta mucho más,
según el servidor del colegio — así no es posible un movimiento fluido y
continuo, solo un juego **por turnos**: un cuestionario, el tres en raya, los
barquitos, un juego de negociación — cualquier cosa en la que un jugador actúa
y luego espera a los demás.

**Usa el multijugador LAN cuando** quieras avatares moviéndose en directo.
**Usa el multijugador por intercambio de archivos cuando** los turnos basten y
necesites sortear un cortafuegos escolar.

---

## De dónde viene la idea

Intercambiar el estado de un juego mediante archivos, en lugar de una conexión
en directo, no es una idea nueva — así funcionaba todo un género de juegos
multijugador antes de que las conexiones a Internet permanentes fueran
habituales:

- **Los juegos por correo (y después por correo electrónico)**, que vienen de
  hace décadas, son el verdadero origen: un «árbitro» humano o informático
  recogía la jugada que cada jugador enviaba por correo, las procesaba juntas y
  devolvía los resultados. Nadie tenía que estar conectado — ni siquiera
  despierto — al mismo tiempo.
- **VGA Planets** (1992) y **Stars!** (1995), dos clásicos juegos de estrategia
  para DOS/Windows, automatizaron exactamente ese proceso: el turno de cada
  jugador producía un archivo pequeño, un programa «anfitrión» combinaba los
  archivos de todos en un resultado para el turno siguiente, y los jugadores se
  intercambiaban los archivos en disquete, por módem o más tarde por correo
  electrónico — el archivo *era* todo el protocolo.
- Los juegos «door» de las BBS por módem, como *Trade Wars 2002* y *Legend of the
  Red Dragon*, usaban una idea parecida — el turno de cada jugador se guardaba y
  lo leía más tarde quien lo necesitara, cuando fuera, en lugar de que todos
  tuvieran que estar conectados a la vez.

El multijugador por intercambio de archivos lleva esa misma idea a una unidad
compartida de la clase, con los juegos de los dos jugadores ya en marcha a la
vez: **la jugada de cada jugador es su propio archivo, y dos jugadores nunca
escriben el mismo archivo** — así nunca hay una carrera de la que preocuparse,
la misma protección que los juegos por correo tenían gratis porque siempre se
leía una carta cada vez.

---

## Cómo funciona

- Un jugador llama a **Alojar una partida (intercambio de archivos)**, indicando
  una carpeta compartida a la que llegan las dos máquinas. Esa máquina se
  convierte en el **anfitrión** y árbitro de la partida (`global.player_id` pasa
  a ser `0`).
- Los demás jugadores llaman a **Unirse a una partida (intercambio de archivos)**
  con la misma carpeta. Si no se puede llegar al anfitrión, **el juego sigue en
  modo de un jugador**, la misma promesa que el [multijugador LAN](Network_es).
  `global.player_id` lo asigna el anfitrión (`1`, `2`, ...).
- En cada ronda, cada jugador escribe su jugada en su propio archivo y llama a
  **Terminar el turno (intercambio de archivos)** — incluso un jugador que pasa
  sin nada preparado tiene que llamarla, para que la ronda se resuelva enseguida
  en lugar de esperar todo el plazo. En cuanto el anfitrión tiene la jugada de
  cada jugador esperado (o se acaba el plazo), publica el nuevo estado del juego
  para que todos lo lean.
- La identidad del jugador y el estado de la ronda se leen siempre como
  variables globales: `global.is_host`, `global.player_id`, `global.player_count`,
  `global.round_number` (empieza en **1**, no en 0), `global.turn_ready`,
  `global.waiting_for_players`.
- Una variable compartida definida con **Definir variable compartida
  (intercambio de archivos)** se puede leer *en todas partes* como
  `global.<name>` — pero solo cuando el anfitrión publica la ronda siguiente, no
  al instante como en el [multijugador LAN](Network_es). Tu propio cambio
  tampoco aparece antes en tu pantalla. **Una variable compartida sin definir
  vale `0`**, no un texto vacío — comprueba `global.<name> != 0` para preguntar
  «¿ya se ha definido?».

---

## Las acciones

| Acción | Qué hace |
|--------|----------|
| **Alojar una partida (intercambio de archivos)** | Convertirse en anfitrión; crear o reclamar la carpeta compartida de la partida. |
| **Unirse a una partida (intercambio de archivos)** | Conectarse a la carpeta compartida de un anfitrión. |
| **Salir de la partida (intercambio de archivos)** | Dejar de jugar; no toca los archivos de los demás jugadores. |
| **Definir variable compartida (intercambio de archivos)** | Preparar una variable para publicarla con tu próximo turno. |
| **Leer variable compartida (intercambio de archivos)** | Copiar una variable compartida en una variable global (para un cálculo). |
| **Terminar el turno (intercambio de archivos)** | Entregar como tu jugada todo lo preparado en esta ronda. |
| **Enviar mensaje de red (intercambio de archivos)** | Añadir un pequeño evento propio a tu próximo turno. |

Cada parámetro está en la [Referencia completa de acciones](Full-Action-Reference_es).

## Los eventos

| Evento | Se activa cuando |
|--------|------------------|
| **Sesión por archivos iniciada** *(File Session Started)* | Un cliente termina de conectarse a la carpeta compartida del anfitrión. |
| **Jugador unido (archivos)** *(Player Joined (Files))* | Se acepta la solicitud de un jugador nuevo. `global.network_sender` / `global.network_player_name` lo identifican. |
| **Ronda terminada** *(Round Resolved)* | El anfitrión ha publicado el estado de una ronda nueva y esta máquina lo ha leído. |
| **Jugador omitió la ronda** *(Player Skipped Round)* | El turno de un jugador no se entregó antes de que pasara el tiempo de espera de la ronda. |
| **Mensaje de red (intercambio de archivos)** *(Network Message (File Exchange))* | Llega un **Enviar mensaje de red (intercambio de archivos)** — `global.network_event` / `global.network_data` / `global.network_sender`. |
| **Sesión por archivos perdida** *(File Session Lost)* | La carpeta compartida ya no se puede leer (unidad desconectada, permisos cambiados). |

Los nombres entre paréntesis son los de la lista de eventos del editor de objetos; los nombres en español, los del bloque de evento de Blockly.

---

## Un turno mínimo de tres en raya (rondas decididas por el anfitrión)

En un objeto que controla la sala:

- **Crear:** `Alojar una partida (intercambio de archivos)` con la carpeta
  compartida, si esta es la máquina del profesor, y si no `Unirse a una partida
  (intercambio de archivos)` con la misma carpeta — y luego anota `my_mark`
  («X» para el anfitrión, «O» para quien se unió) una vez, justo ahí.
- Al hacer clic en una casilla, solo si es el turno de este jugador: `Definir
  variable compartida (intercambio de archivos)` que guarda la casilla elegida
  como `my_mark`, y luego `Terminar el turno (intercambio de archivos)`.
- En cada ronda en la que *no* sea tu turno, llama también a `Terminar el turno
  (intercambio de archivos)` sin nada preparado — un «paso» — para que la ronda
  avance enseguida en lugar de esperar todo el plazo.
- **Ronda terminada:** vuelve a dibujar el tablero a partir de las variables
  compartidas publicadas (recordando la comprobación `!= 0` de arriba para las
  casillas vacías) y comprueba si alguien ha ganado.

El ejemplo incluido **`examples/fichier_1`** («Intercambio de archivos — Tres en
raya») lo muestra completo, con la comprobación de la victoria.

---

## Por qué no todas las exportaciones

**HTML5** — una página del navegador no puede escribir en una ruta cualquiera de
una unidad compartida sin permisos adicionales que un aula de informática
difícilmente habrá concedido, así que esta extensión ni lo intenta ahí.

**Kivy/Android** — el código funciona ahí, pero escribir en una carpeta de red
desde una aplicación de teléfono o tableta choca con las restricciones de
almacenamiento actuales: la aplicación solo puede usar carpetas propias o que se
le hayan concedido, y una carpeta de Dropbox o del colegio que ve tu escritorio
normalmente no es visible para ella. Además, un dispositivo móvil a menudo ni
siquiera está en la misma red local que la unidad compartida. No se ha probado
en un dispositivo real.

Ver la nota «Compatible hoy» de la página [Red](Network_es) para la misma
historia con el multijugador LAN.

---

## Notas y límites

- **Una unidad de red compartida en la que las dos máquinas ya pueden
  escribir** — sin Internet, sin servidor, sin puerto que abrir, pero esa unidad
  tiene que poder alcanzarse y escribirse de verdad desde las dos máquinas.
- **Solo por turnos.** Con esta extensión no se puede mover nada con fluidez —
  para eso está el [multijugador LAN](Network_es).
- **Decide el anfitrión.** Si las jugadas de dos jugadores chocan de verdad
  (elegir la misma casilla, por ejemplo), decide la lógica del juego del
  anfitrión — la misma regla de «gana la primera jugada válida» que usaría un
  juego normal por turnos en el mismo ordenador.
- Si la extensión Multijugador por intercambio de archivos está **desactivada**,
  estas acciones y eventos simplemente no hacen nada — ver
  [Extensiones](Extensions_es).

---

## Ver también

- [Red](Network_es) — el hermano con conexión en directo, para juegos que
  necesitan movimiento fluido en tiempo real
- [Extensiones](Extensions_es) — cómo se distribuye el multijugador por
  intercambio de archivos y cómo desactivarlo
- [Referencia completa de acciones](Full-Action-Reference_es) — cada acción y
  cada parámetro
- [Referencia de eventos](Event-Reference_es) — los eventos del intercambio de archivos en contexto
