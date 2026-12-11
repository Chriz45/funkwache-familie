# Funkwache Familie – Inhalte

Öffentliche Inhalte für den Familien-Bereich der Funkwache-App: jeden Sonntag ein kinderleichter Lagebericht zu KI und 6G, vorgelesen von Jordea (ElevenLabs).

- `ausgaben/JJJJ-Www.json` – eine Ausgabe pro Woche (schreibt die geplante Claude-Aufgabe)
- `lexikon.json` – feste Erklärungen (Was ist KI? Was ist 6G? …)
- `app.json` – Einladungslink und Hinweise für die App
- `scripts/bauen.py` – baut `latest.json`, `archiv.json` und vertont neue Texte
- GitHub-Action → GitHub Pages: https://chriz45.github.io/funkwache-familie/

Hier liegen keine persönlichen Daten, nur öffentliche Erklärtexte und Audio.
Der ElevenLabs-Schlüssel liegt nur als GitHub-Secret `ELEVENLABS_API_KEY`.
