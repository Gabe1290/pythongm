# Večigralstvo z izmenjavo datotek

*[Domov](Home_sl) | [Omrežje](Network_sl) | [Razširitve](Extensions_sl)*

---

PyGameMaker lahko projekt spremeni tudi v **večigralsko igro na poteze, ki svoje
stanje izmenjuje prek datotek na skupnem pogonu**, namesto prek žive omrežne
povezave. To je dobra izbira za šolo, kjer neposredno povezavo med računalniki
pri [večigralstvu LAN](Network_sl) blokira požarni zid (pogosto pri upravljanem
omrežnem profilu »Javno«), skupni pogon razreda pa je že odprt za vse
računalnike. To zagotavlja razširitev **Večigralstvo z izmenjavo datotek** (glejte
[Razširitve](Extensions_sl)).

Priloženi primer **`fichier_1`, »Izmenjava datotek — Križci in krožci«** je
popoln primer, ki ga lahko igrate: igralca se izmenjujeta na potezi, vsaka poteza
se zapiše v datoteko na skupnem pogonu in jo prebere drugi računalnik. Na obeh
računalnikih kliknite **Testiraj igro**, nato pritisnite **H**, da na enem
gostite, in **J**, da se na drugem pridružite.

Danes podprto: izvoz za **namizje** (pygame), kot gostitelj ali kot odjemalec, in
izvoz **Kivy/Android**, prav tako kot gostitelj ali kot odjemalec (seja je samo
branje in pisanje datotek, zato telefon zmore oboje). Na telefonu dve stvari
ostajata samo za namizje: zaslon čakalnice (`show_lobby` se prezre) in
`folder="auto"` (mapo navedite v dejanju). Za HTML5 in za to, kar omejuje
telefon, glejte »Zakaj ne vsi izvozi« spodaj.

---

## V čem se razlikuje od večigralstva LAN

[Večigralstvo LAN](Network_sl) približno 60-krat na sekundo preverja živo
povezavo prek vtičnice — odlično za skupnega avatarja, ki se gladko premika po
sobi, vendar potrebuje neposredno povezavo med računalniki, ki jo nekatera šolska
omrežja povsem blokirajo.

Večigralstvo z izmenjavo datotek namesto tega bere in piše majhne datoteke na
skupnem omrežnem pogonu — istem pogonu, ki ga oba računalnika že uporabljata za
lastne datoteke in ki skoraj vedno ostane odprt, tudi ko neposredne povezave med
računalniki niso. Novo potezo preverja približno enkrat na sekundo, ne enkrat na
sličico, ker lahko pravo branje ali pisanje na omrežnem pogonu traja od nekaj
milisekund do veliko dlje, odvisno od šolskega strežnika — gladko neprekinjeno
gibanje tako ni mogoče, le igra **na poteze**: kviz, križci in krožci, potapljanje
ladjic, igra pogajanja — karkoli, kjer en igralec ukrepa in nato počaka na druge.

**Večigralstvo LAN uporabite, ko** želite avatarje, ki se premikajo v živo.
**Večigralstvo z izmenjavo datotek uporabite, ko** zadoščajo poteze in morate
obiti šolski požarni zid.

---

## Od kod ideja

Izmenjava stanja igre prek datotek namesto prek žive povezave ni nova ideja —
tako je delovala cela zvrst večigralskih iger, preden so bile stalne internetne
povezave običajne:

- **Igre po pošti (in kasneje po e-pošti)**, ki segajo desetletja nazaj, so
  pravi izvor: človeški ali računalniški »sodnik« je zbral potezo, ki jo je vsak
  igralec poslal po pošti, jih obdelal skupaj in razposlal rezultate. Nihče ni
  moral biti hkrati na zvezi — niti buden.
- **VGA Planets** (1992) in **Stars!** (1995), dve klasični strateški igri za
  DOS/Windows, sta prav ta postopek avtomatizirali: poteza vsakega igralca je
  ustvarila majhno datoteko, program »gostitelj« je datoteke vseh združil v
  rezultat za naslednjo potezo, igralci pa so si datoteke izmenjevali na
  disketah, prek modema in kasneje po e-pošti — datoteka *je bila* ves protokol.
- »Door« igre na modemskih BBS-jih, kot sta *Trade Wars 2002* in *Legend of the
  Red Dragon*, so uporabljale podobno idejo — poteza vsakega igralca se je
  shranila in jo je kasneje, kadarkoli, prebral tisti, ki jo je potreboval,
  namesto da bi morali biti vsi povezani hkrati.

Večigralstvo z izmenjavo datotek prenese isto osnovno idejo na skupni pogon
razreda, pri čemer igri obeh igralcev že tečeta hkrati: **poteza vsakega igralca
je njegova lastna datoteka in dva igralca nikoli ne pišeta v isto datoteko** —
zato nikoli ni tekme, ki bi vas skrbela; enako zaščito so imele stare igre po
pošti zastonj, ker se je pismo vedno bralo eno za drugim.

---

## Kako deluje

- En igralec pokliče **Gosti igro (izmenjava datotek)** in navede skupno mapo,
  do katere prideta oba računalnika. Ta računalnik postane **gostitelj** in sodnik
  igre (`global.player_id` postane `0`).
- Drugi igralci pokličejo **Pridruži se igri (izmenjava datotek)** z isto mapo.
  Če gostitelj ni dosegljiv, **se igra nadaljuje za enega igralca**, enaka
  obljuba kot pri [večigralstvu LAN](Network_sl). `global.player_id` dodeli
  gostitelj (`1`, `2`, ...).
- V vsakem krogu vsak igralec zapiše svojo potezo v svojo datoteko in pokliče
  **Končaj potezo (izmenjava datotek)** — tudi igralec, ki izpusti in nima nič
  pripravljenega, jo mora poklicati, da se krog takoj razreši, namesto da čaka do
  konca roka. Ko ima gostitelj potezo vsakega pričakovanega igralca (ali rok
  poteče), objavi novo stanje igre, ki ga preberejo vsi.
- Identiteto igralca in stanje kroga lahko vedno preberete kot globalne
  spremenljivke: `global.is_host`, `global.player_id`, `global.player_count`,
  `global.round_number` (začne se pri **1**, ne pri 0), `global.turn_ready`,
  `global.waiting_for_players`.
- Skupno spremenljivko, nastavljeno z **Nastavi skupno spremenljivko (izmenjava
  datotek)**, je mogoče *povsod* brati kot `global.<name>` — vendar šele, ko
  gostitelj objavi naslednji krog, ne takoj kot pri [večigralstvu
  LAN](Network_sl). Tudi vaša lastna sprememba se na vašem zaslonu ne pokaže
  prej. **Nenastavljena skupna spremenljivka ima vrednost `0`**, ne prazen niz —
  preverite `global.<name> != 0`, da vprašate »ali je že nastavljena?«.

---

## Dejanja

| Dejanje | Kaj naredi |
|---------|------------|
| **Gosti igro (izmenjava datotek)** | Postanite gostitelj; ustvarite ali prevzemite skupno mapo igre. |
| **Pridruži se igri (izmenjava datotek)** | Povežite se s skupno mapo gostitelja. |
| **Zapusti igro (izmenjava datotek)** | Nehajte igrati; datotek drugih igralcev se ne dotakne. |
| **Nastavi skupno spremenljivko (izmenjava datotek)** | Pripravite spremenljivko za objavo z vašo naslednjo potezo. |
| **Preberi skupno spremenljivko (izmenjava datotek)** | Kopirajte skupno spremenljivko v globalno (za izračun). |
| **Končaj potezo (izmenjava datotek)** | Kot svojo potezo oddajte vse, kar je pripravljeno v tem krogu. |
| **Pošlji omrežno sporočilo (izmenjava datotek)** | K vaši naslednji potezi pripnite majhen lasten dogodek. |

Vsi parametri so v [Celotnem pregledu dejanj](Full-Action-Reference_sl).

## Dogodki

| Dogodek | Sproži se, ko |
|---------|---------------|
| **Datotečna seja začeta** *(File Session Started)* | Odjemalec konča povezovanje s skupno mapo gostitelja. |
| **Igralec se je pridružil (datoteke)** *(Player Joined (Files))* | Zahteva novega igralca je sprejeta. `global.network_sender` / `global.network_player_name` ga določata. |
| **Krog končan** *(Round Resolved)* | Gostitelj je objavil stanje novega kroga in ta računalnik ga je prebral. |
| **Igralec je izpustil krog** *(Player Skipped Round)* | Poteza igralca ni bila oddana, preden je potekel čas čakanja kroga. |
| **Omrežno sporočilo (izmenjava datotek)** *(Network Message (File Exchange))* | Prispe **Pošlji omrežno sporočilo (izmenjava datotek)** — `global.network_event` / `global.network_data` / `global.network_sender`. |
| **Datotečna seja izgubljena** *(File Session Lost)* | Skupne mape ni več mogoče brati (pogon odklopljen, dovoljenja spremenjena). |

Imena v oklepajih prikazuje seznam dogodkov v urejevalniku objektov; slovenska imena prikazuje blok dogodka v Blocklyju.

---

## Najmanjša poteza križcev in krožcev (kroge razreši gostitelj)

V objektu, ki upravlja sobo:

- **Ustvari:** `Gosti igro (izmenjava datotek)` s skupno mapo, če je to učiteljev
  računalnik, sicer `Pridruži se igri (izmenjava datotek)` z isto mapo — nato
  takoj tam enkrat zabeležite `my_mark` (»X« za gostitelja, »O« za tistega, ki se
  je pridružil).
- Ob kliku na polje, samo če je ta igralec na potezi: `Nastavi skupno
  spremenljivko (izmenjava datotek)`, ki izbrano polje zapiše kot `my_mark`, nato
  `Končaj potezo (izmenjava datotek)`.
- V vsakem krogu, ko *niste* na potezi, prav tako pokličite `Končaj potezo
  (izmenjava datotek)` brez česar koli pripravljenega — »izpust« —, da se krog
  takoj nadaljuje, namesto da čaka do konca roka.
- **Krog končan:** znova narišite ploščo iz objavljenih skupnih spremenljivk
  (ob upoštevanju zgornjega preverjanja `!= 0` za prazna polja) in preverite, ali
  je kdo zmagal.

Priloženi primer **`examples/fichier_1`** (»Izmenjava datotek — Križci in
krožci«) to pokaže v celoti, s preverjanjem zmage.

---

## Zakaj ne vsi izvozi

**HTML5** — stran v brskalniku sploh ne more pisati na poljubno pot skupnega
pogona brez dodatnih dovoljenj, ki jih šolska računalniška učilnica skoraj
gotovo ni podelila, zato ta razširitev tam niti ne poskusi.

**Kivy/Android** — koda tam deluje, vendar pisanje v omrežno mapo iz aplikacije
za telefon ali tablico trči ob današnje omejitve shrambe: aplikacija lahko
uporablja le svoje mape ali tiste, do katerih je dobila dostop, mapa Dropbox ali
šolski pogon, ki ju vidi vaše namizje, pa ji običajno nista vidna. Poleg tega
mobilna naprava pogosto sploh ni v istem lokalnem omrežju kot skupni pogon. Na
pravi napravi še ni bilo preizkušeno.

Za isto zgodbo pri večigralstvu LAN glejte opombo »Danes podprto« na strani
[Omrežje](Network_sl).

---

## Opombe in omejitve

- **Skupni omrežni pogon, na katerega oba računalnika že lahko pišeta** — brez
  interneta, brez strežnika, brez odpiranja vrat, vendar mora biti ta pogon z
  obeh računalnikov res dosegljiv in zapisljiv.
- **Samo na poteze.** S to razširitvijo se nič ne more gladko premikati — za to
  je [večigralstvo LAN](Network_sl).
- **Odloči gostitelj.** Če si potezi dveh igralcev res nasprotujeta (na primer
  izbira istega polja), odloči logika igre pri gostitelju — isto pravilo »zmaga
  prva veljavna poteza«, kot bi ga uporabila običajna igra na poteze na istem
  računalniku.
- Če je razširitev Večigralstvo z izmenjavo datotek **onemogočena**, ta dejanja in
  dogodki preprosto ne naredijo ničesar — glejte [Razširitve](Extensions_sl).

---

## Glejte tudi

- [Omrežje](Network_sl) — sorodna razširitev z živo povezavo, za igre, ki
  potrebujejo gladko gibanje v realnem času
- [Razširitve](Extensions_sl) — kako je večigralstvo z izmenjavo datotek dostavljeno
  in kako ga izklopiti
- [Celoten pregled dejanj](Full-Action-Reference_sl) — vsa dejanja in parametri
- [Pregled dogodkov](Event-Reference_sl) — dogodki izmenjave datotek v kontekstu
