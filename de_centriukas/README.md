# de_centriukas v0.1 — Šeškinės centro tūrinis modelis

**Overview:** https://arturas098.github.io/CS-1.6-Seskine/de_centriukas/

2026-12-22 V01. Atnaujintas dabartinės Šeškinės centro aikštės, turgelio ir gatvių modelis. Ankstesnė 750 × 500 m apžvalga pakeista pagal naudotojo raudoną ir geltoną kontūrus. Sutapatinta su 2024 ortofoto (koreliacija 0,956). Modelio ribos: EPSG:3346 X 580026.949–580435.484, Y 6064953.845–6065233.120; ~408,54 × 279,28 m. Lokali OBJ X rytai, Z pietūs, Y aukštis virš 156 m.

## CS 1.6 · V01

[Žaidimo ZIP](cs16/de_centriukas_V01_CS16.zip) · [Hammer MAP ir WAD](cs16/de_centriukas_V01_Hammer.zip)

Perkelk žaidimo archyvo aplanko `cstrike/maps` turinį į žaidimo `cstrike/maps`. Konsolėje įvesk `map de_centriukas`. BSP turi visas 283 žemėlapio tekstūras. V01 dangaus pataisa įterpta į BSP. Debesuotam fonui papildomų failų nereikia. Žaidime yra 16 + 16 starto vietų ir dvi bandomosios A ir B zonos.

### Šeškinės g. 65 → IKI

Nuo gėlių turgelio eik per Šeškinės gatvę link 65 namo. Sek baltomis rodyklėmis. Jei lifto nėra apačioje, mygtuku „Kviesti“ išsikviesk jį. Atsistok ant platformos, atsisuk į geltoną mygtuką ir spausk **E**. Viršuje pereik tilteliu ant stogo ir pasuk į dešinę. Įlipk į lyno platformą ir spausk **E** prie žalsvo mygtuko. Kelionė iki IKI trunka apie 6,3 s. Nulipk per 5 s, kol platforma dar nepradėjo grįžti. Į aikštelę nusileisi kopėčiomis.

V01 turi visą 65 namo bokštą su skirtingų aukščių stogais ir du ties riba nupjautus monolitus (59 bei 79). Kad tilptų visas bokštas, jo centras perkeltas 160 žaidimo vienetų į rytus. Išorinis liftas ir lyno platforma sukurti žaidimui. Serverio papildinių nereikia. Žaidimo ZIP aplanke „Perziura“ yra trys iš BSP sugeneruoti vaizdai.

„Xash3D-FWGS“ bandyme abi platformos nuvežė žaidėjo dydžio bandomuosius objektus abiem kryptimis. Patikrintos judėjimo trajektorijos, mygtukų pasiekiamumas ir kopėčios. Originaliame „Steam“ CS 1.6 kliente šio leidimo valdymas dar neišbandytas.

## Aikštė ir gatvių aplinka

- Palygintos 2023–2026 m. viešos „Street View“ panoramos, 2024 m. ortofotografija ir gruodžio nuotraukos. Panoramų aprėptis netolygi. Fasadų ritmas, iškabos, mažoji architektūra ir želdiniai modeliuoti apytiksliai. Visos apdailos tekstūros ir ženklai sukurti atskirai.
- Aikštėje pakeista bokšto viršūnė ir metalo konstrukcija tarp atramų. Šeškinės g. 26, 28, 30 ir 32 pastatuose papildyti portalai, vitrinos, markizės ir vaistinės laikrodis. Dūkštų g. 1 fasadas priderintas prie grunto ties įėjimu.
- Patikslinti gėlių turgelio stogai, prekystaliai ir gretimos grotos, viaduko atramos, rampa, stotelės ir 3G autobusas. Modelyje yra 5 zebro tipo perėjos, 29 papildomi šviestuvai ir 28 pavyzdiniai automobiliai. Prie „IKI“ palikta vientisa danga.
- Perskaičiuoti kelių aukščių stogai prie viaduko. Pirminiai LiDAR taškai nepakeisti. Atnaujintas žiemos apšvietimas, stiklo atspalviai ir šešėliai.

## Modelis
- 38 atskiri pastatų tūriai (įskaitant iš dalies patenkančius, kioskus ir mažus statinius), 28 automatiškai atskirti aukštesni stogo plotai. Kontūrai GRPK ir OSM; adresai OSM ir savivaldybės administravimo duomenys. Nepatvirtinti adresai pažymėti „Adresas tikslinamas“. Visi turi pastovų B… identifikatorių; fasadų pataisos gali būti atliekamos pagal jį.
- LiDAR 1 m DTM, 0,5 m DSM; 2 m reljefo tinklelis iš DTM, natūralus vertikalus mastelis. Stogų bazė – statistinis žemutinio kvartilio aukštis poligono viduje; paaukštinimai – vientisi aukštesni DSM plotai. Tai nėra rankiniu būdu tikrinti geodeziniai pastatų aukščiai. Medžiai kartais gali iškreipti DSM.
- Geltona linija – judėjimo zona; tarp jos ir raudonos ribos matoma aplinka, bet įeiti negalima. Žaidėjo 0,31 m kolizijos spindulys, per žingsnį tikrinama kas ≤0,16 m; nepriklauso nuo pastatų vaizdo paslėpimo. Pastatų tūriai uždaryti stogu, grindų plokštuma ir sienomis. 20/20 uždarų pastatų centrų blokuojami. Gėlių turgaus stoginė atvira, prekystalių kolizijos atskiros. 3G autobusas ir fontano bokštas kieti; rampos centrinė linija pereita abiem kryptimis.
- Gatvių centrinės linijos/pločiai GRPK, vietinės OSM įvažos ir aikštelės. Šeškinės g. viadukas atskirtas nuo žemutinio Ukmergės g. lygio (OSM tilto linija; LiDAR viršaus altitudė ~172,57–172,70 m). Požeminė perėja – OSM tunelio linija, trys OSM laiptų atšakos; laiptų angos išpjautos iš reljefo. Tunelio grindys ~162,81 m, plotis ~4,3 m, aukštis ~3,05 m – preliminarūs, ne išmatuoti interjero matmenys. Laiptų galai išbandyti; viadukas pereitas abiem kryptimis automatiniame judėjimo teste.
- 3D, planas, LiDAR, ortofoto, ėjimas, pastatų parinkimas pagal adresus. WebGL arba CPU 3D.
- OBJ ir MTL skirti 3D modelio redagavimui. Žaidimo failai pateikti atskirame CS 1.6 archyve.

## V01 žiemos detalizavimas
- Šeškinės g. 26, 28, 28A, 30 ir 32 pastatų raudonų plytų fasadai, tamsūs cokoliai, langai ir dalies langų grotos; šiuolaikinių Ukmergės g. tūrių stiklo juostos. Medžiagos procedūrinės, originalios, pagal asmenines nuotraukas ir viešas vaizdines nuorodas. Langų ritmas ir durys preliminarūs, ne tiksliai išmatuoti.
- 141 belapis medis, 2 eglės, 30 mažų sniego sankaupų ir 55 balos. Pilkas dangus, drėgnas asfaltas ir trinkelės. IKI stovėjimo aikštelė vientisa, be vietų linijų. Šaligatviai ir takai iš OSM bei ortofoto; dviračių takų žymėjimas tikslintinas.
- Užpiltas fontanas su apie 12,5 m bokštu su dviem raudonų plytų atramomis ir metaline ažūrine konstrukcija, metalinė rampa, du stotelių paviljonai, stovintis uždaras 3G autobusas ir WebGL dūmai; gėlių turgelio baltos stoginės su prekystaliais; požeminė perėja su oranžinėmis sienomis, uždaromis vitrinomis, geltona apatine juosta ir šviestuvais. Geometrija apytikslė, detalės taisomos atskirai.
- HTML yra savarankiškas; OBJ/MTL turi UV ir atskirą textures katalogą. Vietiniai patikrinimai: WebGL 3D, perėjos vaizdas, greitos vietų nuorodos; kolizijų testai test_collision.cjs ir test_winter.cjs.
- GitHub publikacijoje pilnas OBJ ir jo tekstūros pateikiami model/de_centriukas_v01.zip, kad nereikėtų atverti didelio teksto failo. Drive de_centriukas_v01.zip papildomai turi rekonstravimo išeities duomenis.

## V01 papildomos pataisos
- Šeškinės g. 65 monolito išorė perkelta iš naudotojo de_seskine modelio, pritaikyta prie pilno pastato kontūro ir LiDAR aukščio; Šeškinės g. 59 ir 79 analogiški tūriai lieka nukirpti ties modelio riba. Pilnasis bokštas matomas atskiroje architektūrinėje galerijoje su virtualiu liftu ir stogo apžvalga, ne žaidėjo judėjimo zona.
- Perėjos galų ir laiptų aikštelių angos sutvarkytos, lubų aukštis 3,05 m. IKI pusės laiptų kraštai – betono parapetai su rausva apdaila, viršutine kepure ir vidiniais turėklais, modeliuotas maždaug 0,72 m antžeminis bortelis. Aikštės platūs laiptai (10 pakopų) vietoje reljefo kalnelio.
- Pagal vizualines naudotojo nuorodas atskirti surenkamų gyvenamųjų blokų fasadai: siūlės, langai, balkonai, laiptinių ir įėjimų kompozicija; Maxima ir IKI fasadai ir stilizuotos iškabos, IKI stogo ženklas. Tekstūros sukurtos procedūriškai; tikslus langų, fasadų ir iškabų išdėstymas nėra geodeziškai patvirtintas.
- Patikrinti 206/206 sienų kolizijų testai, 20/20 uždarų pastatų centrų, perėjos trijų atšakų ir aikštės laiptų judėjimas. CS 1.6 BSP ir šuolio fizika šiame HTML neįgyvendinti.

## Duomenų šaltiniai
- [Vilniaus LiDAR dashboard](https://www.arcgis.com/apps/dashboards/444f88e9ecf548f4bcf4162f1a374b60), LAS lapai 76/32-0001, 76/32-0002, 76/33-0381, 76/33-0382. Originalių LAZ kopijų rinkinys jau saugomas Google Drive.
- [GRPK](https://www.geoportal.lt/arcgis/rest/services/NZT/GRPK/MapServer), pastatų ir gatvių geometrija.
- [Vilniaus miesto 2024 ortofoto](https://gis.vplanas.lt/arcgis/rest/services/Baziniai_zemelapiai/ORTO_2024_LKS/MapServer).
- [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL: 2026-12-22 gauta ištrauka, adresai, pastatai, keliai, viadukas ir perėja. Šaltinio ištrauka pateikiama archyve.
- [Vilniaus pastatų administravimas](https://opencity.idvilnius.lt/gis/rest/services/Pastatai/Pastatu_administravimas/MapServer), adresai ir statybos metai.
- [Google Drive V01](https://drive.google.com/drive/folders/1eKcJsaieqn_ipXLyZvazgufpY29p8jJq) – HTML, OBJ, MTL, metaduomenys, duomenų paruošimo kodas ir LiDAR grid; ankstesni nesumažinti LAZ.

- [Šeškinės centro vizija ir veiksmų planas](https://vilnius.lt/rest/assets/5efa7f11-e203-4366-a88a-31a2f5d8c3d9), p. 14–15 ir 24–25: fontanas, perėja, rampa. Street View naudotas kaip vizualinis orientyras, nuotraukų tekstūros neperkopijuotos.

## V01 aikštės vizualo ir perėjos geometrijos pataisa
- Pagal naudotojo panoramas: centrinės aikštės raudono bokšto siluetas, žema želdinių sala su akmens kraštu, suolai, spygliuočiai, šviesios trinkelės ir tamsesni intarpai. Aikštės pusės fasadai turi atskirus raudonų plytų, rausvo tinko, vitrinų, stogelių ir stilizuotų iškabų elementus. Medžiagos originalios, ne Street View vaizdų kopijos; detalės interpretuotos vizualiai.
- Perėjos modelyje rekonstruotas vientisas sienų ir lubų apvalkalas, laiptų pakopų ir parapetų jungtys; vizualus DTM paviršius prie angų interpoliuotas, pradiniai LiDAR failai nepakeisti. Pakartotiniai elementai sujungti į mažiau atvaizdavimo objektų. Judėjimo žingsnis atsižvelgia į kadrų trukmę. Interjero matmenys apytiksliai, ne geodeziniai.

[3D apžvalga](https://arturas098.github.io/CS-1.6-Seskine/de_centriukas/?rev=20261222walk) · [Aikštė prie fontano](https://arturas098.github.io/CS-1.6-Seskine/de_centriukas/?rev=20261222walk#aikste) · [Požeminė perėja](https://arturas098.github.io/CS-1.6-Seskine/de_centriukas/?rev=20261222walk#tunelis)

## Muzika (pasirinktinai)

HTML peržiūroje mygtukas ♪ leidžia pasirinkti savo MP3 arba įvesti tiesioginę HTTPS garso nuorodą; įrašas kartojamas, garsumas reguliuojamas. Nuorodos su asmeniniais prieigos raktais nesaugomos repozitorijoje. Naršyklėje grojimas prasideda paspaudus „Paleisti“.

CS 1.6: [pasirinktinis muzikos priedas ZIP](cs16/de_centriukas_V01_music.zip). Įdėk savo MP3 į `cstrike/sound/de_centriukas/confusion.mp3`, užsikrovus žemėlapiui vykdyk `exec de_centriukas_music.cfg`. Sustabdyti `mp3 stop`. Priedas muzikos failo nepateikia ir BSP nekeičia.
