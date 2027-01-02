# Spletni urejevalnik

*[Domov](Home_sl) | [Začetek](Zacetek_sl) | [Izvoz iger](Izvoz_Iger_sl)*

---

**Spletni urejevalnik PyGameMaker** je preprostejši PyGameMaker, ki v celoti deluje v spletnem brskalniku: nič ni treba
namestiti in deluje na šolskem Chromebooku. Namenjen je stopnjama **Junior** in **Začetnik**: objekti z bloki, sobe,
sprite-i in ozadja, ki jih narišete ali uvozite, zvoki in prve štiri lekcije.
Projekti prosto prehajajo med spletnim urejevalnikom in namiznim PyGameMakerjem.

## Kako ga odpreti

Spletni urejevalnik je na voljo na naslovu **[gabe1290.github.io/pythongm](https://gabe1290.github.io/pythongm/)**. Če vam učitelj da drug naslov (lastno kopijo šole), uporabite tega. Učitelji, ki želijo urejevalnik postaviti na splet, na šolsko spletno mesto ali
na ključek USB, najdejo podrobnosti v
[docs/WEB_HOSTING.md](https://github.com/Gabe1290/pythongm/blob/main/docs/WEB_HOSTING.md).

Urejevalnika ni mogoče odpreti z dvojnim klikom na njegovo datoteko `index.html`; priti mora s spletnega naslova.

## Razporeditev

Urejevalnik je razporejen kot namizni PyGameMaker:

- **orodna vrstica** zgoraj: majhne slike, vsaka pokaže svoje ime, ko nanjo postavite miško, in ☰ **Meni** čisto
  desno za jezik in temo;
- **seznam vašega projekta** levo: Sprite-i, Zvoki, Ozadja, Objekti, Sobe, Skripti in Pisave, s poljem za filter, gumbom **+** za
  izdelavo sprite-a, ozadja, objekta, sobe, skripta ali pisave in menijem z desnim klikom ali dolgim pritiskom;
- **urejevalniki** v sredini, en **zavihek** za vsak odprt sprite, ozadje, objekt ali sobo, za zavihkom **Dobrodošli**;
- **Lastnosti** desno: ime, vrsta in predogled izbranega vira, *Preimenuj* in *Izbriši* (in, dokler je soba odprta,
  njena velikost, barva ozadja in slika ozadja);
- **Vodniki** čisto desno, ko so odprti, in vrstica stanja spodaj.

Velikost podoken spremenite tako, da povlečete črte med njimi. Na ozkem zaslonu (tablica, pod približno 1100
slikovnimi pikami širine) se seznam in podokno Lastnosti zložita in odpreta nad urejevalnikom z dvema dodatnima
gumboma v orodni vrstici.

## Na telefonu ali tablici

Na telefonu se urejevalnik preuredi tako, da gre vsak zaslon na ekran:

- orodna vrstica obdrži seznam projekta, *Shrani projekt*, *Testiraj igro*, Lastnosti in ☰ **Meni**; *Nov projekt*, *Odpri projekt*, *Izvozi kot HTML5…*, *Uvozi slike ali zvoke* in *Vodniki* se preselijo v meni;
- v objektu se Sprite, Starš in potrditvena polja zložijo za gumb **Lastnosti ▸**, da bloki dobijo zaslon;
- lekcija prekrije urejevalnik: **Nazaj v urejevalnik** jo pospravi, **📖 Pokaži lekcijo** spodaj pa jo vrne na isti strani;
- v urejevalnikih risb so orodja in barve trakovi nad risbo (stolpec ob njej, ko telefon držite vodoravno); ostale nastavitve in sličice so za **Več ▸**;
- v sobi en prst postavlja objekte; vklopite **✋ Premikanje**, da se po sobi premikate z enim prstom, ali uporabite dva prsta.

Tablica obdrži postavitev računalnika, z večjimi gumbi. Celo igro je najudobneje graditi na tablici ali računalniku; telefon je dober za manjše spremembe, lekcije in igranje.

## Kaj lahko počnete

| | |
|---|---|
| **Nov projekt** | Začne prazen projekt (že vsebuje eno sobo). |
| **Odpri projekt** | Odpre projekt, shranjen kot `.zip`, s spletnim urejevalnikom ali z namiznim PyGameMakerjem. Datoteko `.zip` lahko tudi povlečete na stran. |
| **Uvozi slike ali zvoke** | Dodajte slike PNG, JPG, GIF, BMP ali WEBP in zvoke WAV, OGG, MP3 ali M4A (ali jih povlecite na stran). Slika postane sprite (za ozadje uporabite *Uvozi sliko* v **+** ob Ozadja); zvok postane zvok. |
| **Objekti** | Klik na ime (ali *Uredi* v njegovem meniju) odpre objekt z dvema zavihkoma: **Bloki** (enaki bloki Blockly kot na namizju) in **Seznam** (dogodki in dejanja kot seznam, z njihovimi nastavitvami). Nad njima izberite sprite objekta in njegovega *Starš* (objekt, od katerega podeduje dogodke in trke) ter označite *Vidno*, *Trdno* ali *Obstojen*. |
| **Sobe** | Klik odpre sobo: izberite objekt in kliknite, da ga postavite, povlecite, da ga premaknete, odstranite ga z radirko ali desnim gumbom miške. Mreža in pripenjanje sta nad sobo; velikost, barva ozadja in slika ozadja (ponovljena ali raztegnjena) v Lastnostih. *Razveljavi* in *Uveljavi* delujeta tukaj. |
| **Sprite-i** | *Nariši nov sprite* (gumb **+** ob Sprite-i) ali kliknite enega, da ga odprete. Rišite s svinčnikom, radirko, kapalko, polnilom, črto, pravokotnikom, elipso in izborom, v poljubni barvi, tudi poprosojni; dodajajte, kopirajte, premikajte in predvajajte sličice animacije; nastavite hitrost, izhodišče in natančen trk; spremenite velikost; razveljavite in uveljavite. |
| **Ozadja** | *Nariši novo ozadje* (640 x 480) ali ga uvozite, z enakimi orodji. Nastavite *Ponavljaj vodoravno* in *Ponavljaj navpično*, preverite robove s *Ponovljeno 3 x 3* in nastavite mrežo zbirke ploščic. |
| **Skripti** | **+** ob Skriptih ustvari skript; klik odpre njegovo kodo Python, kot v urejevalniku skript namizne različice (Tab zamakne; Esc in nato Tab zapusti polje). Izvede ga *Izvedi skripto*, z `argument0` do `argument4`; preimenovanje skripta ga preimenuje tudi v *Izvedi skripto*. |
| **Pisave** | **+** ob Pisavah ustvari pisavo; klik jo odpre: *Družina pisav*, *Velikost* (od 4 do 200), *Krepko* in *Ležeče*, z vrstico primera. Pisava imenuje pisavo, nameščeno v računalniku, kot v urejevalniku pisav namizne različice; ob preimenovanju se preimenuje tudi v *Nastavi pisavo risanja*. |
| **▶ Testiraj igro** | Zažene igro na sredini strani, z vašimi zadnjimi spremembami, tudi neshranjenimi (F5 v urejevalniku naredi isto). *Ustavi* jo konča. |
| **Izvozi kot HTML5…** | Prenese igro kot eno samo datoteko `.html`: kdorkoli jo lahko odpre v brskalniku in igra, brez PyGameMakerja. To je ista datoteka, kot jo naredi izvoz HTML5 na namizju. |
| **Vodniki** | Prvi štirje vodniki ob urejevalniku, z gumbom *Dodaj slike te lekcije*. V angleščini, francoščini, nemščini, španščini, italijanščini, poljščini, portugalščini, ruščini in slovenščini so napisani za sam spletni urejevalnik: vsak korak imenuje svoje gumbe in predale blokov. V drugih jezikih so lekcije namizne, z opombo, kako se njihovi koraki naredijo tukaj. |
| **Jezik** | V meniju ☰: English, Français, Deutsch, Español, Italiano, Polski, Português, Русский, Slovenščina, Українська. |
| **Tema** | V meniju ☰: *Privzeta*, *Svetla* ali *Temna*, tri teme namizja. Dokler ne izberete nobene, urejevalnik sledi svetli ali temni nastavitvi računalnika; izbira ostane v tem brskalniku. |

## Shranjevanje dela

- **Urejevalnik med delom hrani osnutek v tem brskalniku** (*Samodejno shranjevanje: vklopljeno*). Če se stran
  pomotoma zapre, naslednjič ponudi, da osnutek **obnovi**.
- **Osnutek ostane v tem brskalniku na tem računalniku, na tem naslovu.** Da delo ohranite, ga odnesete domov ali
  odprete v namiznem PyGameMakerju, uporabite **Shrani projekt** in obdržite datoteko.
- Če urejevalnik pravi *Samodejno shranjevanje tukaj ni mogoče* (zasebno brskanje, nekatere šolske nastavitve),
  pogosto shranjujte `.zip`.
- Če odprete drug projekt, ko ima odprti neshranjene spremembe, vas urejevalnik najprej vpraša.

## Uporaba brez interneta

Ko ste urejevalnik enkrat odprli s povezavo, se na istem naslovu odpre in deluje tudi **brez interneta**: lekcije,
vsi jeziki, **▶ Testiraj igro** in **Izvozi kot HTML5…**.

- Dokler ni omrežja, se v orodni vrstici prikaže oznaka **Brez povezave**. ☰ **Meni** pravi *Na voljo brez
  povezave*, ko je urejevalnik pripravljen; do takrat pravi *Še ni pripravljen za delo brez povezave*.
- **Obdrži ga na tej napravi** v meniju ☰ prosi brskalnik, naj ne odstrani urejevalnika in vašega osnutka, ko je
  disk poln. Shranjevanje `.zip` ostaja varen način, da obdržite svoje delo.
- **Igre, ki uporabljajo Python** (primeri match-3 in igre s skriptom, na primer *treasure*), potrebujejo še en korak: v meniju ☰ s povezavo izberite
  *Igre v Pythonu naj delujejo brez povezave* (približno 14 MB). Meni nato pravi
  *Igre v Pythonu na tej napravi delujejo brez povezave.*, igre, ki jih izvozite, pa nosijo Python v sebi.
- Ko izide nova različica urejevalnika, obvestilo pravi *Nova različica urejevalnika je pripravljena.* Pritisnite
  **Znova naloži**, ko vam ustreza: vaš projekt in njegov odprti zavihek se vrneta, kot sta bila.
- Znotraj strani drugega spletnega mesta (na primer urejevalnik, vdelan v Google Sites) deluje samo na spletu.

## Namestitev

Na Chromebooku ali v Chromu ali Edgeu na računalniku lahko urejevalnik namestite kot aplikacijo: uporabite ikono za
namestitev desno v naslovni vrstici ali *Namesti* v meniju ⋮ brskalnika. Nato se odpre v svojem oknu z ikone na
polici, deli vaš osnutek s stranjo in deluje brez interneta kot ona. Na iPadu: Deli → *Dodaj na začetni zaslon*.

## Prehod med spletnim urejevalnikom in namizjem

`.zip`, ki ga shrani spletni urejevalnik, se odpre nespremenjen v namiznem PyGameMakerju, namizni projekt, shranjen
kot `.zip`, pa se odpre v spletnem urejevalniku. Spletni urejevalnik zavrne projekt, narejen z novejšim
PyGameMakerjem, kot ga pozna, namesto da bi tvegal, da ga poškoduje.

Nekateri projekti uporabljajo stvari, ki jih spletni urejevalnik še nima. Vseeno se odprejo, igrajo in znova shranijo, vendar:
- **razširitve** (pogled 3D, micro:bit, Thymio, omrežne igre…) niso na voljo;
- objekt, katerega blokov spletni urejevalnik ne more v celoti pokazati, se v zavihku *Bloki* odpre **zaklenjen**, s
  sporočilom, kaj bi se izgubilo. Njegov zavihek *Seznam* še vedno deluje.

## Spletni slog na namizju

Namizni PyGameMaker je lahko videti in deluje kot spletni urejevalnik, tako da lahko razred uporablja oba z istimi lekcijami.
V *Orodja → Nastavitve… → Videz* nastavite **Postavitev:** na **Spletni slog** in znova zaženite PyGameMaker. Nato:
- ima orodna vrstica gumbe spletnega urejevalnika v enakem vrstnem redu, meniji pa so v meniju **☰** na njenem desnem koncu;
- ima vsaka kategorija drevesa sredstev **+** in pokaže, koliko sredstev vsebuje, sredstvo pa odpre že en klik;
- ima plošča z lastnostmi gumba **Preimenuj** in **Izbriši**;
- se predmet odpre na zavihku **Bloki**, z zavihkom **Seznam** ob njem in nastavitvami v eni vrstici zgoraj.

**Klasična**, privzeta postavitev, pusti namizje takšno, kot je bilo vedno.

![Namizni PyGameMaker v postavitvi Spletni slog, s predmetom, odprtim na zavihku Bloki](images/desktop-web-style.png)

**Predogled na tablici ali telefonu.** V spletnem slogu **☰ → Predogled kot** prikaže okno v velikosti tablice ali telefona, tako da lahko učitelj na projektorju pokaže, kaj bodo učenci videli v spletnem urejevalniku na svojih napravah. **Tablica** in **Telefon** razporedita okno tako kot spletni urejevalnik: drevo sredstev in podokno Lastnosti zdrsneta s strani, telefon obdrži eno samo vrsto gumbov (ostali se premaknejo na vrh menija **☰**), nastavitve predmeta se zložijo za **Lastnosti ▸**, lekcija pa prekrije urejevalnik (**Nazaj v urejevalnik**, **📖 Pokaži lekcijo**). **Telefon ležeče** ga obrne. Na telefonu **Testiraj igro** zažene igro spletnega urejevalnika, s puščicami na zaslonu. Urejevalniki sob, spritov, ozadij, zvokov, pisav in skript ohranijo namizno postavitev in se pomikajo. **Računalnik** vrne običajno okno. To je predogled, ne telefon: kako deluje, preverite na pravem telefonu.

## Česa (še) ne zna

- Urejati zvokov: uvozite zvoke, narejene drugje.
- Postavljati ploščic v sobo ali več kot enega ozadja vanjo (obstoječa so prikazana).
- Primeri iger niso navedeni v urejevalniku; namesto tega odprite `.zip` primera.
- Lekcij od 5. naprej in funkcij višjih stopenj.

## Dobro je vedeti

- **Testiraj igro** v spletnem urejevalniku uporablja isti igralni pogon kot izvoz HTML5, ne namiznega. Igra se lahko
  obnaša nekoliko drugače kot pri *Testiraj igro* v namiznem PyGameMakerju.
- Igre, ki izvajajo kodo v Pythonu (dejanje *Izvedi kodo*, ki ga uporabljajo primeri match-3, ali *Izvedi skripto*, ki ga uporablja *treasure*), ob zagonu potrebujejo
  internet, razen če je ta naprava naredila *Igre v Pythonu naj delujejo brez povezave* (glejte zgoraj).
- Nič, kar naredite, se nikamor ne pošlje: vaši projekti ostanejo v vašem brskalniku in v datotekah, ki jih shranite.
