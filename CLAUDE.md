# Indulás egy új beszélgetésben (Claude-nak)

Nyelv: a felhasználóval **magyarul** kommunikálj. Először olvasd el a `JEGYZET.md`-t.

## Források beszerzése – ezt csináld meg rögtön az elején
A kapcsolási rajzok és mérések NINCSENEK a repóban. Próbáld közvetlenül letölteni a munkakörnyezetbe a `docs/` és `data/` mappába. Ha egy host 403 „connect_rejected”-et ad, kérd meg a felhasználót (Pro csomag), hogy a claude.ai → Settings → Capabilities alatt engedélyezze (szükséges hostok: `gyraf.dk`, `www.jblproservice.com`, `classes.berklee.edu`, `zenodo.org`, `dsl-man.de`). Ha nem megy: a felhasználó letölti a gépére, és az asztali appban indított beszélgetésben + → Add folder-rel megosztja.

```bash
mkdir -p docs data && cd docs
curl -sSLO "https://gyraf.dk/gy_pd/1176/1176sch.gif"                 # Gyraf-rajz (K-széria, NEM rev F), DC-feszültségekkel
curl -sSL -o gyraf_partslist.htm "https://gyraf.dk/gy_pd/1176/1176_partslist.htm"
curl -sSL -o UREI-1176LNmanual.pdf "http://www.jblproservice.com/pdf/Vintage%20JBL-UREI%20Electronics/UREI-1176LNmanual.pdf"   # gyári kézikönyv, rajzok a végén
# tükör, ha az előző nem megy:
curl -sSL -o urei_1176ln.pdf "http://classes.berklee.edu/mpe/pdf_files/manuals_pdf/urei_1176ln.pdf"
curl -sSL -o mnats_revD.pdf "https://dsl-man.de/download/attachments/128057461/Building%20The%20DIY%201176LN%20Revision%20D.pdf?api=v2"
cd ../data
curl -sSL -o AudioMDPI.zip "https://zenodo.org/record/3562442/files/AudioMDPI.zip?download=1"   # UA 6176 (1176LN limiter) gitár/basszus, ~968 MB, 1 beállítás
```
A gyári kézikönyv és a rajzok szerzői jogvédettek: csak saját elemzésre, a repóba ne töltsd fel őket.

## Szabályok röviden
- GUI: a végleges terv `mockups/RKI 1176 latvanyterv v10.png` (jóváhagyott v9 + RKI névtábla). Változtatás előtt mindig látványterv.
- UA/UREI arculatot nem másolunk; a Tukan NC76 / Stillwell 1175 csak összevetésre, nem alap.
- Revízió eldöntve: **rev F az alap, a rev D kimenőfok kapcsolható** (STAGE F/D).
- Plugin: `jsfx/Effects/RKI plugins/UREI 1176LN/` (az egész mappa megy a REAPER `Effects` mappájába; képek a `gui/` almappában). Referenciamodell és mérések: `model/`.
- Előbb JSFX (REAPER), utána JUCE VST3/AU. EEL2 kis/nagybetű-érzéketlen!
