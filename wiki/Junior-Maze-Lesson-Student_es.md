# Mi primer laberinto: un juego para jugar en el móvil

*[Inicio](Home_es) | [Recursos para docentes](Teacher-Resources) (en inglés)*

---

## Cómo usar esta ficha

Tienes unos 90 minutos. Haz cada parte en tu pantalla y luego marca la casilla.
¿Te has atascado? Pregunta primero a tu compañero o compañera, y luego a tu profesor o
profesora. Al final tendrás un juego que se puede jugar en un navegador, ¡e incluso en un
móvil!

## Parte 1: abre tu laberinto (5 min)

- [ ] Haz clic en **Archivo > Abrir proyecto...** y abre la carpeta **My Maze**.
- [ ] Mira la lista de la izquierda. Tienes un **spr_wall** (imagen), un **obj_wall** (la
      pared) y una sala llamada **room0**.
- [ ] Pulsa el triángulo verde (o **F5**) para probar. Ves una caja vacía. Cierra la
      ventana del juego.

> TIP: Pulsa **Guardar** a menudo. El botón del disquete guarda tu juego.

## Parte 2: dibuja tu héroe y tu meta (15 min)

- [ ] Haz clic en **Recursos > Crear sprite...**. Llámalo `spr_hero` y luego OK.
- [ ] ¡Dibuja tu héroe! Rellena el cuadrado. Haz clic en **Guardar**.
- [ ] Hazlo otra vez para la meta. Llámala `spr_goal`. Que sea distinta del héroe y de las
      paredes.

> TIP: Los nombres solo llevan letras, números y `_`. ¡Sin espacios!

## Parte 3: haz que el héroe se mueva (20 min)

- [ ] Haz clic en **Recursos > Crear objeto...**. Llámalo `obj_hero`.
- [ ] En **Sprite**, elige `spr_hero`.
- [ ] En la zona **Blockly**, construye estos bloques. Arrástralos desde la izquierda.

| Cuando pasa esto | Haz esto |
|---|---|
| **Teclado:** Flecha izquierda (mantenida) | **fijar velocidad horizontal en** -4 |
| **Teclado:** Flecha derecha (mantenida) | **fijar velocidad horizontal en** 4 |
| **Teclado:** Flecha arriba (mantenida) | **fijar velocidad vertical en** -4 |
| **Teclado:** Flecha abajo (mantenida) | **fijar velocidad vertical en** 4 |
| **Teclado: ninguna tecla** | **detener el movimiento** |
| **Al chocar con** obj_wall | **detener el movimiento** |

- [ ] Haz clic en **Guardar**.

> TIP: Haz clic derecho en un bloque y elige **Duplicar**. Es más rápido que arrastrar uno
> nuevo cada vez.

> INFO: Un signo menos hace que el héroe vaya a la izquierda o hacia arriba. Un número sin
> menos lo lleva a la derecha o hacia abajo.

## Parte 4: crea la meta (10 min)

- [ ] Crea un objeto llamado `obj_goal`. Dale `spr_goal`.
- [ ] Construye estos bloques:

| Cuando pasa esto | Haz esto |
|---|---|
| **Al chocar con** obj_hero | **Mostrar mensaje** "¡Has ganado!" |
| (el mismo evento) | **Reiniciar la sala** |

Pon los dos bloques uno debajo del otro, bajo el mismo evento.

## Parte 5: construye tu laberinto (20 min)

- [ ] Abre **room0** (doble clic en la lista).
- [ ] Haz clic en **obj_wall**. Mantén pulsado el botón del ratón y **arrastra** para
      pintar una pared.
- [ ] Haz clic en **obj_hero** y haz clic una vez arriba a la izquierda de la sala.
- [ ] Haz clic en **obj_goal** y haz clic una vez lejos de tu héroe.
- [ ] Pulsa **F5** y ¡juega! ¿Llegas a la meta?

> INFO: Haz **cada pasillo de dos casillas de ancho**. Tu héroe mide una casilla y no
> siempre se para en el centro de un pasillo. En un pasillo de una sola casilla el héroe se
> puede quedar atascado.

> DONE: Ves tu héroe, tu meta y tus paredes. El héroe se para en una pared. Cuando tocas la
> meta, aparece "¡Has ganado!".

## Parte 6: comparte tu juego (10 min)

- [ ] Haz clic en **Archivo > Exportar como HTML5...**.
- [ ] Elige una carpeta. Haz clic en **Sí** para abrir el juego en tu navegador.
- [ ] Mira en la carpeta: tienes **un solo archivo** que termina en `.html`. ¡Es tu juego!
- [ ] Juega con él. Luego enséñaselo a un amigo o una amiga.

> TIP: En un móvil o una tableta aparecen botones de flecha en la pantalla. Mantén
> pulsado un botón para moverte.

## ¿Te has atascado?

| Qué pasa | Prueba esto |
|---|---|
| El héroe no se mueve | ¿Está el héroe en la sala? ¿Hay un bloque bajo **Teclado**? |
| El héroe no se para nunca | Añade **Teclado: ninguna tecla** con **detener el movimiento** |
| El héroe atraviesa las paredes | Añade **Al chocar con** obj_wall con **detener el movimiento** |
| El héroe se atasca en un pasillo | Haz el pasillo de dos casillas de ancho |
| No pasa nada en la meta | La meta necesita **Al chocar con** obj_hero |
| He borrado algo sin querer | **Herramientas > Restaurar recursos eliminados...** |

## Palabras que debes conocer

- **Sprite**: una imagen
- **Objeto**: algo de tu juego que puede hacer cosas
- **Sala**: un nivel
- **Evento**: "cuando pasa algo"
- **Choque**: cuando dos cosas se tocan
- **Exportar**: hacer una copia de tu juego que funciona sola

## Retos

- **Prueba esto (5 min):** cambia el mensaje por algo divertido.
- **Ve más lejos:** crea una segunda meta, o dibuja un sprite de pared más bonito.
- **Inventa:** cambia de ordenador con un amigo o una amiga e intenta terminar su laberinto.

## Piénsalo

1. ¿Por qué el héroe tiene que pararse cuando toca una pared?
2. ¿Qué hace la meta cuando el héroe la toca?
3. ¿Por qué hacemos los pasillos de dos casillas de ancho?
