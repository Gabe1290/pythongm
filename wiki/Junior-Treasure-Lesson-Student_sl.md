# Labirint z zakladom: dragulji, ključi, vrata in bombe

*[Domov](Home_sl) | [Gradivo za učitelje](Teacher-Resources) (v angleščini)*

---

## Kako uporabljaš ta list

Imaš približno 90 minut. Vsak del naredi na zaslonu in nato označi kvadratek.
Se je zataknilo? Najprej vprašaj soseda, nato učitelja ali učiteljico. Na koncu boš imel
pravo igro z zakladom in jo boš spremenil v **eno datoteko**, ki deluje v spletnem
brskalniku, celo na telefonu!

## 1. del: odpri svojo igro (5 min)

- [ ] Klikni **Datoteka > Odpri projekt...** in odpri mapo **Treasure Maze**.
- [ ] Poglej seznam na levi. Že imaš sedem slik (sprite-ov): **spr_wall**, **spr_door**,
      **spr_gem**, **spr_key**, **spr_heart**, **spr_bomb** in **spr_goal**. Tu sta tudi
      **obj_wall** in soba z imenom **room0** z zidovi okrog.
- [ ] Pritisni zeleni trikotnik (ali **F5**), da preizkusiš. Vidiš prazno sobo. Zapri okno
      igre.

> TIP: Pogosto pritisni **Shrani**. Gumb z disketo shrani tvojo igro.

## 2. del: nariši svojega junaka (10 min)

Vse druge slike so pripravljene. Junak je tvoj!

- [ ] Klikni **Viri > Ustvari sprite...**. Poimenuj ga `spr_hero` in klikni OK.
- [ ] Nariši svojega junaka. Zapolni kvadrat. Klikni **Shrani**.

> TIP: Imena vsebujejo samo črke, številke in `_`. Brez presledkov!

## 3. del: ustvari objekte (12 min)

Slika sama nič ne naredi. **Objekt** je nekaj v tvoji igri, kar lahko kaj počne. Za vsako
sliko naredi en objekt.

- [ ] Odpri **obj_wall** (dvoklik). Označi **Trdno**.
- [ ] Za vsako vrstico te tabele klikni **Viri > Ustvari objekt...**. Izberi sprite.
      **Trdno** označi samo tam, kjer tabela pravi Da.

| Ime objekta | Sprite | Trdno? |
|---|---|---|
| obj_wall (že obstaja) | spr_wall | **Da** |
| obj_door | spr_door | **Da** |
| obj_gem | spr_gem | Ne |
| obj_key | spr_key | Ne |
| obj_heart | spr_heart | Ne |
| obj_bomb | spr_bomb | Ne |
| obj_goal | spr_goal | Ne |
| obj_hero | spr_hero | Ne |

> INFO: **Trden** objekt je objekt, podoben zidu. Zidovi in vrata so trdni. Stvari, ki jih
> lahko pobereš, niso.

> DONE: Na seznamu vidiš osem objektov.

## 4. del: zgradi svoj labirint (15 min)

- [ ] Odpri **room0** (dvoklik na seznamu).
- [ ] Klikni **obj_wall**, drži gumb miške in **vleci**, da narišeš zidove znotraj roba.
- [ ] Druge objekte postavi z enim klikom vsakega:

| Postavi | Koliko |
|---|---|
| **obj_hero** | 1, na začetku |
| **obj_goal** | 1, daleč od junaka |
| **obj_gem** | vsaj 3 |
| **obj_key** | 1, **pred** vrati |
| **obj_door** | čez hodnik, tako široka kot hodnik |
| **obj_heart** | 1, malo skrito |
| **obj_bomb** | 2 ali 3, ob robu hodnika |

> INFO: Naj bo **vsak hodnik širok dve polji** ali več. Tvoj junak se ne ustavi vedno na
> sredini hodnika. V hodniku, širokem samo eno polje, se lahko zatakne.

> TIP: Bombo postavi ob stran širokega hodnika, nikoli čez ves hodnik. Junak jo mora
> lahko obiti.

> TIP: Ključ mora biti na mestu, do katerega junak pride, **ne** da bi šel skozi vrata!

- [ ] Pritisni **F5**. Vidiš svoj labirint. Nič se še ne premika. To pride zdaj!

## 5. del: naj deluje (33 min)

Odpri vsak objekt in v območju **Blockly** sestavi njegove bloke. Bloke povleci z leve. Po
vsakem objektu klikni **Shrani**.

### 5a. Junak se premika (8 min)

Odpri **obj_hero**.

| Ko se zgodi tole | Naredi tole |
|---|---|
| **Tipkovnica:** Puščica levo (držana) | **nastavi vodoravno hitrost na** -4 |
| **Tipkovnica:** Puščica desno (držana) | **nastavi vodoravno hitrost na** 4 |
| **Tipkovnica:** Puščica gor (držana) | **nastavi navpično hitrost na** -4 |
| **Tipkovnica:** Puščica dol (držana) | **nastavi navpično hitrost na** 4 |
| **Tipkovnica: brez tipke** | **ustavi gibanje** |
| **Ob trku z** obj_wall | **ustavi gibanje** |
| **Ob trku z** obj_door | **ustavi gibanje** |

> TIP: Z desnim klikom na blok izberi **Podvoji**. To je hitreje, kot da vsakič vlečeš
> novega.

> DONE: Pritisni **F5**. Junak hodi in se ustavi ob zidovih in vratih.

### 5b. Dragulji (4 min)

Odpri **obj_gem**. Oba bloka postavi pod isti dogodek.

| Ko se zgodi tole | Naredi tole |
|---|---|
| **Ob trku z** obj_hero | **Prištej k rezultatu** 10 |
| (isti dogodek) | **Uniči to instanco** |

### 5c. Ključ odpre vrata (4 min)

Odpri **obj_key**.

| Ko se zgodi tole | Naredi tole |
|---|---|
| **Ob trku z** obj_hero | **Uniči vse instance objekta** obj_door |
| (isti dogodek) | **Uniči to instanco** |

### 5d. Srce (3 min)

Odpri **obj_heart**.

| Ko se zgodi tole | Naredi tole |
|---|---|
| **Ob trku z** obj_hero | **Prištej k življenjem** 1 |
| (isti dogodek) | **Uniči to instanco** |

### 5e. Bombe (6 min)

Kaj se zgodi, odloči junak. Znova odpri **obj_hero** in dodaj ta dogodek:

| Ko se zgodi tole | Naredi tole |
|---|---|
| **Ob trku z** obj_bomb | **Prištej k življenjem** -1 |
| (isti dogodek) | **Uniči drugo instanco** |
| (isti dogodek) | **ustavi gibanje** |
| (isti dogodek) | **Skoči na začetni položaj** |

> INFO: »Druga instanca« pomeni drugo stvar, ki se je dotaknila junaka: bombo. Bomba
> eksplodira in izgine. Junak se vrne na začetek.

### 5f. Cilj (6 min)

Odpri **obj_goal**. Ta postavi vprašanje: so še ostali kakšni dragulji? Uporabi blok **Če**.
Ima dve mesti: **potem** (ko je odgovor da) in **sicer** (ko je odgovor ne).

| Kje | Bloki |
|---|---|
| Dogodek | **Ob trku z** obj_hero |
| Pod dogodkom | **Če** število objektov: na seznamu izberi `obj_gem`, pusti `==` in nastavi število **0** |
| V **potem** | **Prikaži sporočilo** "Zmagal si!", pod njim pa **Znova zaženi igro** |
| V **sicer** | **Prikaži sporočilo** "Najprej poberi vse dragulje!" |

> INFO: polje za objekt v bloku **Če** je na začetku prazno — klikni vanj in na seznamu
> izberi `obj_gem`. Če ni ostal noben dragulj (0), se zgodijo bloki v **potem**; sicer se
> zgodijo bloki v **sicer**.

### 5g. Konec igre (2 min)

Znova odpri **obj_hero**.

| Ko se zgodi tole | Naredi tole |
|---|---|
| **Drug dogodek:** Ni več življenj | **Prikaži sporočilo** "Konec igre!" |
| (isti dogodek) | **Znova zaženi igro** |

> DONE: Pritisni **F5** in igraj! Poberi vse dragulje, vzemi ključ, odpri vrata, izogni se
> bombam in pridi do cilja.

## 6. del: deli svojo igro (7 min)

- [ ] Klikni **Datoteka > Izvozi kot HTML5...**.
- [ ] Izberi mapo. Klikni **Da**, da odpreš igro v brskalniku.
- [ ] Poglej v mapo: imaš **eno datoteko**, ki se konča z `.html`. To je tvoja igra!
- [ ] Igraj jo. Nato jo pokaži prijatelju ali prijateljici.

> TIP: Na telefonu ali tablici se na zaslonu prikažejo gumbi s puščicami. Drži gumb, da se
> premikaš.

## Se je zataknilo?

| Kaj se zgodi | Poskusi tole |
|---|---|
| Junak se ne premika | Je junak v sobi? Je pod **Tipkovnica** kakšen blok? |
| Junak gre skozi zidove ali vrata | Dodaj **Ob trku z** obj_wall (ali obj_door) z **ustavi gibanje** |
| Junak se zatakne v hodniku | Naj bo hodnik širok dve polji |
| Ključ ne naredi nič | Si v obj_key sestavil **Uniči vse instance objekta** obj_door? |
| Ne morem odpreti vrat | Je ključ tam, kamor junak pride, ne da bi šel mimo vrat? |
| Cilj pravi »Najprej poberi vse dragulje!« | Nekje je še dragulj. Poišči ga! |
| Izgubil sem vsa življenja | Igra se začne znova. Pazi na bombe! |
| Nekaj sem pomotoma izbrisal | **Orodja > Obnovi izbrisane vire...** |

## Besede, ki jih moraš poznati

- **Sprite**: slika
- **Objekt**: nekaj v tvoji igri, kar lahko kaj počne
- **Trdno**: objekt, ki je kot opeka v zidu
- **Dogodek**: »ko se nekaj zgodi«
- **Trk**: ko se dve stvari dotakneta
- **Življenja**: koliko poskusov ti je še ostalo

## Izzivi

- **Poskusi tole (5 min):** spremeni, koliko točk da dragulj, ali sporočila.
- **Pojdi dlje:** dodaj drugi ključ in več vrat ali skrij dragulj za vrata.
- **Izumi:** zamenjaj računalnik s prijateljem ali prijateljico in poskusi zmagati v
  njegovem ali njenem labirintu.

## Razmisli

1. Kaj naredi ključ, ko se ga junak dotakne?
2. Zakaj lahko cilj reče »Najprej poberi vse dragulje!«?
3. Kaj se zgodi, ko izgubiš vsa življenja?
