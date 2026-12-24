# Pogled 3D (izrisovanje iz prve osebe z raycast)

*[Domov](Home_sl) | [Popolna referenca dejanj](Full-Action-Reference_sl) | [Razširitve](Extensions_sl)*

---

PyGameMaker lahko sobo izriše kot **3D-pogled iz prve osebe v slogu
Doom/Wolfenstein** namesto običajnega pogleda od zgoraj — stene kot navpični pasovi,
obarvana ali teksturirana tla in strop, izbirno panoramsko nebo ter sprite-e
"panoje" (billboard) za predmete in pošasti. *Logika* igre (gibanje, trki, dogodki)
se ne spremeni; spremeni se le, **kako** je soba izrisana.

To zagotavlja vgrajena **razširitev 2.5D Raycast** (funkcija [Pogled 3D](Extensions_sl)),
ki je privzeto omogočena. Izvaža se v vse tri cilje — računalnik, HTML5 in
Kivy/Android — tako da igra iz prve osebe povsod deluje enako.

Priloženi primeri **`raycast_1`–`raycast_4`** so celoviti, igralni primeri (preprost
labirint, dvonivojska igra s predmeti in pošastjo, različica z zdravjem in kompleti
prve pomoči ter prikaz vrstice stanja v slogu DOOM).

---

## Kako deluje

- Soba preide v pogled iz prve osebe, ko objekt izvede dejanje **Omogoči pogled Raycast**
  (običajno v svojem dogodku **Ustvarjanje**). Ta objekt je privzeto **kamera** — njegov
  položaj je gledišče, njegov `facing_angle` (kot pogleda) pa je smer pogleda.
- **Stene so vaše trdne instance.** Izrisovalnik iz vsakega trdnega predmeta v sobi
  izpelje tanke *robove* sten na mreži, katere velikost je parameter `cell_size`
  dejanja (privzeto 32 — velikost, ki jo uporabljajo vsi primeri
  `maze_*`/`raycast_*`). Trden predmet s spriteom stene teksturira steno; sicer se
  uporabi enotna barva `wall_color`.
- **Kamera se obrača** s spreminjanjem `facing_angle` (glejte **Nastavi kot pogleda**)
  in se premika z običajnimi dejanji gibanja (npr. `set_direction_speed` z
  `direction = "facing_angle"` za hojo naprej).
- **Netrdne instance s spriteom** (cilji, predmeti, pošasti) se izrišejo kot proti
  kameri obrnjeni **panoji**, pravilno zakriti s stenami.

---

## Dejanja (kategorija **Pogled 3D**)

| Dejanje | Kaj naredi |
|---------|------------|
| **Omogoči pogled Raycast** (`enable_raycast_view`) | Preklopi trenutno sobo v pogled iz prve osebe (ali nazaj) in nastavi kamero: `camera_object`, `fov`, `render_distance`, `cell_size`, barve in teksture sten/tal/stropa, izbirni `sky_texture`, `viewport_height` (okvir za vrstico DOOM), `wall_height` (višina sten in stropa v celicah, privzeto 1,5) in `max_step` (najvišja stopnica, na katero se je mogoče povzpeti, v pikslih, privzeto 12). |
| **Nastavi kot pogleda** (`set_facing_angle`) | Obrne kamero. Kot v stopinjah GameMakerja (0 = desno, 90 = gor); `relative` ga prišteje trenutnemu kotu. |
| **Nariši mini zemljevid** (`draw_minimap`) | Nariše mini zemljevid sten sobe s severom zgoraj in oznako »tukaj ste«. Je dejanje HUD — postavite ga v dogodek **Risanje**. |
| **Nastavi višino tal** (`set_floor_height`) | To instanco spremeni v **stopnico**: celice mreže pod njenim spritom postanejo dvignjena tla te višine (v pikslih). Postavite ga v dogodek **Ustvarjanje** netrdnega objekta. Izbirne teksture za vrh in stranice. Glejte *Stopnice in ploščadi* spodaj. |
| **Nastavi višino stropa** (`set_ceiling_height`) | Spusti **strop** nad celicami pod spritom te instance (višina v pikslih nad tlemi). Postavite ga v dogodek **Ustvarjanje** netrdnega objekta. Izbirna tekstura. Glejte *Nizki stropi in prehodi brez prehoda* spodaj. |
| **Nastavi teksturo tal** (`set_floor_texture`) | **Tlem** pod spritom te instance da lastno teksturo, v višini tal (preproga, luža, dvorana s ploščicami). Postavite ga v dogodek **Ustvarjanje** netrdnega objekta. Glejte *Teksture tal po območjih* spodaj. |
| **Pojdi v sobo brez prehoda** (`go_to_room_seamlessly`) | Zamenja sobo brez pojemanja in brez vidnega skoka: kamera pristane na enaki razdalji od objekta-oznake, ki stoji v obeh sobah, in obdrži smer pogleda, hitrost, pridržane tipke in višino pogleda. Glejte *Nizki stropi in prehodi brez prehoda* spodaj. |
| **Nastavi vrtenje sprite-a** (`set_billboard_rotation`) | Panoju da več sličic glede na kot pogleda, da pokaže svoje stranice, ko ga obhodite. |
| **Nariši HUD DOOM** (`draw_doom_hud`) | Nariše spodnjo vrstico stanja v slogu DOOM: vrstica zdravja + število, obraz, ki se odziva na zdravje, točke, življenja in števec cilja. Gre skupaj z `viewport_height` dejanja `enable_raycast_view`. |

Vse parametre najdete v [Popolni referenci dejanj](Full-Action-Reference-3D-View-Actions_sl).

---

## Najpreprostejše upravljanje iz prve osebe

V objektu igralca:

- **Ustvarjanje:** `Omogoči pogled Raycast` (pustite `camera_object` prazen, da je
  igralec *sam* kamera).
- **Tipkovnica levo / desno:** `Nastavi kot pogleda` z vklopljenim `relative`
  (npr. ±3°).
- **Tipkovnica gor:** `Nastavi smer in hitrost` z `direction = facing_angle` in
  majhno hitrostjo za hojo naprej.

Sobo zgradite iz trdnih objektov sten na mreži 32 pikslov, natanko kot primere
`maze_*` — raycaster te stene spremeni v 3D-hodnike.

---

## Stopnice in ploščadi

**Stopnica** je običajen objekt, ki *ni trden*, z dejanjem **Nastavi višino tal** v
dogodku **Ustvarjanje** (`height` v pikslih). Vsaka celica mreže pod njegovim spritom
postane dvignjena tla; stopnice postavite na mrežo kot stene — najpreprosteje je imeti
en objekt za vsako višino (`obj_step_8`, `obj_step_16`, …).

- **Vzpenjanje:** vse, kar se premika (igralec, pošasti), se lahko povzpne na stopnico,
  visoko največ **Največja stopnica** pikslov (v Omogoči pogled Raycast, privzeto 12);
  višja stopnica ga ustavi kot stena in drsi ob njej. Hoja **navzdol** je vedno
  dovoljena. Pogled se gladko dviga in spušča.
- **Prostor nad glavo:** povečajte **Višina sten** (npr. `3`) — pri privzetih 1,5 je
  pod stropom prostora le za 20 px tal (višja tla so omejena).
- **Dve spremenljivki na vsaki premikajoči se instanci:** `raycast_step_blocked` (1 v
  sličici, ko je bila stopnica previsoka — zavrnjena stopnica ne sproži nobenega
  dogodka, zato jo lahko pošast preveri s *Preveri spremenljivko* v **Konec koraka**,
  da se obrne) in `raycast_floor_z` (višina tal pod njo).
- Predmeti in pošasti stojijo na tleh svoje celice, stopnice pa zakrijejo, kar je za
  njimi. Mini zemljevid dvignjene celice senči glede na višino.

Primer **raycast_5** (*2.5 D — Stopnja 5*) je majhna stopnja, zgrajena okoli stopnic.
Stopnice delujejo v izvozih za računalnik, HTML5 in Kivy (Android/iOS).

---

## Teksture tal po območjih

**Tekstura tal** v Omogoči pogled Raycast pokrije vsa tla. Da delu tal daste drugačen
videz **v višini tal**, ustvarite objekt, ki *ni trden*, z **Nastavi teksturo tal** v
dogodku **Ustvarjanje** (`texture`: sprite). Vsaka celica pod njegovim spritom namesto
tega uporabi ta sprite — te objekte postavite na mrežo kot stene. Kjer se dva
prekrivata, zmaga tisti, ki je bil postavljen pozneje. So ploski: po njih hodite,
ničesar ne zakrijejo in se nikoli ne izrišejo kot sprite.

Dvignjena celica (stopnica) obdrži svojo **Tekstura zgoraj** (prazno = tekstura tal
sobe), ne pa območja pod njo. Deluje v izvozih za računalnik, HTML5 in Kivy
(Android/iOS).

---

## Nizki stropi in prehodi brez prehoda

Pogled 2.5D ne more postaviti tal nad druga tla, zato to omejitev skrijeta dva trika
iz iger obdobja Dooma.

**Nizek strop.** **Nastavi višino stropa** (`height` v pikslih nad tlemi, izbirna
tekstura) v dogodku **Ustvarjanje** netrdnega objekta spusti strop nad vsako celico
pod njegovim spritom: predor, niša, vhod. Kjer se začne nižji strop, vidite **preklado**
(tekstura stene, ki visi navzdol), panoji za njo pa izgubijo zgornje vrstice. Strop
nikoli ni nižji od tal celice plus oko plus 4 px, zato lahko stojite v vsaki celici;
pogled se spusti, ko vstopite v nizek predor. Vsaka premikajoča se instanca bere
`raycast_ceiling_z` (strop nad njo) poleg `raycast_floor_z`.

**Prehod brez prehoda.** **Pojdi v sobo brez prehoda** sprejme `room` in objekt
`marker`. V **vsako** sobo postavite eno instanco oznake, na isto mesto geometrije, ki
si jo sobi delita. Kamera prispe v drugo sobo na enaki razdalji od oznake, gleda v isto
smer, z enako hitrostjo, enakimi pridržanimi tipkami in enako višino pogleda; v lastni
začetni točki nove sobe se ne izriše nobena sličica, in ni ne pojemanja ne premora.
Sobi, zgrajeni tako, da se ujemata okoli stika, sta tedaj videti kot en kraj — »pod
ploščadjo« je lahko druga soba. Dejanje sprožite s trkom z nevidnim objektom-vrati in
vrata držite stran od mesta, kamor vas pripelje *druga* soba. Če soba ali oznaka
manjka, postane dejanje navadna zamenjava sobe.

Primer **raycast_6** (*2.5 D — Stopnja 6*) uporablja oboje. Nizki stropi in prehod brez
prehoda delujejo v izvozih za računalnik, HTML5 in Kivy (Android/iOS).

---

## Opombe in omejitve

- Dejanja HUD (`draw_minimap`, `draw_doom_hud` in običajna
  `draw_score` / `draw_lives` / `draw_text`) se izrišejo **nad** sliko iz prve osebe, v
  koordinatah zaslona.
- Stene in stopnice se ponovno zgradijo v vsaki sličici, zato se stena ali stopnica, ki
  je ustvarjena ali uničena med igro (vrata, most), prikaže takoj.
- Na sobo je ena sama višina stropa (Višina sten), ni gledanja gor ali dol, ni skakanja
  in ni klancev — klančine zgradite iz majhnih stopnic.
- Če je razširitev 2.5D Raycast **onemogočena**, se soba, ki omogoči pogled, preprosto
  izriše od zgoraj, IDE pa vas ob nalaganju opozori — glejte
  [Razširitve](Extensions_sl).

---

## Glejte tudi

- [Razširitve](Extensions_sl) — kako je Pogled 3D dostavljen in kako ga izklopiti
- [Popolna referenca dejanj](Full-Action-Reference-3D-View-Actions_sl) — vsa dejanja Pogleda 3D podrobno
- [Urejevalnik sob](Urejevalnik_Sob_sl) — postavljanje objektov sten, iz katerih je zgrajen pogled

## Vodiči

Plošča z vodiči v IDE ima serijo 2.5D s štirimi vodiči: prvi koraki, teksture/nebo/tla, cilji/dragulji/pošasti ter HUD/mini zemljevid (vodiči 11–14). V izdaji za začetnike so skriti.
