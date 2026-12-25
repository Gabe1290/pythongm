# Moj prvi labirint (izdaja Junior): vodnik za učitelje

*[Domov](Home_sl) | [Gradivo za učitelje](Teacher-Resources) (v angleščini)*

**Prenos:** [Začetni projekt](downloads/Junior-Maze-Starter.zip) · [Dokončan projekt](downloads/Junior-Maze-Finished.zip)

---

## Na kratko

| | |
|---|---|
| Starost | 8 do 9 let, z izdajo **Junior** programa PyGameMaker |
| Čas | 90 minut |
| Učenci naredijo | Labirint na enem zaslonu: narisati junaka in cilj, premikati junaka s puščicami, ustaviti se ob zidovih, zmagati pri cilju, izvoziti v eno datoteko `.html` |
| Potrebno | PyGameMaker v načinu Junior, začetni projekt, spletni brskalnik. Za igranje te igre internet **ni** potreben |
| List za učence | Labirint Junior: list za učence (eden za vsakega učenca) |

Vsa lekcija uporablja samo bloke, ki so v vrstici blokov izdaje Junior. Dokončano igro smo
za preverjanje zagnali v pravem igralnem pogonu, jo izvozili in odigrali v brskalniku.

## Pred uro (15 minut, enkrat)

1. **Vklopite način Junior** na vsakem računalniku: Orodja > Nastavitve > Splošno >
   Izdaja IDE > Junior, nato znova zaženite IDE.
2. **Kopirajte začetni projekt** (`Junior-Maze-Starter.zip`, s strani wikija ali iz
   `wiki/downloads/`) in ga razpakirajte, da ima vsak učenec mapo z imenom **My Maze**.
3. **Lekcijo enkrat naredite sami.** Dokončana različica za primerjavo je v
   `Junior-Maze-Finished.zip`.
4. **Odločite se, kako bo igra prišla na telefon** (glejte »Igranje na telefonu« spodaj).
   To naredite pred uro, ne po njej.
5. Natisnite list za učence ali ga pokažite na drugem zaslonu.

> INFO: Če je bila na računalniku v Nastavitvah kdaj izbrana druga tema ali druga pisava,
> večja pisava izdaje Junior ne velja. Tam ju ponastavite.

## Kaj vsebuje začetni projekt

Rjavo sliko zidu (`spr_wall`), objekt zidu z oznako **Trdno** (`obj_wall`) in prazno sobo
640 krat 416 pikslov (`room0`) z že zgrajenim robom. Učenci narišejo svojega junaka in svoj
cilj ter naredijo ostalo. Soba ima mrežo 32 pikslov in pripenjanje na mrežo je vklopljeno.

**Velikost okna.** Okno igre je natanko tako veliko kot soba, ki je tu namenoma majhna (640
krat 416 pikslov, 20 krat 13 polj), da je mogoče ves labirint zgraditi in preveriti v eni uri.
Če učenec želi večje igralno polje, sobe ne raztegnite (zidovi roba bi na novi strani ostali
odprti); napotite ga na naslednjo lekcijo, »Labirint z zakladom«, katere začetna soba meri
960 krat 640 pikslov.

## Načrt ure (90 minut)

| Čas | Del | Kaj se dogaja | Če zamujate |
|---|---|---|---|
| 0-10 | Ogrevanje | Pokažite dokončano igro (zaigrajte jo, najbolje na telefonu). Vprašajte: kaj potrebuje? Junaka, zidove, cilj | Pogovor izpustite |
| 10-15 | 1. Odpiranje | Odpreti začetni projekt, pritisniti F5 | |
| 15-30 | 2. Sprite-i | Dvakrat Ustvari sprite (junak, cilj) | Dajte jim risbe iz dokončanega projekta |
| 30-50 | 3. Junak | Ustvari objekt, šest vrstic Blockly | Prvo vrstico pokažite na tabli, učenci jo ponovijo |
| 50-60 | 4. Cilj | En objekt, dva bloka | |
| 60-80 | 5. Labirint | Narisati zidove, postaviti junaka in cilj, preizkusiti | Dajte že narejen labirint: odprite sobo dokončanega projekta |
| 80-88 | 6. Izvoz | Izvoziti kot HTML5, odpreti v brskalniku | Izvoz naredite kot prikaz za razred |
| 88-90 | Zaključek | Zamenjati in igrati; vprašanja »Razmisli« | |

Deli 2 do 4 so za vse enaki. V 5. delu učenci pokažejo ustvarjalnost, zato ta čas zaščitite.

## Potek in pogoste težave

**2. del, risanje.** Ustvari sprite odpre prazno sliko 32 krat 32 pikslov v urejevalniku
sprite-ov. Učence opomnite, naj v urejevalniku kliknejo Shrani. Ime sprite-a, ki že obstaja,
prikaže sporočilo »Ime je že zasedeno«, namesto da bi kaj prepisalo.

**3. del, junak.** Šest dogodkov: štiri držane puščice, brez tipke in trk z `obj_wall`.
Vrstice je mogoče kopirati: učenci uporabijo desni klik > Podvoji in spremenijo tipko in
število.

- Brez **brez tipke** se junak nikoli ne ustavi.
- Brez vrstice **trka** gre junak naravnost skozi zidove: to, da je zid Trdno, ga samo po
  sebi ne ustavi (preverjeno: zapustil je sobo). Zid naredi za zid šele vrstica trka z
  **ustavi gibanje**.
- Hitrost 4 premakne junaka za 4 piksle na korak, 60 korakov na sekundo.

**4. del, cilj.** Objekt cilja vsebuje logiko zmage: *ob trku z obj_hero: Prikaži
sporočilo, nato Znova zaženi sobo*. Sporočilo lahko pove karkoli, ločila niso težava.

**5. del, labirint.**

- **Dve polji široko.** To je najpomembnejše pravilo. Junak se ustavi tam, kjer se tipka
  spusti, ne na mreži. V hodniku, širokem eno polje, se lahko znajde nekaj pikslov ob strani
  in se zagozdi. Vsi hodniki referenčnega labirinta so široki dve polji, in test ga odigra z
  junakom, ki je do 24 pikslov zamaknjen od mreže, in vedno pride do cilja.
- Če držite gumb miške in vlečete, narišete vrsto zidov. Klik postavi enega.
- Pred menjavo preverite, da je labirint mogoče rešiti.
- Junaka in cilj postavite znotraj roba, na prazna polja.

## Izvoz

Datoteka > Izvozi kot HTML5 odpre običajno okno za shranjevanje, v katerem je ime projekta že
vpisano, nato pa ponudi, da igro odpre v brskalniku. Rezultat je **ena datoteka** (`.html`).
Ta igra nima kode Python, zato za igranje ne potrebuje interneta. Nad igro okno prikazuje
**Score** in **Lives**; ta labirint ju ne uporablja, učenci pa morda vprašajo. Lahko ju
prezrete.

## Igranje na telefonu

Kar vemo:

- Izvožena stran prepozna zaslon na dotik in takrat pod igro prikaže štiri gumbe s
  puščicami. Ko držite gumb, se junak premika. To je bilo preverjeno v brskalniku velikosti
  telefona na računalniku, **ne na pravem telefonu**.
- Stran igre je narejena za ozke zaslone in se pomanjša, da se prilega.

Na kaj se pripraviti:

- **Kako datoteko spraviti na telefon.** Telefoni pogosto ne morejo odpreti datoteke `.html`
  iz svojega pomnilnika (predvsem iPhoni). Zanesljiva pot je, da datoteko postavite na
  **spletni naslov** (spletni prostor šole ali brezplačno gostovanje) in ta naslov odprete na
  telefonu. Tega tukaj nismo preizkusili.
- **Hitrost na hitrem zaslonu.** Izvožena igra naredi 60 korakov na sekundo ne glede na
  frekvenco zaslona, zato se junak na telefonu s 60, 90 ali 120 Hz premika enako hitro.
  (Starejši izvozi so naredili en korak ob vsaki osvežitvi zaslona in so bili na hitrem
  zaslonu do dvakrat hitrejši: staro datoteko izvozite znova.) Preverjeno s simuliranim
  zaslonom od 30 do 144 Hz, ne na pravem telefonu.

## Diferenciacija

- **Potrebuje podporo:** začeti iz sobe dokončanega projekta in spremeniti samo zidove, ali
  prerisati natisnjen labirint.
- **Za nadaljevanje:** dodati kovance, ki dajejo točke (vodnik 2, »Vaša prva igra«, uči
  bloke za rezultat), ali drugi cilj. Oboje uporablja bloke iz vrstice izdaje Junior.

## Ocenjevanje

Prosite vsakega učenca, naj pokaže: sprite, ki ga je narisal sam, junaka, ki se premika in
ustavi ob zidovih, labirint, ki ga je mogoče rešiti, in izvoženo datoteko `.html`, ki deluje v
brskalniku. Tri vprašanja »Razmisli« so primerna kot izhodna kartica.

## Odpravljanje težav

| Znak | Vzrok in rešitev |
|---|---|
| Junak se ne premika | Junak ni postavljen v sobo, ali manjkajo vrstice s puščicami |
| Junak gre skozi zidove | Junaku manjka vrstica trka (**Ob trku z** obj_wall, **ustavi gibanje**) |
| Junak se zatakne v hodniku | Hodnik je širok eno polje. Razširiti ga |
| Pri cilju se nič ne zgodi | Cilj potrebuje dogodek trka z `obj_hero` |
| »Zmagal si!« se ponavlja | Prikazati bi se moralo enkrat, nato se soba znova zažene. Preverite, da je **Znova zaženi sobo** pod istim dogodkom |
| Sivo okno igre | Počasen računalnik ali malo pomnilnika. Počakati in poskusiti znova |
| Nekaj izbrisano | Orodja > Obnovi izbrisane vire |
