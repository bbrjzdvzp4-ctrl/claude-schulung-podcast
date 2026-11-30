#!/usr/bin/env python3
"""Folgenbild fuer den Wissens-Podcast. Ohne KI, nur Pillow.

Aufruf: python3 cover.py THEMENGEBIET "Titel der Folge" NR ziel.jpg [stil]
stil: linie (Standard), flach, comic, spass
"""
import math, sys
from PIL import Image, ImageDraw, ImageFont

S = 1400  # Apple: Folgenbilder quadratisch, mindestens 1400 px
PODCAST = "Fünf Minuten Wissen"

# Themengebiet -> (Farbe, Motiv)
GEBIETE = {
    "geschichte": ("#B5523B", "saeulen"),
    "weltraum":   ("#2E3A87", "planet"),
    "natur":      ("#3C8D5A", "blatt"),
    "technik":    ("#4A5568", "zahnrad"),
    "geografie":  ("#1F7A8C", "globus"),
    "koerper":    ("#C2456E", "herz"),
    "kultur":     ("#7B4FA0", "palette"),
    "sprache":    ("#D08C2B", "sprechblase"),
    "wirtschaft": ("#2F6F4F", "balken"),
    "kurioses":   ("#E0613A", "frage"),
}

FONTS = ["/usr/share/fonts/opentype/inter/Inter-Bold.otf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def font(gr):
    for f in FONTS:
        try:
            return ImageFont.truetype(f, gr)
        except OSError:
            pass
    return ImageFont.load_default(gr)


def mix(hexfarbe, ziel, t):
    a = [int(hexfarbe[i:i + 2], 16) for i in (1, 3, 5)]
    return tuple(round(x + (y - x) * t) for x, y in zip(a, ziel))


def motiv(d, art, cx, cy, r, farbe, w):
    """Einfache Formen, Mittelpunkt cx/cy, Radius r, Strichstaerke w."""
    box = (cx - r, cy - r, cx + r, cy + r)
    if art == "planet":
        d.ellipse(box, outline=farbe, width=w)
        d.arc((cx - 1.45 * r, cy - 0.4 * r, cx + 1.45 * r, cy + 0.45 * r), 160, 380, fill=farbe, width=w)
        for sx, sy in ((-1.45, -0.4), (1.3, -1.2), (1.45, 1.0)):
            x, y = cx + sx * r, cy + sy * r
            d.ellipse((x - w, y - w, x + w, y + w), fill=farbe)
    elif art == "saeulen":
        d.polygon([(cx - r, cy - 0.6 * r), (cx, cy - r), (cx + r, cy - 0.6 * r)], outline=farbe, width=w)
        for i in range(4):
            x = cx - 0.75 * r + i * 0.5 * r
            d.line((x, cy - 0.45 * r, x, cy + 0.8 * r), fill=farbe, width=w)
        d.line((cx - r, cy + 0.95 * r, cx + r, cy + 0.95 * r), fill=farbe, width=w)
    elif art == "blatt":
        d.chord((cx - r, cy - r, cx + 0.6 * r, cy + 0.6 * r), 315, 135, outline=farbe, width=w)
        d.chord((cx - 0.6 * r, cy - 0.6 * r, cx + r, cy + r), 135, 315, outline=farbe, width=w)
        d.line((cx - 0.8 * r, cy + 0.8 * r, cx + 0.6 * r, cy - 0.6 * r), fill=farbe, width=w)
    elif art == "zahnrad":
        d.ellipse((cx - .62 * r, cy - .62 * r, cx + .62 * r, cy + .62 * r), outline=farbe, width=w)
        d.ellipse((cx - .22 * r, cy - .22 * r, cx + .22 * r, cy + .22 * r), outline=farbe, width=w)
        for i in range(8):
            a = i * math.pi / 4
            d.line((cx + .62 * r * math.cos(a), cy + .62 * r * math.sin(a),
                    cx + .95 * r * math.cos(a), cy + .95 * r * math.sin(a)), fill=farbe, width=int(w * 2.2))
    elif art == "globus":
        d.ellipse(box, outline=farbe, width=w)
        d.ellipse((cx - .45 * r, cy - r, cx + .45 * r, cy + r), outline=farbe, width=w)
        d.line((cx, cy - r, cx, cy + r), fill=farbe, width=w)
        for f in (-.5, 0, .5):
            hw = r * math.sqrt(1 - f * f)
            d.line((cx - hw, cy + f * r, cx + hw, cy + f * r), fill=farbe, width=w)
    elif art == "herz":
        d.arc((cx - r, cy - .8 * r, cx, cy + .2 * r), 135, 360, fill=farbe, width=w)
        d.arc((cx, cy - .8 * r, cx + r, cy + .2 * r), 180, 405, fill=farbe, width=w)
        d.line((cx - .85 * r, cy + .05 * r, cx, cy + r), fill=farbe, width=w)
        d.line((cx + .85 * r, cy + .05 * r, cx, cy + r), fill=farbe, width=w)
    elif art == "palette":
        d.ellipse(box, outline=farbe, width=w)
        for a in (200, 250, 300, 350):
            x = cx + .55 * r * math.cos(math.radians(a)); y = cy + .55 * r * math.sin(math.radians(a))
            d.ellipse((x - .14 * r, y - .14 * r, x + .14 * r, y + .14 * r), outline=farbe, width=w)
        d.ellipse((cx + .2 * r, cy + .25 * r, cx + .55 * r, cy + .6 * r), outline=farbe, width=w)
    elif art == "sprechblase":
        d.rounded_rectangle((cx - r, cy - .7 * r, cx + r, cy + .5 * r), radius=.3 * r, outline=farbe, width=w)
        d.line((cx - .4 * r, cy + .5 * r, cx - .6 * r, cy + r, cx - .05 * r, cy + .5 * r), fill=farbe, width=w)
        for dx in (-.45, 0, .45):
            x = cx + dx * r
            d.ellipse((x - .09 * r, cy - .19 * r, x + .09 * r, cy - .01 * r), fill=farbe)
    elif art == "balken":
        for i, h in enumerate((.5, .9, .7, 1.4)):
            x = cx - r + i * .55 * r
            d.rectangle((x, cy + .8 * r - h * r, x + .35 * r, cy + .8 * r), outline=farbe, width=w)
        d.line((cx - 1.1 * r, cy + .8 * r, cx + 1.1 * r, cy + .8 * r), fill=farbe, width=w)
    elif art == "frage":
        d.arc((cx - .6 * r, cy - r, cx + .6 * r, cy + .2 * r), 180, 450, fill=farbe, width=int(w * 1.6))
        d.line((cx, cy + .2 * r, cx, cy + .45 * r), fill=farbe, width=int(w * 1.6))
        d.ellipse((cx - .12 * r, cy + .7 * r, cx + .12 * r, cy + .94 * r), fill=farbe)


def umbrechen(d, text, fnt, breite):
    zeilen, z = [], ""
    for wort in text.split():
        probe = (z + " " + wort).strip()
        if d.textlength(probe, font=fnt) <= breite:
            z = probe
        else:
            zeilen.append(z); z = wort
    return zeilen + [z]


def bild(gebiet, titel, nr, ziel, stil="flach"):
    farbe, art = GEBIETE.get(gebiet, GEBIETE["kurioses"])
    if stil == "linie":
        hg, motivfarbe, text, klein = (20, 22, 28), mix(farbe, (255, 255, 255), .25), (245, 245, 245), mix(farbe, (255, 255, 255), .45)
    else:
        hg, motivfarbe, text, klein = mix(farbe, (0, 0, 0), 0), mix(farbe, (255, 255, 255), .28), (255, 255, 255), mix(farbe, (255, 255, 255), .7)
    img = Image.new("RGB", (S, S), hg)
    d = ImageDraw.Draw(img)
    motiv(d, art, S * .68, S * .33, S * .23, motivfarbe, int(S * .022))
    rand = int(S * .08)
    d.text((rand, rand), PODCAST.upper(), font=font(int(S * .034)), fill=klein)
    d.text((rand, rand + S * .05), f"Folge {nr}", font=font(int(S * .034)), fill=klein)
    for gr in (120, 104, 90, 78):
        f = font(gr)
        zeilen = umbrechen(d, titel, f, S - 2 * rand)
        if len(zeilen) <= 3:
            break
    y = S - rand - len(zeilen) * gr * 1.15
    if stil == "linie":
        d.rectangle((rand, y - S * .04, rand + S * .12, y - S * .04 + 12), fill=mix(farbe, (255, 255, 255), .25))
    for z in zeilen:
        d.text((rand, y), z, font=f, fill=text); y += gr * 1.15
    img.save(ziel, "JPEG", quality=85, optimize=True)


def stern(cx, cy, r1, r2, zacken=14, dreh=0):
    pk = []
    for i in range(zacken * 2):
        r = r1 if i % 2 == 0 else r2
        a = math.pi * i / zacken + dreh
        pk.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pk


def comic(gebiet, titel, nr, ziel, variante="a"):
    """Comic-Stil: Rasterpunkte, schwarze Konturen, Knall-Stern, Sprech-/Textkasten."""
    farbe, art = GEBIETE.get(gebiet, GEBIETE["kurioses"])
    SCHWARZ, GELB, WEISS = (20, 20, 20), (255, 214, 64), (255, 255, 255)
    hg = mix(farbe, (255, 255, 255), .15) if variante == "a" else GELB
    img = Image.new("RGB", (S, S), hg)
    d = ImageDraw.Draw(img)
    # Rasterpunkte wie im gedruckten Comic, nach unten groesser
    punkt = mix(farbe, (0, 0, 0), .15) if variante == "a" else mix("#FFD640", (200, 120, 0), .35)
    for y in range(0, S, 36):
        for x in range((y // 36) % 2 * 18, S, 36):
            rr = 3 + 7 * (y / S)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=punkt)
    cx, cy, r = S * .62, S * .36, S * .2
    # Knall-Stern hinter dem Motiv
    sternfarbe = GELB if variante == "a" else mix(farbe, (255, 255, 255), .1)
    d.polygon(stern(cx + 8, cy + 12, r * 1.75, r * 1.25), fill=SCHWARZ)
    d.polygon(stern(cx, cy, r * 1.75, r * 1.25), fill=sternfarbe, outline=SCHWARZ, width=8)
    w = int(S * .02)
    motiv(d, art, cx, cy, r, SCHWARZ, w * 2)
    motiv(d, art, cx, cy, r, WEISS if variante == "a" else GELB, w)
    rand = int(S * .07)
    # Titelkasten mit Schatten
    for gr in (104, 92, 80, 70):
        f = font(gr)
        zeilen = umbrechen(d, titel, f, S - 2 * rand - 80)
        if len(zeilen) <= 3:
            break
    h = len(zeilen) * gr * 1.18 + 70
    box = (rand, S - rand - h, S - rand, S - rand)
    d.rectangle((box[0] + 16, box[1] + 16, box[2] + 16, box[3] + 16), fill=SCHWARZ)
    d.rectangle(box, fill=WEISS, outline=SCHWARZ, width=10)
    y = box[1] + 35
    for z in zeilen:
        d.text((box[0] + 40, y), z, font=f, fill=SCHWARZ); y += gr * 1.18
    # Kopf-Etikett wie ein Erzaehlkasten
    kf = font(int(S * .036))
    kopf = f"{PODCAST.upper()}  ·  FOLGE {nr}"
    kb = d.textlength(kopf, font=kf)
    d.rectangle((rand, rand, rand + kb + 50, rand + S * .036 + 44), fill=GELB if variante == "a" else WEISS, outline=SCHWARZ, width=8)
    d.text((rand + 25, rand + 20), kopf, font=kf, fill=SCHWARZ)
    # Panel-Rahmen
    d.rectangle((0, 0, S - 1, S - 1), outline=SCHWARZ, width=28)
    img.save(ziel, "JPEG", quality=85, optimize=True)


GERAEUSCHE = ["AHA!", "WOW!", "BÄM!", "ZACK!", "OHA!", "KRASS!", "HUI!", "PLOPP!"]


def spass(gebiet, titel, nr, ziel):
    """Lustiger Comic: Strahlen, Motiv mit Kulleraugen, Geraeusch-Wort, Sprechblase."""
    import random, hashlib
    rnd = random.Random(int(hashlib.md5(titel.encode()).hexdigest(), 16))
    farbe, art = GEBIETE.get(gebiet, GEBIETE["kurioses"])
    SCHWARZ, GELB, WEISS = (20, 20, 20), (255, 214, 64), (255, 255, 255)
    img = Image.new("RGB", (S, S), mix(farbe, (255, 255, 255), .05))
    d = ImageDraw.Draw(img)
    cx, cy, r = S * .6, S * .4, S * .19
    # Strahlen aus der Bildmitte, wie bei einem Comic-Knall
    hell = mix(farbe, (255, 255, 255), .25)
    for i in range(0, 24, 2):
        a1, a2 = i * math.pi / 12, (i + 1) * math.pi / 12
        d.polygon([(cx, cy), (cx + 3 * S * math.cos(a1), cy + 3 * S * math.sin(a1)),
                   (cx + 3 * S * math.cos(a2), cy + 3 * S * math.sin(a2))], fill=hell)
    # Motiv: dicke schwarze Kontur, weisse Linie
    d.ellipse((cx - r * 1.35, cy - r * 1.35, cx + r * 1.35, cy + r * 1.35), fill=GELB, outline=SCHWARZ, width=14)
    w = int(S * .02)
    motiv(d, art, cx, cy, r, SCHWARZ, w * 2)
    motiv(d, art, cx, cy, r, WEISS, w)
    # Kulleraugen und Grinsen
    for ex in (-.3, .3):
        x, y, er = cx + ex * r, cy - .05 * r, .24 * r
        d.ellipse((x - er, y - er * 1.15, x + er, y + er * 1.15), fill=WEISS, outline=SCHWARZ, width=10)
        px, py = x + rnd.uniform(-.4, .4) * er, y + rnd.uniform(-.3, .5) * er
        d.ellipse((px - er * .45, py - er * .45, px + er * .45, py + er * .45), fill=SCHWARZ)
        d.ellipse((px - er * .3, py - er * .32, px - er * .1, py - er * .12), fill=WEISS)
    d.arc((cx - .35 * r, cy + .05 * r, cx + .35 * r, cy + .6 * r), 20, 160, fill=SCHWARZ, width=14)
    # Geraeusch-Wort, schraeg, gelb mit schwarzer Kontur
    wort = rnd.choice(GERAEUSCHE)
    lage = Image.new("RGBA", (S, S // 3), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lage)
    wf = font(int(S * .14))
    ld.text((30 + 14, 30 + 14), wort, font=wf, fill=SCHWARZ, stroke_width=14, stroke_fill=SCHWARZ)
    ld.text((30, 30), wort, font=wf, fill=GELB if gebiet not in ("sprache",) else WEISS, stroke_width=14, stroke_fill=SCHWARZ)
    lage = lage.rotate(rnd.uniform(8, 14), resample=Image.BICUBIC, expand=True)
    img.paste(lage, (int(S * .03), int(S * .05)), lage)
    # Titel in einer Sprechblase mit Zipfel zum Motiv
    rand = int(S * .06)
    for gr in (96, 86, 76, 68):
        f = font(gr)
        zeilen = umbrechen(d, titel, f, S - 2 * rand - 100)
        if len(zeilen) <= 3:
            break
    h = len(zeilen) * gr * 1.18 + 80
    box = (rand, S - rand - h - 50, S - rand, S - rand - 50)
    d.polygon([(cx - 40, box[1] + 10), (cx + 90, box[1] + 10), (cx + 60, cy + r * 1.3)], fill=WEISS, outline=SCHWARZ, width=12)
    d.rounded_rectangle(box, radius=70, fill=WEISS, outline=SCHWARZ, width=12)
    d.polygon([(cx - 28, box[1] + 14), (cx + 78, box[1] + 14), (cx + 58, box[1] - 30)], fill=WEISS)
    y = box[1] + 40
    for z in zeilen:
        zb = d.textlength(z, font=f)
        d.text(((S - zb) / 2, y), z, font=f, fill=SCHWARZ); y += gr * 1.18
    kf = font(int(S * .03))
    kopf = f"{PODCAST.upper()}  ·  FOLGE {nr}"
    d.text(((S - d.textlength(kopf, font=kf)) / 2, S - rand - 10), kopf, font=kf, fill=SCHWARZ)
    d.rectangle((0, 0, S - 1, S - 1), outline=SCHWARZ, width=28)
    img.save(ziel, "JPEG", quality=85, optimize=True)


def kanal(ziel):
    """Podcast-Cover: dunkel, Name gross, vier Motive im Raster."""
    img = Image.new("RGB", (S, S), (20, 22, 28))
    d = ImageDraw.Draw(img)
    for i, g in enumerate(("weltraum", "geschichte", "natur", "technik", "geografie", "kurioses")):
        farbe, art = GEBIETE[g]
        motiv(d, art, S * (.2 + .3 * (i % 3)), S * (.2 + .27 * (i // 3)), S * .085, mix(farbe, (255, 255, 255), .25), int(S * .012))
    f = font(150)
    y = S * .66
    for z in ("Fünf Minuten", "Wissen"):
        d.text((S * .08, y), z, font=f, fill=(245, 245, 245)); y += 170
    d.rectangle((S * .08, S * .63, S * .2, S * .63 + 12), fill=(255, 214, 64))
    img.save(ziel, "JPEG", quality=88, optimize=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--kanal":
        kanal(a[1]); print("BILD OK", a[1]); sys.exit()
    if len(a) > 4 and a[4] == "spass":
        spass(a[0], a[1], a[2], a[3]); print("BILD OK", a[3]); sys.exit()
    if len(a) > 4 and a[4].startswith("comic"):
        comic(a[0], a[1], a[2], a[3], a[4][-1] if a[4] != "comic" else "a")
        print("BILD OK", a[3]); sys.exit()
    if len(a) < 4:
        sys.exit(__doc__)
    bild(a[0], a[1], a[2], a[3], a[4] if len(a) > 4 else "linie")
    print("BILD OK", a[3])
