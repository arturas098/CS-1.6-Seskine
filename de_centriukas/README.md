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
