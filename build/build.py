#!/usr/bin/env python3
"""Builds the BLUESPHERE IT site into site/ from the copy in content/.

Run:  python3 build/build.py
Wording lives in content/*.md, settings in build/config.json, looks in site/assets/.
Uses only the Python standard library.
"""
import base64, hashlib, html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE, CONTENT = ROOT / 'site', ROOT / 'content'
CFG = json.loads((ROOT / 'build/config.json').read_text())
DRAW = json.loads((ROOT / 'build/drawings.json').read_text())
URL = CFG['url'].rstrip('/')

# slug, content file, photo, photo description, short name used in the footer
SERVICES = [
    ('managed-it-services', 'managed-it-services', 'managed', 'Two people looking at a screen together', 'Managed IT Services'),
    ('cybersecurity', 'cybersecurity', 'cyber', 'Hands typing on a laptop beside two monitors', 'Cybersecurity'),
    ('cloud-solutions', 'cloud-solutions', 'cloud', 'Woman working on a laptop beside a window', 'Cloud Solutions'),
    ('network-management-maintenance', 'network-management', 'network', 'Network cables plugged into a patch panel', 'Network Management'),
    ('business-continuity', 'business-continuity', 'continuity', 'Close view of a hard drive', 'Business Continuity'),
    ('it-consulting', 'it-consulting', 'consulting', 'Two people talking at a table by a window', 'IT Consulting'),
    ('managed-intelligence-provider', 'managed-intelligence-provider', 'mip', 'Desk with a laptop, calculator and paperwork', 'Managed Intelligence Provider'),
]
# Links in the supplied copy that point to an address the site does not use
RELINK = {'/network-infrastructure/': '/network-management-maintenance/'}

# ---------- copy ----------
esc = lambda t: html.escape(t, quote=False)
rich = lambda t: re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', esc(t))


def parse(name):
    """content file -> list of sections, each a list of (kind, value) in reading order"""
    text = (CONTENT / f'{name}.md').read_text()
    out = []
    for part in re.split(r'<!-- section \d+:.*?-->', text)[1:]:
        toks = []
        for line in part.splitlines():
            line = line.strip()
            if not line or re.fullmatch(r'[^\w\s]', line):
                continue
            if m := re.fullmatch(r'_(.+)_', line): toks.append(('tag', m[1]))
            elif m := re.fullmatch(r'(#{1,3}) (.+)', line): toks.append((f'h{len(m[1])}', m[2]))
            elif re.fullmatch(r'\d\d( — .+)?', line): toks.append(('num', line))
            elif m := re.fullmatch(r'\[(.+)\]\((.+)\)', line): toks.append(('link', (m[1], RELINK.get(m[2], m[2]))))
            elif line[0] in '-✓':
                kind = 'ul' if line[0] == '-' else 'ticks'
                if not toks or toks[-1][0] != kind: toks.append((kind, []))
                toks[-1][1].append(line[1:].strip())
            elif m := re.fullmatch(r'\*\*([^*]+)\*\*', line): toks.append(('lead', m[1]))
            else: toks.append(('p', line))
        out.append(toks)
    return out


def split_items(toks):
    """intro tokens, then one group per h3 with any number or label directly before it"""
    marks = []
    for i, (k, _) in enumerate(toks):
        if k == 'h3':
            j = i
            while j and (toks[j - 1][0] in ('num', 'tag') or (toks[j - 1][0] == 'p' and toks[j - 1][1] in ('Victoria', 'Western Australia'))): j -= 1
            marks.append(j)
    if not marks: return toks, []
    ends = marks[1:] + [len(toks)]
    return toks[:marks[0]], [toks[a:b] for a, b in zip(marks, ends)]


get = lambda toks, k, d=None: next((v for kk, v in toks if kk == k), d)
every = lambda toks, k: [v for kk, v in toks if kk == k]

# ---------- pieces ----------
NE = '<svg class="ne" viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 9.5L9.5 2.5M4 2.5H9.5V8"/></svg>'
CARET = '<svg viewBox="0 0 12 8" aria-hidden="true"><path d="M1 1.5l5 5 5-5"/></svg>'
AU = DRAW['au']
PIN = {'Melbourne': (465.2, 430.5), 'Perth': (49.5, 328.2)}


def arrow(t):
    return re.sub(r' →$', ' <span class="arr" aria-hidden="true">→</span>', esc(t))


def btn(link, cls=''):
    t, href = link
    return f'<a class="{("btn " + cls).strip()}" href="{href}"><b>{arrow(t)}</b></a>'


def tag(t): return f'<p class="tag"><span>{esc(t)}</span></p>' if t else ''


def tone(t):
    """headline whose last sentence takes the second tone"""
    parts = re.split(r'(?<=[.?!]) ', t)
    if len(parts) < 2: return esc(t)
    return f'{esc(" ".join(parts[:-1]))} <span class="two">{esc(parts[-1])}</span>'


def img(name, alt='', sizes='100vw', lazy=True, cls=''):
    w, h = SIZE[name]
    sw = SIZE[name + '-s'][0]
    return (f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="/assets/img/{name}.webp" srcset="/assets/img/{name}-s.webp {sw}w, /assets/img/{name}.webp {w}w" '
            f'sizes="{sizes}" width="{w}" height="{h}" alt="{html.escape(alt)}" {"loading=" + chr(34) + "lazy" + chr(34) if lazy else "fetchpriority=" + chr(34) + "high" + chr(34)} decoding="async">')


def webp_size(p):
    b = p.read_bytes()
    kind = b[12:16]
    if kind == b'VP8 ': return int.from_bytes(b[26:28], 'little') & 0x3fff, int.from_bytes(b[28:30], 'little') & 0x3fff
    if kind == b'VP8L':
        n = int.from_bytes(b[21:25], 'little')
        return (n & 0x3fff) + 1, (n >> 14 & 0x3fff) + 1
    return int.from_bytes(b[24:27], 'little') + 1, int.from_bytes(b[27:30], 'little') + 1


SIZE = {p.stem: webp_size(p) for p in (SITE / 'assets/img').glob('*.webp')}


def head(toks, level='h2'):
    """section heading: label and headline left, text right"""
    ps = every(toks, 'p')
    right = f'<div>{"".join(f"<p>{rich(p)}</p>" for p in ps)}</div>' if ps else ''
    return f'<div class="head"><div>{tag(get(toks, "tag"))}<{level}>{tone(get(toks, "h2"))}</{level}></div>{right}</div>'


def bullets(items, cls='ticks'):
    lis = []
    for t in items:
        m = re.fullmatch(r'\*\*(.+?)\*\* ?(.*)', t)
        lis.append(f'<li><div><strong>{esc(m[1])}</strong> {esc(m[2])}</div></li>' if m else f'<li>{rich(t)}</li>')
    return f'<ul class="{cls}">{"".join(lis)}</ul>'


# ---------- shared sections ----------
def who(toks):
    intro, items = split_items(toks)
    pics = {'Small': ('small', 'Man working on a laptop at a wooden desk'), 'Profe': ('professional', 'Three people meeting around a white table'), 'Growi': ('growing', 'Open-plan office with rows of desks')}
    cells = ''.join(
        f'<li><h3>{esc(get(i, "h3"))}</h3><div class="pic">{img(pics[get(i, "h3")[:5]][0], pics[get(i, "h3")[:5]][1], "(max-width:900px) 92vw, 440px")}</div><p>{rich(get(i, "p"))}</p></li>'
        for i in items)
    return intro, f'<ul class="cells">{cells}</ul>'


def who_section(toks):
    intro, cells = who(toks)
    return f'<section class="who paper0"><div class="wrap">{head(intro)}{cells}</div></section>'


def places(toks):
    intro, items = split_items(toks)
    out = []
    for i in items:
        state = get(i, 'tag') or next(p for p in every(i, 'p') if p in ('Victoria', 'Western Australia'))
        ps = [p for p in every(i, 'p') if p != state]
        out.append((state, get(i, 'h3'), ps[0], ps[1:]))
    return intro, out, [n for p in out for n in p[3]]


def offices(toks):
    intro, items, notes = places(toks)
    cols = ''.join(f'<li><span class="state">{esc(s)}</span><h3>{esc(n)}</h3><p>{rich(p)}</p></li>' for s, n, p, _ in items)
    foot = ''.join(f'<p class="note">{rich(n)}</p>' for n in notes)
    return (f'<section class="offices paper0"><div class="wrap">{head(intro)}<div class="photo wide" data-drift>{img("melbourne", "Melbourne skyline above the Yarra River and Princes Bridge", "(max-width:900px) 92vw, 1330px")}</div>'
            f'<ul class="doors">{cols}</ul>{foot}</div></section>')


def steps(toks):
    intro, items = split_items(toks)
    lis = []
    for n, i in enumerate(items, 1):
        num = get(i, 'num')
        label = num.split(' — ')[1] if '—' in num else None
        bar = f'<span class="bar">{esc(num) if label else esc(get(i, "h3"))}</span>' if label else f'<h3 class="bar">{esc(get(i, "h3"))}</h3>'
        title = f'<h3>{esc(get(i, "h3"))}</h3>' if label else ''
        top = f'<span class="n"{" aria-hidden=" + chr(34) + "true" + chr(34) if label else ""}>{num[:2] if not label else "&nbsp;"}</span>'
        lis.append(f'<li>{top}<div class="lane">{bar}</div><div class="say2">{title}<p>{rich(get(i, "p"))}</p></div></li>')
    return f'<section class="how"><div class="wrap">{head(intro)}<ol class="line">{"".join(lis)}</ol></div></section>'


def band(toks):
    t = get(toks, 'tag')
    link = get(toks, 'link')
    return (f'<section class="band"><div class="wrap"><div>{tag(t)}<h2>{tone(get(toks, "h2"))}</h2></div><div><p>{rich(get(toks, "p"))}</p>{btn(link) if link else ""}</div></div></section>')


def banner(toks, photo, alt, cls=''):
    link = get(toks, 'link')
    return (f'<section class="cta {cls}"><div class="wrap"><div class="photo" data-drift>{img(photo, alt, "(max-width:900px) 94vw, 1330px")}</div><div class="txt">{tag(get(toks, "tag"))}<h2>{tone(get(toks, "h2"))}</h2><p>{rich(get(toks, "p"))}</p>{btn(link, "white") if link else ""}</div></div></section>')


def short_copy():
    """one-line service descriptions, from the Contact Us copy"""
    _, items = split_items(parse('contact-us')[2])
    return [(get(i, 'h3'), get(i, 'p')) for i in items]


def others(slug):
    n = next(k for k, s in enumerate(SERVICES) if s[0] == slug)
    pick = [(n + d) % 7 for d in (1, 2, 3)]
    short = short_copy()
    cards = ''.join(
        f'<li><a href="/{SERVICES[k][0]}/"><span class="photo" data-drift>{img(SERVICES[k][2], "", "(max-width:900px) 82vw, 430px")}</span><h3>{esc(short[k][0])}</h3><p>{esc(short[k][1])}</p></a></li>' for k in pick)
    return (f'<section class="more-svc"><div class="wrap"><div class="head"><div><h2>Our Services</h2></div><div><a class="go" href="/services/">Explore Our Services <span class="arr" aria-hidden="true">→</span></a></div></div><ul class="shots">{cards}</ul></div></section>')


# ---------- pages ----------
def service_page(slug, name, photo, alt, _):
    S = parse(name)
    out = [hero_split(S[0], photo, alt)]
    for n, t in enumerate(S[1:], 1):
        intro, items = split_items(t)
        titles = [get(i, 'h3') for i in items]
        if n == len(S) - 1: out += [others(slug), band(t)]
        elif n == 1: out.append(intro_section(t))
        elif 'Melbourne' in titles: out.append(offices(t))
        elif get(t, 'ticks'): out.append(approach(t))
        elif any(get(i, 'ul') for i in items): out.append(capabilities(intro, items))
        elif titles[0].startswith('Small'): out.append(who_section(t))
        elif get(items[0], 'link'): out.append(f'<section class="paper0"><div class="wrap">{head(intro)}{cards(items)}</div></section>')
        else: out.append(f'<section class="paper0"><div class="wrap">{head(intro)}<ul class="facts four">{"".join(fact(i) for i in items)}</ul></div></section>')
    return S, '\n'.join(out)


def hero_split(t, photo, alt):
    return (f'<section class="top-split"><div class="wrap"><div class="say">{tag(get(t, "tag"))}<div><h1>{tone(get(t, "h1"))}</h1><p class="lead">{rich(get(t, "p"))}</p><div class="acts">{"".join(btn(l, "" if k == 0 else "line-btn") for k, l in enumerate(every(t, "link")))}</div></div></div>'
            f'<div class="photo" data-drift>{img(photo, alt, "(max-width:900px) 92vw, 560px", lazy=False)}</div></div></section>')


def sub_at(t):
    """where the side panel starts: the label (or bold line) just before the h3"""
    i = next(k for k, x in enumerate(t) if x[0] == 'h3')
    return i - 1 if t[i - 1][0] in ('tag', 'lead') else i


def intro_section(t):
    i = sub_at(t)
    a, b = t[:i], t[i:]
    label = get(b, 'tag') or get(b, 'lead')
    body = ''.join(f'<p>{rich(p)}</p>' for p in every(b, 'p')) + (bullets(get(b, 'ul')) if get(b, 'ul') else '')
    return (f'<section class="intro2 paper0"><div class="wrap"><div class="l">{tag(get(a, "tag"))}<h2>{tone(get(a, "h2"))}</h2></div><div class="r"><div class="prose">{"".join(f"<p>{rich(p)}</p>" for p in every(a, "p"))}</div>'
            f'<div class="mint"><p class="eyebrow">{esc(label)}</p><h3>{tone(get(b, "h3"))}</h3>{body}</div></div></div></section>')


def capabilities(intro, items):
    rows = []
    for n, i in enumerate(items):
        ps = every(i, 'p')
        after = i[[k for k, _ in i].index('ul') + 1:]
        outcome = ''
        for k, v in after:
            m = re.fullmatch(r'\*\*(.+?)\*\* (.*)', v)
            if k == 'lead': outcome += f'<p class="eyebrow">{esc(v)}</p>'
            elif m: outcome += f'<p class="eyebrow">{esc(m[1])}</p> <p>{esc(m[2])}</p>'
            else: outcome += f'<p>{rich(v)}</p>'
        if outcome: outcome = f'<div class="mint">{outcome}</div>'
        rows.append(f'<details name="capability"{" open" if n == 0 else ""}><summary><span class="n">{get(i, "num")}</span><h3>{esc(get(i, "h3"))}</h3><p>{rich(ps[0])}</p><i class="pm" aria-hidden="true"></i></summary>'
                    f'<div class="in2{"" if outcome else " solo"}">{bullets(get(i, "ul"), "ticks two-col")}{outcome}</div></details>')
    return f'<section class="caps"><div class="wrap">{head(intro)}<div class="acc">{"".join(rows)}</div></div></section>'


def approach(t):
    i = sub_at(t)
    a, b = t[:i], t[i:]
    lines = []
    for x in get(a, 'ticks'):
        m = re.fullmatch(r'\*\*(.+?)\*\* (.*)', x)
        lines.append(f'<li class="pair"><strong>{esc(m[1])}</strong> <span>{esc(m[2])}</span></li>' if m else f'<li>{rich(x)}</li>')
    side = ''.join(f'<p>{rich(p)}</p>' for p in every(b, 'p'))
    return (f'<section class="vow-s paper0"><div class="wrap"><div class="vow"><div>{tag(get(a, "tag"))}<h2>{tone(get(a, "h2"))}</h2>{"".join(f"<p>{rich(p)}</p>" for p in every(a, "p"))}</div><ul>{"".join(lines)}</ul></div>'
            f'<div class="aside"><div>{tag(get(b, "tag") or get(b, "lead"))}<h3>{tone(get(b, "h3"))}</h3></div><div>{side}</div></div></div></section>')


def fact(i):
    n = get(i, 'num')
    return f'<li>{f"<span class={chr(34)}n{chr(34)}>{n}</span>" if n else ""}<h3>{esc(get(i, "h3"))}</h3><p>{rich(get(i, "p"))}</p></li>'


def cards(items, wide=False):
    out = []
    for k, i in enumerate(items):
        t, href = get(i, 'link')
        art = DRAW['art'][next(n for n, s in enumerate(SERVICES) if f'/{s[0]}/' == href)]
        name = esc(get(i, 'h3')).replace(' &amp; ', ' <span class="nb">&amp; ', 1) + ('</span>' if ' & ' in get(i, 'h3') else '')
        out.append(f'<li class="card{" wide" if wide and k == 6 else ""}"><span class="n">{get(i, "num")}</span><h3>{name}</h3><p>{rich(get(i, "p"))}</p><a href="{href}">{arrow(t)}</a>{art}</li>')
    return f'<ul class="cards">{"".join(out)}</ul>'


def home():
    S = parse('home')
    h = S[0]
    short = short_copy()
    talk, explore = every(h, 'link')
    explore = (explore[0], '/services/')
    quick = ''.join(f'<a href="/{SERVICES[k][0]}/"><strong>{esc(short[k][0])}{NE}</strong><span>{esc(short[k][1])}</span></a>' for k in (0, 1))
    out = [f'''<section class="hero"><div class="photo" data-drift="top">{img("hero", "Two people talking at a table beside a window", "100vw", lazy=False)}</div><div class="wrap">
<div class="say">{tag(get(h, "tag"))}<h1>{tone(get(h, "h1"))}</h1><p class="lead">{rich(get(h, "p"))}</p><div class="acts">{btn(talk, "white")}{btn(explore, "ghost")}</div></div>
<nav class="quick" aria-label="Quick links">{quick}<a class="firm" href="/contact-us/"><span>Our Locations{NE}</span><span class="slip"><strong>BLUESPHERE IT</strong><span>Melbourne</span> <span>Perth</span><em>{esc(talk[0].removesuffix(" →"))}</em></span></a></nav></div></section>''']
    svc_i, svc = split_items(S[1])
    why = S[2]
    w_i, promises = split_items(why)
    out.append(f'<section class="promise"><div class="wrap"><ul class="facts">{"".join(fact(i) for i in promises).replace("<h3", "<h3 aria-level=\"2\"")}</ul></div></section>')
    out.append(f'<section class="services"><div class="wrap">{head(svc_i)}{cards(svc, True)}</div></section>')
    who_i, cells = who(S[3])
    chips = ''.join(f'<span data-d="{d}">{esc(s[4])}</span>' for s, d in zip(SERVICES[:6], (-46, 38, 60, -34, 30, -56)))
    out.append(f'<section class="who paper0"><div class="wrap"><div class="center">{tag(get(who_i, "tag"))}<h2 class="fill">{esc(get(who_i, "h2"))}</h2><p>{rich(get(who_i, "p"))}</p><div class="chips" aria-hidden="true">{chips}</div></div>{cells}</div></section>')
    wi, pl, notes = places(S[4])
    maps = ''.join(f'<li><span class="state">{esc(s)}</span><h3>{esc(n)}</h3><svg viewBox="0 0 600 545" aria-hidden="true"><use href="#au"/><circle class="halo" cx="{PIN[n][0]}" cy="{PIN[n][1]}" r="36"/><circle cx="{PIN[n][0]}" cy="{PIN[n][1]}" r="13"/></svg><p>{rich(p)}</p></li>' for s, n, p, _ in pl)
    out.append(f'<section class="where"><div class="wrap"><div class="panel">{head(wi)}<div class="stage"><div class="photo" data-drift>{img("melbourne", "", "(max-width:900px) 92vw, 1250px")}</div><ul>{maps}</ul></div>{"".join(f"<p class={chr(34)}note{chr(34)}>{rich(n)}</p>" for n in notes)}</div></div></section>')
    out.append(steps(S[5]))
    glass = ''.join(f'<span>{esc(get(i, "h3"))}</span>' for i in promises)
    out.append(f'<section class="why"><div class="wrap"><div class="photo" data-drift>{img("why", "People working around a long shared table, seen from above", "(max-width:900px) 92vw, 620px")}<div class="slate" aria-hidden="true"><b>{esc(get(w_i, "tag"))}</b>{glass}</div></div><div class="txt">{tag(get(w_i, "tag"))}<h2>{why_tone(get(w_i, "h2"))}</h2><p>{rich(get(w_i, "p"))}</p>{bullets(get(w_i, "ul"))}{btn(get(w_i, "link"))}</div></div></section>')
    out.append(banner(S[6], 'cta', 'Two colleagues looking at a laptop together'))
    out.append(enquiry(('office', 'Meeting in a glass-walled office')))
    return S, '\n'.join(out)


def why_tone(t):
    a, b = t.split(', ', 1)
    return f'{esc(a)}, <span class="two">{esc(b)}</span>'


def services_page():
    S = parse('services')
    h = S[0]
    parts = re.split(r'(?<=[.?!]) ', get(h, 'h1'))
    words = esc(parts[0]).split(' ')
    pic = lambda n: f'<span class="ip">{img(n, "", "190px", lazy=False)}</span>'
    # small photos sit inside the headline, between the words
    words[1] += ' ' + pic('cyber'); words[4] += ' ' + pic('office')
    h1 = ' '.join(words) + f' <span class="two">{esc(parts[1])}</span> ' + pic('network')
    a, b = every(h, 'link')
    out = [f'<section class="top-line"><div class="wrap">{tag(get(h, "tag"))}<h1>{h1}</h1><div class="under"><p class="lead">{rich(get(h, "p"))}</p><div class="acts">{btn(a)}{btn(b, "line-btn")}</div></div></div></section>']
    intro, items = split_items(S[1])
    rows = []
    for n, i in enumerate(items):
        t, href = get(i, 'link')
        s = next(s for s in SERVICES if f'/{s[0]}/' == href)
        rows.append(f'<details name="service"{" open" if n == 0 else ""}><summary><span class="n">{get(i, "num")}</span><h3>{esc(get(i, "h3"))}</h3><p>{rich(get(i, "p"))}</p><i class="pm" aria-hidden="true"></i></summary>'
                    f'<div class="in3"><div>{bullets(get(i, "ul"))}<a class="go" href="{href}">{arrow(t)}</a></div><div class="photo" data-drift>{img(s[2], s[3], "(max-width:900px) 92vw, 440px")}</div></div></details>')
    out.append(f'<section class="caps paper0"><div class="wrap">{head(intro)}<div class="acc">{"".join(rows)}</div></div></section>')
    intro, items = split_items(S[2])
    arts = (0, 1, 5)
    tri = ''.join(f'<li>{DRAW["art"][k]}<h3>{esc(get(i, "h3"))}</h3><p>{rich(get(i, "p"))}</p></li>' for k, i in zip(arts, items))
    out.append(f'<section class="where paper0"><div class="wrap"><div class="panel">{head(intro)}<ul class="tri">{tri}</ul></div></div></section>')
    out += [who_section(S[3]).replace('who paper0', 'who'), offices(S[4]), band(S[5])]
    return S, '\n'.join(out)


def about():
    S = parse('about-us')
    h = S[0]
    out = [f'<section class="trio"><div class="photo" data-drift>{img("cta", "Two colleagues looking at a laptop together", "(max-width:900px) 50vw, 32vw", lazy=False)}</div><div class="mid"><div class="cap">{tag(get(h, "tag"))}</div><div><h1>{tone(get(h, "h1"))}</h1><p class="lead">{rich(get(h, "p"))}</p>{btn(get(h, "link"), "white")}</div><p class="ends" aria-hidden="true"><span>Melbourne</span><span>Perth</span></p></div><div class="photo" data-drift>{img("about-b", "Desk seen from above with a laptop, two monitors and code on screen", "(max-width:900px) 50vw, 32vw", lazy=False)}</div></section>']
    t = S[1]
    ps = every(t, 'p')
    m = re.fullmatch(r'\*\*(.+?)\*\* (.*)', ps[-1])
    out.append(f'<section class="intro2 paper0"><div class="wrap"><div class="l">{tag(get(t, "tag"))}<h2>{tone(get(t, "h2"))}</h2></div><div class="r"><div class="prose">{"".join(f"<p>{rich(p)}</p>" for p in ps[:-1])}</div><div class="mint"><p class="big"><strong>{esc(m[1])}</strong></p> <p>{esc(m[2])}</p></div></div></div></section>')
    t = S[2]
    out.append(f'<section class="state-s"><div class="wrap">{tag(get(t, "tag"))}<h2>{tone(get(t, "h2"))}</h2><p>{rich(get(t, "p"))}</p></div></section>')
    intro, items = split_items(S[3])
    out.append(f'<section class="paper0"><div class="wrap">{head(intro)}{rows_list([(get(i, "num"), get(i, "h3"), get(i, "p"), get(i, "link")) for i in items])}</div></section>')
    intro, items = split_items(S[4])
    vals = ''.join(f'<li class="pair"><span class="n">{get(i, "num")}</span><h3>{esc(get(i, "h3"))}</h3><p>{rich(get(i, "p"))}</p></li>' for i in items)
    out.append(f'<section class="vow-s paper0 flush"><div class="wrap"><div class="vow vals"><div>{tag(get(intro, "tag"))}<h2>{tone(get(intro, "h2"))}</h2>{"".join(f"<p>{rich(p)}</p>" for p in every(intro, "p"))}</div><ul>{vals}</ul></div></div></section>')
    out += [steps(S[5]), offices(S[6]), banner(S[7], 'office', 'Meeting in a glass-walled office', 'flush'), enquiry(('consulting', 'Two people talking at a table by a window'))]
    return S, '\n'.join(out)


def rows_list(items):
    lis = []
    for n, t, p, link in items:
        lis.append(f'<li><span class="n">{n}</span><h3>{esc(t)}</h3><p>{rich(p)}</p><a class="go" href="{link[1]}"' + (f'>{arrow(link[0])}</a>' if link[0] else f' aria-label="{html.escape(t)}">{NE}</a>') + '</li>')
    return f'<ul class="rows">{"".join(lis)}</ul>'


def enquiry(photo=None):
    """the form section, worded from the Contact Us copy"""
    t = parse('contact-us')[1]
    h2s, ps = every(t, 'h2'), every(t, 'p')
    det = []
    for p in ps[1:]:
        m = re.fullmatch(r'\*\*(.+?)\*\* (.*)', p)
        if not m: continue
        if m[1] != 'Email': det.append(f'<div><dt>{esc(m[1])}</dt><dd>{esc(m[2])}</dd></div>')
        elif CFG['email']: det.append(f'<div><dt>Email</dt><dd><a href="mailto:{CFG["email"]}">{esc(CFG["email"])}</a></dd></div>')
    lead = next(p for p in ps if p.startswith('Complete the enquiry form'))
    areas = ''.join(f'<label><input type="checkbox" name="area" value="{html.escape(n)}"><span>{esc(n)}</span></label>' for n, _ in short_copy())
    pic = f'<div class="photo" data-drift>{img(photo[0], photo[1], "(max-width:900px) 92vw, 600px")}</div>' if photo else ''
    return f'''<section class="ask" id="ask"><div class="wrap"><div class="l">{tag(get(t, "tag"))}<h2>{tone(h2s[0])}</h2><p>{rich(ps[0])}</p><dl>{"".join(det)}</dl>{pic}</div>
<form id="enquiry" class="form" action="/api/enquiry" method="post"><h2>{esc(h2s[1])}</h2><p>{rich(lead)}</p>
<div class="f"><label for="f-name">Name</label><input id="f-name" name="name" autocomplete="name" maxlength="120" required></div>
<div class="f half"><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email" maxlength="200" required></div>
<div class="f half"><label for="f-phone">Phone (optional)</label><input id="f-phone" name="phone" type="tel" autocomplete="tel" maxlength="40"></div>
<fieldset><legend>How can we help? (optional)</legend><div class="opts">{areas}</div></fieldset>
<div class="f"><label for="f-message">Message</label><textarea id="f-message" name="message" rows="5" maxlength="5000" required></textarea></div>
<div class="hp" aria-hidden="true"><label for="f-website">Leave this empty</label><input id="f-website" name="website" tabindex="-1" autocomplete="off"></div>
<button class="btn white" type="submit"><b>Send enquiry</b></button><p class="status" role="status"></p></form></div></section>'''


def contact():
    S = parse('contact-us')
    h = S[0]
    out = [f'<section class="top-line slim"><div class="wrap">{tag(get(h, "tag"))}<div class="under"><h1>{tone(get(h, "h1"))}</h1><p class="lead">{rich(get(h, "p"))}</p></div></div></section>', enquiry()]
    intro, items = split_items(S[2])
    out.append(f'<section class="paper0"><div class="wrap">{head(intro)}{rows_list([(get(i, "num"), get(i, "h3"), get(i, "p"), ("", "/" + SERVICES[k][0] + "/")) for k, i in enumerate(items)])}</div></section>')
    out.append(banner(S[3], 'contact', 'Woman working on a laptop at a window desk', 'flush'))
    return S, '\n'.join(out)


# ---------- frame ----------
INLINE = "document.documentElement.classList.add('js');setTimeout(function(){window.siteReady||document.documentElement.classList.remove('js')},4000)"
ver = lambda f: hashlib.sha256((SITE / 'assets' / f).read_bytes()).hexdigest()[:10]
extra = [(n, s) for n, s in (('Privacy Policy', 'privacy-policy'), ('Terms & Conditions', 'terms-conditions')) if (CONTENT / f'{s}.md').exists()]


def frame(path, title, desc, main, dark=False, index=True):
    cur = lambda p: ' aria-current="page"' if p == path else ''
    brief = short_copy()
    sub = ''.join(f'<li><a href="/{s[0]}/"{cur("/" + s[0] + "/")}>{DRAW["art"][k]}<span><b>{esc(FULL[k])}</b><small>{esc(brief[k][1])}</small></span></a></li>' for k, s in enumerate(SERVICES))
    fsvc = ''.join(f'<li><a href="/{s[0]}/">{esc(s[4])}</a></li>' for s in SERVICES)
    legal = ' · '.join(f'<a href="/{s}/">{esc(n)}</a>' for n, s in extra)
    in_svc = path == '/services/' or path.strip('/') in [s[0] for s in SERVICES]
    logo = 'logo-light' if dark else 'logo-dark'
    seo = f'<link rel="canonical" href="{URL}{path}">\n<meta property="og:url" content="{URL}{path}">\n<meta property="og:image" content="{URL}/assets/img/share.jpg">\n' if URL and index else ''
    top = f'<div class="topbar"><div class="wrap"><p><span>Melbourne</span><span>Perth</span></p><p>Technology That Works. Security You Can Trust.</p></div></div>' if dark else ''
    w, h = SIZE['logo-light']
    return f'''<!doctype html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{'' if index else '<meta name="robots" content="noindex">' + chr(10)}<meta name="theme-color" content="{'#101C3A' if dark else '#F5F6F8'}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="BLUESPHERE IT">
<meta property="og:locale" content="en_AU">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
{seo}<link rel="preload" href="/assets/fonts/inter-latin-opsz-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="icon" type="image/png" href="/assets/img/icon.png">
<link rel="apple-touch-icon" href="/assets/img/icon.png">
<link rel="stylesheet" href="/assets/site.css?v={ver('site.css')}">
<script>{INLINE}</script>
<script src="/assets/site.js?v={ver('site.js')}" defer></script>
</head>
<body{' class="on-photo"' if dark else ''}>
<a class="skip" href="#main">Skip to content</a>
{AU if '#au' in main else ''}{top}
<header class="top">
<a class="brand" href="/"><img src="/assets/img/{logo}.webp" alt="BLUESPHERE IT" width="{w}" height="{h}"></a>
<button class="burger" type="button" aria-expanded="false" aria-controls="nav" aria-label="Menu"><i></i><i></i></button>
<nav id="nav" aria-label="Main">
<a href="/"{cur('/')}>Home</a>
<div class="drop{' here' if in_svc else ''}"><a href="/services/"{cur('/services/')}>Services</a><button class="more" type="button" aria-expanded="false" aria-controls="sub" aria-label="Show services">{CARET}</button><ul id="sub">{sub}<li><a class="all" href="/services/"><span>Explore Our Services</span>{NE}</a></li></ul></div>
<a href="/about-us/"{cur('/about-us/')}>About Us</a>
<a class="btn{' white' if dark else ''}" href="/contact-us/"{cur('/contact-us/')}><b>Contact Us</b></a>
</nav>
</header>
<main id="main">
{main}
</main>
<footer><div class="wrap">
<div class="cols">
<div><a class="brand" href="/"><img src="/assets/img/logo-light.webp" alt="BLUESPHERE IT" width="{w}" height="{h}" loading="lazy"></a><p>Technology That Works. Security You Can Trust.</p></div>
<div><h2>Quick Links</h2><ul><li><a href="/">Home</a></li><li><a href="/about-us/">About Us</a></li><li><a href="/services/">Services</a></li><li><a href="/contact-us/">Contact Us</a></li></ul></div>
<div><h2>Our Services</h2><ul class="fsvc">{fsvc}</ul></div>
</div>
<svg class="mark" viewBox="0 0 1000 118" aria-hidden="true"><text x="500" y="100" text-anchor="middle" textLength="994" lengthAdjust="spacingAndGlyphs">BLUESPHERE IT</text></svg>
<div class="legal"><p>© 2026 BLUESPHERE IT PTY LTD. All rights reserved.</p>{f'<p>{legal}</p>' if legal else ''}<p><span>Melbourne</span><span>Perth</span></p></div>
</div></footer>
</body>
</html>
'''


def plain(name):
    S = parse(name)
    toks = [x for s in S for x in s]
    body = ''.join({'h2': f'<h2>{rich(str(v))}</h2>', 'h3': f'<h3>{rich(str(v))}</h3>', 'p': f'<p>{rich(str(v))}</p>', 'lead': f'<p><strong>{esc(str(v))}</strong></p>'}.get(k, bullets(v, 'dots') if k == 'ul' else '') for k, v in toks if k != 'h1')
    return get(toks, 'h1'), f'<section class="top-line slim"><div class="wrap"><h1>{esc(get(toks, "h1"))}</h1></div></section><section class="paper0"><div class="wrap legal-text">{body}</div></section>'


FULL = [get(i, 'h3') for i in split_items(parse('home')[1])[1]]


def write(path, doc):
    p = SITE / path.strip('/') / 'index.html' if not path.endswith('.html') else SITE / path.strip('/')
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(doc)


def main():
    pages = []
    for path, title, make, dark in [('/', 'BLUESPHERE IT | Managed IT, Cybersecurity, Cloud Solutions', home, True), ('/services/', 'Our Services | BLUESPHERE IT', services_page, False),
                                    ('/about-us/', 'About Us | BLUESPHERE IT', about, False), ('/contact-us/', 'Contact Us | BLUESPHERE IT', contact, False)]:
        S, body = make()
        write(path, frame(path, title, get(S[0], 'p'), body, dark)); pages.append(path)
    for k, s in enumerate(SERVICES):
        S, body = service_page(*s)
        write(f'/{s[0]}/', frame(f'/{s[0]}/', f'{FULL[k]} | BLUESPHERE IT', get(S[0], 'p'), body)); pages.append(f'/{s[0]}/')
    for n, s in extra:
        h1, body = plain(s)
        write(f'/{s}/', frame(f'/{s}/', f'{h1} | BLUESPHERE IT', h1, body)); pages.append(f'/{s}/')
    small = lambda h1, p, l: f'<section class="top-line lone"><div class="wrap"><h1>{esc(h1)}</h1><p class="lead">{esc(p)}</p><div class="acts">{btn(l)}</div></div></section>'
    write('/404.html', frame('/404.html', 'Page not found | BLUESPHERE IT', 'Page not found', small('Page not found', 'This page does not exist or has moved.', ('Home →', '/')), index=False))
    write('/enquiry-sent/', frame('/enquiry-sent/', 'Enquiry sent | BLUESPHERE IT', 'Enquiry sent', small('Thank you. Your enquiry has been sent.', 'BLUESPHERE IT has received your message.', ('Home →', '/')), index=False))

    sha = base64.b64encode(hashlib.sha256(INLINE.encode()).digest()).decode()
    csp = f"default-src 'none'; script-src 'self' 'sha256-{sha}'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"
    noindex = '' if CFG['url'] else '  X-Robots-Tag: noindex\n'  # kept out of search until the final address is set
    (SITE / '_headers').write_text(f'''/*
{noindex}  Content-Security-Policy: {csp}
  Strict-Transport-Security: max-age=31536000
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()

/assets/fonts/*
  Cache-Control: public, max-age=31536000, immutable

/assets/img/*
  Cache-Control: public, max-age=604800
''')
    (SITE / '_redirects').write_text(''.join(f'{a} {b} 301\n{a.rstrip("/")} {b} 301\n' for a, b in RELINK.items()))
    (SITE / 'robots.txt').write_text('User-agent: *\nAllow: /\n' + (f'Sitemap: {URL}/sitemap.xml\n' if URL else ''))
    if URL:
        (SITE / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{URL}{p}</loc></url>\n' for p in pages) + '</urlset>\n')
    print(f'{len(pages)} pages built')


main()
