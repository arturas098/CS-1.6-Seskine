# de_centriukas v0.1 — LiDAR reljefo pagrindas

Šeškinės centro 750 × 500 m teritorija: du centriniai 250 m kvadratai (`76/33-0381`, `76/33-0382`), aplink iš kiekvienos pusės maždaug pusė kvadrato. Stačiakampis yra raudonos ranka brėžtos ribos aproksimacija, ne tiksli vektorizacija.

## Duomenys ir koordinatės
- Vilniaus LiDAR dashboard: https://www.arcgis.com/apps/dashboards/444f88e9ecf548f4bcf4162f1a374b60
- Oficialus kvadratų sluoksnis: https://services1.arcgis.com/usA3lHW20rGU6glp/arcgis/rest/services/Nomenklatura/FeatureServer/0
- LAS atsisiuntimo šablonas: https://isorei.blob.core.windows.net/isorei/LIDAR/{NOM_DOWNL}.las
- LKS-94 / EPSG:3346; X (east) 579875–580625, Y (north) 6064875–6065375; vertikalus datumas LAS antraštėje nenurodytas. Datos 2019-06-10 iš failų antraštės; matavimų data atskirai nepatvirtinta.
- 12 pilnų kvadratų taškų debesų įrašyti kaip LAZ (lossless, be decimavimo); originalūs LAS SHA-256 ir taškų statistika `metadata.json`.
- Tik klasės 2 taškai; iš reljefo skaičiavimo atmesti akivaizdžiai negalimi Z už 100–250 m intervalo (4 193 klasės 2 taškai viename šaltinio kvadrate, visuose 12 failų). LAZ failuose taškai nepakeisti.
- 1 m gardelės medianos; kur nėra matavimų, linijinis Delaunay interpoliavimas, už trikampių tinklo ribų — artimiausias žinomas taškas. 309267/376251 mazgų matuoti, 66984 interpoliuoti (~17,8%); didžiausias atstumas nuo interpoliuoto mazgo iki artimiausio matuoto — 35,74 m. Pastatų vietose žemės paviršius yra apytikslis.
- DTM riba 156,475–174,490 m; 18,015 m aukščių diapazonas.

## Failai
- `index.html`: savarankiška WebGL 2 peržiūra, 2 m žingsnis (atsarginis CPU režimas su 6 m žingsniu), 94 376 viršūnės, 187 500 trikampių, duomenys integruoti PNG pavidalu. Nereikia serverio ar CDN. 1× nustatymas reiškia natūralų vertikalų mastelį.
- `terrain_1m.tif`: georeferencijuotas Float32 DTM, šiaurė viršuje; rastrinių pikselių centrai sutampa su tinklo mazgais.
- `terrain_1m.npy`: 501 × 751 masyvas, pirmoji eilutė = pietūs, stulpeliai iš vakarų į rytus, absoliutūs aukščiai metrais.
- `terrain_2m.obj`: 2 m trianguliuotas modelis, vietinės koordinatės metrais; +X rytai, +Y aukštyn nuo 156 m, +Z pietūs. (0,0,0) atitinka LKS-94 (579875,6064875,156). Šiaurė yra neigiama Z.
- `terrain_2m.png`: WebGL aukščių kodai; raudona*256 + žalia = aukštis centimetrais virš 156 m; pirmoji eilutė = pietūs.
- `measured_mask.png`: 1 m matuotų gardelių kaukė, šiaurė viršuje (balta – matuota; juoda – interpoliuota).
- `metadata.json`: skaičiavimo parametrai ir šaltinių taškų suvestinė.
- `build_terrain.py`, `compress.py`, `viewer_template.html`: atkūrimo kodas; reikalingi Python laspy, lazrs, numpy, scipy, Pillow ir GDAL. Žr. `downloads.txt` pilnų plytelių pavadinimus.

## Ribojimai
Tai 2019 m. failų pagrindu sukurtas reljefas, o ne 1997 m. atkūrimas. Gatvės, šaligatviai, medžiai ir pastatai nėra atskiri 3D objektai. DTM gali išlaikyti dabartinių pylimų, įdubų, važiuojamųjų paviršių reljefą. Monolitų modelius iš de_seskine numatyta naudoti tik vėlesniame pastatų etape po padėties ir istorinių formų patikrinimo.

Istorinių ortofotografijų atskiras rinkinys yra Google Drive: 1997, 2005, 2007, 2009, 2024 m., tuo pačiu bbox, 0,5 m eksporto pikselio žingsniu. Tai ne garantuota 0,5 m šaltinio skiriamoji geba. Vėlesniems 1990–2000 m. paviršiams atkurti 1997 m. sluoksnis bus pagrindinė planimetrinė nuoroda. Šaltinių inventorius ir palyginimas saugomi atskirai.

## v0.1 papildymas — 7 istoriniai monolitai
Pagal LiDAR viršutinio paviršiaus aukščius bei 1997 m. ortofotografiją atrinkti septyni senojo tipo daugiaaukščiai. Penki pagrindinėje teritorijoje, du kerta reljefo kraštą (šiaurėje bei rytuose; pilnas pastato tūris paliekamas, todėl dalis jo yra už stačiakampio reljefo ribos). Kitų pastatų dar nėra. Ankstesnė reljefo gardelė nepakeista.

Naudota `de_seskine` v03 ankstesnio modelio Šeškinės g. 35 išorės geometrija, jos asimetriškas, dviejų aukščių korpusas, balkonų juostos ir stogo techniniai tūriai. Iš medžiagų tekstūrų imtos spalvos; šiame etape pilnos nuotraukų tekstūros neperkeltos. 4 aukštesniuose variantuose įterpiamos 3 iš ankstesnio modelio vidurinės 2,833 m aukšto sekcijos. Horizontaliai forma priderinta prie LiDAR stogo silueto, orientacija ir mastelis individualūs. Aukštų skaičius preliminarus (viršutinė dalis ~13 arba ~16 aukštų, žemesnė dalis maždaug vienu aukštu mažesnė); stogo techniniai tūriai pritaikyti pagal LiDAR. Tikslūs aukštų skaičiai ir fasadai turi būti patikrinti nuotraukomis.

- `monoliths.obj` + `monoliths.mtl`: išorės tinklas (ta pati metrų koordinačių sistema kaip `terrain_2m.obj`). Be maršrutų ir interjerų.
- `monoliths.json`: 7 pastatų georeferencijuotos padėtys, stogo ir pagrindo įverčiai, preliminarūs aukštai, kraštinių objektų žymos.
- `monolith_mesh.gz`, `monolith_template.npz`: pakartotinai naudojama suglaudinta geometrinė forma ir išskirtas originalaus išorės modelio tinklas.
- `monolits_fit.jpg`: priderintų modelių planas palyginimui su 1997 m. ortofotografija.
- `fit_monolits.py`, `build_monolits.py`, `detect_extended.py`, `detect_towers.py`, `update_viewer.py` ir `monolith_viewer.js`: apdorojimo kodas (naudojant ankstesnio projekto `v03.html`, kurį reikia gauti iš GitHub Pages; archyve yra išskirtas originalaus išorės modelio tinklas).

HTML peržiūroje galima išjungti monolitų sluoksnį arba priartinti pasirinktą pastatą. CPU atsarginis režimas naudoja tą pačią monolitų geometriją ir 6 m reljefo tinklą, WebGL režimas 2 m reljefo tinklą.

## v0.1 peržiūros atnaujinimas — de_seskine overview
Peržiūra perkelta į tą pačią Three.js versiją, kamerą (ortografinę 3D / plano ir perspektyvinę ėjimo), meniu, šviesų foną bei apšvietimą kaip vartotojo de_seskine v0.3. Iš ankstesnio modelio atkurtos tekstūros ir UV koordinatės, įterptų aukštų UV interpoliuotos. LiDAR režime rodomi 266 001 atrinkti realūs 12 LAS lapų taškai (dabartinė būklė, 140–260 m aukščių filtras). Reljefo gardelė, pastatų vietos, aukščiai ir jų išorės geometrija nekeičiami. Eiti režimas yra tik reljefo peržiūra; neįtraukti interjerai, susidūrimų fizika, laiptinės ar gatvės. WebGL režimas naudoja Three.js; jei WebGL nepasiekiamas, įjungiamas atnaujintas tekstūruotas CPU 3D variklis su pikselių gylio buferiu, šešėliais, 4 m reljefo tinklu, navigacija, planu ir taškų debesimi. Ėjimo režimas veikia tik WebGL. Būtina DecompressionStream palaikanti naršyklė.
- `build_overview.py`, `overview.js`, `overview_cpu.js`, `overview_data.json`: naujos peržiūros atkūrimo kodas ir integruojami duomenys. Ankstesnė `viewer_template.html` paliekama istoriniam atstatymui.
