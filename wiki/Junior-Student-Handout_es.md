# PyGameMaker Junior: crea tu propio juego

*[Inicio](Home_es) | [Recursos para docentes](Teacher-Resources) (en inglés)*

---

Ten esta hoja junto a tu ordenador. Haz cada parte y luego marca la casilla.
¿Te has atascado? Pregunta primero a tu compañero o compañera, y luego a tu profesor o profesora.

## Parte 1: empieza un proyecto

Cuando el programa arranca, ves esto:

![La ventana de PyGameMaker al arrancar, con el botón Nuevo proyecto](images/junior/en/ide_welcome.png)

- [ ] Haz clic en **Nuevo proyecto**.
- [ ] Ponle un nombre a tu proyecto, por ejemplo `MiJuego`.
- [ ] Haz clic en **OK**.

## Parte 2: tus herramientas

Mira la parte de arriba de la ventana:

![La barra de herramientas](images/junior/en/toolbar.png)

- **Nuevo**: empezar un juego
- **Abrir**: abrir un juego que guardaste
- **Guardar**: guardar tu juego. ¡Hazlo a menudo!
- **Triángulo verde**: jugar a tu juego (o pulsa **F5**)
- **Marca verde**: compartir tu juego

A la izquierda tienes tus **recursos**: sprites, objetos y salas.

- Un **sprite** es una imagen.
- Un **objeto** hace cosas en tu juego.
- Una **sala** es un nivel (una pantalla de tu juego).

## Parte 3: dibuja un sprite

- [ ] Haz clic en **Recursos > Crear sprite...**.
- [ ] Ponle un nombre, por ejemplo `spr_hero`.
- [ ] Elige un color y dibuja con el lápiz.
- [ ] Haz clic en **Guardar**.

![El editor de sprites, con un dibujo redondo naranja](images/junior/en/sprite_editor.png)

> TIP: Empieza los nombres de tus sprites con `spr_`.

## Parte 4: haz que un objeto se mueva en 4 direcciones

- [ ] Haz clic en **Recursos > Crear objeto...** y llámalo `obj_hero`.
- [ ] En **Sprite**, elige tu sprite.
- [ ] Añade 4 bloques **Teclado** (Flecha izquierda, Flecha derecha, Flecha arriba,
      Flecha abajo). En cada uno pon **fijar velocidad horizontal en** o **fijar
      velocidad vertical en**: izquierda -4, derecha 4, arriba -4, abajo 4.
- [ ] Añade **Teclado: ninguna tecla** y luego **detener el movimiento**, para que tu
      héroe se pare cuando no tocas nada.

![Los bloques del objeto: uno por cada tecla de flecha](images/junior/en/objet_blockly.png)

> TIP: Haz clic derecho en un bloque para duplicarlo o eliminarlo. Duplica el bloque
> **Flecha izquierda** tres veces y luego cambia solo la tecla y el número en cada copia.

## Parte 5: construye una sala y juega

- [ ] Haz clic en **Recursos > Crear sala...** y llámala **room0**.
- [ ] Haz doble clic en **room0** en la lista **Salas** de la izquierda.
- [ ] Haz clic en tu objeto en la lista y luego en la sala para colocarlo.

![La sala con el héroe colocado](images/junior/en/salle_editeur.png)

- [ ] Pulsa el **triángulo verde** (o **F5**) para jugar.

> TIP: Si quieres, puedes cambiar el nombre de **room0** (clic derecho > Renombrar).

> DONE: Ves tu sprite en el juego y puedes moverlo.

## Parte 6: comparte tu juego

- [ ] Haz clic en **Archivo > Exportar como HTML5...**.
- [ ] Elige una carpeta.
- [ ] Haz clic en **Sí** para abrirlo en tu navegador.

Obtienes un archivo que termina en `.html`. Envíaselo a un amigo o una amiga: ¡puede jugar con él!

## Parte 7: EXTRA: ¡recoge fruta!

Tu juego ya funciona. Si todavía tienes tiempo, ¡añade puntos!

- [ ] Crea un sprite `spr_fruit` (un círculo pequeño rojo o amarillo).
- [ ] Crea un objeto `obj_fruit` con este sprite.
- [ ] Abre **obj_hero** y añade el evento **Al chocar con obj_fruit**.
- [ ] Pon 2 bloques dentro: **Sumar a la puntuación 10** y **Destruir la otra instancia**.
- [ ] Añade el evento **Al dibujar**, con el bloque **mostrar puntuación en x: 10
      y: 10**.

![Los bloques extra: choque con la fruta (puntuación y destruir) y dibujar la puntuación](images/junior/en/objet_blockly_bonus.png)

- [ ] Vuelve a **room0** y coloca 2 o 3 `obj_fruit` en la sala.

![La sala con el héroe y tres frutas colocadas](images/junior/en/salle_fruits.png)

- [ ] Pulsa **F5**: ¡recoge la fruta para ganar puntos!

> DONE: Tu puntuación sube y la fruta desaparece cuando la tocas.

## ¿Te has atascado?

| Qué pasa | Prueba esto |
|---|---|
| Mi objeto no se mueve | ¿Hay un bloque debajo de **Teclado**? ¿Está el objeto en la sala? |
| Mi héroe no se para nunca | Añade **Teclado: ninguna tecla** + **detener el movimiento** |
| No veo mi sprite | ¿Elegiste el sprite en la casilla **Sprite**? |
| He borrado algo sin querer | **Herramientas > Restaurar recursos eliminados...** |
| El juego muestra una ventana gris | Espera un poco y vuelve a intentarlo |
| Mi puntuación no sube | ¿Está el evento de choque en **obj_hero**, con el objeto correcto elegido? |

## Palabras que debes conocer

- **Sprite**: una imagen
- **Objeto**: una cosa que hace acciones
- **Sala**: un nivel (una pantalla de tu juego)
- **Bloque**: un trozo de tu programa
- **Choque**: cuando dos objetos se tocan
- **Puntuación**: tus puntos

## Retos

- **Prueba esto:** cambia el color de tu fruta, o cuántos puntos vale.
- **Ve más lejos:** añade una segunda clase de fruta que valga más puntos.

## Piénsalo

1. ¿Para qué sirve el bloque **Teclado**?
2. ¿Cuál es la diferencia entre un sprite y un objeto?
