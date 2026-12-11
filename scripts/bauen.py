#!/usr/bin/env python3
"""Baut die Familien-Inhalte für Funkwache.

- latest.json  = neueste Ausgabe aus ausgaben/
- archiv.json  = Liste aller Ausgaben (neueste zuerst)
- audio/*.mp3  = Vertonung mit Jordeas ElevenLabs-Stimme (nur neue oder geänderte Texte)

Der API-Schlüssel kommt aus der Umgebungsvariable ELEVENLABS_API_KEY (GitHub-Secret).
Fehlt er, wird nichts vertont – die App liest dann mit der iPhone-Stimme vor.
"""
import hashlib
import json
import os
import sys
import urllib.request
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
AUSGABEN = WURZEL / "ausgaben"
AUDIO = WURZEL / "audio"
MANIFEST = AUDIO / "manifest.json"

STIMME = "fPUotdM2KtMKHmKOPD9g"          # Jordea
MODELL = "eleven_multilingual_v2"
EINSTELLUNGEN = {"stability": 0.55, "similarity_boost": 0.8, "style": 0.15, "use_speaker_boost": True}


def lade(pfad: Path):
    with open(pfad, encoding="utf-8") as f:
        return json.load(f)


def schreibe(pfad: Path, daten):
    with open(pfad, "w", encoding="utf-8") as f:
        json.dump(daten, f, ensure_ascii=False, indent=2)
        f.write("\n")


def vertone(text: str, ziel: Path, schluessel: str):
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{STIMME}?output_format=mp3_44100_128"
    nutzlast = json.dumps({
        "text": text,
        "model_id": MODELL,
        "language_code": "de",
        "voice_settings": EINSTELLUNGEN,
    }).encode("utf-8")
    anfrage = urllib.request.Request(url, data=nutzlast, method="POST", headers={
        "xi-api-key": schluessel,
        "Content-Type": "application/json",
        "Accept": "audio/mpeg",
    })
    with urllib.request.urlopen(anfrage, timeout=180) as antwort:
        ziel.write_bytes(antwort.read())


def main():
    AUDIO.mkdir(exist_ok=True)
    manifest = lade(MANIFEST) if MANIFEST.exists() else {}
    schluessel = os.environ.get("ELEVENLABS_API_KEY", "").strip()

    ausgaben = sorted(AUDIO.parent.joinpath("ausgaben").glob("*.json"), reverse=True)
    if not ausgaben:
        sys.exit("Keine Ausgabe in ausgaben/ gefunden.")

    # Aufgaben für die Vertonung sammeln: (Datei, Text)
    aufgaben = []
    archiv = []
    for pfad in ausgaben:
        a = lade(pfad)
        archiv.append({"ausgabe": a["ausgabe"], "datum": a["datum"], "titel": a["titel"],
                       "ampel": a.get("ampel", "gruen"), "datei": f"ausgaben/{pfad.name}"})
        if a.get("sprechtext") and a.get("audio"):
            aufgaben.append((a["audio"], a["sprechtext"]))

    lexikon = lade(WURZEL / "lexikon.json")
    for e in lexikon["eintraege"]:
        text = f'{e["titel"]} {e["text"]} Merksatz: {e["merksatz"]}'
        aufgaben.append((f'audio/lexikon-{e["id"]}.mp3', text))

    vertont = 0
    for datei, text in aufgaben:
        pruefsumme = hashlib.sha256(f"{STIMME}|{MODELL}|{text}".encode("utf-8")).hexdigest()
        ziel = WURZEL / datei
        if manifest.get(datei) == pruefsumme and ziel.exists():
            continue
        if not schluessel:
            print(f"Übersprungen (kein ELEVENLABS_API_KEY): {datei}")
            continue
        print(f"Vertone {datei} …")
        vertone(text, ziel, schluessel)
        manifest[datei] = pruefsumme
        vertont += 1

    schreibe(MANIFEST, manifest)

    # Verfügbare Audios in latest/archiv vermerken, damit die App weiß, ob es eine MP3 gibt
    neueste = lade(ausgaben[0])
    neueste["audioVorhanden"] = (WURZEL / neueste.get("audio", "")).is_file() if neueste.get("audio") else False
    schreibe(WURZEL / "latest.json", neueste)
    schreibe(WURZEL / "archiv.json", {"version": 1, "ausgaben": archiv})

    lexikon_audio = sorted(p.stem.removeprefix("lexikon-") for p in AUDIO.glob("lexikon-*.mp3"))
    schreibe(AUDIO / "lexikon-index.json", {"vorhanden": lexikon_audio})

    print(f"Fertig: {vertont} neue Audiodateien, neueste Ausgabe {neueste['ausgabe']}.")


if __name__ == "__main__":
    main()
