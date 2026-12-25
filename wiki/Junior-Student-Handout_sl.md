# PyGameMaker Junior: naredi svojo igro

*[Domov](Home_sl) | [Gradivo za učitelje](Teacher-Resources) (v angleščini)*

---

Ta list imej ob računalniku. Naredi vsak del in nato označi kvadratek.
Se je zataknilo? Najprej vprašaj soseda, nato učitelja ali učiteljico.

## 1. del: začni projekt

Ko se program zažene, vidiš tole:

![Okno PyGameMaker ob zagonu, z gumbom Nov projekt](images/junior/en/ide_welcome.png)

- [ ] Klikni **Nov projekt**.
- [ ] Svojemu projektu daj ime, na primer `MojaIgra`.
- [ ] Klikni **OK**.

## 2. del: tvoja orodja

Poglej na vrh okna:

![Orodna vrstica](images/junior/en/toolbar.png)

- **Nov**: začni igro
- **Odpri**: odpri igro, ki si jo shranil
- **Shrani**: shrani svojo igro. To delaj pogosto!
- **Zeleni trikotnik**: igraj svojo igro (ali pritisni **F5**)
- **Zelena kljukica**: deli svojo igro

Na levi so tvoji **viri**: sprite-i, objekti in sobe.

- **Sprite** je slika.
- **Objekt** v tvoji igri nekaj počne.
- **Soba** je stopnja (en zaslon tvoje igre).

## 3. del: nariši sprite

- [ ] Klikni **Viri > Ustvari sprite...**.
- [ ] Daj mu ime, na primer `spr_hero`.
- [ ] Izberi barvo in riši s svinčnikom.
- [ ] Klikni **Shrani**.

![Urejevalnik sprite-ov z okroglo oranžno risbo](images/junior/en/sprite_editor.png)

> TIP: Imena svojih sprite-ov začni s `spr_`.

## 4. del: objekt naj se premika v 4 smeri

- [ ] Klikni **Viri > Ustvari objekt...** in ga poimenuj `obj_hero`.
- [ ] Pri **Animacija** izberi svoj sprite.
- [ ] Dodaj 4 bloke **Tipkovnica** (Puščica levo, Puščica desno, Puščica gor, Puščica
      dol). V vsakega postavi **nastavi vodoravno hitrost na** ali **nastavi navpično
      hitrost na**: levo -4, desno 4, gor -4, dol 4.
- [ ] Dodaj **Tipkovnica: brez tipke** in nato **ustavi gibanje**, da se tvoj junak
      ustavi, ko se ničesar ne dotikaš.

![Bloki v objektu: po eden za vsako puščično tipko](images/junior/en/objet_blockly.png)

> TIP: Z desnim klikom na blok ga podvojiš ali izbrišeš. Blok **Puščica levo** podvoji
> trikrat, nato pa v vsaki kopiji spremeni samo tipko in število!

## 5. del: zgradi sobo in igraj

- [ ] Klikni **Viri > Ustvari sobo...** in jo poimenuj **room0**.
- [ ] Dvakrat klikni **room0** na seznamu **Sobe** na levi.
- [ ] Klikni svoj objekt na seznamu, nato klikni v sobo, da ga postaviš.

![Soba s postavljenim junakom](images/junior/en/salle_editeur.png)

- [ ] Pritisni **zeleni trikotnik** (ali **F5**), da igraš.

> TIP: Če želiš, lahko **room0** preimenuješ (desni klik > Preimenuj).

> DONE: Svoj sprite vidiš v igri in ga lahko premikaš.

## 6. del: deli svojo igro

- [ ] Klikni **Datoteka > Izvozi kot HTML5...**.
- [ ] Izberi mapo.
- [ ] Klikni **Da**, da jo odpreš v brskalniku.

Dobiš datoteko, ki se konča z `.html`. Pošlji jo prijatelju ali prijateljici: lahko jo igra!

## 7. del: BONUS: poberi sadje!

Tvoja igra že deluje. Če imaš še čas, dodaj točke!

- [ ] Ustvari sprite `spr_fruit` (majhen rdeč ali rumen krog).
- [ ] Ustvari objekt `obj_fruit` s tem sprite-om.
- [ ] Odpri **obj_hero** in dodaj dogodek **Ob trku z obj_fruit**.
- [ ] Vanj postavi 2 bloka: **Prištej k rezultatu 10** in **Uniči drugo instanco**.
- [ ] Dodaj dogodek **Pri risanju** z blokom **prikaži rezultat na x: 10 y: 10**.

![Bonus bloki: trk s sadežem (rezultat in uničenje) in risanje rezultata](images/junior/en/objet_blockly_bonus.png)

- [ ] Vrni se v **room0** in v sobo postavi 2 ali 3 `obj_fruit`.

![Soba z junakom in tremi postavljenimi sadeži](images/junior/en/salle_fruits.png)

- [ ] Pritisni **F5**: poberi sadje in zbiraj točke!

> DONE: Tvoj rezultat raste in sadež izgine, ko se ga dotakneš.

## Se je zataknilo?

| Kaj se zgodi | Poskusi tole |
|---|---|
| Moj objekt se ne premika | Je pod **Tipkovnica** kakšen blok? Je objekt v sobi? |
| Moj junak se nikoli ne ustavi | Dodaj **Tipkovnica: brez tipke** + **ustavi gibanje** |
| Svojega sprite-a ne vidim | Si sprite izbral v polju **Animacija**? |
| Nekaj sem pomotoma izbrisal | **Orodja > Obnovi izbrisane vire...** |
| Igra pokaže sivo okno | Malo počakaj in poskusi znova |
| Moj rezultat ne raste | Je dogodek trka pri **obj_hero** in je izbran pravi objekt? |

## Besede, ki jih moraš poznati

- **Sprite**: slika
- **Objekt**: stvar, ki izvaja dejanja
- **Soba**: stopnja (en zaslon tvoje igre)
- **Blok**: košček tvojega programa
- **Trk**: ko se dva objekta dotakneta
- **Rezultat**: tvoje točke

## Izzivi

- **Poskusi tole:** spremeni barvo svojega sadeža ali koliko točk je vreden.
- **Pojdi dlje:** dodaj drugo vrsto sadja, ki je vredna več točk.

## Razmisli

1. Čemu služi blok **Tipkovnica**?
2. Kakšna je razlika med sprite-om in objektom?
