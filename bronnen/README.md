# Bronnen

Hoe de illustraties, de kaart en de screenshots van eerder werk op de homepage zijn gemaakt. Niets hiervan wordt meegebouwd; het is alleen nodig als je ze wilt aanpassen.

## Stripillustraties (`src/assets/illustraties/`)

De straat in de hero, de vier werkwijze-plaatjes en het gele Zwolsite-busje komen uit één script. Het tekent met bouwstenen (trapgevels, klokgevels, halsgevels, ramen, luifels, bomen, wolken, figuurtjes, het busje en de drie Zwolse herkenningspunten: de Peperbus, de Sassenpoort en Museum de Fundatie met het Bolwerk), zodat inktlijn en kleuren overal hetzelfde zijn. Kleuren staan bovenaan in `K`, `PB`, `SP` en `FU`.

```bash
python3 -I illustraties/teken.py ../src/assets/illustraties ../src/assets/logo/logo.svg
```

Het script bewaakt dat de straat netjes blijft. Een pand krijgt alleen zoveel verdiepingen als er helemaal passen tussen de gevelvoet en de begane grond. Daarna controleert het dat ramen, deuren, etalages, luifels, uithangborden, bomen, lantaarns, fietsen en plantenbakken niet onbedoeld over elkaar vallen, en dat gevelonderdelen binnen hun eigen pand blijven. Gaat dat mis, dan stopt het en zegt het wat waar botst (zie `controleer()`).

De straat staat inline in de hero en beweegt. Wat beweegt, heeft in de SVG een class; de animaties staan in `src/components/home/Hero.astro`:

| Class | Wat |
| --- | --- |
| `s-wolk` | wolken drijven heen en weer (`--d` = duur, `--v` = vertraging) |
| `s-vogels`, `s-vogel` | het groepje vogels vliegt een rondje en klapwiekt |
| `s-kruin` | boomkruinen wiegen |
| `s-bord` | uithangborden schommelen |
| `s-vaan` | de weerhaan en de windvaantjes draaien af en toe |
| `s-busje`, `s-wiel` | het busje rijdt vanaf de linkerrand rustig naar zijn plek zodra de straat in beeld is |

Wie 'minder beweging' heeft ingesteld, ziet een stilstaande straat met het busje geparkeerd.

Wil je later echte tekeningen van een striptekenaar? Vervang dan de SVG-bestanden door hun werk, in dezelfde verhoudingen: straat 2400 × 380 (het midden, x 814 tot 1586, blijft altijd in beeld), werkwijze-plaatjes 400 × 280 en busje 372 × 180. Geef in de straat dezelfde classes aan wat moet bewegen.

## Kaart van Zwolle (`src/assets/kaart/zwolle.svg`)

Gemaakt uit OpenStreetMap-data (© OpenStreetMap-bijdragers, ODbL). Die vermelding moet bij de kaart blijven staan.

1. Haal de data op via de Overpass API (wegen, spoor, water binnen Zwolle):

   ```bash
   BBOX="52.462,6.010,52.565,6.180"
   Q="[out:json][timeout:120];(way[\"highway\"~\"^(motorway|trunk|primary|secondary|tertiary|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link|residential|unclassified|living_street|pedestrian)$\"]($BBOX);way[\"railway\"=\"rail\"]($BBOX);way[\"waterway\"~\"^(river|canal)$\"]($BBOX);way[\"natural\"=\"water\"]($BBOX);relation[\"natural\"=\"water\"]($BBOX););out geom;"
   curl -s --data-urlencode "data=$Q" https://overpass-api.de/api/interpreter -o zwolle.json
   ```

2. Zet het om naar SVG: `python3 -I kaart/kaart.py zwolle.json ../src/assets/kaart/zwolle.svg`

Het script print ook de posities (in procenten) van de wijken, voor de labels in `src/components/home/Zwolle.astro`.

## Eerder werk (`src/assets/werk/`)

Screenshots van de live websites in de sectie "Een greep uit mijn werk" (`src/components/home/Voorbeelden.astro`): Shadoe, Blomkes en Kinderkoor Be Happy. Ververs ze als een site flink verandert. Het is steeds het eerste scherm: op de computer 1440 × 900 op schaal 4/3 (`-desktop.jpg`, 1920 × 1200) en op de telefoon 390 × 844 op 2x (`-mobiel.jpg`, 780 × 1688).

Gemaakt met Playwright, met 'minder beweging' aan zodat animaties stilstaan. Op een systeem zonder emojilettertype wordt de ✨ op blomkes.nl een leeg vakje; haal die dan voor de screenshot weg.
