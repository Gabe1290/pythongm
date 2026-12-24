# Urejevalnik Sob

> [English](Room-Editor) | [Français](Editeur_Salles_fr) | [Deutsch](Raum_Editor_de) | [Italiano](Editor_Stanze_it) | [Español](Editor_Salas_es) | [Português](Editor_Salas_pt) | [Slovenščina](Urejevalnik_Sob_sl) | [Українська](Redaktor_Kimnat_uk) | [Русский](Redaktor_Komnat_ru)

---

[Nazaj na začetno stran](Home_sl)

Sobe so nivoji, zasloni ali prizori vaše igre. Urejevalnik Sob vam
omogoča oblikovanje teh prostorov s postavljanjem objektov in
nastavljanjem ozadij.

---

## Odpiranje Urejevalnika Sob

1. Dvokliknite na obstoječo sobo v drevesu virov, ali
2. Desno kliknite na **Rooms** > **Create Room**

![Urejevalnik Sob: paleta objektov na levi za izbiro, kaj postaviti,
območje sobe na sredini z zapolnjenim platformskim nivojem (orodja
mreže, lepljenja in izbire v orodni vrstici zgoraj), ter lastnosti
sobe/instance in miniaturni predogled na desni](images/room-editor.png)

---

## Lastnosti sobe

### Osnovne lastnosti

Izberite sobo (ali kliknite prazno mesto v njej), da vidite njene lastnosti na plošči **Lastnosti**:

| Lastnost | Opis |
|----------|------|
| **Ime** | Enolični identifikator (npr. `room_level1`); preimenujete jo v drevesu virov |
| **Širina** | Širina sobe v pikslih |
| **Višina** | Višina sobe v pikslih |
| **Barva ozadja** | Barva za vsem ostalim |
| **Ozadja** | **Nastavi...** odpre plasti ozadja (glejte spodaj) |
| **Omogoči poglede** | Vklopi kamero; **Nastavi...** odpre poglede (glejte spodaj) |
| **Instance** | Koliko instanc je v sobi |

Dveh nastavitev na tej plošči ni: **hitrost igre** je enaka za vse sobe (60 korakov na
sekundo, razen če projekt določa drugače) in jo med igro spremenite z akcijo **Nastavi hitrost
sobe**; če želite, da soba ohrani svoje stanje, ko jo zapustite, uporabite akcijo **Nastavi
obstojnost sobe**.

### Pravila poimenovanja

Za sobe uporabljajte predpono `room_`:
- `room_menu`
- `room_level1`
- `room_game_over`
- `room_credits`

---

## Vmesnik urejevalnika sob

### Orodna vrstica
- **Shrani** - Shrani sobo (Ctrl+S)
- **Razveljavi** / **Uveljavi** - Razveljavi ali ponovi zadnjo spremembo (Ctrl+Z / Ctrl+Y)
- **Kopiraj**, **Izreži**, **Prilepi**, **Podvoji** - Delujejo na izbrane instance (Ctrl+C / X / V / D)
- **Mreža** - Pokaži ali skrij mrežo
- **Pripenjanje** - Pripni na mrežo instance, ki jih postavite ali premaknete
- **Premakni vse** - Premakni vse instance za odmik X/Y
- **Počisti vse** - Odstrani vse instance iz sobe
- **Paleta ploščic...** - Riši s ploščicami iz nabora ploščic (**+** odpre še eno paleto)
- **Loči** - Odpri urejevalnik v lastnem oknu

### Plošče
- **Objekti** (levo) - Objekti, ki jih lahko postavite; kliknite enega, nato sobo
- **Soba** (sredina) - Sama soba, kjer postavljate, izbirate in premikate instance
- **Lastnosti** (desno) - Lastnosti sobe ali izbrane instance

---

## Postavljanje objektov

### Dodajanje instanc

1. Izberite objekt na plošči **Objekti**
2. Kliknite v sobo, da postavite instanco
3. Kliknite in povlecite, da narišete več instanc zapored

### Izbiranje instanc

- Kliknite instanco, da jo izberete (ponovni klik na kup instanc izbere naslednjo pod njo)
- Držite **Shift** in klikajte, da instanco dodate izbiri ali jo odstranite
- Povlecite pravokotnik po praznem delu sobe, da izberete vse instance v njem

### Premikanje instanc

- Izbrane instance povlecite z miško
- Ko je **Pripenjanje** vklopljeno, se postavijo na mrežo
- **Premakni vse** naenkrat premakne vse instance v sobi

### Brisanje instanc

- Izberite instance in pritisnite **Delete**, ali
- Z desno tipko kliknite instanco, da jo izbrišete (vlečenje z desno tipko izbriše vse, čez katere greste)
- **Počisti vse** jih odstrani vse

---

## Nastavitve mreže

Mreža meri 32 x 32 pikslov:

1. V orodni vrstici kliknite **Mreža**, da jo prikažete
2. Kliknite **Pripenjanje**, da se instance, ki jih postavite ali premaknete, poravnajo nanjo

---

## Ozadja

### Nastavitev ozadja

1. V **Lastnostih** sobe kliknite **Nastavi...** poleg **Ozadja**
2. Izberite plast (od **Ozadje 0** do **Ozadje 7**) in **Sliko**
3. Prilagodite možnosti prikaza

### Možnosti ozadja

| Možnost | Opis |
|---------|------|
| **Vidno** | Pokaži ali skrij plast |
| **Ospredje** | Riši pred objekti |
| **Slika** | Vir ozadja, ki se prikaže |
| **Raztegni** | Raztegni čez vso sobo |
| **Ploščica H** | Ponavljaj vodoravno |
| **Ploščica V** | Ponavljaj navpično |
| **H hitrost** | Hitrost vodoravnega drsenja (paralaksa) |
| **V hitrost** | Hitrost navpičnega drsenja (paralaksa) |

### Plasti ozadja

Soba podpira do **8 plasti ozadja**, vsaka s svojo hitrostjo drsenja za učinke paralakse.
Primer:
- Plast 0: nebo (najbolj oddaljeno)
- Plast 1: gore (počasno drsenje)
- Plast 2: drevesa (srednje drsenje)
- Plast 3: tla (brez drsenja)

---

## Pogledi (kamera)

Pogledi določajo, kateri del sobe je viden na zaslonu. V vsaki sobi lahko nastavite do
**8 pogledov** (od Pogled 0 do Pogled 7) — Pogled 0 je privzeto viden; vklopite druge za
razdeljen zaslon ali sliko v sliki.

### Vklop pogledov

1. V lastnostih sobe označite **Omogoči poglede**
2. Kliknite **Nastavi...** pod tem in nastavite Pogled 0 (glavni pogled)

### Lastnosti pogleda

| Lastnost | Opis |
|----------|------|
| **Pogled v sobi: X/Y** | Zgornji levi kot pogleda v sobi |
| **Pogled v sobi: širina/višina** | Velikost vidnega območja |
| **Prikaz na zaslonu: X/Y** | Položaj na zaslonu |
| **Prikaz na zaslonu: širina/višina** | Velikost na zaslonu (lahko se raztegne) |
| **Sledi** | Objekt, ki mu pogled sledi |
| **H rob / V rob** | Mrtvo območje, preden se kamera premakne |
| **H hitrost / V hitrost** | Kako hitro se lahko kamera premika (-1 = brez omejitve) |

### Sledenje objektu

Da bo kamera sledila igralcu:
1. Nastavite **Sledi** na `obj_player`
2. Prilagodite **H rob** in **V rob** za gladko drsenje

---

## Vrstni red sob

Vrstni red sob v drevesu virov določa:
1. Katera soba se naloži prva (zgornja je začetna soba)
2. Vrstni red za akciji **Naslednja soba** in **Prejšnja soba**

### Spreminjanje vrstnega reda sob

- Povlecite sobe v drevesu virov
- Ali kliknite z desno tipko in izberite **Premakni navzgor** / **Premakni navzdol**

---

## Lastnosti instance

Ko izberete instanco, lahko spremenite:

| Lastnost | Opis |
|----------|------|
| **Položaj (X, Y)** | Natančne koordinate |
| **Merilo** | Faktor velikosti |
| **Rotacija** | Kot v stopinjah |
| **Vidno** | Ali se instanca riše |

---

## Nasveti in dobre prakse

### Organizacija
- Sobam dajte jasna imena glede na namen
- Glavni meni naj bo prva soba
- V eni igri uporabljajte enake velikosti sob

### Zmogljivost
- V eno sobo ne postavite preveč instanc
- Za nepremično geometrijo ravni uporabite ploščice
- Instance zunaj zaslona po možnosti uničite

### Oblikovanje ravni
- Začnite z grobo skico
- Med gradnjo pogosto preizkušajte
- Igralcu pustite prostor za gibanje
- Premislite o postavitvi sovražnikov in težavnosti

---

## Primer: postavitev ravni ploščadne igre

```
room_level1 (640 x 480)

Instance:
- obj_player na (64, 400)
- obj_ground na (0, 448), (32, 448), (64, 448)... (cela vrsta)
- obj_platform na (200, 350)
- obj_platform na (350, 250)
- obj_coin na (220, 320), (370, 220)
- obj_enemy na (400, 416)
- obj_goal na (600, 400)

Ozadje:
- bg_sky (ploščičasto, brez drsenja)
- bg_clouds (ploščičasto vodoravno, hitrost = 1)
```

---

## Naslednji koraki

- [[Urejevalnik_Objektov_sl]] - Ustvarite objekte za postavitev v sobe
- [[Dogodki_in_Akcije_sl]] - Dodajte ravnem interaktivnost
- [[Izvoz_Iger_sl]] - Delite svojo dokončano igro
