# Editor Stanze

> [English](Room-Editor) | [Français](Editeur_Salles_fr) | [Deutsch](Raum_Editor_de) | [Italiano](Editor_Stanze_it) | [Español](Editor_Salas_es) | [Português](Editor_Salas_pt) | [Slovenščina](Urejevalnik_Sob_sl) | [Українська](Redaktor_Kimnat_uk) | [Русский](Redaktor_Komnat_ru)

---

[Torna alla Home](Home_it)

Le stanze sono i livelli, le schermate o le scene del tuo gioco.
L'Editor Stanze ti permette di progettare questi spazi posizionando
oggetti e configurando gli sfondi.

---

## Aprire l'Editor Stanze

![L'Editor Stanze: una palette di oggetti a sinistra per scegliere cosa
posizionare, l'area della stanza al centro con un livello platform
popolato (strumenti griglia, snap e selezione nella barra degli strumenti
sopra), e le proprietà stanza/istanza più un'anteprima in miniatura a
destra](images/room-editor.png)

1. Fai doppio clic su una stanza esistente nell'albero delle risorse, oppure
2. Clic destro su **Rooms** > **Create Room**

---

## Proprietà della stanza

### Proprietà di base

Seleziona la stanza (o fai clic su una sua parte vuota) per vederne le proprietà nel pannello **Proprietà**:

| Proprietà | Descrizione |
|-----------|-------------|
| **Nome** | Identificatore univoco (es. `room_livello1`); rinominala nell'albero delle risorse |
| **Larghezza** | Larghezza della stanza in pixel |
| **Altezza** | Altezza della stanza in pixel |
| **Colore di sfondo** | Il colore dietro a tutto il resto |
| **Sfondi** | **Configura...** apre i livelli di sfondo (vedi sotto) |
| **Attiva viste** | Accende la telecamera; **Configura...** apre le viste (vedi sotto) |
| **Istanze** | Quante istanze contiene la stanza |

Due impostazioni non sono in questo pannello: la **velocità di gioco** è la stessa per tutte le
stanze (60 passi al secondo, salvo diversa indicazione del progetto) e si cambia durante il gioco
con l'azione **Imposta velocità stanza**; perché una stanza conservi il suo stato quando la si
lascia, usa l'azione **Imposta persistenza stanza**.

### Convenzione dei nomi

Usa il prefisso `room_` per le stanze:
- `room_menu`
- `room_livello1`
- `room_game_over`
- `room_crediti`

---

## Interfaccia dell'editor di stanze

### Barra degli strumenti
- **Salva** - Salva la stanza (Ctrl+S)
- **Annulla** / **Ripeti** - Annulla o ripeti l'ultima modifica (Ctrl+Z / Ctrl+Y)
- **Copia**, **Taglia**, **Incolla**, **Duplica** - Agiscono sulle istanze selezionate (Ctrl+C / X / V / D)
- **Griglia** - Mostra o nasconde la griglia
- **Aggancia** - Allinea alla griglia le istanze che posizioni o sposti
- **Sposta tutto** - Sposta tutte le istanze di uno scostamento X/Y
- **Cancella tutto** - Rimuove tutte le istanze dalla stanza
- **Tavolozza piastrelle...** - Dipinge piastrelle da un set di piastrelle (**+** apre un'altra tavolozza)
- **Stacca** - Apre l'editor in una finestra a sé

### Pannelli
- **Oggetti** (a sinistra) - Gli oggetti che puoi posizionare; fai clic su uno, poi nella stanza
- **Stanza** (al centro) - La stanza stessa, dove posizioni, selezioni e sposti le istanze
- **Proprietà** (a destra) - Le proprietà della stanza o dell'istanza selezionata

---

## Posizionare gli oggetti

### Aggiungere istanze

1. Seleziona un oggetto nel pannello **Oggetti**
2. Fai clic nella stanza per posizionare un'istanza
3. Fai clic e trascina per dipingere più istanze di seguito

### Selezionare istanze

- Fai clic su un'istanza per selezionarla (un altro clic su una pila di istanze sceglie quella sotto)
- Tieni premuto **Maiusc** e fai clic per aggiungere un'istanza alla selezione o toglierla
- Trascina un rettangolo su una parte vuota della stanza per selezionare tutte le istanze al suo interno

### Spostare istanze

- Trascina con il mouse le istanze selezionate
- Con **Aggancia** attivo, si posano sulla griglia
- **Sposta tutto** sposta in un colpo tutte le istanze della stanza

### Eliminare istanze

- Seleziona le istanze e premi **Canc**, oppure
- Fai clic destro su un'istanza per cancellarla (trascinare con il tasto destro cancella tutte quelle su cui passi)
- **Cancella tutto** le rimuove tutte

---

## Impostazioni della griglia

La griglia è di 32 x 32 pixel:

1. Fai clic su **Griglia** nella barra degli strumenti per mostrarla
2. Fai clic su **Aggancia** perché le istanze posizionate o spostate si allineino a essa

---

## Sfondi

### Impostare uno sfondo

1. Nelle **Proprietà** della stanza, fai clic su **Configura...** accanto a **Sfondi**
2. Scegli un livello (da **Sfondo 0** a **Sfondo 7**) e un'**Immagine**
3. Regola le opzioni di visualizzazione

### Opzioni dello sfondo

| Opzione | Descrizione |
|---------|-------------|
| **Visibile** | Mostra o nasconde il livello |
| **Primo piano** | Disegna davanti agli oggetti |
| **Immagine** | La risorsa di sfondo da mostrare |
| **Adatta** | Estende l'immagine per riempire la stanza |
| **Affianca H** | Ripete in orizzontale |
| **Affianca V** | Ripete in verticale |
| **Velocità H** | Velocità di scorrimento orizzontale (parallasse) |
| **Velocità V** | Velocità di scorrimento verticale (parallasse) |

### Livelli di sfondo

Una stanza supporta fino a **8 livelli di sfondo**, ognuno con la propria velocità di
scorrimento per effetti di parallasse. Esempio:
- Livello 0: cielo (il più lontano)
- Livello 1: montagne (scorrimento lento)
- Livello 2: alberi (scorrimento medio)
- Livello 3: terreno (nessuno scorrimento)

---

## Viste (telecamera)

Le viste stabiliscono quale parte della stanza si vede sullo schermo. Si possono impostare fino a
**8 viste** (da Vista 0 a Vista 7) per stanza — la Vista 0 è visibile per impostazione
predefinita; attiva altre viste per lo schermo diviso o l'immagine nell'immagine.

### Attivare le viste

1. Spunta **Attiva viste** nelle proprietà della stanza
2. Fai clic su **Configura...** subito sotto e imposta la Vista 0 (la vista principale)

### Proprietà della vista

| Proprietà | Descrizione |
|-----------|-------------|
| **Vista nella stanza: X/Y** | Angolo in alto a sinistra della vista nella stanza |
| **Vista nella stanza: larghezza/altezza** | Dimensione dell'area visibile |
| **Porta sullo schermo: X/Y** | Posizione sullo schermo |
| **Porta sullo schermo: larghezza/altezza** | Dimensione sullo schermo (può stirare) |
| **Segui** | L'oggetto che la vista segue |
| **Bordo H / Bordo V** | Zona morta prima che la telecamera si muova |
| **Velocità H / Velocità V** | Quanto velocemente può muoversi la telecamera (-1 = senza limite) |

### Seguire un oggetto

Per far seguire il giocatore dalla telecamera:
1. Imposta **Segui** su `obj_giocatore`
2. Regola **Bordo H** e **Bordo V** per uno scorrimento morbido

---

## Ordine delle stanze

L'ordine delle stanze nell'albero delle risorse determina:
1. Quale stanza si carica per prima (quella in alto è la stanza iniziale)
2. L'ordine delle azioni **Stanza successiva** e **Stanza precedente**

### Cambiare l'ordine delle stanze

- Trascina le stanze nell'albero delle risorse
- Oppure fai clic destro e scegli **Sposta su** / **Sposta giù**

---

## Proprietà dell'istanza

Quando selezioni un'istanza puoi modificare:

| Proprietà | Descrizione |
|-----------|-------------|
| **Posizione (X, Y)** | Coordinate esatte |
| **Scala** | Fattore di dimensione |
| **Rotazione** | Angolo in gradi |
| **Visibile** | Se l'istanza viene disegnata |

---

## Consigli e buone pratiche

### Organizzazione
- Dai alle stanze nomi chiari secondo il loro scopo
- Tieni il menu principale come prima stanza
- Usa dimensioni di stanza coerenti all'interno di un gioco

### Prestazioni
- Non mettere troppe istanze in una sola stanza
- Usa le piastrelle per la geometria fissa del livello
- Distruggi le istanze fuori dallo schermo quando possibile

### Progettazione dei livelli
- Parti da una disposizione approssimativa
- Prova spesso mentre costruisci
- Lascia spazio ai movimenti del giocatore
- Pensa al posizionamento dei nemici e alla difficoltà

---

## Esempio: disposizione di un livello a piattaforme

```
room_livello1 (640 x 480)

Istanze:
- obj_giocatore in (64, 400)
- obj_terreno in (0, 448), (32, 448), (64, 448)... (riga intera)
- obj_piattaforma in (200, 350)
- obj_piattaforma in (350, 250)
- obj_moneta in (220, 320), (370, 220)
- obj_nemico in (400, 416)
- obj_traguardo in (600, 400)

Sfondo:
- bg_cielo (affiancato, senza scorrimento)
- bg_nuvole (affiancato in orizzontale, velocità = 1)
```

---

## Prossimi passi

- [[Editor_Oggetti_it]] - Crea oggetti da posizionare nelle stanze
- [[Eventi_e_Azioni_it]] - Rendi interattivi i tuoi livelli
- [[Esportare_Giochi_it]] - Condividi il tuo gioco finito
