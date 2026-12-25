# Laberinto 3 con Blockly

*[Inicio](Home_es) | [Recursos para docentes](Teacher-Resources) (en inglés)*

---

Un curso basado en el ejemplo incluido **Laberinto — Nivel 3** (pestaña Bienvenido, **Probar un juego de ejemplo**), leído y modificado en la pestaña **🧩 Blockly** del editor de objetos: un gato recoge caramelos y llega a la bandera a lo largo de cinco niveles cada vez más difíciles. Los eventos y las acciones aparecen como bloques de colores, y cada ficha muestra los bloques de los que habla. Cubre las mismas siete lecciones que [Laberinto 3, nivel a nivel](Course-maze-3_es), que usa en cambio la lista de eventos; el profesorado elige uno de los dos.

El alumnado no reconstruye el juego. Abre el proyecto terminado, estudia los bloques que introduce cada nivel, responde preguntas sobre ellos y luego cambia algo en los bloques y prueba el resultado.

## Cómo funciona el curso

1. Abre el ejemplo y juega primero el nivel de la lección.
2. Con la ficha del alumno, busca cada objeto nuevo, abre su pestaña **🧩 Blockly** y lee sus bloques: un bloque de evento (**Al crearse**, **Al chocar con**…) con los bloques que ejecuta dentro.
3. Responde la hoja de ejercicios; las respuestas están en la guía del profesor y en el solucionario.
4. Haz la tarea de modificación de la lección en los bloques (haz clic en un valor y escribe, cambia una lista desplegable, arrastra un bloque hacia dentro o hacia fuera) y pruébala con **F5**.

## Lecciones

| Lección | Nivel | Ideas nuevas |
|---|---|---|
| 1 | Sala inicial | la pestaña Blockly y su caja de herramientas, **Al crearse**, variables del juego (puntuación, vidas), música en bucle, fondos como pantalla de título |
| 2 | Nivel 1, parte 1 | eventos del teclado, moverse en una cuadrícula, muros, objetos padre (herencia) |
| 3 | Nivel 1, parte 2 | **Al destruirse** y puntuación, un bloque «Si… entonces… si no» con dos bocas, el objeto controlador, dibujar la puntuación y las vidas |
| 4 | Nivel 2 | puertas: **En cada paso**, contar instancias, **Inicio de bloque** y **Fin de bloque**, un objeto que se destruye a sí mismo |
| 5 | Nivel 3 | monstruos: direcciones al azar, dar la vuelta, probar varias direcciones una tras otra, un solo bloque de colisión para tres monstruos a través de un padre |
| 6 | Nivel 4 | interruptores y bombas: cambiar otros objetos, explosiones, **Fin de la animación** |
| 7 | Nivel 5 | empujar bloques a los agujeros: `other`, posiciones relativas, dos objetos que se destruyen mutuamente |



## Para docentes

Siete sesiones de 45 a 50 minutos, en orden: cada lección usa ideas de las anteriores (los padres de la lección 2, «un bloque de pregunta controla el bloque que tiene debajo» de la lección 4, bloques de texto con una expresión de la lección 5). Cada lección tiene una ficha del alumno, una hoja de ejercicios, un solucionario y una guía del profesor con una propuesta de tiempos, los errores frecuentes y una rúbrica de cuatro niveles. Cada página se puede descargar como archivo ODT editable.

Los nombres de los bloques en las fichas son los que muestra la pestaña Blockly, en inglés y en francés; una prueba los lee de la página real. El ejemplo trae su propio conjunto de bloques, así que cada bloque que usa el curso está en la caja de herramientas sea cual sea el nivel del IDE (comprobado en el nivel predeterminado Principiante). El alumnado cambia el ejemplo en cada lección, así que cada ficha pide guardar primero una copia (**Archivo > Guardar proyecto como...**). Cada comportamiento que describen las fichas se ha comprobado ejecutando el juego, y cada cambio de bloques que piden las tareas de modificación se hizo en la página Blockly real y luego se ejecutó.

**Proyectos de referencia:** [maze_3_course_reference_projects.zip](downloads/solutions/maze_3_course_reference_projects.zip) contiene cada tarea de modificación ya hecha, para quien se pierda. Es el mismo zip que para *Laberinto 3, nivel a nivel*: un proyecto cambiado en los bloques y el mismo proyecto cambiado en la lista de eventos son el mismo juego. Cada carpeta contiene solo los archivos que difieren del ejemplo; el README del zip explica cómo usarlos.

| Lección | Lo que muestra un alumno en el nivel más alto de la rúbrica |
|---|---|
| 1 | Encuentra la pestaña Blockly y la caja de herramientas, explica qué prepara **Al crearse** y cómo las dos capas de fondo forman el título |
| 2 | Explica el movimiento en cuadrícula con **Comprobar alineación a la cuadrícula** y por qué los muros detienen al gato a través de su padre |
| 3 | Explica por qué un caramelo da puntos en **Al destruirse**, las dos ramas de la pregunta de la bandera y qué dibuja el controlador |
| 4 | Explica **En cada paso** de la puerta y por qué importan **Inicio de bloque** y **Fin de bloque** |
| 5 | Explica la cadena de decisiones de los monstruos y sustituye tres bloques de colisión por uno a través de un padre |
| 6 | Explica Se aplica a, **Ejecutar eventos** y por qué la explosión se aparta |
| 7 | Explica `other` en dos eventos y el evento del gato que sustituye al de su padre |



Conviene saber antes de empezar:

- Blockly arrastra un bloque junto con todos los bloques que tiene debajo. Varias lecciones muestran cómo quitar un solo bloque (clic derecho, **Eliminar bloque**) y cómo cambiar un valor sin arrastrar (haz clic en él y escribe).
- Una acción puede actuar sobre otros objetos: su bloque termina con **Se aplica a:** (lección 6: el **Cambiar instancia** de la placa actúa sobre cada bomba, **Objeto** `obj_bomb`). Un bloque recién sacado de la caja de herramientas se aplica a **Uno mismo**.
- El nivel 5 tiene una segunda bandera a dos casillas de la salida, que termina el juego enseguida. La lección 7 avisa al alumnado y hace de borrarla la primera tarea de modificación.
- Los objetos tienen una profundidad (lección 6: la explosión se dibuja delante de los muros). El editor de objetos la muestra en su campo **Profundidad**, junto a Padre; una profundidad menor se dibuja delante.

## Lecciones publicadas

Las lecciones existen en inglés y en francés; los enlaces llevan a las páginas en inglés.

| Lección | Ficha del alumno | Hoja de ejercicios | Solucionario | Guía del profesor |
|---|---|---|---|---|
| Maze 3 with Blockly — Lesson 1: The Start Room | [Ficha del alumno](Student-Handout-maze-3-blockly-01-start-room) | [Hoja de ejercicios](Worksheet-maze-3-blockly-01-start-room) | [Solucionario](Answer-Key-maze-3-blockly-01-start-room) | [Guía del profesor](Teacher-Guide-maze-3-blockly-01-start-room) |
| Maze 3 with Blockly — Lesson 2: Moving on a Grid, Walls and Parents | [Ficha del alumno](Student-Handout-maze-3-blockly-02-level1-grid-walls) | [Hoja de ejercicios](Worksheet-maze-3-blockly-02-level1-grid-walls) | [Solucionario](Answer-Key-maze-3-blockly-02-level1-grid-walls) | [Guía del profesor](Teacher-Guide-maze-3-blockly-02-level1-grid-walls) |
| Maze 3 with Blockly — Lesson 3: Score, Goal and the Game Controller | [Ficha del alumno](Student-Handout-maze-3-blockly-03-level1-score-goal) | [Hoja de ejercicios](Worksheet-maze-3-blockly-03-level1-score-goal) | [Solucionario](Answer-Key-maze-3-blockly-03-level1-score-goal) | [Guía del profesor](Teacher-Guide-maze-3-blockly-03-level1-score-goal) |
| Maze 3 with Blockly — Lesson 4: Doors That Open by Themselves | [Ficha del alumno](Student-Handout-maze-3-blockly-04-level2-doors) | [Hoja de ejercicios](Worksheet-maze-3-blockly-04-level2-doors) | [Solucionario](Answer-Key-maze-3-blockly-04-level2-doors) | [Guía del profesor](Teacher-Guide-maze-3-blockly-04-level2-doors) |
| Maze 3 with Blockly — Lesson 5: Monsters | [Ficha del alumno](Student-Handout-maze-3-blockly-05-level3-monsters) | [Hoja de ejercicios](Worksheet-maze-3-blockly-05-level3-monsters) | [Solucionario](Answer-Key-maze-3-blockly-05-level3-monsters) | [Guía del profesor](Teacher-Guide-maze-3-blockly-05-level3-monsters) |
| Maze 3 with Blockly — Lesson 6: Triggers and Bombs | [Ficha del alumno](Student-Handout-maze-3-blockly-06-level4-bombs) | [Hoja de ejercicios](Worksheet-maze-3-blockly-06-level4-bombs) | [Solucionario](Answer-Key-maze-3-blockly-06-level4-bombs) | [Guía del profesor](Teacher-Guide-maze-3-blockly-06-level4-bombs) |
| Maze 3 with Blockly — Lesson 7: Pushing Blocks into Holes | [Ficha del alumno](Student-Handout-maze-3-blockly-07-level5-blocks) | [Hoja de ejercicios](Worksheet-maze-3-blockly-07-level5-blocks) | [Solucionario](Answer-Key-maze-3-blockly-07-level5-blocks) | [Guía del profesor](Teacher-Guide-maze-3-blockly-07-level5-blocks) |
