# Drugi Dogodki

*[Domov](Home_sl) | [Referenca Dogodkov](Event-Reference_sl) | [Popolna referenca dejanj](Full-Action-Reference_sl)*

### Zunaj sobe
| Lastnost | Vrednost |
|----------|----------|
| **Ime** | `outside_room` |
| **Ikona** | 🚫 |
| **Kategorija** | Drugo |
| **Preset** | Začetnik |

**Opis:** Sproži se, ko je instanca popolnoma zunaj meja sobe.

**Pogoste uporabe:**
- Uničenje izstrelkov zunaj zaslona
- Ovijanje na drugo stran
- Sprožitev konca igre

---

### Dotik roba sobe
| Lastnost | Vrednost |
|----------|----------|
| **Ime** | `intersect_boundary` |
| **Ikona** | ⚠️ |
| **Kategorija** | Drugo |
| **Preset** | Začetnik |

**Opis:** Sproži se, ko instanca dotakne mejo sobe. Sproži se enkrat, v koraku, ko sprite začne prečkati rob (deloma v sobi, deloma zunaj), in ne znova, dokler sprite ni bil v celoti v sobi ali v celoti zunaj nje.

**Pogoste uporabe:**
- Ohranitev igralca znotraj meja
- Odboj od robov

---

### Ni več življenj
| Lastnost | Vrednost |
|----------|----------|
| **Ime** | `no_more_lives` |
| **Ikona** | 💀 |
| **Kategorija** | Drugo |
| **Preset** | Začetnik |

**Opis:** Sproži se, ko življenja padejo na 0 ali manj.

**Pogoste uporabe:**
- Zaslon konca igre
- Ponovni zagon igre
- Prikaz končnega rezultata

---

### Ni več zdravja
| Lastnost | Vrednost |
|----------|----------|
| **Ime** | `no_more_health` |
| **Ikona** | 💔 |
| **Kategorija** | Drugo |
| **Preset** | Začetnik |

**Opis:** Sproži se, ko zdravje pade na 0 ali manj.

**Pogoste uporabe:**
- Izguba življenja
- Ponovno pojavitev igralca
- Sprožitev animacije smrti

---

### Konec animacije
| Lastnost | Vrednost |
|----------|----------|
| **Ime** | `animation_end` |
| **Ikona** | 🎞️ |
| **Kategorija** | Drugo |
| **Preset** | Začetnik |

**Opis:** Sproži se, ko animacija spritea instance dokonča celoten cikel (se vrne z zadnje sličice na prvo).

**Pogoste uporabe:**
- Uničenje enkratnega učinka (eksplozija) po enkratnem predvajanju
- Preklop na drugo animacijo, ko se trenutna konča
- Napredovanje stanjskega avtomata ob koncu animacije

---

## Druge Kategorije Dogodkov

- [Dogodki Objekta](Event-Reference-Object_sl) - Create, Step, Destroy
- [Dogodki Vnosa](Event-Reference-Input_sl) - Tipkovnica, Miška
- [Dogodki Trkov](Event-Reference-Collision_sl) - Trki objektov
- [Časovni Dogodki](Event-Reference-Timing_sl) - Alarmi, Variante Step
- [Dogodki Risanja](Event-Reference-Drawing_sl) - Prilagojeno izrisovanje
- [Dogodki Sobe](Event-Reference-Room_sl) - Prehodi med sobami
- [Dogodki Igre](Event-Reference-Game_sl) - Začetek/Konec igre

[← Nazaj na Referenco Dogodkov](Event-Reference_sl)
