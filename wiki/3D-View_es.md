# Vista 3D (renderizado en primera persona con raycast)

*[Inicio](Home_es) | [Referencia completa de acciones](Full-Action-Reference_es) | [Extensiones](Extensions_es)*

---

PyGameMaker puede renderizar una sala como una **vista 3D en primera persona al
estilo Doom/Wolfenstein** en lugar de la habitual vista cenital — muros como franjas
verticales, un suelo y un techo con color o textura, un cielo panorámico opcional y
sprites "cartel" (billboard) para objetos y monstruos. La *lógica* del juego
(movimiento, colisiones, eventos) no cambia; solo cambia **cómo** se dibuja la sala.

Esto lo proporciona la **extensión 2.5D Raycast** integrada (la función
[Vista 3D](Extensions_es)), activada de forma predeterminada. Se exporta a los tres
destinos — ordenador, HTML5 y Kivy/Android — así que un juego en primera persona
funciona igual en todas partes.

Los ejemplos incluidos **`raycast_1`–`raycast_4`** son juegos completos y jugables
(un laberinto sencillo, un juego de dos niveles con objetos y un monstruo, una
variante con salud y botiquines y una demostración de barra de estado al estilo
DOOM).

---

## Cómo funciona

- Una sala pasa a primera persona cuando un objeto ejecuta la acción **Habilitar
  vista Raycast** (normalmente en su evento **Creación**). Ese objeto es la **cámara** de
  forma predeterminada — su posición es el punto de vista y su `facing_angle`
  (ángulo de mirada) es la dirección de la mirada.
- **Los muros son tus instancias sólidas.** El renderizador deriva finos *bordes* de
  muro de cada objeto sólido de la sala, en una cuadrícula cuyo tamaño es el
  parámetro `cell_size` de la acción (32 de forma predeterminada — el tamaño que usan
  todos los ejemplos `maze_*`/`raycast_*`). Un objeto sólido con sprite de muro
  texturiza el muro; de lo contrario se usa un color `wall_color` uniforme.
- **La cámara gira** cambiando `facing_angle` (ver **Establecer ángulo de mirada**) y
  se mueve con las acciones de movimiento habituales (p. ej. `set_direction_speed`
  con `direction = "facing_angle"` para caminar hacia adelante).
- **Las instancias no sólidas con sprite** (objetivos, objetos, monstruos) se dibujan
  como **carteles** orientados a la cámara, correctamente ocultados por los muros.

---

## Las acciones (categoría **Vista 3D**)

| Acción | Qué hace |
|--------|----------|
| **Habilitar vista Raycast** (`enable_raycast_view`) | Pasa la sala actual a la vista en primera persona (o la devuelve) y configura la cámara: `camera_object`, `fov`, `render_distance`, `cell_size`, colores y texturas de muros/suelo/techo, un `sky_texture` opcional, `viewport_height` (un marco para la barra DOOM), `wall_height` (altura de los muros y del techo en celdas, 1,5 de forma predeterminada) y `max_step` (el escalón más alto que se puede subir, en píxeles, 12 de forma predeterminada). |
| **Establecer ángulo de mirada** (`set_facing_angle`) | Gira la cámara. Ángulo en grados de GameMaker (0 = derecha, 90 = arriba); `relative` lo suma al ángulo actual. |
| **Dibujar minimapa** (`draw_minimap`) | Dibuja un minimapa con el norte arriba de los muros de la sala, con una marca de «estás aquí». Es una acción de HUD — ponla en un evento **Dibujo**. |
| **Definir altura del suelo** (`set_floor_height`) | Convierte esta instancia en un **escalón**: las celdas de la cuadrícula que cubre su sprite pasan a ser suelo elevado de esa altura (píxeles). Ponla en el evento **Creación** de un objeto no sólido. Texturas opcionales de la cara superior y los lados. Ver *Escaleras y plataformas* abajo. |
| **Definir altura del techo** (`set_ceiling_height`) | Baja el **techo** sobre las celdas que cubre el sprite de esta instancia (una altura en píxeles sobre el suelo). Ponla en el evento **Creación** de un objeto no sólido. Textura opcional. Ver *Techos bajos y saltos sin transición* abajo. |
| **Definir textura del suelo** (`set_floor_texture`) | Da al **suelo** bajo el sprite de esta instancia su propia textura, a nivel del suelo (una alfombra, un charco, una sala embaldosada). Ponla en el evento **Creación** de un objeto no sólido. Ver *Texturas del suelo por zonas* abajo. |
| **Ir a una sala sin transición** (`go_to_room_seamlessly`) | Cambia de sala sin fundido y sin salto visible: la cámara llega a la misma distancia de un objeto marcador colocado en ambas salas, conservando su orientación, su velocidad, las teclas mantenidas y la altura de la vista. Ver *Techos bajos y saltos sin transición* abajo. |
| **Definir rotación del sprite** (`set_billboard_rotation`) | Da a un cartel varias imágenes según el ángulo de vista, para que muestre sus lados cuando lo rodeas. |
| **Dibujar HUD DOOM** (`draw_doom_hud`) | Dibuja una barra de estado inferior al estilo DOOM: barra de salud + número, una cara que reacciona a la salud, puntuación, vidas y un contador de objetivo. Se combina con `viewport_height` de `enable_raycast_view`. |

Consulta la [Referencia completa de acciones](Full-Action-Reference-3D-View-Actions_es) para
todos los parámetros.

---

## Un controlador mínimo en primera persona

En el objeto del jugador:

- **Creación:** `Habilitar vista Raycast` (deja `camera_object` vacío para que el
  jugador *sea* la cámara).
- **Teclado Izquierda / Derecha:** `Establecer ángulo de mirada` con `relative`
  activado (p. ej. ±3°).
- **Teclado Arriba:** `Establecer dirección y velocidad` con
  `direction = facing_angle` y una velocidad pequeña para avanzar.

Construye la sala con objetos-muro sólidos en una cuadrícula de 32 píxeles, igual
que los ejemplos `maze_*` — el raycaster convierte esos muros en los pasillos 3D.

---

## Escaleras y plataformas

Un **escalón** es un objeto corriente que *no es sólido*, con **Definir altura del
suelo** en su evento **Creación** (`height` en píxeles). Cada celda de la cuadrícula
que cubre su sprite pasa a ser suelo elevado; coloca los escalones en la cuadrícula
como los muros — un objeto por altura es lo más sencillo (`obj_step_8`,
`obj_step_16`, …).

- **Subir:** todo lo que se mueve (el jugador, los monstruos) puede subir un escalón
  de como mucho **Escalón máximo** píxeles (en Habilitar vista Raycast, 12 de forma
  predeterminada); un escalón más alto lo detiene como un muro y se desliza a lo
  largo. **Bajar** siempre está permitido. La vista sube y baja con suavidad.
- **Espacio libre:** aumenta **Altura de los muros** (p. ej. `3`) — con el valor
  predeterminado 1,5 solo caben 20 px de suelo bajo el techo (los suelos más altos se
  limitan).
- **Dos variables en cada instancia que se mueve:** `raycast_step_blocked` (1 en un
  fotograma en que un escalón era demasiado alto — un escalón rechazado no lanza
  ningún evento, así que un monstruo puede comprobarlo con *Comprobar variable* en
  **Fin del paso** para dar media vuelta) y `raycast_floor_z` (la altura del suelo
  bajo ella).
- Los objetos y los monstruos se apoyan en el suelo de su celda, y los escalones
  ocultan lo que hay detrás. El minimapa sombrea las celdas elevadas según su altura.

El ejemplo **raycast_5** (*2.5 D — Nivel 5*) es un pequeño nivel construido en torno a
escaleras. Las escaleras funcionan en las exportaciones para ordenador, HTML5 y Kivy
(Android/iOS).

---

## Texturas del suelo por zonas

**Textura del suelo** en Habilitar vista Raycast cubre todo el suelo. Para dar a una
parte otro aspecto **a nivel del suelo**, crea un objeto *no sólido* con **Definir
textura del suelo** en su evento **Creación** (`texture`: un sprite). Cada celda que
cubre su sprite usa ese sprite en su lugar — coloca estos objetos en la cuadrícula
como los muros. Donde dos se superponen, gana el colocado después. Son planos: se
camina sobre ellos, no ocultan nada y nunca se dibujan como sprites.

Una celda elevada (un escalón) conserva su propia **Textura superior** (vacía = la
textura del suelo de la sala), no la zona que tiene debajo. Funciona en las
exportaciones para ordenador, HTML5 y Kivy (Android/iOS).

---

## Techos bajos y saltos sin transición

La vista 2.5D no puede poner un suelo encima de otro, así que dos trucos de los
juegos de la época de Doom ocultan ese límite.

**Un techo bajo.** **Definir altura del techo** (`height` en píxeles sobre el suelo,
una textura opcional) en el evento **Creación** de un objeto no sólido baja el techo
sobre cada celda que cubre su sprite: un túnel, una hornacina, un umbral. Donde
empieza un techo más bajo se ve un **dintel** (la textura del muro que cuelga), y los
carteles que hay detrás pierden sus filas superiores. Un techo nunca es más bajo que
el suelo de la celda más el ojo más 4 px, así que en cada celda se puede estar de pie;
la vista baja para caber cuando entras en un túnel bajo. Cada instancia que se mueve
lee `raycast_ceiling_z` (el techo sobre ella) junto a `raycast_floor_z`.

**Un salto sin transición.** **Ir a una sala sin transición** recibe una `room` y un
objeto `marker`. Pon una instancia del marcador en **cada** sala, en el mismo punto de
la geometría que comparten las dos salas. La cámara llega a la otra sala a la misma
distancia del marcador, mirando en la misma dirección, a la misma velocidad, con las
mismas teclas mantenidas y la misma altura de vista; no se dibuja ningún fotograma en
el inicio propio de la nueva sala, y no hay fundido ni pausa. Dos salas construidas
para coincidir alrededor de un cruce parecen entonces un solo lugar — «debajo de la
plataforma» puede ser una segunda sala. Lánzala desde una colisión con un objeto
puerta invisible, y mantén cada puerta lejos del punto donde la *otra* sala te hace
llegar. Si falta la sala o un marcador, la acción se convierte en un cambio de sala
normal.

El ejemplo **raycast_6** (*2.5 D — Nivel 6*) usa ambos. Los techos bajos y el salto
sin transición funcionan en las exportaciones para ordenador, HTML5 y Kivy
(Android/iOS).

---

## Notas y límites

- Las acciones de HUD (`draw_minimap`, `draw_doom_hud` y las habituales
  `draw_score` / `draw_lives` / `draw_text`) se dibujan **encima** de la imagen en
  primera persona, en coordenadas de pantalla.
- Los muros y los escalones se reconstruyen en cada fotograma, así que un muro o un
  escalón creado o destruido durante la partida (una puerta, un puente) aparece de
  inmediato.
- Hay una sola altura de techo por sala (Altura de los muros), no se puede mirar
  arriba ni abajo, no hay saltos ni pendientes — construye rampas con escalones
  pequeños.
- Si la extensión 2.5D Raycast está **desactivada**, una sala que habilita la vista
  simplemente se dibuja vista desde arriba y el IDE te avisa al cargarla — ver
  [Extensiones](Extensions_es).

---

## Véase también

- [Extensiones](Extensions_es) — cómo se entrega la Vista 3D y cómo desactivarla
- [Referencia completa de acciones](Full-Action-Reference-3D-View-Actions_es) — todas las acciones de la Vista 3D en detalle
- [Editor de salas](Editor_Salas_es) — colocar los objetos-muro con los que se construye la vista

## Tutoriales

El panel de tutoriales del IDE tiene una serie 2.5D de cuatro lecciones: Primeros pasos, Texturas/cielo/suelo, Objetivos/gemas/monstruos y HUD/minimapa (lecciones 11–14). Están ocultas en la edición para principiantes.
