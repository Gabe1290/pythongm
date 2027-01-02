# Editor web

*[Inicio](Home_es) | [Empezar](Empezar_es) | [Exportar juegos](Exportar_Juegos_es)*

---

El **editor web de PyGameMaker** es un PyGameMaker más sencillo que funciona por completo en un navegador web: no hay
nada que instalar y funciona en un Chromebook del colegio. Está pensado para los niveles **Junior** y **Principiante**:
objetos con bloques, salas, sprites y fondos que dibujas o importas, sonidos y las cuatro primeras lecciones.
Los proyectos pasan libremente entre el editor web y el PyGameMaker de escritorio.

## Abrirlo

El editor web está en línea en **[gabe1290.github.io/pythongm](https://gabe1290.github.io/pythongm/)**. Si tu profesor o profesora te da otra dirección (una copia propia de la escuela), usa esa. El profesorado que quiera poner el editor en línea, en un sitio
del colegio o en una memoria USB, encontrará los detalles en
[docs/WEB_HOSTING.md](https://github.com/Gabe1290/pythongm/blob/main/docs/WEB_HOSTING.md).

El editor no se abre con un doble clic en su archivo `index.html`; tiene que venir de una dirección web.

## La disposición

El editor está organizado como el PyGameMaker de escritorio:

- **la barra de herramientas** arriba: pequeñas imágenes, cada una con su nombre cuando dejas el ratón encima, y un ☰
  **Menú** a la derecha del todo para el idioma y el tema;
- **la lista de tu proyecto** a la izquierda: Sprites, Sonidos, Fondos, Objetos, Salas, Scripts y Fuentes, con una casilla de filtro,
  un **+** para crear un sprite, un fondo, un objeto, una sala, un script o una fuente, y un menú con el clic derecho o una pulsación larga;
- **los editores** en el centro, una **pestaña** por cada sprite, fondo, objeto o sala abierto, tras una pestaña **Bienvenido**;
- **Propiedades** a la derecha: el nombre, el tipo y la vista previa del recurso seleccionado, *Renombrar* y *Eliminar*
  (y, mientras una sala está abierta, su tamaño, su color de fondo y su imagen de fondo);
- **Tutoriales** a la derecha del todo cuando están abiertos, y una barra de estado abajo.

Los paneles se redimensionan arrastrando las líneas que los separan. En una pantalla estrecha (una tableta, por
debajo de unos 1100 píxeles de ancho) la lista y el panel Propiedades se pliegan y se abren sobre el editor con dos
botones más en la barra de herramientas.

## En un teléfono o una tableta

En un teléfono el editor se reorganiza para que cada pantalla quepa:

- la barra de herramientas conserva la lista del proyecto, *Guardar proyecto*, *Probar juego*, Propiedades y ☰ **Menú**; *Nuevo proyecto*, *Abrir proyecto*, *Exportar como HTML5…*, *Importar imágenes o sonidos* y *Tutoriales* pasan al menú;
- en un objeto, Sprite, Padre y las casillas se pliegan detrás de un botón **Propiedades ▸**, para dejar la pantalla a los bloques;
- una lección cubre el editor: **Volver al editor** la guarda, y **📖 Mostrar la lección** abajo la trae de vuelta en la misma página;
- en los editores de dibujo las herramientas y los colores son franjas encima del dibujo (una columna al lado cuando el teléfono está en horizontal); los demás ajustes y los fotogramas están detrás de **Más ▸**;
- en una sala un dedo coloca objetos; activa **✋ Desplazar** para moverte por la sala con un dedo, o usa dos dedos.

Una tableta conserva la disposición del ordenador, con botones más grandes. Construir un juego entero es más cómodo en una tableta o un ordenador; un teléfono sirve para cambios pequeños, las lecciones y para jugar.

## Lo que puedes hacer

| | |
|---|---|
| **Nuevo proyecto** | Empieza un proyecto vacío (ya contiene una sala). |
| **Abrir proyecto** | Abre un proyecto guardado como `.zip`, por el editor web o por el PyGameMaker de escritorio. También puedes arrastrar el `.zip` a la página. |
| **Importar imágenes o sonidos** | Añade imágenes PNG, JPG, GIF, BMP o WEBP y sonidos WAV, OGG, MP3 o M4A (o arrástralos a la página). Una imagen se convierte en un sprite (para un fondo, usa *Importar una imagen* en el **+** junto a Fondos); un sonido se convierte en un sonido. |
| **Objetos** | Un clic en su nombre (o *Editar* en su menú) abre un objeto con dos pestañas: **Bloques** (los mismos bloques Blockly que en el escritorio) y **Lista** (eventos y acciones como lista, con sus ajustes). Encima, elige el sprite del objeto y su *Padre* (un objeto del que hereda eventos y colisiones), y marca *Visible*, *Sólido* o *Persistente*. |
| **Salas** | Un clic abre la sala: elige un objeto y haz clic para colocarlo, arrastra para moverlo, usa la goma o el botón derecho del ratón para quitarlo. La cuadrícula y el ajuste están encima de la sala; el tamaño, el color de fondo y la imagen de fondo (repetida o estirada), en Propiedades. *Deshacer* y *Rehacer* funcionan aquí. |
| **Sprites** | *Dibujar un sprite nuevo* (el **+** junto a Sprites), o haz clic en uno para abrirlo. Dibuja con lápiz, goma, cuentagotas, relleno, línea, rectángulo, elipse y selección, en cualquier color, también semitransparente; añade, copia, mueve y reproduce fotogramas de animación; ajusta la velocidad, el origen y la colisión precisa; cambia el tamaño; deshaz y rehaz. |
| **Fondos** | *Dibujar un fondo nuevo* (640 x 480) o importa uno, con las mismas herramientas. Ajusta *Repetir horizontalmente* y *Repetir verticalmente*, comprueba los bordes con *Repetido 3 x 3* y define una cuadrícula de tileset. |
| **Scripts** | El **+** junto a Scripts crea un script; un clic abre su código Python, como en el editor de scripts de escritorio (Tab sangra; Esc y luego Tab sale del cuadro). *Ejecutar script* lo ejecuta, con `argument0` a `argument4`; al renombrar un script también se renombra en *Ejecutar script*. |
| **Fuentes** | El **+** junto a Fuentes crea una fuente; un clic abre una: *Familia de fuente*, *Tamaño* (de 4 a 200), *Negrita* y *Cursiva*, con una línea de muestra. Una fuente nombra una instalada en el ordenador, como en el editor de fuentes del escritorio; al cambiarle el nombre también cambia en *Establecer fuente de dibujo*. |
| **▶ Probar juego** | Ejecuta el juego en el centro de la página, con tus últimos cambios, incluso los no guardados (F5 dentro de un editor hace lo mismo). *Detener* lo termina. |
| **Exportar como HTML5…** | Descarga el juego como un solo archivo `.html`: cualquiera puede abrirlo en un navegador para jugar, sin PyGameMaker. Es el mismo archivo que crea la exportación HTML5 del escritorio. |
| **Tutoriales** | Los cuatro primeros tutoriales, junto al editor, con un botón *Añadir las imágenes de esta lección*. En inglés, francés, alemán, español, italiano, polaco, portugués, ruso y esloveno están escritos para el propio editor web: cada paso nombra sus botones y los cajones de bloques. En los demás idiomas las lecciones son las del escritorio, con una nota que explica cómo se hacen aquí sus pasos. |
| **Idioma** | En el menú ☰: English, Français, Deutsch, Español, Italiano, Polski, Português, Русский, Slovenščina, Українська. |
| **Tema** | En el menú ☰: *Predeterminado*, *Claro* u *Oscuro*, los tres del escritorio. Mientras no elijas uno, el editor sigue el ajuste claro u oscuro del ordenador; la elección se guarda en este navegador. |

## Guardar tu trabajo

- **El editor guarda un borrador en este navegador** mientras trabajas (*Guardado automático: activado*). Si la página
  se cierra por accidente, la próxima vez ofrece **recuperar** el borrador.
- **El borrador se queda en este navegador, en este ordenador, en esta dirección.** Para conservar tu trabajo,
  llevártelo a casa o abrirlo en el PyGameMaker de escritorio, usa **Guardar proyecto** y conserva el archivo.
- Si el editor dice *El guardado automático no está disponible aquí* (navegación privada, algunos ajustes del
  colegio), guarda un `.zip` a menudo.
- Abrir otro proyecto mientras el abierto tiene cambios sin guardar pregunta antes.

## Usarlo sin Internet

Después de abrir el editor una vez con conexión, también se abre y funciona **sin Internet** en la misma dirección:
las lecciones, todos los idiomas, **▶ Probar juego** y **Exportar como HTML5…**.

- Mientras no hay red, aparece la marca **Sin conexión** en la barra de herramientas. El ☰ **Menú** dice *Disponible
  sin conexión* cuando el editor está listo; hasta entonces dice *Aún no está listo sin conexión*.
- **Guardarlo en este dispositivo**, en el menú ☰, pide al navegador que no borre el editor ni tu borrador cuando el
  disco esté lleno. Guardar un `.zip` sigue siendo la forma segura de conservar tu trabajo.
- **Los juegos que usan Python** (los ejemplos match-3, y los que tienen un script, como *treasure*) necesitan un paso más: en el menú ☰ elige, con conexión,
  *Hacer que los juegos Python funcionen sin conexión* (unos 14 MB). El menú dice entonces
  *Los juegos Python funcionan sin conexión en este dispositivo.*, y los juegos que exportes llevan Python dentro.
- Cuando se publica una nueva versión del editor, un aviso dice *Hay una nueva versión del editor lista.* Pulsa
  **Recargar** cuando te venga bien: tu proyecto y su pestaña abierta vuelven tal como estaban.
- Dentro de una página de otro sitio (el editor incrustado en Google Sites, por ejemplo), solo funciona en línea.

## Instalarlo

En un Chromebook, o en Chrome o Edge en un ordenador, el editor se puede instalar como aplicación: usa el icono de
instalación a la derecha de la barra de direcciones, o *Instalar* en el menú ⋮ del navegador. Después se abre en su
propia ventana desde un icono de la barra, comparte tu borrador con la página y funciona sin Internet como ella.
En un iPad: Compartir → *Añadir a pantalla de inicio*.

## Pasar del editor web al escritorio

Un `.zip` guardado por el editor web se abre sin cambios en el PyGameMaker de escritorio, y un proyecto del escritorio
guardado como `.zip` se abre en el editor web. El editor web rechaza un proyecto creado por un PyGameMaker más nuevo
de los que conoce, en lugar de arriesgarse a dañarlo.

Algunos proyectos usan cosas que el editor web aún no tiene. Se abren, se juegan y se vuelven a guardar igualmente, pero:
- las **extensiones** (vista 3D, micro:bit, Thymio, juegos en red…) no están disponibles;
- un objeto cuyos bloques el editor web no puede mostrar del todo se abre **bloqueado** en la pestaña *Bloques*, con
  un mensaje que dice qué se perdería. Su pestaña *Lista* sigue funcionando.

## El estilo web en el escritorio

PyGameMaker de escritorio puede verse y funcionar como el editor web, así una clase puede usar los dos con las mismas lecciones.
En *Herramientas → Preferencias… → Apariencia*, pon **Diseño:** en **Estilo web** y reinicia PyGameMaker. Entonces:
- la barra de herramientas tiene los botones del editor web en el mismo orden, y los menús están en el menú **☰**, en su extremo derecho;
- cada categoría del árbol de recursos tiene un **+** y muestra cuántos recursos contiene, y un solo clic abre un recurso;
- el panel de propiedades tiene **Renombrar** y **Eliminar**;
- un objeto se abre en su pestaña **Bloques**, con **Lista** al lado y sus ajustes en una fila encima.

**Clásico**, la opción por defecto, deja el escritorio como siempre ha sido.

![PyGameMaker de escritorio con el diseño Estilo web y un objeto abierto en su pestaña Bloques](images/desktop-web-style.png)

**Vista previa en una tableta o un teléfono.** En el estilo web, **☰ → Vista previa en** muestra la ventana con el tamaño de una tableta o de un teléfono, para que el docente pueda mostrar en el proyector lo que los alumnos verán en el editor web en sus propios dispositivos. **Tableta** y **Teléfono** organizan la ventana como el editor web: el árbol de recursos y el panel Propiedades se deslizan desde los lados, un teléfono conserva una sola fila de botones (los demás pasan a la parte superior del menú **☰**), los ajustes de un objeto se pliegan tras **Propiedades ▸** y una lección cubre el editor (**Volver al editor**, **📖 Mostrar la lección**). **Teléfono en horizontal** lo gira. En un teléfono, **Probar juego** ejecuta el juego del editor web, con sus flechas en pantalla. Los editores de salas, sprites, fondos, sonidos, fuentes y scripts conservan el diseño del escritorio y se desplazan. **Ordenador** devuelve la ventana habitual. Es una vista previa, no un teléfono: compruebe la sensación en uno de verdad.

## Lo que (todavía) no hace

- Editar sonidos: importa sonidos hechos en otro lugar.
- Colocar tiles en una sala, o más de un fondo en ella (los que ya hay se muestran).
- Los juegos de ejemplo no aparecen en el editor; abre en su lugar el `.zip` de un ejemplo.
- Las lecciones a partir de la 5 y las funciones de los niveles superiores.

## Conviene saber

- **Probar juego** en el editor web usa el mismo motor de juego que la exportación HTML5, no el del escritorio. Un
  juego puede comportarse de forma algo distinta que con *Probar juego* en el PyGameMaker de escritorio.
- Los juegos que ejecutan código Python (la acción *Ejecutar código*, que usan los ejemplos match-3, o *Ejecutar script*, que usa *treasure*) necesitan acceso
  a Internet al arrancar, salvo que este dispositivo haya hecho *Hacer que los juegos Python funcionen sin conexión* (ver arriba).
- Nada de lo que haces se envía a ninguna parte: tus proyectos se quedan en tu navegador y en los archivos que guardas.
