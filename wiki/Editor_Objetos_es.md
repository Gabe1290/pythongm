# Editor de Objetos

> [English](Object-Editor) | [Français](Editeur_Objets_fr) | [Deutsch](Objekt_Editor_de) | [Italiano](Editor_Oggetti_it) | [Español](Editor_Objetos_es) | [Português](Editor_Objetos_pt) | [Slovenščina](Urejevalnik_Objektov_sl) | [Українська](Redaktor_Obiektiv_uk) | [Русский](Redaktor_Obektov_ru)

---

[Volver al Inicio](Home_es)

Los objetos son los bloques fundamentales de construcción de tu juego.
Representan todo, desde jugadores y enemigos hasta coleccionables y
elementos de interfaz.

---

## Abrir el editor de objetos

1. Haz doble clic en un objeto existente en el árbol de recursos, o
2. Clic derecho en **Objetos** > **➕ Crear nuevo...** (la primera entrada del menú)

![El editor de objetos: a la izquierda una lista de eventos (Creación, Paso,
varios eventos de colisión, Teclado, Sin vidas, Inicio del juego), a la
derecha las propiedades del objeto (Sprite, Padre, Visible/Persistente/Sólido)
y las pestañas Lista de eventos / Blockly / Editor de código, que eligen cómo
escribes las acciones de cada evento](images/object-editor.png)

---

## Propiedades del objeto

### Propiedades básicas

| Propiedad | Descripción |
|-----------|-------------|
| **Sprite** | La imagen que muestra el objeto |
| **Padre** | Un objeto del que este hereda (eventos, colisiones incluidas) |
| **Profundidad** | Orden de dibujo: una profundidad menor se dibuja delante |
| **Visible** | Si el objeto se dibuja (por defecto: sí) |
| **Persistente** | El objeto sobrevive a los cambios de sala |
| **Permanece destruido** | Una vez destruido, no vuelve cuando la sala se reinicia |
| **Sólido** | Los objetos sólidos bloquean el movimiento |

El **nombre** del objeto (p. ej. `obj_player`) es su nombre en el árbol de recursos;
cámbialo allí.

### Convención de nombres

Usa el prefijo `obj_` para los objetos:
- `obj_player`
- `obj_enemy`
- `obj_coin`
- `obj_wall`

---

## Eventos

Los eventos son disparadores que hacen que se ejecuten acciones. Haz clic en **+ Añadir evento** para añadir uno.

### Eventos comunes

| Evento | Cuándo se dispara |
|--------|-------------------|
| **Creación** | Una vez, cuando se crea una instancia |
| **Destrucción** | Cuando la instancia se destruye |
| **Paso** | En cada paso del juego (60 veces por segundo por defecto) |
| **Inicio del paso** / **Fin del paso** | Al principio / al final de cada paso |
| **Dibujo** | Durante la fase de dibujo |
| **Dibujo de la interfaz** | Por encima de todo, sin moverse con la vista (para un marcador o un HUD) |
| **Alarma [0-11]** | Cuando una alarma llega a cero |

### Eventos de teclado

| Evento | Cuándo se dispara |
|--------|-------------------|
| **Tecla pulsada** | Una vez, cuando se pulsa una tecla |
| **Tecla soltada** | Una vez, cuando se suelta una tecla |
| **Teclado (mantenido)** | En cada paso mientras se mantiene una tecla |
| **Teclado <ninguna tecla>** | En cada paso mientras no se pulsa ninguna tecla |

### Eventos de ratón

La lista de eventos de ratón está en inglés:

| Evento | Cuándo se dispara |
|--------|-------------------|
| **Mouse <Left Button>** (Right, Middle) | Cuando se pulsa ese botón con el puntero sobre la instancia |
| **Mouse <Left Released>** (Right, Middle) | Cuando se suelta ese botón sobre la instancia |
| **Mouse <Left Down>** (Right) | En cada paso mientras ese botón se mantiene sobre la instancia |
| **Mouse <Left Double Click>** (Right) | Dos clics sobre la instancia en menos de medio segundo |
| **Mouse <Enter>** / **Mouse <Leave>** | Una vez, cuando el puntero llega a la instancia / la deja |
| **Mouse <Hover>** | En cada paso mientras el puntero está sobre la instancia |
| **Mouse <Move>** | Cuando el ratón se mueve, en cualquier lugar |
| **Mouse <Wheel Up>** / **Mouse <Wheel Down>** | Cuando la rueda gira, en cualquier lugar |
| **Mouse <Drag Start>** / **<Drag>** / **<Drag End>** | Un arrastre con el botón izquierdo empezado sobre la instancia: al primer movimiento, en cada movimiento, al soltar |
| **Global Mouse <Left Button>** (Right; también **<Left Released>**, **<Right Released>**) | Lo mismo, pero en cualquier lugar de la ventana |

«Sobre la instancia» quiere decir sobre su sprite (su rectángulo de colisión; para un sprite
preciso, sus píxeles visibles). Un objeto sin sprite nunca está bajo el puntero: un objeto que
debe reaccionar a un clic en cualquier lugar -- un tablero de juego, un menú -- usa los eventos
Global. En una pantalla táctil, un toque cuenta como el botón izquierdo. En el editor Blockly,
las opciones del bloque del ratón marcadas «(en cualquier lugar)» son los eventos Global.

### Eventos de colisión

| Evento | Cuándo se dispara |
|--------|-------------------|
| **Colisión con…** [objeto] | Cuando la instancia empieza a tocar una instancia de ese objeto |

### Otros eventos

| Evento | Cuándo se dispara |
|--------|-------------------|
| **Fuera de la sala** | Cuando la instancia está completamente fuera de la sala |
| **Toca el borde de la sala** | Cuando la instancia se superpone al borde de la sala |
| **Inicio del juego** | Una vez, cuando empieza el juego |
| **Fin del juego** | Una vez, cuando se cierra el juego |
| **Inicio de la sala** | Al entrar en una sala |
| **Fin de la sala** | Al salir de una sala |
| **Fin de la animación** | Cuando la animación del sprite llega a su último fotograma |
| **Sin vidas** / **Sin salud** | Cuando las vidas / la salud bajan a 0 |

---

## Acciones

Las acciones son operaciones que se realizan cuando se disparan los eventos. Cada evento puede tener varias acciones que se ejecutan en orden.

### Acciones de movimiento

- **Establecer velocidad** - Fijar la velocidad de movimiento
- **Establecer dirección** - Fijar la dirección de movimiento (0-360 grados)
- **Establecer velocidad horizontal** - Fijar la velocidad izquierda/derecha
- **Establecer velocidad vertical** - Fijar la velocidad arriba/abajo
- **Mover hacia un punto** - Moverse hacia unas coordenadas
- **Saltar a posición** - Ir al instante a unas coordenadas
- **Saltar a la posición inicial** - Volver a la posición inicial
- **Saltar a posición aleatoria** - Ir a un lugar al azar

### Acciones de instancia

- **Crear instancia** - Generar un objeto nuevo
- **Destruir instancia** - Eliminar la instancia actual
- **Cambiar instancia** - Transformarse en otro tipo de objeto

### Acciones de tiempo

- **Establecer alarma** - Iniciar una cuenta atrás
- **Pausa** - Detener la ejecución un momento

### Acciones de dibujo

- **Dibujar sprite** - Dibujar una imagen de sprite
- **Dibujar texto** - Mostrar texto en pantalla
- **Dibujar rectángulo** - Dibujar un rectángulo relleno o con borde
- **Dibujar puntuación** - Mostrar la puntuación actual
- **Dibujar vidas** - Mostrar las vidas restantes
- **Dibujar barra de salud** - Mostrar una barra de salud

### Puntuación, vidas y salud

- **Establecer puntuación** - Cambiar la puntuación
- **Establecer vidas** - Cambiar el número de vidas
- **Establecer salud** - Cambiar el valor de salud
- **Comprobar puntuación** - Comprobar una condición sobre la puntuación
- **Comprobar vidas** - Comprobar una condición sobre las vidas
- **Comprobar salud** - Comprobar una condición sobre la salud

### Acciones de sala

- **Sala siguiente** - Ir a la sala siguiente
- **Sala anterior** - Ir a la sala anterior
- **Reiniciar sala** - Reiniciar la sala actual
- **Ir a la sala** - Ir a una sala concreta

### Acciones de sonido

- **Reproducir sonido** - Reproducir un efecto de sonido
- **Detener sonido** - Detener un sonido que suena
- **Reproducir música** - Reproducir música de fondo
- **Detener música** - Detener la música de fondo

### Acciones de variables

- **Establecer variable** - Asignar un valor a una variable
- **Comprobar variable** - Comprobar una condición sobre una variable

---

## Programación visual con Blockly

En lugar de la lista de acciones, puedes pasar a la pestaña **Blockly** para programar visualmente:

1. Abre un objeto
2. Haz clic en la pestaña **Blockly**
3. Arrastra bloques desde la caja de herramientas para crear la lógica
4. Los bloques encajan entre sí y forman programas completos

Consulta [[Programacion_Visual_es]] para más detalles.

---

## Consejos y buenas prácticas

### Organización
- Da a los objetos nombres descriptivos
- Agrupa los objetos relacionados con prefijos parecidos
- Usa el evento Creación solo para inicializar

### Rendimiento
- Evita cálculos pesados en el evento Paso
- Usa alarmas en lugar de contar pasos a mano
- Destruye las instancias que salen de la sala

### Depuración
- Usa la acción **Mostrar mensaje** para ver valores
- Revisa la salida de la consola en busca de errores
- Prueba a menudo mientras construyes

---

## Ejemplo: IA de enemigo sencilla

```
Evento Creación:
  - Establecer alarma[0] = 60 (1 segundo a 60 FPS)
  - Establecer dirección = random(360)
  - Establecer velocidad = 2

Evento Alarma[0]:
  - Establecer dirección = random(360)
  - Establecer alarma[0] = 60

Colisión con obj_player:
  - Establecer vidas relativo = -1
  - Destruir instancia
```

---

## Próximos pasos

- [[Editor_Salas_es]] - Coloca objetos en tus niveles de juego
- [[Eventos_y_Acciones_es]] - Referencia completa de todos los eventos y acciones
- [[Programacion_Visual_es]] - Aprende la programación por bloques con Blockly
