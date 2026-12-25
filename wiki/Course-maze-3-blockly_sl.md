# Labirint 3 z Blocklyjem

*[Domov](Home_sl) | [Gradivo za učitelje](Teacher-Resources) (v angleščini)*

---

Tečaj na podlagi priloženega primera **Labirint — Stopnja 3** (zavihek Dobrodošli, **Preizkusite vzorčno igro**), ki ga berete in spreminjate v zavihku **🧩 Blockly** urejevalnika objektov: mačka zbira bonbone in pride do zastavice skozi pet vse težjih stopenj. Dogodki in dejanja so prikazani kot barvni bloki in vsak učni list pokaže bloke, o katerih govori. Zajema istih sedem lekcij kot [Labirint 3, stopnja za stopnjo](Course-maze-3_sl), ki namesto tega uporablja seznam dogodkov; učitelj izbere enega od obeh.

Učenci igre ne gradijo na novo. Odprejo dokončan projekt, preučijo bloke, ki jih uvede vsaka stopnja, odgovorijo na vprašanja o njih, nato v blokih kaj spremenijo in preizkusijo rezultat.

## Kako poteka tečaj

1. Odprite primer in najprej igrajte stopnjo te lekcije.
2. Z učnim listom poiščite vsak nov objekt, odprite njegov zavihek **🧩 Blockly** in preberite njegove bloke: en blok dogodka (**Ko je ustvarjen**, **Ob trku z**…) z bloki, ki jih izvaja v sebi.
3. Rešite delovni list; odgovori so v priročniku za učitelja in v rešitvah.
4. Nalogo spreminjanja iz lekcije opravite v blokih (kliknite vrednost in tipkajte, spremenite spustni seznam, povlecite blok noter ali ven) in jo preizkusite s tipko **F5**.

## Lekcije

| Lekcija | Stopnja | Nove ideje |
|---|---|---|
| 1 | Začetna soba | zavihek Blockly in njegova orodjarna, **Ko je ustvarjen**, spremenljivke igre (točke, življenja), glasba v zanki, ozadja kot naslovni zaslon |
| 2 | Stopnja 1, 1. del | dogodki tipkovnice, premikanje po mreži, zidovi, starševski objekti (dedovanje) |
| 3 | Stopnja 1, 2. del | **Ko je uničen** in točke, blok »Če… potem… sicer« z dvema ustoma, krmilni objekt, risanje točk in življenj |
| 4 | Stopnja 2 | vrata: **Vsak korak**, štetje instanc, **Začetek bloka** in **Konec bloka**, objekt, ki uniči samega sebe |
| 5 | Stopnja 3 | pošasti: naključne smeri, obrat, poskušanje več smeri drugo za drugo, en blok trka za tri pošasti prek starša |
| 6 | Stopnja 4 | stikala in bombe: spreminjanje drugih objektov, eksplozije, **Konec animacije** |
| 7 | Stopnja 5 | potiskanje blokov v luknje: `other`, relativni položaji, dva objekta, ki uničita drug drugega |



## Za učitelje

Sedem ur po 45 do 50 minut, po vrsti: vsaka lekcija uporablja ideje prejšnjih (starši iz 2. lekcije, »blok z vprašanjem nadzira blok pod seboj« iz 4. lekcije, besedilni bloki z izrazom iz 5. lekcije). Vsaka lekcija ima učni list, delovni list, rešitve in priročnik za učitelja s predlagano razporeditvijo časa, pogostimi napakami in štiristopenjsko ocenjevalno lestvico. Vsako stran lahko prenesete kot urejljivo datoteko ODT.

Imena blokov v učnih listih so tista, ki jih prikazuje zavihek Blockly, v angleščini in francoščini; test jih prebere s prave strani. Primer ima svoj nabor blokov, zato je vsak blok tečaja v orodjarni ne glede na stopnjo IDE (preverjeno v privzeti stopnji Začetnik). Učenci primer spreminjajo v vsaki lekciji, zato jih vsak učni list prosi, naj najprej shranijo kopijo (**Datoteka > Shrani projekt kot...**). Vse vedenje, ki ga opisujejo učni listi, je preverjeno z zagonom igre, vsaka sprememba blokov, ki jo zahtevajo naloge, pa je bila narejena na pravi strani Blockly in nato zagnana.

**Referenčni projekti:** [maze_3_course_reference_projects.zip](downloads/solutions/maze_3_course_reference_projects.zip) vsebuje vsako nalogo spreminjanja že rešeno, za učence, ki se izgubijo. To je isti arhiv kot za *Labirint 3, stopnja za stopnjo*: projekt, spremenjen v blokih, in isti projekt, spremenjen v seznamu dogodkov, sta ista igra. Vsaka mapa vsebuje le datoteke, ki se razlikujejo od primera; README v arhivu razloži, kako jih uporabiti.

| Lekcija | Kaj učenec pokaže na najvišji stopnji lestvice |
|---|---|
| 1 | Najde zavihek Blockly in orodjarno, razloži, kaj pripravi **Ko je ustvarjen** in kako dve plasti ozadja sestavita naslov |
| 2 | Razloži premikanje po mreži s **Preveri poravnavo na mrežo** in zakaj zidovi prek svojega starša ustavijo mačko |
| 3 | Razloži, zakaj bonbon da točke v **Ko je uničen**, obe veji vprašanja zastavice in kaj nariše krmilni objekt |
| 4 | Razloži **Vsak korak** pri vratih in zakaj sta pomembna **Začetek bloka** in **Konec bloka** |
| 5 | Razloži verigo odločitev pošasti in tri bloke trka nadomesti z enim prek starša |
| 6 | Razloži Velja za, **Izvedi dogodke** in zakaj se eksplozija umakne vstran |
| 7 | Razloži `other` v dveh dogodkih in dogodek mačke, ki nadomesti dogodek njenega starša |



Dobro je vedeti pred začetkom:

- Blockly povleče blok skupaj z vsemi bloki pod njim. Več lekcij pokaže, kako odstranite en sam blok (desni klik, **Izbriši blok**) in kako spremenite vrednost brez vlečenja (kliknite nanjo in tipkajte).
- Dejanje lahko deluje na druge objekte: njegov blok se konča z **Velja za:** (6. lekcija: **Spremeni instanco** pri plošči deluje na vsako bombo, **Objekt** `obj_bomb`). Blok, ki ga pravkar vzamete iz orodjarne, velja za **Sam**.
- Stopnja 5 ima dve polji od starta drugo zastavico, ki igro takoj konča. Lekcija 7 učence opozori nanjo in njen izbris postavi kot prvo nalogo spreminjanja.
- Objekti imajo globino (6. lekcija: eksplozija je narisana pred zidovi). Urejevalnik objektov jo prikazuje v polju **Globina**, poleg polja Starš; manjša globina je narisana spredaj.

## Objavljene lekcije

Lekcije so v angleščini in francoščini; povezave vodijo na angleške strani.

| Lekcija | Učni list | Delovni list | Rešitve | Priročnik za učitelja |
|---|---|---|---|---|
| Maze 3 with Blockly — Lesson 1: The Start Room | [Učni list](Student-Handout-maze-3-blockly-01-start-room) | [Delovni list](Worksheet-maze-3-blockly-01-start-room) | [Rešitve](Answer-Key-maze-3-blockly-01-start-room) | [Priročnik za učitelja](Teacher-Guide-maze-3-blockly-01-start-room) |
| Maze 3 with Blockly — Lesson 2: Moving on a Grid, Walls and Parents | [Učni list](Student-Handout-maze-3-blockly-02-level1-grid-walls) | [Delovni list](Worksheet-maze-3-blockly-02-level1-grid-walls) | [Rešitve](Answer-Key-maze-3-blockly-02-level1-grid-walls) | [Priročnik za učitelja](Teacher-Guide-maze-3-blockly-02-level1-grid-walls) |
| Maze 3 with Blockly — Lesson 3: Score, Goal and the Game Controller | [Učni list](Student-Handout-maze-3-blockly-03-level1-score-goal) | [Delovni list](Worksheet-maze-3-blockly-03-level1-score-goal) | [Rešitve](Answer-Key-maze-3-blockly-03-level1-score-goal) | [Priročnik za učitelja](Teacher-Guide-maze-3-blockly-03-level1-score-goal) |
| Maze 3 with Blockly — Lesson 4: Doors That Open by Themselves | [Učni list](Student-Handout-maze-3-blockly-04-level2-doors) | [Delovni list](Worksheet-maze-3-blockly-04-level2-doors) | [Rešitve](Answer-Key-maze-3-blockly-04-level2-doors) | [Priročnik za učitelja](Teacher-Guide-maze-3-blockly-04-level2-doors) |
| Maze 3 with Blockly — Lesson 5: Monsters | [Učni list](Student-Handout-maze-3-blockly-05-level3-monsters) | [Delovni list](Worksheet-maze-3-blockly-05-level3-monsters) | [Rešitve](Answer-Key-maze-3-blockly-05-level3-monsters) | [Priročnik za učitelja](Teacher-Guide-maze-3-blockly-05-level3-monsters) |
| Maze 3 with Blockly — Lesson 6: Triggers and Bombs | [Učni list](Student-Handout-maze-3-blockly-06-level4-bombs) | [Delovni list](Worksheet-maze-3-blockly-06-level4-bombs) | [Rešitve](Answer-Key-maze-3-blockly-06-level4-bombs) | [Priročnik za učitelja](Teacher-Guide-maze-3-blockly-06-level4-bombs) |
| Maze 3 with Blockly — Lesson 7: Pushing Blocks into Holes | [Učni list](Student-Handout-maze-3-blockly-07-level5-blocks) | [Delovni list](Worksheet-maze-3-blockly-07-level5-blocks) | [Rešitve](Answer-Key-maze-3-blockly-07-level5-blocks) | [Priročnik za učitelja](Teacher-Guide-maze-3-blockly-07-level5-blocks) |
