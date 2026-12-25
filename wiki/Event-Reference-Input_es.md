# Eventos de Entrada

*[Inicio](Home_es) | [Referencia de Eventos](Event-Reference_es) | [Referencia completa de acciones](Full-Action-Reference_es)*

### Teclado (Continuo)
| Propiedad | Valor |
|-----------|-------|
| **Nombre** | `keyboard` |
| **Icono** | ⌨️ |
| **Categoría** | Entrada |
| **Preset** | Principiante |

**Descripción:** Se dispara continuamente mientras una tecla está presionada.

**Ideal para:** Movimiento suave y continuo

**Teclas Soportadas:**
- Teclas de flecha (arriba, abajo, izquierda, derecha)
- Letras (A-Z)
- Números (0-9)
- Espacio, Enter, Escape
- Teclas de función (F1-F12)
- Teclas modificadoras (Shift, Ctrl, Alt)

---

### Pulsación de Teclado
| Propiedad | Valor |
|-----------|-------|
| **Nombre** | `keyboard_press` |
| **Icono** | 🔘 |
| **Categoría** | Entrada |
| **Preset** | Intermedio |

**Descripción:** Se dispara una vez cuando una tecla se presiona por primera vez.

**Ideal para:** Acciones únicas (saltar, disparar, seleccionar en menú)

**Diferencia con Teclado:** Solo se dispara una vez por pulsación, no mientras se mantiene.

---

### Liberación de Teclado
| Propiedad | Valor |
|-----------|-------|
| **Nombre** | `keyboard_release` |
| **Icono** | ⬆️ |
| **Categoría** | Entrada |
| **Preset** | Completo (Edición Desarrollo) |

**Descripción:** Se dispara una vez cuando una tecla se suelta.

**Usos comunes:**
- Detener movimiento cuando se suelta la tecla
- Terminar ataques cargados
- Alternar estados

---

### Teclado (Ninguna tecla)
| Propiedad | Valor |
|-----------|-------|
| **Nombre** | `keyboard_no_key` |
| **Icono** | ⌨️ |
| **Categoría** | Entrada |
| **Preset** | Principiante |

**Descripción:** Se dispara en cada fotograma mientras **no** se mantiene ninguna tecla.

**Cuándo se dispara:** En cada fotograma en que el teclado está inactivo, *antes* del evento Step.

**Usos comunes:**
- Detener el movimiento cuando el jugador suelta todas las teclas (juegos de cuadrícula/laberintos)
- Animaciones en reposo

---

### Ratón
| Propiedad | Valor |
|-----------|-------|
| **Nombre** | `mouse` |
| **Icono** | 🖱️ |
| **Categoría** | Entrada |
| **Preset** | Completo (Edición Desarrollo) |

**Descripción:** Eventos de botón de ratón y movimiento.

**Tipos de Eventos:**

| Tipo | Descripción |
|------|-------------|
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

---

## Otras Categorías de Eventos

- [Eventos de Objeto](Event-Reference-Object_es) - Create, Step, Destroy
- [Eventos de Colisión](Event-Reference-Collision_es) - Colisiones de objetos
- [Eventos de Tiempo](Event-Reference-Timing_es) - Alarmas, Variantes de Step
- [Eventos de Dibujo](Event-Reference-Drawing_es) - Renderizado personalizado
- [Eventos de Sala](Event-Reference-Room_es) - Transiciones de sala
- [Eventos de Juego](Event-Reference-Game_es) - Inicio/Fin del juego
- [Otros Eventos](Event-Reference-Other_es) - Límites, Vidas, Salud

[← Volver a Referencia de Eventos](Event-Reference_es)
