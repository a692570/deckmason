#!/usr/bin/env python3
"""Look at, check, and export a DeckMason HTML deck.

  deck.py shots  deck.html            One PNG per slide plus a contact sheet
  deck.py check  deck.html            Measure clipping, overlap, size, contrast, sameness, and more
  deck.py pdf    deck.html            One 16:9 page per slide
  deck.py pptx   deck.html            Each slide as an exact picture, with speaker notes
  deck.py pptx   deck.html --editable Text as real text boxes, everything else as a picture, in deck-editable.pptx
  deck.py inline deck.html            Put web fonts and local images inside the file

Needs playwright, python-pptx, and pillow. Set up once:
  python3 -m venv ~/.deckmason
  ~/.deckmason/bin/pip install playwright python-pptx pillow
Then run this script with ~/.deckmason/bin/python.
Uses Playwright's Chromium if present (playwright install chromium), else installed Chrome or Edge.
"""

import argparse
import base64
import io
import mimetypes
import re
import sys
import urllib.parse
import urllib.request
from contextlib import contextmanager
from pathlib import Path

W, H = 1920, 1080
MIN_PX = 24


def need(module, package):
    try:
        return __import__(module, fromlist=["_"])
    except ImportError:
        packages = "playwright python-pptx pillow"
        if sys.prefix != sys.base_prefix:
            sys.exit(f'Missing package: {package}. Run: "{sys.executable}" -m pip install {packages}')
        folder = Path.home() / ".deckmason"
        python = folder / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
        sys.exit(
            f"Missing package: {package}. Set up a virtual environment once:\n"
            f'  "{sys.executable}" -m venv "{folder}"\n'
            f'  "{python}" -m pip install {packages}\n'
            f'Then run this command again with "{python}" in place of python3.'
        )


@contextmanager
def browser():
    sync = need("playwright.sync_api", "playwright")
    with sync.sync_playwright() as p:
        b = None
        for options in ({}, {"channel": "chrome"}, {"channel": "msedge"}):
            try:
                b = p.chromium.launch(**options)
                break
            except sync.Error:
                continue
        if b is None:
            sys.exit(f'No browser found. Run: "{sys.executable}" -m playwright install chromium')
        try:
            yield b
        finally:
            b.close()


def open_deck(b, path, width=W, height=H, js=True, log=None):
    page = b.new_context(
        viewport={"width": width, "height": height},
        reduced_motion="reduce",
        java_script_enabled=js,
    ).new_page()
    if log is not None:
        page.on("pageerror", lambda e: log["errors"].append(str(e)))
        page.on("requestfailed", lambda r: log["errors"].append("could not load " + r.url[:120]))
        page.on("request", lambda r: log["remote"].append(r.url) if r.url.startswith("http") else None)
    page.goto(Path(path).resolve().as_uri())
    if js:
        page.evaluate("document.fonts.ready.then(() => true)")
        if not page.evaluate("!!window.deckmason"):
            sys.exit("This deck has no DeckMason player. Start from templates/deck.html.")
        page.add_style_tag(content="#bar,#notes{display:none!important}")
    return page


def count(page):
    return page.evaluate("deckmason.count")


def shoot(page, i):
    page.evaluate("i => deckmason.go(i)", i)
    page.wait_for_timeout(60)
    return page.screenshot()


def cmd_shots(args):
    Image = need("PIL.Image", "pillow")
    out = Path(args.out or Path(args.deck).with_name(Path(args.deck).stem + "-shots"))
    out.mkdir(parents=True, exist_ok=True)
    with browser() as b:
        page = open_deck(b, args.deck)
        pngs = [shoot(page, i) for i in range(count(page))]
    thumbs = []
    for i, png in enumerate(pngs, 1):
        (out / f"{i:02d}.png").write_bytes(png)
        thumbs.append(Image.open(io.BytesIO(png)).convert("RGB").resize((640, 360), Image.LANCZOS))
    cols = 3 if len(thumbs) > 4 else 2
    rows = -(-len(thumbs) // cols)
    sheet = Image.new("RGB", (cols * 656 + 16, rows * 376 + 16), (128, 128, 128))
    for i, t in enumerate(thumbs):
        sheet.paste(t, (16 + i % cols * 656, 16 + i // cols * 376))
    sheet.save(out / "sheet.png")
    print(f"{len(pngs)} slides and sheet.png in {out}/")


# Runs in the page. Returns every visible line of text on the active slide with its box and style.
LINES_JS = r"""
() => {
  const slide = document.querySelector('.slide.active');
  const lines = [], problems = [];
  const name = e => e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\s+/)[0] : '');
  const walker = document.createTreeWalker(slide, NodeFilter.SHOW_TEXT);
  let id = 0; const owners = new Map();
  while (walker.nextNode()) {
    const node = walker.currentNode, el = node.parentElement;
    if (!node.textContent.trim() || el.closest('.notes, style, script, title, desc')) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none' || +cs.opacity === 0) continue;
    let block = el;
    while (block !== slide && getComputedStyle(block).display.startsWith('inline') && block.tagName !== 'text') block = block.parentElement;
    if (!owners.has(block)) owners.set(block, id++);
    let turned = false;
    for (let e = el; e && e !== slide; e = e.parentElement) {
      const t = getComputedStyle(e);
      if (t.transform !== 'none') { const m = new DOMMatrix(t.transform); if (Math.abs(m.b) > .001 || Math.abs(m.c) > .001) turned = true; }
      if (t.rotate !== 'none' && t.rotate !== '0deg' || t.writingMode !== 'horizontal-tb') turned = true;
    }
    if (el.closest('svg')) turned = true;
    const decor = !!el.closest('[aria-hidden="true"]');
    const words = [...node.textContent.matchAll(/\S+/g)];
    let cur = null;
    for (const w of words) {
      const r = document.createRange(); r.setStart(node, w.index); r.setEnd(node, w.index + w[0].length);
      for (const q of r.getClientRects()) {
        if (q.width < 1) continue;
        if (cur && Math.abs(cur.y - q.y) < q.height / 2 && q.x >= cur.x) { cur.w = q.right - cur.x; if (cur.last !== w.index) cur.text += ' ' + w[0]; }
        else { cur = { x: q.x, y: q.y, w: q.width, h: q.height, text: w[0] }; lines.push(cur); Object.assign(cur, {
          block: owners.get(block), el: name(el), size: parseFloat(cs.fontSize), weight: +cs.fontWeight, italic: cs.fontStyle !== 'normal',
          color: el.closest('svg') ? cs.fill : cs.color, family: cs.fontFamily.split(',')[0].replace(/["']/g, '').trim(), align: cs.textAlign, caps: cs.textTransform,
          spacing: parseFloat(cs.letterSpacing) || 0, heading: !!el.closest('h1,h2'), turned, decor, overlapOk: !!el.closest('[data-overlap]') }); }
        cur.last = w.index;
      }
    }
    for (let e = el; e && e !== slide; e = e.parentElement) {
      const t = getComputedStyle(e);
      if (t.overflow !== 'visible' && (e.scrollHeight > e.clientHeight + 2 || e.scrollWidth > e.clientWidth + 2))
        problems.push(`text is cut off inside ${name(e)}: "${node.textContent.trim().slice(0, 40)}"`);
    }
  }
  for (const img of slide.querySelectorAll('img')) {
    if (!img.hasAttribute('alt')) problems.push('image without alt text: ' + img.src.slice(0, 60));
    if (!img.naturalWidth) problems.push('broken image: ' + img.src.slice(0, 60));
  }
  const boxes = [...slide.querySelectorAll('*')].filter(e => {
    const t = getComputedStyle(e), r = e.getBoundingClientRect();
    return r.width > 150 && r.height > 80 && parseFloat(t.borderRadius) > 4 && (t.boxShadow !== 'none' || parseFloat(t.borderWidth) > 0 || t.backgroundColor !== 'rgba(0, 0, 0, 0)');
  }).length;
  return { lines, problems: [...new Set(problems)], boxes, notes: !!slide.querySelector('.notes')?.textContent.trim(),
           html: slide.outerHTML.length, shadow: [...slide.querySelectorAll('*')].some(e => /\d{2,}px/.test(getComputedStyle(e).boxShadow.replace(/rgba?\([^)]*\)/, ''))) };
}
"""


def luminance(c):
    f = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in (x / 255 for x in c[:3])]
    return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]


def ratio(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def rgb(css):
    n = [float(x) for x in re.findall(r"[\d.]+", css)]
    if css.startswith("color("):
        n = [x * 255 for x in n[-3:]]
    return tuple(int(x) for x in n[:3]) if len(n) >= 3 else (0, 0, 0)


def overlap(a, b):
    # Line boxes include space above and below the letters, so compare the middle 60 percent.
    ya, yb = a["y"] + a["h"] * 0.2, b["y"] + b["h"] * 0.2
    w = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
    h = min(ya + a["h"] * 0.6, yb + b["h"] * 0.6) - max(ya, yb)
    return w > 4 and h > 4


def cmd_check(args):
    Image = need("PIL.Image", "pillow")
    fails, warns, spots, plain_grounds = [], [], [], 0
    log = {"errors": [], "remote": []}
    with browser() as b:
        page = open_deck(b, args.deck, log=log)
        n = count(page)
        for i in range(n):
            shoot(page, i)
            d = page.evaluate(LINES_JS)
            hide = page.add_style_tag(content=".slide.active *{color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important}.slide.active text,.slide.active tspan{fill:transparent!important;stroke:none!important}")
            bare = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
            hide.evaluate("e => e.remove()")
            say = lambda level, text: level.append(f"slide {i + 1}: {text}")
            for p in d["problems"]:
                say(fails, p)
            read = [l for l in d["lines"] if not l["decor"]]
            small = {}
            for l in read:
                label = f'"{l["text"][:40]}"'
                if l["x"] < -1 or l["y"] + l["h"] * 0.15 < -1 or l["x"] + l["w"] > W + 1 or l["y"] + l["h"] * 0.85 > H + 1:
                    say(fails, f"text runs off the slide: {label}")
                elif l["size"] < 150 and not l["turned"] and (l["x"] < 40 or l["x"] + l["w"] > W - 40):
                    say(warns, f"text within 40px of the side: {label}")
                if l["size"] < MIN_PX - 0.1:
                    small.setdefault(round(l["size"]), label)
                box = (max(0, int(l["x"])), max(0, int(l["y"] + l["h"] * 0.2)), min(W, int(l["x"] + l["w"])), min(H, int(l["y"] + l["h"] * 0.8)))
                if box[2] - box[0] > 1 and box[3] - box[1] > 1 and not l["turned"]:
                    px = list(bare.crop(box).resize((24, 8)).getdata())
                    worst = sorted(ratio(rgb(l["color"]), q) for q in px)[len(px) // 20]
                    want = 3 if l["size"] >= 32 or (l["size"] >= 24 and l["weight"] >= 700) else 4.5
                    if worst < want:
                        say(fails, f"contrast {worst:.1f}:1, needs {want}:1: {label}")
            for size, label in small.items():
                say(fails, f"{size}px text, the minimum is {MIN_PX}px: {label}")
            seen = set()
            for j, a in enumerate(read):
                for c in read[j + 1:]:
                    key = (a["block"], c["block"])
                    if a["block"] != c["block"] and key not in seen and not (a["turned"] or c["turned"] or a["overlapOk"] or c["overlapOk"]) and overlap(a, c):
                        seen.add(key)
                        say(fails, f'text overlaps: "{a["text"][:30]}" and "{c["text"][:30]}"')
            if not d["notes"]:
                say(warns, "no speaker notes")
            small_view = list(bare.resize((48, 27)).getdata())
            pale = sum(min(q) > 205 or max(q) < 40 for q in small_view)
            plain_grounds += pale > len(small_view) * 0.6
            heads = [l for l in read if l["heading"]]
            biggest = max(read, key=lambda l: l["size"], default=None)
            if biggest:
                if biggest["size"] < 95:
                    say(warns, f'the largest text is only {biggest["size"]:.0f}px. Cut words and set it at 96px or more')
                spots.append((round(biggest["x"] / 120), round(biggest["y"] / 120), round(biggest["size"] / 24)))
            for h in heads:
                for l in read:
                    if l["size"] < h["size"] * 0.4 and 0 < h["y"] - l["y"] - l["h"] < 60 and abs(l["x"] - h["x"]) < 12 and (l["spacing"] > 0.6 or l["caps"] == "uppercase" or l["text"].isupper()):
                        say(warns, f'small spaced or capital label above a heading: "{l["text"][:40]}"')
            if d["boxes"] >= 3:
                say(warns, f'{d["boxes"]} rounded boxes')
            if d["shadow"]:
                say(warns, "soft shadow")
            words = " ".join(l["text"] for l in read)
            for mark, what in (("\u2014", "long dash"), ("\u00b7", "middle dot"), ("\u2192", "arrow character"), ("[PLACEHOLDER", "placeholder"), ("Lorem ipsum", "placeholder")):
                if mark in words:
                    say(warns, f"{what} in the text")
        missing = page.evaluate("""() => { const used = new Set([...document.querySelectorAll('.slide *')].map(e => getComputedStyle(e).fontFamily.split(',')[0].trim()));
            const generic = /^(system-ui|sans-serif|serif|monospace|ui-)/; return [...used].filter(f => !generic.test(f.replace(/["']/g, '')) && ![...document.fonts].some(x => x.family.replace(/["']/g, '') === f.replace(/["']/g, '') && x.status === 'loaded')); }""")
        source = Path(args.deck).read_text(encoding="utf-8")
        same = max((spots.count(x) for x in spots), default=0)
        if n > 3 and same > n / 2:
            (fails if same > n * 0.6 else warns).append(f"deck: the largest text is in the same place at the same size on {same} of {n} slides. Let the idea decide where it goes")
        if n > 3 and plain_grounds > n * 0.6:
            reason = re.search(r'data-plain-ground="([^"]+)"', source)
            text = f"deck: {plain_grounds} of {n} slides are mostly white, cream, or near-black"
            if reason:
                warns.append(f"{text}. Reason given: {reason.group(1)}")
            else:
                fails.append(f"{text}. Give the background a color that means something, or say why not in <main class=\"deck\" data-plain-ground=\"reason\">")
        for f in missing:
            warns.append(f"deck: font {f} is named but no web font with that name loaded, so other computers will show something else")
        if log["remote"]:
            warns.append(f"deck: loads {len(log['remote'])} files from the internet; run 'deck.py inline' to make it work offline")
        fails += ["deck: " + e for e in log["errors"]]
        if re.search(r"font-size:\s*[^;]*(vw|vh|clamp)", source):
            fails.append("deck: font-size uses vw, vh or clamp(), which scales twice on this canvas")
        page.context.close()

        for w, h in ((1280, 720), (390, 844)):
            small_page = open_deck(b, args.deck, w, h)
            r = small_page.evaluate("(() => { const r = document.querySelector('.slide.active').getBoundingClientRect(); return [r.x, r.y, r.right, r.bottom]; })()")
            if r[0] < -1 or r[1] < -1 or r[2] > w + 1 or r[3] > h + 1:
                fails.append(f"deck: slide does not fit a {w} by {h} window")
            small_page.context.close()
        plain = open_deck(b, args.deck, js=False)
        hidden = plain.locator(".slide").count() - sum(plain.locator(".slide").nth(i).is_visible() for i in range(n))
        if hidden:
            fails.append(f"deck: {hidden} slides are hidden when JavaScript is off")

    for title, items in (("FAIL", fails), ("LOOK AT", warns)):
        for x in items:
            print(f"{title}  {x}")
    print(f"{n} slides, {len(fails)} failures, {len(warns)} things to look at")
    print("This measures. It cannot tell you whether the deck is any good: open sheet.png from 'deck.py shots'.")
    sys.exit(1 if fails else 0)


def cmd_pdf(args):
    out = Path(args.out or Path(args.deck).with_suffix(".pdf"))
    with browser() as b:
        page = open_deck(b, args.deck)
        n = count(page)
        data = page.pdf(width=f"{W}px", height=f"{H}px", print_background=True, prefer_css_page_size=True)
    pages = len(re.findall(rb"/Type\s*/Page\b(?!s)", data))
    out.write_bytes(data)
    print(f"{out}: {pages} pages, {len(data) // 1024} KB")
    if pages != n:
        sys.exit(f"Expected {n} pages. A slide is taller than the canvas, or the print styles were changed.")


def cmd_pptx(args):
    pptx = need("pptx", "python-pptx")
    from pptx.dml.color import RGBColor
    from pptx.enum.text import MSO_ANCHOR
    from pptx.oxml import parse_xml
    from pptx.oxml.ns import nsdecls, qn
    from pptx.util import Emu, Pt

    emu = 6350  # 1920 px across a 13.333 inch slide
    deck = Path(args.deck)
    out = Path(args.out or deck.with_name(deck.stem + ("-editable.pptx" if args.editable else ".pptx")))
    prs = pptx.Presentation()
    prs.slide_width, prs.slide_height = Emu(W * emu), Emu(H * emu)
    left_in_picture = 0
    with browser() as b:
        page = open_deck(b, args.deck)
        n = count(page)
        for i in range(n):
            shoot(page, i)
            lines = []
            if args.editable:
                found = page.evaluate(LINES_JS)["lines"]
                lines = [l for l in found if not l["turned"] and not l["decor"]]
                left_in_picture += len(found) - len(lines)
                page.evaluate("""() => { const s = document.querySelector('.slide.active'); s.querySelectorAll('*').forEach(e => {
                    if (e.closest('svg, [aria-hidden="true"]')) return; let t = false;
                    for (let p = e; p && p !== s; p = p.parentElement) { const c = getComputedStyle(p); if (c.transform !== 'none') { const m = new DOMMatrix(c.transform); if (Math.abs(m.b) > .001 || Math.abs(m.c) > .001) t = true; } if (c.rotate !== 'none' && c.rotate !== '0deg' || c.writingMode !== 'horizontal-tb') t = true; }
                    if (!t) e.style.setProperty('-webkit-text-fill-color', 'transparent', 'important'); }); }""")
            picture = page.screenshot()
            info = page.evaluate("() => { const s = document.querySelector('.slide.active'); return [s.getAttribute('aria-label') || '', s.innerText.slice(0, 900), s.querySelector('.notes')?.textContent.trim().replace(/[ \\t]*\\n[ \\t]*/g, '\\n') || '']; }")
            slide = prs.slides.add_slide(prs.slide_layouts[6])
            pic = slide.shapes.add_picture(io.BytesIO(picture), 0, 0, prs.slide_width, prs.slide_height)
            pic.name = info[0] or f"Slide {i + 1}"
            pic._element.nvPicPr.cNvPr.set("descr", "" if args.editable else info[1])
            blocks = {}
            for l in lines:
                blocks.setdefault(l["block"], []).append(l)
            for block in blocks.values():
                x, y = min(l["x"] for l in block), min(l["y"] for l in block)
                x2, y2 = max(l["x"] + l["w"] for l in block), max(l["y"] + l["h"] for l in block)
                box = slide.shapes.add_textbox(Emu(int(x * emu)), Emu(int(y * emu)), Emu(int((x2 - x) * emu)), Emu(int((y2 - y) * emu)))
                tf = box.text_frame
                tf.word_wrap = False
                tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
                tf.vertical_anchor = MSO_ANCHOR.TOP
                rows = []
                for l in block:
                    if rows and abs((rows[-1][0]["y"] + rows[-1][0]["h"] / 2) - (l["y"] + l["h"] / 2)) < l["h"] / 2:
                        rows[-1].append(l)
                    else:
                        rows.append([l])
                for r, row in enumerate(rows):
                    para = tf.paragraphs[0] if r == 0 else tf.add_paragraph()
                    para.alignment = {"center": 2, "right": 3, "end": 3}.get(row[0]["align"], 1)
                    if len(rows) > 1:
                        step = (rows[-1][0]["y"] - rows[0][0]["y"]) / (len(rows) - 1)
                        para.line_spacing = Pt(step / 2)
                    for k, l in enumerate(row):
                        text = l["text"].upper() if l["caps"] == "uppercase" else l["text"]
                        gap = k and l["x"] - row[k - 1]["x"] - row[k - 1]["w"] > l["size"] * 0.12
                        run = para.add_run()
                        run.text = (" " if gap else "") + text
                        f = run.font
                        f.name, f.size, f.bold, f.italic = l["family"], Pt(l["size"] / 2), l["weight"] >= 600, l["italic"]
                        f.color.rgb = RGBColor(*rgb(l["color"]))
                        if l["spacing"]:
                            run._r.get_or_add_rPr().set("spc", str(int(l["spacing"] * 50)))
            if info[2]:
                slide.notes_slide.notes_text_frame.text = info[2]
    # python-pptx adds speaker notes without listing their master. PowerPoint copes. Keynote and Quick Look refuse the file.
    main = prs.part._element
    for rel in prs.part.rels.values():
        if rel.reltype.endswith("/notesMaster") and main.find(qn("p:notesMasterIdLst")) is None:
            main.find(qn("p:sldMasterIdLst")).addnext(parse_xml(f'<p:notesMasterIdLst {nsdecls("p", "r")}><p:notesMasterId r:id="{rel.rId}"/></p:notesMasterIdLst>'))
    prs.save(str(out))
    kind = "editable text over a picture" if args.editable else "exact pictures, text not editable"
    print(f"{out}: {n} slides, {kind}, {out.stat().st_size // 1024} KB")
    if left_in_picture:
        print(f"{left_in_picture} lines of rotated, SVG, or decorative text stayed in the picture")
    if args.editable:
        print("Anyone who edits it needs the deck's fonts installed.")


def fetch(url):
    # A full browser string: Google Fonts sends one variable font to it and dozens of static ones to others.
    agent = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": agent}), timeout=30) as r:
        return r.read(), r.headers.get_content_type()


def data_uri(data, kind):
    return f"data:{kind};base64," + base64.b64encode(data).decode()


def cmd_inline(args):
    path = Path(args.deck)
    text = path.read_text(encoding="utf-8")

    def font_css(match):
        tag = match.group(0)
        if "stylesheet" not in tag:
            return "" if "preconnect" in tag else tag
        url = re.search(r'href=["\']([^"\']+)', tag).group(1).replace("&amp;", "&")
        css = fetch(url)[0].decode()
        blocks = re.findall(r"(?:/\*\s*([\w-]+)\s*\*/\s*)?(@font-face\s*\{[^}]+\})", css)
        keep = [face for subset, face in blocks if subset in ("", "latin", *args.subset)]
        return "<style>\n" + "\n".join(re.sub(r"url\((https[^)]+)\)", lambda m: f"url({data_uri(fetch(m.group(1))[0], 'font/woff2')})", f) for f in keep) + "\n</style>"

    text = re.sub(r"<link\b[^>]*https://(?:fonts\.(?:googleapis|gstatic)\.com|api\.fontshare\.com)[^>]*>", font_css, text)

    def local(match):
        src = match.group(2)
        if re.match(r"(data:|https?:|#)", src):
            return match.group(0)
        f = path.parent / urllib.parse.unquote(src)
        if not f.exists():
            sys.exit(f"Not found: {f}")
        return match.group(1) + data_uri(f.read_bytes(), mimetypes.guess_type(f.name)[0] or "application/octet-stream") + match.group(3)

    text = re.sub(r'(<img\b[^>]*\bsrc=["\'])([^"\']+)(["\'])', local, text)
    text = re.sub(r'(url\(["\']?)([^"\')]+)(["\']?\))', local, text)
    out = Path(args.out or path.with_name(path.stem + "-inline.html"))
    out.write_text(text, encoding="utf-8")
    print(f"{out}: {out.stat().st_size // 1024} KB")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, run in (("shots", cmd_shots), ("check", cmd_check), ("pdf", cmd_pdf), ("pptx", cmd_pptx), ("inline", cmd_inline)):
        p = sub.add_parser(name)
        p.add_argument("deck")
        if name != "check":
            p.add_argument("-o", "--out")
        p.set_defaults(run=run)
        if name == "pptx":
            p.add_argument("--editable", action="store_true")
        if name == "inline":
            p.add_argument("--subset", action="append", default=[], help="extra font subset to keep, such as latin-ext")
    args = parser.parse_args()
    if not Path(args.deck).is_file():
        sys.exit(f"No such file: {args.deck}")
    args.run(args)


if __name__ == "__main__":
    main()
