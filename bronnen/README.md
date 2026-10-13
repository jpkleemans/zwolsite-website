# Bronnen

Hoe de kaart en de voorbeeldsites op de homepage zijn gemaakt. Niets hiervan wordt meegebouwd; het is alleen nodig als je ze wilt aanpassen.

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

## Voorbeeldsites (`src/assets/voorbeelden/`)

De drie verzonnen bedrijven (Bakkerij Kruimel, Studio Föhn en Fysio Soepel) zijn gewone HTML-pagina's in `voorbeelden/`. Zet de foto's in `voorbeelden/fotos/` en maak screenshots op 1280 × 800 (desktop) en 390 × 844 (mobiel), allebei op 2x.

Foto's (Unsplash-licentie, vrij te gebruiken):

| Bestand | Foto | Fotograaf |
| --- | --- | --- |
| `bakker-brood.jpg` | images.unsplash.com/photo-1509440159596-0249088772ff | Wesual Click |
| `kapper-fohn.jpg` | images.unsplash.com/photo-1562322140-8baeececf3df | Adam Winger |
| `fysio-halters.jpg` | images.unsplash.com/photo-1645005513713-9e2b92a687d3 | Sincerely Media |

## Foto's van Zwolle (`src/assets/images/zwolle/`)

Unsplash-licentie. De namen staan ook onder de foto's op de site.

| Bestand | Foto | Fotograaf |
| --- | --- | --- |
| `zwolle-winkelstraat.jpg` | images.unsplash.com/photo-1626803918029-b3cd90451edc | Bart Ros |
| `zwolle-thorbeckegracht.jpg` | images.unsplash.com/photo-1690266190374-415987c73d10 | Edwin Westerhoff |
| `zwolle-sassenpoort.jpg` | images.unsplash.com/photo-1709373096413-137908be6ee4 | Marjan Samuel-Bredewold |
