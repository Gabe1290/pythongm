# PyGameMaker Junior: guía para docentes

*[Inicio](Home_es) | [Recursos para docentes](Teacher-Resources) (en inglés)*

---

## Qué es Junior

Junior es una edición simplificada de PyGameMaker para alumnos de unos 8 o 9 años. Es el
mismo programa, con los mismos archivos de proyecto que las demás ediciones. Solo oculta
algunas cosas, así que un proyecto creado en Junior se abre con normalidad en Beginner,
Advanced o Development, y al revés.

## Activarla

1. Abre **Herramientas > Preferencias > General > Edición del IDE** y elige **Junior**.
2. Haz clic en OK y **reinicia el IDE**. El aspecto, la letra y los menús se aplican al
   arrancar.
3. Para volver atrás, repite los pasos y elige otra edición. Por eso las Preferencias siguen
   en el menú Herramientas también en Junior.

Notas:
- **Ordenadores compartidos:** la edición es un ajuste por usuario. Si preparas muchos
  equipos, pon `"edition": "junior"` en `.pygamemaker/config.json`, en la carpeta personal
  del usuario.
- **Tema y letra:** si en un equipo alguien ya cambió el tema o la letra en las
  Preferencias, esa elección tiene prioridad sobre la letra más grande y el tema de alto
  contraste de Junior. Restablécelos allí si el equipo parece no cambiar.
- **Barra de bloques de Blockly:** la selección de bloques de Junior se aplica a los
  proyectos **nuevos**. Un proyecto existente conserva la selección con la que se guardó.
  Cambiar de edición en las Preferencias aplica la selección de la nueva edición también al
  proyecto abierto.

## Qué ven los alumnos

| Zona | En Junior |
|---|---|
| Aspecto | Letra más grande, iconos más grandes en la barra de herramientas, tema de alto contraste |
| Menú Archivo | Nuevo, Abrir, Guardar, Guardar como, Cerrar, Recientes, **Exportar como HTML5**, Salir |
| Menú Recursos | Importar sprite, sonido, fondo; **Crear sprite**, objeto, sala |
| Menú Compilar | **Probar juego** |
| Menú Herramientas | Preferencias, Restaurar recursos eliminados, Idioma |
| Editor de objetos | **Solo Blockly.** Sin pestaña Lista de eventos ni pestaña Editor de código |
| Barra de Blockly | 46 bloques, exactamente los que usan los tutoriales Junior |
| Clic derecho en Blockly | Duplicar y Eliminar en los bloques; Deshacer, Rehacer y Ordenar en el área de trabajo |
| Exportación | Solo HTML5 |

Ocultos a propósito: las demás exportaciones (escritorio, Android, Kivy, zip), la
importación de GameMaker, los ajustes de guardado automático, los ajustes del proyecto,
Buscar y reemplazar, los scripts y las fuentes, los paquetes de objetos y salas, la
depuración y la compilación, la configuración de los bloques de acción y las herramientas de
mantenimiento.

Sigue visible: el pequeño panel de eventos "Predeterminado" a la izquierda del editor de
objetos. Muestra los eventos que crea Blockly. Los alumnos pueden ignorarlo.

## Desarrollo propuesto (unos 60 minutos)

| Tiempo | Actividad |
|---|---|
| 0-10 | Recorrido: barra de herramientas, recursos, botón de jugar. Abre un ejemplo en la pestaña Bienvenido y pulsa F5 |
| 10-25 | Ficha del alumno, partes 1 a 3: empezar un proyecto y luego dibujar un sprite |
| 25-45 | Partes 4 y 5: mover un objeto, construir una sala, jugar |
| 45-55 | Parte 6: exportar a HTML5 y abrirlo en el navegador |
| 55-60 | Compartir, y las preguntas «Piénsalo» como tarjeta de salida |

Para una clase de 45 minutos: partes 1 a 5, y la exportación la próxima vez.

**Parte 7 (extra, opcional): recoger fruta.** Para quien termine pronto: un objeto
`obj_fruit` que el héroe recoge al chocar, con la puntuación en pantalla. No está incluida en
los tiempos de arriba. Ofrécela como trabajo libre cuando la parte 6 esté hecha, o como tarea
para casa si falta tiempo.

Próximas lecciones: los tutoriales Junior en **Ayuda > Tutoriales**: Primeros pasos con
PyGameMaker, Tu primer juego, Pong Clásico, Breakout, Fusión de frutas, Cesta de frutas. Cada
uno tiene su propia ficha del alumno y su propia guía para docentes.

## Problemas frecuentes

| Síntoma | Causa y solución |
|---|---|
| El objeto no se mueve | No hay ningún bloque bajo el evento, o el objeto no está colocado en la sala |
| El héroe se desliza sin parar | Necesita **Teclado: ninguna tecla** con **detener el movimiento** |
| El sprite no se ve | El objeto no tiene ningún sprite elegido |
| «Nombre ya en uso» | Ya existe un sprite con ese nombre. Elegir otro |
| Se rechaza un nombre | Usar letras, cifras y guiones bajos, sin espacios ni caracteres especiales |
| Borrado sin querer | Herramientas > Restaurar recursos eliminados |
| Ventana de juego gris | A menudo un ordenador lento o con poca memoria. Esperar y volver a intentarlo |
| La puntuación no sube (parte 7) | El evento de choque debe estar en **obj_hero** (no en obj_fruit), con obj_fruit elegido en la lista |
| El juego exportado necesita internet | Los juegos con código Python cargan un entorno de ejecución en línea. Si se pregunta, elegir incluirlo para usarlo sin conexión |
| Un ejemplo usa un bloque que los alumnos no encuentran | Los ejemplos pueden usar bloques que no están en la selección Junior. Funcionan igual; simplemente no se puede volver a añadir ese bloque |

## Límites que conviene conocer

- Los alumnos no pueden añadir los bloques que tiene Beginner y no tiene Junior, por ejemplo
  Establecer gravedad, Si colisión y Pausa, aunque un ejemplo los use.
- Un sprite empieza con 32 por 32 píxeles. Se puede agrandar en el editor de sprites.
- HTML5 es la única forma de compartir. Si necesitas otro formato, cambia a la edición
  Beginner y usa **Compilar > Exportar juego...**.

## Comprobar el trabajo

Pide a cada alumno que te enseñe: un sprite que haya dibujado, un objeto que se mueva, una
sala y el archivo `.html` exportado funcionando en el navegador.
