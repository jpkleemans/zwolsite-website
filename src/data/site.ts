/**
 * Alle bedrijfsgegevens, prijzen en teksten die op meerdere plekken terugkomen.
 * Pas ze hier aan, dan klopt het overal tegelijk.
 */

export const site = {
  naam: 'Zwolsite',
  url: 'https://zwolsite.nl',
  tagline: 'Websites voor Zwolse bedrijven',
  beschrijving:
    'Jan-Paul Kleemans uit Zwolle-Zuid ontwerpt en bouwt websites voor Zwolse ondernemers, en regelt daarna alles: hosting, domeinnaam, updates en aanpassingen. Vaste prijzen, maandelijks opzegbaar.',

  eigenaar: 'Jan-Paul Kleemans',
  voornaam: 'Jan-Paul',
  functie: 'Webdeveloper',
  wijk: 'Zwolle-Zuid',

  email: 'jan-paul@zwolsite.nl',
  telefoon: { weergave: '06 166 481 35', link: 'tel:+31616648135', internationaal: '+31616648135' },
  whatsapp: 'https://wa.me/31616648135',

  adres: { straat: 'Helmichmarke 20', postcode: '8016 LP', plaats: 'Zwolle' },
  kvk: '95420053',
  // Btw-identificatienummer: wettelijk verplicht op een zakelijke website zodra je btw rekent.
  btwId: 'NL005152516B25' as string,

  afspraak: {
    pad: '/afspraak/',
    calLink: 'zwolsite/gesprek',
    calUrl: 'https://cal.com/zwolsite/gesprek',
  },
} as const;

/** WhatsApp-link met een alvast ingevuld eerste bericht. */
export function whatsappLink(bericht?: string) {
  return bericht ? `${site.whatsapp}?text=${encodeURIComponent(bericht)}` : site.whatsapp;
}

/** Bedrag in euro's zoals in de brief: "€ 495". */
export function euro(bedrag: number) {
  return `€\u00a0${bedrag.toLocaleString('nl-NL')}`;
}

export const prijzen = {
  eenmalig: {
    titel: 'Je nieuwe website',
    prijs: 495,
    omschrijving: 'Ontwerp en realisatie, inclusief de aanpassingen uit ons gesprek.',
  },
  pakketten: [
    {
      naam: 'Basis',
      prijs: 15,
      voorWie: 'Je website in goede handen.',
      punten: ['Snelle hosting en je domeinnaam', 'Updates en back-ups'],
    },
    {
      naam: 'Ontzorgd',
      prijs: 39,
      voorWie: 'Aanpassingen? Regel ik voor je.',
      punten: ['Alles uit Basis', "Onbeperkt kleine wijzigingen, zoals teksten en foto's"],
    },
    {
      naam: 'Compleet',
      prijs: 69,
      voorWie: 'Uitbreiden zonder gedoe.',
      punten: ['Alles uit Ontzorgd', "Onbeperkt grote wijzigingen, zoals nieuwe pagina's"],
    },
  ],
  // Losse stukken, zodat de regel alleen tussen zinnen afbreekt en niet midden in een zin.
  voorwaarden: [
    'Alle onderhoudspakketten zijn maandelijks opzegbaar.',
    'De website blijft van jou, ook als je stopt.',
    'Fair use. Prijzen zijn exclusief btw.',
  ],
} as const;
