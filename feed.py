"""Traegt eine Folge in den Podcast-Feed ein und schreibt feed.xml neu.
Nutzung: python3 feed.py REPO-ORDNER folge-XX.mp3 NR "Titel" "Kurzbeschreibung" JJJJ-MM-TT [teile.json]
teile.json (optional) liefert die Felder uebung und zusammenfassung fuer die Folgennotizen in Apple Podcasts.
Kopiert die MP3 nach REPO-ORDNER/folgen/folge-XX.mp3, pflegt REPO-ORDNER/folgen.json und schreibt REPO-ORDNER/feed.xml.
Letzte Ausgabezeile: "FEED OK: n Folgen".
"""
import hashlib, json, os, shutil, subprocess, sys
from datetime import datetime, timezone
from email.utils import format_datetime
from xml.sax.saxutils import escape

BASIS = "https://bbrjzdvzp4-ctrl.github.io/claude-schulung-podcast/"
repo, mp3, nr, titel, kurz, datum = sys.argv[1:7]
teile = json.load(open(sys.argv[7], encoding="utf-8")) if len(sys.argv) > 7 and os.path.exists(sys.argv[7]) else {}
nr = int(nr)
os.makedirs(os.path.join(repo, "folgen"), exist_ok=True)
liste_pfad = os.path.join(repo, "folgen.json")
liste = json.load(open(liste_pfad, encoding="utf-8")) if os.path.exists(liste_pfad) else []
alt = next((f for f in liste if f["nr"] == nr), {})

def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest() if os.path.exists(p) else ""

# Neue Tonfassung einer bestehenden Folge bekommt einen neuen Dateinamen und eine neue guid,
# sonst behaelt Apple Podcasts die alte, schon geladene Datei.
fassung = alt.get("fassung", 1)
alt_pfad = os.path.join(repo, "folgen", alt["datei"]) if alt else ""
if alt and md5(mp3) != md5(alt_pfad):
    fassung += 1
name = f"folge-{nr:02d}.mp3" if fassung == 1 else f"folge-{nr:02d}-f{fassung}.mp3"
ziel = os.path.join(repo, "folgen", name)
if os.path.abspath(mp3) != os.path.abspath(ziel):
    shutil.copyfile(mp3, ziel)
if alt_pfad and os.path.abspath(alt_pfad) != os.path.abspath(ziel) and os.path.exists(alt_pfad):
    os.remove(alt_pfad)
dauer = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ziel],
                             capture_output=True, text=True).stdout.strip())

liste = [f for f in liste if f["nr"] != nr]
liste.append({"nr": nr, "titel": titel, "kurz": kurz, "datum": datum, "datei": name, "fassung": fassung,
              "bytes": os.path.getsize(ziel), "dauer": round(dauer),
              "uebung": teile.get("uebung", alt.get("uebung", "")),
              "zusammenfassung": teile.get("zusammenfassung", alt.get("zusammenfassung", ""))})
liste.sort(key=lambda f: f["nr"], reverse=True)
json.dump(liste, open(liste_pfad, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def zeit(datum):   # Erscheinungszeit: 5:30 Uhr deutscher Zeit, in UTC als 4:30; gleiche Tage nach Nummer gestaffelt
    return datetime.strptime(datum, "%Y-%m-%d").replace(hour=4, minute=30, tzinfo=timezone.utc)

def notizen(f):
    teile = [f"<p>{escape(f['kurz'])}</p>"]
    if f.get("uebung"):
        teile.append(f"<p><b>Deine Übung:</b> {escape(f['uebung'])}</p>")
    if f.get("zusammenfassung"):
        teile.append(f"<p><b>Das Wichtigste:</b> {escape(f['zusammenfassung'])}</p>")
    return "".join(teile)

def klartext(f):
    t = f["kurz"]
    if f.get("uebung"):
        t += "\n\nDeine Übung: " + f["uebung"]
    if f.get("zusammenfassung"):
        t += "\n\nDas Wichtigste: " + f["zusammenfassung"]
    return t

items = []
for f in liste:
    d = f["dauer"]
    pub = zeit(f["datum"]).replace(minute=30 + f["nr"] % 30)
    items.append(f"""  <item>
   <title>{f['nr']}. {escape(f['titel'])}</title>
   <description><![CDATA[{notizen(f)}]]></description>
   <content:encoded><![CDATA[{notizen(f)}]]></content:encoded>
   <itunes:summary>{escape(klartext(f))}</itunes:summary>
   <enclosure url="{BASIS}folgen/{f['datei']}" length="{f['bytes']}" type="audio/mpeg"/>
   <guid isPermaLink="false">claude-schulung-folge-{f['nr']:02d}{'' if f.get('fassung', 1) == 1 else '-f' + str(f['fassung'])}</guid>
   <pubDate>{format_datetime(pub)}</pubDate>
   <itunes:duration>{d // 60}:{d % 60:02d}</itunes:duration>
   <itunes:episode>{f['nr']}</itunes:episode>
   <itunes:explicit>false</itunes:explicit>
  </item>""")

xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:content="http://purl.org/rss/1.0/modules/content/">
 <channel>
  <title>Claude-Schulung</title>
  <link>{BASIS}</link>
  <atom:link href="{BASIS}feed.xml" rel="self" type="application/rss+xml"/>
  <description>Hannes' persönliche KI-Schulung: zehn Minuten Claude für den Arbeitsweg.</description>
  <language>de-de</language>
  <itunes:author>Claude-Schulung</itunes:author>
  <itunes:image href="{BASIS}cover.jpg"/>
  <image><url>{BASIS}cover.jpg</url><title>Claude-Schulung</title><link>{BASIS}</link></image>
  <itunes:category text="Education"/>
  <itunes:explicit>false</itunes:explicit>
  <itunes:type>serial</itunes:type>
  <itunes:block>Yes</itunes:block>
{chr(10).join(items)}
 </channel>
</rss>
"""
open(os.path.join(repo, "feed.xml"), "w", encoding="utf-8").write(xml)
print(f"FEED OK: {len(liste)} Folgen")
