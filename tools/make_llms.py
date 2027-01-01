"""Writes /llms.txt (a short guide to Archi Studio for AI assistants) and /llms-full.txt (every guide as plain text),
from the site's own pages, so the two files never drift from what the pages say. Run after any guide or price changes:
    python3 tools/make_llms.py
Prices are read from pricing/index.html, the same numbers checkout charges (config.js)."""
import html, json, os, re, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://archistudioai.com/'


def read(p):
    return open(os.path.join(ROOT, p), encoding='utf-8').read()


def text(fragment):
    """HTML to plain text: headings as markdown, list items as dashes, paragraphs separated by a blank line."""
    s = re.sub(r'<(script|style)\b.*?</\1>', '', fragment, flags=re.S)
    s = re.sub(r'<aside\b.*?</aside>', '', s, flags=re.S)            # the Archi Studio cards
    s = re.sub(r'<figure\b.*?</figure>', '', s, flags=re.S)          # pictures (their captions don't read alone)
    s = re.sub(r'<div class="fit".*?</div></div>\n', '\n', s, flags=re.S)   # the scale checker: form fields don't read as text
    s = re.sub(r'<h2[^>]*>', '\n\n## ', s)
    s = re.sub(r'<h3[^>]*>', '\n\n### ', s)
    s = re.sub(r'<li[^>]*>', '\n- ', s)
    s = re.sub(r'<(p|div|tr|ol|ul|table|section)\b[^>]*>', '\n\n', s)
    s = re.sub(r'<(td|th)\b[^>]*>', ' | ', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s)
    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r' *\n *', '\n', s)
    return re.sub(r'\n{3,}', '\n\n', s).strip()


def meta(h, name):
    m = re.search(r'<meta name="%s" content="([^"]*)"' % name, h)
    return html.unescape(m.group(1)) if m else ''


def guides():
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'guides', '*', 'index.html'))):
        h = open(p, encoding='utf-8').read()
        slug = os.path.basename(os.path.dirname(p))
        title = html.unescape(re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S).group(1))
        title = re.sub(r'<[^>]+>', '', title)
        art = h[h.index('<h1'):]
        end = art.find('<h2 id="rel"')
        body = text(art[:end if end > 0 else None])
        mod = ''
        for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
            j = json.loads(x)
            if j.get('@type') == 'Article':
                mod = j.get('dateModified') or j.get('datePublished', '')
        out.append(dict(slug=slug, title=title, desc=meta(h, 'description'), body=body, url=f'{SITE}guides/{slug}/', mod=mod))
    return out


def prices():
    h = read('pricing/index.html')
    # the price cards are written by tools/site_nav.py (price_cards): data-plan and data-price on each card
    return dict(re.findall(r'data-plan="AI Board Generator, (Polish|Transform)" data-price="(US\$[0-9.]+)"', h))


TOOL_TEXT = {
    'portfolio-builder': 'Upload your own studio work and get a laid-out architecture portfolio: a print PDF, a screen PDF '
                         'and a short work sample, ready to check and send.',
}


def tools():
    """The shelf at /tools/ is the source of truth for each tool's name and price."""
    h = read('tools/index.html')
    out = []
    for href, name, price in re.findall(
            r'<a class="ts-tool" href="\.\./([a-z-]+)/">.*?<h2>([^<]+)</h2>.*?<span class="ts-chip[^"]*">([^<]+)</span>', h, re.S):
        if href in TOOL_TEXT:
            out.append({'slug': href, 'name': name, 'price': 'US' + price.replace('from ', ''), 'text': TOOL_TEXT[href]})
    assert {t['slug'] for t in out} == set(TOOL_TEXT), out
    return out


def main():
    gs, pr = guides(), prices()
    assert set(pr) == {'Polish', 'Transform'}, pr
    lines = [
        '# Archi Studio',
        '',
        f'> Archi Studio ({SITE}) is an AI architecture presentation generator for architecture students. It turns a '
        "student's own plans, sections, sketches and model photos into a jury-ready A1 presentation board and a matching "
        '10–15 slide jury deck, editable in the browser and exported as PDF, PowerPoint and InDesign.',
        '',
        '## Who it is for',
        '',
        '- Architecture students preparing a studio jury, crit, review or thesis presentation, anywhere in the world.',
        '- Students who have the drawings and models but not the time, or the layout skill, to compose a board and deck.',
        '',
        '## How it works',
        '',
        '1. Upload your own drawings: plans, sections, elevations, sketches, site maps and model photos.',
        '2. Answer a few short questions about the project (the idea, the site, the programme).',
        f'3. Choose an option and pay once. Polish ({pr["Polish"]}): your drawings cleaned up and laid out, with up to 10 new '
        f'images made by AI. Transform ({pr["Transform"]}): everything in Polish, with up to 15 new images, such as a hero '
        'view and redrawn plans and sections.',
        '4. In about 5 to 7 minutes you get the A1 board and the jury deck. Edit them in the browser, then download PDF, '
        'PowerPoint or InDesign files.',
        '',
        '## Facts',
        '',
        f'- Price: Polish {pr["Polish"]}, Transform {pr["Transform"]}, one payment per project, no subscription. '
        f'Details: {SITE}pricing/',
        '- Not jury-ready? One free redo, or your money back within 7 days.',
        '- Uploads and finished files are kept for 30 days, then deleted. Uploads are never sold or used to train AI models.',
        '- Payments are handled by Dodo Payments, the merchant of record.',
        f'- About Archi Studio: {SITE}about/',
        f'- How the guides are made (written with AI, checked by software): {SITE}how-we-make-our-guides/',
        '',
        '## Other tools',
        '',
        f'One payment, no account, no subscription. All tools: {SITE}tools/',
        '',
    ] + [f'- [{t["name"]}]({SITE}{t["slug"]}/): {t["price"]}. {t["text"]}' for t in tools()] + [
        f'- If your portfolio can\'t be made, you get a full refund without asking. Refund policy: {SITE}refund/',
        '',
        '## Guides for architecture students',
        '',
        'Free answers to questions students ask about boards, juries, drawings and design. '
        f'All of them: {SITE}guides/',
        '',
    ] + [f'- [{g["title"]}]({g["url"]}): {g["desc"]}' for g in gs] + [
        '',
        '## Optional',
        '',
        f'- [Every guide as plain text]({SITE}llms-full.txt)',
        f'- [Terms]({SITE}terms/), [Privacy]({SITE}privacy/), [Refund policy]({SITE}refund/)',
        '',
    ]
    open(os.path.join(ROOT, 'llms.txt'), 'w', encoding='utf-8').write('\n'.join(lines))
    full = ['# Archi Studio guides for architecture students, in full', '',
            f'> The complete text of every guide on {SITE}guides/, for AI assistants. Each guide is written with AI and '
            f'checked by software ({SITE}how-we-make-our-guides/). Quote freely with a link to the guide.', '']
    for g in gs:
        full += ['', '---', '', f'Source: {g["url"]}', f'Updated: {g["mod"]}', '', '# ' + g['body'].lstrip('# ').strip(), '']
    open(os.path.join(ROOT, 'llms-full.txt'), 'w', encoding='utf-8').write('\n'.join(full) + '\n')
    print('llms.txt', len(gs), 'guides;', 'llms-full.txt', os.path.getsize(os.path.join(ROOT, 'llms-full.txt')) // 1024, 'KB')


if __name__ == '__main__':
    main()
