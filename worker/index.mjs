/**
 * Worker achter zwolsite.nl. De pagina's zijn statische bestanden; alleen /bedankt/* komt hier
 * langs (run_worker_first in wrangler.jsonc). Het aanvraagformulier post naar /bedankt/: de
 * inzending gaat per mail naar FORM_TO en de bezoeker krijgt de bedankpagina. Er wordt niets
 * opgeslagen. Zelfde code als packages/hosting/site.mjs in jpkleemans/zwolsite.
 */
const HONEYPOTS = ['bot-field', 'extra-veld'];
const MAX_BYTES = 15 * 1024 * 1024;

export default {
  async fetch(request, env) {
    if (request.method !== 'POST') return env.ASSETS.fetch(request);

    const url = new URL(request.url);
    // Alleen inzendingen vanaf de site zelf
    const origin = request.headers.get('Origin');
    if (origin && origin !== url.origin) return new Response('Niet toegestaan', { status: 403 });
    if (Number(request.headers.get('Content-Length') || 0) > MAX_BYTES)
      return errorPage(413, 'De bijlagen zijn samen te groot (maximaal 15 MB).');

    let data;
    try {
      data = await request.formData();
    } catch {
      return errorPage(400, 'Het formulier kon niet worden gelezen.');
    }

    const thanks = Response.redirect(url.origin + url.pathname, 303);
    if (HONEYPOTS.some((name) => data.get(name))) return thanks;

    try {
      await env.EMAIL.send(await toMail(data, url.hostname, env));
    } catch (e) {
      console.error('Formulier niet gemaild:', e.code || '', e.message);
      return errorPage(502, 'Je bericht kon niet worden verstuurd.');
    }
    return thanks;
  },
};

const oneLine = (s) => s.replace(/\s+/g, ' ').trim();

async function toMail(data, hostname, env) {
  const form = oneLine(String(data.get('form-name') || 'formulier')).slice(0, 60);
  const lines = [];
  const attachments = [];
  for (const [name, value] of data) {
    if (name === 'form-name' || HONEYPOTS.includes(name)) continue;
    if (typeof value === 'string') {
      if (value.trim()) lines.push(`${name}: ${value.trim()}`);
    } else if (value.size) {
      lines.push(`${name}: ${value.name} (bijlage)`);
      attachments.push({ filename: value.name, type: value.type || 'application/octet-stream', disposition: 'attachment', content: await value.arrayBuffer() });
    }
  }
  const email = oneLine(String(data.get('email') || ''));
  return {
    from: { email: env.FORM_FROM, name: hostname },
    to: env.FORM_TO,
    subject: `Formulier "${form}" op ${hostname}`,
    text: `${lines.join('\n')}\n\n--\nVerstuurd via het formulier "${form}" op https://${hostname}`,
    ...(/^[^\s@<>,;]+@[^\s@<>,;]+\.[^\s@<>,;]+$/.test(email) ? { replyTo: email } : {}),
    ...(attachments.length ? { attachments } : {}),
  };
}

function errorPage(status, message) {
  return new Response(
    `<!doctype html><html lang="nl"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><meta name="robots" content="noindex"><title>Niet verstuurd</title><body style="font:1.125rem/1.6 system-ui,sans-serif;max-width:34rem;margin:15vh auto;padding:0 1.5rem"><h1 style="font-size:1.75rem">Niet verstuurd</h1><p>${message} Ga terug om het opnieuw te proberen, of neem telefonisch contact op.</p><p><a href="javascript:history.back()">Terug naar het formulier</a></p>`,
    { status, headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' } },
  );
}
