# Laberinto del tesoro (edición Junior): guía para docentes

*[Inicio](Home_es) | [Recursos para docentes](Teacher-Resources) (en inglés)*

**Descargar:** [Proyecto inicial](downloads/Junior-Treasure-Starter.zip) · [Proyecto terminado](downloads/Junior-Treasure-Finished.zip)

---

## De un vistazo

| | |
|---|---|
| Edad | De 8 a 9 años, con la edición **Junior** de PyGameMaker |
| Duración | 90 minutos. Es la segunda lección del laberinto: si puedes, haz antes «Mi primer laberinto» |
| Los alumnos hacen | Un laberinto del tesoro: dibujar el héroe, crear los objetos, construir un laberinto con puertas, gemas, una llave, un corazón y bombas, programarlo, exportarlo en un único archivo `.html` |
| Hace falta | PyGameMaker en modo Junior, el proyecto inicial, un navegador. Para jugar a este juego **no** hace falta internet |
| Ficha del alumno | Laberinto del tesoro Junior: ficha del alumno (una por alumno) |

Toda la lección usa solo bloques que existen en la barra de bloques de Junior. El juego
terminado se ejecutó en el motor de juego real, se exportó y se jugó en un navegador para
comprobar cada mecánica.

> INFO: Esta lección es ambiciosa para alumnos de 8 a 9 años en 90 minutos. Si tu grupo va
> lento, para después de la 5b (gemas) y termina el resto la próxima vez. Las prioridades
> están en el plan de la clase.

## Antes de la clase (15 minutos, una vez)

1. **Activa el modo Junior** en cada ordenador: Herramientas > Preferencias > General >
   Edición del IDE > Junior, y luego reinicia el IDE.
2. **Copia el proyecto inicial** (`Junior-Treasure-Starter.zip`, desde la página del wiki o
   desde `wiki/downloads/`) y descomprímelo para que cada alumno tenga una carpeta llamada
   **Treasure Maze**.
3. **Haz la lección tú una vez.** La versión terminada, para comparar, está en
   `Junior-Treasure-Finished.zip`.
4. **Usa un PyGameMaker actualizado para exportar.** Las versiones antiguas de la
   exportación HTML5 no admitían «Destruir todas las instancias de», así que en el navegador
   la llave desaparecía sin abrir las puertas. Se corrigió junto con esta lección.
5. **Decide cómo llegará el juego a un móvil** (ver «Jugar en un móvil»).
6. Imprime la ficha del alumno, o muéstrala en una segunda pantalla.

## Qué contiene el proyecto inicial

- **Siete imágenes ya hechas**: `spr_wall`, `spr_door`, `spr_gem`, `spr_key`, `spr_heart`,
  `spr_bomb`, `spr_goal`.
- **`obj_wall`**, con `spr_wall`, **todavía no Sólido**. Tiene que existir porque el borde
  de la sala está hecho con él. Los alumnos marcan Sólido en la parte 3.
- **`room0`**: 960 por 640 píxeles (30 por 20 casillas), sobre una cuadrícula de 32
  píxeles, con el borde construido y nada dentro.

Los alumnos solo dibujan el héroe. Todo lo demás lo crean, lo construyen y lo programan
ellos.

## Tamaño de la ventana (si un alumno quiere un área de juego más grande)

La ventana del juego tiene exactamente el tamaño de la sala. «Mi primer laberinto» usa una
sala pequeña (640 por 416 píxeles, 20 por 13 casillas); esta lección usa una más grande (960
por 640 píxeles, 30 por 20 casillas), que deja sitio para un laberinto más largo, pasillos
más anchos y más objetos. Los alumnos nunca fijan ellos mismos el tamaño de la ventana, y la
ficha del alumno no lo menciona.

Si un alumno pide una ventana más grande:

- **La respuesta más sencilla:** la sala más grande ya es la de este proyecto inicial. Un
  alumno que terminó «Mi primer laberinto» y lo encontró estrecho puede hacer esta lección
  a continuación.
- **No estires sin más una sala existente.** Las paredes del borde están colocadas casilla
  a casilla, así que una sala más grande tendría un lado abierto que habría que reconstruir
  antes, y el héroe saldría del laberinto por ahí.
- **Todos los pasillos deben seguir teniendo dos casillas de ancho**, sea cual sea el tamaño
  de la sala.
- **En un móvil** la página exportada se reduce al ancho de la pantalla, así que una sala
  más grande significa una imagen más pequeña. La página se comprobó en un navegador del
  tamaño de un móvil en un ordenador, no en un móvil real, así que pruébalo antes de
  prometer una sala más ancha; mucho más ancha hace que el héroe y los objetos se vean y se
  manejen con dificultad.

## Plan de la clase (90 minutos)

| Tiempo | Parte | Qué pasa | Si vas con retraso |
|---|---|---|---|
| 0-5 | Calentamiento | Jugar al juego terminado. Preguntar: ¿qué piezas necesita? | Sáltate la conversación |
| 5-10 | 1. Abrir | Abrir el proyecto inicial, mirar los recursos, F5 | |
| 10-20 | 2. Héroe | Crear sprite, dibujar el héroe | Da un héroe ya hecho del proyecto terminado |
| 20-32 | 3. Objetos | Marcar Sólido en la pared, crear 7 objetos | Trabajo en parejas: uno lee la tabla, otro hace clic |
| 32-47 | 4. Laberinto | Pintar paredes, colocar puerta, llave, gemas, bombas, corazón, meta, héroe | Da la sala terminada |
| 47-55 | 5a. Héroe | Siete filas de bloques | **Prioridad 1** |
| 55-59 | 5b. Gemas | Puntos, luego desaparecer | **Prioridad 1** |
| 59-63 | 5c. Llave | Destruir todas las puertas | Prioridad 2 |
| 63-66 | 5d. Corazón | Una vida más | Prioridad 3: lo primero que se salta |
| 66-72 | 5e. Bombas | Perder una vida, volver a la salida | Prioridad 2 |
| 72-78 | 5f. Meta | La pregunta «no quedan gemas» | **Prioridad 1** |
| 78-80 | 5g. Fin de la partida | Otro evento: Sin vidas | Prioridad 3: lo primero que se salta |
| 80-87 | 6. Exportar | Exportar como HTML5, abrir en el navegador | Hazlo como demostración para la clase |
| 87-90 | Cierre | Intercambiar y jugar; las preguntas «Piénsalo» | |

Si falta tiempo, pasa de la 5b directamente a la 5f: el héroe, las gemas y la meta ya
forman un juego completo. Luego añade la llave, las bombas, el corazón y el fin de la
partida en ese orden.

## Desarrollo y problemas frecuentes

**Parte 2, el héroe.** Crear sprite abre una imagen vacía de 32 por 32 píxeles. La zona de
choque sigue los píxeles dibujados (no transparentes), así que un héroe que rellena el
cuadrado es el más grande, y un héroe con los bordes vacíos se cuela más fácilmente por los
pasillos. Los dos funcionan en pasillos de dos casillas.

**Parte 3, los objetos.** Ocho objetos en total. Solo la pared y la puerta son Sólidas.

> INFO: En este juego lo que para al héroe son las **filas de choque**, no el ajuste
> Sólido: una pared Sólida por sí sola no lo detiene (comprobado: el héroe la atraviesa).
> Aun así pedimos Sólido porque es el ajuste correcto para paredes y puertas, y algunos
> otros bloques, como Rebotar, dependen de él.

**Parte 4, el laberinto.**

- **Dos casillas de ancho.** El héroe se para donde se suelta la tecla, no en la
  cuadrícula. En un pasillo de una casilla puede quedar unos píxeles desplazado y
  atascarse. El laberinto de referencia tiene pasillos de dos o tres casillas de ancho; una
  prueba lo juega con el héroe hasta 16 píxeles fuera de la cuadrícula.
- **Una puerta** es una columna de objetos puerta atravesando un pasillo, tan ancha como el
  pasillo. Los alumnos a menudo colocan solo uno y dejan un hueco: el héroe la rodea.
- **La llave tiene que ir primero.** Tiene que poder alcanzarse sin pasar por una puerta.
  Comprueba cada laberinto antes del intercambio.
- **Las bombas** van en el borde de un pasillo, nunca atravesándolo. El laberinto de
  referencia pone cada bomba en la fila del borde de un pasillo de tres casillas.

**Parte 5, la programación.**

- 5a, el héroe: como en «Mi primer laberinto». Sin las dos filas de **choque** el héroe
  atraviesa paredes y puertas.
- 5b, las gemas: la gema hace el trabajo: *al chocar con obj_hero: Sumar a la puntuación
  10, Destruir esta instancia*.
- 5c, la llave: **Destruir todas las instancias de** obj_door quita todas las puertas de la
  sala. Luego **Destruir esta instancia** quita la llave.
- 5e, las bombas: el evento lo tiene el **héroe**, así que **Destruir la otra instancia**
  quiere decir la bomba. Los cuatro bloques se ejecutan en orden: perder una vida, la bomba
  desaparece, pararse, volver a casa. Sin **detener el movimiento** el héroe sigue
  moviéndose si se mantiene una tecla.
- 5f, la meta: el bloque **Si** pregunta cuántas gemas existen (*número de objetos
  obj_gem == 0*). Los bloques puestos en su hueco **entonces** se ejecutan cuando la
  respuesta es sí, y los de su hueco **si no** cuando es no. Es la única idea nueva de la
  lección: tómate tu tiempo. La casilla del objeto del bloque empieza vacía; los alumnos
  eligen `obj_gem` en su lista.
- 5g, fin de la partida: el bloque **Otro evento** tiene una lista desplegable; elige **Sin
  vidas**. **Reiniciar juego** vuelve a empezar todo: puntuación 0, 3 vidas, y vuelven
  todas las gemas, puertas, la llave, el corazón y las bombas (comprobado en el motor de
  juego y en un navegador).

## Exportar

Archivo > Exportar como HTML5 abre una ventana normal de guardar, con el nombre del proyecto
ya escrito, y luego ofrece abrir el juego en el navegador. El resultado es **un solo
archivo** (`.html`). Este juego no tiene código Python, así que no necesita internet para
jugar. La barra de encima del juego muestra **Score** y **Lives**, que este juego sí usa.

## Jugar en un móvil

Lo que se sabe:

- La página exportada detecta una pantalla táctil y entonces muestra cuatro botones de
  flecha debajo del juego. Al mantener pulsado un botón, el héroe se mueve. Se comprobó en un
  navegador del tamaño de un móvil en un ordenador, **no en un móvil real**.
- La página del juego está hecha para pantallas estrechas y se reduce para caber.
- Cada mecánica de este juego (gemas, llave y puertas, corazón, bombas, meta, fin de la
  partida) se comprobó en un navegador sin ventana llevando al héroe hasta cada objeto.

Lo que hay que prever:

- **Llevar el archivo al móvil.** Los móviles a menudo no pueden abrir un archivo `.html`
  desde su memoria (sobre todo los iPhone). La forma fiable es poner el archivo en una
  **dirección web** (el espacio web del centro o un alojamiento gratuito) y abrir esa
  dirección en el móvil. Esto no se ha probado aquí.
- **Velocidad en una pantalla rápida.** El juego exportado da 60 pasos por segundo sea cual
  sea la frecuencia de la pantalla, así que el héroe se mueve igual de rápido en un móvil de
  60, 90 o 120 Hz. (Las exportaciones antiguas daban un paso por cada refresco de pantalla y
  en una pantalla rápida iban hasta el doble de rápido: vuelve a exportar un archivo antiguo.)
  Se comprobó con una pantalla simulada de 30 a 144 Hz, no en un móvil real.

## Atención a la diversidad

- **Necesita apoyo:** partir de la sala terminada y cambiar solo las paredes, o copiar un
  laberinto impreso. Hacer solo las prioridades 1 y 2.
- **Para ir más allá:** una segunda llave y una segunda serie de puertas, una gema escondida
  detrás de una puerta, o más puntos para algunas gemas. Todo usa bloques de la barra de
  Junior.

## Evaluación

Pide a cada alumno que te enseñe: el héroe que dibujó, un laberinto que se puede terminar,
al menos tres mecánicas que funcionen (por ejemplo las gemas, una puerta con llave y una
bomba) y el archivo `.html` exportado funcionando en un navegador. Las tres preguntas
«Piénsalo» sirven como tarjeta de salida.

## Solución de problemas

| Síntoma | Causa y solución |
|---|---|
| El héroe atraviesa paredes o puertas | Falta una fila de choque en el héroe (**Al chocar con** obj_wall u obj_door, **detener el movimiento**) |
| El héroe se atasca en un pasillo | El pasillo tiene una casilla de ancho. Ensancharlo |
| La llave no hace nada | Falta **Destruir todas las instancias de** obj_door o apunta al objeto equivocado |
| La puerta no se puede abrir nunca | La llave está detrás de la puerta. Moverla |
| La meta siempre dice «¡Primero recoge todas las gemas!» | Hay una gema en un sitio inalcanzable, o el número del bloque **Si** no es 0 |
| La meta da la victoria enseguida | Falta el bloque **Si**, o su objeto no es obj_gem (empieza vacío) |
| La bomba no hace nada | El evento va en el héroe: **Al chocar con** obj_bomb |
| El héroe no puede esquivar una bomba | La bomba tapa todo el pasillo. Moverla al borde |
| En el navegador las puertas siguen ahí después de la llave | Una versión antigua de la exportación. Actualizar PyGameMaker y volver a exportar |
| Ventana de juego gris | Ordenador lento o con poca memoria. Esperar y volver a intentarlo |
| Algo borrado | Herramientas > Restaurar recursos eliminados |
