#!/usr/bin/env python3
"""Fuenf Minuten Wissen: macht aus einem fertigen Skript eine Folge im Feed.

Aufruf (im Repository-Ordner):
  python3 wissen/folge.py SKRIPT.txt GEBIET "Titel" "Kurzbeschreibung" SCHLUESSEL.json
  python3 wissen/folge.py --pruefen SKRIPT.txt     (nur die Pruefung)

Ablauf: Pruefung -> Vertonung (nur Gemini, Stimme Laomedeia, kein Ersatz) -> Folgenbild -> feed.xml.
Letzte Ausgabezeile, immer genau eine davon:
  FOLGE OK: nr=N dauer=S modell=M
  PRUEFUNG FEHLER          (darueber steht je Fehler eine Zeile, die sagt, was zu aendern ist)
  KONTINGENT LEER          (alle Gemini-Modelle fuer heute aufgebraucht: aufhoeren, kein Fehler)
  FEHLER: ...              (etwas anderes ist kaputt)
"""
import json, os, re, shutil, subprocess, sys, tempfile
from datetime import datetime, timezone, timedelta
from email.utils import format_datetime
from xml.sax.saxutils import escape

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
BASIS = "https://bbrjzdvzp4-ctrl.github.io/claude-schulung-podcast/wissen/"
PODCAST = "Fünf Minuten Wissen"
STIMME = "Laomedeia"
STIL = ("A cheerful, curious female German podcast host telling a friend a fascinating fact. Lively and warm, natural "
        "conversational rhythm, clear and unhurried, a smile in the voice. Not a news anchor. Speak standard German.")
BEHALTEN = 80            # so viele Folgen bleiben im Feed, aeltere werden geloescht (Speicherplatz bei GitHub)
WOERTER = (820, 950)     # rund fuenf Minuten (Laomedeia spricht etwa 180 Woerter pro Minute)
ANFANG = "Hallo und willkommen bei Fünf Minuten Wissen."
GEBIETE = ["geschichte", "weltraum", "natur", "technik", "geografie", "koerper", "kultur", "sprache", "wirtschaft", "kurioses"]


def pruefen(pfad):
    text = open(pfad, encoding="utf-8").read().strip()
    f = []
    w = len(text.split())
    if not WOERTER[0] <= w <= WOERTER[1]:
        f.append(f"Länge {w} Wörter, erlaubt {WOERTER[0]} bis {WOERTER[1]}. Kürze oder ergänze.")
    if not text.startswith(ANFANG):
        f.append(f"Der erste Satz muss genau lauten: {ANFANG}")
    if not re.search(r"Fünf Minuten Wissen", text.split("\n")[-1]):
        f.append("Der letzte Absatz soll sich mit dem Namen Fünf Minuten Wissen verabschieden.")
    bad = sorted(set(re.findall(r"[^\w\s.,?!:;'\-–„“\"]", text)))
    if bad:
        f.append("Nicht vorlesbare Zeichen entfernen: " + " ".join(bad))
    if re.search(r"https?://|www\.", text):
        f.append("Keine Internetadressen, sag stattdessen, wonach man suchen kann.")
    for abk in ("z. B.", "z.B.", "d. h.", "d.h.", "bzw.", "ca.", "usw.", "etc.", "u. a."):
        if abk in text:
            f.append(f"Abkürzung „{abk}“ ausschreiben.")
    for s in re.split(r"(?<=[.!?])\s+", text):
        if len(s.split()) > 28:
            f.append(f"Satz zu lang ({len(s.split())} Wörter), teile ihn: „{s[:70]}…“")
    if text.count("?") < 3:
        f.append("Mindestens drei echte Fragen an die Hörer einbauen.")
    for z in f:
        print("FEHLER:", z)
    return not f


def vertonen(skript, ziel, schluessel_json):
    """Nutzt tts.py des Lern-Podcasts, aber nur den Gemini-Weg."""
    src = open(os.path.join(REPO, "tts.py"), encoding="utf-8").read().rsplit("\nmain()", 1)[0]
    g = {"__name__": "tts"}
    exec(compile(src, "tts.py", "exec"), g)
    g["STUECK_W"] = 1000   # ganze Folge in einer Anfrage, spart Kontingent
    cfg = json.load(open(schluessel_json, encoding="utf-8"))
    cfg = cfg.get("data", cfg)
    cfg.update({"schluessel": (cfg.get("schluessel") or "").strip(), "stimme": STIMME, "stil": STIL})
    if not cfg["schluessel"]:
        raise RuntimeError("kein Schlüssel in " + schluessel_json)
    tmp = tempfile.mkdtemp()
    try:
        modell = g["gemini"](g["lies"](skript), cfg, ziel, tmp)
    except g["GeminiAus"] as e:
        if re.search(r"429|404|400", str(e)):
            return None
        raise
    return modell


def dauer(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                       capture_output=True, text=True)
    return round(float(r.stdout.strip() or 0))


def feed_schreiben(liste):
    items = []
    for f in liste:
        d = f["dauer"]
        notiz = f"<p>{escape(f['kurz'])}</p><p>Diese Folge wurde mit KI erstellt (Text: Claude, Stimme: Google Gemini).</p>"
        items.append(f"""  <item>
   <title>{escape(f['titel'])}</title>
   <description><![CDATA[{notiz}]]></description>
   <itunes:summary>{escape(f['kurz'])}</itunes:summary>
   <enclosure url="{BASIS}folgen/{f['datei']}" length="{f['bytes']}" type="audio/mpeg"/>
   <guid isPermaLink="false">fuenf-minuten-wissen-{f['nr']:03d}</guid>
   <pubDate>{f['pub']}</pubDate>
   <itunes:duration>{d // 60}:{d % 60:02d}</itunes:duration>
   <itunes:episode>{f['nr']}</itunes:episode>
   <itunes:image href="{BASIS}folgen/{f['bild']}"/>
   <itunes:explicit>false</itunes:explicit>
  </item>""")
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:atom="http://www.w3.org/2005/Atom">
 <channel>
  <title>{PODCAST}</title>
  <link>{BASIS}</link>
  <atom:link href="{BASIS}feed.xml" rel="self" type="application/rss+xml"/>
  <description>Allgemeinwissen in fünf Minuten: Geschichte, Weltraum, Natur, Technik und mehr. Komplett mit KI erstellt.</description>
  <language>de-de</language>
  <itunes:author>{PODCAST}</itunes:author>
  <itunes:image href="{BASIS}cover.jpg"/>
  <image><url>{BASIS}cover.jpg</url><title>{PODCAST}</title><link>{BASIS}</link></image>
  <itunes:category text="Education"/>
  <itunes:explicit>false</itunes:explicit>
  <itunes:type>episodic</itunes:type>
  <itunes:block>Yes</itunes:block>
{chr(10).join(items)}
 </channel>
</rss>
"""
    open(os.path.join(HIER, "feed.xml"), "w", encoding="utf-8").write(xml)


def main():
    a = sys.argv[1:]
    if a and a[0] == "--pruefen":
        print("PRUEFUNG OK" if pruefen(a[1]) else "PRUEFUNG FEHLER"); return
    if len(a) != 5:
        print(__doc__); print("FEHLER: falsche Aufrufparameter"); return
    skript, gebiet, titel, kurz, schluessel = a
    if gebiet not in GEBIETE:
        print(f"FEHLER: Gebiet muss eines davon sein: {', '.join(GEBIETE)}"); return
    if not pruefen(skript):
        print("PRUEFUNG FEHLER"); return
    liste_pfad = os.path.join(HIER, "folgen.json")
    liste = json.load(open(liste_pfad, encoding="utf-8")) if os.path.exists(liste_pfad) else []
    if any(f["titel"].lower() == titel.lower() for f in liste):
        print("FEHLER: Diesen Titel gibt es schon, nimm ein anderes Thema."); return
    nr = max([f["nr"] for f in liste] + [0]) + 1
    os.makedirs(os.path.join(HIER, "folgen"), exist_ok=True)
    mp3 = os.path.join(HIER, "folgen", f"folge-{nr:03d}.mp3")
    modell = vertonen(skript, mp3, schluessel)
    if modell is None:
        print("KONTINGENT LEER"); return
    d = dauer(mp3)
    if not 200 <= d <= 480:
        os.remove(mp3); print(f"FEHLER: Dauer {d} Sekunden passt nicht zu fünf Minuten"); return
    sys.path.insert(0, HIER)
    import cover
    bild = f"folge-{nr:03d}.jpg"
    cover.bild(gebiet, titel, nr, os.path.join(HIER, "folgen", bild), "linie")
    jetzt = datetime.now(timezone.utc).replace(microsecond=0)
    liste.insert(0, {"nr": nr, "titel": titel, "kurz": kurz, "gebiet": gebiet, "datum": jetzt.date().isoformat(),
                     "pub": format_datetime(jetzt), "datei": os.path.basename(mp3), "bild": bild,
                     "bytes": os.path.getsize(mp3), "dauer": d, "modell": modell})
    for alt in liste[BEHALTEN:]:          # alte Folgen aufraeumen
        for n in (alt["datei"], alt["bild"]):
            p = os.path.join(HIER, "folgen", n)
            if os.path.exists(p):
                os.remove(p)
    liste = liste[:BEHALTEN]
    json.dump(liste, open(liste_pfad, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.makedirs(os.path.join(HIER, "skripte"), exist_ok=True)
    shutil.copyfile(skript, os.path.join(HIER, "skripte", f"folge-{nr:03d}.txt"))
    feed_schreiben(liste)
    print(f"FOLGE OK: nr={nr} dauer={d} modell={modell}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"FEHLER: {e}")
