# FET kompresszor (1176-jellegű) – projektjegyzet

Utolsó frissítés: 2026-12-15. Felhasználó: roki9112 (magyarul kommunikál), REAPER 7.8.6, Windows 10.
Ezt a fájlt olvasd el először. Testvérprojektek: `roki9112/lumen-ol60` (optikai/LA-2A-jellegű, mérésekre illesztve), `roki9112/drum-rooms-vst`, `roki9112/room-lab-vst` (JUCE/CI/JSFX tapasztalatok a JEGYZET.md-kben).

## Márka: RKI plugins (2026-12-16)
Minden plugin **„RKI plugins”** néven megy (a „Lumen” név helyett a névtáblán). Logó: `assets/brand/` – `rki_logo_black.png` (fekete, átlátszó háttér – világos/sárgaréz felületre), `rki_logo_white.png` (fehér – sötét felületre), `rki_logo_eredeti.jpg` (a felhasználó eredetije). A PNG-k a JPG-ből kivágott raszteres változatok (~508 px); ha lesz SVG/vektoros eredeti, azt használjuk. A névtáblán: **csak a logó, utána kisebb „PLUGINS” felirat** (a logó a névtábla teljes magasságát kitölti, kb. 1 px szegéllyel; a felirat ehhez illő méretű, ritkított betűkkel; „RKI” szöveg nincs, mert a logóban benne van); a modellnevek (CS-1, OL-60, FL-20, VC-40, VM-70 stb.) maradhatnak. A felhasználó pluginonként még apróbb változtatásokat tervez.


**Modellnevek (2026-12-16, felhasználói döntés):** a névtáblán a modellnév **egyezzen az eredeti gép modellnevével, gyártónév nélkül**: OL-60 → **LA-2A**, FL-20 → **1176**, VC-40 → **G384** (SSL G-sorozatú buszkompresszor), VM-70 → **670**. Drum Rooms → **Drum Reverb**; Room Lab → **Room Lab** (marad); CS-1 csatornasáv → a névtáblán a **választott pultkarakter neve: 4000E / 4000G / 9000** (a DESK választóval együtt változik); CS-1 Bus → **4000E BUS / 4000G BUS / 9000 BUS**. Fejléc-elrendezés: balra logó + „PLUGINS”, középen a modellnév (nagy, ritkított serif), jobbra kisegítő felirat (pl. „CHANNEL STRIP · GROUP 1”, „MODE: MASTER ▾ · 12 CH LINKED”). Gyártónév/logó (Teletronix, UREI, UA, SSL, Fairchild) nem kerül fel. Megjegyzés: ezek a modellnevek mások védjegyei lehetnek – privát használatra rendben, terjesztés előtt át kell gondolni (pl. „LA-2A style”).

## Cél
Saját 1176-jellegű FET-kompresszor/limiter plugin. A tervezett hármas: **optikai (Lumen OL-60) + FET (ez) + SSL-jellegű VCA buszkompresszor** – ez lefedi a felhasználó igényeit.

## Miért kapcsolási rajz alapú modell?
Nyilvános, **paraméterezett, valódi 1176-hardveren mért** adatkészletet nem találtunk (2026-12-15-i keresés). Ami van:
- **UA 6176 csatornasáv** (benne 1176LN limiter): Martínez Ramírez, Benetos, Reiss – „Deep Learning for Black-Box Modeling of Audio Effects”, zenodo.org/record/3562442 (~968 MB, `AudioMDPI.zip`). Csak gitár/basszus egyes hangok (IDMT-SMT-Audio-Effects), **1 beállítás**, ~0,66 óra. → Hangszín/telítés ellenőrzésére jó, a dinamikára nem.
- **NAM „outboard capture”-ök a TONE3000-en** (pl. UREI 1176 Rev. A, 1176LN). Egy-egy rögzített beállítás pillanatképe: a hangszínt/torzítást elkapják, a kompresszió időbeli viselkedését alig. → Csak színre, óvatosan; licencüket ellenőrizni.
- A „1176” nevű ML-adatkészletek többsége **pluginból** készült (pl. Softube FET), nem hardverből.

Tehát az út: **white-box / kapcsolási rajz alapú modell**, majd a hangszín a 6176-os mérésekhez (és ha kell, NAM-felvételekhez) igazítva.

## Szakirodalom / források
- E. Gerat, F. Eichas, U. Zölzer: „Virtual analog modeling of a UREI 1176LN dynamic range control system”, 143rd AES Convention, 2017. (white-box modell)
- Az 1176 kapcsolási rajza nyilvános és jól dokumentált (Rev. A/D/E/F/LN változatok).
- Thomas Scott Stillwell „1175” JSFX (REAPER-rel jár, BSD-szerű licenc a fejlécben): egyszerű 1176-utánzat – csak ötletforrásnak, nem alapnak.
- **Tukan NC76 / NC76 S2 / NC76B** (a Tukan „1176”-ja, átnézve 2026-12-15): szintén a Stillwell 1175-kódra épül (azonos változók: runratio/averatio, atcoef/relcoef). Saját kiegészítések: Ratio 2/4/8/12/20 + All In (cratio=12, release ÷10, ×1,4), Attack 20–800 µs, Release 10–1100 ms, PUNCH (+12 ms attack), külső sidechain, TRICK. Nem kapcsolási modell, FET-torzítás nincs benne. Licenc nélküli repó → nem alap, csak összevetésre (pl. hallgatási referencia).
- A Tukan LA-2KAN/LA-1A valójában ezt az 1175-motort használja (fix 4:1/8:1, lágy térd, release 125 dB/s konstans) – licenc nélküli repó, nem használjuk.

## Modellezendő jellemzők
- FET mint feszültségvezérelt ellenállás a bemeneti osztóban (feedforward-szerű detektor a kimenet után – az 1176 visszacsatolt-e: ellenőrizni a rajzon), nemlineáris FET-karakterisztika → torzítás nő a gain reductionnel.
- **Attack** kb. 20 µs – 800 µs, **release** kb. 50 ms – 1,1 s (a gombok: 1 = leglassabb, 7 = leggyorsabb – a régi gépen fordított logika), programfüggő release.
- **Ratio** gombok: 4, 8, 12, 20 + **all-buttons** mód (jellegzetes torzítás, eltolt küszöb, „pumpálás”).
- Bemeneti/kimeneti trafó és A-osztályú kimenőfok színe; INPUT gomb egyben a küszöböt is állítja (fix küszöb, a bemenet hajtja bele).
- Ellenőrzés: a modell statikus görbéje, attack/release idők és THD a publikált adatokkal; hangszín a 6176-os felvételekkel.

## Szabályok
- **GUI előtt mindig látványterv**, jóváhagyás után kódolás. Az eredeti UA/UREI márkát, logót és előlapot NEM másoljuk; a kezelők elrendezése követheti az eredetit (a felhasználó ezt kérte), de a név, a névtábla és a stílus saját (Lumen-család).
- Licenc nélküli kódot nem használunk alapnak; nincs DRM-megkerülés.
- Előbb JSFX, utána JUCE VST3/AU a meglévő repók mintájára (statikus MSVC runtime, macos-15-intel runner).
- JSFX: EEL2 kis/nagybetű-érzéketlen → azonosító-ütközésekre figyelni.

## Következő lépések (aktuális)
1. ✅ Látványterv – kész, v9 végleges (lásd lent).
2. ✅ Kapcsolási rajz források összegyűjtve (lásd „Kapcsolási rajzok”).
3. A felhasználó letölti a gépére: UREI 1176LN gyári kézikönyv PDF + Gyraf rajz (gif) + opcionálisan a 6176 adatkészlet (zenodo 3562442), és az új beszélgetésben megosztja a mappát.
4. **Revízió kiválasztása a felhasználóval** (rev F vagy rev D).
5. Kapcsolás elemzése: jelút (bemeneti trafó → FET-osztó → előerősítő → kimenőfok → kimeneti trafó), vezérlőkör (detektor, attack/release RC, ratio hálózat, all-buttons), munkapontok a Gyraf-feszültségekből.
6. DSP JSFX-ben (előbb JSFX, a felhasználó REAPER-ben tesztel), ellenőrzés: statikus görbe, attack/release idők, THD; hangszín a 6176-os felvételekhez.
7. Utána JUCE VST3/AU a drum-rooms-vst / room-lab-vst mintájára.

## Látványterv – VÉGLEGES: v9 (jóváhagyva 2026-12-15)
Fájl: `mockups/Lumen FL-20 latvanyterv v9.png`, forrás `mockups/mock_fet9.py` (pycairo, 1124×440, 2× renderelés). Név: **LUMEN – FET LIMITING AMPLIFIER – MODEL FL-20** (a Lumen OL-60 testvére).
- Előlap: **fekete szálcsiszolt fém**, rackfülek, felül sárgaréz névtábla; világos (krém) feliratok.
- Balról jobbra: **INPUT** és **OUTPUT** nagy fekete poti **króm fedéllel** (0–10 skála; a mutató a krómon sötét, a fekete részen fehér) → **ATTACK** és **RELEASE** kis poti egymás alatt (1–7, „7 = FAST”, szintén króm fedél) → **RATIO** nyomógomb-oszlop → **VU-mérő** (krémszínű, GAIN REDUCTION) → **METER** nyomógomb-oszlop.
- **Nyomógombok:** fekete, hézag nélkül egymás alatt, sötét keretben, **felirat nélkül**; a benyomott gomb mélyebben ül (belső árnyék). Az értékek a gombok mellett: RATIO balra (4, 8, 12, 20, ALL), METER jobbra (GR, +8, +4, OFF); a kiválasztott érték felirata világosabb.
- **BYPASS:** billenőkapcsoló (IN/BYPASS) a METER oszlop alatt.
- Alul: **MIX** és **SC HPF** csavarhúzós trim, **POWER** borostyán jelzőlámpa.
- Funkciók a terv szerint: MIX = párhuzamos kompresszió; SC HPF = szűrő a vezérlőjelen (az eredetin nincs); METER +8/+4 = kimeneti szint a VU-n, OFF = mérő ki.
- Előzmények: v1 (fehér, VU bal) → v2 eredeti elrendezés → v3 bypass kapcsoló → v4 METER a VU jobb oldalán → v5 tömör gombsor → v6 bypass a METER alatt → v7 fekete szálcsiszolt → v8 fekete, felirat nélküli gombok → v9 króm fedél. Mind a `mockups/`-ban.

## Kapcsolási rajzok (keresés 2026-12-15)
Letöltés a felhasználó gépére (a munkakörnyezetből ezek a webhelyek nem tölthetők le) → az asztali appban a projektmappába, onnan olvasom.
1. **Eredeti UREI 1176LN gyári kézikönyv** (kapcsolási rajzok a végén, alkatrészlista, kalibrálás, mérőkalibrálás): http://www.jblproservice.com/pdf/Vintage%20JBL-UREI%20Electronics/UREI-1176LNmanual.pdf – a GroupDIY-n a „történetileg legpontosabbnak” tartják. Tükör (Gyraf oldaláról, ~7,7 MB): http://classes.berklee.edu/mpe/pdf_files/manuals_pdf/urei_1176ln.pdf
2. **Gyraf DIY 1176LN (rev F adaptáció)**, DC-feszültségekkel a rajzon: https://gyraf.dk/gy_pd/1176/1176sch.gif, alkatrészlista: https://gyraf.dk/gy_pd/1176/1176_partslist.htm, oldal: https://gyraf.dk/gy_pd/1176/1176.htm
3. **mnats DIY Rev D** (Hairball/GroupDIY): „Building The DIY 1176LN Revision D” PDF (rajz + BOM), tükör: https://dsl-man.de/download/attachments/128057461/Building%20The%20DIY%201176LN%20Revision%20D.pdf?api=v2 . Figyelem: a „Waltzing Bear” rev D rajz hibás (GroupDIY).
4. **UA reissue kézikönyvek** (1176LN/1176AE/2-1176): „1176LN Circuit Details” fejezet – jó áramköri leírás, rajz nélkül/hiányosan.
5. Revíziók története: https://www.diyrecordingequipment.com/blogs/news/15851664-the-complete-guide-to-urei-universal-audio-1176-revisions

Megjegyzések a revíziókhoz (GroupDIY): a 20:1 gomb és a sidechain közötti „T&C” ellenállás revíziónként eltér (rev D: nincs; rev E/Purple MC76/mnats: R63–R64 csomópontból; rev F–K: R87–R42 csomópontból). Rev A-ban a FET egyedül az osztó alsó tagja; később R10 sorosan a FET-tel (max. gain reduction korlát).
Javasolt célmodell: **rev F (LN, A/B kimenet)** vagy **rev D (A osztályú kimenet)** – a felhasználóval eldönteni.

## Gyakorlati tudnivalók (munkamenet)
- A felhőben futó munkakörnyezetből **zenodo.org, a gyraf/jblproservice oldalak és a GitHub artifact/release letöltés nem érhető el**; git repóba tett fájl elérhető.
- A felhasználó gépének mappája csak olyan beszélgetésben érhető el, amely **az asztali appban indult**: ott **+ → Add folder**. Egy korábban a felhőben indult beszélgetést utólag nem lehet a géphez kötni („This session isn't linked to this computer”).
- Nagy letöltéshez: Free Download Manager vagy aria2 (`aria2c -x 2 -s 2 -c --user-agent="Mozilla/5.0" URL`); a Zenodo „Forbidden”-nel dobhatja a túl sok párhuzamos kapcsolatot → 1–2 szál, vagy Chrome.
- A felhasználó GitHub-repókat maga hoz létre (privát), utána a session hozzáadja és push-ol.
