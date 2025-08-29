import os
import subprocess
import sys
from pathlib import Path

def get_audio_languages(file_path):
    """
    Extrahiert Sprachen aus Audiospuren einer Datei nur mit FFmpeg
    Gibt eine Liste von Sprachkürzeln zurück (nur DE und EN)
    """
    try:
        # FFmpeg-Befehl zur Extraktion der Audiospur-Informationen
        cmd = [
            'ffprobe',
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_streams',
            str(file_path)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True, encoding='utf-8')
        
        import json
        data = json.loads(result.stdout)
        
        languages = set()
        
        # Durchsuche alle Streams nach Audiospuren
        for stream in data.get('streams', []):
            if stream.get('codec_type') == 'audio':
                # Prüfe, ob Sprache im Stream vorhanden ist
                if 'tags' in stream and 'language' in stream['tags']:
                    lang = stream['tags']['language'].lower()
                    # Nur DE und EN interessieren uns
                    if lang in ['de', 'ger', 'german']:
                        languages.add('DE')
                    elif lang in ['en', 'eng', 'english']:
                        languages.add('EN')
        
        return sorted(list(languages))
    
    except subprocess.CalledProcessError as e:
        # FFmpeg liefert Fehlercode zurück - Datei kann nicht verarbeitet werden
        print(f"FFmpeg-Fehler bei {file_path.name}: Datei kann nicht verarbeitet werden")
        return []
    except FileNotFoundError:
        # FFmpeg nicht gefunden
        print(f"FFmpeg nicht gefunden. Bitte installiere FFmpeg.")
        sys.exit(1)
    except json.JSONDecodeError as e:
        # Fehler beim Parsen der JSON-Ausgabe
        print(f"JSON-Fehler bei {file_path.name}: {e}")
        return []
    except Exception as e:
        # Alle anderen Fehler
        print(f"Allgemeiner Fehler bei {file_path.name}: {e}")
        return []

def preview_rename(file_path):
    """
    Zeigt an, wie eine Datei umbenannt würde
    """
    # Hole die Sprachen aus der Datei
    languages = get_audio_languages(file_path)
    
    # Nur DE und EN interessieren uns
    relevant_languages = [lang for lang in languages if lang in ['DE', 'EN']]
    
    if not relevant_languages:
        return None
    
    # Erstelle den neuen Dateinamen
    new_name = file_path.stem + '_' + '_'.join(relevant_languages) + file_path.suffix
    return new_name

def main():
    # Ordnerpfad - ändere diesen Pfad nach deinem Wunsch
    folder_path = input("Gib den Pfad zum Ordner mit den Filmen ein (oder drücke Enter für aktuelles Verzeichnis): ").strip()
    
    if not folder_path:
        folder_path = "."
    
    # Überprüfe, ob der Ordner existiert
    if not os.path.exists(folder_path):
        print(f"Fehler: Der Ordner '{folder_path}' existiert nicht.")
        return
    
    # Gültige Dateiendungen
    valid_extensions = {'.avi', '.flac', '.m2ts', '.mkv', '.mp4', '.mpg'}
    
    # Liste aller Dateien im Ordner
    files_to_process = []
    
    try:
        for file_path in Path(folder_path).iterdir():
            if file_path.is_file() and file_path.suffix.lower() in valid_extensions:
                files_to_process.append(file_path)
    except PermissionError:
        print("Fehler: Keine Berechtigung, auf den Ordner zuzugreifen.")
        return
    
    if not files_to_process:
        print("Keine passenden Dateien gefunden.")
        return
    
    print(f"\nFound {len(files_to_process)} files to process.\n")
    
    # Liste der Dateien, die umbenannt werden sollen
    rename_list = []
    
    for file_path in files_to_process:
        try:
            new_name = preview_rename(file_path)
            if new_name:
                rename_list.append((file_path, new_name))
                print(f"Vorschau: {file_path.name} -> {new_name}")
            else:
                print(f"Keine relevanten Sprachen gefunden: {file_path.name}")
        except Exception as e:
            print(f"Fehler bei {file_path.name}: {e}")
            continue  # Weiter mit der nächsten Datei
    
    if not rename_list:
        print("Keine Dateien mit relevanten Sprachen gefunden.")
        return
    
    # Bestätigung abfragen
    print(f"\n{len(rename_list)} Dateien werden umbenannt.")
    confirm = input("\nSollen die Umbenennungen durchgeführt werden? (YES/NO): ").strip().upper()
    
    if confirm not in ['YES', 'Y']:
        print("Umbenennung abgebrochen.")
        return
    
    # Verarbeite jede Datei
    processed_count = 0
    error_count = 0
    
    for old_path, new_name in rename_list:
        try:
            new_path = old_path.parent / new_name
            # Überprüfe, ob die neue Datei bereits existiert
            if new_path.exists():
                print(f"Warnung: {new_path} existiert bereits - überspringe {old_path.name}")
                error_count += 1
                continue
            
            os.rename(old_path, new_path)
            print(f"Umbenannt: {old_path.name} -> {new_name}")
            processed_count += 1
        except OSError as e:
            print(f"Fehler beim Umbenennen von {old_path.name}: {e}")
            error_count += 1
        except Exception as e:
            print(f"Allgemeiner Fehler bei {old_path.name}: {e}")
            error_count += 1
    
    print(f"\nErgebnis:")
    print(f"Verarbeitete Dateien: {processed_count}")
    print(f"Fehler: {error_count}")

if __name__ == "__main__":
    # Prüfe, ob FFmpeg installiert ist
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Fehler: FFmpeg ist nicht installiert oder nicht in der PATH-Umgebung.")
        print("Bitte installiere FFmpeg, um dieses Skript zu verwenden.")
        print("Download: https://ffmpeg.org/download.html")
        sys.exit(1)
    
    main()
