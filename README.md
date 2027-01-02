# zwolsite.nl

De website van Zwolsite: één homepage met getekende stripillustraties, werkwijze, beloftes, prijzen, over mij, een kaart van Zwolle, een formulier om een gratis ontwerp aan te vragen en veelgestelde vragen. Daarnaast een afspraakpagina voor wie de brief krijgt.

Gebouwd met Astro 7 en Tailwind 4, als statische site op Cloudflare Workers. Lettertypes: Fixel (hetzelfde als het logo en de brief) en Shantell Sans voor de stripletters, allebei SIL Open Font License.

## Pagina's

| Pad | Wat |
| --- | --- |
| `/` | Homepage |
| `/afspraak/` | Gesprek plannen via de Cal.com-agenda (`zwolsite/gesprek`, drie kwartier). Hier wijst de QR-code in de brief naartoe. |
| `/bedankt/` | Na het versturen van het formulier. Staat niet in Google. |
| `/privacy/` | Privacyverklaring |
| `/404` | Pagina niet gevonden |

## Gebruik

```bash
pnpm install
astro dev --background   # devserver op de achtergrond (stop met: astro dev stop)
pnpm build               # productiebuild in dist/
pnpm check               # typecontrole
```

## Iets aanpassen

- **Gegevens, prijzen en pakketten**: `src/data/site.ts`. Alles wat op meerdere plekken staat (telefoon, adres, KVK, prijzen) komt hiervandaan.
- **Teksten per sectie**: `src/components/home/`, één bestand per sectie, in de volgorde van de pagina: `Hero` (met de getekende straat), `Werkwijze`, `Beloftes`, `Prijzen`, `OverMij`, `Zwolle` (de kaart), `OntwerpAanvragen`, `Vragen`.
- **Kleuren en lettergroottes**: bovenaan `src/styles/global.css`: navy, blauw en geel op warm papierwit. Alleen deze huisstijlkleuren bestaan; Tailwinds standaardkleuren staan uit.
- **Stripillustraties en kaart**: hoe die gemaakt zijn (en hoe je ze aanpast of vervangt), staat in `bronnen/README.md`. Stripletters (Shantell Sans) gebruik je met de klassen `vertelkader`, `ballon` en `klankwoord`.
- **Btw-identificatienummer**: staat als `btwId` in `src/data/site.ts` en verschijnt in de footer (verplicht zodra je btw rekent).

## Afspraakpagina persoonlijk maken

Met parameters in de link wordt de afspraakpagina persoonlijk:

```
https://zwolsite.nl/afspraak/?voor=Dierenkliniek%20Ittersum&naam=Arjen
```

- `voor`: de bedrijfsnaam. Die staat dan op de pagina ("Voor Dierenkliniek Ittersum") en gaat mee naar Cal.com: als notitie ("Over het ontwerp voor …"), als `metadata[voor]` (zichtbaar in webhooks en de API) en als antwoord op een boekingsvraag met identifier `voor`, als je die aanmaakt.
- `naam`: de voornaam. De pagina begint dan met "Hoi Arjen" en de naam staat alvast in het boekingsformulier. Staan er twee namen in ("Pascale en Michel"), dan spreekt de pagina ze aan met "jullie".
- Zonder parameters is het de algemene versie.

Gebruik in de QR-code de link mét slash (`/afspraak/?…`), dan is er geen doorverwijzing nodig. In de brieftekst kan gewoon `zwolsite.nl/afspraak` staan.

Tip: het notitieveld staat in je Cal.com-event nu waarschijnlijk verborgen. Wil je de bedrijfsnaam zeker in je boekingsmail zien, maak dan het notitieveld zichtbaar, of voeg onder *Geavanceerd → Boekingsvragen* een kort tekstveld toe met identifier `voor`.

## Cloudflare

De instellingen staan in `wrangler.jsonc`, de headers in `public/_headers`. `pnpm run deploy` bouwt de site en zet hem live op zwolsite.nl. Dat vraagt een `CLOUDFLARE_API_TOKEN` (template "Edit Cloudflare Workers").

Het aanvraagformulier post naar `/bedankt/`. De Worker (`worker/index.mjs`) mailt de inzending naar info@zwolsite.nl, vanaf `formulier@formulier.zwolsite.nl` (Cloudflare Email Sending). `www.zwolsite.nl` stuurt door via een Redirect Rule in Cloudflare. Laat de mailrecords van Zoho (MX, SPF, DKIM, DMARC) in de DNS altijd staan.
