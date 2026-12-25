# Urejevalnik Objektov

> [English](Object-Editor) | [Français](Editeur_Objets_fr) | [Deutsch](Objekt_Editor_de) | [Italiano](Editor_Oggetti_it) | [Español](Editor_Objetos_es) | [Português](Editor_Objetos_pt) | [Slovenščina](Urejevalnik_Objektov_sl) | [Українська](Redaktor_Obiektiv_uk) | [Русский](Redaktor_Obektov_ru)

---

[Nazaj na začetno stran](Home_sl)

Objekti so temeljni gradniki vaše igre. Predstavljajo vse, od
igralcev in sovražnikov do zbirateljskih predmetov in elementov
vmesnika.

---

## Odpiranje urejevalnika objektov

1. Dvokliknite obstoječi objekt v drevesu virov, ali
2. Z desno tipko kliknite **Objekti** > **➕ Ustvari nov...** (prvi element menija)

![Urejevalnik objektov: levo seznam dogodkov (Ustvarjanje, Korak, več dogodkov
trka, Tipkovnica, Ni več življenj, Začetek igre), desno lastnosti objekta
(Animacija, Starš, Vidno/Obstojen/Trdno) in zavihki Seznam dogodkov / Blockly
/ Urejevalnik kode, s katerimi izberete, kako pišete akcije vsakega
dogodka](images/object-editor.png)

---

## Lastnosti objekta

### Osnovne lastnosti

| Lastnost | Opis |
|----------|------|
| **Animacija** | Slika (sprite), ki jo objekt prikazuje |
| **Starš** | Objekt, od katerega ta deduje (dogodke, tudi trke) |
| **Globina** | Vrstni red risanja: manjša globina se nariše spredaj |
| **Vidno** | Ali se objekt riše (privzeto: da) |
| **Obstojen** | Objekt preživi menjavo sobe |
| **Ostane uničen** | Ko je enkrat uničen, se ne vrne, ko se soba znova zažene |
| **Trdno** | Trdni objekti ovirajo gibanje |

**Ime** objekta (npr. `obj_player`) je njegovo ime v drevesu virov; preimenujte ga tam.

### Pravila poimenovanja

Za objekte uporabljajte predpono `obj_`:
- `obj_player`
- `obj_enemy`
- `obj_coin`
- `obj_wall`

---

## Dogodki

Dogodki so sprožilci, ki zaženejo akcije. Kliknite **+ Dodaj dogodek**, da dodate dogodek.

### Pogosti dogodki

| Dogodek | Kdaj se sproži |
|---------|----------------|
| **Ustvarjanje** | Enkrat, ko je instanca ustvarjena |
| **Uničenje** | Ko je instanca uničena |
| **Korak** | V vsakem koraku igre (privzeto 60-krat na sekundo) |
| **Začetek koraka** / **Konec koraka** | Na začetku / koncu vsakega koraka |
| **Risanje** | Med fazo risanja |
| **Risanje vmesnika** | Čez vse, ne da bi se premikalo s pogledom (za rezultat ali HUD) |
| **Budilka [0-11]** | Ko budilka doseže nič |

### Dogodki tipkovnice

| Dogodek | Kdaj se sproži |
|---------|----------------|
| **Pritisk tipke** | Enkrat, ko je tipka pritisnjena |
| **Spust tipke** | Enkrat, ko je tipka spuščena |
| **Tipkovnica (pridržano)** | V vsakem koraku, dokler je tipka pridržana |
| **Tipkovnica <brez tipke>** | V vsakem koraku, dokler ni pritisnjena nobena tipka |

### Dogodki miške

Seznam dogodkov miške je v angleščini:

| Dogodek | Kdaj se sproži |
|---------|----------------|
| **Mouse <Left Button>** (Right, Middle) | Ko je ta gumb pritisnjen, medtem ko je kazalec nad primerkom |
| **Mouse <Left Released>** (Right, Middle) | Ko je ta gumb spuščen nad primerkom |
| **Mouse <Left Down>** (Right) | V vsakem koraku, dokler je ta gumb pridržan nad primerkom |
| **Mouse <Left Double Click>** (Right) | Dva klika na primerek v pol sekunde |
| **Mouse <Enter>** / **Mouse <Leave>** | Enkrat, ko kazalec pride na primerek / ga zapusti |
| **Mouse <Hover>** | V vsakem koraku, dokler je kazalec nad primerkom |
| **Mouse <Move>** | Ko se miška premakne, kjer koli |
| **Mouse <Wheel Up>** / **Mouse <Wheel Down>** | Ko se kolešček zavrti, kjer koli |
| **Mouse <Drag Start>** / **<Drag>** / **<Drag End>** | Vlečenje z levim gumbom, začeto na primerku: ob prvem premiku, ob vsakem premiku, ob spustu |
| **Global Mouse <Left Button>** (Right; tudi **<Left Released>**, **<Right Released>**) | Enako, vendar kjer koli v oknu |

»Nad primerkom« pomeni nad njegovim spritom (njegovim pravokotnikom trkov; pri natančnem
spritu nad njegovimi vidnimi slikovnimi pikami). Objekt brez sprita nikoli ni pod kazalcem:
objekt, ki se mora odzvati na klik kjer koli -- igralna plošča, meni --, uporablja dogodke
Global. Na zaslonu na dotik dotik šteje kot levi gumb. V urejevalniku Blockly so izbire bloka
miške z oznako »(kjer koli)« dogodki Global.

### Dogodki trkov

| Dogodek | Kdaj se sproži |
|---------|----------------|
| **Trk z …** [objekt] | Ko se instanca začne dotikati instance tega objekta |

### Drugi dogodki

| Dogodek | Kdaj se sproži |
|---------|----------------|
| **Zunaj sobe** | Ko je instanca povsem zunaj sobe |
| **Dotik roba sobe** | Ko instanca prekriva rob sobe |
| **Začetek igre** | Enkrat, ko se igra začne |
| **Konec igre** | Enkrat, ko se igra zapre |
| **Začetek sobe** | Ob vstopu v sobo |
| **Konec sobe** | Ob izstopu iz sobe |
| **Konec animacije** | Ko animacija spritea doseže zadnjo sličico |
| **Ni več življenj** / **Ni več zdravja** | Ko življenja / zdravje padejo na 0 |

---

## Akcije

Akcije so operacije, ki se izvedejo, ko se sprožijo dogodki. Vsak dogodek ima lahko več akcij, ki se izvedejo po vrsti.

### Akcije gibanja

- **Nastavi hitrost** - Nastavi hitrost gibanja
- **Nastavi smer** - Nastavi smer gibanja (0-360 stopinj)
- **Nastavi vodoravno hitrost** - Nastavi hitrost levo/desno
- **Nastavi navpično hitrost** - Nastavi hitrost gor/dol
- **Premakni proti točki** - Premikaj se proti koordinatam
- **Skoči na položaj** - Takoj se premakni na koordinate
- **Skoči na začetni položaj** - Vrni se na začetni položaj
- **Skoči na naključni položaj** - Premakni se na naključno mesto

### Akcije instanc

- **Ustvari instanco** - Ustvari nov objekt
- **Uniči instanco** - Odstrani trenutno instanco
- **Spremeni instanco** - Spremeni se v drug tip objekta

### Akcije časa

- **Nastavi budilko** - Zaženi odštevanje
- **Premor** - Za kratek čas ustavi izvajanje

### Akcije risanja

- **Nariši sprite** - Nariši sliko spritea
- **Nariši besedilo** - Prikaži besedilo na zaslonu
- **Nariši pravokotnik** - Nariši zapolnjen ali obrobljen pravokotnik
- **Nariši rezultat** - Prikaži trenutni rezultat
- **Nariši življenja** - Prikaži preostala življenja
- **Nariši vrstico zdravja** - Prikaži vrstico zdravja

### Rezultat, življenja in zdravje

- **Nastavi rezultat** - Spremeni rezultat
- **Nastavi življenja** - Spremeni število življenj
- **Nastavi zdravje** - Spremeni vrednost zdravja
- **Preveri rezultat** - Preveri pogoj glede rezultata
- **Preveri življenja** - Preveri pogoj glede življenj
- **Preveri zdravje** - Preveri pogoj glede zdravja

### Akcije sob

- **Naslednja soba** - Pojdi v naslednjo sobo
- **Prejšnja soba** - Pojdi v prejšnjo sobo
- **Znova zaženi sobo** - Znova zaženi trenutno sobo
- **Pojdi v sobo** - Pojdi v določeno sobo

### Akcije zvoka

- **Predvajaj zvok** - Predvajaj zvočni učinek
- **Ustavi zvok** - Ustavi zvok, ki se predvaja
- **Predvajaj glasbo** - Predvajaj glasbo v ozadju
- **Ustavi glasbo** - Ustavi glasbo v ozadju

### Akcije spremenljivk

- **Nastavi spremenljivko** - Spremenljivki dodeli vrednost
- **Preveri spremenljivko** - Preveri pogoj glede spremenljivke

---

## Vizualno programiranje z Blockly

Namesto seznama akcij lahko za vizualno programiranje preklopite na zavihek **Blockly**:

1. Odprite objekt
2. Kliknite zavihek **Blockly**
3. Povlecite bloke iz orodjarne, da sestavite logiko
4. Bloki se zaskočijo skupaj in tvorijo celotne programe

Za več podrobnosti glejte [[Vizualno_Programiranje_sl]].

---

## Nasveti in dobre prakse

### Organizacija
- Objektom dajte opisna imena
- Povezane objekte združite s podobnimi predponami
- Dogodek Ustvarjanje uporabljajte le za začetne nastavitve

### Zmogljivost
- V dogodku Korak se izogibajte zahtevnim izračunom
- Namesto ročnega štetja korakov uporabljajte budilke
- Uničite instance, ki zapustijo sobo

### Iskanje napak
- Z akcijo **Prikaži sporočilo** prikažite vrednosti
- V izpisu konzole preverite napake
- Med gradnjo pogosto preizkušajte

---

## Primer: preprosta umetna inteligenca sovražnika

```
Dogodek Ustvarjanje:
  - Nastavi budilko[0] = 60 (1 sekunda pri 60 FPS)
  - Nastavi smer = random(360)
  - Nastavi hitrost = 2

Dogodek Budilka[0]:
  - Nastavi smer = random(360)
  - Nastavi budilko[0] = 60

Trk z obj_player:
  - Nastavi življenja relativno = -1
  - Uniči instanco
```

---

## Naslednji koraki

- [[Urejevalnik_Sob_sl]] - Postavite objekte v svoje igralne nivoje
- [[Dogodki_in_Akcije_sl]] - Popolna referenca vseh dogodkov in akcij
- [[Vizualno_Programiranje_sl]] - Naučite se blokovnega programiranja z Blockly
