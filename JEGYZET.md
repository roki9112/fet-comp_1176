# FET kompresszor (1176-jellegű) – projektjegyzet

Utolsó frissítés: 2026-12-15. Felhasználó: roki9112 (magyarul kommunikál), REAPER 7.8.6, Windows 10.
Ezt a fájlt olvasd el először. Testvérprojektek: `roki9112/lumen-ol60` (optikai/LA-2A-jellegű, mérésekre illesztve), `roki9112/drum-rooms-vst`, `roki9112/room-lab-vst` (JUCE/CI/JSFX tapasztalatok a JEGYZET.md-kben).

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
- **GUI előtt mindig látványterv**, jóváhagyás után kódolás. A Lumen OL-60-nál a felhasználó **fehér előlapot, nagy fekete gombokat** kért; saját elrendezés, saját név – az eredeti UA/UREI előlapot és márkát NEM másoljuk (fekete előlap + UREI logó + ezüst gombok kombináció kerülendő).
- Licenc nélküli kódot nem használunk alapnak; nincs DRM-megkerülés.
- Előbb JSFX, utána JUCE VST3/AU a meglévő repók mintájára (statikus MSVC runtime, macos-15-intel runner).
- JSFX: EEL2 kis/nagybetű-érzéketlen → azonosító-ütközésekre figyelni.

## Következő lépések
1. Kapcsolási rajz (1176LN Rev. F/LN) összegyűjtése, a jelút és a vezérlőkör leírása.
2. 6176-os adatkészlet letöltése (felhasználó, a gépén – a munkakörnyezetből zenodo nem érhető el), elemzés.
3. Látványterv (saját stílus, a Lumen OL-60 családjához illő).
4. DSP JSFX-ben, mérésekkel összevetve.

## Látványterv (2026-12-15)
`mockups/Lumen FL-20 latvanyterv.png` (forrás `mockups/mock_fet.py`, 1124×440) – a Lumen OL-60 testvére: fehér előlap, nagy fekete gombok, sárgaréz névtábla, VU bal oldalt.
Kezelők: INPUT, OUTPUT (nagy), ATTACK, RELEASE (1–7, 7 = gyors), RATIO nyomógombok 4/8/12/20/ALL, MIX, SC HPF, METER GR/Output, BYPASS. 
**v2 (felhasználói kérés: a gombok és a VU elrendezése az eredeti szerint):** `mockups/Lumen FL-20 latvanyterv v2.png` (`mock_fet2.py`): balról INPUT, OUTPUT, ATTACK/RELEASE egymás alatt, RATIO oszlop (4/8/12/20/ALL), METER oszlop (GR/+8/+4/OFF), VU jobb oldalt; alul MIX, SC HPF, POWER; v3: BYPASS billenőkapcsoló (IN/BYPASS) a gombsorok alatt (`mockups/Lumen FL-20 latvanyterv v3.png`, `mock_fet3.py`); v4: METER oszlop a VU jobb oldalán; v5: RATIO és METER hézag nélkül egymás alatt lévő világos nyomógombok, a benyomott sötétebb (`mockups/Lumen FL-20 latvanyterv v5.png`, `mock_fet5.py`); v6: BYPASS kapcsoló a METER gombok alatt (`mockups/Lumen FL-20 latvanyterv v6.png`, `mock_fet6.py`); v7: fekete szálcsiszolt előlap, világos feliratok, fekete gombok világos peremmel (`mockups/Lumen FL-20 latvanyterv v7 fekete.png`, `mock_fet7.py`); v8: a RATIO/METER nyomógombok feketék, felirat nélkül, csak a benyomást emulálják; az értékek mellettük (RATIO balra, METER jobbra), a kiválasztott felirat világosabb (`mockups/Lumen FL-20 latvanyterv v8.png`, `mock_fet8.py`); v9: a poti fedele króm (csiszolt, körkörös mintázat), a mutató a krómon sötét, a fekete részen fehér (`mockups/Lumen FL-20 latvanyterv v9.png`, `mock_fet9.py`). Az előlap stílusa (fehér, fekete gombok, sárgaréz tábla) saját marad. 

**VÉGLEGES (a felhasználó jóváhagyta 2026-12-15): v9** – `mockups/Lumen FL-20 latvanyterv v9.png`, forrás `mockups/mock_fet9.py`. A korábbi verziók csak előzménynek maradnak.

## Kapcsolási rajzok (keresés 2026-12-15)
Letöltés a felhasználó gépére (a munkakörnyezetből ezek a webhelyek nem tölthetők le) → az asztali appban a projektmappába, onnan olvasom.
1. **Eredeti UREI 1176LN gyári kézikönyv** (kapcsolási rajzok a végén, alkatrészlista, kalibrálás, mérőkalibrálás): http://www.jblproservice.com/pdf/Vintage%20JBL-UREI%20Electronics/UREI-1176LNmanual.pdf – a GroupDIY-n a „történetileg legpontosabbnak” tartják. Tükör (Gyraf oldaláról, ~7,7 MB): http://classes.berklee.edu/mpe/pdf_files/manuals_pdf/urei_1176ln.pdf
2. **Gyraf DIY 1176LN (rev F adaptáció)**, DC-feszültségekkel a rajzon: https://gyraf.dk/gy_pd/1176/1176sch.gif, alkatrészlista: https://gyraf.dk/gy_pd/1176/1176_partslist.htm, oldal: https://gyraf.dk/gy_pd/1176/1176.htm
3. **mnats DIY Rev D** (Hairball/GroupDIY): „Building The DIY 1176LN Revision D” PDF (rajz + BOM), tükör: https://dsl-man.de/download/attachments/128057461/Building%20The%20DIY%201176LN%20Revision%20D.pdf?api=v2 . Figyelem: a „Waltzing Bear” rev D rajz hibás (GroupDIY).
4. **UA reissue kézikönyvek** (1176LN/1176AE/2-1176): „1176LN Circuit Details” fejezet – jó áramköri leírás, rajz nélkül/hiányosan.
5. Revíziók története: https://www.diyrecordingequipment.com/blogs/news/15851664-the-complete-guide-to-urei-universal-audio-1176-revisions

Megjegyzések a revíziókhoz (GroupDIY): a 20:1 gomb és a sidechain közötti „T&C” ellenállás revíziónként eltér (rev D: nincs; rev E/Purple MC76/mnats: R63–R64 csomópontból; rev F–K: R87–R42 csomópontból). Rev A-ban a FET egyedül az osztó alsó tagja; később R10 sorosan a FET-tel (max. gain reduction korlát).
Javasolt célmodell: **rev F (LN, A/B kimenet)** vagy **rev D (A osztályú kimenet)** – a felhasználóval eldönteni.
