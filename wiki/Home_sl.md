# PyGameMaker IDE

> **Select your language / Choisissez votre langue / Wählen Sie Ihre Sprache:**
>
> [English](Home) | [Français](Home_fr) | [Deutsch](Home_de) | [Italiano](Home_it) | [Español](Home_es) | [Português](Home_pt) | [Slovenščina](Home_sl) | [Українська](Home_uk) | [Русский](Home_ru)

---

**Vizualno razvojno okolje za igre, navdihnjeno z GameMaker 7.0**

PyGameMaker je odprtokodni IDE, ki omogoča dostopno ustvarjanje 2D iger z vizualnim blokovnim programiranjem (Google Blockly) in sistemom dogodkov-akcij. Ustvarite igre brez poglobljenega znanja programiranja, nato pa jih izvozite za Windows, Linux, HTML5 ali mobilne platforme.

![IDE PyGameMaker z odprtim platformskim projektom — zapolnjeno drevo virov na levi, plošča lastnosti na desni](images/ide-main-window.png)

---

## Izberite Svojo Raven

PyGameMaker uporablja **prednastavitve** za nadzor, kateri dogodki in akcije so na voljo. To pomaga začetnikom, da se osredotočijo na bistvene funkcije, medtem ko izkušenim uporabnikom omogoča dostop do celotnega nabora orodij.

| Prednastavitev | Primerno Za | Funkcije |
|----------------|-------------|----------|
| [**Začetnik**](Beginner-Preset_sl) | Novi v razvoju iger | Osnovno — gibanje, trki, rezultat, sobe |
| [**Srednji**](Intermediate-Preset_sl) | Nekaj izkušenj | Doda življenja, zdravje, zvok, alarme, risanje |
| **Napreden (Poln)** | Izkušeni uporabniki | Vse — vseh 37 dogodkov in 109 dejanj |

**Novi uporabniki:** Začnite s [Prednastavitvijo za Začetnike](Beginner-Preset_sl), da se naučite osnov brez preobremenjenosti.

Glejte [Vodnik po Prednastavitvah](Preset-Guide_sl) za popoln pregled sistema prednastavitev.

---

## Funkcije na Hitro

| Funkcija | Opis |
|----------|------|
| **Vizualno Programiranje** | Povleci-in-spusti kodiranje z Google Blockly 12.x |
| **Sistem Dogodkov-Akcij** | Logika, ki temelji na dogodkih, združljiva z GameMaker 7.0 |
| **Prednastavitve po Ravneh** | Nabori funkcij za Začetnike, Srednje in Napredne |
| **Pogled 2.5D / Prva oseba** | Izbirno izrisovanje raycast v slogu Doom/Wolfenstein — glejte [Pogled 3D](3D-View_sl) |
| **Simulator micro:bit** | Simuliran BBC micro:bit v vaši igri — zaslon LED, gumbi, tipala, zvok in radio — glejte [micro:bit](Microbit_sl) |
| **Večigralska igra prek LAN** | Gostite igro ali se ji pridružite v lokalnem omrežju, skupne spremenljivke in omrežni avatarji — glejte [Omrežje](Network_sl) |
| **Večigralska igra z izmenjavo datotek** | Potezna večigralska igra prek skupnega pogona — deluje tudi, ko šolski požarni zid blokira neposredne povezave, glejte [Večigralstvo z izmenjavo datotek](FileExchange_sl) |
| **Večplatformni Izvoz** | Windows EXE, aplikacija macOS, HTML5, Linux, Kivy (mobilno/namizno) |
| **Upravljanje Virov** | Sprite-i, zvoki, ozadja, pisave in sobe |
| **Večjezični Vmesnik** | Angleščina, Francoščina, Nemščina, Italijanščina, Španščina, Portugalščina, Slovenščina, Ukrajinščina, Ruščina |
| **Razširljivo** | Sistem [razširitev](Extensions_sl) in vtičnikov za prilagojena dejanja in izrisovalnike |

---

## Kako Začeti

### Sistemske Zahteve

- **Python** 3.10 ali novejši
- **Operacijski Sistem:** Windows, Linux ali macOS

### Namestitev

1. Klonirajte repozitorij:
   ```bash
   git clone https://github.com/Gabe1290/pythongm.git
   cd pythongm
   ```

2. Ustvarite virtualno okolje (priporočeno):
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # ali
   venv\Scripts\activate     # Windows
   ```

3. Namestite odvisnosti:
   ```bash
   pip install -r requirements.txt
   ```

4. Zaženite PyGameMaker:
   ```bash
   python main.py
   ```

---

## Temeljni Koncepti

### Objekti
Igralne entitete s sprite-i, lastnostmi in vedenji. Vsak objekt ima lahko več dogodkov s povezanimi akcijami.

### Dogodki
Sprožilci, ki izvršijo akcije, ko se pojavijo določeni pogoji:
- **Ustvarjanje** - Ko je instanca ustvarjena
- **Korak** - Vsako sličico (običajno 60 FPS)
- **Risanje** - Faza prilagojenega izrisovanja
- **Uničenje** - Ko je instanca uničena
- **Keyboard** - Tipka pritisnjena, sproščena ali držana
- **Miška** - Kliki, premikanje, vstop/izstop
- **Collision** - Ko se instance dotaknejo
- **Budilka** - Časovniki odštevanja (12 na voljo)

Glejte [Referenco Dogodkov](Event-Reference_sl) za popolno dokumentacijo.

### Akcije
Operacije, ki se izvedejo, ko se dogodki sprožijo. **109** vgrajenih dejanj za:
- Gibanje in fiziko
- Risanje in sprite-e
- Rezultat, življenja in zdravje
- Zvok in glasbo
- Upravljanje instanc in sob
- Pogled 3D (prvoosebno izrisovanje z raycast)
- Omrežje (večigralska igra prek LAN)
- micro:bit (simulirana ploščica: zaslon, gumbi, tipala, zvok, radio)

Glejte [Popolno Referenco Akcij](Full-Action-Reference_sl) za popolno dokumentacijo.

### Sobe
Igralni nivoji, kjer postavite instance objektov, nastavite ozadja in definirate igralno območje.

---

## Vizualno Programiranje z Blockly

PyGameMaker vključuje Google Blockly za vizualno programiranje. Bloki so organizirani v kategorije:

- **Dogodki** - Create, Step, Draw, Keyboard, Mouse
- **Gibanje** - Hitrost, smer, položaj, gravitacija
- **Časovniki** - Alarmi in zamiki
- **Risanje** - Oblike, besedilo, sprite-i
- **Rezultat/Življenja/Zdravje** - Sledenje stanja igre
- **Instanca** - Ustvarjanje in uničenje objektov
- **Soba** - Navigacija in upravljanje
- **Vrednosti** - Spremenljivke in izrazi
- **Zvok** - Predvajanje zvoka
- **Izhod** - Razhroščevanje in prikaz

---

## Možnosti Izvoza

### Windows EXE
Samostojne Windows izvedljive datoteke z uporabo PyInstaller. Na ciljnem računalniku ni potreben Python.

### Aplikacija macOS
Izvorni paketi `.app` za macOS prek PyInstaller.

### HTML5
Spletne igre v eni datoteki, ki delujejo v kateremkoli sodobnem brskalniku. Stisnjene z gzip za hitro nalaganje.

### Linux
Izvorne Linux izvedljive datoteke za okolja Python 3.10+.

### Kivy
Večplatformne aplikacije za mobilne naprave (iOS/Android) in namizje prek Buildozer.

---

## Struktura Projekta

```
ime_projekta/
├── project.json      # Konfiguracija projekta
├── backgrounds/      # Slike ozadij in metapodatki
├── data/             # Prilagojene podatkovne datoteke
├── fonts/            # Definicije pisav
├── objects/          # Definicije objektov (JSON)
├── rooms/            # Postavitve sob (JSON)
├── scripts/          # Prilagojene skripte
├── sounds/           # Zvočne datoteke in metapodatki
├── sprites/          # Slike sprite-ov in metapodatki
└── thumbnails/       # Ustvarjene sličice virov
```

---

## Vsebina Wikija

### Prednastavitve in Reference
- [Vodnik po Prednastavitvah](Preset-Guide_sl) - Pregled sistema prednastavitev
- [Prednastavitev za Začetnike](Beginner-Preset_sl) - Bistvene funkcije za nove uporabnike
- [Prednastavitev za Srednje](Intermediate-Preset_sl) - Dodatne funkcije
- [Referenca Dogodkov](Event-Reference_sl) - Popolna dokumentacija dogodkov
- [Referenca Akcij](Full-Action-Reference_sl) - Popolna dokumentacija akcij

### Napredne Funkcije
- [Pogled 3D](3D-View_sl) - Prvoosebno izrisovanje v slogu Doom (raycast)
- [Omrežje](Network_sl) - Večigralska igra prek LAN: gostiti/pridružiti se, skupne spremenljivke, omrežni avatarji
- [micro:bit](Microbit_sl) - Simuliran BBC micro:bit: zaslon LED, gumbi, tipala, zvok, radio
- [Večigralstvo z izmenjavo datotek](FileExchange_sl) - Potezna večigralska igra prek skupnega pogona, prijazna požarnim zidovom
- [Razširitve](Extensions_sl) - Dodatne akcije in izrisovalniki (kako se distribuirajo Pogled 3D, Omrežje, File Exchange Multiplayer in micro:bit)

### Vodniki
- [Spletni urejevalnik](Web-Editor_sl) - PyGameMaker v spletnem brskalniku, nič za namestiti (stopnji Junior in Začetnik): **[gabe1290.github.io/pythongm](https://gabe1290.github.io/pythongm/)**
- [Labirint 3, stopnja za stopnjo](Course-maze-3_sl) in [Labirint 3 z Blocklyjem](Course-maze-3-blockly_sl) - Tečaj v sedmih lekcijah na primeru »Labirint — Stopnja 3« (lekcije so v angleščini in francoščini)
- [Izdaja Junior: list za učence](Junior-Student-Handout_sl) in [vodnik za učitelje](Junior-Teacher-Guide_sl) - Uporaba poenostavljene izdaje Junior z učenci, starimi 8 do 9 let
- [Lekcija Junior: Moj prvi labirint](Junior-Maze-Lesson-Student_sl) in [vodnik za učitelje](Junior-Maze-Lesson-Teacher_sl) - 90-minutna lekcija, ki se konča z igro, izvoženo v eno datoteko HTML
- [Lekcija Junior: Labirint z zakladom](Junior-Treasure-Lesson-Student_sl) in [vodnik za učitelje](Junior-Treasure-Lesson-Teacher_sl) - Druga 90-minutna lekcija o labirintu: vrata, ključi, dragulji in bombe, izvoz v eno datoteko HTML
- [Urejevalnik Objektov](Urejevalnik_Objektov_sl) - Delo z igralnimi objekti
- [Urejevalnik Sob](Urejevalnik_Sob_sl) - Oblikovanje nivojev
- [Urejevalnik Sprite-ov](Sprite-Editor_sl) - Risanje in animiranje sprite-ov
- [Urejevalnik Kode](Code-Editor_sl) - Pisanje (in generiranje) pravega Pythona za objekt
- [Dogodki in Akcije](Dogodki_in_Akcije_sl) - Referenca igralne logike
- [Vizualno Programiranje](Vizualno_Programiranje_sl) - Uporaba Blockly blokov
- [Upravitelj Virov](Asset-Manager_sl) - Sledenje uporabe, Koš, iskanje neuporabljenih/osirotelih datotek
- [Izvoz Iger](Izvoz_Iger_sl) - Gradnja za različne platforme
- [Tipkovne Bližnjice](Keyboard-Shortcuts_sl) - Referenca bližnjic urejevalnika
- [Odpravljanje Težav](Troubleshooting_sl) - Pogoste težave in kje jih iskati
- [FAQ](FAQ_sl) - Pogosta vprašanja

### Vadnice
- [**Vadnice**](Tutorials_sl) - Vse vadnice na enem mestu
- [Kako Začeti](Zacetek_sl) - Prvi koraki s PyGameMaker
- [Ustvarite Svojo Prvo Igro](Prva_Igra_sl) - Vadnica korak za korakom
- [Vadnica Pong](Tutorial-Pong_sl) - Ustvarite klasično igro Pong za dva igralca
- [Vadnica Breakout](Tutorial-Breakout_sl) - Ustvarite klasično igro Breakout
- [Vadnica Sokoban](Tutorial-Sokoban_sl) - Ustvarite igro ugank s potiskanjem zabojev
- [Vadnica Labirint](Tutorial-Maze_sl) - Navigirajte skozi hodnike do izhoda
- [Vadnica Platformer](Tutorial-Platformer_sl) - Teci, skači in zbiraj kovance
- [Vadnica Lunarni Pristanek](Tutorial-LunarLander_sl) - Pristani plovilo na luni
- [Uvod v Ustvarjanje Iger](Getting-Started-Breakout_sl) - Celovita vadnica za začetnike

### Kje najdem...?

Dokumentacija PyGameMaker je razdeljena na tri mesta, vsako primerno za drugačno vrsto vprašanja:

| Če želite... | Poglejte tukaj |
|---|---|
| Poglobljeno spoznati koncept ali funkcijo (urejevalniki, dogodki, akcije, izvoz) | **Ta wiki** |
| Slediti vodeni lekciji, klik za klikom, znotraj aplikacije | Panel **Vodniki** v IDE (`Pomoč > Vodniki`) — 9-lekcijski učni načrt od prvega projekta do popolne igre z zmago/porazom |
| Razumeti določen primer projekta (`examples/`), ki je priložen PyGameMaker | Lasten **vodnik** tega primera — kliknite **📖 Vodniki po vzorcih** v zavihku Dobrodošli; vsak primer vsebuje `README.md` (preveden po jezikih), napisan posebej zanj |

---

## Prispevanje

Poročila o napakah, zahteve za funkcije in pull requesti so
dobrodošli na [sledilniku napak](https://github.com/Gabe1290/pythongm/issues).

---

## Licenca

Izvorna koda PyGameMaker je licencirana pod **licenco MIT**.  Ta dokumentacija je licencirana pod **CC BY 4.0**.

Gabriel Thullen, 2025-2026

---

## Povezave

- [GitHub Repozitorij](https://github.com/Gabe1290/pythongm)
- [Sledilnik Napak](https://github.com/Gabe1290/pythongm/issues)
- [Izdaje](https://github.com/Gabe1290/pythongm/releases)
