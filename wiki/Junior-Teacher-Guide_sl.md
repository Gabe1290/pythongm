# PyGameMaker Junior: vodnik za učitelje

*[Domov](Home_sl) | [Gradivo za učitelje](Teacher-Resources) (v angleščini)*

---

## Kaj je Junior

Junior je poenostavljena izdaja PyGameMakerja za učence, stare približno 8 do 9 let. To je
isti program z istimi projektnimi datotekami kot druge izdaje. Le nekatere stvari skrije, zato
se projekt, ustvarjen v izdaji Junior, normalno odpre v izdajah Beginner, Advanced ali
Development, in obratno.

## Vklop

1. Odprite **Orodja > Nastavitve > Splošno > Izdaja IDE** in izberite **Junior**.
2. Kliknite OK in **znova zaženite IDE**. Videz, pisava in meniji se uveljavijo ob zagonu.
3. Za vrnitev ponovite korake in izberite drugo izdajo. Zato Nastavitve tudi v izdaji Junior
   ostanejo v meniju Orodja.

Opombe:
- **Skupni računalniki:** izdaja je nastavitev posameznega uporabnika. Če pripravljate veliko
  računalnikov, nastavite `"edition": "junior"` v `.pygamemaker/config.json` v domači mapi
  uporabnika.
- **Tema in pisava:** če je na računalniku kdo že spremenil temo ali pisavo v Nastavitvah, ima
  ta izbira prednost pred večjo pisavo in kontrastno temo izdaje Junior. Ponastavite ju tam,
  če je računalnik videti nespremenjen.
- **Vrstica blokov Blockly:** izbor blokov izdaje Junior velja za **nove** projekte. Obstoječi
  projekt obdrži izbor, s katerim je bil shranjen. Menjava izdaje v Nastavitvah uporabi izbor
  nove izdaje tudi za odprti projekt.

## Kaj vidijo učenci

| Področje | V izdaji Junior |
|---|---|
| Videz | Večja pisava, večje ikone v orodni vrstici, kontrastna tema |
| Meni Datoteka | Nov, Odpri, Shrani, Shrani kot, Zapri, Nedavni, **Izvozi kot HTML5**, Izhod |
| Meni Viri | Uvozi sprite, zvok, ozadje; **Ustvari sprite**, objekt, sobo |
| Meni Zgradi | **Testiraj igro** |
| Meni Orodja | Nastavitve, Obnovi izbrisane vire, Jezik |
| Urejevalnik objektov | **Samo Blockly.** Brez zavihka Seznam dogodkov in brez zavihka Urejevalnik kode |
| Vrstica Blockly | 46 blokov, natanko tisti, ki jih uporabljajo vodniki Junior |
| Desni klik v Blocklyju | Podvoji in Izbriši na blokih; Razveljavi, Uveljavi in Pospravi na delovni površini |
| Izvoz | Samo HTML5 |

Namenoma skrito: drugi izvozi (namizje, Android, Kivy, zip), uvoz iz GameMakerja, nastavitve
samodejnega shranjevanja, nastavitve projekta, Najdi in zamenjaj, skripti in pisave, paketi
objektov in sob, razhroščevanje in gradnja, nastavitev akcijskih blokov in vzdrževalna orodja.

Še vedno vidno: majhno podokno dogodkov »Privzeto« na levi v urejevalniku objektov. Prikazuje
dogodke, ki jih ustvari Blockly. Učenci ga lahko prezrejo.

## Predlagani potek ure (približno 60 minut)

| Čas | Dejavnost |
|---|---|
| 0-10 | Ogled: orodna vrstica, viri, gumb za igranje. V zavihku Dobrodošli odprite primer in pritisnite F5 |
| 10-25 | List za učence, deli 1 do 3: začeti projekt, nato narisati sprite |
| 25-45 | Dela 4 in 5: premikati objekt, zgraditi sobo, igrati |
| 45-55 | 6. del: izvoziti v HTML5 in odpreti v brskalniku |
| 55-60 | Predstavitev in vprašanja »Razmisli« kot izhodna kartica |

Za 45-minutno uro: deli 1 do 5, izvoz pa naslednjič.

**7. del (bonus, neobvezno): pobiranje sadja.** Za tiste, ki končajo prej: objekt `obj_fruit`,
ki ga junak pobere ob trku, z rezultatom na zaslonu. V zgornjih časih ni zajet. Ponudite ga
kot prosto delo, ko je 6. del končan, ali kot domačo nalogo, če zmanjka časa.

Naslednje lekcije: vodniki Junior v **Pomoč > Vodniki**: Uvod, Vaša prva igra, Klasični Pong,
Breakout, Zlivanje sadja, Košara s sadjem. Vsak ima svoj list za učence in svoj vodnik za
učitelje.

## Pogoste težave

| Znak | Vzrok in rešitev |
|---|---|
| Objekt se ne premika | Pod dogodkom ni bloka, ali objekt ni postavljen v sobo |
| Junak drsi brez konca | Potrebuje **Tipkovnica: brez tipke** z **ustavi gibanje** |
| Sprite ni viden | Objekt nima izbranega sprite-a |
| »Ime je že zasedeno« | Sprite s tem imenom že obstaja. Izbrati drugo ime |
| Ime je zavrnjeno | Uporabiti črke, številke in podčrtaje, brez presledkov in posebnih znakov |
| Pomotoma izbrisano | Orodja > Obnovi izbrisane vire |
| Sivo okno igre | Pogosto počasen računalnik ali računalnik z malo pomnilnika. Počakati in poskusiti znova |
| Rezultat ne raste (7. del) | Dogodek trka mora biti pri **obj_hero** (ne pri obj_fruit), z obj_fruit izbranim na seznamu |
| Izvožena igra potrebuje internet | Igre s Python kodo naložijo izvajalno okolje s spleta. Če program vpraša, izberite, da ga zapakira za uporabo brez povezave |
| Primer uporablja blok, ki ga učenci ne najdejo | Primeri lahko uporabljajo bloke zunaj izbora Junior. Vseeno delujejo; tega bloka le ni mogoče dodati znova |

## Omejitve, ki jih je dobro poznati

- Učenci ne morejo dodati blokov, ki jih ima izdaja Beginner, Junior pa ne, na primer Nastavi
  gravitacijo, Če trk in Premor, tudi če jih primer uporablja.
- Sprite se začne z velikostjo 32 krat 32 pikslov. V urejevalniku sprite-ov ga lahko povečate.
- HTML5 je edini način deljenja. Če potrebujete drugo obliko, preklopite na izdajo Beginner in
  uporabite **Zgradi > Izvozi igro...**.

## Preverjanje dela

Prosite vsakega učenca, naj vam pokaže: sprite, ki ga je narisal sam, objekt, ki se premika,
sobo in izvoženo datoteko `.html`, ki deluje v brskalniku.
