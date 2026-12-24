# Vista 3D (rendering in prima persona con raycast)

*[Home](Home_it) | [Riferimento completo delle azioni](Full-Action-Reference_it) | [Estensioni](Extensions_it)*

---

PyGameMaker può renderizzare una stanza come **vista 3D in prima persona in stile
Doom/Wolfenstein** invece della consueta vista dall'alto — muri come strisce
verticali, un pavimento e un soffitto colorati o texturizzati, un cielo panoramico
opzionale e sprite "billboard" per oggetti da raccogliere e mostri. La *logica* del
gioco (movimento, collisioni, eventi) non cambia; cambia solo **come** viene
disegnata la stanza.

Questa funzione è fornita dall'**estensione 2.5D Raycast** integrata (la funzione
[Vista 3D](Extensions_it)), attivata per impostazione predefinita. Si esporta verso
tutti e tre i target — computer, HTML5 e Kivy/Android — così un gioco in prima
persona funziona allo stesso modo ovunque.

Gli esempi inclusi **`raycast_1`–`raycast_4`** sono giochi completi e giocabili (un
labirinto semplice, un gioco a due livelli con oggetti da raccogliere e un mostro,
una variante con salute e kit medici e una dimostrazione di barra di stato in stile
DOOM).

---

## Come funziona

- Una stanza diventa in prima persona quando un oggetto esegue l'azione **Abilita
  vista Raycast** (di solito nel suo evento **Creazione**). Quell'oggetto è la **camera** per
  impostazione predefinita — la sua posizione è il punto di vista e il suo
  `facing_angle` (angolo di sguardo) è la direzione dello sguardo.
- **I muri sono le tue istanze solide.** Il renderer ricava sottili *bordi* di muro
  da ogni oggetto solido nella stanza, su una griglia la cui dimensione è il
  parametro `cell_size` dell'azione (32 per impostazione predefinita — la dimensione
  usata da tutti gli esempi `maze_*`/`raycast_*`). Un oggetto solido con sprite di
  muro texturizza il muro; altrimenti si usa un colore `wall_color` uniforme.
- **La camera ruota** cambiando `facing_angle` (vedi **Imposta angolo di sguardo**)
  e si muove con le consuete azioni di movimento (ad es. `set_direction_speed` con
  `direction = "facing_angle"` per camminare in avanti).
- **Le istanze non solide con sprite** (obiettivi, oggetti, mostri) si disegnano come
  **billboard** rivolti verso la camera, correttamente occlusi dai muri.

---

## Le azioni (categoria **Vista 3D**)

| Azione | Cosa fa |
|--------|---------|
| **Abilita vista Raycast** (`enable_raycast_view`) | Passa la stanza attuale alla vista in prima persona (o la riporta indietro) e configura la telecamera: `camera_object`, `fov`, `render_distance`, `cell_size`, colori e texture di muri/pavimento/soffitto, una `sky_texture` facoltativa, `viewport_height` (una cornice per la barra DOOM), `wall_height` (altezza di muri e soffitto in celle, 1,5 per impostazione predefinita) e `max_step` (il gradino più alto che si può salire, in pixel, 12 per impostazione predefinita). |
| **Imposta angolo di sguardo** (`set_facing_angle`) | Ruota la telecamera. Angolo in gradi di GameMaker (0 = destra, 90 = su); `relative` lo aggiunge all'angolo attuale. |
| **Disegna minimappa** (`draw_minimap`) | Disegna una minimappa dei muri della stanza con il nord in alto e un segno «sei qui». È un'azione di HUD — mettila in un evento **Disegno**. |
| **Imposta altezza del pavimento** (`set_floor_height`) | Trasforma questa istanza in un **gradino**: le celle della griglia coperte dal suo sprite diventano pavimento rialzato di quell'altezza (pixel). Mettila nell'evento **Creazione** di un oggetto non solido. Texture facoltative per la faccia superiore e i lati. Vedi *Scale e piattaforme* sotto. |
| **Imposta altezza del soffitto** (`set_ceiling_height`) | Abbassa il **soffitto** sopra le celle coperte dallo sprite di questa istanza (un'altezza in pixel dal suolo). Mettila nell'evento **Creazione** di un oggetto non solido. Texture facoltativa. Vedi *Soffitti bassi e salti senza transizione* sotto. |
| **Imposta texture del pavimento** (`set_floor_texture`) | Dà al **pavimento** sotto lo sprite di questa istanza una texture propria, a livello del suolo (un tappeto, una pozzanghera, una sala piastrellata). Mettila nell'evento **Creazione** di un oggetto non solido. Vedi *Texture del pavimento per zone* sotto. |
| **Vai in una stanza senza transizione** (`go_to_room_seamlessly`) | Cambia stanza senza dissolvenza e senza salto visibile: la telecamera arriva alla stessa distanza da un oggetto segnaposto messo in entrambe le stanze, mantenendo direzione, velocità, tasti tenuti premuti e altezza della vista. Vedi *Soffitti bassi e salti senza transizione* sotto. |
| **Imposta rotazione sprite** (`set_billboard_rotation`) | Dà a un cartellone più immagini secondo l'angolo di vista, così mostra i suoi lati quando gli giri intorno. |
| **Disegna HUD DOOM** (`draw_doom_hud`) | Disegna una barra di stato in basso in stile DOOM: barra della salute + numero, una faccia che reagisce alla salute, punteggio, vite e un contatore dell'obiettivo. Si abbina a `viewport_height` di `enable_raycast_view`. |

Vedi il [Riferimento completo delle azioni](Full-Action-Reference-3D-View-Actions_it) per
tutti i parametri.

---

## Un controller minimo in prima persona

Nell'oggetto del giocatore:

- **Creazione:** `Abilita vista Raycast` (lascia `camera_object` vuoto così che il
  giocatore *sia* la telecamera).
- **Tastiera Sinistra / Destra:** `Imposta angolo di sguardo` con `relative` attivo
  (per esempio ±3°).
- **Tastiera Su:** `Imposta direzione e velocità` con `direction = facing_angle` e
  una velocità piccola per camminare in avanti.

Costruisci la stanza con oggetti-muro solidi su una griglia di 32 pixel, proprio come
gli esempi `maze_*` — il raycaster trasforma quei muri nei corridoi 3D.

---

## Scale e piattaforme

Un **gradino** è un oggetto qualsiasi *non solido*, con **Imposta altezza del
pavimento** nel suo evento **Creazione** (`height` in pixel). Ogni cella della
griglia coperta dal suo sprite diventa pavimento rialzato; metti i gradini sulla
griglia come i muri — un oggetto per altezza è il modo più semplice (`obj_step_8`,
`obj_step_16`, …).

- **Salire:** tutto ciò che si muove (il giocatore, i mostri) può salire un gradino
  alto al massimo **Gradino massimo** pixel (in Abilita vista Raycast, 12 per
  impostazione predefinita); un gradino più alto lo ferma come un muro, e scivola
  lungo di esso. **Scendere** è sempre permesso. La vista sale e scende dolcemente.
- **Spazio sopra la testa:** aumenta **Altezza dei muri** (per esempio `3`) — con il
  valore predefinito 1,5 c'è posto solo per 20 px di pavimento sotto il soffitto (i
  pavimenti più alti vengono limitati).
- **Due variabili su ogni istanza che si muove:** `raycast_step_blocked` (1 in un
  fotogramma in cui un gradino era troppo alto — un gradino rifiutato non genera
  nessun evento, quindi un mostro può controllarlo con *Verifica variabile* in **Fine
  dello step** per tornare indietro) e `raycast_floor_z` (l'altezza del pavimento
  sotto di essa).
- Oggetti e mostri stanno sul pavimento della loro cella, e i gradini nascondono ciò
  che c'è dietro. La minimappa ombreggia le celle rialzate secondo l'altezza.

L'esempio **raycast_5** (*2.5 D — Livello 5*) è un piccolo livello costruito intorno
alle scale. Le scale funzionano nelle esportazioni desktop, HTML5 e Kivy
(Android/iOS).

---

## Texture del pavimento per zone

**Texture del pavimento** in Abilita vista Raycast copre tutto il pavimento. Per dare
a una parte un aspetto diverso **a livello del suolo**, crea un oggetto *non solido*
con **Imposta texture del pavimento** nel suo evento **Creazione** (`texture`: uno
sprite). Ogni cella coperta dal suo sprite usa invece quello sprite — metti questi
oggetti sulla griglia come i muri. Dove due si sovrappongono, vince quello messo
dopo. Sono piatti: ci si cammina sopra, non nascondono niente e non vengono mai
disegnati come sprite.

Una cella rialzata (un gradino) mantiene la propria **Texture superiore** (vuota = la
texture del pavimento della stanza), non la zona sotto di essa. Funziona nelle
esportazioni desktop, HTML5 e Kivy (Android/iOS).

---

## Soffitti bassi e salti senza transizione

La vista 2.5D non può mettere un pavimento sopra un altro, quindi due trucchi dei
giochi dell'epoca di Doom nascondono il limite.

**Un soffitto basso.** **Imposta altezza del soffitto** (`height` in pixel dal suolo,
una texture facoltativa) nell'evento **Creazione** di un oggetto non solido abbassa il
soffitto sopra ogni cella coperta dal suo sprite: un tunnel, una nicchia, un varco.
Dove comincia un soffitto più basso si vede un **architrave** (la texture del muro che
pende), e i cartelloni dietro di esso perdono le righe superiori. Un soffitto non è mai
più basso del pavimento della cella più l'occhio più 4 px, quindi in ogni cella si può
stare in piedi; la vista si abbassa per entrarci quando cammini in un tunnel basso.
Ogni istanza che si muove legge `raycast_ceiling_z` (il soffitto sopra di essa) accanto
a `raycast_floor_z`.

**Un salto senza transizione.** **Vai in una stanza senza transizione** prende una
`room` e un oggetto `marker`. Metti un'istanza del segnaposto in **ogni** stanza, nello
stesso punto della geometria che le due stanze condividono. La telecamera arriva
nell'altra stanza alla stessa distanza dal segnaposto, guardando nella stessa
direzione, alla stessa velocità, con gli stessi tasti tenuti premuti e la stessa
altezza della vista; non viene disegnato nessun fotogramma all'inizio proprio della
nuova stanza, e non c'è dissolvenza né pausa. Due stanze costruite per combaciare
intorno a un incrocio sembrano allora un solo luogo — «sotto la piattaforma» può essere
una seconda stanza. Attivala da una collisione con un oggetto varco invisibile, e tieni
ogni varco lontano dal punto in cui l'*altra* stanza ti fa arrivare. Se manca la stanza
o un segnaposto, l'azione diventa un normale cambio di stanza.

L'esempio **raycast_6** (*2.5 D — Livello 6*) usa entrambi. I soffitti bassi e il
salto senza transizione funzionano nelle esportazioni desktop, HTML5 e Kivy
(Android/iOS).

---

## Note e limiti

- Le azioni di HUD (`draw_minimap`, `draw_doom_hud` e le solite
  `draw_score` / `draw_lives` / `draw_text`) vengono disegnate **sopra** l'immagine in
  prima persona, in coordinate dello schermo.
- Muri e gradini vengono ricostruiti a ogni fotogramma, quindi un muro o un gradino
  creato o distrutto durante il gioco (una porta, un ponte) compare subito.
- C'è una sola altezza del soffitto per stanza (Altezza dei muri), non si può guardare
  in alto o in basso, non si salta e non ci sono pendenze — costruisci le rampe con
  piccoli gradini.
- Se l'estensione 2.5D Raycast è **disattivata**, una stanza che abilita la vista viene
  semplicemente disegnata dall'alto e l'IDE ti avvisa al caricamento — vedi
  [Estensioni](Extensions_it).

---

## Vedi anche

- [Estensioni](Extensions_it) — come viene fornita la Vista 3D e come disattivarla
- [Riferimento completo delle azioni](Full-Action-Reference-3D-View-Actions_it) — tutte le azioni della Vista 3D in dettaglio
- [Editor delle stanze](Editor_Stanze_it) — posizionare gli oggetti-muro da cui è costruita la vista

## Tutorial

Il pannello dei tutorial dell'IDE ha una serie 2.5D di quattro lezioni: Primi passi, Texture/cielo/pavimento, Obiettivi/gemme/mostri e HUD/minimappa (lezioni 11–14). Sono nascoste nell'edizione per principianti.
