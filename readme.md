# Audio-Sprachen erkennen und Dateinamen anpassen (DE/EN)

Dieses Python-Skript durchsucht Videodateien in einem Ordner, liest ausschließlich mit **ffprobe/FFmpeg** die vorhandenen **Audiospuren** aus und **hängt gefundene Sprachen (DE/EN)** als Suffix an den Dateinamen an.  
Beispiel: `Film.mkv` → `Film_DE_EN.mkv`

---

## Funktionsumfang

- Erkennung von Audiospuren via `ffprobe -show_streams` (JSON).
- Auswertung des Tags `streams[].tags.language`.
- Mappen diverser Schreibweisen:
  - Deutsch: `de`, `ger`, `german` → `DE`
  - Englisch: `en`, `eng`, `english` → `EN`
- Vorschau aller Umbenennungen **vor** Ausführung.
- Sichere Umbenennung mit Kollisionsprüfung (überspringt, falls Ziel bereits existiert).
- Robuste Fehlerbehandlung (fehlende Rechte, defekte Dateien, fehlendes FFmpeg).

---

## Voraussetzungen

- **Python 3.8+**
- **FFmpeg** (inkl. `ffprobe`) muss installiert und im **PATH** verfügbar sein.
  - Windows: z. B. FFmpeg-Zip laden, `bin` in PATH eintragen.
  - macOS: `brew install ffmpeg`
  - Linux (Debian/Ubuntu): `sudo apt install ffmpeg`

Das Skript prüft beim Start, ob `ffmpeg -version` verfügbar ist. Wenn nicht, wird abgebrochen.

---

## Unterstützte Dateiendungen

| Endung | Typ (Beispiel) |
|---|---|
| `.avi` | Video |
| `.flac` | Audio |
| `.m2ts` | Blu-ray/Transportstream |
| `.mkv` | Matroska |
| `.mp4` | MP4 |
| `.mpg` | MPEG |

> Anpassbar im Code via `valid_extensions`.

---

## Installation

1. Skriptdatei (z. B. `rename_audio_langs.py`) speichern.
2. Optional: virtuelles Environment erstellen.
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   ```
3. FFmpeg installieren (siehe Voraussetzungen).

Es werden **keine** zusätzlichen Python-Pakete benötigt (nur Standardbibliothek).

---

## Verwendung

### Interaktiv

```bash
python3 rename_audio_langs.py
```

- Eingabeaufforderung 1: Ordnerpfad mit den Dateien (Enter = aktuelles Verzeichnis).
- Das Skript listet Vorschauen, z. B.:
  ```
  Found 3 files to process.

  Vorschau: Film.mkv -> Film_DE_EN.mkv
  Keine relevanten Sprachen gefunden: Clip.mp4
  Vorschau: Serie.S01E01.m2ts -> Serie.S01E01_DE.m2ts

  2 Dateien werden umbenannt.

  Sollen die Umbenennungen durchgeführt werden? (YES/NO):
  ```
- Bestätigen mit `YES` oder `Y` führt die Umbenennung aus.

### Nicht-interaktiv (Batch)

**Bash (Linux/macOS):**
```bash
printf "/pfad/zu/videos\nYES\n" | python3 rename_audio_langs.py
```

**Windows (CMD):**
```cmd
(echo C:\Pfad\zu\Videos && echo YES) | py rename_audio_langs.py
```

**Windows (PowerShell):**
```powershell
"C:\Pfad\zu\Videos`nYES" | py .\rename_audio_langs.py
```

---

## Beispiel

Eingang:
```
Film.mkv           # Audiospuren: de, eng
Serie.S01E01.m2ts  # Audiospuren: ger
Clip.mp4           # Audiospuren: none / ohne language-Tag
```

Ergebnis nach Bestätigung:
```
Film_DE_EN.mkv
Serie.S01E01_DE.m2ts
Clip.mp4           # unverändert (keine relevanten Sprachen gefunden)
```

---

## Wie die Spracherkennung funktioniert

- Befehl:  
  `ffprobe -v quiet -print_format json -show_streams <datei>`
- Ausgewertet wird pro Stream:
  - `codec_type == "audio"`
  - `streams[].tags.language` (lowercased)
- Mapping (hart kodiert):
  - Deutsch → `DE` bei `de`, `ger`, `german`
  - Englisch → `EN` bei `en`, `eng`, `english`
- Mehrere Treffer werden sortiert und mit `_` verbunden: `_DE_EN`.

**Wichtig:** Fehlt das `language`-Tag in der Datei, wird **nichts** erkannt. Manche Dateien haben zwar mehrere Audiospuren, aber ohne gesetztes Sprach-Tag.

---

## Häufige Probleme & Lösungen

- **„FFmpeg nicht gefunden“**  
  FFmpeg/ffprobe ist nicht installiert oder nicht im PATH. Installieren und Terminal neu starten.
- **„Keine passenden Dateien gefunden.“**  
  Ordner leer oder Dateiendungen nicht in `valid_extensions`. Ggf. Liste im Code erweitern.
- **Ziel existiert bereits**  
  Das Skript überspringt die Umbenennung und zählt einen Fehler. Benenne die bestehende Zieldatei um oder lösche sie.
- **JSON-Fehler bei ffprobe**  
  Datei ist beschädigt oder ffprobe kann sie nicht parsen. Prüfe die Datei mit `ffprobe` manuell.

---

## Rückgängig machen (Fallback)

Es gibt keine automatische Undo-Funktion. Falls nötig:
- Umbenennungen aus der Vorschau/Logs rekonstruieren.
- Vorher ein Backup anlegen oder das Verzeichnis mit Git/Dateiversionierung schützen.

---

## Anpassungen

- **Weitere Sprachen unterstützen:**  
  In `get_audio_languages()` die Mapping-Logik erweitern (z. B. `fra`, `fre`, `fr` → `FR`).
- **Andere Endungen zulassen:**  
  `valid_extensions` um weitere Suffixe ergänzen.
- **Präfix/Suffix ändern:**  
  In `preview_rename()` die Bildung von `new_name` anpassen.

---

## Sicherheitshinweise

- Das Skript **verschiebt/überschreibt** keine Dateien, sondern verwendet `os.rename()` im selben Ordner und bricht ab, wenn der Zielname bereits existiert.
- Netzwerk-Shares/NAS: Achte auf ausreichende Rechte und Sperren/Locks.

---

## Lizenz

MIT-Lizenz


