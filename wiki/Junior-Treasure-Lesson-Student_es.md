# Laberinto del tesoro: gemas, llaves, puertas y bombas

*[Inicio](Home_es) | [Recursos para docentes](Teacher-Resources) (en inglés)*

---

## Cómo usar esta ficha

Tienes unos 90 minutos. Haz cada parte en tu pantalla y luego marca la casilla.
¿Te has atascado? Pregunta primero a tu compañero o compañera, y luego a tu profesor o
profesora. Al final tendrás un juego del tesoro de verdad, y lo convertirás en **un solo
archivo** que funciona en un navegador, ¡e incluso en un móvil!

## Parte 1: abre tu juego (5 min)

- [ ] Haz clic en **Archivo > Abrir proyecto...** y abre la carpeta **Treasure Maze**.
- [ ] Mira la lista de la izquierda. Ya tienes siete imágenes (sprites): **spr_wall**,
      **spr_door**, **spr_gem**, **spr_key**, **spr_heart**, **spr_bomb** y
      **spr_goal**. También hay un **obj_wall** y una sala llamada **room0** con paredes
      alrededor.
- [ ] Pulsa el triángulo verde (o **F5**) para probar. Ves una sala vacía. Cierra la
      ventana del juego.

> TIP: Pulsa **Guardar** a menudo. El botón del disquete guarda tu juego.

## Parte 2: dibuja tu héroe (10 min)

Todas las demás imágenes están listas. ¡El héroe es tuyo!

- [ ] Haz clic en **Recursos > Crear sprite...**. Llámalo `spr_hero` y luego OK.
- [ ] Dibuja tu héroe. Rellena el cuadrado. Haz clic en **Guardar**.

> TIP: Los nombres solo llevan letras, números y `_`. ¡Sin espacios!

## Parte 3: crea los objetos (12 min)

Una imagen sola no hace nada. Un **objeto** es algo de tu juego que puede hacer cosas. Crea
un objeto para cada imagen.

- [ ] Abre **obj_wall** (doble clic). Marca **Sólido**.
- [ ] Haz clic en **Recursos > Crear objeto...** para cada fila de esta tabla. Elige el
      sprite. Marca **Sólido** solo donde la tabla dice Sí.

| Nombre del objeto | Sprite | ¿Sólido? |
|---|---|---|
| obj_wall (ya está) | spr_wall | **Sí** |
| obj_door | spr_door | **Sí** |
| obj_gem | spr_gem | No |
| obj_key | spr_key | No |
| obj_heart | spr_heart | No |
| obj_bomb | spr_bomb | No |
| obj_goal | spr_goal | No |
| obj_hero | spr_hero | No |

> INFO: Un objeto **sólido** es un objeto como una pared. Las paredes y las puertas son
> sólidas. Las cosas que puedes recoger, no.

> DONE: Ves ocho objetos en la lista.

## Parte 4: construye tu laberinto (15 min)

- [ ] Abre **room0** (doble clic en la lista).
- [ ] Haz clic en **obj_wall**, mantén pulsado el botón del ratón y **arrastra** para
      pintar paredes dentro del borde.
- [ ] Coloca los demás objetos con un clic cada uno:

| Coloca | Cuántos |
|---|---|
| **obj_hero** | 1, en la salida |
| **obj_goal** | 1, lejos del héroe |
| **obj_gem** | al menos 3 |
| **obj_key** | 1, **antes** de la puerta |
| **obj_door** | atravesando un pasillo, tan ancha como el pasillo |
| **obj_heart** | 1, un poco escondido |
| **obj_bomb** | 2 o 3, en el borde de un pasillo |

> INFO: Haz **cada pasillo de dos casillas de ancho** o más. Tu héroe no siempre se para
> en el centro de un pasillo. En un pasillo de una sola casilla se puede quedar atascado.

> TIP: Pon una bomba a un lado de un pasillo ancho, nunca atravesando todo el pasillo. El
> héroe tiene que poder rodearla.

> TIP: ¡La llave tiene que estar en un sitio al que el héroe llegue **sin** pasar por una
> puerta!

- [ ] Pulsa **F5**. Ves tu laberinto. Todavía no se mueve nada. ¡Eso viene ahora!

## Parte 5: haz que funcione (33 min)

Abre cada objeto y construye sus bloques en la zona **Blockly**. Arrastra los bloques desde
la izquierda. Haz clic en **Guardar** después de cada objeto.

### 5a. El héroe se mueve (8 min)

Abre **obj_hero**.

| Cuando pasa esto | Haz esto |
|---|---|
| **Teclado:** Flecha izquierda (mantenida) | **fijar velocidad horizontal en** -4 |
| **Teclado:** Flecha derecha (mantenida) | **fijar velocidad horizontal en** 4 |
| **Teclado:** Flecha arriba (mantenida) | **fijar velocidad vertical en** -4 |
| **Teclado:** Flecha abajo (mantenida) | **fijar velocidad vertical en** 4 |
| **Teclado: ninguna tecla** | **detener el movimiento** |
| **Al chocar con** obj_wall | **detener el movimiento** |
| **Al chocar con** obj_door | **detener el movimiento** |

> TIP: Haz clic derecho en un bloque y elige **Duplicar**. Es más rápido que arrastrar uno
> nuevo cada vez.

> DONE: Pulsa **F5**. El héroe camina y se para en las paredes y las puertas.

### 5b. Las gemas (4 min)

Abre **obj_gem**. Pon los dos bloques bajo el mismo evento.

| Cuando pasa esto | Haz esto |
|---|---|
| **Al chocar con** obj_hero | **Sumar a la puntuación** 10 |
| (el mismo evento) | **Destruir esta instancia** |

### 5c. La llave abre las puertas (4 min)

Abre **obj_key**.

| Cuando pasa esto | Haz esto |
|---|---|
| **Al chocar con** obj_hero | **Destruir todas las instancias de** obj_door |
| (el mismo evento) | **Destruir esta instancia** |

### 5d. El corazón (3 min)

Abre **obj_heart**.

| Cuando pasa esto | Haz esto |
|---|---|
| **Al chocar con** obj_hero | **Sumar a las vidas** 1 |
| (el mismo evento) | **Destruir esta instancia** |

### 5e. Las bombas (6 min)

El héroe decide lo que pasa. Abre otra vez **obj_hero** y añade este evento:

| Cuando pasa esto | Haz esto |
|---|---|
| **Al chocar con** obj_bomb | **Sumar a las vidas** -1 |
| (el mismo evento) | **Destruir la otra instancia** |
| (el mismo evento) | **detener el movimiento** |
| (el mismo evento) | **Saltar a la posición inicial** |

> INFO: "La otra instancia" quiere decir la otra cosa que se ha tocado: la bomba. La bomba
> explota y desaparece. El héroe vuelve a la salida.

### 5f. La meta (6 min)

Abre **obj_goal**. Este hace una pregunta: ¿quedan gemas? Usa el bloque **Si**. Tiene dos
huecos: **entonces** (cuando la respuesta es sí) y **si no** (cuando la respuesta es no).

| Dónde | Bloques |
|---|---|
| El evento | **Al chocar con** obj_hero |
| Bajo el evento | **Si** número de objetos: elige `obj_gem` en la lista, deja `==` y pon el número **0** |
| Dentro de **entonces** | **Mostrar mensaje** "¡Has ganado!", y debajo **Reiniciar juego** |
| Dentro de **si no** | **Mostrar mensaje** "¡Primero recoge todas las gemas!" |

> INFO: la casilla del objeto del bloque **Si** empieza vacía — haz clic en ella y elige
> `obj_gem` en la lista. Si no queda ninguna gema (0), pasan los bloques de **entonces**;
> si no, pasan los bloques de **si no**.

### 5g. Fin de la partida (2 min)

Abre otra vez **obj_hero**.

| Cuando pasa esto | Haz esto |
|---|---|
| **Otro evento:** Sin vidas | **Mostrar mensaje** "¡Fin de la partida!" |
| (el mismo evento) | **Reiniciar juego** |

> DONE: Pulsa **F5** y ¡juega! Recoge todas las gemas, coge la llave, abre la puerta,
> esquiva las bombas y llega a la meta.

## Parte 6: comparte tu juego (7 min)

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
| El héroe atraviesa paredes o puertas | Añade **Al chocar con** obj_wall (u obj_door) con **detener el movimiento** |
| El héroe se atasca en un pasillo | Haz el pasillo de dos casillas de ancho |
| La llave no hace nada | ¿Has puesto **Destruir todas las instancias de** obj_door en obj_key? |
| No consigo abrir la puerta | ¿Está la llave donde el héroe llega sin pasar por una puerta? |
| La meta dice "¡Primero recoge todas las gemas!" | Todavía queda una gema en algún sitio. ¡Encuéntrala! |
| He perdido todas las vidas | El juego vuelve a empezar. ¡Cuidado con las bombas! |
| He borrado algo sin querer | **Herramientas > Restaurar recursos eliminados...** |

## Palabras que debes conocer

- **Sprite**: una imagen
- **Objeto**: algo de tu juego que puede hacer cosas
- **Sólido**: un objeto que es como un ladrillo de una pared
- **Evento**: "cuando pasa algo"
- **Choque**: cuando dos cosas se tocan
- **Vidas**: cuántos intentos te quedan

## Retos

- **Prueba esto (5 min):** cambia los puntos que da una gema, o los mensajes.
- **Ve más lejos:** añade una segunda llave y más puertas, o esconde una gema detrás de una
  puerta.
- **Inventa:** cambia de ordenador con un amigo o una amiga e intenta ganar su laberinto.

## Piénsalo

1. ¿Qué hace la llave cuando el héroe la toca?
2. ¿Por qué la meta puede decir "¡Primero recoge todas las gemas!"?
3. ¿Qué pasa cuando pierdes todas las vidas?
