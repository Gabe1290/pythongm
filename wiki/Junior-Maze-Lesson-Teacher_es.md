# Mi primer laberinto (edición Junior): guía para docentes

*[Inicio](Home_es) | [Recursos para docentes](Teacher-Resources) (en inglés)*

**Descargar:** [Proyecto inicial](downloads/Junior-Maze-Starter.zip) · [Proyecto terminado](downloads/Junior-Maze-Finished.zip)

---

## De un vistazo

| | |
|---|---|
| Edad | De 8 a 9 años, con la edición **Junior** de PyGameMaker |
| Duración | 90 minutos |
| Los alumnos hacen | Un laberinto de una sola pantalla: dibujar un héroe y una meta, mover el héroe con las flechas, pararse en las paredes, ganar en la meta, exportar en un único archivo `.html` |
| Hace falta | PyGameMaker en modo Junior, el proyecto inicial, un navegador. Para jugar a este juego **no** hace falta internet |
| Ficha del alumno | Laberinto Junior: ficha del alumno (una por alumno) |

Toda la lección usa solo bloques que existen en la barra de bloques de Junior. El juego
terminado se ejecutó en el motor de juego real, se exportó y se jugó en un navegador para
comprobarlo.

## Antes de la clase (15 minutos, una vez)

1. **Activa el modo Junior** en cada ordenador: Herramientas > Preferencias > General >
   Edición del IDE > Junior, y luego reinicia el IDE.
2. **Copia el proyecto inicial** (`Junior-Maze-Starter.zip`, desde la página del wiki o
   desde `wiki/downloads/`) y descomprímelo para que cada alumno tenga una carpeta llamada
   **My Maze**.
3. **Haz la lección tú una vez.** La versión terminada, para comparar, está en
   `Junior-Maze-Finished.zip`.
4. **Decide cómo llegará el juego a un móvil** (ver «Jugar en un móvil» más abajo). Hazlo
   antes de la clase, no después.
5. Imprime la ficha del alumno, o muéstrala en una segunda pantalla.

> INFO: Si en un ordenador se eligió alguna vez otro tema u otra letra en las Preferencias,
> la letra más grande de Junior no se aplica. Restablécelos allí.

## Qué contiene el proyecto inicial

Una imagen de pared marrón (`spr_wall`), un objeto pared **Sólido** (`obj_wall`) y una sala
vacía de 640 por 416 píxeles (`room0`) con el borde ya construido. Los alumnos dibujan su
propio héroe y su propia meta y hacen el resto. La sala tiene una cuadrícula de 32 píxeles
y el ajuste a la cuadrícula está activado.

**Tamaño de la ventana.** La ventana del juego tiene exactamente el tamaño de la sala, que
aquí es pequeña a propósito (640 por 416 píxeles, 20 por 13 casillas) para que todo el
laberinto se pueda construir y comprobar en una clase. Si un alumno quiere un área de juego
más grande, no estires la sala (las paredes del borde quedarían abiertas en el nuevo lado);
llévalo a la siguiente lección, «Laberinto del tesoro», cuya sala inicial mide 960 por 640
píxeles.

## Plan de la clase (90 minutos)

| Tiempo | Parte | Qué pasa | Si vas con retraso |
|---|---|---|---|
| 0-10 | Calentamiento | Enseña el juego terminado (juégalo, a ser posible en un móvil). Pregunta: ¿qué necesita? Un héroe, paredes, una meta | Sáltate la conversación |
| 10-15 | 1. Abrir | Abrir el proyecto inicial, pulsar F5 | |
| 15-30 | 2. Sprites | Crear sprite dos veces (héroe, meta) | Dales los dibujos del proyecto terminado |
| 30-50 | 3. Héroe | Crear objeto, seis filas de Blockly | Enseña la primera fila en la pizarra y la copian |
| 50-60 | 4. Meta | Un objeto, dos bloques | |
| 60-80 | 5. Laberinto | Pintar paredes, colocar héroe y meta, probar | Da un laberinto hecho: abre la sala del proyecto terminado |
| 80-88 | 6. Exportar | Exportar como HTML5, abrir en el navegador | Haz la exportación como demostración para la clase |
| 88-90 | Cierre | Intercambiar y jugar; las preguntas «Piénsalo» | |

Las partes 2 a 4 son iguales para todos. En la parte 5 los alumnos ponen su creatividad, así
que protege ese tiempo.

## Desarrollo y problemas frecuentes

**Parte 2, dibujar.** Crear sprite abre una imagen vacía de 32 por 32 píxeles en el editor
de sprites. Recuerda a los alumnos que hagan clic en Guardar en el editor. Un nombre de
sprite que ya existe da el mensaje «Nombre ya en uso» en lugar de sobrescribir.

**Parte 3, el héroe.** Seis eventos: cuatro flechas mantenidas, Ninguna tecla y un choque
con `obj_wall`. Las filas se pueden copiar: los alumnos usan clic derecho > Duplicar y
cambian la tecla y el número.

- Sin **ninguna tecla** el héroe no se para nunca.
- Sin la fila del **choque** el héroe atraviesa las paredes: que la pared sea Sólida no lo
  detiene por sí solo (comprobado: salió de la sala). La fila del choque con **detener el
  movimiento** es lo que convierte la pared en pared.
- Una velocidad de 4 mueve el héroe 4 píxeles en cada paso, 60 pasos por segundo.

**Parte 4, la meta.** El objeto meta contiene la lógica de la victoria: *al chocar con
obj_hero: Mostrar mensaje y luego Reiniciar la sala*. El mensaje puede decir cualquier cosa,
y los signos de puntuación no dan problemas.

**Parte 5, el laberinto.**

- **Dos casillas de ancho.** Es la regla más importante. El héroe se para donde se suelta la
  tecla, no en la cuadrícula. En un pasillo de una casilla puede quedar unos píxeles
  desplazado y atascarse. Todos los pasillos del laberinto de referencia tienen dos casillas
  de ancho, y una prueba lo juega con el héroe hasta 24 píxeles fuera de la cuadrícula y
  siempre llega a la meta.
- Mantener pulsado el ratón y arrastrar pinta una fila de paredes. Un clic coloca una.
- Comprueba que el laberinto se puede terminar antes del intercambio.
- Coloca el héroe y la meta dentro del borde, en casillas vacías.

## Exportar

Archivo > Exportar como HTML5 abre una ventana normal de guardar, con el nombre del proyecto
ya escrito, y luego ofrece abrir el juego en el navegador. El resultado es **un solo
archivo** (`.html`). Este juego no tiene código Python, así que no necesita internet para
jugar. Encima del juego la ventana muestra **Score** y **Lives**; este laberinto no los usa y
puede que los alumnos pregunten. Se pueden ignorar.

## Jugar en un móvil

Lo que se sabe:

- La página exportada detecta una pantalla táctil y entonces muestra cuatro botones de
  flecha debajo del juego. Al mantener pulsado un botón, el héroe se mueve. Se comprobó en un
  navegador del tamaño de un móvil en un ordenador, **no en un móvil real**.
- La página del juego está hecha para pantallas estrechas y se reduce para caber.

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

- **Necesita apoyo:** partir de la sala del proyecto terminado y cambiar solo las paredes, o
  copiar un laberinto impreso.
- **Para ir más allá:** añadir monedas que den puntos (el tutorial 2, «Tu primer juego»,
  enseña los bloques de puntuación), o una segunda meta. Las dos cosas usan bloques que están
  en la barra de Junior.

## Evaluación

Pide a cada alumno que te enseñe: un sprite que haya dibujado, un héroe que se mueve y se
para en las paredes, un laberinto que se puede terminar y el archivo `.html` exportado
funcionando en un navegador. Las tres preguntas «Piénsalo» sirven como tarjeta de salida.

## Solución de problemas

| Síntoma | Causa y solución |
|---|---|
| El héroe no se mueve | El héroe no está colocado en la sala, o faltan las filas de las flechas |
| El héroe atraviesa las paredes | Falta en el héroe la fila del choque (**Al chocar con** obj_wall, **detener el movimiento**) |
| El héroe se atasca en un pasillo | El pasillo tiene una casilla de ancho. Ensancharlo |
| No pasa nada en la meta | La meta necesita el evento de choque con `obj_hero` |
| «¡Has ganado!» se repite | Debería salir una vez y luego la sala se reinicia. Comprobar que **Reiniciar la sala** está bajo el mismo evento |
| Ventana de juego gris | Ordenador lento o con poca memoria. Esperar y volver a intentarlo |
| Algo borrado | Herramientas > Restaurar recursos eliminados |
