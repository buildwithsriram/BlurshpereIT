// Receives the enquiry form and emails it on. Everything else is served straight from /site.
const LIMITS = { name: 120, email: 200, phone: 40, message: 5000 };
const clean = (v, max) => String(typeof v === 'string' ? v : '').replace(/[\u0000-\u0008\u000b-\u001f\u007f]/g, '').trim().slice(0, max);
const oneLine = v => v.replace(/\s+/g, ' ');

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname !== '/api/enquiry') return env.ASSETS.fetch(request);
    if (request.method !== 'POST') return new Response('Method not allowed', { status: 405, headers: { Allow: 'POST' } });

    // The script asks for JSON; without scripts the browser is sent to a page instead
    const json = (request.headers.get('Accept') || '').includes('application/json');
    const reply = (status, message) => json
      ? Response.json({ ok: status === 200, message }, { status, headers: { 'Cache-Control': 'no-store' } })
      : status === 200 ? Response.redirect(new URL('/enquiry-sent/', url), 303)
      : new Response(message, { status, headers: { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' } });

    const origin = request.headers.get('Origin');
    if (origin && origin !== url.origin) return reply(403, 'This form can only be sent from the website.');
    if (Number(request.headers.get('Content-Length') || 0) > 40000) return reply(413, 'Your message is too long.');

    let form;
    try { form = await request.formData(); } catch { return reply(400, 'The form could not be read.'); }
    if (form.get('website')) return reply(200, 'Sent'); // hidden field: only bots fill it in

    const name = oneLine(clean(form.get('name'), LIMITS.name));
    const email = oneLine(clean(form.get('email'), LIMITS.email));
    const phone = oneLine(clean(form.get('phone'), LIMITS.phone));
    const message = clean(form.get('message'), LIMITS.message);
    const areas = form.getAll('area').slice(0, 10).map(a => oneLine(clean(a, 80))).filter(Boolean);
    if (!name || !message || !/^[^\s@<>,;"]+@[^\s@<>,;"]+\.[^\s@<>,;"]+$/.test(email)) return reply(400, 'Please fill in your name, email and message.');

    if (!env.EMAIL || !env.ENQUIRY_TO || !env.ENQUIRY_FROM) {
      console.error('Enquiry not sent: ENQUIRY_TO and ENQUIRY_FROM are not set.');
      return reply(503, 'The enquiry form is not switched on yet.');
    }
    try {
      await env.EMAIL.send({
        to: env.ENQUIRY_TO,
        from: { email: env.ENQUIRY_FROM, name: 'BLUESPHERE IT website' },
        replyTo: email,
        subject: `Website enquiry from ${name}`,
        text: [`Name: ${name}`, `Email: ${email}`, phone && `Phone: ${phone}`, areas.length && `Services: ${areas.join(', ')}`, '', message].filter(l => l || l === '').join('\n'),
      });
    } catch (e) {
      console.error('Enquiry not sent:', e.code || e.message);
      return reply(502, 'Your enquiry could not be sent.');
    }
    return reply(200, 'Sent');
  },
};
