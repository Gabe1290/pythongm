# Editor de Salas

> [English](Room-Editor) | [Français](Editeur_Salles_fr) | [Deutsch](Raum_Editor_de) | [Italiano](Editor_Stanze_it) | [Español](Editor_Salas_es) | [Português](Editor_Salas_pt) | [Slovenščina](Urejevalnik_Sob_sl) | [Українська](Redaktor_Kimnat_uk) | [Русский](Redaktor_Komnat_ru)

---

[Volver al Inicio](Home_es)

Las salas son los niveles, pantallas o escenas de tu juego. El Editor
de Salas te permite diseñar estos espacios colocando objetos y
configurando fondos.

---

## Abrir el Editor de Salas

1. Haz doble clic en una sala existente en el árbol de recursos, o
2. Clic derecho en **Rooms** > **Create Room**

![El Editor de Salas: una paleta de objetos a la izquierda para elegir
qué colocar, el área de la sala en el centro con un nivel de
plataformas poblado (herramientas de cuadrícula, ajuste y selección en
la barra de herramientas superior), y propiedades de sala/instancia más
una vista previa en miniatura a la derecha](images/room-editor.png)

---

## Propiedades de la sala

### Propiedades básicas

Selecciona la sala (o haz clic en una parte vacía) para ver sus propiedades en el panel **Propiedades**:

| Propiedad | Descripción |
|-----------|-------------|
| **Nombre** | Identificador único (p. ej., `room_nivel1`); cámbialo en el árbol de recursos |
| **Ancho** | Ancho de la sala en píxeles |
| **Alto** | Alto de la sala en píxeles |
| **Color de fondo** | El color que queda detrás de todo |
| **Fondos** | **Configurar...** abre las capas de fondo (ver abajo) |
| **Activar vistas** | Activa la cámara; **Configurar...** abre las vistas (ver abajo) |
| **Instancias** | Cuántas instancias contiene la sala |

Dos ajustes no están en este panel: la **velocidad del juego** es la misma para todas las salas
(60 pasos por segundo, salvo que el proyecto diga otra cosa) y se cambia durante el juego con la
acción **Establecer velocidad de la sala**; para que una sala conserve su estado al salir de
ella, usa la acción **Establecer persistencia de la sala**.

### Convención de nombres

Usa el prefijo `room_` para las salas:
- `room_menu`
- `room_nivel1`
- `room_fin_juego`
- `room_creditos`

---

## Interfaz del editor de salas

### Barra de herramientas
- **Guardar** - Guardar la sala (Ctrl+S)
- **Deshacer** / **Rehacer** - Deshacer o rehacer el último cambio (Ctrl+Z / Ctrl+Y)
- **Copiar**, **Cortar**, **Pegar**, **Duplicar** - Actúan sobre las instancias seleccionadas (Ctrl+C / X / V / D)
- **Cuadrícula** - Mostrar u ocultar la cuadrícula
- **Ajuste** - Ajustar a la cuadrícula las instancias que colocas o mueves
- **Desplazar todo** - Mover todas las instancias un desplazamiento X/Y
- **Borrar todo** - Quitar todas las instancias de la sala
- **Paleta de mosaicos...** - Pintar mosaicos a partir de un conjunto de mosaicos (**+** abre otra paleta)
- **Separar** - Abrir el editor en su propia ventana

### Paneles
- **Objetos** (izquierda) - Los objetos que puedes colocar; haz clic en uno y luego en la sala
- **Sala** (centro) - La propia sala, donde colocas, seleccionas y mueves instancias
- **Propiedades** (derecha) - Las propiedades de la sala o de la instancia seleccionada

---

## Colocar objetos

### Añadir instancias

1. Selecciona un objeto en el panel **Objetos**
2. Haz clic en la sala para colocar una instancia
3. Haz clic y arrastra para pintar varias instancias seguidas

### Seleccionar instancias

- Haz clic en una instancia para seleccionarla (volver a hacer clic sobre un montón de instancias elige la siguiente de debajo)
- Mantén **Mayús** y haz clic para añadir una instancia a la selección o quitarla
- Arrastra un rectángulo sobre una parte vacía de la sala para seleccionar todas las instancias que contiene

### Mover instancias

- Arrastra con el ratón las instancias seleccionadas
- Con **Ajuste** activado, quedan sobre la cuadrícula
- **Desplazar todo** mueve de una vez todas las instancias de la sala

### Eliminar instancias

- Selecciona instancias y pulsa **Supr**, o
- Haz clic derecho sobre una instancia para borrarla (arrastrar con el botón derecho borra todas las que recorres)
- **Borrar todo** las quita todas

---

## Configuración de la cuadrícula

La cuadrícula mide 32 x 32 píxeles:

1. Haz clic en **Cuadrícula** en la barra de herramientas para mostrarla
2. Haz clic en **Ajuste** para que las instancias que colocas o mueves se alineen con ella

---

## Fondos

### Establecer un fondo

1. En las **Propiedades** de la sala, haz clic en **Configurar...** junto a **Fondos**
2. Elige una capa (**Fondo 0** a **Fondo 7**) y una **Imagen**
3. Ajusta las opciones de visualización

### Opciones de fondo

| Opción | Descripción |
|--------|-------------|
| **Visible** | Mostrar u ocultar la capa |
| **Primer plano** | Dibujar delante de los objetos |
| **Imagen** | El recurso de fondo que se muestra |
| **Estirar** | Estirar para llenar la sala |
| **Mosaico H** | Repetir horizontalmente |
| **Mosaico V** | Repetir verticalmente |
| **Velocidad H** | Velocidad de desplazamiento horizontal (paralaje) |
| **Velocidad V** | Velocidad de desplazamiento vertical (paralaje) |

### Capas de fondo

Una sala admite hasta **8 capas de fondo**, cada una con su propia velocidad de
desplazamiento para efectos de paralaje. Ejemplo:
- Capa 0: cielo (lo más lejano)
- Capa 1: montañas (desplazamiento lento)
- Capa 2: árboles (desplazamiento medio)
- Capa 3: suelo (sin desplazamiento)

---

## Vistas (cámara)

Las vistas deciden qué parte de la sala se ve en pantalla. Se pueden configurar hasta
**8 vistas** (Vista 0 a Vista 7) por sala — la Vista 0 es visible por defecto; activa otras
vistas para pantalla dividida o imagen dentro de imagen.

### Activar vistas

1. Marca **Activar vistas** en las propiedades de la sala
2. Haz clic en **Configurar...** justo debajo y configura la Vista 0 (la vista principal)

### Propiedades de la vista

| Propiedad | Descripción |
|-----------|-------------|
| **Vista en la sala: X/Y** | Esquina superior izquierda de la vista en la sala |
| **Vista en la sala: ancho/alto** | Tamaño de la zona visible |
| **Puerto en pantalla: X/Y** | Posición en la pantalla |
| **Puerto en pantalla: ancho/alto** | Tamaño en la pantalla (puede estirarse) |
| **Seguir** | El objeto que sigue la vista |
| **Borde H / Borde V** | Zona muerta antes de que la cámara se mueva |
| **Velocidad H / Velocidad V** | Lo rápido que puede moverse la cámara (-1 = sin límite) |

### Seguir a un objeto

Para que la cámara siga al jugador:
1. Pon **Seguir** en `obj_jugador`
2. Ajusta **Borde H** y **Borde V** para un desplazamiento suave

---

## Orden de las salas

El orden de las salas en el árbol de recursos determina:
1. Qué sala se carga primero (la de arriba es la sala inicial)
2. El orden de las acciones **Sala siguiente** y **Sala anterior**

### Cambiar el orden de las salas

- Arrastra las salas en el árbol de recursos
- O haz clic derecho y elige **Mover arriba** / **Mover abajo**

---

## Propiedades de la instancia

Al seleccionar una instancia puedes cambiar:

| Propiedad | Descripción |
|-----------|-------------|
| **Posición (X, Y)** | Coordenadas exactas |
| **Escala** | Factor de tamaño |
| **Rotación** | Ángulo en grados |
| **Visible** | Si la instancia se dibuja |

---

## Consejos y buenas prácticas

### Organización
- Pon a las salas nombres claros según su función
- Deja el menú principal como primera sala
- Usa tamaños de sala coherentes dentro de un juego

### Rendimiento
- No pongas demasiadas instancias en una sola sala
- Usa mosaicos para la geometría fija del nivel
- Destruye las instancias fuera de la pantalla cuando sea posible

### Diseño de niveles
- Empieza con un trazado aproximado
- Prueba a menudo mientras construyes
- Deja espacio para que el jugador se mueva
- Piensa en la colocación de los enemigos y en la dificultad

---

## Ejemplo: trazado de un nivel de plataformas

```
room_nivel1 (640 x 480)

Instancias:
- obj_jugador en (64, 400)
- obj_suelo en (0, 448), (32, 448), (64, 448)... (fila completa)
- obj_plataforma en (200, 350)
- obj_plataforma en (350, 250)
- obj_moneda en (220, 320), (370, 220)
- obj_enemigo en (400, 416)
- obj_meta en (600, 400)

Fondo:
- bg_cielo (en mosaico, sin desplazamiento)
- bg_nubes (en mosaico horizontal, velocidad = 1)
```

---

## Próximos pasos

- [[Editor_Objetos_es]] - Crear objetos para colocar en las salas
- [[Eventos_y_Acciones_es]] - Dar interactividad a tus niveles
- [[Exportar_Juegos_es]] - Compartir tu juego terminado
