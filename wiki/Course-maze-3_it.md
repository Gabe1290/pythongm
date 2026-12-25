# Labirinto 3, livello per livello

*[Home](Home_it) | [Risorse per insegnanti](Teacher-Resources) (in inglese)*

---

Un corso basato sull'esempio incluso **Labirinto — Livello 3** (scheda Benvenuto, **Prova un gioco di esempio**): un gatto raccoglie dolci e raggiunge la bandiera attraverso cinque livelli sempre più difficili. Gli studenti non ricostruiscono il gioco. Aprono il progetto finito, studiano gli oggetti e gli eventi che ogni livello introduce, rispondono a domande su di essi, poi cambiano o estendono qualcosa e provano il risultato.

## Come funziona il corso

1. Apri l'esempio e gioca prima il livello della lezione.
2. Con la scheda studente, trova ogni nuovo oggetto e leggi i suoi eventi e azioni nell'editor degli oggetti.
3. Rispondi al foglio di esercizi; le risposte sono nella guida per l'insegnante e nelle soluzioni.
4. Svolgi il compito di modifica della lezione e provalo con **F5**.

## Lezioni

| Lezione | Livello | Idee nuove |
|---|---|---|
| 1 | Stanza iniziale | evento Creazione, variabili di gioco (punteggio, vite), musica in loop, sfondi come schermata del titolo |
| 2 | Livello 1, parte 1 | eventi della tastiera, movimento su una griglia, muri, oggetti genitori (ereditarietà) |
| 3 | Livello 1, parte 2 | evento Distruzione e punteggio, Se… allora… altrimenti, l'oggetto controllore, disegnare punteggio e vite |
| 4 | Livello 2 | porte: evento Step, contare le istanze, un oggetto che si distrugge da solo |
| 5 | Livello 3 | mostri: direzioni casuali, invertire, provare diverse direzioni una dopo l'altra |
| 6 | Livello 4 | interruttori e bombe: cambiare altri oggetti, esplosioni, profondità |
| 7 | Livello 5 | spingere blocchi nei buchi: `other`, posizioni relative, due oggetti che si distruggono a vicenda |



## Per gli insegnanti

Sette lezioni da 45 a 50 minuti, in ordine: ogni lezione usa idee delle precedenti (i genitori dalla lezione 2, «una domanda controlla l'azione successiva» dalla lezione 4). Ogni lezione ha una scheda studente, un foglio di esercizi, le soluzioni e una guida per l'insegnante con una proposta di tempi, gli errori frequenti e una griglia di valutazione a quattro livelli. Ogni pagina si può scaricare come file ODT modificabile.

Gli studenti modificano l'esempio in ogni lezione, quindi ogni scheda chiede loro di salvarne prima una copia (**File > Salva progetto come...**). Ogni comportamento descritto nelle schede, comprese le tabelle «Bloccato?», è stato verificato eseguendo il gioco.

**Progetti di riferimento:** [maze_3_course_reference_projects.zip](downloads/solutions/maze_3_course_reference_projects.zip) contiene ogni compito di modifica già svolto, per gli studenti che si perdono. Ogni cartella contiene solo i file che differiscono dall'esempio; il README nello zip spiega come usarli.

| Lezione | Che cosa mostra uno studente al livello più alto della griglia |
|---|---|
| 1 | Spiega che cosa prepara l'evento Creazione e come i due livelli di sfondo formano il titolo |
| 2 | Spiega il movimento a griglia con **Verifica allineamento alla griglia** e perché i muri fermano il gatto tramite il loro genitore |
| 3 | Spiega perché un dolce dà punti nel suo evento Distruzione, i due rami della domanda della bandiera e che cosa disegna il controllore |
| 4 | Spiega l'evento Step della porta e perché il blocco conta |
| 5 | Spiega la catena di decisioni dei mostri e riunisce tre eventi di collisione in uno solo con un genitore |
| 6 | Spiega Si applica a, Esegui eventi e perché l'esplosione si sposta di lato |
| 7 | Spiega `other` in due eventi e l'evento del gatto che sostituisce quello del genitore |



Da sapere prima di iniziare:

- Il livello 5 ha una seconda bandiera a due caselle dalla partenza, che termina subito il gioco. La lezione 7 avverte gli studenti e fa della sua eliminazione il primo compito di modifica.
- Gli oggetti hanno una profondità (lezione 6: l'esplosione è disegnata davanti ai muri). L'editor degli oggetti la mostra nel campo **Profondità**, accanto a Genitore; una profondità minore è disegnata davanti.

## Lezioni pubblicate

Le lezioni esistono in inglese e in francese; i link portano alle pagine in inglese.

| Lezione | Scheda studente | Foglio di esercizi | Soluzioni | Guida per l'insegnante |
|---|---|---|---|---|
| Maze 3 — Lesson 1: The Start Room | [Scheda studente](Student-Handout-maze-3-01-start-room) | [Foglio di esercizi](Worksheet-maze-3-01-start-room) | [Soluzioni](Answer-Key-maze-3-01-start-room) | [Guida per l'insegnante](Teacher-Guide-maze-3-01-start-room) |
| Maze 3 — Lesson 2: Moving on a Grid, Walls and Parents | [Scheda studente](Student-Handout-maze-3-02-level1-grid-walls) | [Foglio di esercizi](Worksheet-maze-3-02-level1-grid-walls) | [Soluzioni](Answer-Key-maze-3-02-level1-grid-walls) | [Guida per l'insegnante](Teacher-Guide-maze-3-02-level1-grid-walls) |
| Maze 3 — Lesson 3: Score, Goal and the Game Controller | [Scheda studente](Student-Handout-maze-3-03-level1-score-goal) | [Foglio di esercizi](Worksheet-maze-3-03-level1-score-goal) | [Soluzioni](Answer-Key-maze-3-03-level1-score-goal) | [Guida per l'insegnante](Teacher-Guide-maze-3-03-level1-score-goal) |
| Maze 3 — Lesson 4: Doors That Open by Themselves | [Scheda studente](Student-Handout-maze-3-04-level2-doors) | [Foglio di esercizi](Worksheet-maze-3-04-level2-doors) | [Soluzioni](Answer-Key-maze-3-04-level2-doors) | [Guida per l'insegnante](Teacher-Guide-maze-3-04-level2-doors) |
| Maze 3 — Lesson 5: Monsters | [Scheda studente](Student-Handout-maze-3-05-level3-monsters) | [Foglio di esercizi](Worksheet-maze-3-05-level3-monsters) | [Soluzioni](Answer-Key-maze-3-05-level3-monsters) | [Guida per l'insegnante](Teacher-Guide-maze-3-05-level3-monsters) |
| Maze 3 — Lesson 6: Triggers and Bombs | [Scheda studente](Student-Handout-maze-3-06-level4-bombs) | [Foglio di esercizi](Worksheet-maze-3-06-level4-bombs) | [Soluzioni](Answer-Key-maze-3-06-level4-bombs) | [Guida per l'insegnante](Teacher-Guide-maze-3-06-level4-bombs) |
| Maze 3 — Lesson 7: Pushing Blocks into Holes | [Scheda studente](Student-Handout-maze-3-07-level5-blocks) | [Foglio di esercizi](Worksheet-maze-3-07-level5-blocks) | [Soluzioni](Answer-Key-maze-3-07-level5-blocks) | [Guida per l'insegnante](Teacher-Guide-maze-3-07-level5-blocks) |
