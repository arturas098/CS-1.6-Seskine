# de_centriukas v0.1 — Šeškinės centro tūrinis modelis

**Overview:** https://arturas098.github.io/CS-1.6-Seskine/de_centriukas/

2026-12-22 V01 atnaujinimas; dabartinė, ne istorinė teritorijos schema. Ankstesnė 750 × 500 m apžvalga pakeista pagal naudotojo raudoną ir geltoną kontūrus. Sutapatinta su 2024 ortofoto (koreliacija 0,956). Modelio ribos: EPSG:3346 X 580026.949–580435.484, Y 6064953.845–6065233.120; ~408,54 × 279,28 m. Lokali OBJ X rytai, Z pietūs, Y aukštis virš 156 m.

## Modelis
- 38 atskiri pastatų tūriai (įskaitant iš dalies patenkančius, kioskus ir mažus statinius), 25 automatiškai atskirti aukštesni stogo plotai. Kontūrai GRPK ir OSM; adresai OSM ir savivaldybės administravimo duomenys. Nepatvirtinti adresai pažymėti „Adresas tikslinamas“. Visi turi pastovų B… identifikatorių; fasadų pataisos gali būti atliekamos pagal jį.
- LiDAR 1 m DTM, 0,5 m DSM; 2 m reljefo tinklelis iš DTM, natūralus vertikalus mastelis. Stogų bazė – statistinis žemutinio kvartilio aukštis poligono viduje; paaukštinimai – vientisi aukštesni DSM plotai. Tai nėra rankiniu būdu tikrinti geodeziniai pastatų aukščiai. Medžiai kartais gali iškreipti DSM.
- Geltona linija – judėjimo zona; tarp jos ir raudonos ribos matoma aplinka, bet įeiti negalima. Žaidėjo 0,31 m kolizijos spindulys, per žingsnį tikrinama kas ≤0,16 m; nepriklauso nuo pastatų vaizdo paslėpimo. Pastatų tūriai uždaryti stogu, grindų plokštuma ir sienomis. 216/216 automatizuotų bandymų sustabdyti prieš pastatą.
- Gatvių centrinės linijos/pločiai GRPK, vietinės OSM įvažos ir aikštelės. Šeškinės g. viadukas atskirtas nuo žemutinio Ukmergės g. lygio (OSM tilto linija; LiDAR viršaus altitudė ~172,57–172,70 m). Požeminė perėja – OSM tunelio linija, trys OSM laiptų atšakos; laiptų angos išpjautos iš reljefo. Tunelio grindys ~162,81 m, plotis ~4,3 m, aukštis ~2,55 m – preliminarūs, ne išmatuoti interjero matmenys. Laiptų galai išbandyti; viadukas pereitas abiem kryptimis automatiniame judėjimo teste.
- 3D, planas, LiDAR, ortofoto, ėjimas, pastatų parinkimas pagal adresus. WebGL arba CPU 3D.
- OBJ/MTL yra redaguojama geometrija, o ne sukompiliuotas CS 1.6 BSP; GoldSrc kolizijos dar turi būti eksportuotos / sukompiliuotos atskirai.

## Duomenų šaltiniai
- [Vilniaus LiDAR dashboard](https://www.arcgis.com/apps/dashboards/444f88e9ecf548f4bcf4162f1a374b60), LAS lapai 76/32-0001, 76/32-0002, 76/33-0381, 76/33-0382. Originalių LAZ kopijų rinkinys jau saugomas Google Drive.
- [GRPK](https://www.geoportal.lt/arcgis/rest/services/NZT/GRPK/MapServer), pastatų ir gatvių geometrija.
- [Vilniaus miesto 2024 ortofoto](https://gis.vplanas.lt/arcgis/rest/services/Baziniai_zemelapiai/ORTO_2024_LKS/MapServer).
- [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL: 2026-12-22 gauta ištrauka, adresai, pastatai, keliai, viadukas ir perėja. Šaltinio ištrauka pateikiama archyve.
- [Vilniaus pastatų administravimas](https://opencity.idvilnius.lt/gis/rest/services/Pastatai/Pastatu_administravimas/MapServer), adresai ir statybos metai.
- [Google Drive V01](https://drive.google.com/drive/folders/1eKcJsaieqn_ipXLyZvazgufpY29p8jJq) – HTML, OBJ, MTL, metaduomenys, duomenų paruošimo kodas ir LiDAR grid; ankstesni nesumažinti LAZ.

## Patikra
Galutinis HTML Git blob: `44d740d72cbff0ff1d05e96683ba75377989ea75`. Drive HTML MD5: `5bb6be9d1c71a40dbb2171517f5e97ed`. V01 archyvas MD5: `81ffc83be4a4949cb37e11795002b489`.
