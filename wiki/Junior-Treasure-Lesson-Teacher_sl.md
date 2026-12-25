# Labirint z zakladom (izdaja Junior): vodnik za učitelje

*[Domov](Home_sl) | [Gradivo za učitelje](Teacher-Resources) (v angleščini)*

**Prenos:** [Začetni projekt](downloads/Junior-Treasure-Starter.zip) · [Dokončan projekt](downloads/Junior-Treasure-Finished.zip)

---

## Na kratko

| | |
|---|---|
| Starost | 8–9 let, izdaja **Junior** PyGameMakerja |
| Čas | 90 minut. To je druga ura o labirintu: če lahko, najprej izvedite »Moj prvi labirint« |
| Učenci naredijo | Labirint z zakladom: narišejo junaka, ustvarijo objekte, zgradijo labirint z vrati, dragulji, ključem, srcem in bombami, ga sprogramirajo in izvozijo v eno datoteko `.html` |
| Potrebujete | PyGameMaker v načinu Junior, začetni projekt, brskalnik. Za igranje te igre **ni** treba biti povezan z internetom |
| Učni list | Labirint z zakladom Junior: učni list (enega za vsakega učenca) |

Cela ura uporablja samo bloke, ki so v paleti blokov Junior. Dokončano igro smo zagnali v
pravem igralnem pogonu, jo izvozili in odigrali v brskalniku, da smo preverili vsako
mehaniko.

> INFO: Za 8- do 9-letnike je ta ura v 90 minutah zahtevna. Če razred napreduje počasi, se
> ustavite po 5b (dragulji) in preostanek dokončajte naslednjič. Prednostni vrstni red je
> naveden v načrtu ure.

## Pred uro (15 minut, enkrat)

1. **Vklopite način Junior** na vsakem računalniku: Orodja > Nastavitve > Splošno >
   Izdaja IDE > Junior, nato znova zaženite IDE.
2. **Kopirajte začetni projekt** (`Junior-Treasure-Starter.zip`, s strani wikija ali iz
   `wiki/downloads/`) in ga razširite, tako da ima vsak učenec mapo **Treasure Maze**.
3. **Enkrat sami izvedite uro.** Dokončana različica za primerjavo je v
   `Junior-Treasure-Finished.zip`.
4. **Za izvoz uporabite nov PyGameMaker.** Starejše različice izvoza HTML5 niso podpirale
   bloka »Uniči vse instance objekta«, zato je ključ v brskalniku izginil, ne da bi odprl
   vrata. To je bilo popravljeno skupaj s to uro.
5. **Odločite, kako bo igra prišla na telefon** (glejte »Igranje na telefonu«).
6. Natisnite učni list ali ga pokažite na drugem zaslonu.

## Kaj vsebuje začetni projekt

- **Sedem pripravljenih slik**: `spr_wall`, `spr_door`, `spr_gem`, `spr_key`, `spr_heart`,
  `spr_bomb`, `spr_goal`.
- **`obj_wall`** s spriteom `spr_wall`, **še ne Trdno**. Potreben je, ker je iz njega
  zgrajen rob sobe. Učenci označijo Trdno v 3. delu.
- **`room0`**: 960 krat 640 pikslov (30 krat 20 polj), mreža 32 pikslov, rob je zgrajen,
  notranjost prazna.

Učenci narišejo samo junaka. Vse drugo sami ustvarijo, zgradijo in sprogramirajo.

## Velikost okna (če učenec potrebuje večje igrišče)

Okno igre je natanko tako veliko kot soba. »Moj prvi labirint« ima majhno sobo (640 krat 416
pikslov, 20 krat 13 polj); ta ura ima večjo sobo (960 krat 640 pikslov, 30 krat 20 polj), ki
ima prostor za daljši labirint, širše hodnike in več predmetov. Učenci velikosti okna nikoli
ne nastavljajo sami in učni list je ne omenja.

Če učenec prosi za večje okno:

- **Najpreprostejši odgovor:** večja soba je prav soba tega začetnega projekta. Učenec, ki je
  končal »Moj prvi labirint« in se mu je zdel utesnjen, lahko naslednjič preprosto naredi to
  uro.
- **Obstoječe sobe ne povečajte kar tako.** Zidovi roba so postavljeni polje za poljem, zato
  bi imela večja soba odprt rob, ki ga je treba najprej dograditi, sicer junak skozenj uide
  iz labirinta.
- **Vsak hodnik naj ostane širok dve polji**, ne glede na velikost sobe.
- **Na telefonu** se izvožena stran pomanjša na širino zaslona, zato večja soba pomeni manjšo
  sliko. Stran smo preizkusili v brskalniku velikosti telefona na računalniku, ne na pravem
  telefonu, zato poskusite, preden obljubite širšo sobo; če jo naredite precej širšo, bosta
  junak in predmeti težko vidni in težko vodljivi.

## Načrt ure (90 minut)

| Čas | Del | Kaj se dogaja | Če vam zmanjkuje časa |
|---|---|---|---|
| 0-5 | Ogrevanje | Odigrajte dokončano igro. Vprašajte: iz katerih delov je sestavljena? | Izpustite pogovor |
| 5-10 | 1. Odpiranje | Odprite začetni projekt, poglejte vire, F5 | |
| 10-20 | 2. Junak | »Ustvari sprite«, narišite junaka | Dajte pripravljenega junaka iz dokončanega projekta |
| 20-32 | 3. Objekti | Zidovom označite Trdno, ustvarite 7 objektov | Delo v parih: eden bere tabelo, drugi klika |
| 32-47 | 4. Labirint | Narišite zidove, postavite vrata, ključ, dragulje, bombe, srce, cilj, junaka | Dajte pripravljeno sobo |
| 47-55 | 5a. Junak | Sedem vrstic blokov | **Prednost 1** |
| 55-59 | 5b. Dragulji | Točke, nato izginejo | **Prednost 1** |
| 59-63 | 5c. Ključ | Uniči vsa vrata | Prednost 2 |
| 63-66 | 5d. Srce | Eno življenje več | Prednost 3: najprej izpustite |
| 66-72 | 5e. Bombe | Izgubi življenje, vrni se na začetek | Prednost 2 |
| 72-78 | 5f. Cilj | Vprašanje »ni več draguljev« | **Prednost 1** |
| 78-80 | 5g. Konec igre | Drug dogodek: Ni več življenj | Prednost 3: najprej izpustite |
| 80-87 | 6. Izvoz | Izvoz v HTML5, odpiranje v brskalniku | Naredite kot prikaz za razred |
| 87-90 | Zaključek | Zamenjajte in igrajte; vprašanja »Razmisli« | |

Če je časa malo, pojdite od 5b naravnost na 5f: junak, dragulji in cilj že dajo dokončano
igro. Nato dodajte ključ, bombe, srce in konec igre v tem vrstnem redu.

## Potek ure in pogoste težave

**2. del, junak.** »Ustvari sprite« odpre prazno sliko 32 krat 32 pikslov. Območje trka sledi
narisanim (neprozornim) pikslom, zato je junak, ki zapolni ves kvadrat, največji, junak s
praznimi robovi pa laže zdrsne skozi hodnike. V hodnikih, širokih dve polji, delujeta oba.

**3. del, objekti.** Skupaj je osem objektov. Trdna sta samo zid in vrata.

> INFO: V tej igri junaka ustavijo **vrstice trka**, ne oznaka Trdno: sam trden zid ga ne
> ustavi (preizkušeno: junak gre skozenj). Vseeno prosimo za Trdno, ker je to prava nastavitev
> za zidove in vrata in je od nje odvisnih nekaj drugih blokov, na primer Odbij se.

**4. del, labirint.**

- **Dve polji široko.** Junak se ustavi tam, kjer spustite tipko, ne na mreži. V hodniku,
  širokem eno polje, je lahko nekaj pikslov zamaknjen in se zatakne. Vzorčni labirint ima
  hodnike, široke dve ali tri polja; test ga prehodi z junakom, zamaknjenim od mreže do 16
  pikslov.
- **Vrata** so stolpec objektov vrat čez hodnik, tako široka kot hodnik. Učenci pogosto
  postavijo samo enega in pustijo režo: junak gre okrog.
- **Ključ mora biti prvi.** Do njega je treba priti, ne da bi šli mimo vrat. Preden si učenci
  izmenjajo labirinte, preverite vsakega.
- **Bombe** postavite ob rob hodnika, nikoli čezenj. V vzorčnem labirintu je vsaka bomba v
  zunanji vrsti hodnika, širokega tri polja.

**5. del, programiranje.**

- 5a, junak: kot v »Mojem prvem labirintu«. Brez dveh vrstic **trka** gre junak skozi zidove
  in vrata.
- 5b, dragulji: delo opravi dragulj: *ob trku z obj_hero: Prištej k rezultatu 10, Uniči to
  instanco*.
- 5c, ključ: **Uniči vse instance objekta** obj_door odstrani vsa vrata v sobi. Nato **Uniči
  to instanco** odstrani ključ.
- 5e, bombe: dogodek je pri **junaku**, zato **Uniči drugo instanco** pomeni bombo. Štirje
  bloki se izvedejo po vrsti: izgubi življenje, bomba izgine, ustavi se, vrni se domov. Brez
  **ustavi gibanje** se junak premika naprej, če je tipka še pritisnjena.
- 5f, cilj: blok **Če** vpraša, koliko draguljev je (*število objektov obj_gem == 0*). Bloki v
  njegovem mestu **potem** se izvedejo, ko je odgovor da, bloki v mestu **sicer**, ko je
  odgovor ne. To je edina nova zamisel ure: vzemite si čas. Polje za objekt v bloku je na
  začetku prazno; učenci na njegovem seznamu izberejo `obj_gem`.
- 5g, konec igre: blok **Drug dogodek** ima spustni seznam; izberite **Ni več življenj**.
  **Znova zaženi igro** začne vse od začetka: rezultat 0, 3 življenja, vrnejo pa se tudi vsi
  dragulji, vrata, ključ, srce in bombe (preizkušeno v igralnem pogonu in v brskalniku).

## Izvoz

»Datoteka > Izvozi kot HTML5« odpre običajno okno za shranjevanje z že vpisanim imenom
projekta, nato ponudi, da igro odpre v brskalniku. Rezultat je **ena datoteka** (`.html`). Ta
igra nima kode Python, zato za igranje ni treba biti povezan z internetom. Vrstica nad igro
prikazuje **Score** in **Lives**, ki ju ta igra res uporablja.

## Igranje na telefonu

Kaj vemo:

- Izvožena stran prepozna zaslon na dotik in takrat pod igro prikaže štiri gumbe s
  puščicami. Dokler je gumb pritisnjen, se junak premika. To smo preizkusili v brskalniku
  velikosti telefona na računalniku, **ne na pravem telefonu**.
- Stran igre je narejena za ozke zaslone in se pomanjša, da se prilega.
- Vsako mehaniko te igre (dragulji, ključ in vrata, srce, bombe, cilj, konec igre) smo
  preverili v brskalniku brez okna, tako da smo junaka pripeljali do vsakega predmeta.

Na kaj morate misliti:

- **Kako datoteko spraviti na telefon.** Telefoni datoteke `.html` iz svojega pomnilnika
  pogosto ne znajo odpreti (zlasti iPhone). Zanesljiva pot je, da datoteko postavite na
  **spletni naslov** (šolsko spletno mesto ali brezplačno gostovanje) in ta naslov odprete na
  telefonu. Tega tukaj nismo preizkusili.
- **Hitrost na hitrem zaslonu.** Izvožena igra naredi 60 korakov na sekundo pri vsaki
  osvežitveni frekvenci zaslona, zato se junak premika enako na telefonu s 60, 90 ali 120 Hz.
  (Starejši izvozi so naredili korak ob vsaki osvežitvi zaslona in so na hitrem zaslonu
  tekli do dvakrat hitreje: staro datoteko izvozite znova.) Preizkušeno na simuliranem
  zaslonu od 30 do 144 Hz, ne na pravem telefonu.

## Diferenciacija

- **Potrebna je podpora:** začnite s pripravljeno sobo in spreminjajte samo zidove ali
  ponovite natisnjen labirint. Naredite samo prednosti 1 in 2.
- **Za tiste, ki želijo naprej:** drugi ključ in druga vrsta vrat, dragulj, skrit za vrati,
  ali več točk za nekatere dragulje. Vse to uporablja bloke iz palete Junior.

## Ocenjevanje

Prosite vsakega učenca, naj pokaže: junaka, ki ga je narisal, labirint, ki ga je mogoče
prehoditi, vsaj tri delujoče mehanike (na primer dragulje, vrata s ključem in bombo) in
izvoženo datoteko `.html`, ki deluje v brskalniku. Tri vprašanja »Razmisli« so primerna kot
izstopni listek.

## Odpravljanje težav

| Znak | Vzrok in rešitev |
|---|---|
| Junak gre skozi zidove ali vrata | Junaku manjka vrstica trka (**Ob trku z** obj_wall ali obj_door, **ustavi gibanje**) |
| Junak se zatakne v hodniku | Hodnik je širok eno polje. Razširite ga |
| Ključ ne naredi nič | Manjka **Uniči vse instance objekta** obj_door ali je izbran napačen objekt |
| Vrat ni mogoče odpreti | Ključ je za vrati. Prestavite ga |
| Cilj vedno pravi »Najprej poberi vse dragulje!« | Dragulj je na nedosegljivem mestu ali število v bloku **Če** ni 0 |
| Cilj takoj da zmago | Bloka **Če** ni ali njegov objekt ni obj_gem (polje je na začetku prazno) |
| Bomba ne naredi nič | Dogodek mora biti pri junaku: **Ob trku z** obj_bomb |
| Junak ne more mimo bombe | Bomba zapira ves hodnik. Prestavite jo ob rob |
| V brskalniku vrata po ključu ostanejo | Stara različica izvoza. Posodobite PyGameMaker in izvozite znova |
| Sivo okno igre | Počasen računalnik ali malo pomnilnika. Počakajte in poskusite znova |
| Nekaj je izbrisano | Orodja > Obnovi izbrisane vire |
