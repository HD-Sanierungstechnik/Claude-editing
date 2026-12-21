#!/usr/bin/env python3
"""E-Book als PDF setzen (READCHARGE-Satz): Cover, Titelei, Inhaltsverzeichnis, Kapitel, Anhang.

    python3 scripts/build_book.py brands/ebook/books/traders-north-star            # Buch + Leseprobe + Bilder
    python3 scripts/build_book.py brands/ebook/books/traders-north-star --nur buch

Manuskript: <buch>/manuskript/*.md, sortiert nach Dateiname.
  00-*.md        Einleitung (ohne Nummer)        NN-teil-*.md   Teil-Seite (dunkel)
  NN-kap-*.md    Kapitel (automatisch nummeriert) 50-*.md        Schluss
  60-*.md        Anhang (jede '# Überschrift' = eigener Abschnitt A, B, C …)
Kästen im Markdown: <div class="merke|uebung|warnung|beispiel|formel|checkliste|plan|zitat" markdown="1">.
Angaben aus book.json: titel, untertitel, autor, impressum, leseprobe (Dateiliste), shop_url, cover.
Ausgabe: output/books/<slug>/  (PDFs, Cover-PNG, Gumroad-Bilder)
"""
import argparse, json, math, random, re, subprocess, sys, tempfile
from html import escape
from pathlib import Path

import markdown
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
LAYOUT = ROOT / "brands/ebook/books/_layout"
FONTS = ROOT / "assets/fonts/ebook"
ROEM = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"]


def md(text, prefix):
    h = markdown.markdown(text, extensions=["tables", "footnotes", "md_in_html", "attr_list"],
                          extension_configs={"footnotes": {"BACKLINK_TEXT": ""}})
    return h.replace('id="fn:', f'id="{prefix}fn:').replace('href="#fn:', f'href="#{prefix}fn:') \
            .replace('id="fnref:', f'id="{prefix}fnref:').replace('href="#fnref:', f'href="#{prefix}fnref:')


def split_h1(text):
    m = re.match(r"\s*#\s+(.+?)\n(.*)", text, re.S)
    return (m.group(1).strip(), m.group(2)) if m else ("", text)


# ---------- Bildelemente ----------
def sterne(seed, w=148, h=210, n=140, bis=1.0):
    r = random.Random(seed)
    out = []
    for _ in range(n):
        x, y = r.uniform(0, w), r.uniform(0, h * bis) ** 1.15 / (h * bis) ** .15
        s = r.choice([.18, .22, .28, .35, .45]) * (1.3 if r.random() < .06 else 1)
        o = r.uniform(.15, .7)
        out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{s:.2f}" fill="#E8E6E1" opacity="{o:.2f}"/>')
    return "".join(out)


def nordstern(cx, cy, s=1.0, farbe="#F4F1EA", glow="#3DDC97"):
    # 4-zackiger Stern mit kurzen Diagonalen, weicher Schein
    a, b, d = 11 * s, 1.3 * s, 4.2 * s
    p = (f"M{cx},{cy-a} Q{cx+b*.35},{cy-b*.35} {cx+a},{cy} Q{cx+b*.35},{cy+b*.35} {cx},{cy+a} "
         f"Q{cx-b*.35},{cy+b*.35} {cx-a},{cy} Q{cx-b*.35},{cy-b*.35} {cx},{cy-a}Z")
    q = (f"M{cx},{cy-d} Q{cx+.5*s},{cy-.5*s} {cx+d},{cy} Q{cx+.5*s},{cy+.5*s} {cx},{cy+d} "
         f"Q{cx-.5*s},{cy+.5*s} {cx-d},{cy} Q{cx-.5*s},{cy-.5*s} {cx},{cy-d}Z")
    return (f'<defs><radialGradient id="g{cx:.0f}"><stop offset="0" stop-color="{glow}" stop-opacity=".55"/>'
            f'<stop offset=".35" stop-color="{glow}" stop-opacity=".12"/><stop offset="1" stop-color="{glow}" stop-opacity="0"/>'
            f'</radialGradient></defs><circle cx="{cx}" cy="{cy}" r="{26*s}" fill="url(#g{cx:.0f})"/>'
            f'<path d="{q}" fill="{farbe}" opacity=".55" transform="rotate(45 {cx} {cy})"/>'
            f'<path d="{p}" fill="{farbe}"/><circle cx="{cx}" cy="{cy}" r="{.9*s}" fill="#fff"/>')


def chartlinie(seed, x0, x1, y, amp, n=90):
    r = random.Random(seed)
    pts, v = [], 0.0
    for i in range(n + 1):
        v += r.gauss(0, 1)
        v *= .97
        pts.append((x0 + (x1 - x0) * i / n, y + v * amp))
    d = "M" + " L".join(f"{x:.2f},{yy:.2f}" for x, yy in pts)
    kerzen = []
    for i in range(0, n, 3):
        x, ya = pts[i]
        yb = pts[min(i + 3, n)][1]
        top, bot = min(ya, yb), max(ya, yb)
        up = yb < ya
        kerzen.append(f'<line x1="{x:.2f}" x2="{x:.2f}" y1="{top-r.uniform(.4,1.6):.2f}" y2="{bot+r.uniform(.4,1.6):.2f}" '
                      f'stroke="{"#3DDC97" if up else "#FF4D4D"}" stroke-width=".18" opacity=".35"/>'
                      f'<rect x="{x-.55:.2f}" y="{top:.2f}" width="1.1" height="{max(bot-top,.3):.2f}" '
                      f'fill="{"#3DDC97" if up else "#FF4D4D"}" opacity=".28"/>')
    return "".join(kerzen) + f'<path d="{d}" fill="none" stroke="#E8E6E1" stroke-width=".35" opacity=".5"/>'


def cover_html(b, badge=""):
    badge_html = f'<div class="badge">{escape(badge)}</div>' if badge else ""
    if b.get("cover_bild"):
        # Fertiges Cover-Motiv (z. B. vom Kunden geliefert): randlos auf die A5-Seite,
        # Überstand (2:3 → A5) wird oben im leeren Himmel beschnitten.
        src = (b["_dir"] / b["cover_bild"]).as_uri()
        return (f'<section class="voll cover bild"><img class="motiv" src="{src}" alt="{escape(b["titel"])}">'
                f'{badge_html}</section>')
    t = b["titel"]
    m = re.match(r"(?i)(the trader'?s)\s+(.*)", t)
    oben, gross = (m.group(1).upper(), m.group(2)) if m else ("", t)
    gross_html = "<br>".join(escape(w) for w in gross.split())
    return f'''<section class="voll cover">
<svg class="himmel" viewBox="0 0 148 210" preserveAspectRatio="none">
 <defs><linearGradient id="nh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070A0E"/>
 <stop offset=".62" stop-color="#0D141C"/><stop offset="1" stop-color="#121B24"/></linearGradient>
 <linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0B0F14" stop-opacity="1"/>
 <stop offset=".25" stop-color="#0B0F14" stop-opacity="0"/></linearGradient></defs>
 <rect width="148" height="210" fill="url(#nh)"/>{sterne(7, n=170, bis=.75)}
 {nordstern(108, 46, 1.25)}
 <line x1="108" y1="46" x2="108" y2="150" stroke="#3DDC97" stroke-width=".22" stroke-dasharray=".8 1.6" opacity=".45"/>
 <g>{chartlinie(3, 0, 148, 160, 1.15)}</g>
</svg>
<div class="bar"><i></i></div>
<div class="k">READCHARGE&nbsp;&nbsp;·&nbsp;&nbsp;RESSORT GELD</div>
<div class="titel"><small>{escape(oben)}</small><h1>{gross_html}</h1>
<p class="u">{escape(b.get("untertitel",""))}</p></div>
{badge_html}
<div class="fuss"><span class="marke">READCHARGE</span><span class="claim">Lies dich auf.</span></div>
</section>'''


COVER_CSS = '''
.cover{background:#0B0F14;color:#E8E6E1}
.cover .himmel{position:absolute;inset:0;width:100%;height:100%}
.cover .bar{position:absolute;left:12mm;top:18mm;height:104mm;width:1.8pt;background:#1E2630}
.cover .bar i{position:absolute;inset:0;background:#E5432D}
.cover .k{position:absolute;left:17mm;top:17mm;font:500 6.4pt "JetBrains Mono";letter-spacing:.26em;color:#7D8794}
.cover .titel{position:absolute;left:17mm;top:68mm;right:12mm}
.cover small{display:block;font:500 9.5pt "JetBrains Mono";letter-spacing:.34em;color:#3DDC97;margin-bottom:3mm}
.cover h1{font:400 50pt/.9 "Fraunces";letter-spacing:-.015em;color:#F4F1EA;margin:0;text-transform:uppercase}
.cover .u{font:300 italic 11.6pt/1.38 "Fraunces";color:#B4BCC6;margin:6mm 0 0;max-width:84mm}
.cover .fuss{position:absolute;left:17mm;right:12mm;bottom:13mm;display:flex;justify-content:space-between;align-items:baseline;
  border-top:.5pt solid #26303B;padding-top:3mm}
.cover .marke{font:700 8pt "JetBrains Mono";letter-spacing:.32em;color:#E8E6E1}
.cover .claim{font:400 italic 8.5pt "Fraunces";color:#8A93A0}
.cover.bild .motiv{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 22%}
.cover.bild .badge{background:none;color:#F4F1EA;border:.6pt solid rgba(244,241,234,.55)}
.cover .badge{position:absolute;right:12mm;top:16mm;font:700 6.4pt "JetBrains Mono";letter-spacing:.22em;color:#0B0F14;
  background:#3DDC97;padding:1.6mm 3mm;border-radius:5mm}
'''


# ---------- Buch zusammensetzen ----------
def bauen(buchdir, b, leseprobe=False, seiten=None):
    seiten = seiten or {}
    files = sorted((buchdir / "manuskript").glob("*.md"))
    erlaubt = set(b.get("leseprobe", [])) if leseprobe else None
    kap_gesamt = sum(1 for f in files if "-kap-" in f.name)
    teil_titel, teil_nr, kap_nr = "", 0, 0
    toc, body = [], []
    for f in files:
        text = f.read_text()
        drin = erlaubt is None or f.name in erlaubt
        if "-teil-" in f.name:
            teil_nr += 1
            teil_titel, rest = split_h1(text)
            toc.append(("gruppe", f"Teil {ROEM[teil_nr-1]} · {teil_titel}", None, None, True))
            if drin:
                fill = 100 * (teil_nr - 1) / 4 + 6
                body.append(f'<section class="voll teil" id="teil{teil_nr}"><svg class="himmel" viewBox="0 0 148 210" '
                            f'preserveAspectRatio="none">{sterne(teil_nr*11, n=70)}{nordstern(118, 38, .7)}</svg>'
                            f'<div class="bar"><i style="height:{fill:.0f}%"></i></div>'
                            f'<div class="nr">TEIL {ROEM[teil_nr-1]}</div><h1>{escape(teil_titel)}</h1>{md(rest, f"t{teil_nr}")}</section>')
            continue
        if f.name.startswith("60-"):
            teile = re.split(r"(?m)^#\s+", text)[1:]
            toc.append(("gruppe", "Anhang", None, None, True))
            for i, t in enumerate(teile):
                titel, rest = t.split("\n", 1)
                aid = f"anhang{i}"
                toc.append(("e", titel.strip(), chr(65 + i), aid, drin))
                if drin:
                    body.append(f'<section class="kapitel anhang" id="{aid}"><header class="opener" style="padding-top:4mm">'
                                f'<p class="kicker">Anhang {chr(65+i)}</p><h1>{escape(titel.strip())}</h1></header>{md(rest, aid)}</section>')
            continue
        titel, rest = split_h1(text)
        if "-kap-" in f.name:
            kap_nr += 1
            sid, nr = f"kap{kap_nr}", f"{kap_nr:02d}"
            kicker = f"Kapitel {nr} · Teil {ROEM[teil_nr-1]} · {teil_titel}"
            pct = round(100 * kap_nr / kap_gesamt)
            opener = (f'<header class="opener"><div class="lade"><i style="height:{pct}%"></i></div>'
                      f'<p class="kicker">{escape(kicker)}</p>'
                      f'<p class="gross">{nr}</p><h1>{escape(titel)}</h1><span class="ladestand">LADESTAND {pct}&nbsp;%</span></header>')
        else:
            sid = re.sub(r"\W", "", f.stem)
            nr = ""
            kicker = "Einleitung" if f.name.startswith("00-") else "Zum Schluss"
            opener = (f'<header class="opener"><div class="lade"><i style="height:{0 if f.name.startswith("00-") else 100}%"></i></div>'
                      f'<p class="kicker">{kicker}</p><h1>{escape(titel)}</h1></header>')
        if f.name.startswith("50-") and toc and toc[-1][0] != "gruppe":
            toc.append(("gruppe", "Ausklang", None, None, True))
        toc.append(("e", titel, nr, sid, drin))
        if drin:
            body.append(f'<section class="kapitel" id="{sid}">{opener}{md(rest, sid)}</section>')

    # Inhaltsverzeichnis
    tz = ['<section class="toc seite ohne"><h1>Inhalt</h1>']
    for kind, titel, nr, sid, drin in toc:
        if kind == "gruppe":
            tz.append(f'<div class="gruppe">{escape(titel)}</div>')
        elif drin:
            tz.append(f'<a class="e" href="#{sid}"><span class="n">{nr or ""}</span><span class="t">{escape(titel)}</span>'
                      f'<span class="p">{seiten.get(sid, "00")}</span></a>')
        else:
            tz.append(f'<div class="e gesperrt"><span class="n">{nr or ""}</span><span class="t">{escape(titel)}</span>'
                      f'<span class="p">IM BUCH</span></div>')
    tz.append("</section>")

    jahr = b.get("jahr", "2026")
    imp = b.get("impressum") or ""
    titelei = (f'<section class="voll titelseite"><div class="bar"></div><div><div class="k">READCHARGE · RESSORT GELD</div>'
               f'<h1>{escape(b["titel"])}</h1><p class="u">{escape(b.get("untertitel",""))}</p></div>'
               f'<div class="k">{"LESEPROBE" if leseprobe else escape(b.get("autor","READCHARGE"))}</div></section>'
               f'<section class="seite ohne"><div class="impressum">'
               f'<p><b>{escape(b["titel"])}</b><br>{escape(b.get("untertitel",""))}</p>'
               f'<p>© {jahr} {escape(b.get("autor","READCHARGE"))}. Alle Rechte vorbehalten. Kein Teil dieses Werkes darf ohne '
               f'schriftliche Genehmigung vervielfältigt oder weitergegeben werden.</p>'
               f'<p>Dieses Buch dient der Bildung und ist keine Anlageberatung. Trading kann zum vollständigen Verlust des '
               f'eingesetzten Kapitals führen. Alle Zahlen sind Rechenbeispiele. Vollständiger Hinweis im Anhang.</p>'
               f'{"<p>" + escape(imp).replace(chr(10), "<br>") + "</p>" if imp else ""}'
               f'<p>Schriften: Fraunces, Inter, JetBrains Mono (SIL Open Font License).<br>{escape(b.get("version","Version 1.0"))}</p>'
               f'</div></section>')

    if leseprobe:
        rest_kap = [t for k, t, n, s, d in toc if k == "e" and not d]
        fill = round(100 * sum(1 for k, *_r, d in toc if k == "e" and d) / max(1, sum(1 for k, *_ in toc if k == "e")))
        link = b.get("shop_url") or ""
        knopf = f'<a class="knopf" href="{escape(link)}">Das ganze Buch holen →</a>' if link else \
            '<span class="knopf">Das ganze Buch: Link in Bio @readcharge</span>'
        schluss = (f'<section class="voll cta" style="--fill:{fill}%"><div class="bar"><i></i></div>'
                   f'<div class="k">LADESTAND {fill} % · ENDE DER LESEPROBE</div>'
                   f'<h1>Du hast gerade gelernt, wie man verliert.<br>Jetzt lerne, wie man es verhindert.</h1>'
                   f'<p>In den nächsten Kapiteln baust du Schritt für Schritt deinen Nordstern: die Regeln, an denen du dich festhältst, '
                   f'wenn der Markt chaotisch wird.</p><ul>' + "".join(f"<li>{escape(t)}</li>" for t in rest_kap[:9]) +
                   f'</ul>{knopf}<p class="klein">KEINE ANLAGEBERATUNG · TRADING KANN ZUM TOTALVERLUST FÜHREN</p></section>')
    else:
        schluss = (f'<section class="voll cta" style="--fill:100%"><div class="bar"><i></i></div>'
                   f'<div class="k">100 % GELADEN</div><h1>Danke, dass du dich aufgeladen hast.</h1>'
                   f'<p>Wenn dir dieses Buch geholfen hat, hilf jemand anderem: Eine kurze Bewertung auf Gumroad zeigt anderen '
                   f'Einsteigern, dass es eine ruhigere Art gibt, mit Trading anzufangen.</p>'
                   f'<p>Jeden Tag eine Erkenntnis aus Büchern, die dich weiterbringen:</p>'
                   f'<span class="knopf">@readcharge folgen</span>'
                   f'<p class="klein">READCHARGE · LIES DICH AUF.</p></section>')

    css = (LAYOUT / "book.css").read_text().replace("url(F/", f"url({FONTS.as_uri()}/") + COVER_CSS
    return (f'<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>{escape(b["titel"])}</title>'
            f'<style>{css}</style></head><body>{cover_html(b, "LESEPROBE" if leseprobe else "")}{titelei}{"".join(tz)}'
            f'{"".join(body)}{schluss}</body></html>')


NODE = r'''
const {chromium}=require('playwright');const [,,mode,inp,out,w,h]=process.argv;
(async()=>{const b=await chromium.launch();const p=await b.newPage(mode==='png'?{viewport:{width:+w,height:+h},deviceScaleFactor:1}:{});
await p.goto('file://'+inp,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
if(mode==='pdf'){await p.pdf({path:out,preferCSSPageSize:true,printBackground:true,outline:true,tagged:true});}
else{await p.screenshot({path:out});}await b.close()})().catch(e=>{console.error(e);process.exit(1)});
'''


def render(html, out, tmp, mode="pdf", size=(0, 0)):
    src = Path(tmp) / (out.stem + ".html")
    src.write_text(html)
    js = Path(tmp) / "r.js"
    js.write_text(NODE)
    subprocess.run(["node", str(js), mode, str(src), str(out), str(size[0]), str(size[1])], check=True)


def seitenzahlen(pdf):
    r = PdfReader(str(pdf))
    return {k.lstrip("/"): r.get_destination_page_number(v) + 1 for k, v in r.named_destinations.items()}


def pdf_bauen(buchdir, b, out, leseprobe, tmp):
    html = bauen(buchdir, b, leseprobe)
    render(html, out, tmp)
    s = seitenzahlen(out)
    render(bauen(buchdir, b, leseprobe, s), out, tmp)
    n = len(PdfReader(str(out)).pages)
    print(f"{out.relative_to(ROOT)}: {n} Seiten")


def bilder(b, outdir, tmp):
    px = lambda mm: mm * 1748 / 148
    cov = cover_html(b)
    css = (LAYOUT / "book.css").read_text().replace("url(F/", f"url({FONTS.as_uri()}/") + COVER_CSS
    page = lambda inner, extra="": (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}{extra}</style></head>'
                                    f'<body style="margin:0">{inner}</body></html>')
    # Cover in Druckauflösung (A5 @ 300 dpi): zoom so 148 mm = 1748 px
    render(page(cov, "html{zoom:%.4f}body{background:#0B0F14}" % (1748 / (148 / 25.4 * 96))), outdir / "cover.png", tmp, "png", (1748, 2480))
    # Mockup-Bühne für Gumroad (Querformat 1280x720 und quadratisch 1000x1000)
    for name, (w, h), scale in (("gumroad-cover", (1280, 720), .53), ("gumroad-quadrat", (1000, 1000), .66)):
        cover_img = (outdir / "cover.png").as_uri()
        stage = f'''<div style="width:{w}px;height:{h}px;background:radial-gradient(ellipse at 70% 30%,{"#101826 0%,#05070A 62%" if b.get("cover_bild") else "#16222E 0%,#0B0F14 62%"});
position:relative;overflow:hidden;font-family:Inter">
<svg viewBox="0 0 {w} {h}" style="position:absolute;inset:0">{sterne(5, w, h, 160)}</svg>
<div style="position:absolute;left:{w*.08}px;top:{h*.5}px;transform:translateY(-50%);width:{w*.44 if w>h else w*.84}px;{'display:none' if w<=h else ''}">
<div style="font:500 13px 'JetBrains Mono';letter-spacing:.3em;color:{"#E9C88A" if b.get("cover_bild") else "#3DDC97"};margin-bottom:18px">NEU · E-BOOK · RESSORT GELD</div>
<div style="{"font:300 46px/1.08 Inter;letter-spacing:.14em" if b.get("cover_bild") else "font:400 52px/1 Fraunces;letter-spacing:-.01em"};color:#F4F1EA;text-transform:uppercase">{escape(b["titel"].replace("'", "’"))}</div>
<div style="font:300 italic 22px/1.35 Fraunces;color:#B4BCC6;margin-top:18px">{escape(b.get("untertitel",""))}</div>
<div style="margin-top:26px;font:500 12px 'JetBrains Mono';letter-spacing:.18em;color:#7D8794">12 KAPITEL · CHECKLISTEN · PLAN-VORLAGE</div></div>
<img src="{cover_img}" style="position:absolute;height:{h*(.84 if w>h else .8)}px;{'right:'+str(w*.09) if w>h else 'left:50%;margin-left:-'+str(h*.8*1748/2480/2)}px;top:50%;
transform:translateY(-50%) perspective(1400px) rotateY(-14deg);box-shadow:30px 30px 60px rgba(0,0,0,.6),0 0 0 1px rgba(255,255,255,.04);border-radius:2px 6px 6px 2px"></div>'''
        render(page(stage), outdir / f"{name}.png", tmp, "png", (w, h))
    print(f"Bilder: {outdir.relative_to(ROOT)}/cover.png, gumroad-cover.png, gumroad-quadrat.png")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("buch")
    ap.add_argument("--nur", choices=["buch", "leseprobe", "bilder"])
    a = ap.parse_args()
    buchdir = (ROOT / a.buch).resolve() if not Path(a.buch).is_absolute() else Path(a.buch)
    b = json.loads((buchdir / "book.json").read_text())
    b["_dir"] = buchdir
    outdir = ROOT / "output/books" / b["slug"]
    outdir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        if a.nur in (None, "bilder"):
            bilder(b, outdir, tmp)
        if a.nur in (None, "buch"):
            pdf_bauen(buchdir, b, outdir / f'{b["slug"]}.pdf', False, tmp)
        if a.nur in (None, "leseprobe"):
            pdf_bauen(buchdir, b, outdir / f'{b["slug"]}_leseprobe.pdf', True, tmp)


if __name__ == "__main__":
    main()
