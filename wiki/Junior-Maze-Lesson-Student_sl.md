# Moj prvi labirint: igra, ki jo lahko igraš na telefonu

*[Domov](Home_sl) | [Gradivo za učitelje](Teacher-Resources) (v angleščini)*

---

## Kako uporabljaš ta list

Imaš približno 90 minut. Vsak del naredi na zaslonu in nato označi kvadratek.
Se je zataknilo? Najprej vprašaj soseda, nato učitelja ali učiteljico. Na koncu boš imel
igro, ki jo lahko igraš v spletnem brskalniku, celo na telefonu!

## 1. del: odpri svoj labirint (5 min)

- [ ] Klikni **Datoteka > Odpri projekt...** in odpri mapo **My Maze**.
- [ ] Poglej seznam na levi. Imaš **spr_wall** (slika), **obj_wall** (zid) in sobo z
      imenom **room0**.
- [ ] Pritisni zeleni trikotnik (ali **F5**), da preizkusiš. Vidiš prazno škatlo. Zapri
      okno igre.

> TIP: Pogosto pritisni **Shrani**. Gumb z disketo shrani tvojo igro.

## 2. del: nariši junaka in cilj (15 min)

- [ ] Klikni **Viri > Ustvari sprite...**. Poimenuj ga `spr_hero` in klikni OK.
- [ ] Nariši svojega junaka! Zapolni kvadrat. Klikni **Shrani**.
- [ ] Ponovi za cilj. Poimenuj ga `spr_goal`. Naj bo drugačen od junaka in zidov.

> TIP: Imena vsebujejo samo črke, številke in `_`. Brez presledkov!

## 3. del: junak naj se premika (20 min)

- [ ] Klikni **Viri > Ustvari objekt...**. Poimenuj ga `obj_hero`.
- [ ] Pri **Animacija** izberi `spr_hero`.
- [ ] V območju **Blockly** sestavi te bloke. Povleci jih z leve.

| Ko se zgodi tole | Naredi tole |
|---|---|
| **Tipkovnica:** Puščica levo (držana) | **nastavi vodoravno hitrost na** -4 |
| **Tipkovnica:** Puščica desno (držana) | **nastavi vodoravno hitrost na** 4 |
| **Tipkovnica:** Puščica gor (držana) | **nastavi navpično hitrost na** -4 |
| **Tipkovnica:** Puščica dol (držana) | **nastavi navpično hitrost na** 4 |
| **Tipkovnica: brez tipke** | **ustavi gibanje** |
| **Ob trku z** obj_wall | **ustavi gibanje** |

- [ ] Klikni **Shrani**.

> TIP: Z desnim klikom na blok izberi **Podvoji**. To je hitreje, kot da vsakič vlečeš
> novega.

> INFO: Znak minus pošlje junaka levo ali gor. Število brez minusa ga pošlje desno ali dol.

## 4. del: naredi cilj (10 min)

- [ ] Ustvari objekt z imenom `obj_goal`. Daj mu `spr_goal`.
- [ ] Sestavi te bloke:

| Ko se zgodi tole | Naredi tole |
|---|---|
| **Ob trku z** obj_hero | **Prikaži sporočilo** "Zmagal si!" |
| (isti dogodek) | **Znova zaženi sobo** |

Oba bloka postavi enega pod drugega, pod isti dogodek.

## 5. del: zgradi svoj labirint (20 min)

- [ ] Odpri **room0** (dvoklik na seznamu).
- [ ] Klikni **obj_wall**. Drži gumb miške in **vleci**, da narišeš zid.
- [ ] Klikni **obj_hero** in enkrat klikni zgoraj levo v sobi.
- [ ] Klikni **obj_goal** in enkrat klikni daleč od svojega junaka.
- [ ] Pritisni **F5** in igraj! Prideš do cilja?

> INFO: Naj bo **vsak hodnik širok dve polji**. Tvoj junak je širok eno polje in se ne
> ustavi vedno na sredini hodnika. V hodniku, širokem samo eno polje, se junak lahko
> zatakne.

> DONE: Vidiš svojega junaka, svoj cilj in svoje zidove. Junak se ustavi ob zidu. Ko se
> dotakneš cilja, se prikaže »Zmagal si!«.

## 6. del: deli svojo igro (10 min)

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
| Junak se nikoli ne ustavi | Dodaj **Tipkovnica: brez tipke** z **ustavi gibanje** |
| Junak gre skozi zidove | Dodaj **Ob trku z** obj_wall z **ustavi gibanje** |
| Junak se zatakne v hodniku | Naj bo hodnik širok dve polji |
| Pri cilju se nič ne zgodi | Cilj potrebuje **Ob trku z** obj_hero |
| Nekaj sem pomotoma izbrisal | **Orodja > Obnovi izbrisane vire...** |

## Besede, ki jih moraš poznati

- **Sprite**: slika
- **Objekt**: nekaj v tvoji igri, kar lahko kaj počne
- **Soba**: stopnja
- **Dogodek**: »ko se nekaj zgodi«
- **Trk**: ko se dve stvari dotakneta
- **Izvoz**: kopija tvoje igre, ki deluje sama

## Izzivi

- **Poskusi tole (5 min):** spremeni sporočilo v nekaj smešnega.
- **Pojdi dlje:** naredi drugi cilj ali nariši lepši sprite za zid.
- **Izumi:** zamenjaj računalnik s prijateljem ali prijateljico in poskusi rešiti
  njegov ali njen labirint.

## Razmisli

1. Zakaj se mora junak ustaviti, ko se dotakne zidu?
2. Kaj naredi cilj, ko se ga junak dotakne?
3. Zakaj delamo hodnike široke dve polji?
